
from copy import deepcopy

from stem_engine.dynamic_visual_planner import (
    plan_dynamic_visual
)


def normalize(value):

    return " ".join(
        str(value).casefold().split()
    )


def visual_signature(plan):

    if not plan:
        return None

    kind = plan.get("kind")

    if kind in ("cycle", "architecture"):

        return (
            kind,
            tuple(sorted(
                (
                    normalize(edge["source"]),
                    normalize(edge["target"]),
                    normalize(edge["relationship"])
                )
                for edge in plan.get("edges", [])
            ))
        )

    if kind == "timeline":

        return (
            kind,
            deepcopy(plan.get("events", []))
        )

    if kind == "comparison":

        return (
            kind,
            {
                key: deepcopy(value)
                for key, value in plan.items()
                if key not in (
                    "title",
                    "provenance",
                    "requires_review",
                    "factual_accuracy_verified",
                    "additional_ai_calls"
                )
            }
        )

    return None


def capture_dynamic_requirements(package):

    requirements = {}

    for scene in package.get("scenes", []):

        plan = plan_dynamic_visual(
            scene, package
        )

        signature = visual_signature(plan)

        if signature is not None:

            requirements[
                scene["scene_number"]
            ] = signature

    return requirements


def validate_dynamic_preservation(
    original, candidate
):

    before = capture_dynamic_requirements(
        original
    )

    after = capture_dynamic_requirements(
        candidate
    )

    changed = []

    for number, expected in before.items():

        if after.get(number) != expected:

            changed.append(number)

    return {
        "preserved": not changed,
        "protected_scene_numbers":
            sorted(before),
        "changed_scene_numbers":
            sorted(changed),
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False
    }



# PHASE21A12_COMPILED_VISUAL_PROTECTION

from .generalized_visual_compiler import (
    compile_scene
)

_p21a12_capture = capture_dynamic_requirements


def capture_dynamic_requirements(package):

    requirements = _p21a12_capture(package)

    for scene in package.get("scenes", []):

        number = scene["scene_number"]

        if number in requirements:
            continue

        candidate = compile_scene(
            scene, package
        )

        if not candidate:
            continue

        requirements[number] = {
            "kind": "compiled_transformations",
            "relationships": [
                {
                    "primitive": item["primitive"],
                    "input": item["input"],
                    "output": item["output"],
                    "actor": item.get("actor")
                }
                for item in candidate[
                    "transformations"
                ]
            ]
        }

    return requirements


# PHASE21C7_MECHANISM_PROTECTION

_previous_mechanism_capture = (
    capture_dynamic_requirements
)


def capture_dynamic_requirements(package):

    from stem_engine.mechanism_visual_compiler import (
        compile_mechanism_scene
    )

    requirements = _previous_mechanism_capture(
        package
    )

    for scene in package.get("scenes", []):

        number = scene["scene_number"]

        if number in requirements:
            continue

        candidate = compile_mechanism_scene(
            scene, package
        )

        if not candidate:
            continue

        requirements[number] = {
            "kind": "compiled_mechanism",
            "relationships": [
                {
                    key: item.get(key)

                    for key in (
                        "primitive",
                        "subject",
                        "action",
                        "object",
                        "locations"
                    )
                }

                for item in candidate["primitives"]
            ]
        }

    return requirements
