
'''Conservative deterministic visual routing.'''

from copy import deepcopy
import math

from stem_engine.automatic_composite_planner import (
    prepare_automatic_composite,
    check_protection
)

from stem_engine.generalized_visual_bridge import (
    prepare_generalized_visual
)


def fallback(reason):

    return {
        "status": "existing_renderer_retained",
        "route": "existing",
        "reason": reason,
        "plan": None,
        "additional_ai_calls": 0,
        "production_render_allowed": False
    }


def select_deterministic_visual(scene):

    if not isinstance(scene, dict):
        return fallback("Invalid scene")

    scene = deepcopy(scene)

    try:

        protection = check_protection(scene)

        if protection:
            return fallback(protection)

        instruction = scene.get(
            "animation_instruction", {}
        )

        config = instruction.get("config", {})

        if config.get("segment_timings"):
            return fallback(
                "Existing segment synchronization protected"
            )

        if instruction.get("render_type") in (
            "animated_title",
            "animated_summary"
        ):
            return fallback(
                "Existing teaching layout protected"
            )

        component = config.get(
            "component_instruction"
        ) or {}

        if component.get("component_type") in (
            "motion", "graph", "network", "process"
        ):
            return fallback(
                "Existing dynamic instruction protected"
            )

        duration = float(
            scene["duration_seconds"]
        )

        if (
            not math.isfinite(duration)
            or not 6 <= duration <= 60
        ):
            return fallback(
                "Unsupported measured duration"
            )

        composite = prepare_automatic_composite(
            scene
        )

        if (
            composite.get("status")
            == "automatic_composite_prepared"
        ):

            return {
                "status": "preview_candidate_ready",
                "route": "composite",
                "plan": composite["plan"],
                "source": composite["source"],
                "duration": duration,
                "additional_ai_calls": 0,
                "requires_review": True,
                "illustrative_only": True,
                "production_render_allowed": False
            }

        generalized = prepare_generalized_visual(
            scene
        )

        if (
            generalized.get("status")
            == "generalized_visual_prepared"
            and generalized.get("category")
            == "sequential_process"
        ):

            return {
                "status": "preview_candidate_ready",
                "route": "sequential",
                "plan": generalized["plan"],
                "source": "structured_process",
                "duration": duration,
                "additional_ai_calls": 0,
                "requires_review": True,
                "illustrative_only": True,
                "production_render_allowed": False
            }

        return fallback(
            "No supported deterministic structure"
        )

    except (
        ValueError,
        TypeError,
        KeyError,
        AttributeError,
        OverflowError
    ) as error:

        return fallback(str(error))


def prepare_deterministic_routes(package):

    routes = {}

    for scene in package.get("scenes", []):

        number = str(scene["scene_number"])

        routes[number] = (
            select_deterministic_visual(scene)
        )

    return routes
