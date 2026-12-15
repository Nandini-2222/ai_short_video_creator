
from copy import deepcopy

from stem_engine.mechanism_knowledge import (
    extract_mechanisms,
    normalize
)


def build_mechanism_plan(plan, claims):

    result = deepcopy(plan)

    knowledge = extract_mechanisms(claims)

    assignments = {}

    report = {

        "applicable": False,

        "knowledge": knowledge,

        "assignments": assignments,

        "additional_ai_calls": 0,

        "factual_accuracy_verified": False
    }

    if not knowledge["mechanism_detected"]:

        return report

    eligible_roles = {

        "foundation",
        "core_components",
        "mechanism",
        "objective_explanation",
        "model_explanation",
        "deeper_explanation",
        "visual_demonstration"
    }

    scenes = [

        scene

        for scene in result.get("scenes", [])

        if scene.get("role") in eligible_roles
    ]

    if not scenes:

        return report

    groups = {}

    for relation in knowledge["relationships"]:

        key = normalize(
            relation["supporting_evidence"]
        )

        groups.setdefault(
            key, []
        ).append(relation)

    units = list(groups.values())

    count = min(
        len(scenes),
        len(units)
    )

    if count < 2:

        return report

    for index in range(count):

        start = index * len(units) // count

        end = (
            (index + 1)
            * len(units)
            // count
        )

        relationships = [

            relation

            for group in units[start:end]

            for relation in group
        ]

        evidence = list(dict.fromkeys(

            relation["supporting_evidence"]

            for relation in relationships
        ))

        labels = list(dict.fromkeys(

            relation["subject"]

            for relation in relationships
        ))

        scene = scenes[index]

        number = str(scene["scene_number"])

        assignments[number] = {

            "labels": labels,

            "relationships": relationships,

            "supporting_evidence": evidence,

            "visual_required": True,

            "guidance": (
                "Explain the assigned physical "
                "relationships using this evidence. "
                "Describe the entities, actions and "
                "directions explicitly. Do not repeat "
                "the general topic definition."
            )
        }

    report["applicable"] = bool(assignments)

    report["assigned_scene_count"] = len(
        assignments
    )

    report["requires_review"] = True

    report["sequence_verified"] = False

    return report
