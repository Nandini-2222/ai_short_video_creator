
"""Centralized working-directory management."""

import os
import shutil

from pathlib import Path
from uuid import uuid4


MAX_WORK_ROOT = 100
MAX_OUTPUT_PATH = 240


def get_work_root():

    configured = os.environ.get("STEM_WORK_ROOT")

    root = Path(
        configured or (Path.home() / "sv")
    ).expanduser().resolve()

    if len(str(root)) > MAX_WORK_ROOT:
        raise ValueError(
            "STEM_WORK_ROOT is too long. "
            "Choose a shorter writable directory."
        )

    root.mkdir(parents=True, exist_ok=True)

    return root


def create_work_directory():

    root = get_work_root()

    for _ in range(10):

        path = root / uuid4().hex[:8]

        try:
            path.mkdir(exist_ok=False)
            return path
        except FileExistsError:
            continue

    raise RuntimeError(
        "Unable to allocate unique working directory."
    )


def allocate_pipeline_paths(output_dir):

    destination = Path(output_dir).resolve()

    run_dir = create_work_directory()

    export_dir = destination / run_dir.name

    if len(str(export_dir / "final_video.mp4")) > MAX_OUTPUT_PATH:
        raise ValueError(
            "Final output path is too long. "
            "Choose a shorter output directory."
        )

    return run_dir, export_dir


def allocate_render_directory(output_dir):

    requested = (
        Path(output_dir).resolve()
        / uuid4().hex[:8]
    )

    # Reserve space for Manim's nested media files.

    if len(str(requested)) > MAX_WORK_ROOT:
        return create_work_directory()

    requested.mkdir(
        parents=True,
        exist_ok=False,
    )

    return requested


def publish_final_video(source, export_dir):
    """Publish a new version without overwriting previous videos."""

    import os

    source = Path(source).resolve()

    if not source.is_file():
        raise FileNotFoundError(source)

    if source.stat().st_size == 0:
        raise ValueError("Cannot publish an empty video.")

    export_dir = Path(export_dir).resolve()

    export_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary = export_dir / (
        uuid4().hex + ".tmp"
    )

    try:

        shutil.copy2(source, temporary)

        if temporary.stat().st_size != source.stat().st_size:
            raise IOError("Incomplete video copy.")

        version = 1

        while True:

            filename = (
                "final_video.mp4"
                if version == 1
                else f"final_video_v{version:03d}.mp4"
            )

            destination = export_dir / filename

            if len(str(destination)) > MAX_OUTPUT_PATH:
                raise ValueError("Final output path is too long.")

            try:

                # Atomic publication without overwriting.
                os.link(temporary, destination)

            except FileExistsError:

                version += 1
                continue

            return str(destination)

    finally:

        if temporary.exists():
            temporary.unlink()

