
"""
Adaptive segment voice integration.

Supports variable-length educational packages.
Measures real WAV durations and builds action timelines.
"""

from copy import deepcopy
from pathlib import Path
from uuid import uuid4

from agents.voice_agent import generate_voice_package

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
)

from .adaptive_voice_integration import (
    measure_audio_duration,
)

from .segment_voice_integration import (
    combine_audio_files,
)

from .action_narration import (
    validate_action_narration,
    normalize_text,
)

from .action_timeline import (
    build_action_timeline,
)


def generate_adaptive_segment_voice(
    package,
    output_dir="outputs/adaptive_segment_voice",
    rate=150,
    volume=1.0,
    voice_id=None,
    fps=30,
):

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Adaptive instructions required.")

    result = deepcopy(package)

    run_dir = (
        Path(output_dir) / uuid4().hex[:12]
    ).resolve()

    run_dir.mkdir(parents=True, exist_ok=False)

    entries = []

    for scene in result["scenes"]:

        if not scene.get("instruction_validated"):
            raise ValueError("Unvalidated instruction.")

        validate_action_narration(scene)

        for segment in scene["narration_segments"]:

            entries.append({
                "scene_number": len(entries) + 1,
                "narration": segment["narration"],
            })

    generated = generate_voice_package(
        script={
            "topic": result["topic"],
            "scene_count": len(entries),
            "scenes": entries,
        },
        output_dir=run_dir / "segments",
        rate=rate,
        volume=volume,
        voice_id=voice_id,
    )

    if generated.get("status") != "completed":
        raise RuntimeError("Voice generation failed.")

    audio_entries = generated["scenes"]

    if (
        len(audio_entries) != len(entries)
        or generated["scene_count"] != len(entries)
    ):
        raise ValueError("Generated segment count mismatch.")

    cursor = 0
    global_time = 0.0

    scene_audio_entries = []
    used_paths = set()
    action_scenes = []

    for scene in result["scenes"]:

        number = scene["scene_number"]

        scene_time = 0.0
        segment_paths = []
        timed_actions = []

        for segment in scene["narration_segments"]:

            audio = audio_entries[cursor]

            cursor += 1

            if audio["scene_number"] != cursor:
                raise ValueError("Audio order mismatch.")

            if normalize_text(audio["narration"]) != (
                normalize_text(segment["narration"])
            ):
                raise ValueError("Audio narration mismatch.")

            path = Path(audio["path"]).resolve()

            if path in used_paths:
                raise ValueError("Duplicate audio path.")

            used_paths.add(path)

            duration = measure_audio_duration(path)

            segment.update({
                "audio_path": str(path),
                "duration_seconds": duration,
                "start_time": scene_time,
                "end_time": scene_time + duration,
                "video_start_time": (
                    global_time + scene_time
                ),
                "video_end_time": (
                    global_time + scene_time + duration
                ),
            })

            scene_time += duration
            segment_paths.append(path)

            if scene.get("action_narration_ready"):

                timed_actions.append({
                    "action_id": segment[
                        "visual_reference"
                    ]["action_id"],
                    "label": segment["label"],
                    "duration_seconds": duration,
                })

            print(
                "[SEGMENT VOICE]",
                f"Scene {number}",
                f"Segment {segment['segment_number']}",
                f"{duration:.3f}s",
            )

        scene_audio = combine_audio_files(
            segment_paths,
            run_dir / f"scene_{number:02d}.wav",
        )

        duration = measure_audio_duration(scene_audio)

        if abs(duration - scene_time) > 0.05:
            raise ValueError("Scene audio duration mismatch.")

        scene.update({
            "audio_path": str(scene_audio),
            "duration_seconds": duration,
            "actual_start_time": global_time,
            "actual_end_time": global_time + duration,
            "voice_status": "ready",
        })

        scene["animation_instruction"][
            "duration_seconds"
        ] = duration

        if timed_actions:

            scene["action_timeline"] = (
                build_action_timeline(
                    timed_actions,
                    fps=fps,
                )
            )

            action_scenes.append(number)

        scene_audio_entries.append({
            "scene_number": number,
            "path": str(scene_audio),
            "narration": scene["narration"],
            "word_count": len(scene["narration"].split()),
            "duration_seconds": duration,
        })

        global_time += duration

    if cursor != len(audio_entries):
        raise ValueError("Unused audio segments.")

    combined_audio = combine_audio_files(
        [
            entry["path"]
            for entry in scene_audio_entries
        ],
        run_dir / "full_narration.wav",
    )

    total_duration = measure_audio_duration(
        combined_audio
    )

    if abs(total_duration - global_time) > 0.05:
        raise ValueError("Combined duration mismatch.")

    voice_package = {
        "status": "completed",
        "scenes": scene_audio_entries,
        "scene_count": len(scene_audio_entries),
        "total_words": sum(
            entry["word_count"]
            for entry in scene_audio_entries
        ),
        "total_duration_seconds": total_duration,
        "combined_audio": str(combined_audio),
        "output_dir": str(run_dir),
        "rate": rate,
        "volume": volume,
        "voice_id": voice_id or "",
    }

    result.update({
        "status": "adaptive_voice_ready",
        "voice_package": voice_package,
        "combined_audio": str(combined_audio),
        "actual_duration": total_duration,
        "duration_difference": (
            total_duration - result["target_duration"]
        ),
        "voice_generation_completed": True,
        "voice_report": {
            "status": "completed",
            "scene_count": len(scene_audio_entries),
            "segment_count": cursor,
            "total_duration_seconds": total_duration,
            "timing_source": "measured_wav_duration",
            "synchronization_level": "scene_level",
            "action_timeline_ready": bool(action_scenes),
            "action_timeline_scenes": action_scenes,
            "stage_synchronization_ready": False,
            "renderer_synchronization_verified": False,
            "additional_ai_calls": 0,
        },
    })

    validate_adaptive_scene_package(result)

    return result
