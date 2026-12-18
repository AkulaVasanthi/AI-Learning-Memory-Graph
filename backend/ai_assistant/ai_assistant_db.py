import sqlite3
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "users.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_ai_assistant_tables():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS ai_conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.commit()


def save_conversation(
    user_id: int,
    question: str,
    answer: str
):
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO ai_conversations (
                user_id,
                question,
                answer,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                user_id,
                question,
                answer,
                created_at
            )
        )

        connection.commit()

        return cursor.lastrowid


def get_conversation_history(
    user_id: int,
    limit: int = 20
):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                question,
                answer,
                created_at
            FROM ai_conversations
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


def get_conversation(
    conversation_id: int,
    user_id: int
):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                id,
                question,
                answer,
                created_at
            FROM ai_conversations
            WHERE id = ?
            AND user_id = ?
            """,
            (
                conversation_id,
                user_id
            )
        ).fetchone()

    return dict(row) if row else None
