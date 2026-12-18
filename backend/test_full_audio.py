from transcription.transcriber import WhisperTranscriber
from transcription.chunk_processor import AudioChunkProcessor


print("Loading Whisper model...")

transcriber = WhisperTranscriber()

processor = AudioChunkProcessor(
    transcriber
)


print("Processing complete audio...")

result = processor.process_audio(
    audio_path="transcription/test_audio.mpeg",
    output_dir="transcription/full_chunks",
    chunk_duration_seconds=30
)


print("\n================================")
print("FULL AUDIO PROCESSING RESULT")
print("================================")

print(
    "Audio:",
    result["audio_file"]
)

print(
    "Chunks:",
    result["chunk_count"]
)

print(
    "Language:",
    result["language"]
)

print(
    "Total segments:",
    len(result["segments"])
)


print("\n================================")
print("CONTINUOUS TRANSCRIPT")
print("================================")


for segment in result["segments"]:

    print(
        f"[{segment['start']:.2f}s - "
        f"{segment['end']:.2f}s] "
        f"{segment['text']}"
    )