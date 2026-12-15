from copy import deepcopy
from pathlib import Path
from uuid import uuid4
import math
import wave

from agents.voice_agent import generate_voice_package

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
    build_adaptive_voice_input,
)


# ==========================================
# 1. Measure actual audio duration
# ==========================================

def measure_audio_duration(audio_path):

    path = Path(audio_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Audio file not found: {path}"
        )

    with wave.open(str(path), "rb") as audio:

        frames = audio.getnframes()
        sample_rate = audio.getframerate()

        if sample_rate <= 0:
            raise ValueError("Invalid audio sample rate.")

        duration = frames / sample_rate

    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid audio duration.")

    return duration


# ==========================================
# 2. Attach generated voice to adaptive scenes
# ==========================================

def attach_adaptive_voice_package(
    educational_package,
    voice_package
):

    validate_adaptive_scene_package(
        educational_package
    )

    if educational_package["status"] != (
        "adaptive_instructions_ready"
    ):
        raise ValueError(
            "Adaptive animation instructions are required."
        )

    if voice_package.get("status") != "completed":
        raise ValueError(
            "Voice generation is incomplete."
        )

    result = deepcopy(educational_package)

    scenes = result["scenes"]
    voice_scenes = voice_package.get("scenes", [])

    if len(scenes) != len(voice_scenes):
        raise ValueError(
            "Adaptive scene and voice count mismatch."
        )

    if voice_package.get("scene_count") != len(scenes):
        raise ValueError(
            "Invalid voice package scene count."
        )

    current_time = 0.0
    used_paths = set()

    for index, (scene, voice) in enumerate(
        zip(scenes, voice_scenes),
        start=1
    ):

        if scene["scene_number"] != index:
            raise ValueError(
                f"Invalid scene number: {index}"
            )

        if voice.get("scene_number") != index:
            raise ValueError(
                f"Voice order mismatch at scene {index}"
            )

        expected_narration = " ".join(
            scene["narration"].split()
        )

        actual_narration = " ".join(
            voice.get("narration", "").split()
        )

        if expected_narration != actual_narration:
            raise ValueError(
                f"Narration mismatch at scene {index}"
            )

        audio_path = str(
            Path(voice["path"]).resolve()
        )

        if audio_path in used_paths:
            raise ValueError(
                "Duplicate scene audio detected."
            )

        used_paths.add(audio_path)

        duration = measure_audio_duration(
            audio_path
        )

        start_time = current_time
        end_time = current_time + duration

        scene.update({
            "audio_path": audio_path,
            "duration_seconds": duration,
            "actual_start_time": start_time,
            "actual_end_time": end_time,
            "voice_status": "ready",
        })

        instruction = scene.get(
            "animation_instruction"
        )

        if not isinstance(instruction, dict):
            raise ValueError(
                f"Missing instruction at scene {index}"
            )

        instruction["duration_seconds"] = duration

        segments = scene.get(
            "narration_segments", []
        )

        # Current adaptive generator creates
        # one narration segment per scene.

        if len(segments) != 1:
            raise ValueError(
                "This integration currently supports "
                "one narration segment per scene."
            )

        segment = segments[0]

        if " ".join(
            segment["narration"].split()
        ) != expected_narration:
            raise ValueError(
                f"Segment mismatch at scene {index}"
            )

        segment.update({
            "audio_path": audio_path,
            "duration_seconds": duration,
            "start_time": 0.0,
            "end_time": duration,
            "video_start_time": start_time,
            "video_end_time": end_time,
        })

        current_time = end_time

        print(
            f"[ADAPTIVE VOICE] Scene {index}: "
            f"{duration:.3f} seconds"
        )

    combined_audio = voice_package.get(
        "combined_audio"
    )

    if not combined_audio:
        raise ValueError(
            "Combined narration was not generated."
        )

    combined_audio = str(
        Path(combined_audio).resolve()
    )

    combined_duration = measure_audio_duration(
        combined_audio
    )

    if abs(combined_duration - current_time) > 0.05:
        raise ValueError(
            "Combined audio duration mismatch."
        )

    result.update({
        "status": "adaptive_voice_ready",
        "voice_package": deepcopy(voice_package),
        "combined_audio": combined_audio,
        "actual_duration": combined_duration,
        "duration_difference": (
            combined_duration
            - result["target_duration"]
        ),
        "voice_generation_completed": True,
        "voice_report": {
            "status": "completed",
            "scene_count": len(scenes),
            "total_duration_seconds": combined_duration,
            "timing_source": "measured_wav_duration",
            "synchronization_level": "scene_level",
            "stage_synchronization_ready": False,
            "renderer_synchronization_verified": False,
            "additional_ai_calls": 0,
        },
    })

    validate_adaptive_scene_package(result)

    print("[ADAPTIVE VOICE] All scenes ready.")
    print("[ADAPTIVE VOICE] Scene count:", len(scenes))
    print(
        "[ADAPTIVE VOICE] Total duration:",
        round(combined_duration, 3)
    )

    return result


# ==========================================
# 3. Generate variable-length narration
# ==========================================

def generate_adaptive_voice(
    educational_package,
    output_dir="outputs/adaptive_voice",
    rate=150,
    volume=1.0,
    voice_id=None
):

    validate_adaptive_scene_package(
        educational_package
    )

    if educational_package["status"] != (
        "adaptive_instructions_ready"
    ):
        raise ValueError(
            "Adaptive instructions must be ready."
        )

    for scene in educational_package["scenes"]:

        if scene.get("instruction_validated") is not True:
            raise ValueError(
                "Unvalidated animation instruction."
            )

        if len(scene.get("narration_segments", [])) != 1:
            raise ValueError(
                "Expected one narration segment per scene."
            )

    voice_input = build_adaptive_voice_input(
        educational_package
    )

    run_directory = (
        Path(output_dir)
        / uuid4().hex[:12]
    ).resolve()

    print("[ADAPTIVE VOICE] Starting voice generation.")
    print(
        "[ADAPTIVE VOICE] Scenes:",
        voice_input["scene_count"]
    )

    voice_package = generate_voice_package(
        script=voice_input,
        output_dir=run_directory,
        rate=rate,
        volume=volume,
        voice_id=voice_id,
    )

    return attach_adaptive_voice_package(
        educational_package,
        voice_package
    )