
import re

from copy import deepcopy

from stem_engine.knowledge_grounding import (
    extract_evidence
)

from stem_engine.research_evidence_quality import (
    contains_label
)

from stem_engine.educational_reliability import (
    scientific_protected
)


def allocate_exclusive_concepts(package):

    knowledge = package.get(
        "structured_knowledge", {}
    )

    structure = knowledge.get(
        "structured_visual_knowledge", {}
    )

    kind = structure.get("kind")

    labels = list(structure.get("labels") or [])

    if not labels and knowledge.get("ordered_stages"):

        labels = list(
            knowledge["ordered_stages"]
        )

        kind = "linear_process"

    result = {
        "applicable": False,
        "kind": kind,
        "assignments": {},
        "unassigned_labels": labels,
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False,
        "requires_review": True
    }

    if kind not in (
        "architecture",
        "cyclic_process",
        "linear_process"
    ):
        return result

    if not 2 <= len(labels) <= 8:
        return result

    if any(
        not isinstance(label, str)
        or not label.strip()
        for label in labels
    ):
        return result

    if len(set(
        label.casefold() for label in labels
    )) != len(labels):
        return result

    if package.get("requested_dimension") == "3d":
        return result

    scenes = package.get("scenes", [])

    if any(
        scientific_protected(scene)
        for scene in scenes
    ):
        return result

    role_preferences = {
        "architecture": (
            "foundation",
            "core_components",
            "mechanism"
        ),
        "cyclic_process": (
            "foundation",
            "mechanism",
            "model_explanation"
        ),
        "linear_process": (
            "mechanism",
            "objective_explanation",
            "model_explanation"
        )
    }

    eligible = [
        scene for scene in scenes
        if scene.get("role")
        in role_preferences[kind]
    ]

    eligible.sort(
        key=lambda scene: scene["scene_number"]
    )

    if not eligible:
        return result

    evidence = extract_evidence(
        package.get("research_report", "")
    )

    claims = evidence.get("claims", [])

    noise = re.compile(
        r"\b(?:parents can|teach kids|"
        r"lesson is adapted|storytelling|"
        r"fun and engaging way)\b",
        re.I
    )

    claims = [
        claim for claim in claims
        if isinstance(claim, str)
        and not noise.search(claim)
    ]

    count = min(
        len(eligible),
        len(labels)
    )

    eligible = eligible[:count]

    assignments = {}

    base, remainder = divmod(
        len(labels), count
    )

    cursor = 0
    used_claims = set()

    for index, scene in enumerate(eligible):

        size = base + int(index < remainder)

        owned = labels[cursor:cursor + size]

        cursor += size

        supporting = []

        for label in owned:

            ranked = []

            for claim in claims:

                if claim in used_claims:
                    continue

                if not contains_label(
                    claim, label
                ):
                    continue

                matches = sum(
                    contains_label(claim, other)
                    for other in labels
                )

                # Prefer focused explanations over
                # claims listing every concept.

                if matches >= len(labels):
                    continue

                score = (
                    10 * int(matches == 1)
                    + min(len(claim.split()), 30)
                )

                ranked.append((score, claim))

            ranked.sort(
                key=lambda item: item[0],
                reverse=True
            )

            for _, claim in ranked[:2]:

                if claim not in used_claims:

                    supporting.append(claim)
                    used_claims.add(claim)

        number = scene["scene_number"]

        assignments[number] = {
            "owned_concepts": owned,
            "supporting_claims": supporting,
            "other_concepts": [
                label for label in labels
                if label not in owned
            ],
            "instruction": (
                "Explain the owned concepts using "
                "their supporting evidence. Other "
                "concepts may be mentioned for "
                "necessary context, but their full "
                "definitions belong to other scenes. "
                "Do not invent missing explanations."
            )
        }

    assigned = [
        label
        for item in assignments.values()
        for label in item["owned_concepts"]
    ]

    result.update({
        "applicable": True,
        "assignments": assignments,
        "unassigned_labels": [
            label for label in labels
            if label not in assigned
        ],
        "unique_evidence_claims": len(used_claims),
        "ownership_complete": assigned == labels
    })

    return result
