"""Create a structured six-scene teaching plan from a matched concept."""

from .concept_registry import get_concept

def build_scene_plan(topic_result, animation_dimension="2d"):
    """Build a scene plan. This plans content; it does not render video."""
    if topic_result.get("status") != "matched":
        raise ValueError("Scene planning requires a successfully matched concept.")

    dimension = (animation_dimension or "2d").lower()
    if dimension not in {"2d", "3d"}:
        raise ValueError("animation_dimension must be '2d' or '3d'.")

    concept = get_concept(topic_result["concept_id"])
    if dimension not in concept["visualization_types"]:
        raise ValueError(f"{concept['name']} does not currently declare {dimension} support.")

    objectives = concept["learning_objectives"]
    scene_roles = [
        ("Introduction", "Introduce the concept and its real-world context."),
        ("Core components", "Identify the main objects, variables or components."),
        ("Mechanism", "Demonstrate the central process step by step."),
        ("Mathematical or logical model", "Explain the governing equation, rule or algorithm."),
        ("Worked example", "Apply the concept to a small, concrete example."),
        ("Summary", "Reinforce the key result and learning objectives."),
    ]

    scenes = []
    for index, (title, purpose) in enumerate(scene_roles):
        objective = objectives[min(index, len(objectives) - 1)]
        scenes.append({
            "scene_number": index + 1,
            "scene_title": f"{concept['name']}: {title}",
            "purpose": purpose,
            "learning_objective": objective,
            "visualization_type": dimension,
            "visual_instructions": (
                "Use concept-specific objects and show the process dynamically. "
                "Do not substitute unrelated stock imagery."
            ),
            "narration_hint": purpose,
        })

    return {
        "schema_version": "1.0",
        "topic": topic_result["topic"],
        "concept_id": topic_result["concept_id"],
        "concept_name": concept["name"],
        "subject": concept["subject"],
        "animation_dimension": dimension,
        "scene_count": len(scenes),
        "scenes": scenes,
        "renderer_status": concept["renderer_status"],
        "rendering_note": "Phase 1 creates a validated scene plan only; animation rendering is a later phase.",
    }
