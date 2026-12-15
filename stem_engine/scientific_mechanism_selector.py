
"""Conservative scene-level scientific mechanism selection."""

import re
from copy import deepcopy

from stem_engine.scientific_mechanism_router import (
    route_scientific_model
)


def normalize(value):

    return re.sub(
        r"\s+", " ", str(value).lower()
    ).strip()


def select_mechanism(topic, scene):

    if not isinstance(scene, dict):
        raise ValueError("Invalid scene")

    role = normalize(scene.get("role", ""))

    def fallback(reason):

        return {
            "status": "fallback_required",
            "reason": reason,
            "route": "generalized_visual_planning",
            "production_render_allowed": False
        }

    if scene.get("scientific_route"):

        return {
            "status": "existing_route_preserved",
            "production_render_allowed": False
        }

    protected_roles = {
        "intro", "introduction", "hook",
        "summary", "conclusion", "recap",
        "outro", "closing"
    }

    role_tokens = set(re.findall(r"[a-z]+", role))

    if not role or role_tokens & protected_roles:

        return fallback("Protected or missing scene role")

    content = normalize(" ".join([
        str(scene.get("title", "")),
        str(scene.get("narration", "")),
        str(scene.get("display_content", "")),
        str(scene.get("learning_objectives", ""))
    ]))

    context = normalize(topic) + " " + content

    candidates = []

    if (
        re.search(
            r"shortest path|dijkstra|shortest distance",
            context
        )
        and re.search(
            r"distance|weight|cost", content
        )
        and re.search(
            r"node|vertex|graph", content
        )
    ):

        candidates.append("weighted_graph")

    if (
        re.search(
            r"equilibrium|reversible reaction",
            context
        )
        and re.search(
            r"forward", content
        )
        and re.search(
            r"reverse|backward", content
        )
        and re.search(
            r"rate|concentration|quantity",
            content
        )
    ):

        candidates.append("reversible_exchange")

    if (
        re.search(
            r"three.phase|3.phase", context
        )
        and re.search(
            r"rotating|rotation", content
        )
        and re.search(
            r"magnetic field|resultant field",
            content
        )
    ):

        candidates.append("rotating_field")

    if len(candidates) != 1:

        return fallback(
            "No unique supported mechanism"
        )

    mechanism = candidates[0]

    # Reject explicit scientific contradictions.

    if mechanism == "weighted_graph":

        if re.search(
            r"negative (edge|weight)|negative weights",
            content
        ) and not re.search(
            r"non.negative|cannot|does not|not support",
            content
        ):

            return fallback(
                "Potential negative-weight contradiction"
            )

    elif mechanism == "reversible_exchange":

        if re.search(
            r"reaction[s]? stop|rates become zero",
            content
        ):

            return fallback(
                "Potential equilibrium contradiction"
            )

    elif mechanism == "rotating_field":

        if re.search(
            r"reverse.*(cannot start|will not start)",
            content
        ):

            return fallback(
                "Potential phase-sequence contradiction"
            )

    return {
        "status": "candidate_selected",
        "mechanism_type": mechanism,
        "requires_review": True,
        "factual_accuracy_verified": False,
        "production_render_allowed": False
    }


def illustrative_parameters(mechanism):

    examples = {

        "weighted_graph": {
            "nodes": ["A", "B", "C", "D"],
            "edges": [
                ["A", "B", 4],
                ["A", "C", 1],
                ["C", "B", 2],
                ["B", "D", 1],
                ["C", "D", 5]
            ],
            "source": "A"
        },

        "reversible_exchange": {
            "a": 10,
            "b": 0,
            "forward_rate": .4,
            "reverse_rate": .2,
            "dt": .1,
            "steps": 100
        },

        "rotating_field": {
            "amplitude": 1,
            "frequency": 50,
            "samples": 36,
            "reverse": False
        }
    }

    return deepcopy(examples[mechanism])


def prepare_mechanism(topic, scene):

    selection = select_mechanism(topic, scene)

    if selection["status"] != "candidate_selected":
        return selection

    mechanism = selection["mechanism_type"]

    supplied = scene.get("scientific_model")

    if supplied is not None:

        if (
            not isinstance(supplied, dict)
            or supplied.get("mechanism_type") != mechanism
        ):

            return {
                "status": "fallback_required",
                "reason": "Incompatible supplied model",
                "production_render_allowed": False
            }

        model = deepcopy(supplied)
        origin = "supplied_parameters"

    else:

        model = {
            "mechanism_type": mechanism,
            "parameters": illustrative_parameters(
                mechanism
            )
        }

        origin = "illustrative_example"

    result = route_scientific_model(model)

    if result["status"] != "computed":

        return {
            "status": "fallback_required",
            "reason": "Computation rejected",
            "production_render_allowed": False
        }

    return {
        "status": "mechanism_prepared",
        "mechanism_type": mechanism,
        "parameter_origin": origin,
        "illustrative_only": origin == "illustrative_example",
        "model": model,
        "computation": result,
        "requires_review": True,
        "factual_accuracy_verified": False,
        "production_render_allowed": False
    }
