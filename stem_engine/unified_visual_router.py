
"""Unified scene-level visual routing for STEM videos."""

from copy import deepcopy

from stem_engine.scientific_mechanism_selector import (
    prepare_mechanism
)

from stem_engine.universal_visual_planner import (
    plan_structured_scene
)


INTRO_ROLES = {
    "introduction", "intro", "hook"
}

SUMMARY_ROLES = {
    "summary", "conclusion", "recap", "outro"
}


def route_visual_scene(topic, scene):

    if not isinstance(scene, dict):
        raise ValueError("Invalid scene")

    original = deepcopy(scene)

    role = str(
        scene.get("role", "")
    ).strip().lower()

    def record(route, status, payload=None):

        return {
            "topic": topic,
            "scene_number": scene.get("scene_number"),
            "role": role,
            "route": route,
            "status": status,
            "payload": payload,
            "requires_review": True,
            "factual_accuracy_verified": False,
            "production_render_allowed": False
        }

    if scene.get("scientific_route"):

        return record(
            "existing_scientific_route",
            "preserved",
            original
        )

    if role in INTRO_ROLES:

        return record(
            "animated_introduction",
            "existing_renderer_candidate",
            original
        )

    if role in SUMMARY_ROLES:

        return record(
            "animated_summary",
            "existing_renderer_candidate",
            original
        )

    mechanism = prepare_mechanism(
        topic, deepcopy(scene)
    )

    if mechanism["status"] == "mechanism_prepared":

        return record(
            "computational_animation",
            "review_required",
            mechanism
        )

    structured = plan_structured_scene(
        deepcopy(scene)
    )

    if structured.get("plan"):

        return record(
            "structured_animation",
            "review_required",
            structured
        )

    return record(
        "generalized_visual_fallback",
        "planning_required",
        {
            "scene": original,
            "mechanism_reason": mechanism.get("reason"),
            "structured_status": structured.get("status")
        }
    )


def route_visual_package(topic, scenes):

    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Scene list required")

    return [
        route_visual_scene(topic, scene)
        for scene in scenes
    ]
