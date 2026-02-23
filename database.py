"""
Database Configuration for TEST ARENA
"""
import sqlite3
import hashlib
import os

class Database:
    def __init__(self):
        """Initialize database connection parameters"""
        # Database file name - stores all tables and data for the TEST ARENA application
        self.database = 'test_arena.db'
        # Connection object - manages the active database connection, initially None until connect() is called
        self.connection = None
    
    def connect(self):
        """Create database connection"""
        try:
            # Establish connection to SQLite database file
            self.connection = sqlite3.connect(self.database)
            # Set row_factory to sqlite3.Row to allow accessing columns by name instead of index
            self.connection.row_factory = sqlite3.Row
            return True
        except sqlite3.Error as e:
            print(f"Error connecting to SQLite: {e}")
            return False
    
    def disconnect(self):
        """Close database connection"""
        # Check if an active connection exists and close it to free database resources
        if self.connection:
            self.connection.close()
            # Reset connection to None after closing
            self.connection = None
    
    def execute_query(self, query, params=None, fetch=False):
        """Execute a database query"""
        try:
            # Auto-connect if connection doesn't exist
            if not self.connection:
                self.connect()
            
            # Create cursor object to execute SQL queries
            cursor = self.connection.cursor()
            
            # SQLite uses ? for placeholders, MySQL uses %s - replace for compatibility
            query = query.replace('%s', '?')
            
            # Execute query with parameters (prevents SQL injection)
            cursor.execute(query, params or ())
            
            if fetch:
                # For SELECT queries: fetch all results and convert rows to dictionaries
                result = [dict(row) for row in cursor.fetchall()]
                cursor.close()
                return result
            else:
                # For INSERT/UPDATE/DELETE: commit changes and return last inserted row ID
                self.connection.commit()
                last_id = cursor.lastrowid
                cursor.close()
                return last_id
        except sqlite3.Error as e:
            print(f"Database error: {e}")
            return None
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    # User Management Methods
    def create_user(self, name, username, password, email='', phone=''):
        """Create a new user account"""
        # Hash password before storing in database for security
        hashed_password = self.hash_password(password)
        # SQL INSERT query to add new user to User table with hashed password
        query = """
            INSERT INTO User (name, username, password, email, phone)
            VALUES (%s, %s, %s, %s, %s)
        """
        # Execute and return last inserted user_id
        return self.execute_query(query, (name, username, hashed_password, email, phone))
    
    def verify_user(self, username, password):
        """Verify user credentials during login"""
        # Hash input password to compare with stored hash
        hashed_password = self.hash_password(password)
        # SELECT query to find user with matching username and hashed password
        query = """
            SELECT user_id, name, username FROM User 
            WHERE username = %s AND password = %s
        """
        # Fetch query results and return first user if found
        result = self.execute_query(query, (username, hashed_password), fetch=True)
        return result[0] if result else None
    
    def check_username_exists(self, username):
        """Check if username already exists"""
        query = "SELECT user_id FROM User WHERE username = %s"
        result = self.execute_query(query, (username,), fetch=True)
        return len(result) > 0
    
    # Exam Methods
    def get_all_exams(self):
        """Get all available exams from database"""
        # SELECT all exam records sorted by exam name
        query = "SELECT * FROM Exam ORDER BY exam_name"
        return self.execute_query(query, fetch=True)
    
    def get_exam_by_id(self, exam_id):
        """Get exam details by exam ID"""
        # SELECT single exam record matching the provided exam_id
        query = "SELECT * FROM Exam WHERE exam_id = %s"
        result = self.execute_query(query, (exam_id,), fetch=True)
        return result[0] if result else None
    
    # Question Methods
    def get_questions_by_exam(self, exam_id):
        """Get all questions for an exam with subject details"""
        # JOIN Question and Subject tables to get questions with subject names
        # ORDER BY RANDOM() shuffles questions for each quiz attempt
        query = """
            SELECT q.*, s.subject_name 
            FROM Question q
            JOIN Subject s ON q.subject_id = s.subject_id
            WHERE q.exam_id = %s
            ORDER BY RANDOM()
        """
        return self.execute_query(query, (exam_id,), fetch=True)
    
    def get_subjects_by_exam(self, exam_id):
        """Get all subjects associated with an exam"""
        # SELECT all subjects matching the exam_id
        query = "SELECT * FROM Subject WHERE exam_id = %s"
        return self.execute_query(query, (exam_id,), fetch=True)
    
    # Score Methods
    def save_score(self, user_id, exam_id, mode, total_marks, correct, wrong, unanswered, time_taken):
        """Save quiz score to database after quiz completion"""
        # First, calculate the next attempt number for this user-exam-mode combination
        query = """
            SELECT COALESCE(MAX(attempt_number), 0) + 1 as next_attempt
            FROM Score WHERE user_id = %s AND exam_id = %s AND mode = %s
        """
        result = self.execute_query(query, (user_id, exam_id, mode), fetch=True)
        attempt_number = result[0]['next_attempt'] if result else 1
        
        # INSERT quiz score record with attempt number, marks, and performance statistics
        query = """
            INSERT INTO Score (user_id, exam_id, mode, attempt_number, total_marks, 
                             correct_answers, wrong_answers, unanswered, time_taken_minutes)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        # Returns score_id which is used to link individual answers to this attempt
        return self.execute_query(query, (user_id, exam_id, mode, attempt_number, 
                                         total_marks, correct, wrong, unanswered, time_taken))
    
    def get_user_scores(self, user_id):
        """Get all quiz scores/attempts for a user with exam details"""
        # JOIN Score and Exam tables to get score records with exam names
        # Sort by attempt_date DESC to show latest attempts first
        query = """
            SELECT s.*, e.exam_name 
            FROM Score s
            JOIN Exam e ON s.exam_id = e.exam_id
            WHERE s.user_id = %s
            ORDER BY s.attempt_date DESC
        """
        return self.execute_query(query, (user_id,), fetch=True)
    
    def get_user_best_scores(self, user_id):
        """Get best scores for each exam and mode with attempt count"""
        # GROUP BY exam and mode to calculate best score and total attempts per combination
        query = """
            SELECT e.exam_name, s.mode, MAX(s.total_marks) as best_score,
                   COUNT(*) as total_attempts
            FROM Score s
            JOIN Exam e ON s.exam_id = e.exam_id
            WHERE s.user_id = %s
            GROUP BY e.exam_name, s.mode
            ORDER BY e.exam_name, s.mode
        """
        return self.execute_query(query, (user_id,), fetch=True)
    
    def save_user_answer(self, score_id, question_id, selected_option, is_correct):
        """Save individual answer for detailed performance tracking"""
        # INSERT each user's answer linked to the quiz attempt (score_id)
        query = """
            INSERT INTO UserAnswer (score_id, question_id, selected_option, is_correct)
            VALUES (%s, %s, %s, %s)
        """
        return self.execute_query(query, (score_id, question_id, selected_option, is_correct))

    # Analytics Methods
    def get_subject_performance(self, user_id):
        """Get subject-wise performance analytics for user"""
        # AGGREGATE query joining multiple tables to calculate accuracy per subject
        # Calculates total attempted, correct answers, and accuracy percentage
        query = """
            SELECT 
                s.subject_name,
                COUNT(ua.answer_id) as total_attempted,
                SUM(CASE WHEN ua.is_correct = 1 THEN 1 ELSE 0 END) as correct_count,
                ROUND(CAST(SUM(CASE WHEN ua.is_correct = 1 THEN 1 ELSE 0 END) AS FLOAT) / COUNT(ua.answer_id) * 100, 2) as accuracy
            FROM UserAnswer ua
            JOIN Question q ON ua.question_id = q.question_id
            JOIN Subject s ON q.subject_id = s.subject_id
            JOIN Score sc ON ua.score_id = sc.score_id
            WHERE sc.user_id = %s
            GROUP BY s.subject_id, s.subject_name
            HAVING total_attempted > 0
            ORDER BY accuracy DESC
        """
        return self.execute_query(query, (user_id,), fetch=True)

    # Database Explorer Methods (DBMS Showcase)
    def get_all_tables(self):
        """Get list of all user-created tables (for Database Explorer feature)"""
        # Query sqlite_master system table to list all tables except SQLite internal tables
        query = "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        return self.execute_query(query, fetch=True)

    def get_table_info(self, table_name):
        """Get column information and schema details for a table"""
        # PRAGMA doesn't work well with parameters, so we sanitize table name
        if not table_name.isalnum() and '_' not in table_name:
            return None
        # PRAGMA table_info returns column definitions: name, type, not_null, default_value, pk
        query = f"PRAGMA table_info({table_name})"
        return self.execute_query(query, fetch=True)

    def get_table_data(self, table_name, limit=100):
        """Get actual data records from a table (for Database Explorer)"""
        # Sanitize table name for security
        if not table_name.isalnum() and '_' not in table_name:
            return None
        # SELECT all records from table with limit to prevent large data transfers
        query = f"SELECT * FROM {table_name} LIMIT {limit}"
        return self.execute_query(query, fetch=True)

