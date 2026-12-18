from transcription.transcriber import WhisperTranscriber
from transcription.chunk_processor import AudioChunkProcessor


print("Loading Whisper model...")

transcriber = WhisperTranscriber()

processor = AudioChunkProcessor(
    transcriber
)


print("Splitting audio...")

chunks = processor.split_audio(
    "transcription/test_audio.mpeg",
    "transcription/chunks",
    30
)


print("Chunks created:", len(chunks))

for chunk in chunks:
    print(chunk)


print("\nProcessing chunks...")

results = processor.process_chunks(
    chunks
)


print(
    "\nProcessed chunks:",
    len(results)
)


for result in results:

    print(
        "\n------------------------------"
    )

    print(
        "Chunk:",
        result["chunk_number"]
    )

    print(
        "Audio:",
        result["audio_file"]
    )

    print(
        "Language:",
        result["language"]
    )

    print(
        "Segments:",
        len(result["segments"])
    )

    for segment in result["segments"]:

        print(
            f"[{segment['start']:.2f}s - "
            f"{segment['end']:.2f}s] "
            f"{segment['text']}"
        )