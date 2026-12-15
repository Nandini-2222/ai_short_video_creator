
import re

from stem_engine.educational_reliability import (
    scientific_protected
)


def normalize(value):

    return re.sub(
        r"[^a-z0-9]+",
        " ",
        str(value).lower()
    ).strip()


def select_visual_objects(package, scene):

    if scientific_protected(scene):
        return None

    if package.get("requested_dimension") == "3d":
        return None

    route = scene.get("scientific_route") or {}

    if route.get("selected_dimension") == "3d":
        return None

    if len(scene.get("narration_segments") or []) > 1:
        return None

    if scene.get("visual_strategy") != "text":
        return None

    if scene.get("role") in (
        "introduction", "intro"
    ):
        return None

    topic = normalize(
        package.get("topic", "")
    )

    narration = normalize(
        scene.get("narration", "")
    )

    if re.search(
        r"\b(not|never|unless|without|might|could)\b",
        narration
    ):
        return None

    actions = []

    # Reference biological input/output relationships.
    # Only activate movements supported by narration.

    if "photosynthesis" in topic:

        if any(
            x in narration
            for x in (
                "sunlight",
                "light energy",
                "light absorption",
                "absorbs light",
                "captures light"
            )
        ):

            actions.append("light_input")

        if (
            "water" in narration
            and any(
                x in narration
                for x in (
                    "roots", "absorb",
                    "uptake", "transport"
                )
            )
        ):

            actions.append("water_input")

        if (
            "carbon dioxide" in narration
            and any(
                x in narration
                for x in (
                    "absorbs", "enters",
                    "takes in", "uses",
                    "consume", "fixation"
                )
            )
        ):

            actions.append("carbon_input")

        if (
            "oxygen" in narration
            and any(
                x in narration
                for x in (
                    "release", "produce",
                    "emits", "byproduct",
                    "by product"
                )
            )
        ):

            actions.append("oxygen_output")

        if (
            "water" in narration
            and any(
                x in narration
                for x in (
                    "splitting", "split",
                    "photolysis"
                )
            )
        ):

            actions.append("water_splitting")

        if (
            "glucose" in narration
            or "sugar" in narration
        ) and any(
            x in narration
            for x in (
                "produce", "form",
                "synthesize", "convert",
                "make", "generate"
            )
        ):

            actions.append("sugar_production")

    elif "transpiration" in topic:

        if (
            "water" in narration
            and "roots" in narration
            and any(
                x in narration
                for x in ("absorb", "uptake")
            )
        ):

            actions.append("water_input")

        if (
            "water" in narration
            and any(
                x in narration
                for x in (
                    "evaporation",
                    "water vapor",
                    "water vapour"
                )
            )
        ):

            actions.append("water_vapor_output")

    elif (
        "water absorption" in topic
        or "root water uptake" in topic
    ):

        if (
            "water" in narration
            and "roots" in narration
            and "absorb" in narration
        ):

            actions.append("water_input")

    if not actions:
        return None

    return {
        "kind": "biological_object_animation",
        "objects": ["plant", "leaf", "particles"],
        "actions": list(dict.fromkeys(actions)),
        "illustrative": True,
        "factual_accuracy_verified": False,
        "render_verified": False,
        "additional_ai_calls": 0
    }
