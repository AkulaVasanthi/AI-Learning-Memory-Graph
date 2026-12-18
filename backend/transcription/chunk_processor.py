from pathlib import Path
import av
import numpy as np
import soundfile as sf

from .transcriber import WhisperTranscriber


class AudioChunkProcessor:

    def __init__(self, transcriber: WhisperTranscriber):
        self.transcriber = transcriber

    def split_audio(
        self,
        audio_path: str,
        output_dir: str,
        chunk_duration_seconds: int = 30
    ):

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

        samples = []

        # Open audio using PyAV
        with av.open(str(audio_path)) as container:

            audio_stream = next(
                stream
                for stream in container.streams
                if stream.type == "audio"
            )

            # Convert audio to:
            # mono
            # 16 kHz
            # 16-bit PCM
            resampler = av.audio.resampler.AudioResampler(
                format="s16",
                layout="mono",
                rate=16000
            )

            for frame in container.decode(
                audio_stream
            ):

                resampled_frames = resampler.resample(
                    frame
                )

                if not isinstance(
                    resampled_frames,
                    list
                ):
                    resampled_frames = [
                        resampled_frames
                    ]

                for resampled_frame in resampled_frames:

                    array = resampled_frame.to_ndarray()

                    array = array.reshape(-1)

                    samples.append(array)

        if not samples:
            raise ValueError(
                "No audio samples were found."
            )

        audio_data = np.concatenate(
            samples
        )

        sample_rate = 16000

        chunk_samples = (
            chunk_duration_seconds
            * sample_rate
        )

        chunk_paths = []

        chunk_number = 1

        for start in range(
            0,
            len(audio_data),
            chunk_samples
        ):

            end = min(
                start + chunk_samples,
                len(audio_data)
            )

            chunk = audio_data[start:end]

            chunk_path = (
                output_dir
                / f"{audio_path.stem}_chunk_{chunk_number}.wav"
            )

            sf.write(
                str(chunk_path),
                chunk,
                sample_rate,
                subtype="PCM_16"
            )

            chunk_paths.append(
                str(chunk_path)
            )

            chunk_number += 1

        return chunk_paths

    def process_chunk(
        self,
        audio_path: str,
        chunk_number: int
    ):

        path = Path(audio_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Audio chunk not found: {audio_path}"
            )

        result = self.transcriber.transcribe(
            str(path)
        )

        return {
            "chunk_number": chunk_number,
            "audio_file": path.name,
            "language": result["language"],
            "language_probability": result[
                "language_probability"
            ],
            "segments": result["segments"]
        }

    def process_chunks(
        self,
        audio_chunks: list[str],
        chunk_duration_seconds: int = 30
    ):

        results = []

        for index, audio_path in enumerate(
            audio_chunks,
            start=1
        ):

            result = self.process_chunk(
                audio_path=audio_path,
                chunk_number=index
            )

            # Calculate the time offset
            # for this chunk.
            time_offset = (
                index - 1
            ) * chunk_duration_seconds

            # Adjust every segment timestamp
            # to the original audio timeline.
            for segment in result["segments"]:

                segment["start"] += time_offset
                segment["end"] += time_offset

                # Prevent a segment from extending
                # beyond the current chunk boundary.
                chunk_end = (
                    index * chunk_duration_seconds
                )

                if segment["end"] > chunk_end:
                    segment["end"] = chunk_end

            results.append(
                result
            )

        return results

    def process_audio(
        self,
        audio_path: str,
        output_dir: str,
        chunk_duration_seconds: int = 30
    ):
        """
        Split an audio file into chunks,
        transcribe every chunk,
        and combine all segments into
        one continuous transcript.
        """

        # Step 1: Split audio
        audio_chunks = self.split_audio(
            audio_path=audio_path,
            output_dir=output_dir,
            chunk_duration_seconds=chunk_duration_seconds
        )

        # Step 2: Process every chunk
        chunk_results = self.process_chunks(
            audio_chunks=audio_chunks,
            chunk_duration_seconds=chunk_duration_seconds
        )

        # Step 3: Combine all segments
        all_segments = []

        for result in chunk_results:

            for segment in result["segments"]:

                all_segments.append(
                    {
                        "start": segment["start"],
                        "end": segment["end"],
                        "text": segment["text"]
                    }
                )

        # Step 4: Sort by timestamp
        all_segments.sort(
            key=lambda segment: segment["start"]
        )

        # Step 5: Return complete result
        return {
            "audio_file": Path(audio_path).name,
            "chunk_count": len(audio_chunks),
            "language": (
                chunk_results[0]["language"]
                if chunk_results
                else None
            ),
            "segments": all_segments
        }