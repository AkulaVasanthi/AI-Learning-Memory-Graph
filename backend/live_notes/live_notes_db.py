import sqlite3
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "users.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_live_notes_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS live_note_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            source_type TEXT,
            status TEXT DEFAULT 'active',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS live_note_entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            summary TEXT,
            key_points TEXT,
            topics TEXT,
            action_items TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (session_id)
                REFERENCES live_note_sessions(id)
        )
    """)

    conn.commit()
    conn.close()


def create_live_note_session(
    user_id: int,
    title: str,
    source_type: str = "live"
):
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.utcnow().isoformat()

    cursor.execute("""
        INSERT INTO live_note_sessions
        (
            user_id,
            title,
            source_type,
            status,
            created_at,
            updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        title,
        source_type,
        "active",
        now,
        now
    ))

    session_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return session_id


def save_live_note_entry(
    session_id: int,
    notes: dict
):
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.utcnow().isoformat()

    key_points = "\n".join(notes.get("key_points", []))
    topics = "\n".join(notes.get("topics", []))
    action_items = "\n".join(notes.get("action_items", []))

    cursor.execute("""
        INSERT INTO live_note_entries
        (
            session_id,
            summary,
            key_points,
            topics,
            action_items,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        session_id,
        notes.get("summary", ""),
        key_points,
        topics,
        action_items,
        now
    ))

    entry_id = cursor.lastrowid

    cursor.execute("""
        UPDATE live_note_sessions
        SET updated_at = ?
        WHERE id = ?
    """, (now, session_id))

    conn.commit()
    conn.close()

    return entry_id


def get_live_note_session(session_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            user_id,
            title,
            source_type,
            status,
            created_at,
            updated_at
        FROM live_note_sessions
        WHERE id = ?
    """, (session_id,))

    session = cursor.fetchone()

    if not session:
        conn.close()
        return None

    cursor.execute("""
        SELECT
            id,
            summary,
            key_points,
            topics,
            action_items,
            created_at
        FROM live_note_entries
        WHERE session_id = ?
        ORDER BY id ASC
    """, (session_id,))

    entries = cursor.fetchall()

    conn.close()

    return {
        "id": session[0],
        "user_id": session[1],
        "title": session[2],
        "source_type": session[3],
        "status": session[4],
        "created_at": session[5],
        "updated_at": session[6],
        "entries": [
            {
                "id": entry[0],
                "summary": entry[1],
                "key_points": entry[2].splitlines()
                    if entry[2] else [],
                "topics": entry[3].splitlines()
                    if entry[3] else [],
                "action_items": entry[4].splitlines()
                    if entry[4] else [],
                "created_at": entry[5]
            }
            for entry in entries
        ]
    }

def get_live_note_sessions(user_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            user_id,
            title,
            source_type,
            status,
            created_at,
            updated_at
        FROM live_note_sessions
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    sessions = cursor.fetchall()

    conn.close()

    return [
        {
            "id": session[0],
            "user_id": session[1],
            "title": session[2],
            "source_type": session[3],
            "status": session[4],
            "created_at": session[5],
            "updated_at": session[6]
        }
        for session in sessions
    ]


def finish_live_note_session(session_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    now = datetime.utcnow().isoformat()

    cursor.execute("""
        UPDATE live_note_sessions
        SET status = 'completed',
            updated_at = ?
        WHERE id = ?
    """, (now, session_id))

    conn.commit()
    conn.close()