
import json
import math
import subprocess

from copy import deepcopy
from pathlib import Path
from uuid import uuid4


def probe_video(video_path):
    """Inspect the actual video file using FFprobe."""

    path = Path(video_path).resolve()

    if not path.is_file():
        raise FileNotFoundError(
            f"Video not found: {path}"
        )

    command = [
        "ffprobe",
        "-v", "error",
        "-show_streams",
        "-show_format",
        "-of", "json",
        str(path),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True,
    )

    data = json.loads(result.stdout)

    streams = data.get("streams", [])

    video_stream = next(
        (
            stream for stream in streams
            if stream.get("codec_type") == "video"
        ),
        None,
    )

    audio_stream = next(
        (
            stream for stream in streams
            if stream.get("codec_type") == "audio"
        ),
        None,
    )

    if video_stream is None:
        raise ValueError(
            f"No video stream found: {path}"
        )

    rate = video_stream["r_frame_rate"]

    numerator, denominator = rate.split("/")

    fps = float(numerator) / float(denominator)

    duration = float(
        video_stream.get("duration")
        or data["format"]["duration"]
    )

    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid video duration.")

    return {
        "path": str(path),
        "width": video_stream["width"],
        "height": video_stream["height"],
        "fps": fps,
        "duration_seconds": duration,
        "has_audio": audio_stream is not None,
        "audio_duration_seconds": (
            float(audio_stream["duration"])
            if audio_stream
            and audio_stream.get("duration")
            not in (None, "N/A")
            else None
        ),
    }


def validate_rendered_scenes(
    educational_package,
    visual_paths,
    width=720,
    height=1280,
    fps=30,
    tolerance=0.15,
):
    """Validate six rendered educational scenes."""

    if educational_package.get("status") != "voice_ready":
        raise ValueError(
            "Voice-ready educational package is required."
        )

    if len(visual_paths) != 6:
        raise ValueError(
            "Exactly six rendered videos are required."
        )

    scenes = educational_package["scenes"]

    if len(scenes) != 6:
        raise ValueError(
            "Exactly six educational scenes are required."
        )

    paths = [
        Path(path).resolve()
        for path in visual_paths
    ]

    if len(set(paths)) != 6:
        raise ValueError(
            "Duplicate scene video paths."
        )

    reports = []

    for index, (scene, path) in enumerate(
        zip(scenes, paths),
        start=1,
    ):

        if scene["scene_number"] != index:
            raise ValueError(
                "Incorrect educational scene order."
            )

        info = probe_video(path)

        if (
            info["width"] != width
            or info["height"] != height
        ):
            raise ValueError(
                f"Scene {index}: incorrect resolution."
            )

        if abs(info["fps"] - fps) > 0.01:
            raise ValueError(
                f"Scene {index}: incorrect frame rate."
            )

        if info["has_audio"]:
            raise ValueError(
                f"Scene {index}: expected silent animation."
            )

        target = float(scene["duration_seconds"])

        if not math.isfinite(target) or target <= 0:
            raise ValueError(
                f"Scene {index}: invalid audio duration."
            )

        difference = (
            info["duration_seconds"] - target
        )

        if abs(difference) > tolerance:
            raise ValueError(
                f"Scene {index}: duration mismatch "
                f"of {difference:.3f} seconds."
            )

        info["scene_number"] = index
        info["audio_target_duration"] = target
        info["duration_difference"] = round(
            difference, 6
        )

        reports.append(info)

        print(
            f"[VALIDATION] Scene {index}: "
            f"{info['duration_seconds']:.3f}s "
            f"(difference: {difference:+.3f}s)"
        )

    return reports


def assemble_educational_video(
    educational_package,
    visual_paths,
    output_dir="outputs/educational_video",
    width=720,
    height=1280,
    fps=30,
):
    """Reuse the existing Video Agent."""

    package = deepcopy(educational_package)

    reports = validate_rendered_scenes(
        package,
        visual_paths,
        width=width,
        height=height,
        fps=fps,
    )

    # Reuse the original agent without modifying it.
    from agents.video_agent import build_video_package

    run_dir = (
        Path(output_dir).resolve()
        / uuid4().hex
    )

    run_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    output_path = (
        run_dir / "final_educational_video.mp4"
    )

    print("[EDUCATIONAL VIDEO] Starting assembly")

    video_package = build_video_package(
        voice_package=package["voice_package"],
        visual_paths=[
            report["path"]
            for report in reports
        ],
        output_path=output_path,
        width=width,
        height=height,
        fps=fps,
    )

    final_info = probe_video(
        video_package["path"]
    )

    if not final_info["has_audio"]:
        raise RuntimeError(
            "Final video has no audio stream."
        )

    if (
        final_info["width"] != width
        or final_info["height"] != height
    ):
        raise RuntimeError(
            "Final video resolution is incorrect."
        )

    if abs(final_info["fps"] - fps) > 0.01:
        raise RuntimeError(
            "Final video frame rate is incorrect."
        )

    difference = (
        final_info["duration_seconds"]
        - package["actual_duration"]
    )

    if abs(difference) > 0.25:
        raise RuntimeError(
            "Final video duration mismatch: "
            f"{difference:.3f} seconds."
        )

    audio_duration = final_info[
        "audio_duration_seconds"
    ]

    if (
        audio_duration is not None
        and abs(
            audio_duration
            - package["actual_duration"]
        ) > 0.25
    ):
        raise RuntimeError(
            "Final audio duration mismatch."
        )

    # Correct metadata for our educational mode.
    video_package["visual_mode"] = (
        "manim_educational_animation"
    )

    for scene, report in zip(
        package["scenes"],
        reports,
    ):

        scene["video_path"] = report["path"]

        scene["rendered_duration_seconds"] = (
            report["duration_seconds"]
        )

    package["render_validation"] = reports
    package["video_package"] = video_package
    package["final_video"] = final_info

    package["final_video_duration_difference"] = (
        round(difference, 6)
    )

    package["status"] = "video_ready"

    manifest = run_dir / "educational_video_package.json"

    package["manifest_path"] = str(manifest)

    manifest.write_text(
        json.dumps(
            package,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print("[EDUCATIONAL VIDEO] Assembly completed")
    print("[EDUCATIONAL VIDEO] Saved:", output_path)
    print(
        "[EDUCATIONAL VIDEO] Duration:",
        final_info["duration_seconds"],
    )

    return package
