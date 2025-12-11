# app.py

from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from dotenv import load_dotenv
from waitress import serve
import os

from database.database_manager import DatabaseManager
from scraper.scraper import Scraper
from analysis.analysis_engine import AnalysisEngine

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
# A secret key is required for flashing messages
app.secret_key = os.urandom(24)

# Initialize managers and engines
db_manager = DatabaseManager(db_name='judgments.db')
analysis_engine = AnalysisEngine()


@app.route('/')
def index():
    """Renders the main page with the judge selection dropdown."""
    judges = db_manager.get_all_judges()
    return render_template('index.html', judges=judges)


@app.route('/add_judgment', methods=['POST'])
def add_judgment():
    """Handles the addition of a new judgment."""
    # Get form data
    judge_name = request.form.get('judge_name')
    case_name = request.form.get('case_name')
    judgment_date = request.form.get('judgment_date')
    source_url = request.form.get('source_url')

    if not all([judge_name, case_name, judgment_date, source_url]):
        flash('All fields are required.', 'error')
        return redirect(url_for('index'))

    # Initialize a scraper for this request
    scraper = Scraper()
    if not scraper.driver:
        flash('Scraper could not be initialized. Check console for errors.', 'error')
        return redirect(url_for('index'))

    # Scrape the judgment text
    full_text = scraper.get_judgment_text(source_url)
    scraper.close()  # Important to close the browser session

    if full_text:
        # Add to database
        row_id = db_manager.add_judgment(judge_name, case_name, judgment_date, full_text, source_url)
        if row_id:
            flash(f'Successfully added judgment: {case_name}', 'success')
        else:
            flash(f'Judgment from this URL already exists in the database.', 'error')
    else:
        flash(f'Failed to scrape judgment from URL: {source_url}', 'error')

    return redirect(url_for('index'))


@app.route('/results')
def results():
    """Renders the results dashboard page."""
    judge_name = request.args.get('judge')
    if not judge_name:
        return "Please select a judge.", 400
    return render_template('results.html', judge_name=judge_name)


# --- API ENDPOINT FOR ASYNCHRONOUS ANALYSIS ---
@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Handles the analysis request. Fetches data, runs analysis,
    and returns results as JSON. This is called by the front-end.
    """
    data = request.get_json()
    judge_name = data.get('judge_name')

    if not judge_name:
        return jsonify({"error": "Judge name not provided."}), 400

    # 1. Fetch data from the database
    judgments = db_manager.get_judgments_by_judge(judge_name)
    if not judgments:
        return jsonify({"error": f"No judgments found for {judge_name}."}), 404

    # --- FIX: Changed j.get('text_snippet') to j['text_snippet'] ---
    judgment_texts = [j['text_snippet'] for j in judgments if j and j['text_snippet']]

    # If, after filtering, there are no valid texts to analyze, return a clean error
    if not judgment_texts:
        return jsonify({
            "philosophy": {"philosophy_analysis": {"primary_style": "N/A",
                                                   "explanation": "No valid text found for this judge to analyze."}},
            "citations": {"citation_patterns": []}
        })

    # 2. Run the analysis pipeline
    philosophy_result = analysis_engine.analyze_judicial_philosophy(judgment_texts)
    citation_result = analysis_engine.analyze_citation_patterns(judgment_texts)

    # 3. Combine results and return
    final_result = {
        "philosophy": philosophy_result,
        "citations": citation_result
    }

    return jsonify(final_result)


if __name__ == '__main__':
    # For production, use a production-grade WSGI server like Waitress
    print("Starting production server on http://0.0.0.0:8080")
    serve(app, host="0.0.0.0", port=8080)

