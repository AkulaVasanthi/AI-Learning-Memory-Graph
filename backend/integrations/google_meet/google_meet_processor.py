from integrations.google_meet.google_meet_service import GoogleMeetService
from transcription.chunk_processor import AudioChunkProcessor


class GoogleMeetProcessor:

    def __init__(self, audio_processor: AudioChunkProcessor):
        self.google_meet_service = GoogleMeetService()
        self.audio_processor = audio_processor

    def process_recording(
        self,
        meeting_id: str,
        recording_file: str,
        output_dir: str
    ):
        recording = self.google_meet_service.prepare_recording(
            meeting_id=meeting_id,
            recording_file=recording_file
        )

        result = self.audio_processor.process_audio(
            audio_path=recording["recording_path"],
            output_dir=output_dir,
            chunk_duration_seconds=30
        )

        return {
            "provider": "google_meet",
            "meeting_id": meeting_id,
            "recording_file": recording["recording_file"],
            "language": result["language"],
            "chunk_count": result["chunk_count"],
            "segments": result["segments"]
        }