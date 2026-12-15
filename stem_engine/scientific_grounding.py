"""
Scientific knowledge grounding for adaptive
educational content generation.
"""

from copy import deepcopy

from animation_engine.scientific_router import (
    build_scientific_scene_routes,
)

from .specialized_knowledge import (
    get_scientific_profile,
)


def prepare_scientific_grounding(package):

    routing_report = build_scientific_scene_routes(
        package
    )

    scientific_routes = [
        route
        for route in routing_report["routes"]
        if route["scientific_animation"]
    ]

    result = {
        "status": "scientific_grounding_ready",
        "topic": package["topic"],
        "supported": False,
        "engine": None,
        "model": None,
        "profile": None,
        "scientific_scene_number": None,
        "routing_report": routing_report,
        "additional_ai_calls": 0,
    }

    if not scientific_routes:

        result["reason"] = (
            "Generalized educational generation"
        )

        return result

    route = scientific_routes[0]

    profile = get_scientific_profile(
        route["engine"],
        route["model"],
    )

    result.update({
        "supported": True,
        "engine": route["engine"],
        "model": route["model"],
        "profile": profile,
        "scientific_scene_number": (
            route["scene_number"]
        ),
        "reason": (
            "Existing scientific knowledge profile matched"
        ),
    })

    return result


def get_scene_scientific_context(package, scene):

    grounding = package.get(
        "scientific_grounding", {}
    )

    if not grounding.get("supported"):

        return {
            "supported": False,
            "instruction": (
                "Use generalized educational knowledge. "
                "Do not invent scientific measurements."
            ),
        }

    profile = grounding["profile"]

    role = scene["role"]

    role_mapping = {
        "introduction": "introduction",
        "foundation": "introduction",
        "core_components": "components",
        "mechanism": "mechanism",
        "model_explanation": "model",
        "objective_explanation": "mechanism",
        "worked_example": "example",
        "visual_demonstration": "example",
        "summary": "summary",
    }

    profile_key = role_mapping.get(role)

    selected_facts = (
        profile[profile_key]
        if profile_key
        else profile["summary"]
    )

    scientific_scene = (
        scene["scene_number"]
        == grounding["scientific_scene_number"]
    )

    context = {
        "supported": True,
        "engine": grounding["engine"],
        "model": grounding["model"],
        "scientific_animation_planned": (
            scientific_scene
        ),
        "scientific_title": profile["title"],
        "scene_relevant_facts": deepcopy(
            selected_facts
        ),
        "reference_profile": deepcopy(profile),
        "instruction": (
            "Use the provided scientific facts. "
            "Do not contradict the reference profile. "
            "Do not replace its numerical example "
            "with invented values."
        ),
    }

    if scientific_scene:

        context["animation_alignment"] = {
            "mechanism": profile["mechanism"],
            "example": profile["example"],
            "instruction": (
                "Explain the mechanism and example "
                "used by the scientific animation. "
                "Do not introduce unrelated examples "
                "or unsupported visual operations."
            ),
        }

    return context