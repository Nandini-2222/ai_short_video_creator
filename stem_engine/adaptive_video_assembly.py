import json
import math
import shutil
import subprocess

from copy import deepcopy
from pathlib import Path
from fractions import Fraction
from uuid import uuid4

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
)


def run_command(command):

    result = subprocess.run(
        [str(x) for x in command],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=900,
    )

    if result.returncode != 0:
        raise RuntimeError(result.stderr[-6000:])

    return result.stdout


def probe_media(path):

    output = run_command([
        "ffprobe",
        "-v", "error",
        "-show_streams",
        "-show_format",
        "-of", "json",
        str(path),
    ])

    return json.loads(output)


def assemble_adaptive_video(
    package,
    visual_paths,
    output_dir="outputs/adaptive_video",
    width=720,
    height=1280,
    fps=30,
):

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_voice_ready":
        raise ValueError(
            "Adaptive voice-ready package required."
        )

    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg not found.")

    if not shutil.which("ffprobe"):
        raise RuntimeError("FFprobe not found.")

    result = deepcopy(package)

    scenes = result["scenes"]
    count = len(scenes)

    if len(visual_paths) != count:
        raise ValueError(
            "Animation count does not match scene count."
        )

    paths = [
        Path(path).resolve()
        for path in visual_paths
    ]

    if len(set(paths)) != count:
        raise ValueError("Duplicate animation files.")

    run_dir = (
        Path(output_dir) / uuid4().hex[:12]
    ).resolve()

    run_dir.mkdir(parents=True, exist_ok=True)

    normalized_paths = []
    manifest = []
    cumulative_duration = 0.0
    previous_frames = 0

    print("[ADAPTIVE ASSEMBLY] Topic:", result["topic"])
    print("[ADAPTIVE ASSEMBLY] Scenes:", count)

    for index, (scene, path) in enumerate(
        zip(scenes, paths),
        start=1
    ):

        if scene["scene_number"] != index:
            raise ValueError("Invalid scene order.")

        if not path.is_file():
            raise FileNotFoundError(path)

        audio_path = Path(scene["audio_path"])

        if not audio_path.is_file():
            raise FileNotFoundError(audio_path)

        duration = float(scene["duration_seconds"])

        if not math.isfinite(duration) or duration <= 0:
            raise ValueError("Invalid scene duration.")

        media = probe_media(path)

        video = next(
            (
                stream
                for stream in media["streams"]
                if stream["codec_type"] == "video"
            ),
            None
        )

        if video is None:
            raise ValueError(
                f"No video stream in scene {index}"
            )

        actual_duration = float(
            video.get("duration")
            or media["format"]["duration"]
        )

        if (
            not math.isfinite(actual_duration)
            or actual_duration <= 0
        ):
            raise ValueError("Invalid video duration.")

        if (
            video["width"] != width
            or video["height"] != height
        ):
            raise ValueError(
                f"Resolution mismatch in scene {index}"
            )

        actual_fps = float(
            Fraction(video["r_frame_rate"])
        )

        if abs(actual_fps - fps) > 0.01:
            raise ValueError(
                f"Frame rate mismatch in scene {index}"
            )

        if abs(actual_duration - duration) > 0.15:
            raise ValueError(
                f"Duration mismatch in scene {index}"
            )

        # Use cumulative frame rounding to avoid
        # accumulating timing errors across scenes.

        cumulative_duration += duration

        cumulative_frames = round(
            cumulative_duration * fps
        )

        target_frames = (
            cumulative_frames - previous_frames
        )

        scene_start_frame = previous_frames
        previous_frames = cumulative_frames

        action_ready = bool(
            scene.get("action_narration_ready")
        )

        if action_ready:

            if not scene.get("action_rendering_verified"):
                raise RuntimeError(
                    "Unverified action animation."
                )

            timeline = scene["action_timeline"]

            source_frames = int(video["nb_frames"])

            if source_frames != timeline["total_frames"]:
                raise RuntimeError(
                    "Action source frame count mismatch."
                )

            if abs(target_frames - source_frames) > 1:
                raise RuntimeError(
                    "Assembly would alter action timing."
                )

        if target_frames <= 0:
            raise ValueError("Invalid frame count.")

        normalized_path = (
            run_dir / f"scene_{index:02d}.mp4"
        )

        print(
            f"[NORMALIZING] Scene {index}/{count}"
        )

        run_command([
            "ffmpeg",
            "-y",
            "-i", str(path),
            "-vf",
            (
                f"fps={fps},"
                "tpad=stop_mode=clone:stop_duration=1"
            ),
            "-frames:v", str(target_frames),
            "-an",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            str(normalized_path),
        ])

        if action_ready:

            normalized_media = probe_media(normalized_path)

            normalized_stream = next(
                stream
                for stream in normalized_media["streams"]
                if stream["codec_type"] == "video"
            )

            if int(normalized_stream["nb_frames"]) != target_frames:
                raise RuntimeError(
                    "Assembly frame count mismatch."
                )

            scene["action_assembly_report"] = {
                "source_frames": source_frames,
                "assembled_frames": target_frames,
                "end_frame_adjustment": (
                    target_frames - source_frames
                ),
                "global_start_frame": scene_start_frame,
                "global_end_frame": cumulative_frames,
                "speed_changed": False,
                "manual_playback_verified": False,
            }

        normalized_paths.append(normalized_path)

        scene.update({
            "video_path": str(path),
            "rendered_duration_seconds": actual_duration,
            "render_status": "ready",
        })

        manifest.append({
            "scene_number": index,
            "source_video": str(path),
            "normalized_video": str(normalized_path),
            "audio_path": str(audio_path),
            "audio_duration": duration,
            "original_video_duration": actual_duration,
            "normalized_frames": target_frames,
        })

    # Concatenate normalized scene videos.

    concat_path = run_dir / "concat.txt"

    concat_path.write_text(
        "\n".join(
            f"file '{path.name}'"
            for path in normalized_paths
        ),
        encoding="utf-8",
    )

    silent_video = run_dir / "combined_animation.mp4"

    print("[ADAPTIVE ASSEMBLY] Combining animations.")

    run_command([
        "ffmpeg",
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_path),
        "-c", "copy",
        str(silent_video),
    ])

    # Attach the original combined narration.

    combined_audio = Path(
        result["combined_audio"]
    ).resolve()

    if not combined_audio.is_file():
        raise FileNotFoundError(combined_audio)

    final_video = run_dir / "final_video.mp4"

    print("[ADAPTIVE ASSEMBLY] Adding narration.")

    run_command([
        "ffmpeg",
        "-y",
        "-i", str(silent_video),
        "-i", str(combined_audio),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_video),
    ])

    # Validate the completed video.

    final_media = probe_media(final_video)

    final_duration = float(
        final_media["format"]["duration"]
    )

    stream_types = {
        stream["codec_type"]
        for stream in final_media["streams"]
    }

    if not {"video", "audio"}.issubset(stream_types):
        raise RuntimeError(
            "Final video is missing audio or video."
        )

    final_stream = next(
        stream
        for stream in final_media["streams"]
        if stream["codec_type"] == "video"
    )

    if (
        final_stream["width"] != width
        or final_stream["height"] != height
    ):
        raise RuntimeError("Final resolution mismatch.")

    if abs(
        float(Fraction(final_stream["r_frame_rate"])) - fps
    ) > 0.01:
        raise RuntimeError("Final frame rate mismatch.")

    difference = abs(
        final_duration - result["actual_duration"]
    )

    if difference > 0.25:
        raise RuntimeError(
            f"Final duration mismatch: {difference}"
        )

    action_scenes = [
        scene for scene in scenes
        if scene.get("action_narration_ready")
    ]

    if action_scenes:

        if int(final_stream["nb_frames"]) != previous_frames:
            raise RuntimeError(
                "Final assembled frame count mismatch."
            )

    result["action_synchronization_report"] = {
        "status": (
            "action_timing_preserved"
            if action_scenes else "not_applicable"
        ),
        "action_scene_count": len(action_scenes),
        "verified_scene_numbers": [
            scene["scene_number"]
            for scene in action_scenes
        ],
        "total_actions": sum(
            scene["action_timeline"]["action_count"]
            for scene in action_scenes
        ),
        "maximum_renderer_boundary_error_frames": max(
            (
                scene["action_synchronization_report"][
                    "maximum_boundary_error_frames"
                ]
                for scene in action_scenes
            ),
            default=None,
        ),
        "renderer_synchronization_verified": bool(action_scenes),
        "manual_playback_verified": False,
        "additional_ai_calls": 0,
    }

    result.update({
        "status": "adaptive_video_ready",
        "rendering_completed": True,
        "video_assembly_completed": True,
        "final_video": str(final_video),
        "final_video_duration": final_duration,
        "assembly_report": {
            "scene_count": count,
            "width": width,
            "height": height,
            "fps": fps,
            "duration_difference": difference,
            "additional_ai_calls": 0,
            "scene_manifest": manifest,
        },
    })

    validate_adaptive_scene_package(result)

    manifest_path = run_dir / "final_package.json"

    result["manifest_path"] = str(manifest_path)

    manifest_path.write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8",
    )

    print("[ADAPTIVE ASSEMBLY] Completed.")
    print("Final video:", final_video)
    print("Duration:", final_duration)

    return result