import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "users.db"

conn = sqlite3.connect(DB_PATH)

columns = [
    ("start_time", "TEXT"),
    ("duration_minutes", "INTEGER"),
    ("processing_status", "TEXT DEFAULT 'completed'")
]

for column_name, column_type in columns:
    try:
        conn.execute(
            f"ALTER TABLE zoom_meetings ADD COLUMN {column_name} {column_type}"
        )
        print(f"Added column: {column_name}")
    except sqlite3.OperationalError:
        print(f"Column already exists: {column_name}")

conn.commit()
conn.close()

print("Zoom database migration completed.")