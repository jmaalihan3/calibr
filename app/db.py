"""
Database module for SQLite (local) and PostgreSQL (production) operations.

This module handles:
- Database initialization and schema creation
- Question bank storage and retrieval
- Exam submission and result storage
- User authentication and session management

Architecture: Five-table design
- questions: Stores reusable question bank
- exams: Tracks exam instances (one per user attempt)
- exam_answers: Stores user responses (many-to-one with exams)
- users: User account information
- sessions: Active user sessions

Database Selection:
- If DATABASE_URL env var is set → PostgreSQL (production)
- Otherwise → SQLite (local development)
"""

import sqlite3
import os
import re
from contextlib import contextmanager
from typing import List, Dict, Optional
import json
from datetime import datetime, timedelta, timezone
import uuid

# Database configuration
DATABASE_URL = os.getenv("DATABASE_URL")  # Set by Render for PostgreSQL
DATABASE_PATH = "exams.db"  # SQLite file for local development

# Import PostgreSQL driver only if needed
if DATABASE_URL:
    import psycopg2
    import psycopg2.extras
    # Render uses postgres:// but psycopg2 needs postgresql://
    if DATABASE_URL.startswith("postgres://"):
        DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)


@contextmanager
def get_db():
    """
    Context manager for database connections.
    
    Handles both SQLite (local) and PostgreSQL (production).
    Yields a connection object and ensures proper cleanup.
    Enables dict-like row access via row_factory.
    
    Used by: All functions in this module
    
    Example:
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM questions")
    """
    if DATABASE_URL:
        # PostgreSQL connection
        conn = psycopg2.connect(DATABASE_URL)
        conn.cursor_factory = psycopg2.extras.RealDictCursor
    else:
        # SQLite connection
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
    
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Folder holding one exam file per unit (Markdown with a ```json block, or plain JSON)
QUESTIONS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                             'exam-questions')

# Fixed assessments for the evaluation study, kept apart from the practice bank
# (questions.assessment is NULL for practice questions). Loaded once, in file order.
ASSESSMENT_FILES = {
    "pretest": os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "study", "calibr_pretest.json"),
}

# Characters that Markdown editors/exporters escape with a backslash
_MARKDOWN_ESCAPE = re.compile(r'\\([\\`*_{}\[\]()#+\-.!<>|~])')


def parse_exam_file(filepath: str) -> Dict:
    """
    Parse an exam question file into {"unit", "unit_name", "questions"}.

    Accepts a Markdown file wrapping the JSON in a ```json code block, or a
    plain JSON file. If the JSON is invalid because a Markdown exporter
    escaped characters (e.g. ``unit\\_name``, ``\\[``), the escapes are
    removed and parsing is retried.

    Raises:
        ValueError: if the file cannot be parsed or lacks required fields
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    fence = content.find('```json')
    if fence != -1:
        json_start = content.index('\n', fence) + 1
        json_end = content.find('```', json_start)
        raw = content[json_start:json_end if json_end != -1 else None]
    else:
        raw = content

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        try:
            data = json.loads(_MARKDOWN_ESCAPE.sub(r'\1', raw))
        except json.JSONDecodeError as e:
            raise ValueError(f"{os.path.basename(filepath)}: invalid JSON ({e})") from e

    if not isinstance(data, dict) or 'unit' not in data or not data.get('questions'):
        raise ValueError(f"{os.path.basename(filepath)}: missing 'unit' or 'questions'")
    return data


def _question_row(q: Dict, unit: str, unit_name: str) -> tuple:
    """Convert one structured question into a questions-table row tuple."""
    choices = q['choices']
    correct_answer = None
    explanation = None
    for idx, choice in enumerate(choices):
        if choice.get('is_correct'):
            correct_answer = idx
            explanation = choice.get('explanation')
            break
    if correct_answer is None:
        raise ValueError(f"question {q.get('id')} has no correct choice")

    return (
        q['question'],
        json.dumps([choice['text'] for choice in choices]),
        correct_answer,
        unit,
        unit_name,
        q.get('topic', ''),
        explanation,
        json.dumps(choices),
        json.dumps(q.get('review', {})),
    )


def _load_exam_question_files(cursor, questions_dir: str = None):
    """
    Load every exam file in exam-questions/ into the question bank.

    Additive only: a unit is inserted only if no questions for that unit
    exist yet, so existing question IDs (and exam history pointing at them)
    are never touched. Adding a new unit = dropping a new file in the folder.

    Called by init_db() on every startup.
    """
    questions_dir = questions_dir or QUESTIONS_DIR
    if not os.path.isdir(questions_dir):
        print(f"Warning: {questions_dir} not found, no exam questions loaded")
        return

    placeholder = "%s" if DATABASE_URL else "?"
    filenames = sorted(f for f in os.listdir(questions_dir) if f.endswith(('.md', '.json')))

    for filename in filenames:
        filepath = os.path.join(questions_dir, filename)
        # Parse and build all rows before touching the database, so a bad
        # file never leaves a half-loaded unit (or an aborted PG transaction)
        try:
            data = parse_exam_file(filepath)
            unit = str(data['unit'])
            unit_name = data.get('unit_name') or f"Unit {unit}"
            rows = [_question_row(q, unit, unit_name) for q in data['questions']]
        except (ValueError, KeyError, TypeError) as e:
            print(f"Error loading {filename}: {e}")
            continue

        cursor.execute(
            f"SELECT COUNT(*) as count FROM questions WHERE unit = {placeholder} AND assessment IS NULL",
            (unit,)
        )
        result = cursor.fetchone()
        existing = result['count'] if DATABASE_URL else result[0]
        if existing:
            continue

        for row in rows:
            cursor.execute(
                f"""
                INSERT INTO questions
                (question_text, options, correct_answer, unit, unit_name, topic, explanation, choices_json, review_json)
                VALUES ({", ".join([placeholder] * 9)})
                """,
                row
            )
        print(f"Loaded {len(rows)} questions for Unit {unit}: {unit_name} ({filename})")


def _load_assessment_files(cursor, files: Dict[str, str] = None):
    """
    Load each study assessment file (e.g. the pre-test) into the questions
    table, tagged with its assessment name and each question's pair_id as
    item_ref. Questions are inserted in file order (unit, then question), which
    is the order participants see. Loaded once: an assessment already in the
    table is left untouched, so attempts keep pointing at the same questions.

    The file has {"units": [{"unit", "unit_name", "questions": [...]}]} with
    questions in the same format as exam-questions/.

    Called by init_db() on every startup.
    """
    placeholder = "%s" if DATABASE_URL else "?"
    for assessment, path in (files or ASSESSMENT_FILES).items():
        if not os.path.exists(path):
            continue
        cursor.execute(
            f"SELECT COUNT(*) as count FROM questions WHERE assessment = {placeholder}",
            (assessment,)
        )
        result = cursor.fetchone()
        if (result['count'] if DATABASE_URL else result[0]):
            continue
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
            rows = []
            for unit in data['units']:
                for q in unit['questions']:
                    rows.append(_question_row(q, str(unit['unit']), unit.get('unit_name') or f"Unit {unit['unit']}")
                                + (assessment, q.get('pair_id')))
        except (OSError, ValueError, KeyError, TypeError) as e:
            print(f"Error loading {assessment} from {os.path.basename(path)}: {e}")
            continue
        for row in rows:
            cursor.execute(
                f"""
                INSERT INTO questions
                (question_text, options, correct_answer, unit, unit_name, topic, explanation,
                 choices_json, review_json, assessment, item_ref)
                VALUES ({", ".join([placeholder] * 11)})
                """,
                row
            )
        print(f"Loaded {len(rows)} {assessment} questions ({os.path.basename(path)})")


def init_db():
    """
    Initialize database schema and populate with sample questions.
    
    Creates five tables:
    - questions: The question bank (id, question_text, options, correct_answer, created_at)
    - exams: Tracks exam instances (id, question_ids, created_at, completed_at, score, user_id)
    - exam_answers: Stores user answers (id, exam_id, question_id, user_answer, confidence)
    - users: User accounts (id, email, password_hash, created_at, email_verified)
    - sessions: Active sessions (id, user_id, token_hash, created_at, expires_at, revoked)
    
    Side effects:
        - Creates tables if they don't exist
        - Populates questions table with 10 sample questions
    
    Safe to call multiple times (uses IF NOT EXISTS).
    Called by: app/main.py on startup
    """
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Determine SQL dialect based on database type
        if DATABASE_URL:
            # PostgreSQL syntax
            id_type = "SERIAL PRIMARY KEY"
            uuid_type = "UUID PRIMARY KEY DEFAULT gen_random_uuid()"
            json_type = "JSONB"
            timestamp_type = "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
            text_type = "TEXT"
        else:
            # SQLite syntax
            id_type = "INTEGER PRIMARY KEY AUTOINCREMENT"
            uuid_type = "TEXT PRIMARY KEY"  # Store UUID as TEXT in SQLite
            json_type = "TEXT"
            timestamp_type = "TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
            text_type = "TEXT"
        
        # Users table
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS users (
                id {uuid_type if not DATABASE_URL else 'UUID PRIMARY KEY DEFAULT gen_random_uuid()'},
                email {text_type} NOT NULL UNIQUE,
                password_hash {text_type} NOT NULL,
                created_at {timestamp_type},
                email_verified BOOLEAN DEFAULT FALSE,
                is_active BOOLEAN DEFAULT TRUE
            )
        """)
        
        # Create case-insensitive email index
        if DATABASE_URL:
            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_lower 
                ON users (LOWER(email))
            """)
        else:
            cursor.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_lower 
                ON users (email COLLATE NOCASE)
            """)
        
        # Sessions table
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS sessions (
                id {uuid_type if not DATABASE_URL else 'UUID PRIMARY KEY DEFAULT gen_random_uuid()'},
                user_id {text_type if not DATABASE_URL else 'UUID'} NOT NULL,
                token_hash {text_type} NOT NULL UNIQUE,
                created_at {timestamp_type},
                expires_at TIMESTAMP NOT NULL,
                revoked BOOLEAN DEFAULT FALSE,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Create index on token_hash for fast lookup
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_token_hash 
            ON sessions (token_hash)
        """)
        
        # Create index on user_id for session cleanup
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_sessions_user_id
            ON sessions (user_id)
        """)

        # One-time tokens sent by email (purpose 'password_reset' or
        # 'email_verification'). Only the SHA-256 hash of each token is stored.
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS auth_tokens (
                id {uuid_type if not DATABASE_URL else 'UUID PRIMARY KEY DEFAULT gen_random_uuid()'},
                user_id {text_type if not DATABASE_URL else 'UUID'} NOT NULL,
                token_hash {text_type} NOT NULL UNIQUE,
                purpose {text_type} NOT NULL,
                created_at {timestamp_type},
                expires_at TIMESTAMP NOT NULL,
                used_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_auth_tokens_user_purpose
            ON auth_tokens (user_id, purpose)
        """)

        # Question bank table
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS questions (
                id {id_type},
                question_text TEXT NOT NULL,
                options {json_type} NOT NULL,
                correct_answer INTEGER NOT NULL,
                unit TEXT,
                unit_name TEXT,
                topic TEXT,
                explanation TEXT,
                choices_json TEXT,
                review_json TEXT,
                created_at {timestamp_type}
            )
        """)
        
        # Migration: Add choices_json and review_json columns if they don't exist
        if DATABASE_URL:
            # PostgreSQL: Check and add columns
            cursor.execute("""
                DO $$ 
                BEGIN 
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name='questions' AND column_name='topic'
                    ) THEN
                        ALTER TABLE questions ADD COLUMN topic TEXT;
                    END IF;
                    
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name='questions' AND column_name='explanation'
                    ) THEN
                        ALTER TABLE questions ADD COLUMN explanation TEXT;
                    END IF;
                    
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name='questions' AND column_name='choices_json'
                    ) THEN
                        ALTER TABLE questions ADD COLUMN choices_json TEXT;
                    END IF;
                    
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name='questions' AND column_name='review_json'
                    ) THEN
                        ALTER TABLE questions ADD COLUMN review_json TEXT;
                    END IF;
                END $$;
            """)
        else:
            # SQLite: Check if columns exist
            cursor.execute("PRAGMA table_info(questions)")
            columns = [row[1] if isinstance(row, tuple) else row['name'] for row in cursor.fetchall()]
            
            if 'topic' not in columns:
                cursor.execute("ALTER TABLE questions ADD COLUMN topic TEXT")
            if 'explanation' not in columns:
                cursor.execute("ALTER TABLE questions ADD COLUMN explanation TEXT")
            if 'choices_json' not in columns:
                cursor.execute("ALTER TABLE questions ADD COLUMN choices_json TEXT")
            if 'review_json' not in columns:
                cursor.execute("ALTER TABLE questions ADD COLUMN review_json TEXT")

        # Migration: study assessments (assessment = "pretest"; NULL for the
        # practice bank) and the item's pair id from the assessment file
        for column in ("assessment", "item_ref"):
            if DATABASE_URL:
                cursor.execute(f"ALTER TABLE questions ADD COLUMN IF NOT EXISTS {column} TEXT")
            else:
                cursor.execute("PRAGMA table_info(questions)")
                existing = [row[1] for row in cursor.fetchall()]
                if column not in existing:
                    cursor.execute(f"ALTER TABLE questions ADD COLUMN {column} TEXT")
        
        # Exams table (with user_id for authenticated users)
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS exams (
                id {id_type},
                question_ids {json_type} NOT NULL,
                created_at {timestamp_type},
                completed_at TIMESTAMP,
                score INTEGER,
                predicted_score INTEGER,
                user_id {text_type if not DATABASE_URL else 'UUID'},
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Migration: Add user_id column if it doesn't exist (for existing deployments)
        if DATABASE_URL:
            # PostgreSQL: Check and add column
            cursor.execute("""
                DO $$ 
                BEGIN 
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name='exams' AND column_name='user_id'
                    ) THEN
                        ALTER TABLE exams ADD COLUMN user_id UUID;
                    END IF;
                END $$;
            """)
        else:
            # SQLite: Check if column exists
            cursor.execute("PRAGMA table_info(exams)")
            columns = [row[1] if isinstance(row, tuple) else row['name'] for row in cursor.fetchall()]
            if 'user_id' not in columns:
                cursor.execute("ALTER TABLE exams ADD COLUMN user_id TEXT")
        
        # Migration: Add predicted_score column (exam-level score prediction)
        if DATABASE_URL:
            cursor.execute("""
                DO $$ 
                BEGIN 
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name='exams' AND column_name='predicted_score'
                    ) THEN
                        ALTER TABLE exams ADD COLUMN predicted_score INTEGER;
                    END IF;
                END $$;
            """)
        else:
            cursor.execute("PRAGMA table_info(exams)")
            columns = [row[1] if isinstance(row, tuple) else row['name'] for row in cursor.fetchall()]
            if 'predicted_score' not in columns:
                cursor.execute("ALTER TABLE exams ADD COLUMN predicted_score INTEGER")
        
        # Migration: Add is_guided column (exam taken as the guided first practice)
        if DATABASE_URL:
            cursor.execute("""
                DO $$ 
                BEGIN 
                    IF NOT EXISTS (
                        SELECT 1 FROM information_schema.columns 
                        WHERE table_name='exams' AND column_name='is_guided'
                    ) THEN
                        ALTER TABLE exams ADD COLUMN is_guided INTEGER NOT NULL DEFAULT 0;
                    END IF;
                END $$;
            """)
        else:
            cursor.execute("PRAGMA table_info(exams)")
            columns = [row[1] if isinstance(row, tuple) else row['name'] for row in cursor.fetchall()]
            if 'is_guided' not in columns:
                cursor.execute("ALTER TABLE exams ADD COLUMN is_guided INTEGER NOT NULL DEFAULT 0")
        
        # Migration: Add calibration_enabled column. 1 = the exam asks for
        # confidence ratings and score/topic predictions; 0 = questions only.
        # Chosen when the exam is generated and fixed for that exam. Existing
        # exams were all taken with calibration, so the default is 1.
        if DATABASE_URL:
            cursor.execute(
                "ALTER TABLE exams ADD COLUMN IF NOT EXISTS calibration_enabled INTEGER NOT NULL DEFAULT 1"
            )
        else:
            cursor.execute("PRAGMA table_info(exams)")
            if 'calibration_enabled' not in [row[1] for row in cursor.fetchall()]:
                cursor.execute("ALTER TABLE exams ADD COLUMN calibration_enabled INTEGER NOT NULL DEFAULT 1")
        
        # Create index on user_id for exam history queries
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_exams_user_id 
            ON exams (user_id)
        """)

        # Migration: study assessment attempts (assessment = "pretest"; NULL for
        # practice). The unique index allows one attempt per participant per
        # assessment, so a double click or two tabs can't create a second one.
        if DATABASE_URL:
            cursor.execute("ALTER TABLE exams ADD COLUMN IF NOT EXISTS assessment TEXT")
        else:
            cursor.execute("PRAGMA table_info(exams)")
            if 'assessment' not in [row[1] for row in cursor.fetchall()]:
                cursor.execute("ALTER TABLE exams ADD COLUMN assessment TEXT")
        cursor.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_exams_user_assessment
            ON exams (user_id, assessment) WHERE assessment IS NOT NULL
        """)
        
        # Exam answers table
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS exam_answers (
                id {id_type},
                exam_id INTEGER NOT NULL,
                question_id INTEGER NOT NULL,
                user_answer INTEGER,
                confidence INTEGER,
                FOREIGN KEY (exam_id) REFERENCES exams (id),
                FOREIGN KEY (question_id) REFERENCES questions (id)
            )
        """)
        
        # Topic-level predictions: before answering, the student predicts how many
        # questions from each unit (topic) in the exam they will get right
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS exam_topic_predictions (
                id {id_type},
                exam_id INTEGER NOT NULL,
                unit TEXT NOT NULL,
                predicted_correct INTEGER NOT NULL,
                created_at {timestamp_type},
                UNIQUE (exam_id, unit),
                FOREIGN KEY (exam_id) REFERENCES exams (id)
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_exam_topic_predictions_exam_id
            ON exam_topic_predictions (exam_id)
        """)

        # Student-written notes on a completed exam's results. Each note belongs to
        # one exam attempt and has at most one association: general, accuracy,
        # calibration, a topic (association_id = the unit), or a question
        # (association_id = questions.id as text).
        # Timestamps are ISO-8601 UTC strings so both databases return them unchanged.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exam_notes (
                id TEXT PRIMARY KEY,
                exam_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                association_type TEXT NOT NULL DEFAULT 'general',
                association_id TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (exam_id) REFERENCES exams (id)
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_exam_notes_exam_id
            ON exam_notes (exam_id)
        """)

        # Onboarding progress, one row per user: tour status, tips already shown,
        # checklist items done. Stored as JSON text so both databases read it the same way.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_onboarding (
                user_id TEXT PRIMARY KEY,
                state_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Study consent decisions, append-only: every agree/decline is kept with the
        # version of the participant information shown, and the latest row is the
        # participant's current decision. optional_json maps optional consent ids
        # to true/false. Timestamps are ISO-8601 UTC strings set by the server.
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS study_consents (
                id {id_type},
                user_id TEXT NOT NULL,
                consent_version TEXT NOT NULL,
                decision TEXT NOT NULL,
                optional_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_study_consents_user_id
            ON study_consents (user_id)
        """)

        # Study background survey: one submission per participant per survey.
        # responses_json maps the survey's question ids to the chosen option
        # values; survey_version identifies the survey file it answered (see
        # app/study.py). Resubmitting replaces the row, so there are never duplicates.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS study_survey_responses (
                user_id TEXT NOT NULL,
                survey_id TEXT NOT NULL,
                survey_version TEXT NOT NULL,
                responses_json TEXT NOT NULL,
                submitted_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                PRIMARY KEY (user_id, survey_id)
            )
        """)

        # Check if questions need to be loaded or reloaded
        cursor.execute("SELECT COUNT(*) as count FROM questions")
        count_result = cursor.fetchone()
        
        # Handle different return types for SQLite vs PostgreSQL
        if DATABASE_URL:
            # PostgreSQL with RealDictCursor returns dict
            question_count = count_result['count']
        else:
            # SQLite returns tuple-like Row
            question_count = count_result[0]
        
        # Check if existing questions have the new format (choices_json populated)
        needs_reload = False
        if question_count > 0:
            cursor.execute("SELECT choices_json FROM questions LIMIT 1")
            sample = cursor.fetchone()
            if DATABASE_URL:
                choices_json = sample['choices_json'] if sample else None
            else:
                choices_json = sample[0] if sample else None
            
            # If choices_json is NULL or empty, we have old-format questions
            if not choices_json:
                print("Detected old question format, reloading with StatCal questions...")
                needs_reload = True
                # Clear old data (must delete in order due to foreign keys)
                print("Clearing exam_answers...")
                cursor.execute("DELETE FROM exam_answers")
                cursor.execute("DELETE FROM exam_notes")
                print("Clearing exams...")
                cursor.execute("DELETE FROM exams")
                print("Clearing questions...")
                cursor.execute("DELETE FROM questions")
                conn.commit()
                question_count = 0
        
        # Load any exam-question files whose unit isn't in the bank yet
        _load_exam_question_files(cursor)
        _load_assessment_files(cursor)
        conn.commit()
        
        # Verify questions were loaded
        cursor.execute("SELECT COUNT(*) as count FROM questions")
        count_result = cursor.fetchone()
        if DATABASE_URL:
            question_count = count_result['count']
        else:
            question_count = count_result[0]
            
        # Fallback: Populate with basic sample questions if StatCal load failed
        if question_count < 10:
            # Populate with sample questions
            sample_questions = [
                {
                    "question": "What is the capital of France?",
                    "options": ["London", "Berlin", "Paris", "Madrid"],
                    "correct": 2
                },
                {
                    "question": "What is 2 + 2?",
                    "options": ["3", "4", "5", "6"],
                    "correct": 1
                },
                {
                    "question": "Which planet is known as the Red Planet?",
                    "options": ["Venus", "Mars", "Jupiter", "Saturn"],
                    "correct": 1
                },
                {
                    "question": "What is the largest ocean on Earth?",
                    "options": ["Atlantic", "Indian", "Arctic", "Pacific"],
                    "correct": 3
                },
                {
                    "question": "Who wrote 'Romeo and Juliet'?",
                    "options": ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"],
                    "correct": 1
                },
                {
                    "question": "What is the chemical symbol for water?",
                    "options": ["H2O", "CO2", "O2", "NaCl"],
                    "correct": 0
                },
                {
                    "question": "How many continents are there?",
                    "options": ["5", "6", "7", "8"],
                    "correct": 2
                },
                {
                    "question": "What is the speed of light in vacuum (approximately)?",
                    "options": ["300,000 km/s", "150,000 km/s", "450,000 km/s", "600,000 km/s"],
                    "correct": 0
                },
                {
                    "question": "Which language is primarily spoken in Brazil?",
                    "options": ["Spanish", "Portuguese", "French", "English"],
                    "correct": 1
                },
                {
                    "question": "What year did World War II end?",
                    "options": ["1943", "1944", "1945", "1946"],
                    "correct": 2
                }
            ]
            
            for q in sample_questions:
                # Handle JSON serialization for both databases
                options_json = json.dumps(q["options"]) if not DATABASE_URL else q["options"]
                
                if DATABASE_URL:
                    # PostgreSQL: Use JSONB type directly
                    cursor.execute(
                        "INSERT INTO questions (question_text, options, correct_answer) VALUES (%s, %s, %s)",
                        (q["question"], json.dumps(q["options"]), q["correct"])
                    )
                else:
                    # SQLite: Store JSON as TEXT
                    cursor.execute(
                        "INSERT INTO questions (question_text, options, correct_answer) VALUES (?, ?, ?)",
                        (q["question"], json.dumps(q["options"]), q["correct"])
                    )


def get_available_units() -> List[Dict]:
    """
    List the units (topics) in the question bank with their question counts.

    Returns:
        [{"unit": "1", "unit_name": "Analyzing Categorical Data", "count": 20}, ...]
        sorted by unit number. Questions without a unit are excluded.

    Used by: services.py get_topics() / start_exam() validation
    """
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT unit, MAX(unit_name) as unit_name, COUNT(*) as count "
            "FROM questions WHERE unit IS NOT NULL AND unit <> '' AND assessment IS NULL GROUP BY unit"
        )
        rows = cursor.fetchall()

    units = [
        {"unit": row["unit"], "unit_name": row["unit_name"], "count": row["count"]}
        for row in rows
    ]

    def sort_key(u):
        return (0, int(u["unit"]), "") if u["unit"].isdigit() else (1, 0, u["unit"])

    return sorted(units, key=sort_key)


def get_random_questions(count: int = 5, units: Optional[List[str]] = None) -> List[Dict]:
    """
    Retrieve random questions from the question bank.
    
    Args:
        count: Number of questions to retrieve (default 5)
        units: Optional list of units to draw from (e.g. ["1", "6"]).
               None means all units.
    
    Returns:
        List of question dictionaries with id, question_text, options, unit info.
        May be shorter than count if the selected units have fewer questions.
        Does NOT include correct_answer (security: revealed only after submission).
    
    Used by: services.py start_exam()
    
    Note: Uses RANDOM() for randomization (works in both SQLite and PostgreSQL)
    """
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Use appropriate parameter placeholder
        placeholder = "%s" if DATABASE_URL else "?"
        
        # Practice draws only from the practice bank, never from study assessments
        where = "WHERE assessment IS NULL "
        params: list = []
        if units is not None:
            if not units:
                return []
            where += f"AND unit IN ({', '.join([placeholder] * len(units))}) "
            params.extend(str(u) for u in units)
        params.append(count)
        
        cursor.execute(
            "SELECT id, question_text, options, unit, unit_name, choices_json, review_json "
            f"FROM questions {where}ORDER BY RANDOM() LIMIT {placeholder}",
            tuple(params)
        )
        rows = cursor.fetchall()
        
        questions = []
        for row in rows:
            # Convert to dict for uniform access
            if DATABASE_URL:
                row_dict = dict(row)
            else:
                # SQLite Row object - convert to dict manually
                row_dict = {key: row[key] for key in row.keys()}
            
            # Parse JSON if needed (PostgreSQL returns dict, SQLite returns string)
            options = row_dict["options"]
            if isinstance(options, str):
                options = json.loads(options)
            
            # Parse choices_json and review_json
            choices = row_dict.get("choices_json")
            if choices:
                if isinstance(choices, str):
                    choices = json.loads(choices)
            
            review = row_dict.get("review_json")
            if review:
                if isinstance(review, str):
                    review = json.loads(review)
            
            questions.append({
                "id": row_dict["id"],
                "question_text": row_dict["question_text"],
                "options": options,
                "unit": row_dict.get("unit"),
                "unit_name": row_dict.get("unit_name"),
                "choices": choices,  # New: Rich choice data with explanations
                "review": review     # New: Review metadata
            })
        
        return questions


def get_assessment_questions(assessment: str) -> List[Dict]:
    """
    A study assessment's questions in the order participants see them, for
    answering: id, question_text, options, unit, unit_name only. Choices,
    explanations and correct answers are left out until the attempt is submitted.

    Used by: study.py start_pretest()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT id, question_text, options, unit, unit_name FROM questions "
            f"WHERE assessment = {placeholder} ORDER BY id",
            (assessment,)
        )
        questions = []
        for row in cursor.fetchall():
            options = row["options"]
            questions.append({
                "id": row["id"],
                "question_text": row["question_text"],
                "options": json.loads(options) if isinstance(options, str) else options,
                "unit": row["unit"],
                "unit_name": row["unit_name"],
            })
        return questions


def get_assessment_exam(user_id: str, assessment: str) -> Optional[Dict]:
    """
    The participant's attempt at a study assessment, or None if not started.

    Returns:
        {"id", "question_ids": [int, ...], "created_at", "completed_at"}

    Used by: study.py (pre-test status, start/resume, onboarding checks)
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT id, question_ids, created_at, completed_at FROM exams "
            f"WHERE user_id = {placeholder} AND assessment = {placeholder}",
            (str(user_id), assessment)
        )
        row = cursor.fetchone()
        if not row:
            return None
        question_ids = row["question_ids"]
        return {
            "id": row["id"],
            "question_ids": json.loads(question_ids) if isinstance(question_ids, str) else question_ids,
            "created_at": str(row["created_at"]) if row["created_at"] is not None else None,
            "completed_at": str(row["completed_at"]) if row["completed_at"] is not None else None,
        }


def create_exam(question_ids: List[int], user_id: str = None, is_guided: bool = False,
                assessment: Optional[str] = None, calibration_enabled: bool = True) -> int:
    """
    Create a new exam instance.
    
    Args:
        question_ids: List of question IDs for this exam
        user_id: Optional user ID to link exam to (None for anonymous)
        is_guided: True when the exam is the guided first practice (onboarding tour)
        assessment: Study assessment name (e.g. "pretest"); None for practice.
                    A second attempt for the same user raises the database's
                    integrity error (unique index idx_exams_user_assessment).
        calibration_enabled: False for an exam with no confidence ratings or
                    predictions (questions only)
    
    Returns:
        The newly created exam ID
    
    Side effects:
        Inserts row into exams table with current timestamp and optional user_id
    
    Used by: services.py start_exam()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Use appropriate parameter placeholder
        placeholder = "%s" if DATABASE_URL else "?"
        
        guided = 1 if is_guided else 0
        calibration = 1 if calibration_enabled else 0
        if user_id:
            cursor.execute(
                f"INSERT INTO exams (question_ids, user_id, is_guided, assessment, calibration_enabled) "
                f"VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})",
                (json.dumps(question_ids), user_id, guided, assessment, calibration)
            )
        else:
            cursor.execute(
                f"INSERT INTO exams (question_ids, is_guided, calibration_enabled) "
                f"VALUES ({placeholder}, {placeholder}, {placeholder})",
                (json.dumps(question_ids), guided, calibration)
            )
        
        # Get last inserted ID (different for SQLite vs PostgreSQL)
        if DATABASE_URL:
            cursor.execute("SELECT lastval() as id")
            result = cursor.fetchone()
            return result['id']
        else:
            return cursor.lastrowid


def save_exam_answers(exam_id: int, answers: Dict[int, int], confidence: Dict[int, int] = None):
    """
    Save user answers and confidence ratings for an exam.
    
    Args:
        exam_id: The exam instance ID
        answers: Dictionary mapping question_id -> user_answer_index
        confidence: Dictionary mapping question_id -> confidence (1=Confident, 0=Not Confident)
    
    Side effects:
        Inserts rows in exam_answers table (one per question)
    
    Used by: services.py submit_exam()
    
    Note: Does not validate answers against questions (handled by services layer)
    """
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Use appropriate parameter placeholder
        placeholder = "%s" if DATABASE_URL else "?"
        placeholders = ", ".join([placeholder] * 4)
        
        for question_id, user_answer in answers.items():
            conf_value = confidence.get(question_id) if confidence else None
            cursor.execute(
                f"INSERT INTO exam_answers (exam_id, question_id, user_answer, confidence) VALUES ({placeholders})",
                (exam_id, question_id, user_answer, conf_value)
            )


def get_exam_with_answers(exam_id: int) -> Optional[Dict]:
    """
    Retrieve exam details including user answers, confidence, and correct answers.
    
    Args:
        exam_id: The exam instance ID
    
    Returns:
        Dictionary containing:
        - exam_id: The exam ID
        - questions: Dict of question_id -> {question_text, options, correct_answer}
        - user_answers: Dict of question_id -> user_answer_index
        - user_confidence: Dict of question_id -> confidence (1=Confident, 0=Not Confident)
        - score: Final score (may be None if not yet submitted)
        - calibration_enabled: False for an exam taken without confidence ratings
        - completed_at: Completion timestamp (may be None)
        
        Returns None if exam not found.
    
    Used by: services.py get_exam_results()
    
    Note: Includes correct answers (safe after submission)
    """
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Use appropriate parameter placeholder
        placeholder = "%s" if DATABASE_URL else "?"
        
        # Get exam metadata
        cursor.execute(f"SELECT * FROM exams WHERE id = {placeholder}", (exam_id,))
        exam_row = cursor.fetchone()
        
        if not exam_row:
            return None
        
        # Convert to dict for uniform access
        if DATABASE_URL:
            exam_dict = dict(exam_row)
        else:
            exam_dict = {key: exam_row[key] for key in exam_row.keys()}
        
        # Parse question_ids
        question_ids_json = exam_dict["question_ids"]
        if isinstance(question_ids_json, str):
            question_ids = json.loads(question_ids_json)
        else:
            question_ids = question_ids_json
        
        # Get questions with correct answers
        placeholders = ",".join([placeholder] * len(question_ids))
        cursor.execute(
            f"SELECT id, question_text, options, correct_answer, unit, unit_name, choices_json, review_json FROM questions WHERE id IN ({placeholders})",
            question_ids
        )
        question_rows = cursor.fetchall()
        
        questions = {}
        for row in question_rows:
            # Convert to dict for uniform access
            if DATABASE_URL:
                row_dict = dict(row)
            else:
                row_dict = {key: row[key] for key in row.keys()}
            
            # Parse options if needed
            options = row_dict["options"]
            if isinstance(options, str):
                options = json.loads(options)
            
            # Parse choices_json and review_json
            choices = row_dict.get("choices_json")
            if choices:
                if isinstance(choices, str):
                    choices = json.loads(choices)
            
            review = row_dict.get("review_json")
            if review:
                if isinstance(review, str):
                    review = json.loads(review)
            
            questions[row_dict["id"]] = {
                "question_text": row_dict["question_text"],
                "options": options,
                "correct_answer": row_dict["correct_answer"],
                "unit": row_dict.get("unit"),
                "unit_name": row_dict.get("unit_name"),
                "choices": choices,  # New: Rich choice data with explanations
                "review": review     # New: Review metadata
            }
        
        # Get user answers and confidence
        cursor.execute(
            f"SELECT question_id, user_answer, confidence FROM exam_answers WHERE exam_id = {placeholder}",
            (exam_id,)
        )
        answer_rows = cursor.fetchall()
        
        user_answers = {}
        user_confidence = {}
        for row in answer_rows:
            # Convert to dict for uniform access
            if DATABASE_URL:
                row_dict = dict(row)
            else:
                row_dict = {key: row[key] for key in row.keys()}
            user_answers[row_dict["question_id"]] = row_dict["user_answer"]
            user_confidence[row_dict["question_id"]] = row_dict["confidence"]
        
        return {
            "exam_id": exam_id,
            "questions": questions,
            "user_answers": user_answers,
            "user_confidence": user_confidence,
            "score": exam_dict["score"],
            "predicted_score": exam_dict.get("predicted_score"),
            "topic_predictions": _fetch_topic_predictions(cursor, exam_id),
            "calibration_enabled": _calibration_flag(exam_dict.get("calibration_enabled")),
            "completed_at": exam_dict["completed_at"]
        }


def _calibration_flag(value) -> bool:
    """An exams.calibration_enabled value as a bool (NULL counts as on, the column's default)."""
    return value is None or bool(value)


def _fetch_topic_predictions(cursor, exam_id: int) -> Dict[str, int]:
    """Read an exam's topic predictions as {unit: predicted_correct} using an open cursor."""
    placeholder = "%s" if DATABASE_URL else "?"
    cursor.execute(
        f"SELECT unit, predicted_correct FROM exam_topic_predictions WHERE exam_id = {placeholder}",
        (exam_id,)
    )
    return {str(row["unit"]): row["predicted_correct"] for row in cursor.fetchall()}


def save_topic_predictions(exam_id: int, predictions: Dict[str, int]):
    """
    Store an exam's topic-level predictions, replacing any saved earlier.
    
    Args:
        exam_id: The exam instance ID
        predictions: {unit: predicted number correct for that unit}
    
    Used by: services.py save_topic_predictions()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"DELETE FROM exam_topic_predictions WHERE exam_id = {placeholder}",
            (exam_id,)
        )
        for unit, predicted in predictions.items():
            cursor.execute(
                f"INSERT INTO exam_topic_predictions (exam_id, unit, predicted_correct) "
                f"VALUES ({placeholder}, {placeholder}, {placeholder})",
                (exam_id, str(unit), predicted)
            )


def get_topic_predictions(exam_id: int) -> Dict[str, int]:
    """
    Get an exam's topic-level predictions as {unit: predicted_correct}.
    Empty dict if none were made.
    """
    with get_db() as conn:
        return _fetch_topic_predictions(conn.cursor(), exam_id)


def update_exam_score(exam_id: int, score: int, predicted_score: int = None):
    """
    Update exam with final score, predicted score, and completion time.
    
    Args:
        exam_id: The exam instance ID
        score: Final score (number of correct answers)
        predicted_score: Student's exam-level prediction of number correct (optional)
    
    Side effects:
        Updates exams table with score and completed_at timestamp
    
    Used by: services.py submit_exam()
    
    Note: Completion time is set to current time, not provided by client
    """
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Use appropriate parameter placeholder
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"UPDATE exams SET score = {placeholder}, predicted_score = {placeholder}, "
            f"completed_at = {placeholder} WHERE id = {placeholder}",
            (score, predicted_score, datetime.now().isoformat(), exam_id)
        )


# ============================================================================
# Assessment Notes
# ============================================================================

_NOTE_COLUMNS = "id, exam_id, content, association_type, association_id, created_at, updated_at"


def get_exam_meta(exam_id: int) -> Optional[Dict]:
    """
    Lightweight exam lookup for ownership and validation checks.

    Returns:
        {"id", "user_id", "completed_at", "question_ids": [int, ...],
         "units": {unit, ...}, "assessment": "pretest" | None,
         "calibration_enabled": bool} or None if not found. "units" holds the non-empty
        units (topics) of the exam's questions.

    Used by: services.py note functions and submit_exam()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT id, user_id, completed_at, question_ids, assessment, calibration_enabled "
            f"FROM exams WHERE id = {placeholder}",
            (exam_id,)
        )
        row = cursor.fetchone()
        if not row:
            return None
        question_ids = row["question_ids"]
        if isinstance(question_ids, str):
            question_ids = json.loads(question_ids)
        units = set()
        if question_ids:
            cursor.execute(
                f"SELECT DISTINCT unit FROM questions WHERE id IN ({', '.join([placeholder] * len(question_ids))})",
                tuple(question_ids)
            )
            units = {str(r["unit"]) for r in cursor.fetchall() if r["unit"] not in (None, "")}
        return {
            "id": row["id"],
            "user_id": str(row["user_id"]) if row["user_id"] is not None else None,
            "completed_at": row["completed_at"],
            "question_ids": question_ids,
            "units": units,
            "assessment": row["assessment"],
            "calibration_enabled": _calibration_flag(row["calibration_enabled"]),
        }


def _note_row_to_dict(row) -> Dict:
    return {key: row[key] for key in
            ("id", "exam_id", "content", "association_type", "association_id", "created_at", "updated_at")}


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def create_exam_note(exam_id: int, content: str, association_type: str,
                     association_id: Optional[str]) -> Dict:
    """
    Insert a note for an exam attempt and return the stored row.

    Used by: services.py create_note()
    """
    note_id = uuid.uuid4().hex
    now = _utc_now()
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"INSERT INTO exam_notes ({_NOTE_COLUMNS}) VALUES ({', '.join([placeholder] * 7)})",
            (note_id, exam_id, content, association_type, association_id, now, now)
        )
    return {
        "id": note_id, "exam_id": exam_id, "content": content,
        "association_type": association_type, "association_id": association_id,
        "created_at": now, "updated_at": now,
    }


def get_exam_notes(exam_id: int) -> List[Dict]:
    """
    All notes for an exam attempt, oldest first.

    Used by: services.py list_notes()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT {_NOTE_COLUMNS} FROM exam_notes WHERE exam_id = {placeholder} "
            f"ORDER BY created_at, id",
            (exam_id,)
        )
        return [_note_row_to_dict(row) for row in cursor.fetchall()]


def get_exam_note(exam_id: int, note_id: str) -> Optional[Dict]:
    """One note, only if it belongs to the given exam attempt."""
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT {_NOTE_COLUMNS} FROM exam_notes WHERE id = {placeholder} AND exam_id = {placeholder}",
            (note_id, exam_id)
        )
        row = cursor.fetchone()
        return _note_row_to_dict(row) if row else None


def update_exam_note(exam_id: int, note_id: str, content: str, association_type: str,
                     association_id: Optional[str]) -> Optional[Dict]:
    """
    Replace a note's content and association. Returns the updated row, or None if
    the note doesn't exist for this exam.

    Used by: services.py update_note()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"UPDATE exam_notes SET content = {placeholder}, association_type = {placeholder}, "
            f"association_id = {placeholder}, updated_at = {placeholder} "
            f"WHERE id = {placeholder} AND exam_id = {placeholder}",
            (content, association_type, association_id, _utc_now(), note_id, exam_id)
        )
        if cursor.rowcount == 0:
            return None
    return get_exam_note(exam_id, note_id)


def delete_exam_note(exam_id: int, note_id: str) -> bool:
    """Delete a note. Returns False if it doesn't exist for this exam."""
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"DELETE FROM exam_notes WHERE id = {placeholder} AND exam_id = {placeholder}",
            (note_id, exam_id)
        )
        return cursor.rowcount > 0


# ============================================================================
# User Management Functions
# ============================================================================

def create_user(email: str, password_hash: str) -> str:
    """
    Create a new user account.
    
    Args:
        email: User email address (must be unique)
        password_hash: Argon2id password hash
    
    Returns:
        User UUID as string
    
    Raises:
        Exception if email already exists
    
    Used by: auth router register endpoint
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        # Generate UUID for SQLite (PostgreSQL does it automatically)
        user_id = str(uuid.uuid4()) if not DATABASE_URL else None
        
        try:
            if DATABASE_URL:
                # PostgreSQL: Let database generate UUID
                cursor.execute(
                    f"INSERT INTO users (email, password_hash) VALUES ({placeholder}, {placeholder}) RETURNING id",
                    (email.lower(), password_hash)
                )
                result = cursor.fetchone()
                return str(result['id'])
            else:
                # SQLite: Generate UUID manually
                cursor.execute(
                    f"INSERT INTO users (id, email, password_hash) VALUES ({placeholder}, {placeholder}, {placeholder})",
                    (user_id, email.lower(), password_hash)
                )
                return user_id
        except Exception as e:
            # Check if it's a duplicate email error
            error_msg = str(e).lower()
            if 'unique' in error_msg or 'duplicate' in error_msg:
                raise ValueError("Email already registered")
            raise


def get_user_by_email(email: str) -> Optional[Dict]:
    """
    Retrieve user by email address.
    
    Args:
        email: User email address (case-insensitive)
    
    Returns:
        User dict with id, email, password_hash, created_at, email_verified
        Returns None if user not found
    
    Used by: auth router login endpoint
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(
            f"SELECT id, email, password_hash, created_at, email_verified, is_active FROM users WHERE LOWER(email) = LOWER({placeholder})",
            (email,)
        )
        row = cursor.fetchone()
        
        if not row:
            return None
        
        # Convert to dict for uniform access
        if DATABASE_URL:
            return dict(row)
        else:
            return {key: row[key] for key in row.keys()}


def get_user_by_id(user_id: str) -> Optional[Dict]:
    """
    Retrieve user by ID.
    
    Args:
        user_id: User UUID
    
    Returns:
        User dict (without password_hash)
        Returns None if user not found
    
    Used by: session validation
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(
            f"SELECT id, email, created_at, email_verified, is_active FROM users WHERE id = {placeholder}",
            (user_id,)
        )
        row = cursor.fetchone()
        
        if not row:
            return None
        
        # Convert to dict for uniform access
        if DATABASE_URL:
            return dict(row)
        else:
            return {key: row[key] for key in row.keys()}


# ============================================================================
# Session Management Functions
# ============================================================================

def create_session(user_id: str, token_hash: str, expires_at: datetime) -> str:
    """
    Create a new user session.
    
    Args:
        user_id: User UUID
        token_hash: SHA-256 hash of session token
        expires_at: Session expiration timestamp
    
    Returns:
        Session UUID as string
    
    Used by: auth router login endpoint
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        # Generate UUID for SQLite (PostgreSQL does it automatically)
        session_id = str(uuid.uuid4()) if not DATABASE_URL else None
        
        if DATABASE_URL:
            # PostgreSQL: Let database generate UUID
            cursor.execute(
                f"INSERT INTO sessions (user_id, token_hash, expires_at) VALUES ({placeholder}, {placeholder}, {placeholder}) RETURNING id",
                (user_id, token_hash, expires_at.isoformat())
            )
            result = cursor.fetchone()
            return str(result['id'])
        else:
            # SQLite: Generate UUID manually
            cursor.execute(
                f"INSERT INTO sessions (id, user_id, token_hash, expires_at) VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder})",
                (session_id, user_id, token_hash, expires_at.isoformat())
            )
            return session_id


def get_session_by_token(token: str) -> Optional[Dict]:
    """
    Retrieve session by raw token.
    
    Args:
        token: Raw session token (will be hashed for lookup)
    
    Returns:
        Session dict with id, user_id, created_at, expires_at, revoked
        Returns None if session not found or invalid
    
    Used by: auth dependencies for validation
    """
    from app.auth import hash_token
    
    token_hash = hash_token(token)
    
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(
            f"SELECT id, user_id, token_hash, created_at, expires_at, revoked FROM sessions WHERE token_hash = {placeholder}",
            (token_hash,)
        )
        row = cursor.fetchone()
        
        if not row:
            return None
        
        # Convert to dict for uniform access
        if DATABASE_URL:
            return dict(row)
        else:
            return {key: row[key] for key in row.keys()}


def validate_session(token: str) -> Optional[Dict]:
    """
    Validate session token and return user data.
    
    Checks:
    - Session exists
    - Not revoked
    - Not expired
    - User is active
    
    Updates last_activity timestamp if valid.
    
    Args:
        token: Raw session token
    
    Returns:
        User dict if session valid, None otherwise
    
    Used by: get_current_user dependency
    """
    session = get_session_by_token(token)
    
    if not session:
        return None
    
    # Check if revoked
    if session['revoked']:
        return None
    
    # Check if expired
    expires_at = session['expires_at']
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    
    if datetime.now() >= expires_at:
        return None
    
    # Get user data
    user = get_user_by_id(session['user_id'])
    
    if not user or not user.get('is_active', True):
        return None
    
    # Update last activity
    update_session_activity(session['id'])
    
    return user


def update_session_activity(session_id: str):
    """
    Update session last_activity timestamp.
    
    Args:
        session_id: Session UUID
    
    Used by: validate_session
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(
            f"UPDATE sessions SET last_activity = {placeholder} WHERE id = {placeholder}",
            (datetime.now().isoformat(), session_id)
        )


def revoke_session(token: str):
    """
    Revoke a session (logout).
    
    Args:
        token: Raw session token
    
    Used by: auth router logout endpoint
    """
    from app.auth import hash_token
    
    token_hash = hash_token(token)
    
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(
            f"UPDATE sessions SET revoked = TRUE WHERE token_hash = {placeholder}",
            (token_hash,)
        )


def revoke_all_user_sessions(user_id: str):
    """
    Revoke all sessions for a user.
    
    Args:
        user_id: User UUID
    
    Used by: logout all devices, password change, etc.
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(
            f"UPDATE sessions SET revoked = TRUE WHERE user_id = {placeholder}",
            (user_id,)
        )


# ============================================================================
# Email Token Functions (password reset, email verification)
# ============================================================================

def create_auth_token(user_id: str, token_hash: str, purpose: str, expires_at: datetime):
    """
    Store a new one-time email token, cancelling the user's earlier unused
    tokens for the same purpose so only the newest link works.

    Args:
        user_id: User UUID
        token_hash: SHA-256 hash of the raw token (the raw token is only emailed)
        purpose: 'password_reset' or 'email_verification'
        expires_at: When the token stops working

    Used by: auth router forgot-password, register and resend-verification
    """
    with get_db() as conn:
        cursor = conn.cursor()
        p = "%s" if DATABASE_URL else "?"
        now = datetime.now().isoformat()

        cursor.execute(
            f"UPDATE auth_tokens SET used_at = {p} "
            f"WHERE user_id = {p} AND purpose = {p} AND used_at IS NULL",
            (now, user_id, purpose)
        )
        if DATABASE_URL:
            cursor.execute(
                f"INSERT INTO auth_tokens (user_id, token_hash, purpose, expires_at) "
                f"VALUES ({p}, {p}, {p}, {p})",
                (user_id, token_hash, purpose, expires_at.isoformat())
            )
        else:
            cursor.execute(
                f"INSERT INTO auth_tokens (id, user_id, token_hash, purpose, expires_at) "
                f"VALUES ({p}, {p}, {p}, {p}, {p})",
                (str(uuid.uuid4()), user_id, token_hash, purpose, expires_at.isoformat())
            )


def consume_auth_token(token_hash: str, purpose: str) -> Optional[str]:
    """
    Use up a one-time email token.

    Succeeds only if the token exists, has this purpose, has not expired and
    has not been used. The used_at check in the UPDATE makes this safe when two
    requests race with the same token: only one of them gets the user ID.

    Returns:
        The token's user ID, or None if the token is not valid
    """
    with get_db() as conn:
        cursor = conn.cursor()
        p = "%s" if DATABASE_URL else "?"

        cursor.execute(
            f"SELECT id, user_id, expires_at, used_at FROM auth_tokens "
            f"WHERE token_hash = {p} AND purpose = {p}",
            (token_hash, purpose)
        )
        row = cursor.fetchone()
        if not row or row['used_at'] is not None:
            return None

        expires_at = row['expires_at']
        if isinstance(expires_at, str):
            expires_at = datetime.fromisoformat(expires_at)
        if datetime.now() >= expires_at:
            return None

        cursor.execute(
            f"UPDATE auth_tokens SET used_at = {p} WHERE id = {p} AND used_at IS NULL",
            (datetime.now().isoformat(), row['id'])
        )
        if cursor.rowcount != 1:
            return None
        return str(row['user_id'])


def invalidate_auth_tokens(user_id: str, purpose: str):
    """Cancel all of a user's unused tokens for one purpose."""
    with get_db() as conn:
        cursor = conn.cursor()
        p = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"UPDATE auth_tokens SET used_at = {p} "
            f"WHERE user_id = {p} AND purpose = {p} AND used_at IS NULL",
            (datetime.now().isoformat(), user_id, purpose)
        )


def update_user_password(user_id: str, password_hash: str):
    """
    Replace a user's password hash.

    Callers should also revoke the user's sessions (see revoke_all_user_sessions).
    """
    with get_db() as conn:
        cursor = conn.cursor()
        p = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"UPDATE users SET password_hash = {p} WHERE id = {p}",
            (password_hash, user_id)
        )


def mark_email_verified(user_id: str):
    """Record that the user has proved they control their email address."""
    with get_db() as conn:
        cursor = conn.cursor()
        p = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"UPDATE users SET email_verified = TRUE WHERE id = {p}",
            (user_id,)
        )


def cleanup_expired_sessions():
    """
    Remove expired sessions from database.
    
    Should be called periodically (e.g., daily cron job).
    
    Returns:
        Number of sessions deleted
    """
    with get_db() as conn:
        cursor = conn.cursor()
        
        cursor.execute(
            "DELETE FROM sessions WHERE expires_at < ?",
            (datetime.now().isoformat(),)
        ) if not DATABASE_URL else cursor.execute(
            "DELETE FROM sessions WHERE expires_at < %s",
            (datetime.now().isoformat(),)
        )
        
        return cursor.rowcount


# ============================================================================
# Exam History Functions
# ============================================================================

def get_user_exams(user_id: str, limit: int = 50, offset: int = 0) -> List[Dict]:
    """
    Retrieve exam history for a user. Only submitted (completed) exams are
    included; in-progress exams never appear in history.
    
    Args:
        user_id: User UUID
        limit: Maximum number of exams to return (default 50)
        offset: Number of exams to skip (for pagination)
    
    Returns:
        List of exam dicts with:
        - id: Exam ID
        - created_at: Start timestamp
        - completed_at: Completion timestamp
        - score: Final score
        - total_questions: Number of questions in exam
        - percentage: Score percentage
        - is_guided: True for the guided first practice
        - calibration_enabled: False for an exam taken without confidence ratings
    
    Ordered by completed_at DESC (most recently completed first).
    
    Used by: services.py get_user_exam_history()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(f"""
            SELECT 
                id,
                question_ids,
                created_at,
                completed_at,
                score,
                predicted_score,
                is_guided,
                calibration_enabled,
                user_id
            FROM exams
            WHERE user_id = {placeholder} AND completed_at IS NOT NULL
              AND assessment IS NULL  -- study assessments (the pre-test) are never shown back
            ORDER BY completed_at DESC, id DESC
            LIMIT {placeholder} OFFSET {placeholder}
        """, (user_id, limit, offset))
        
        rows = cursor.fetchall()
        
        exams = []
        for row in rows:
            # Convert to dict
            if DATABASE_URL:
                row_dict = dict(row)
            else:
                row_dict = {key: row[key] for key in row.keys()}
            
            # Parse question_ids to get count
            question_ids_json = row_dict["question_ids"]
            if isinstance(question_ids_json, str):
                question_ids = json.loads(question_ids_json)
            else:
                question_ids = question_ids_json
            
            total_questions = len(question_ids)
            
            # Calculate percentage if completed
            percentage = None
            if row_dict["score"] is not None and total_questions > 0:
                percentage = round((row_dict["score"] / total_questions) * 100, 2)
            
            predicted_score = row_dict.get("predicted_score")
            predicted_percentage = None
            if predicted_score is not None and total_questions > 0:
                predicted_percentage = round((predicted_score / total_questions) * 100, 2)
            
            exams.append({
                "id": row_dict["id"],
                "created_at": row_dict["created_at"],
                "completed_at": row_dict["completed_at"],
                "score": row_dict["score"],
                "total_questions": total_questions,
                "percentage": percentage,
                "predicted_score": predicted_score,
                "predicted_percentage": predicted_percentage,
                "is_guided": bool(row_dict.get("is_guided")),
                "calibration_enabled": _calibration_flag(row_dict.get("calibration_enabled"))
            })
        
        return exams


def get_user_exam_count(user_id: str) -> int:
    """
    Get total number of completed exams for a user (matches get_user_exams).
    Study assessments (the pre-test) are left out, as in history; this also
    keeps them out of the onboarding checklist and tour counts.
    
    Args:
        user_id: User UUID
    
    Returns:
        Total number of completed exams
    
    Used by: Pagination logic
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        cursor.execute(
            f"SELECT COUNT(*) as count FROM exams WHERE user_id = {placeholder} "
            f"AND completed_at IS NOT NULL AND assessment IS NULL",
            (user_id,)
        )
        result = cursor.fetchone()
        
        if DATABASE_URL:
            return result['count']
        else:
            return result[0]


def get_user_exam_trends(user_id: str) -> List[Dict]:
    """
    Get time-series statistics for each completed exam.
    
    Args:
        user_id: User UUID
    
    Returns:
        List of dicts, one per exam, ordered chronologically:
        - exam_id: Exam ID
        - completed_at: Completion timestamp
        - exam_number: Sequential exam number (1, 2, 3...)
        - accuracy: Percentage correct for this exam
        - average_confidence: Average confidence for this exam
        - brier_score: Brier score for this exam
        - bias_score: Calibration bias for this exam
        - predicted_score: Exam-level predicted number correct (may be None)
        - predicted_percentage: Predicted score as percentage (may be None)
        - total_questions: Number of questions in exam
        - calibration_enabled: False for an exam taken without confidence ratings;
          its average_confidence, brier_score and bias_score are None
    
    Exam numbers count every exam, with or without calibration, so the
    accuracy and calibration charts line up exam by exam.
    
    Used by: Longitudinal tracking charts (Phase 3)
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        # Get all completed exams with their answers, ordered chronologically
        # Use LEFT JOIN for questions to handle orphaned data gracefully
        cursor.execute(f"""
            SELECT 
                e.id as exam_id,
                e.completed_at,
                e.predicted_score,
                e.calibration_enabled,
                ea.question_id,
                ea.user_answer,
                ea.confidence,
                q.correct_answer
            FROM exams e
            JOIN exam_answers ea ON e.id = ea.exam_id
            LEFT JOIN questions q ON ea.question_id = q.id
            WHERE e.user_id = {placeholder} AND e.completed_at IS NOT NULL
              AND e.assessment IS NULL  -- the pre-test is never shown back
            ORDER BY e.completed_at ASC, e.id ASC
        """, (user_id,))
        
        rows = cursor.fetchall()
        
        if not rows:
            return []
        
        # Group by exam and calculate per-exam statistics
        exams_data = {}
        
        for row in rows:
            if DATABASE_URL:
                row_dict = dict(row)
            else:
                row_dict = {key: row[key] for key in row.keys()}
            
            exam_id = row_dict["exam_id"]
            
            if exam_id not in exams_data:
                exams_data[exam_id] = {
                    "exam_id": exam_id,
                    "completed_at": row_dict["completed_at"],
                    "predicted_score": row_dict.get("predicted_score"),
                    "calibration_enabled": _calibration_flag(row_dict.get("calibration_enabled")),
                    "correct_count": 0,
                    "total_questions": 0,
                    "confidence_sum": 0,
                    "confidence_count": 0,
                    "brier_sum": 0,
                    "brier_count": 0,
                    "bias_sum": 0,
                    "bias_count": 0
                }
            
            exam_data = exams_data[exam_id]
            
            # Skip if question no longer exists (orphaned data)
            if row_dict["correct_answer"] is None:
                continue
            
            exam_data["total_questions"] += 1
            
            user_answer = row_dict["user_answer"]
            correct_answer = row_dict["correct_answer"]
            confidence = row_dict["confidence"]
            
            is_correct = (user_answer == correct_answer)
            if is_correct:
                exam_data["correct_count"] += 1
            
            # Calculate metrics if confidence provided
            if confidence is not None:
                confidence_prob = confidence / 100.0
                correctness = 1 if is_correct else 0
                
                exam_data["confidence_sum"] += confidence
                exam_data["confidence_count"] += 1
                exam_data["brier_sum"] += (confidence_prob - correctness) ** 2
                exam_data["brier_count"] += 1
                exam_data["bias_sum"] += (confidence_prob - correctness)
                exam_data["bias_count"] += 1
        
        # Convert to list and calculate final statistics
        trends = []
        exam_number = 1
        
        for exam_id in sorted(exams_data.keys(), key=lambda eid: exams_data[eid]["completed_at"]):
            exam_data = exams_data[exam_id]
            
            accuracy = (exam_data["correct_count"] / exam_data["total_questions"] * 100) if exam_data["total_questions"] > 0 else None
            average_confidence = (exam_data["confidence_sum"] / exam_data["confidence_count"]) if exam_data["confidence_count"] > 0 else None
            brier_score = (exam_data["brier_sum"] / exam_data["brier_count"]) if exam_data["brier_count"] > 0 else None
            bias_score = (exam_data["bias_sum"] / exam_data["bias_count"]) if exam_data["bias_count"] > 0 else None
            predicted_score = exam_data["predicted_score"]
            predicted_percentage = (predicted_score / exam_data["total_questions"] * 100) if (predicted_score is not None and exam_data["total_questions"] > 0) else None
            
            trends.append({
                "exam_id": exam_id,
                "completed_at": exam_data["completed_at"],
                "exam_number": exam_number,
                "accuracy": round(accuracy, 2) if accuracy is not None else None,
                "average_confidence": round(average_confidence, 2) if average_confidence is not None else None,
                "brier_score": round(brier_score, 3) if brier_score is not None else None,
                "bias_score": round(bias_score, 3) if bias_score is not None else None,
                "predicted_score": predicted_score,
                "predicted_percentage": round(predicted_percentage, 2) if predicted_percentage is not None else None,
                "total_questions": exam_data["total_questions"],
                "calibration_enabled": exam_data["calibration_enabled"]
            })
            exam_number += 1
        
        return trends


def get_user_statistics(user_id: str) -> Dict:
    """
    Calculate basic statistics for a user's completed exams.
    
    Args:
        user_id: User UUID
    
    Returns:
        Dictionary with:
        - total_exams: Total number of completed exams
        - total_questions: Total questions answered
        - correct_answers: Total correct answers
        - accuracy: Overall accuracy percentage
        - average_confidence: Average confidence across all questions
        - average_brier_score: Average Brier score
        - average_bias_score: Average bias score
        - calibrated_exams: Exams with confidence ratings, the ones the
          confidence, Brier and bias figures come from. Exams taken with
          calibration off count towards accuracy only.
    
    Used by: Statistics endpoints (Phase 3 prep)
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        
        # Get completed exams with their answers
        # Use LEFT JOIN for questions to handle orphaned data gracefully
        cursor.execute(f"""
            SELECT 
                e.id as exam_id,
                e.score,
                e.calibration_enabled,
                ea.question_id,
                ea.user_answer,
                ea.confidence,
                q.correct_answer
            FROM exams e
            JOIN exam_answers ea ON e.id = ea.exam_id
            LEFT JOIN questions q ON ea.question_id = q.id
            WHERE e.user_id = {placeholder} AND e.completed_at IS NOT NULL
              AND e.assessment IS NULL  -- the pre-test is never shown back
        """, (user_id,))
        
        rows = cursor.fetchall()
        
        if not rows:
            return {
                "total_exams": 0,
                "total_questions": 0,
                "correct_answers": 0,
                "accuracy": None,
                "average_confidence": None,
                "average_brier_score": None,
                "average_bias_score": None,
                "calibrated_exams": 0
            }
        
        # Process results
        exam_ids = set()
        calibrated_exam_ids = set()
        correct_count = 0
        confidence_sum = 0
        confidence_count = 0
        brier_sum = 0
        brier_count = 0
        bias_sum = 0
        bias_count = 0
        
        for row in rows:
            if DATABASE_URL:
                row_dict = dict(row)
            else:
                row_dict = {key: row[key] for key in row.keys()}
            
            exam_ids.add(row_dict["exam_id"])
            
            # Skip if question no longer exists (orphaned data)
            if row_dict["correct_answer"] is None:
                continue
            
            user_answer = row_dict["user_answer"]
            correct_answer = row_dict["correct_answer"]
            confidence = row_dict["confidence"]
            
            is_correct = (user_answer == correct_answer)
            if is_correct:
                correct_count += 1
            
            # Calculate metrics if confidence provided (only exams with
            # calibration on have ratings)
            if confidence is not None and _calibration_flag(row_dict.get("calibration_enabled")):
                calibrated_exam_ids.add(row_dict["exam_id"])
                confidence_sum += confidence
                confidence_count += 1
                
                # Brier score
                confidence_prob = confidence / 100.0
                correctness = 1 if is_correct else 0
                brier_sum += (confidence_prob - correctness) ** 2
                brier_count += 1
                
                # Bias score
                bias_sum += (confidence_prob - correctness)
                bias_count += 1
        
        total_questions = len(rows)
        accuracy = (correct_count / total_questions * 100) if total_questions > 0 else None
        average_confidence = (confidence_sum / confidence_count) if confidence_count > 0 else None
        average_brier = (brier_sum / brier_count) if brier_count > 0 else None
        average_bias = (bias_sum / bias_count) if bias_count > 0 else None
        
        return {
            "total_exams": len(exam_ids),
            "total_questions": total_questions,
            "correct_answers": correct_count,
            "accuracy": round(accuracy, 2) if accuracy is not None else None,
            "average_confidence": round(average_confidence, 1) if average_confidence is not None else None,
            "average_brier_score": round(average_brier, 3) if average_brier is not None else None,
            "average_bias_score": round(average_bias, 3) if average_bias is not None else None,
            "calibrated_exams": len(calibrated_exam_ids)
        }


# ============================================================================
# Onboarding progress
# ============================================================================

def get_onboarding_state(user_id: str) -> Optional[Dict]:
    """
    The user's saved onboarding state (a dict), or None if nothing is saved yet.

    Used by: services.py get_onboarding()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT state_json FROM user_onboarding WHERE user_id = {placeholder}",
            (str(user_id),)
        )
        row = cursor.fetchone()
        if not row:
            return None
        try:
            state = json.loads(row["state_json"])
        except (TypeError, ValueError):
            return None
        return state if isinstance(state, dict) else None


def save_onboarding_state(user_id: str, state: Dict) -> None:
    """
    Insert or replace the user's onboarding state.

    Used by: services.py update_onboarding()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"DELETE FROM user_onboarding WHERE user_id = {placeholder}",
            (str(user_id),)
        )
        cursor.execute(
            f"INSERT INTO user_onboarding (user_id, state_json, updated_at) "
            f"VALUES ({placeholder}, {placeholder}, {placeholder})",
            (str(user_id), json.dumps(state), _utc_now())
        )


def count_user_notes(user_id: str) -> int:
    """
    Number of notes the user has written across all of their exams.

    Used by: services.py get_onboarding() (the "Add a note" checklist item)
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT COUNT(*) as count FROM exam_notes n JOIN exams e ON n.exam_id = e.id "
            f"WHERE e.user_id = {placeholder}",
            (user_id,)
        )
        result = cursor.fetchone()
        return result['count'] if DATABASE_URL else result[0]


# ============================================================================
# Study: background survey
# ============================================================================

def get_survey_response(user_id: str, survey_id: str) -> Optional[Dict]:
    """
    The participant's saved survey submission, or None if they haven't submitted.

    Returns:
        {"survey_version", "responses": {question_id: value}, "submitted_at", "updated_at"}

    Used by: study.py get_survey()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT survey_version, responses_json, submitted_at, updated_at "
            f"FROM study_survey_responses WHERE user_id = {placeholder} AND survey_id = {placeholder}",
            (str(user_id), survey_id)
        )
        row = cursor.fetchone()
        if not row:
            return None
        return {
            "survey_version": row["survey_version"],
            "responses": json.loads(row["responses_json"]),
            "submitted_at": row["submitted_at"],
            "updated_at": row["updated_at"],
        }


def save_survey_response(user_id: str, survey_id: str, survey_version: str, responses: Dict) -> None:
    """
    Insert or replace the participant's survey submission. The first submission
    time is kept when a participant changes their answers.

    Used by: study.py submit_survey()
    """
    now = _utc_now()
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT submitted_at FROM study_survey_responses "
            f"WHERE user_id = {placeholder} AND survey_id = {placeholder}",
            (str(user_id), survey_id)
        )
        row = cursor.fetchone()
        submitted_at = row["submitted_at"] if row else now
        cursor.execute(
            f"DELETE FROM study_survey_responses WHERE user_id = {placeholder} AND survey_id = {placeholder}",
            (str(user_id), survey_id)
        )
        cursor.execute(
            f"INSERT INTO study_survey_responses "
            f"(user_id, survey_id, survey_version, responses_json, submitted_at, updated_at) "
            f"VALUES ({', '.join([placeholder] * 6)})",
            (str(user_id), survey_id, survey_version, json.dumps(responses), submitted_at, now)
        )


# ============================================================================
# Study: consent
# ============================================================================

def add_consent_record(user_id: str, version: str, decision: str, optional: Dict) -> None:
    """
    Append a consent decision ("agree" or "decline"). Earlier decisions are kept.

    Used by: study.py record_consent()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"INSERT INTO study_consents (user_id, consent_version, decision, optional_json, created_at) "
            f"VALUES ({', '.join([placeholder] * 5)})",
            (str(user_id), version, decision, json.dumps(optional), _utc_now())
        )


def get_latest_consent(user_id: str) -> Optional[Dict]:
    """
    The participant's most recent consent decision, or None.

    Returns:
        {"consent_version", "decision", "optional": {id: bool}, "created_at"}

    Used by: study.py consent_status()
    """
    with get_db() as conn:
        cursor = conn.cursor()
        placeholder = "%s" if DATABASE_URL else "?"
        cursor.execute(
            f"SELECT consent_version, decision, optional_json, created_at FROM study_consents "
            f"WHERE user_id = {placeholder} ORDER BY id DESC LIMIT 1",
            (str(user_id),)
        )
        row = cursor.fetchone()
        if not row:
            return None
        return {
            "consent_version": row["consent_version"],
            "decision": row["decision"],
            "optional": json.loads(row["optional_json"]),
            "created_at": row["created_at"],
        }
