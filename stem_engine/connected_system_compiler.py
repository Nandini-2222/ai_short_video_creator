
import re

from stem_engine.educational_reliability import (
    scientific_protected
)

from stem_engine.relationship_visual_compiler import (
    compile_relationships
)


def normalize(value):

    return re.sub(
        r"[^a-z0-9]+",
        " ",
        str(value).lower()
    ).strip()


def compile_connected_system(package, scene):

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

    topic = normalize(package.get("topic", ""))

    narration = normalize(
        scene.get("narration", "")
    )

    if re.search(
        r"\b(?:not|never|unless|without|might|could)\b",
        narration
    ):
        return None

    # Reference model for vapor-compression systems.
    # Do not apply to absorption refrigeration.

    refrigeration = any(
        word in topic
        for word in (
            "refrigeration",
            "refrigerator",
            "air conditioning",
            "vapor compression",
            "vapour compression"
        )
    )

    excluded = any(
        word in topic
        for word in (
            "absorption",
            "adsorption",
            "thermoelectric",
            "magnetic",
            "evaporative",
            "peltier"
        )
    )

    if refrigeration and not excluded:

        components = [
            "Compressor",
            "Condenser",
            "Expansion valve",
            "Evaporator"
        ]

        aliases = {
            "Compressor": [
                "compressor", "compression"
            ],
            "Condenser": [
                "condenser", "condensation"
            ],
            "Expansion valve": [
                "expansion valve",
                "throttling valve",
                "expansion device"
            ],
            "Evaporator": [
                "evaporator", "evaporation"
            ]
        }

        all_narration = normalize(
            " ".join(
                str(item.get("narration", ""))
                for item in package.get("scenes", [])
            )
        )

        if not all_narration:
            all_narration = narration

        context_matches = [
            component
            for component in components
            if any(
                alias in all_narration
                for alias in aliases[component]
            )
        ]

        focus = [
            component
            for component in components
            if any(
                alias in narration
                for alias in aliases[component]
            )
        ]

        if len(context_matches) >= 3 and focus:

            return {
                "kind": "connected_cycle",
                "model": "vapor_compression",
                "nodes": components,
                "edges": [
                    {
                        "source": "Compressor",
                        "target": "Condenser",
                        "label": "High pressure"
                    },
                    {
                        "source": "Condenser",
                        "target": "Expansion valve",
                        "label": "High pressure"
                    },
                    {
                        "source": "Expansion valve",
                        "target": "Evaporator",
                        "label": "Low pressure"
                    },
                    {
                        "source": "Evaporator",
                        "target": "Compressor",
                        "label": "Low pressure"
                    }
                ],
                "focus": focus,
                "medium": "Refrigerant",
                "closed_cycle": True,
                "illustrative": True,
                "source": "reference_model",
                "factual_accuracy_verified": False
            }

    # Generalized system construction.
    # Only use explicitly directed relationships.

    if scene.get("role") in (
        "summary", "recap"
    ):
        return None

    relationships = compile_relationships(
        package, scene
    )

    edges = []
    nodes = []

    allowed_actions = {
        "send", "transmit", "transfer",
        "deliver", "transport", "carry",
        "push", "pump", "supply"
    }

    for relation in relationships:

        if relation.get(
            "action_lemma"
        ) not in allowed_actions:
            continue

        if relation.get(
            "preposition"
        ) not in ("to", "into"):
            continue

        source = relation.get("subject")
        target = relation.get("destination")
        medium = relation.get("object")

        if not source or not target or not medium:
            continue

        if normalize(source) == normalize(target):
            continue

        for value in (source, target):

            if value not in nodes:
                nodes.append(value)

        edge = {
            "source": source,
            "target": target,
            "label": medium
        }

        if edge not in edges:
            edges.append(edge)

    if not edges or len(nodes) > 4:
        return None

    # Avoid combining disconnected relationships.

    connected = {nodes[0]}

    for _ in nodes:

        for edge in edges:

            a = edge["source"]
            b = edge["target"]

            if a in connected or b in connected:
                connected.update((a, b))

    if len(connected) != len(nodes):
        return None

    # No inferred closure or invented components.

    return {
        "kind": "connected_flow",
        "model": "generalized_system",
        "nodes": nodes,
        "edges": edges,
        "focus": nodes,
        "closed_cycle": False,
        "illustrative": True,
        "source": "explicit_narration",
        "factual_accuracy_verified": False
    }
