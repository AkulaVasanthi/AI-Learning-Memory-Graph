import sqlite3
from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "users.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def create_visual_learning_tables():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS visual_learning_content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                topic TEXT NOT NULL,
                content_type TEXT NOT NULL,
                title TEXT,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        connection.commit()


def save_visual_content(
    user_id: int,
    topic: str,
    content_type: str,
    title: str,
    content: str
):
    created_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO visual_learning_content (
                user_id,
                topic,
                content_type,
                title,
                content,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                topic,
                content_type,
                title,
                content,
                created_at
            )
        )

        connection.commit()

        return cursor.lastrowid


def get_visual_content(user_id: int, limit: int = 20):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                topic,
                content_type,
                title,
                content,
                created_at
            FROM visual_learning_content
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


def get_visual_content_by_id(
    content_id: int,
    user_id: int
):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                id,
                topic,
                content_type,
                title,
                content,
                created_at
            FROM visual_learning_content
            WHERE id = ?
            AND user_id = ?
            """,
            (
                content_id,
                user_id
            )
        ).fetchone()

    return dict(row) if row else None