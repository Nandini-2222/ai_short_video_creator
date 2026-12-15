
from copy import deepcopy
from pathlib import Path
from uuid import uuid4
import math

from .educational_scene_package import (
    validate_scene_package,
)

from .educational_narration_engine import (
    validate_narration_segments,
)

from .educational_voice_integration import (
    measure_audio_duration,
    attach_voice_package,
)


def combine_audio_files(paths, output_path):
    """Reuse the existing WAV merging function."""

    from agents.voice_agent import _combine_wav_files

    paths = [Path(path) for path in paths]

    output_path = Path(output_path)

    if not paths:
        raise ValueError("No audio files supplied.")

    combined = _combine_wav_files(
        paths,
        output_path,
    )

    if combined is None:
        raise RuntimeError(
            f"Unable to combine audio: {output_path}"
        )

    expected_duration = sum(
        measure_audio_duration(path)
        for path in paths
    )

    actual_duration = measure_audio_duration(
        combined
    )

    if abs(
        expected_duration - actual_duration
    ) > 0.05:

        raise ValueError(
            "Combined audio duration mismatch."
        )

    return Path(combined).resolve()


def build_segment_voice_input(package):
    """Flatten narration segments into voice entries."""

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    if package.get("status") != "instructions_ready":
        raise ValueError(
            "Animation instructions must be ready."
        )

    entries = []
    mapping = []

    global_number = 0

    for scene in package["scenes"]:

        validate_narration_segments(scene)

        for segment in scene["narration_segments"]:

            global_number += 1

            entries.append({
                "scene_number": global_number,
                "narration": segment["narration"],
            })

            mapping.append({
                "global_number": global_number,
                "scene_number": scene["scene_number"],
                "segment_number": segment["segment_number"],
            })

    return {
        "script": {
            "topic": package["topic"],
            "scenes": entries,
        },
        "mapping": mapping,
    }


def attach_segment_audio(
    package,
    generated_voice,
    mapping,
    output_dir,
):
    """Attach individual audio timings to each segment."""

    package = deepcopy(package)

    output_dir = Path(output_dir).resolve()

    if generated_voice.get("status") != "completed":
        raise ValueError(
            "Segment voice generation failed."
        )

    generated = generated_voice.get("scenes", [])

    if len(generated) != len(mapping):
        raise ValueError(
            "Generated segment count mismatch."
        )

    if generated_voice.get("scene_count") != len(mapping):
        raise ValueError(
            "Voice package segment count mismatch."
        )

    expected_numbers = list(
        range(1, len(mapping) + 1)
    )

    actual_numbers = [
        audio.get("scene_number")
        for audio in generated
    ]

    if actual_numbers != expected_numbers:
        raise ValueError(
            "Generated audio order is incorrect."
        )

    audio_lookup = {}

    for reference, audio in zip(mapping, generated):

        key = (
            reference["scene_number"],
            reference["segment_number"],
        )

        if key in audio_lookup:
            raise ValueError(
                "Duplicate segment reference."
            )

        audio_lookup[key] = audio

    scene_audio_entries = []

    used_audio_paths = set()

    global_time = 0.0
    total_segments = 0

    for scene in package["scenes"]:

        scene_number = scene["scene_number"]

        scene_time = 0.0

        segment_paths = []

        segment_timings = []

        print(
            f"[SEGMENT VOICE] Scene {scene_number}"
        )

        for segment in scene["narration_segments"]:

            segment_number = segment["segment_number"]

            key = (
                scene_number,
                segment_number,
            )

            if key not in audio_lookup:
                raise ValueError(
                    f"Missing audio for segment {key}."
                )

            audio = audio_lookup[key]

            expected = " ".join(
                segment["narration"].split()
            )

            actual = " ".join(
                audio.get("narration", "").split()
            )

            if expected != actual:
                raise ValueError(
                    f"Narration mismatch: {key}"
                )

            path = Path(
                audio["path"]
            ).resolve()

            if path in used_audio_paths:
                raise ValueError(
                    "Duplicate segment audio path."
                )

            used_audio_paths.add(path)

            duration = measure_audio_duration(
                path
            )

            segment["audio_path"] = str(path)

            segment["duration_seconds"] = round(
                duration, 6
            )

            # Relative to the beginning of this scene.
            segment["start_time_seconds"] = round(
                scene_time, 6
            )

            segment["end_time_seconds"] = round(
                scene_time + duration, 6
            )

            # Relative to the beginning of the full video.
            segment["video_start_time_seconds"] = round(
                global_time + scene_time, 6
            )

            segment["video_end_time_seconds"] = round(
                global_time + scene_time + duration, 6
            )

            segment_timings.append({
                "segment_number": segment_number,
                "label": segment["label"],
                "visual_reference": deepcopy(
                    segment["visual_reference"]
                ),
                "duration_seconds": segment[
                    "duration_seconds"
                ],
                "start_time_seconds": segment[
                    "start_time_seconds"
                ],
                "end_time_seconds": segment[
                    "end_time_seconds"
                ],
            })

            scene_time += duration

            segment_paths.append(path)

            total_segments += 1

            print(
                f"  Segment {segment_number}: "
                f"{segment['label']} | "
                f"{duration:.3f}s"
            )

        scene_audio_path = combine_audio_files(
            segment_paths,
            output_dir / f"scene_{scene_number:02d}.wav",
        )

        scene_duration = measure_audio_duration(
            scene_audio_path
        )

        scene["segment_timings"] = segment_timings

        scene["animation_instruction"][
            "config"
        ]["segment_timings"] = deepcopy(
            segment_timings
        )

        scene_audio_entries.append({
            "scene_number": scene_number,
            "path": str(scene_audio_path),
            "narration": scene["narration"],
            "word_count": len(
                scene["narration"].split()
            ),
            "duration_seconds": round(
                scene_duration, 6
            ),
        })

        global_time += scene_duration

        print(
            f"  Combined scene: {scene_duration:.3f}s"
        )

    if total_segments != len(mapping):
        raise ValueError(
            "Not all narration segments were consumed."
        )

    combined_audio = combine_audio_files(
        [
            entry["path"]
            for entry in scene_audio_entries
        ],
        output_dir / "full_narration.wav",
    )

    # Preserve the original six-scene Voice Agent format.
    voice_package = {
        "status": "completed",
        "scenes": scene_audio_entries,
        "scene_count": len(scene_audio_entries),
        "total_words": sum(
            entry["word_count"]
            for entry in scene_audio_entries
        ),
        "total_duration_seconds": round(
            global_time, 6
        ),
        "combined_audio": str(combined_audio),
        "output_dir": str(output_dir),
        "rate": generated_voice.get("rate", 150),
        "volume": generated_voice.get("volume", 1.0),
        "voice_id": generated_voice.get("voice_id", ""),
    }

    # Reuse the existing six-scene audio validator.
    package = attach_voice_package(
        package,
        voice_package,
    )

    package["segment_voice_report"] = {
        "status": "completed",
        "scene_count": len(scene_audio_entries),
        "segment_count": total_segments,
        "total_duration_seconds": package[
            "actual_duration"
        ],
        "timing_source": "measured_wav_duration",
        "stage_synchronization_ready": True,
        "renderer_synchronization_verified": False,
        "output_directory": str(output_dir),
        "additional_ai_calls": 0,
    }

    return package


def generate_segment_educational_voice(
    educational_package,
    output_dir="outputs/educational_segment_voice",
    rate=150,
    volume=1.0,
    voice_id=None,
):
    """Generate narration with individual segment timing."""

    from agents.voice_agent import generate_voice_package

    if (
        isinstance(rate, bool)
        or not isinstance(rate, (int, float))
        or not math.isfinite(rate)
        or rate <= 0
    ):
        raise ValueError(
            "Invalid speech rate."
        )

    if (
        isinstance(volume, bool)
        or not isinstance(volume, (int, float))
        or not math.isfinite(volume)
        or not 0 <= volume <= 1
    ):
        raise ValueError(
            "Volume must be between zero and one."
        )

    prepared = build_segment_voice_input(
        educational_package
    )

    run_dir = (
        Path(output_dir).resolve()
        / uuid4().hex
    )

    run_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    print(
        "[SEGMENT VOICE] Topic:",
        educational_package["topic"],
    )

    print(
        "[SEGMENT VOICE] Generating",
        len(prepared["mapping"]),
        "segments.",
    )

    generated_voice = generate_voice_package(
        script=prepared["script"],
        output_dir=run_dir / "segments",
        rate=rate,
        volume=volume,
        voice_id=voice_id,
    )

    package = attach_segment_audio(
        educational_package,
        generated_voice,
        prepared["mapping"],
        run_dir / "scenes",
    )

    print(
        "[SEGMENT VOICE] All segments completed."
    )

    print(
        "[SEGMENT VOICE] Total duration:",
        package["actual_duration"],
    )

    return package
