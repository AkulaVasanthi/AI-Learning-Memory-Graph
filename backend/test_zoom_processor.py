from transcription.transcriber import WhisperTranscriber
from transcription.chunk_processor import AudioChunkProcessor
from integrations.zoom.zoom_processor import ZoomProcessor


print("Loading Whisper model...")

transcriber = WhisperTranscriber()

audio_processor = AudioChunkProcessor(
    transcriber
)

zoom_processor = ZoomProcessor(
    audio_processor
)


print("Processing Zoom recording...")


result = zoom_processor.process_recording(
    meeting_id="ZOOM-TEST-001",
    recording_file="transcription/test_audio.mpeg",
    output_dir="transcription/zoom_chunks"
)


print("\n================================")
print("ZOOM PROCESSING RESULT")
print("================================")

print(
    "Provider:",
    result["provider"]
)

print(
    "Meeting ID:",
    result["meeting_id"]
)

print(
    "Recording:",
    result["recording_file"]
)

print(
    "Language:",
    result["language"]
)

print(
    "Chunks:",
    result["chunk_count"]
)

print(
    "Segments:",
    len(result["segments"])
)


print("\n================================")
print("ZOOM TRANSCRIPT")
print("================================")


for segment in result["segments"]:

    print(
        f"[{segment['start']:.2f}s - "
        f"{segment['end']:.2f}s] "
        f"{segment['text']}"
    )