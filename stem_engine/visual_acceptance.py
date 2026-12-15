
from .dynamic_visual_planner import (
    plan_dynamic_visual
)


def evaluate_visual_acceptance(package):

    planning = package.get(
        "visual_aware_planning"
    ) or {}

    assignments = planning.get(
        "assignments", {}
    )

    results = []

    for scene in package.get("scenes", []):

        number = scene["scene_number"]

        assignment = assignments.get(
            str(number), {}
        )

        instruction = scene.get(
            "animation_instruction"
        ) or {}

        route = scene.get(
            "scientific_route"
        ) or {}

        strategy = scene.get(
            "visual_strategy"
        )

        component = scene.get(
            "component_type"
        )

        dynamic = plan_dynamic_visual(
            scene, package
        )

        scientific = bool(
            route.get("scientific_animation")
        )

        structured = (
            component in {
                "process",
                "network",
                "graph",
                "motion"
            }
            and bool(instruction)
        )

        candidate_available = bool(
            dynamic or scientific or structured
        )

        required = bool(
            assignment.get("visual_required")
        )

        results.append({
            "scene_number": number,
            "title": scene.get("scene_title"),
            "visual_required": required,
            "assigned_labels":
                assignment.get("labels", []),
            "visual_strategy": strategy,
            "component_type": component,
            "dynamic_candidate": dynamic,
            "scientific_route": scientific,
            "structured_instruction": structured,
            "visual_candidate_available":
                candidate_available,
            "requires_visual_recovery":
                required and not candidate_available,
            "render_verified": False
        })

    required = [
        item for item in results
        if item["visual_required"]
    ]

    missing = [
        item["scene_number"]
        for item in required
        if item["requires_visual_recovery"]
    ]

    return {
        "scene_count": len(results),
        "planning_available": bool(assignments),
        "required_visual_scenes": len(required),
        "visual_candidate_scenes": sum(
            item["visual_candidate_available"]
            for item in results
        ),
        "missing_visual_scenes": missing,
        "planning_visual_coverage_passed": (
            bool(required) and not missing
        ),
        "production_visual_acceptance_passed": False,
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0,
        "scenes": results
    }
