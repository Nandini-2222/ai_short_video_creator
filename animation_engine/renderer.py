
"""Select and render a Manim animation for a registered concept."""

import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ANIMATION_DIR = Path(__file__).resolve().parent

# Connect registered concepts to their existing Manim scene classes.
RENDERERS = {
    "free_fall": {
        "file": ANIMATION_DIR / "free_fall_simulation.py",
        "scene": "FreeFallSimulation",
    },
    "gradient_descent": {
        "file": ANIMATION_DIR / "gradient_descent_simulation.py",
        "scene": "GradientDescentSimulation",
    },
}

def get_renderer(concept_id):
    """Return the renderer configuration for a concept."""
    return RENDERERS.get(concept_id)


def render_concept(concept_id, quality="low"):
    """Render a registered concept and return the generated video path."""

    renderer = get_renderer(concept_id)

    if renderer is None:
        raise ValueError(
            f"No animation renderer is implemented for: {concept_id}"
        )

    if quality not in {"low", "medium", "high"}:
        raise ValueError("Quality must be low, medium, or high.")

    quality_flags = {
        "low": "-ql",
        "medium": "-qm",
        "high": "-qh",
    }

    animation_file = renderer["file"]
    scene_name = renderer["scene"]

    if not animation_file.exists():
        raise FileNotFoundError(
            f"Animation file not found: {animation_file}"
        )

    command = [
        sys.executable,
        "-m",
        "manim",
        quality_flags[quality],
        str(animation_file),
        scene_name,
    ]

    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Manim rendering failed:\n" + result.stderr[-4000:]
        )

    video_path = (
        PROJECT_ROOT
        / "media"
        / "videos"
        / animation_file.stem
        / {
            "low": "480p15",
            "medium": "720p30",
            "high": "1080p60",
        }[quality]
        / f"{scene_name}.mp4"
    )

    if not video_path.exists():
        raise FileNotFoundError(
            f"Manim finished, but the expected video was not found: "
            f"{video_path}"
        )

    return video_path
