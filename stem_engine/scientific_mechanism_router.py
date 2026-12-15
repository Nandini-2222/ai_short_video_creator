
"""Route structured scientific models to computational engines."""

from copy import deepcopy

from stem_engine.scientific_mechanism_engine import (
    weighted_graph,
    reversible_exchange,
    rotating_field
)


MECHANISMS = {
    "weighted_graph": {
        "function": weighted_graph,
        "required": {"nodes", "edges", "source"},
        "optional": set(),
        "renderer": "WeightedGraphDemo"
    },
    "reversible_exchange": {
        "function": reversible_exchange,
        "required": {
            "a", "b", "forward_rate", "reverse_rate"
        },
        "optional": {"dt", "steps"},
        "renderer": "ReversibleExchangeDemo"
    },
    "rotating_field": {
        "function": rotating_field,
        "required": set(),
        "optional": {
            "amplitude", "frequency",
            "samples", "reverse"
        },
        "renderer": "RotatingFieldDemo"
    }
}


def route_scientific_model(model):

    if not isinstance(model, dict):
        return {
            "status": "invalid_model",
            "production_render_allowed": False
        }

    mechanism = model.get("mechanism_type")
    parameters = model.get("parameters")

    if not isinstance(mechanism, str):
        return {
            "status": "unsupported_mechanism",
            "production_render_allowed": False
        }

    entry = MECHANISMS.get(mechanism)

    if entry is None:
        return {
            "status": "unsupported_mechanism",
            "production_render_allowed": False
        }

    try:

        if not isinstance(parameters, dict):
            raise ValueError("Invalid parameters")

        keys = set(parameters)

        if not entry["required"].issubset(keys):
            raise ValueError("Missing required parameters")

        if keys - (
            entry["required"] | entry["optional"]
        ):
            raise ValueError("Unexpected parameters")

        result = entry["function"](
            **deepcopy(parameters)
        )

        return {
            "status": "computed",
            "mechanism_type": mechanism,
            "renderer": entry["renderer"],
            "result": result,
            "computational_execution_passed": True,
            "factual_accuracy_verified": False,
            "requires_review": True,
            "production_render_allowed": False
        }

    except (
        ValueError, TypeError, KeyError,
        OverflowError
    ) as error:

        return {
            "status": "computation_rejected",
            "reason": str(error),
            "production_render_allowed": False
        }
