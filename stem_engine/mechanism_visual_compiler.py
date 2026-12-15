
from copy import deepcopy

from stem_engine.educational_reliability import (
    scientific_protected
)

from stem_engine.mechanism_script_recovery import (
    relationship_coverage
)


SUPPORTED_SEMANTICS = {
    "energy_transfer",
    "electrical_flow",
    "material_or_entity_flow",
    "mechanical_transfer",
    "quantity_transfer"
}


def compile_mechanism_scene(scene, package):

    if scientific_protected(scene):
        return None

    route = scene.get("scientific_route") or {}

    if route.get("selected_dimension") == "3d":
        return None

    if scene.get("component_type") not in {
        None, "text"
    }:
        return None

    if len(scene.get("narration_segments", [])) > 1:
        return None

    assignment = package.get(
        "visual_aware_planning", {}
    ).get("assignments", {}).get(
        str(scene["scene_number"]), {}
    )

    required = assignment.get("relationships", [])

    if not required:
        return None

    coverage = relationship_coverage(
        scene.get("narration", ""),
        required
    )

    if not coverage["passed"]:
        return None

    primitives = []

    for relation in required:

        semantics = relation.get("visual_semantics")

        if semantics not in SUPPORTED_SEMANTICS:
            return None

        locations = relation.get("locations", {})

        subject = relation.get("subject")

        if not subject:
            return None

        if not locations and not relation.get("object"):
            return None

        primitives.append({
            "primitive": semantics,
            "subject": subject,
            "action": relation.get("action"),
            "object": relation.get("object"),
            "source": locations.get("from"),
            "destination": locations.get("to"),
            "through": locations.get("through"),
            "locations": deepcopy(locations),
            "supporting_evidence":
                relation.get("supporting_evidence"),
            "illustrative": True,
            "quantitative_model": False
        })

    return {
        "kind": "compiled_mechanism",
        "scene_number": scene["scene_number"],
        "title": scene["scene_title"],
        "primitives": primitives,
        "relationship_coverage": coverage,
        "provenance":
            "python_deterministic_mechanism_compiler",
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False,
        "render_verified": False,
        "requires_review": True
    }


def compile_mechanism_package(package):

    candidates = []

    for scene in package.get("scenes", []):

        candidate = compile_mechanism_scene(
            scene, package
        )

        if candidate:
            candidates.append(candidate)

    return {
        "candidate_count": len(candidates),
        "candidates": candidates,
        "additional_ai_calls": 0,
        "render_verified": False
    }


# MECHANISM_RENDER_COMPATIBILITY_V2

_original_compile_mechanism = compile_mechanism_scene


def renderer_compatible(candidate, duration=None):

    if not candidate:
        return False

    primitives = candidate.get("primitives", [])

    if not primitives:
        return False

    for item in primitives:

        kind = item.get("primitive")

        if kind == "energy_transfer":

            if not item.get("destination"):
                return False

        elif kind in (
            "material_or_entity_flow",
            "electrical_flow"
        ):

            if not item.get("through"):
                return False

        else:
            # Unsupported primitives must not
            # become mandatory rendering routes.
            return False

    if duration is not None:

        duration = float(duration)

        if duration < 6:
            return False

        if (duration - 1.0) / len(primitives) < 3:
            return False

    return True


def compile_mechanism_scene(scene, package):

    candidate = _original_compile_mechanism(
        scene, package
    )

    duration = scene.get("duration_seconds")

    if not renderer_compatible(
        candidate, duration
    ):
        return None

    return candidate

