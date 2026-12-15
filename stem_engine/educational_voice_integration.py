
from copy import deepcopy
from pathlib import Path
from uuid import uuid4
import json
import wave

from .educational_scene_package import (
    validate_scene_package,
    build_voice_input,
)


def measure_audio_duration(audio_path):
    """Measure the actual duration of a WAV file."""

    path = Path(audio_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Audio file not found: {path}"
        )

    with wave.open(str(path), "rb") as audio:

        frames = audio.getnframes()
        rate = audio.getframerate()

        if frames <= 0 or rate <= 0:
            raise ValueError(
                f"Invalid audio file: {path}"
            )

        duration = frames / rate

    return duration


def attach_voice_package(
    educational_package,
    voice_package,
):
    """Attach verified audio paths and durations."""

    package = deepcopy(educational_package)
    voice = deepcopy(voice_package)

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    if package.get("status") != "instructions_ready":
        raise ValueError(
            "Animation instructions must be ready."
        )

    if voice.get("status") != "completed":
        raise ValueError(
            "Voice generation is not completed."
        )

    voice_scenes = voice.get("scenes", [])

    if (
        not isinstance(voice_scenes, list)
        or len(voice_scenes) != 6
        or voice.get("scene_count") != 6
    ):
        raise ValueError(
            "Exactly six voice scenes are required."
        )

    expected_numbers = [1, 2, 3, 4, 5, 6]

    actual_numbers = [
        scene.get("scene_number")
        for scene in voice_scenes
    ]

    if actual_numbers != expected_numbers:
        raise ValueError(
            "Voice scene ordering is incorrect."
        )

    combined_audio = voice.get("combined_audio")

    if not combined_audio:
        raise ValueError(
            "Combined narration audio is missing."
        )

    combined_path = Path(
        combined_audio
    ).resolve()

    combined_duration = measure_audio_duration(
        combined_path
    )

    total_duration = 0.0
    audio_paths = set()

    for scene, audio in zip(
        package["scenes"],
        voice_scenes,
    ):

        number = scene["scene_number"]

        expected_narration = " ".join(
            scene["narration"].split()
        )

        actual_narration = " ".join(
            audio.get("narration", "").split()
        )

        if expected_narration != actual_narration:
            raise ValueError(
                f"Narration mismatch in scene {number}."
            )

        if not audio.get("path"):
            raise ValueError(
                f"Missing audio path for scene {number}."
            )

        audio_path = Path(
            audio["path"]
        ).resolve()

        if audio_path in audio_paths:
            raise ValueError(
                "Duplicate scene audio path."
            )

        audio_paths.add(audio_path)

        duration = measure_audio_duration(
            audio_path
        )

        scene["audio_path"] = str(audio_path)

        scene["duration_seconds"] = round(
            duration, 6
        )

        scene["start_time_seconds"] = round(
            total_duration, 6
        )

        total_duration += duration

        scene["end_time_seconds"] = round(
            total_duration, 6
        )

        scene["animation_instruction"][
            "duration_seconds"
        ] = scene["duration_seconds"]

        audio["path"] = str(audio_path)

        audio["duration_seconds"] = (
            scene["duration_seconds"]
        )

    if abs(
        combined_duration - total_duration
    ) > 0.05:

        raise ValueError(
            "Combined audio duration does not match "
            "the total scene audio duration."
        )

    voice["combined_audio"] = str(combined_path)

    voice["total_duration_seconds"] = round(
        total_duration, 6
    )

    package["voice_package"] = voice

    package["combined_audio"] = str(
        combined_path
    )

    package["actual_duration"] = round(
        total_duration, 6
    )

    package["duration_difference"] = round(
        total_duration - package["target_duration"],
        3,
    )

    package["status"] = "voice_ready"

    return package


def generate_educational_voice(
    educational_package,
    output_dir="outputs/educational_voice",
    rate=150,
    volume=1.0,
    voice_id=None,
):
    """Reuse the existing Voice Agent."""

    # Import only when actual voice generation is needed.
    from agents.voice_agent import generate_voice_package

    validation = validate_scene_package(
        educational_package
    )

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    if educational_package.get(
        "status"
    ) != "instructions_ready":

        raise ValueError(
            "Animation instructions must be ready."
        )

    voice_input = build_voice_input(
        educational_package
    )

    # Separate directory for each generation.
    run_dir = (
        Path(output_dir).resolve()
        / uuid4().hex
    )

    run_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    print("[EDUCATIONAL VOICE] Starting")
    print(
        "[EDUCATIONAL VOICE] Topic:",
        educational_package["topic"],
    )

    voice_package = generate_voice_package(
        script=voice_input,
        output_dir=run_dir,
        rate=rate,
        volume=volume,
        voice_id=voice_id,
    )

    package = attach_voice_package(
        educational_package,
        voice_package,
    )

    print(
        "[EDUCATIONAL VOICE] Duration:",
        package["actual_duration"],
    )

    print(
        "[EDUCATIONAL VOICE] All six scenes ready."
    )

    return package


def save_voice_ready_package(
    package,
    output_path,
):
    """Save the completed package for Manim rendering."""

    if package.get("status") != "voice_ready":
        raise ValueError(
            "Voice-ready package is required."
        )

    path = Path(output_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        json.dumps(
            package,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    return str(path.resolve())
