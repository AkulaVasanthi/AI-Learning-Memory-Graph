from pathlib import Path

from live_notes.live_notes_processor import LiveNotesProcessor
from live_notes.live_notes_db import (
    get_live_note_session,
    save_live_note_entry
)


class LiveNotesAudioProcessor:

    def __init__(self, audio_processor):
        self.audio_processor = audio_processor
        self.notes_processor = LiveNotesProcessor()

    def process_audio(
        self,
        session_id: int,
        audio_path: str,
        output_dir: str,
        chunk_duration_seconds: int = 30,
        notes_interval: int = 3
    ):

        session = get_live_note_session(session_id)

        if not session:
            raise ValueError("Live notes session not found")

        if session["status"] != "active":
            raise ValueError("Live notes session is not active")

        audio_path = Path(audio_path)
        output_dir = Path(output_dir)

        if not audio_path.exists():
            raise FileNotFoundError(
                f"Audio file not found: {audio_path}"
            )

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        result = self.audio_processor.process_audio(
            audio_path=str(audio_path),
            output_dir=str(output_dir),
            chunk_duration_seconds=chunk_duration_seconds
        )

        segments = result["segments"]

        accumulated_transcript = ""

        entries_created = []

        for index, segment in enumerate(segments, start=1):

            text = segment["text"].strip()

            if not text:
                continue

            accumulated_transcript += " " + text
            accumulated_transcript = (
                accumulated_transcript.strip()
            )

            # Generate AI notes periodically.
            if index % notes_interval == 0:

                notes = self.notes_processor.generate_notes(
                    accumulated_transcript
                )

                entry_id = save_live_note_entry(
                    session_id=session_id,
                    notes=notes
                )

                entries_created.append({
                    "entry_id": entry_id,
                    "segment_number": index,
                    "start": segment["start"],
                    "end": segment["end"],
                    "transcript": accumulated_transcript,
                    "notes": notes
                })

        # Generate final notes for remaining segments.
        if accumulated_transcript and (
            len(segments) % notes_interval != 0
        ):

            notes = self.notes_processor.generate_notes(
                accumulated_transcript
            )

            entry_id = save_live_note_entry(
                session_id=session_id,
                notes=notes
            )

            entries_created.append({
                "entry_id": entry_id,
                "segment_number": len(segments),
                "start": segments[-1]["start"],
                "end": segments[-1]["end"],
                "transcript": accumulated_transcript,
                "notes": notes
            })

        return {
            "session_id": session_id,
            "language": result["language"],
            "chunk_count": result["chunk_count"],
            "segment_count": len(segments),
            "transcript": accumulated_transcript,
            "entries_created": entries_created
        }