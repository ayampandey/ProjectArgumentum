from database.database_manager import DatabaseManager
from scraper.scraper import Scraper # Import the Class

# --- CONFIGURATION ---
# Adding sample data here after finding some real judgments for a single judge.
SAMPLE_DATA = [
    {
        "judge_name": "Justice D.Y. Chandrachud",
        "case_name": "K.S. Puttaswamy vs Union of India",
        "judgment_date": "24 August 2017",
        "url": "https://indiankanoon.org/doc/127517806/"
    },
    {
        "judge_name": "Justice D.Y. Chandrachud",
        "case_name": "Indian Young Lawyers Association vs The State of Kerala",
        "judgment_date": "28 September 2018",
        "url": "https://indiankanoon.org/doc/163639357/"
    },
    {
        "judge_name": "Justice D.Y. Chandrachud",
        "case_name": "Joseph Shine vs Union Of India",
        "judgment_date": "27 September 2018",
        "url": "https://indiankanoon.org/doc/42184625/"
    },
    {
        "judge_name": "Justice R.F. Nariman",
        "case_name": "Shreya Singhal vs Union Of India",
        "judgment_date": "24 March 2015",
        "url": "https://indiankanoon.org/doc/110813550/"
    }
]

def setup():
    """ Initializes and populates the database using the Selenium Scraper. """
    db_manager = DatabaseManager()
    scraper = Scraper() # create an instance of the scraper

    # Check if scraper initialized correctly
    if not scraper.driver:
        print("Scraper could not be initialized. Aborting setup.")
        return

    print("Step 1: Initializing database...")
    db_manager.initialize_database()

    print("\nStep 2: Scraping and populating sample judgments...")
    try:
        for item in SAMPLE_DATA:
            # Use the class method to get the text
            text = scraper.get_judgment_text(item['url'])
            if text:
                db_manager.add_judgment(
                    judge_name=item['judge_name'],
                    case_name=item['case_name'],
                    judgment_date=item['judgment_date'],
                    full_text=text,
                    source_url=item['url']
                )
                print(f"Successfully added: {item['case_name']}")
            else:
                print(f"Failed to scrape or add: {item['case_name']}")
    finally:
        # CRUCIAL: Always close the scraper to shut down the browser
        scraper.close()

    print("\nSetup complete. You can now run the application with 'python app.py'")

if __name__ == '__main__':
    setup()