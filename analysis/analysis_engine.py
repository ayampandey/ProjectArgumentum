# analysis/analysis_engine.py

import os
import google.generativeai as genai
import json


class AnalysisEngine:
    def __init__(self):
        """
        Initializes the Analysis Engine, loading the API key from environment variables.
        """
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            # This is a critical check.
            print("FATAL ERROR: GEMINI_API_KEY environment variable not set.")
            raise ValueError("GEMINI_API_KEY environment variable not set.")
        genai.configure(api_key=api_key)
        # --- FIX: Updated the model name to the latest stable version ---
        self.model = genai.GenerativeModel('gemini-1.5-flash-latest')
        print("AnalysisEngine initialized successfully with model 'gemini-1.5-flash-latest'.")

    def _get_analysis(self, prompt, expected_json_structure):
        """Helper function to call the API and parse the JSON response."""
        try:
            full_prompt = f"{prompt}\n\nIMPORTANT: Respond with ONLY a valid JSON object matching this structure: {json.dumps(expected_json_structure)}. Do not include any other text, explanations, or markdown formatting."

            # --- START DEBUG LOGGING ---
            print("\n" + "=" * 50)
            print("Attempting to generate content from Gemini API...")
            # print(f"FULL PROMPT BEING SENT:\n{full_prompt}") # Uncomment this line for very detailed prompt debugging
            # --- END DEBUG LOGGING ---

            response = self.model.generate_content(full_prompt)

            # --- START DEBUG LOGGING ---
            print("--- RAW API RESPONSE RECEIVED ---")
            print(response.text)
            print("--- END RAW API RESPONSE ---")
            # --- END DEBUG LOGGING ---

            # Clean the response to ensure it's valid JSON
            cleaned_response = response.text.strip().replace('```json', '', 1).replace('```', '', 1).strip()
            return json.loads(cleaned_response)

        except json.JSONDecodeError as e:
            # --- START DEBUG LOGGING ---
            print(f"\nERROR: Failed to decode JSON from API response: {e}")
            print("The API did not return a valid JSON object.")
            print("=" * 50 + "\n")
            # --- END DEBUG LOGGING ---
            return {"error": "Failed to parse API response as JSON."}
        except Exception as e:
            # --- START DEBUG LOGGING ---
            print(f"\nERROR: An unexpected error occurred in AI analysis: {e}")
            print("This could be an API key issue, a network problem, or a content safety block.")
            print("=" * 50 + "\n")
            # --- END DEBUG LOGGING ---
            return {"error": str(e)}

    def analyze_citation_patterns(self, texts):
        """
        Analyzes the combined texts of judgments to find recurring case citations.
        Returns a structured JSON object.
        """
        print("\nAnalyzing citation patterns...")
        combined_text = "\n\n--- Next Judgment ---\n\n".join(texts)
        prompt = f"""
        Analyze the following collection of legal judgments to identify the top 5 most frequently cited cases.
        For each cited case, provide its name and the number of times it was mentioned.

        Legal Texts:
        ---
        {combined_text[:15000]}
        ---
        """
        structure = {"citation_patterns": [{"case_name": "Example Case v. Union of India", "count": 0}]}
        return self._get_analysis(prompt, structure)

    def analyze_judicial_philosophy(self, texts):
        """
        Analyzes the judicial philosophy based on the provided texts.
        Returns a structured JSON object.
        """
        print("\nAnalyzing judicial philosophy...")
        combined_text = "\n\n--- Next Judgment ---\n\n".join(texts)
        prompt = f"""
        Based on the following collection of judgments, analyze the judge's judicial philosophy.
        Identify the primary argumentation style (e.g., Strict Textualist, Purposive Interpretation, Policy-Driven, etc.).
        Provide a concise, one-paragraph explanation for your conclusion, citing evidence from the text.

        Legal Texts:
        ---
        {combined_text[:15000]}
        ---
        """
        structure = {"philosophy_analysis": {"primary_style": "e.g., Strict Textualist", "explanation": "..."}}
        return self._get_analysis(prompt, structure)

    def optimize_brief(self, judge_profile, brief_text):
        """
        Provides strategic suggestions to align a legal brief with a judge's known preferences.
        This is a placeholder for a more advanced feature.
        """
        prompt = f"""
        Given the following profile of a judge's judicial philosophy and citation patterns:
        {judge_profile}

        And the following draft of a legal brief:
        ---
        {brief_text}
        ---

        Provide 3 concrete, actionable suggestions to make the brief more persuasive to this specific judge.
        For each suggestion, provide a title, a detailed explanation, and the rationale for why it would be effective.
        """
        structure = {"brief_suggestions": [{"suggestion_title": "...", "suggestion_detail": "...", "rationale": "..."}]}
        return self._get_analysis(prompt, structure)
