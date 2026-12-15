
import re

from stem_engine.mechanism_visual_compiler import (
    compile_mechanism_scene,
)


def mechanism_requirements(scene, package):

    candidate = compile_mechanism_scene(scene, package)

    if not candidate:
        return None

    primitives = candidate["primitives"]

    duration = float(scene["duration_seconds"])

    if not primitives or duration < 6:
        raise RuntimeError(
            "Insufficient mechanism animation duration."
        )

    if (duration - 1.0) / len(primitives) < 3:
        raise RuntimeError(
            "Insufficient time per mechanism primitive."
        )

    for item in primitives:

        kind = item["primitive"]

        if kind == "energy_transfer":

            if not item.get("destination"):
                raise RuntimeError(
                    "Energy transfer destination missing."
                )

        elif kind in {
            "material_or_entity_flow",
            "electrical_flow"
        }:

            if not item.get("through"):
                raise RuntimeError(
                    "Flow channel missing."
                )

        else:

            raise RuntimeError(
                f"Unsupported mechanism primitive: {kind}"
            )

    return candidate


def verify_mechanism_execution(number, expected, log):

    markers = re.findall(
        r"\[MECHANISM_RENDERED\]\s+(\d+)\b",
        log
    )

    executed = str(number) in markers

    if expected is not None and not executed:

        raise RuntimeError(
            f"Scene {number}: required mechanism renderer "
            "did not execute. Silent fallback blocked."
        )

    return {
        "scene_number": number,
        "mechanism_required": expected is not None,
        "mechanism_executed": executed,
        "execution_verified": (
            executed if expected is not None else None
        ),
        "required_primitives": (
            [item["primitive"]
             for item in expected["primitives"]]
            if expected else []
        ),
        "movement_level_sync_verified": False,
        "factual_accuracy_verified": False
    }
