
from copy import deepcopy
import math

from .adaptive_scene_planner import validate_adaptive_plan


MIN_SCENES = 6
MAX_SCENES = 18

VALID_DIMENSIONS = {"auto", "2d", "3d"}


# -----------------------------------------
# 1. Create variable-length scene package
# -----------------------------------------

def create_adaptive_scene_package(
    adaptive_plan,
    dimension="auto"
):

    if adaptive_plan.get("status") != "adaptive_scene_plan_ready":
        raise ValueError("A valid adaptive scene plan is required.")

    if dimension not in VALID_DIMENSIONS:
        raise ValueError("Invalid animation dimension.")

    validate_adaptive_plan(adaptive_plan)

    scenes = []

    for planned_scene in adaptive_plan["scenes"]:

        scene = deepcopy(planned_scene)

        scene.update({
            "narration": "",
            "narration_word_count": 0,
            "narration_segments": [],
            "display_content": [],
            "component_type": None,
            "render_type": None,
            "visual_dimension": None,
            "visual_strategy": None,
            "visual_selection_status": "pending",
            "animation_instruction": None,
            "instruction_validated": False,
            "specialized_rendering": None,
            "duration_seconds": None,
            "audio_path": None,
            "video_path": None,
            "rendered_duration_seconds": None,
            "content_status": "pending",
            "voice_status": "pending",
            "render_status": "pending",
        })

        scenes.append(scene)

    package = {
        "schema_version": "2.0",
        "status": "adaptive_package_ready",
        "generation_mode": "adaptive_educational_animation",
        "generation_route": "adaptive_scene_level",
        "topic": adaptive_plan["topic"],
        "subject": adaptive_plan["subject"],
        "scope": adaptive_plan["scope"],
        "level": adaptive_plan["level"],
        "dimension": dimension,
        "requested_dimension": dimension,
        "selected_dimension": None,
        "aspect_ratio": "9:16",
        "scene_count": len(scenes),
        "target_duration": adaptive_plan["target_duration"],
        "actual_duration": None,
        "learning_objectives": deepcopy(
            adaptive_plan["learning_objectives"]
        ),
        "complexity_analysis": deepcopy(
            adaptive_plan["complexity_analysis"]
        ),
        "duration_mode": adaptive_plan["duration_mode"],
        "scene_count_mode": adaptive_plan["scene_count_mode"],
        "research_report": deepcopy(
            adaptive_plan.get("research_report")
        ),
        "scenes": scenes,
        "source_component": None,
        "combined_audio": None,
        "final_video": None,
        "content_generated": False,
        "rendering_completed": False,
        "research_grounding_verified": False,
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0,
    }

    validate_adaptive_scene_package(package)

    print("[ADAPTIVE PACKAGE] Topic:", package["topic"])
    print("[ADAPTIVE PACKAGE] Subject:", package["subject"])
    print("[ADAPTIVE PACKAGE] Scenes:", package["scene_count"])
    print("[ADAPTIVE PACKAGE] Duration:", package["target_duration"])
    print("[ADAPTIVE PACKAGE] Validation successful.")

    return package


# -----------------------------------------
# 2. Validate variable-length package
# -----------------------------------------

def validate_adaptive_scene_package(package):

    if not isinstance(package, dict):
        raise ValueError("Package must be a dictionary.")

    if package.get("schema_version") != "2.0":
        raise ValueError("Invalid adaptive package version.")

    for field in ("topic", "subject", "level", "scope"):

        value = package.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid package field: {field}")

    if package.get("dimension") not in VALID_DIMENSIONS:
        raise ValueError("Invalid package dimension.")

    if package.get("aspect_ratio") != "9:16":
        raise ValueError("Invalid aspect ratio.")

    scenes = package.get("scenes")

    if not isinstance(scenes, list):
        raise ValueError("Scenes must be a list.")

    if not MIN_SCENES <= len(scenes) <= MAX_SCENES:
        raise ValueError("Unsupported number of scenes.")

    if package.get("scene_count") != len(scenes):
        raise ValueError("Scene count mismatch.")

    if scenes[0].get("role") != "introduction":
        raise ValueError("Introduction scene is required.")

    if scenes[-1].get("role") != "summary":
        raise ValueError("Summary scene is required.")

    target_duration = package.get("target_duration")

    if (
        type(target_duration) not in (int, float)
        or not math.isfinite(target_duration)
        or target_duration <= 0
    ):
        raise ValueError("Invalid target duration.")

    previous_end = 0
    covered_objectives = set()

    for index, scene in enumerate(scenes, start=1):

        if scene.get("scene_number") != index:
            raise ValueError(
                f"Invalid numbering at scene {index}."
            )

        for field in ("role", "scene_title", "purpose"):

            value = scene.get(field)

            if not isinstance(value, str) or not value.strip():
                raise ValueError(
                    f"Invalid {field} at scene {index}."
                )

        duration = scene.get("estimated_duration")

        if (
            type(duration) not in (int, float)
            or not math.isfinite(duration)
            or duration < 5
        ):
            raise ValueError(
                f"Invalid duration at scene {index}."
            )

        start = scene.get("start_time")
        end = scene.get("end_time")

        if start != previous_end:
            raise ValueError(
                f"Timeline gap at scene {index}."
            )

        if end != start + duration:
            raise ValueError(
                f"Timeline mismatch at scene {index}."
            )

        previous_end = end

        word_budget = scene.get("target_word_count")

        if type(word_budget) is not int or word_budget <= 0:
            raise ValueError(
                f"Invalid narration budget at scene {index}."
            )

        objectives = scene.get("learning_objectives", [])

        if not isinstance(objectives, list):
            raise ValueError("Invalid scene objectives.")

        if not all(
            isinstance(obj, str) and obj.strip()
            for obj in objectives
        ):
            raise ValueError("Invalid learning objective.")

        covered_objectives.update(objectives)

    if not math.isclose(
        previous_end,
        target_duration,
        abs_tol=0.001
    ):
        raise ValueError("Total planned duration mismatch.")

    required_objectives = set(
        package["learning_objectives"]
    )

    if not required_objectives.issubset(covered_objectives):
        raise ValueError("Learning objective coverage is incomplete.")

    return True


# -----------------------------------------
# 3. Prepare voice input
# -----------------------------------------

def build_adaptive_voice_input(package):

    validate_adaptive_scene_package(package)

    voice_scenes = []

    for scene in package["scenes"]:

        narration = scene.get("narration", "")

        if not isinstance(narration, str) or not narration.strip():
            raise ValueError(
                f"Narration missing in scene "
                f"{scene['scene_number']}."
            )

        voice_scenes.append({
            "scene_number": scene["scene_number"],
            "narration": narration.strip(),
        })

    return {
        "topic": package["topic"],
        "scene_count": len(voice_scenes),
        "scenes": voice_scenes,
    }


# -----------------------------------------
# 4. Package progress report
# -----------------------------------------

def get_adaptive_package_progress(package):

    validate_adaptive_scene_package(package)

    scenes = package["scenes"]

    content_ready = sum(
        scene["content_status"] == "ready"
        for scene in scenes
    )

    instructions_ready = sum(
        scene["instruction_validated"] is True
        for scene in scenes
    )

    voice_ready = sum(
        scene["voice_status"] == "ready"
        for scene in scenes
    )

    rendered = sum(
        scene["render_status"] == "ready"
        for scene in scenes
    )

    return {
        "topic": package["topic"],
        "subject": package["subject"],
        "total_scenes": len(scenes),
        "content_ready": content_ready,
        "instructions_ready": instructions_ready,
        "voice_ready": voice_ready,
        "rendered_scenes": rendered,
        "target_duration": package["target_duration"],
        "total_target_words": sum(
            scene["target_word_count"]
            for scene in scenes
        ),
        "additional_ai_calls": 0,
    }
