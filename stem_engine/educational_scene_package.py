
from copy import deepcopy
import math


SCENE_ROLES = (
    "Introduction",
    "Core Components",
    "Working Mechanism",
    "Mathematical or Logical Model",
    "Worked Example or Application",
    "Summary",
)

SUPPORTED_LEVELS = (
    "beginner",
    "intermediate",
    "advanced",
)


def create_scene_package(
    topic,
    subject,
    level="beginner",
    dimension="2d",
    target_duration=60,
):
    """Create the initial six-scene educational package."""

    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("Topic must not be empty.")

    if not isinstance(subject, str) or not subject.strip():
        raise ValueError("Subject must not be empty.")

    if level not in SUPPORTED_LEVELS:
        raise ValueError("Unsupported educational level.")

    if dimension not in ("2d", "3d"):
        raise ValueError("Unsupported animation dimension.")

    if (
        isinstance(target_duration, bool)
        or not isinstance(target_duration, (int, float))
        or not math.isfinite(target_duration)
        or target_duration <= 0
    ):
        raise ValueError("Target duration must be positive.")

    scenes = []

    for number, role in enumerate(SCENE_ROLES, start=1):
        scenes.append({
            "scene_number": number,
            "scene_title": role,
            "purpose": role,
            "narration": "",
            "component_type": None,
            "animation_instruction": None,
            "estimated_duration": target_duration / 6,
            "duration_seconds": None,
            "audio_path": None,
            "video_path": None,
        })

    return {
        "schema_version": "1.0",
        "status": "draft",
        "generation_mode": "educational_animation",
        "topic": topic.strip(),
        "subject": subject.strip(),
        "level": level,
        "dimension": dimension,
        "aspect_ratio": "9:16",
        "target_duration": target_duration,
        "actual_duration": None,
        "scene_count": 6,
        "scenes": scenes,
        "factual_accuracy_verified": False,
    }


def validate_scene_package(package):
    """Validate the structure of a draft educational package."""

    errors = []

    if not isinstance(package, dict):
        return {
            "valid": False,
            "errors": ["Package must be a dictionary."],
        }

    scenes = package.get("scenes")

    if not isinstance(scenes, list) or len(scenes) != 6:
        return {
            "valid": False,
            "errors": ["Exactly six scenes are required."],
        }

    if package.get("scene_count") != 6:
        errors.append("Invalid scene count.")

    for field in ("topic", "subject"):
        value = package.get(field)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"Missing or invalid {field}.")

    if package.get("level") not in SUPPORTED_LEVELS:
        errors.append("Invalid educational level.")

    if package.get("dimension") not in ("2d", "3d"):
        errors.append("Invalid animation dimension.")

    if package.get("aspect_ratio") != "9:16":
        errors.append("Invalid aspect ratio.")

    target = package.get("target_duration")

    if (
        isinstance(target, bool)
        or not isinstance(target, (int, float))
        or not math.isfinite(target)
        or target <= 0
    ):
        errors.append("Invalid target duration.")

    for number, scene in enumerate(scenes, start=1):

        if not isinstance(scene, dict):
            errors.append(f"Scene {number} is invalid.")
            continue

        if scene.get("scene_number") != number:
            errors.append(f"Incorrect scene order at {number}.")

        if scene.get("scene_title") != SCENE_ROLES[number - 1]:
            errors.append(f"Incorrect role for scene {number}.")

        duration = scene.get("estimated_duration")

        if (
            isinstance(duration, bool)
            or not isinstance(duration, (int, float))
            or not math.isfinite(duration)
            or duration <= 0
        ):
            errors.append(
                f"Invalid estimated duration for scene {number}."
            )

    return {
        "valid": not errors,
        "errors": errors,
    }


def build_voice_input(package):
    """Convert completed scene narration into Voice Agent input."""

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    scenes = []

    for scene in package["scenes"]:

        narration = scene.get("narration")

        if not isinstance(narration, str) or not narration.strip():
            raise ValueError(
                f"Scene {scene['scene_number']} has no narration."
            )

        scenes.append({
            "scene_number": scene["scene_number"],
            "narration": narration.strip(),
        })

    return {
        "topic": package["topic"],
        "scenes": deepcopy(scenes),
    }
