from pathlib import Path


class GoogleMeetService:

    def __init__(self):
        self.provider = "google_meet"

    def create_meeting_record(
        self,
        meeting_id: str,
        topic: str,
        start_time: str | None = None,
        duration_minutes: int | None = None
    ):
        return {
            "provider": self.provider,
            "meeting_id": meeting_id,
            "topic": topic,
            "start_time": start_time,
            "duration_minutes": duration_minutes
        }

    def prepare_recording(
        self,
        meeting_id: str,
        recording_file: str
    ):
        recording_path = Path(recording_file)

        if not recording_path.exists():
            raise FileNotFoundError(
                f"Recording file not found: {recording_file}"
            )

        return {
            "provider": self.provider,
            "meeting_id": meeting_id,
            "recording_file": recording_path.name,
            "recording_path": str(recording_path),
            "status": "ready_for_transcription"
        }