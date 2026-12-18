from live_notes.live_notes_db import (
    init_live_notes_tables,
    create_live_note_session,
    save_live_note_entry,
    get_live_note_session,
    finish_live_note_session
)


print("Initializing Live Notes database...")

init_live_notes_tables()

print("Database tables ready.")


print("\nCreating test session...")

session_id = create_live_note_session(
    user_id=1,
    title="AI Learning Memory Graph Test",
    source_type="live"
)

print("Session ID:", session_id)


notes = {
    "summary": "The team discussed the Live AI Notes module.",
    "key_points": [
        "Complete database storage",
        "Connect Whisper transcription",
        "Integrate notes with dashboard"
    ],
    "topics": [
        "Live AI Notes",
        "Whisper",
        "Dashboard"
    ],
    "action_items": [
        "Complete Phase 8",
        "Test live transcription"
    ]
}


print("\nSaving AI notes...")

entry_id = save_live_note_entry(
    session_id=session_id,
    notes=notes
)

print("Entry ID:", entry_id)


print("\nRetrieving session...")

session = get_live_note_session(session_id)

print(session)


print("\nFinishing session...")

finish_live_note_session(session_id)

print("Session completed.")

print("\nPHASE 8.2 DATABASE TEST PASSED")