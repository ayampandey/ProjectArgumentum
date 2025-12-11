# database/database_manager.py

import sqlite3

class DatabaseManager:
    def __init__(self, db_name='judgments.db'):
        self.db_name = db_name

    def _get_connection(self):
        """Creates a database connection."""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize_database(self):
        """Initializes the database table if it doesn't exist."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS judgments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    judge_name TEXT NOT NULL,
                    case_name TEXT,
                    judgment_date TEXT,
                    full_text TEXT NOT NULL,
                    source_url TEXT UNIQUE
                )
            ''')
            conn.commit()
        print("Database initialized successfully.")

    def add_judgment(self, judge_name, case_name, judgment_date, full_text, source_url):
        """
        Adds a new judgment to the database.
        Uses parameterized queries to prevent SQL injection.
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO judgments (judge_name, case_name, judgment_date, full_text, source_url) VALUES (?, ?, ?, ?, ?)",
                    (judge_name, case_name, judgment_date, full_text, source_url)
                )
                conn.commit()
                return cursor.lastrowid
        except sqlite3.IntegrityError:
            print(f"Judgment from {source_url} already exists in the database.")
            return None
        except Exception as e:
            print(f"An error occurred while adding judgment: {e}")
            return None

    def get_judgments_by_judge(self, judge_name):
        """
        Retrieves SNIPPETS of all judgments for a specific judge to conserve memory.
        """
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # This line creates the 'text_snippet' key that app.py needs
            cursor.execute(
                "SELECT id, judge_name, case_name, judgment_date, SUBSTR(full_text, 1, 5000) AS text_snippet FROM judgments WHERE judge_name = ?",
                (judge_name,)
            )
            return cursor.fetchall()

    def get_all_judges(self):
        """Retrieves a list of unique judge names."""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT judge_name FROM judgments ORDER BY judge_name")
            judges = [row['judge_name'] for row in cursor.fetchall()]
            return judges
