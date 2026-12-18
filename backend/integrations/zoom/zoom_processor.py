from pathlib import Path

from integrations.zoom.zoom_service import ZoomService
from transcription.chunk_processor import AudioChunkProcessor


class ZoomProcessor:

    def __init__(
        self,
        audio_processor: AudioChunkProcessor
    ):

        self.zoom_service = ZoomService()
        self.audio_processor = audio_processor

    def process_recording(
        self,
        meeting_id: str,
        recording_file: str,
        output_dir: str
    ):

        recording = self.zoom_service.prepare_recording(
            meeting_id=meeting_id,
            recording_file=recording_file
        )

        result = self.audio_processor.process_audio(
            audio_path=recording["recording_path"],
            output_dir=output_dir,
            chunk_duration_seconds=30
        )

        return {
            "provider": "zoom",
            "meeting_id": meeting_id,
            "recording_file": recording["recording_file"],
            "language": result["language"],
            "chunk_count": result["chunk_count"],
            "segments": result["segments"]
        }