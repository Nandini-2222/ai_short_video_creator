
"""Deterministic scene-wise allocation of unverified evidence."""

import re
from difflib import SequenceMatcher

from .knowledge_grounding import extract_evidence
from .educational_reliability import (
    assigned_stages,
    assigned_concepts
)

STOP = set("""
the a an of to in for and or is are was were
explain describe identify understand discuss
topic concept concepts main educational
supported evidence use relevant scene
history historical earlier later developments
""".split())

def terms(text):
    return {
        word for word in re.findall(
            r"[a-z][a-z0-9-]+", str(text).lower()
        )
        if word not in STOP
    }

def normalize(text):
    return " ".join(
        re.findall(r"\w+", text.lower())
    )

def allocate_scene_evidence(package):

    evidence = extract_evidence(
        package.get("research_report")
    )

    claims = []

    for claim in evidence["claims"]:
        if any(
            SequenceMatcher(
                None, normalize(claim), normalize(old)
            ).ratio() >= 0.86
            for old in claims
        ):
            continue

        claims.append(claim)

    scenes = package.get("scenes", [])
    topic_words = terms(package.get("topic", ""))

    allocations = {
        s["scene_number"]: [] for s in scenes
    }

    core = [
        s for s in scenes
        if s.get("role") not in (
            "introduction", "summary"
        )
    ]

    used = set()

    def score(scene, claim):

        labels = (
            assigned_stages(scene)
            + assigned_concepts(scene)
        )

        claim_words = terms(claim)

        objective_words = terms(
            scene.get("scene_title", "") + " "
            + scene.get("purpose", "") + " "
            + " ".join(
                scene.get("learning_objectives", [])
            )
        ) - topic_words

        label_score = sum(
            12 for label in labels
            if re.search(
                r"(?<!\w)" + re.escape(label)
                + r"(?!\w)", claim, re.I
            )
        )

        return (
            label_score
            + 3 * len(objective_words & claim_words)
            + len(topic_words & claim_words)
        )

    # First prioritize scenes with explicit assignments.
    ordered = sorted(
        core,
        key=lambda s: (
            not bool(
                assigned_stages(s)
                or assigned_concepts(s)
            ),
            s["scene_number"]
        )
    )

    # Give each core scene one distinct claim first.
    for scene in ordered:

        available = [
            i for i in range(len(claims))
            if i not in used
        ]

        if not available:
            continue

        best = max(
            available,
            key=lambda i: (
                score(scene, claims[i]), -i
            )
        )

        if score(scene, claims[best]) <= 0:
            continue

        allocations[scene["scene_number"]].append(
            claims[best]
        )
        used.add(best)

    # Allocate remaining claims to the best matching scene.
    for i, claim in enumerate(claims):

        if i in used:
            continue

        eligible = [
            s for s in core
            if len(allocations[s["scene_number"]]) < 3
        ]

        if not eligible:
            break

        best = max(
            eligible,
            key=lambda s: (
                score(s, claim),
                -len(allocations[s["scene_number"]]),
                -s["scene_number"]
            )
        )

        if score(best, claim) > 0:
            allocations[best["scene_number"]].append(
                claim
            )
            used.add(i)

    for scene in scenes:

        number = scene["scene_number"]

        if scene.get("role") == "introduction":
            allocations[number] = claims[:1]

        elif scene.get("role") == "summary":
            allocations[number] = [
                claim
                for s in core
                for claim in allocations[
                    s["scene_number"]
                ][:1]
            ][:6]

    return {
        "allocations": allocations,
        "unique_claims": len(claims),
        "allocated_core_claims": len(used),
        "unassigned_core_scenes": [
            s["scene_number"] for s in core
            if not allocations[s["scene_number"]]
        ],
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False
    }
