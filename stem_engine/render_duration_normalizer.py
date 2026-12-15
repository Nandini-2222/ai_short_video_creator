
"""
Normalize educational animation duration
to measured narration duration using FFmpeg.
"""

import math
import shutil
import subprocess

from pathlib import Path

from .educational_video_assembly import (
    probe_video,
)


def normalize_rendered_duration(
    video_path,
    target_duration,
    fps=30,
):

    source = Path(video_path).resolve()

    if not source.is_file():
        raise FileNotFoundError(source)

    if (
        isinstance(target_duration, bool)
        or not isinstance(target_duration, (int, float))
        or not math.isfinite(target_duration)
        or target_duration <= 0
    ):
        raise ValueError(
            "Invalid target duration."
        )

    if fps not in (24, 30, 60):
        raise ValueError("Invalid frame rate.")

    info = probe_video(source)

    original_duration = float(
        info["duration_seconds"]
    )

    if (
        not math.isfinite(original_duration)
        or original_duration <= 0
    ):
        raise ValueError(
            "Invalid original video duration."
        )

    if abs(
        original_duration - target_duration
    ) <= 0.08:

        return str(source)

    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg:
        raise FileNotFoundError(
            "FFmpeg is not available in PATH."
        )

    output = source.with_name(
        source.stem + "_normalized.mp4"
    )

    factor = (
        target_duration / original_duration
    )

    frame_count = max(
        1,
        round(target_duration * fps),
    )

    filters = (
        f"setpts={factor:.12f}*PTS,"
        f"fps={fps},"
        "tpad=stop_mode=clone:stop_duration=1"
    )

    command = [
        ffmpeg,
        "-y",
        "-i",
        str(source),
        "-vf",
        filters,
        "-frames:v",
        str(frame_count),
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(output),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=600,
    )

    if result.returncode != 0:
        raise RuntimeError(
            result.stderr[-4000:]
        )

    normalized = probe_video(output)

    final_duration = float(
        normalized["duration_seconds"]
    )

    difference = abs(
        final_duration - target_duration
    )

    if difference > 0.10:
        raise RuntimeError(
            "Normalized duration mismatch."
        )

    print(
        "[DURATION NORMALIZER] Original:",
        round(original_duration, 3),
    )

    print(
        "[DURATION NORMALIZER] Target:",
        round(target_duration, 3),
    )

    print(
        "[DURATION NORMALIZER] Final:",
        round(final_duration, 3),
    )

    print(
        "[DURATION NORMALIZER] SUCCESS"
    )

    return str(output)
