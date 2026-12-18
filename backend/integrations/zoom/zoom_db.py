import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "users.db"


def init_zoom_tables():
    conn = sqlite3.connect(DB_PATH)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS zoom_meetings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            meeting_id TEXT NOT NULL,
            topic TEXT,
            start_time TEXT,
            duration_minutes INTEGER,
            recording_file TEXT,
            transcript_id INTEGER,
            language TEXT,
            chunk_count INTEGER,
            processing_status TEXT DEFAULT 'completed',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


def save_zoom_meeting(
    user_id: int,
    meeting_id: str,
    topic: str,
    recording_file: str,
    transcript_id: int,
    language: str,
    chunk_count: int
):
    conn = sqlite3.connect(DB_PATH)

    cursor = conn.execute("""
        INSERT INTO zoom_meetings (
            user_id,
            meeting_id,
            topic,
            recording_file,
            transcript_id,
            language,
            chunk_count
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        meeting_id,
        topic,
        recording_file,
        transcript_id,
        language,
        chunk_count
    ))

    zoom_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return zoom_id


def get_zoom_meeting(user_id: int, meeting_id: str):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    row = conn.execute("""
        SELECT *
        FROM zoom_meetings
        WHERE user_id = ?
        AND meeting_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (user_id, meeting_id)).fetchone()

    conn.close()

    if row is None:
        return None

    return dict(row)