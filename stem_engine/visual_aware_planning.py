
from copy import deepcopy

from .visual_knowledge_extractor import (
    extract_visual_knowledge,
    normalize
)


def unique_claims(claims):

    result = []
    seen = set()

    for claim in claims:

        if not isinstance(claim, str):
            continue

        key = normalize(claim)

        if key and key not in seen:

            seen.add(key)
            result.append(claim)

    return result


def build_visual_units(knowledge):

    visual = extract_visual_knowledge(knowledge)

    kind = visual["kind"]

    units = []

    if kind == "algorithm":

        for item in visual["operations"]:

            units.append({
                "label": item["label"],
                "primitive": "operation_demonstration",
                "evidence": [
                    item["source_claim"]
                ]
            })

    elif kind == "cyclic_process":

        for item in visual["named_processes"]:

            units.append({
                "label": item["label"],
                "primitive": "transformation",
                "evidence": unique_claims(
                    item["supporting_claims"]
                )
            })

    elif kind == "mechanism":

        seen = set()

        for item in visual["relations"]:

            evidence = item["supporting_claim"]

            key = normalize(evidence)

            if key in seen:
                continue

            seen.add(key)

            units.append({
                "label": (
                    item["subject"]
                    + " "
                    + item["action"]
                    + " "
                    + item["object"]
                ),
                "primitive": "component_interaction",
                "evidence": [evidence]
            })

    elif kind == "timeline":

        for item in visual["dated_events"]:

            units.append({
                "label": str(item["year"]),
                "primitive": "historical_event",
                "evidence": [
                    item["supporting_claim"]
                ],
                "year": item["year"]
            })

    return units


def balanced_groups(items, count):

    if not items or count < 1:
        return []

    count = min(count, len(items))

    size, remainder = divmod(
        len(items), count
    )

    groups = []
    start = 0

    for index in range(count):

        length = size + (
            1 if index < remainder else 0
        )

        groups.append(
            items[start:start + length]
        )

        start += length

    return groups


def build_visual_aware_plan(plan, knowledge):

    result = deepcopy(plan)

    units = build_visual_units(knowledge)

    kind = knowledge.get(
        "visual_knowledge_kind",
        knowledge.get("kind")
    )

    scenes = result.get("scenes", [])

    eligible = [
        scene for scene in scenes
        if scene.get("role") in {
            "foundation",
            "core_components",
            "mechanism",
            "model_explanation",
            "objective_explanation",
            "deeper_explanation",
            "worked_example",
            "visual_demonstration"
        }
    ]

    eligible.sort(
        key=lambda scene: scene["scene_number"]
    )

    groups = balanced_groups(
        units,
        len(eligible)
    )

    assignments = {}

    for scene, group in zip(
        eligible, groups
    ):

        labels = [
            item["label"]
            for item in group
        ]

        evidence = unique_claims([
            claim
            for item in group
            for claim in item["evidence"]
        ])

        assignments[str(scene["scene_number"])] = {
            "labels": labels,
            "visual_units": group,
            "supporting_evidence": evidence,
            "visual_required": True,
            "sequence_verified": False,
            "factual_accuracy_verified": False
        }

    result["visual_aware_planning"] = {
        "kind": kind,
        "assignments": assignments,
        "total_visual_units": len(units),
        "assigned_visual_units": sum(
            len(group) for group in groups
        ),
        "sequence_verified": False,
        "cycle_closure_verified": False,
        "requires_review": True,
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0
    }

    return result


def visual_scene_guidance(kind):

    guidance = {
        "algorithm": (
            "Explain the assigned operation using its "
            "actual inputs, actions and outputs. "
            "Do not invent a worked example or "
            "claim an unsupported operation order."
        ),

        "mechanism": (
            "Explain the complete supported interaction. "
            "Identify the acting component, movement, "
            "destination and result only when supported. "
            "Preserve operating conditions."
        ),

        "cyclic_process": (
            "Explain the assigned biological or physical "
            "transformation independently. "
            "Preserve inputs and products. "
            "Do not infer a single circular sequence "
            "from the list of process names."
        ),

        "timeline": (
            "Explain the assigned historical events "
            "with their supported dates. "
            "Do not invent dates or causal relationships. "
            "Avoid unsupported claims of historical firsts."
        )
    }

    return guidance.get(
        kind,
        "Explain only the assigned evidence."
    )


# PHASE21C4_MECHANISM_FALLBACK

from stem_engine.mechanism_planning import (
    build_mechanism_plan
)

_previous_visual_aware_plan = build_visual_aware_plan


def build_visual_aware_plan(plan, knowledge):

    result = _previous_visual_aware_plan(
        plan, knowledge
    )

    if result.get("assignments"):

        return result

    if not isinstance(knowledge, dict):

        return result

    kind = knowledge.get("kind")

    if kind not in {
        "general_concept",
        "mechanism",
        "physical_mechanism"
    }:

        return result

    claims = knowledge.get(
        "relevant_claims", []
    )

    claims = [

        item

        for item in claims

        if isinstance(item, str)
    ]

    if not claims:

        return result

    mechanism = build_mechanism_plan(
        plan, claims
    )

    if not mechanism.get("applicable"):

        return result

    updated = dict(result)

    updated["assignments"] = {}

    for number, assignment in mechanism[
        "assignments"
    ].items():

        item = dict(assignment)

        item["visual_units"] = [
            {
                "kind": "physical_relationship",
                "label": relation["subject"],
                "relationship": relation,
                "supporting_evidence":
                    relation["supporting_evidence"]
            }
            for relation in item["relationships"]
        ]

        updated["assignments"][number] = item

    updated["applicable"] = True

    updated["assigned_scene_count"] = len(
        updated["assignments"]
    )

    updated["mechanism_planning"] = mechanism

    updated["planning_method"] = (
        "deterministic_mechanism_fallback"
    )

    updated["additional_ai_calls"] = 0

    updated["factual_accuracy_verified"] = False

    return updated


# PHASE21C5_METADATA_SYNC

from copy import deepcopy

_previous_mechanism_aware_plan = build_visual_aware_plan


def build_visual_aware_plan(plan, knowledge):

    result = _previous_mechanism_aware_plan(
        plan, knowledge
    )

    if result.get("planning_method") != (
        "deterministic_mechanism_fallback"
    ):

        return result

    result = deepcopy(result)

    assignments = result.get("assignments", {})

    metadata = dict(
        result.get("visual_aware_planning", {})
    )

    metadata.update({

        "assignments": deepcopy(assignments),

        "applicable": bool(assignments),

        "assigned_scene_count": len(assignments),

        "total_visual_units": sum(
            len(item.get("visual_units", []))
            for item in assignments.values()
        ),

        "assigned_visual_units": sum(
            len(item.get("visual_units", []))
            for item in assignments.values()
        ),

        "planning_method":
            "deterministic_mechanism_fallback",

        "mechanism_planning": deepcopy(
            result.get("mechanism_planning", {})
        ),

        "requires_review": True,

        "factual_accuracy_verified": False,

        "additional_ai_calls": 0
    })

    result["visual_aware_planning"] = metadata

    return result



# PHASE22B2_NESTED_ASSIGNMENT_PROTECTION

_p22_previous_visual_plan = build_visual_aware_plan


def build_visual_aware_plan(plan, knowledge):

    result = _p22_previous_visual_plan(
        plan, knowledge
    )

    metadata = result.get(
        "visual_aware_planning", {}
    )

    metadata["planning_input_scene_count"] = len(
        plan.get("scenes", [])
    )

    metadata["planning_input_valid"] = bool(
        plan.get("scenes")
    )

    metadata["assignment_count"] = len(
        metadata.get("assignments", {})
    )

    result["visual_aware_planning"] = metadata

    return result
