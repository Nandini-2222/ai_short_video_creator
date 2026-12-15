
'''Topic-independent composite visual planning.'''

from copy import deepcopy

from stem_engine.generalized_visual_bridge import (
    prepare_generalized_visual,
    PROTECTED_ROLES
)

from animation_engine.composite_motion import (
    validate_composite_motion
)


def reject(reason):

    return {
        "status": "composite_fallback_required",
        "reason": reason,
        "plan": None,
        "ai_calls": 0,
        "production_render_allowed": False
    }


def clean_label(value, maximum=40):

    if not isinstance(value, str):
        raise ValueError("Invalid label")

    value = value.strip()

    if not value or len(value) > maximum:
        raise ValueError("Unsupported label")

    return value


def check_protection(scene):

    role = str(scene.get("role", "")).lower()

    if role in PROTECTED_ROLES:
        return "Protected teaching role"

    route = scene.get("scientific_route") or {}
    context = scene.get("scientific_context") or {}

    if (
        route.get("scientific_animation")
        or context.get("supported")
    ):
        return "Existing scientific animation protected"

    if route.get("route_type") not in (
        None, "generalized_2d"
    ):
        return "Existing route protected"

    if scene.get("action_narration_ready"):
        return "Existing narration synchronization protected"

    if len(scene.get("narration_segments") or []) > 1:
        return "Multiple narration segments protected"

    if scene.get("visual_motion_plan") is not None:
        return "Explicit object motion protected"

    return None


def compile_explicit_composite(data, duration):

    stages = data["composite_stages"]

    if not isinstance(stages, list):
        raise ValueError("Invalid composite stages")

    compiled = []

    for index, stage in enumerate(stages):

        visual = deepcopy(stage["visual"])

        compiled.append({
            "title": clean_label(stage["title"], 60),
            "visual": visual,
            "transition": (
                "build" if index == 0
                else stage.get("transition", "replace")
            )
        })

    return {
        "duration": duration,
        "stages": compiled
    }


def compile_sequence(data, duration):

    stages = data["stages"]

    if not isinstance(stages, list):
        raise ValueError("Invalid process stages")

    if not 2 <= len(stages) <= 5:
        raise ValueError("Unsupported process length")

    labels = [
        clean_label(stage["label"])
        for stage in stages
    ]

    if len(set(x.casefold() for x in labels)) != len(labels):
        raise ValueError("Duplicate process stages")

    compiled = []

    for index, label in enumerate(labels):

        compiled.append({
            "title": label,
            "visual": {
                "kind": "sequence",
                "elements": labels[:index + 1]
            },
            "transition": (
                "build" if index == 0 else "transform"
            )
        })

    return {
        "duration": duration,
        "stages": compiled
    }


def prepare_automatic_composite(scene):

    if not isinstance(scene, dict):
        return reject("Invalid scene")

    protection = check_protection(scene)

    if protection:
        return reject(protection)

    data = (
        scene.get("component_content")
        or scene.get("checkpoint_component_content")
    )

    if not isinstance(data, dict):
        return reject("Missing structured visual content")

    try:

        raw_duration = scene.get("duration_seconds")

        if raw_duration is None:
            raw_duration = scene.get(
                "estimated_duration", 12
            )

        duration = float(raw_duration)

        if "composite_stages" in data:

            plan = compile_explicit_composite(
                data, duration
            )

            source = "explicit_composite_structure"

        elif "stages" in data:

            generalized = prepare_generalized_visual(scene)

            if generalized.get("category") != "sequential_process":
                return reject("Sequence validation failed")

            plan = compile_sequence(data, duration)

            source = "existing_structured_sequence"

        else:

            return reject(
                "Existing generalized renderer retained"
            )

        validate_composite_motion(plan)

        return {
            "status": "automatic_composite_prepared",
            "plan": plan,
            "source": source,
            "duration": duration,
            "renderer_file":
                "animation_engine/composite_motion.py",
            "renderer_class": "CompositeMotionDemo",
            "ai_calls": 0,
            "requires_review": True,
            "illustrative_only": True,
            "factual_accuracy_verified": False,
            "production_render_allowed": False
        }

    except (ValueError, TypeError, KeyError, OverflowError) as error:

        return reject(str(error))


def prepare_automatic_composite_package(package):

    candidates = {}

    for scene in package.get("scenes", []):

        result = prepare_automatic_composite(scene)

        if result["status"] == "automatic_composite_prepared":

            candidates[str(scene["scene_number"])] = result

    return candidates
