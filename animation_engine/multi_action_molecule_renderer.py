"""
Shared action-synchronized molecular renderer.

Supports all registered 2D molecular models
without additional AI calls.
"""

from animation_engine.visual_objects.molecule_renderer import (
    render_molecule_animation,
)

from stem_engine.scientific_action_registry import (
    MOLECULAR_MODELS,
    get_scientific_actions,
)

from stem_engine.action_timeline import (
    validate_action_timeline,
)


def render_multi_action_molecule(
    scene,
    model,
    timeline,
):

    if model not in MOLECULAR_MODELS:
        raise ValueError(
            f"Unsupported molecular model: {model}"
        )

    validate_action_timeline(timeline)

    expected_ids = [
        action["action_id"]
        for action in get_scientific_actions(
            "molecular_structure",
            model,
        )
    ]

    actual_ids = [
        action["action_id"]
        for action in timeline["actions"]
    ]

    if expected_ids != actual_ids:
        raise ValueError(
            "Molecular action sequence mismatch."
        )

    report = render_molecule_animation(
        scene=scene,
        molecule_name=model,
        playback_duration=timeline["animation_duration"],
        action_timeline=timeline,
    )

    synchronization = report[
        "action_synchronization_report"
    ]

    if not report["structure_validated"]:
        raise ValueError(
            "Molecular structure validation failed."
        )

    if synchronization["action_count"] != 4:
        raise ValueError(
            "Incomplete molecular action rendering."
        )

    if synchronization["maximum_boundary_error_frames"] > 1:
        raise ValueError(
            "Molecular synchronization failed."
        )

    print("\n[MOLECULAR ACTION SYNC]")
    print("Model:", model)
    print("Actions:", synchronization["action_count"])
    print("Movements:", synchronization["movement_count"])
    print("Expected frames:", synchronization["expected_frames"])
    print("Actual frames:", synchronization["actual_frames"])
    print(
        "Maximum boundary error:",
        synchronization["maximum_boundary_error_frames"],
    )

    return report
