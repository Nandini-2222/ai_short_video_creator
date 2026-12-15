
"""Validated generalized STEM visual planning."""

from copy import deepcopy
import math

from stem_engine.universal_visual_planner import (
    plan_structured_scene
)

from stem_engine.universal_visual_schema import (
    validate_visual_plan
)


PROTECTED_ROLES = {
    "intro", "introduction", "hook",
    "summary", "conclusion", "recap",
    "outro", "closing"
}


def prepare_generalized_visual(scene):

    def rejected(reason):
        return {
            "status": "fallback_required",
            "reason": reason,
            "plan": None,
            "production_render_allowed": False
        }

    if not isinstance(scene, dict):
        return rejected("Invalid scene")

    scene = deepcopy(scene)

    role = str(scene.get("role", "")).lower()

    if role in PROTECTED_ROLES:
        return rejected("Protected teaching role")

    route = scene.get("scientific_route") or {}

    if route.get("route_type") not in (
        None, "generalized_2d"
    ):
        return rejected("Existing scientific route protected")

    if scene.get("action_narration_ready"):
        return rejected("Existing action synchronization protected")

    if len(scene.get("narration_segments") or []) > 1:
        return rejected("Multiple narration segments protected")

    raw_duration = scene.get("duration_seconds")

    if raw_duration is None:
        raw_duration = scene.get("estimated_duration", 12)

    try:
        duration = float(raw_duration)
    except (TypeError, ValueError):
        return rejected("Invalid duration")

    if not math.isfinite(duration) or not 6 <= duration <= 60:
        return rejected("Unsupported duration")

    scene["estimated_duration"] = duration

    supplied_plan = scene.get("visual_motion_plan")

    try:

        if supplied_plan is not None:

            plan = deepcopy(supplied_plan)

            validate_visual_plan(plan)

            original_duration = float(plan["duration"])

            scale = duration / original_duration

            plan["duration"] = duration

            for action in plan["actions"]:
                action["start"] *= scale
                action["seconds"] *= scale

            validate_visual_plan(plan)

            category = "explicit_object_motion"

        else:

            structured = plan_structured_scene(scene)

            if not structured.get("plan"):
                return rejected(
                    structured.get(
                        "reason",
                        structured.get("status")
                    )
                )

            plan = structured["plan"]

            category = structured["category"]

            validate_visual_plan(plan)

        return {
            "status": "generalized_visual_prepared",
            "category": category,
            "plan": plan,
            "duration": duration,
            "renderer_file":
                "animation_engine/universal_visual_renderer.py",
            "renderer_class": "UniversalVisualDemo",
            "requires_review": True,
            "illustrative_only": True,
            "factual_accuracy_verified": False,
            "production_render_allowed": False
        }

    except (ValueError, TypeError, KeyError, OverflowError) as error:
        return rejected(str(error))


def prepare_generalized_package(package):

    candidates = {}

    for scene in package.get("scenes", []):

        result = prepare_generalized_visual(scene)

        if result["status"] == "generalized_visual_prepared":

            candidates[str(scene["scene_number"])] = result

    return candidates
