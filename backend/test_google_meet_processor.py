from transcription.transcriber import WhisperTranscriber
from transcription.chunk_processor import AudioChunkProcessor
from integrations.google_meet.google_meet_processor import GoogleMeetProcessor


print("Loading Whisper model...")

transcriber = WhisperTranscriber()

audio_processor = AudioChunkProcessor(transcriber)

google_meet_processor = GoogleMeetProcessor(
    audio_processor
)

print("Processing Google Meet recording...")

result = google_meet_processor.process_recording(
    meeting_id="GMEET-TEST-001",
    recording_file="transcription/test_audio.mpeg",
    output_dir="transcription/google_meet_chunks"
)

print("\n================================")
print("GOOGLE MEET PROCESSING RESULT")
print("================================")

print("Provider:", result["provider"])
print("Meeting ID:", result["meeting_id"])
print("Recording:", result["recording_file"])
print("Language:", result["language"])
print("Chunks:", result["chunk_count"])
print("Segments:", len(result["segments"]))

print("\n================================")
print("GOOGLE MEET TRANSCRIPT")
print("================================")

for segment in result["segments"]:
    print(
        f"[{segment['start']:.2f}s - "
        f"{segment['end']:.2f}s] "
        f"{segment['text']}"
    )