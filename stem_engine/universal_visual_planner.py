
"""Reusable structured STEM visual planner."""

import math
from stem_engine.universal_visual_schema import validate_visual_plan


def plan_structured_scene(scene):

    data = scene.get("component_content") or scene.get(
        "checkpoint_component_content"
    )

    if not isinstance(data, dict):
        return {
            "status": "insufficient_structure",
            "plan": None
        }

    objects = []
    operations = []

    def label(value):
        if not isinstance(value, str):
            raise ValueError("Invalid label")
        value = value.strip()
        if not value or len(value) > 40:
            raise ValueError("Label requires review")
        return value

    try:
        duration = float(scene.get("estimated_duration", 12))

        if "stages" in data:

            stages = data["stages"]

            if not 2 <= len(stages) <= 5:
                raise ValueError("Unsupported stage count")

            for i, stage in enumerate(stages):

                ident = f"stage_{i}"

                objects.append({
                    "id": ident,
                    "shape": "rectangle",
                    "label": label(stage["label"]),
                    "position": [
                        0,
                        round(.8 - 1.6*i/(len(stages)-1), 3)
                    ]
                })

                if i:
                    operations.append({
                        "op": "connect",
                        "id": f"stage_{i-1}",
                        "target": ident
                    })

                operations.append({
                    "op": "highlight",
                    "id": ident
                })

            category = "sequential_process"

        elif "nodes" in data and "connections" in data:

            nodes = data["nodes"]
            connections = data["connections"]

            if not 2 <= len(nodes) <= 8:
                raise ValueError("Unsupported node count")

            mapping = {}

            for i, node in enumerate(nodes):

                ident = f"node_{i}"
                original = str(node["id"])

                if original in mapping:
                    raise ValueError("Duplicate node")

                mapping[original] = ident

                angle = math.pi/2 - 2*math.pi*i/len(nodes)

                objects.append({
                    "id": ident,
                    "shape": "circle",
                    "label": label(node["label"]),
                    "position": [
                        round(.75*math.cos(angle), 3),
                        round(.75*math.sin(angle), 3)
                    ]
                })

            seen = set()

            for edge in connections:

                a = mapping[str(edge["source"])]
                b = mapping[str(edge["target"])]

                if (a,b) in seen:
                    continue

                seen.add((a,b))

                operations.append({
                    "op": "connect",
                    "id": a,
                    "target": b
                })

            for obj in objects:
                operations.append({
                    "op": "highlight",
                    "id": obj["id"]
                })

            category = "network_relationship"

        else:
            return {
                "status": "unsupported_structure",
                "plan": None
            }

        if not operations or len(operations) > 24:
            raise ValueError("Invalid operation count")

        step = duration / len(operations)

        actions = [
            dict(op, start=i*step, seconds=step)
            for i, op in enumerate(operations)
        ]

        plan = {
            "duration": duration,
            "objects": objects,
            "actions": actions
        }

        validate_visual_plan(plan)

        return {
            "status": "review_required",
            "category": category,
            "factual_accuracy_verified": False,
            "illustrative_only": True,
            "plan": plan
        }

    except (ValueError, TypeError, KeyError, OverflowError) as error:

        return {
            "status": "planning_rejected",
            "reason": str(error),
            "plan": None
        }
