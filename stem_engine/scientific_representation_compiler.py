
"""Compile scientific representations into illustrative visual plans."""

import re
from copy import deepcopy

from stem_engine.universal_visual_planner import (
    plan_structured_scene
)


def normalize_label(value):

    if not isinstance(value, str):
        raise ValueError("Invalid label")

    value = re.sub(
        r"(?<=[a-z])(?=[A-Z])",
        " ",
        value
    ).strip()

    if not value or len(value) > 40:
        raise ValueError("Unsupported label length")

    return value


def compile_representation(model, duration=15):

    try:

        if not isinstance(model, dict):
            raise ValueError("Invalid representation")

        category = model["representation"]

        if category not in {
            "network", "process",
            "physical_system", "mathematical_model"
        }:
            raise ValueError("Unsupported representation")

        entities = model["entities"]
        relationships = model["relationships"]

        if not 2 <= len(entities) <= 4:
            raise ValueError("Invalid entity count")

        if not 1 <= len(relationships) <= 4:
            raise ValueError("Invalid relationship count")

        ids = set()
        nodes = []

        for entity in entities:

            ident = entity["id"]

            if not isinstance(ident, str) or not ident.strip():
                raise ValueError("Invalid entity ID")

            if ident in ids:
                raise ValueError("Duplicate entity ID")

            ids.add(ident)

            if not entity["function"].strip():
                raise ValueError("Missing entity function")

            nodes.append({
                "id": ident,
                "label": normalize_label(entity["label"])
            })

        connections = []

        for relation in relationships:

            a = relation["source"]
            b = relation["target"]

            if a not in ids or b not in ids or a == b:
                raise ValueError("Invalid relationship")

            if not relation["description"].strip():
                raise ValueError("Missing relationship description")

            connections.append({
                "source": a,
                "target": b
            })

        if not model["mechanism"].strip():
            raise ValueError("Missing mechanism")

        scene = {
            "estimated_duration": duration,
            "component_content": {
                "nodes": nodes,
                "connections": connections
            }
        }

        result = plan_structured_scene(scene)

        result.update({
            "concept": model["concept"],
            "representation_type": category,
            "scientific_representation": deepcopy(model),
            "requires_review": True,
            "factual_accuracy_verified": False,
            "simulation_verified": False,
            "production_render_allowed": False,
            "visual_classification": "conceptual_relationship_diagram"
        })

        return result

    except (ValueError, TypeError, KeyError, AttributeError) as error:

        return {
            "status": "compilation_rejected",
            "reason": str(error),
            "plan": None,
            "production_render_allowed": False
        }
