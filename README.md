# TEST ARENA 🚀

**Test Arena** is a robust, feature-rich quiz application designed for competitive exam preparation. It empowers students with authentic Previous Year Questions (PYQs), real-time performance analytics, and a powerful study interface.

---

## ✨ Key Features

### 1. Massive Authentic Question Bank
- **250+ Authentic PYQs**: Sourced from real exams for **PSC, UPSC, KEAM, NEET, and JEE**.
- **Exam Metadata**: Every question displays its source year and exam (e.g., *JEE Main 2024*).
- **Rich Solutions**: Detailed explanations provided for every question in Practice Mode.

### 2. Advanced Quiz Interface
- **Non-Linear Navigation**: A dedicated sidebar grid allows you to jump between any question instantly.
- **Dynamic Status Tracking**: Real-time visual indicators for *Answered*, *Unanswered*, and *Not Viewed* questions.
- **Multiple Modes**:
    - **Exam Mode**: A timed, focused environment simulating real exam conditions.
    - **Practice Mode**: Zero-pressure learning with immediate feedback and solutions.

### 3. Performance Analytics Dashboard
- **Subject Insights**: Automatically identifies your **Strongest** and **Weakest** subjects based on accuracy.
- **Attempt History**: detailed logs of all your past quiz attempts, scores, and time taken.
- **Progress Tracking**: See your improvement over time across different exam categories.

### 4. DBMS Explorer (Project Showcase)
- **Interactive Schema Viewer**: Inspect all database tables, columns, and data types from within the app.
- **Live Data Inspector**: Browse the raw database rows in a clean, interactive table view.

---

## 🛠️ Technology Stack
- **Language**: Python 3.x
- **UI Framework**: Tkinter (with Segoe UI modern styling)
- **Database**: SQLite3 (No external server required!)
- **Security**: SHA-256 Password Hashing

---

## 🚀 Getting Started

### 1. Installation
Clone the repository and install the minimal requirements:
```bash
pip install -r requirements.txt
```

### 2. Initialization
The repository includes a pre-populated `test_arena.db` with 250+ questions. However, if you wish to reset or rebuild the database:
```bash
# Optional: Re-create tables and initial schema
python setup_database.py

# Optional: Re-populate 250+ authentic questions
python add_questions.py
```

### 3. Run the App
Launch the application:
```bash
python main.py
```

---

## 📁 Project Structure
- `main.py`: Main GUI application and view logic.
- `database.py`: Database management and analytical query layer.
- `questions_bank.py`: The massive library of 250+ PYQs.
- `setup_database.py`: Schema initialization script.
- `add_questions.py`: Data population engine.
- `database_schema.sql`: SQL reference for the database structure.

---

## 📄 License
This project is for educational and competitive examination preparation purposes. 

**Version**: 2.0 (Enhanced Edition)
