from pathlib import Path

from transcription.transcriber import WhisperTranscriber
from transcription.chunk_processor import AudioChunkProcessor

from live_notes.live_notes_db import (
    init_live_notes_tables,
    create_live_note_session,
    get_live_note_session
)

from live_notes.live_notes_audio_processor import (
    LiveNotesAudioProcessor
)


BASE_DIR = Path(__file__).resolve().parent

AUDIO_FILE = (
    BASE_DIR /
    "transcription" /
    "test_audio.mpeg"
)

OUTPUT_DIR = (
    BASE_DIR /
    "uploads" /
    "live_notes_chunks"
)


print("\n===== PHASE 8.4 LIVE AI NOTES AUDIO TEST =====")


# ============================================================
# 1. INITIALIZE DATABASE
# ============================================================

print("\n1. Initializing database...")

init_live_notes_tables()

print("Database ready.")


# ============================================================
# 2. CREATE LIVE NOTES SESSION
# ============================================================

print("\n2. Creating live notes session...")

session_id = create_live_note_session(
    user_id=1,
    title="Phase 8.4 Audio Test",
    source_type="audio"
)

print("Session ID:", session_id)


# ============================================================
# 3. LOAD WHISPER TRANSCRIBER
# ============================================================

print("\n3. Loading Whisper transcriber...")

transcriber = WhisperTranscriber()

print("Whisper transcriber ready.")


# ============================================================
# 4. LOAD AUDIO CHUNK PROCESSOR
# ============================================================

print("\n4. Loading Whisper audio processor...")

audio_processor = AudioChunkProcessor(
    transcriber=transcriber
)

print("Whisper processor ready.")


# ============================================================
# 5. CREATE LIVE NOTES AUDIO PROCESSOR
# ============================================================

print("\n5. Creating Live Notes audio processor...")

live_processor = LiveNotesAudioProcessor(
    audio_processor=audio_processor
)

print("Live Notes audio processor ready.")


# ============================================================
# 6. CHECK AUDIO FILE
# ============================================================

print("\n6. Checking audio file...")

if not AUDIO_FILE.exists():
    print("ERROR: Audio file not found.")
    print("Expected file:")
    print(AUDIO_FILE)
    raise FileNotFoundError(
        f"Audio file not found: {AUDIO_FILE}"
    )

print("Audio file found:")
print(AUDIO_FILE)


# ============================================================
# 7. PROCESS AUDIO
# ============================================================

print("\n7. Processing audio...")

result = live_processor.process_audio(
    session_id=session_id,
    audio_path=str(AUDIO_FILE),
    output_dir=str(OUTPUT_DIR),
    chunk_duration_seconds=30,
    notes_interval=3
)


# ============================================================
# 8. PROCESSING RESULT
# ============================================================

print("\n===== PROCESSING RESULT =====")

print("Session ID:", result["session_id"])
print("Language:", result["language"])
print("Chunks:", result["chunk_count"])
print("Transcript segments:", result["segment_count"])
print(
    "AI note entries:",
    len(result["entries_created"])
)


# ============================================================
# 9. DISPLAY TRANSCRIPT
# ============================================================

print("\n===== TRANSCRIPT =====")

print(result["transcript"])


# ============================================================
# 10. DISPLAY AI NOTES
# ============================================================

print("\n===== AI NOTE ENTRIES =====")

for entry in result["entries_created"]:

    print("\n--------------------------------")
    print("Entry ID:", entry["entry_id"])
    print("Segment:", entry["segment_number"])

    print("\nSummary:")
    print(entry["notes"]["summary"])

    print("\nKey Points:")

    for point in entry["notes"]["key_points"]:
        print("-", point)

    print("\nTopics:")

    for topic in entry["notes"]["topics"]:
        print("-", topic)

    print("\nAction Items:")

    for action in entry["notes"]["action_items"]:
        print("-", action)


# ============================================================
# 11. VERIFY DATABASE
# ============================================================

print("\n===== DATABASE VERIFICATION =====")

session = get_live_note_session(session_id)

if session is None:
    print("ERROR: Session could not be retrieved.")
    raise RuntimeError(
        "Live notes session was not found in database."
    )

print("Session ID:", session["id"])
print("Session status:", session["status"])
print("Stored entries:", len(session["entries"]))


# ============================================================
# 12. FINAL TEST RESULT
# ============================================================

if len(session["entries"]) > 0:

    print("\n========================================")
    print("PHASE 8.4 TEST PASSED")
    print("Whisper -> Audio Chunks -> Transcript")
    print("-> AI Notes -> Database")
    print("========================================")

else:

    print("\n========================================")
    print("PHASE 8.4 TEST FAILED")
    print("No AI note entries were stored.")
    print("========================================")