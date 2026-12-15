
import json
import os
import subprocess
import re

from pathlib import Path
from uuid import uuid4
from copy import deepcopy

from .render_duration_normalizer import (
    normalize_rendered_duration,
)

from .educational_video_assembly import (
    probe_video,
    validate_rendered_scenes,
)

from .educational_scene_package import (
    validate_scene_package,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_RENDER_ROOT = Path(
    os.environ.get("EDUCATIONAL_RENDER_ROOT")
    or str(Path.home() / "edu_renders")
)

MANIM_PYTHON = (
    PROJECT_ROOT
    / "manim_venv"
    / "Scripts"
    / "python.exe"
)

RENDERER_FILE = (
    PROJECT_ROOT
    / "animation_engine"
    / "educational_scene_renderer.py"
)

SPECIALIZED_RENDERER_FILE = (
    PROJECT_ROOT
    / "animation_engine"
    / "specialized_scene_renderer.py"
)


def create_safe_name(topic):
    """Convert a topic into a safe filename."""

    name = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        str(topic),
    ).strip("_")

    return name[:80] or "educational_video"


def validate_rendering_environment():
    """Check the required rendering environment."""

    if not MANIM_PYTHON.is_file():

        raise FileNotFoundError(
            f"Manim Python not found: {MANIM_PYTHON}"
        )

    if not RENDERER_FILE.is_file():

        raise FileNotFoundError(
            f"Renderer not found: {RENDERER_FILE}"
        )

    return True


def build_render_command(
    output_name,
    media_dir,
    width=720,
    height=1280,
    fps=30,
    renderer_file=None,
    renderer_class="EducationalSceneRenderer",
):
    """Build a Manim subprocess command."""

    if (
        type(width) is not int
        or type(height) is not int
        or width <= 0
        or height <= 0
        or width % 2 != 0
        or height % 2 != 0
    ):
        raise ValueError(
            "Resolution must contain positive even integers."
        )

    if width * 16 != height * 9:

        raise ValueError(
            "Educational videos require a 9:16 aspect ratio."
        )

    if type(fps) is not int or fps not in (24, 30, 60):

        raise ValueError(
            "Supported frame rates: 24, 30 and 60."
        )

    if renderer_file is None:
        renderer_file = RENDERER_FILE

    if not Path(renderer_file).is_file():
        raise FileNotFoundError(renderer_file)

    return [
        str(MANIM_PYTHON),
        "-m",
        "manim",
        "--disable_caching",
        "--media_dir",
        str(Path(media_dir).resolve()),
        "-r",
        f"{width},{height}",
        "--fps",
        str(fps),
        "-o",
        output_name,
        str(renderer_file),
        renderer_class,
    ]


def find_rendered_video(
    media_dir,
    output_name,
):
    """Find the final rendered MP4 file."""

    matches = [
        path
        for path in Path(media_dir).rglob(
            f"{output_name}.mp4"
        )
        if path.is_file()
        and "partial_movie_files" not in path.parts
    ]

    if len(matches) != 1:

        raise RuntimeError(
            f"Expected one rendered video for "
            f"{output_name}, found {len(matches)}."
        )

    return matches[0].resolve()


def render_single_scene(
    package_path,
    scene_number,
    output_name,
    media_dir,
    width=720,
    height=1280,
    fps=30,
    timeout=600,
):
    """Automatically render one educational scene."""

    if (
        type(scene_number) is not int
        or scene_number not in range(1, 7)
    ):
        raise ValueError(
            "Scene number must be between 1 and 6."
        )

    package_path = Path(package_path).resolve()

    if not package_path.is_file():

        raise FileNotFoundError(package_path)

    media_dir = Path(media_dir).resolve()

    media_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Pass environment variables only to the child process.
    env = os.environ.copy()

    env["EDUCATIONAL_SCENE_FILE"] = str(
        package_path
    )

    env["EDUCATIONAL_SCENE_NUMBER"] = str(
        scene_number
    )

    package = json.loads(
        package_path.read_text(
            encoding="utf-8"
        )
    )

    scene = package["scenes"][scene_number - 1]

    instruction = scene["animation_instruction"]

    specialized = (
        package.get("source_component")
        == "specialized"
    )

    renderer_file = RENDERER_FILE

    renderer_class = "EducationalSceneRenderer"

    if specialized:

        renderer_file = SPECIALIZED_RENDERER_FILE

        dimension = instruction["dimension"]

        if dimension == "3d":

            renderer_class = (
                "SpecializedEducational3DRenderer"
            )

        elif dimension == "2d":

            renderer_class = (
                "SpecializedEducationalSceneRenderer"
            )

        else:

            raise ValueError(
                f"Unsupported dimension: {dimension}"
            )

    print(
        "[AUTO RENDERER] Selected class:",
        renderer_class,
        flush=True,
    )

    command = build_render_command(
        output_name=output_name,
        media_dir=media_dir,
        width=width,
        height=height,
        fps=fps,
        renderer_file=renderer_file,
        renderer_class=renderer_class,
    )

    print(
        f"[AUTO RENDERER] Rendering scene "
        f"{scene_number}/6...",
        flush=True,
    )

    log_path = (
        media_dir
        / f"scene_{scene_number:02d}_render.log"
    )

    try:

        with log_path.open(
            "w",
            encoding="utf-8",
        ) as log:

            result = subprocess.run(
                command,
                cwd=str(PROJECT_ROOT),
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                timeout=timeout,
            )

    except subprocess.TimeoutExpired as error:

        raise RuntimeError(
            f"Scene {scene_number} exceeded "
            f"the rendering timeout. Log: {log_path}"
        ) from error

    if result.returncode != 0:

        details = log_path.read_text(
            encoding="utf-8",
            errors="replace",
        )[-4000:]

        raise RuntimeError(
            f"Scene {scene_number} rendering failed.\n"
            f"Log: {log_path}\n"
            f"{details}"
        )

    video_path = find_rendered_video(
        media_dir,
        output_name,
    )

    if specialized:

        video_path = normalize_rendered_duration(
            video_path=video_path,
            target_duration=scene["duration_seconds"],
            fps=fps,
        )

    info = probe_video(video_path)

    print(
        f"[AUTO RENDERER] Scene {scene_number} "
        f"completed: "
        f"{info['duration_seconds']:.3f}s",
        flush=True,
    )

    return str(video_path)


def render_all_educational_scenes(
    educational_package,
    output_dir=None,
    width=720,
    height=1280,
    fps=30,
    timeout_per_scene=600,
):
    """Automatically render and validate all six scenes."""

    package = deepcopy(educational_package)

    validation = validate_scene_package(package)

    if not validation["valid"]:

        raise ValueError(
            validation["errors"]
        )

    if package.get("status") != "voice_ready":

        raise ValueError(
            "Voice-ready educational package is required."
        )

    if package.get("dimension") != "2d":

        raise NotImplementedError(
            "Automatic 3D rendering is not implemented yet."
        )

    for scene in package["scenes"]:

        if not scene.get("animation_instruction"):

            raise ValueError(
                f"Missing animation instruction for "
                f"scene {scene['scene_number']}."
            )

        duration = scene.get("duration_seconds")

        if (
            not isinstance(duration, (int, float))
            or isinstance(duration, bool)
            or not 0 < duration < float("inf")
        ):

            raise ValueError(
                f"Invalid duration for "
                f"scene {scene['scene_number']}."
            )

    validate_rendering_environment()

    safe_topic = create_safe_name(
        package["topic"]
    )

    if output_dir is None:
        output_dir = DEFAULT_RENDER_ROOT

    run_dir = (
    Path(output_dir).resolve()
    / f"{safe_topic[:20]}_{uuid4().hex}"
)

    run_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    media_dir = run_dir / "media"

    package_path = (
        run_dir / "voice_ready_package.json"
    )

    package_path.write_text(
        json.dumps(
            package,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print(
        "[AUTO RENDERER] Topic:",
        package["topic"],
    )

    print(
        "[AUTO RENDERER] Output directory:",
        run_dir,
    )

    visual_paths = []

    for scene_number in range(1, 7):

        output_name = (
            f"{safe_topic}_Scene_{scene_number:02d}"
        )

        video_path = render_single_scene(
            package_path=package_path,
            scene_number=scene_number,
            output_name=output_name,
            media_dir=media_dir,
            width=width,
            height=height,
            fps=fps,
            timeout=timeout_per_scene,
        )

        visual_paths.append(video_path)

    reports = validate_rendered_scenes(
        package,
        visual_paths,
        width=width,
        height=height,
        fps=fps,
    )

    for scene, report in zip(
        package["scenes"],
        reports,
    ):

        scene["video_path"] = report["path"]

        scene["rendered_duration_seconds"] = (
            report["duration_seconds"]
        )

    manifest_path = (
        run_dir / "render_manifest.json"
    )

    result = {
        "status": "rendering_completed",
        "topic": package["topic"],
        "subject": package["subject"],
        "dimension": package["dimension"],
        "scene_count": 6,
        "width": width,
        "height": height,
        "fps": fps,
        "visual_paths": visual_paths,
        "render_validation": reports,
        "total_rendered_duration": round(
            sum(
                report["duration_seconds"]
                for report in reports
            ),
            6,
        ),
        "educational_package": package,
        "manifest_path": str(manifest_path),
        "output_directory": str(run_dir),
    }

    manifest_path.write_text(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    print(
        "[AUTO RENDERER] All six scenes completed."
    )

    print(
        "[AUTO RENDERER] Manifest:",
        manifest_path,
    )

    return result
