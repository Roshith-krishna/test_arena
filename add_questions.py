
import sqlite3
import os
from database import Database
from questions_bank import all_questions

def add_questions_to_db():
    print("Connecting to database (SQLite)...")
    db_config = Database()
    
    if not os.path.exists(db_config.database):
        print("Database not found. Please run setup_database.py first.")
        return

    try:
        # Create direct SQLite connection for bulk question insertion
        conn = sqlite3.connect(db_config.database)
        cursor = conn.cursor()
        
        # Enable foreign key constraints
        cursor.execute("PRAGMA foreign_keys = ON;")
        
        # Clear existing questions to avoid duplicates on re-run
        cursor.execute("DELETE FROM Question")
        
        # SQL INSERT template for bulk question insertion
        insert_query = """
        INSERT INTO Question (exam_id, subject_id, question_text, option_a, option_b, option_c, option_d, correct_option, solution, pyq_year, pyq_source) 
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        # Bulk INSERT all questions from questions_bank into Question table
        cursor.executemany(insert_query, all_questions)
        print(f"Successfully added {len(all_questions)} authentic PYQs to the database.")
        
        # COMMIT bulk insertion to persist all questions
        conn.commit()
        conn.close()
        
    except sqlite3.Error as err:
        print(f"Error: {err}")

if __name__ == "__main__":
    add_questions_to_db()
