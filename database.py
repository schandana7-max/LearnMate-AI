
import sqlite3
import hashlib
import secrets
import hmac

DATABASE_NAME = "learnmate.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


# ---------------------------------
# CREATE AND UPDATE DATABASE TABLES
# ---------------------------------

def create_tables():

    connection = get_connection()
    cursor = connection.cursor()

    # Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            role TEXT DEFAULT 'student',
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add role column if missing
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]

    if "role" not in columns:
        cursor.execute(
            "ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'student'"
        )

    # Chat history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Quiz records table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quiz_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            score INTEGER,
            total_questions INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Study plans table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT,
            study_hours REAL,
            goal TEXT,
            plan TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Add user_id to existing tables if missing
    for table in ["chat_history", "quiz_records", "study_plans"]:

        cursor.execute(f"PRAGMA table_info({table})")
        columns = [row[1] for row in cursor.fetchall()]

        if "user_id" not in columns:
            cursor.execute(
                f"ALTER TABLE {table} ADD COLUMN user_id INTEGER"
            )

    connection.commit()
    connection.close()


# ---------------------------------
# USER REGISTRATION AND LOGIN
# ---------------------------------

def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        310000
    )

    return salt.hex() + ":" + password_hash.hex()


def register_user(username, password):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        password_hash = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users (username, password_hash, role)
            VALUES (?, ?, ?)
            """,
            (username, password_hash, "student")
        )

        connection.commit()

        return True, "Registration successful!"

    except sqlite3.IntegrityError:

        return False, "Username already exists."

    finally:

        connection.close()


def verify_user(username, password):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT password_hash
        FROM users
        WHERE username = ?
        """,
        (username,)
    )

    record = cursor.fetchone()
    connection.close()

    if record is None:
        return False

    try:

        salt_hex, original_hash = record[0].split(":")
        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            310000
        ).hex()

        return hmac.compare_digest(original_hash, new_hash)

    except (ValueError, TypeError):
        return False


def get_user_id(username):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT id FROM users WHERE username = ?",
        (username,)
    )

    record = cursor.fetchone()
    connection.close()

    return record[0] if record else None


# ---------------------------------
# USER ROLE MANAGEMENT
# ---------------------------------

def get_user_role(username):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT role FROM users WHERE username = ?",
        (username,)
    )

    record = cursor.fetchone()
    connection.close()

    return record[0] if record else None


def get_all_students():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, username, created_at
        FROM users
        WHERE role = 'student'
        ORDER BY id DESC
    """)

    records = cursor.fetchall()
    connection.close()

    return records


def get_total_students():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM users WHERE role = 'student'"
    )

    total = cursor.fetchone()[0]
    connection.close()

    return total


# ---------------------------------
# CHAT HISTORY
# ---------------------------------

def save_chat(question, answer, user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO chat_history
        (question, answer, user_id)
        VALUES (?, ?, ?)
        """,
        (question, answer, user_id)
    )

    connection.commit()
    connection.close()


def get_chat_history(user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, question, answer, created_at
        FROM chat_history
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    records = cursor.fetchall()
    connection.close()

    return records


# ---------------------------------
# QUIZ RECORDS
# ---------------------------------

def save_quiz(subject, score, total_questions, user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO quiz_records
        (subject, score, total_questions, user_id)
        VALUES (?, ?, ?, ?)
        """,
        (subject, score, total_questions, user_id)
    )

    connection.commit()
    connection.close()


def get_quiz_history(user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, subject, score, total_questions, created_at
        FROM quiz_records
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    records = cursor.fetchall()
    connection.close()

    return records


def get_total_quizzes(user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM quiz_records WHERE user_id = ?",
        (user_id,)
    )

    total = cursor.fetchone()[0]
    connection.close()

    return total


# ---------------------------------
# STUDY PLANS
# ---------------------------------

def save_study_plan(
    subject, study_hours, goal, plan, user_id=None
):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO study_plans
        (subject, study_hours, goal, plan, user_id)
        VALUES (?, ?, ?, ?, ?)
        """,
        (subject, study_hours, goal, plan, user_id)
    )

    connection.commit()
    connection.close()


def get_study_plans(user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT id, subject, study_hours, goal, plan, created_at
        FROM study_plans
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user_id,)
    )

    records = cursor.fetchall()
    connection.close()

    return records


# ---------------------------------
# DASHBOARD STATISTICS
# ---------------------------------

def get_total_questions(user_id=None):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM chat_history WHERE user_id = ?",
        (user_id,)
    )

    total = cursor.fetchone()[0]
    connection.close()

    return total


def get_platform_total_quizzes():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM quiz_records")
    total = cursor.fetchone()[0]

    connection.close()
    return total


def get_platform_total_study_plans():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM study_plans")
    total = cursor.fetchone()[0]

    connection.close()
    return total


# ---------------------------------
# STUDENT ACTIVITY MONITORING
# ---------------------------------

def get_student_activity():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            u.id,
            u.username,
            u.created_at,

            (
                SELECT COUNT(*)
                FROM quiz_records q
                WHERE q.user_id = u.id
            ),

            (
                SELECT COUNT(*)
                FROM study_plans s
                WHERE s.user_id = u.id
            ),

            (
                SELECT COUNT(*)
                FROM chat_history c
                WHERE c.user_id = u.id
            )

        FROM users u
        WHERE u.role = 'student'
        ORDER BY u.id DESC
    """)

    records = cursor.fetchall()

    connection.close()

    return records
# =================================
# STUDENT PERFORMANCE LEADERBOARD
# =================================

def get_student_rankings():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            u.username,

            COUNT(q.id) AS total_quizzes,

            COALESCE(
                AVG(
                    CASE
                        WHEN q.total_questions > 0
                        THEN (q.score * 100.0 / q.total_questions)
                    END
                ),
                0
            ) AS average_percentage

        FROM users u

        LEFT JOIN quiz_records q
            ON u.id = q.user_id

        WHERE u.role = 'student'

        GROUP BY u.id, u.username

        ORDER BY average_percentage DESC
    """)

    rankings = cursor.fetchall()

    connection.close()

    return rankings
 


# ---------------------------------
# INITIALIZE DATABASE
# ---------------------------------

create_tables()

