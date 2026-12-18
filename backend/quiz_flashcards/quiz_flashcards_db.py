import sqlite3
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "users.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_quiz_flashcard_tables():

    with get_connection() as connection:

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS quizzes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic TEXT NOT NULL,
                resource_id INTEGER,
                title TEXT NOT NULL,
                questions TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS flashcards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic TEXT NOT NULL,
                resource_id INTEGER,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                quiz_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total_questions INTEGER NOT NULL,
                percentage REAL NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.commit()


def save_quiz(
    user_id: int,
    topic: str,
    resource_id,
    title: str,
    questions: str
):
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO quizzes (
                user_id,
                topic,
                resource_id,
                title,
                questions,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                topic,
                resource_id,
                title,
                questions,
                created_at
            )
        )

        connection.commit()

        return cursor.lastrowid


def save_flashcard(
    user_id: int,
    topic: str,
    resource_id,
    question: str,
    answer: str
):
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        cursor = connection.execute(
            """
            INSERT INTO flashcards (
                user_id,
                topic,
                resource_id,
                question,
                answer,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                topic,
                resource_id,
                question,
                answer,
                created_at
            )
        )

        connection.commit()

        return cursor.lastrowid


def get_quizzes(
    user_id: int,
    limit: int = 20
):
    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                id,
                topic,
                resource_id,
                title,
                questions,
                created_at
            FROM quizzes
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (
                user_id,
                limit
            )
        ).fetchall()

    return [dict(row) for row in rows]


def get_flashcards(
    user_id: int,
    limit: int = 50
):
    with get_connection() as connection:

        rows = connection.execute(
            """
            SELECT
                id,
                topic,
                resource_id,
                question,
                answer,
                created_at
            FROM flashcards
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (
                user_id,
                limit
            )
        ).fetchall()

    return [dict(row) for row in rows]

def save_quiz_attempt(
    user_id: int,
    quiz_id: int,
    score: int,
    total_questions: int
):
    created_at = datetime.now(timezone.utc).isoformat()

    percentage = (
        (score / total_questions) * 100
        if total_questions > 0
        else 0
    )

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO quiz_attempts
            (
                user_id,
                quiz_id,
                score,
                total_questions,
                percentage,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                quiz_id,
                score,
                total_questions,
                percentage,
                created_at
            )
        )

        connection.commit()

        return cursor.lastrowid

def get_quiz_attempts(user_id: int, limit: int = 20):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                qa.id,
                qa.quiz_id,
                q.topic,
                q.title,
                qa.score,
                qa.total_questions,
                qa.percentage,
                qa.created_at
            FROM quiz_attempts qa
            LEFT JOIN quizzes q
                ON qa.quiz_id = q.id
            WHERE qa.user_id = ?
            ORDER BY qa.id DESC
            LIMIT ?
            """,
            (user_id, limit)
        ).fetchall()

    return [dict(row) for row in rows]

def get_quiz_progress(user_id: int):
    with get_connection() as connection:

        summary = connection.execute(
            """
            SELECT
                COUNT(*) AS total_attempts,
                COALESCE(AVG(percentage), 0) AS average_score,
                COALESCE(MAX(percentage), 0) AS best_score,
                COALESCE(SUM(total_questions), 0) AS total_questions,
                COALESCE(SUM(score), 0) AS correct_answers
            FROM quiz_attempts
            WHERE user_id = ?
            """,
            (user_id,)
        ).fetchone()

    return {
        "total_attempts": summary["total_attempts"],
        "average_score": round(
            summary["average_score"], 2
        ),
        "best_score": round(
            summary["best_score"], 2
        ),
        "total_questions": summary["total_questions"],
        "correct_answers": summary["correct_answers"]
    }