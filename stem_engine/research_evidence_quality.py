
import re

from difflib import SequenceMatcher

from stem_engine.structured_knowledge import (
    extract_knowledge
)

from stem_engine.knowledge_grounding import (
    extract_evidence
)


def normalize(value):

    return " ".join(
        re.findall(
            r"[a-z0-9]+",
            str(value).casefold()
        )
    )


def contains_label(claim, label):

    return bool(
        re.search(
            r"\b" + re.escape(normalize(label)) + r"\b",
            normalize(claim)
        )
    )


def irrelevant_claim(claim):

    return bool(re.search(
        r"\b(?:"
        r"parents can use|"
        r"teachers can use|"
        r"this lesson is adapted|"
        r"here we will look|"
        r"fun and engaging way|"
        r"subscribe to|"
        r"click here|"
        r"read more|"
        r"sign up for"
        r")\b",
        claim,
        re.I
    ))


def distinct_claims(claims):

    accepted = []
    rejected = []

    for claim in claims:

        if not isinstance(claim, str):
            continue

        claim = claim.strip()

        if irrelevant_claim(claim):

            rejected.append({
                "claim": claim,
                "reason": "irrelevant_instruction"
            })

            continue

        key = normalize(claim)

        if len(key.split()) < 5:
            continue

        duplicate = any(
            SequenceMatcher(
                None,
                key,
                normalize(previous)
            ).ratio() >= 0.84
            for previous in accepted
        )

        if duplicate:

            rejected.append({
                "claim": claim,
                "reason": "near_duplicate"
            })

            continue

        accepted.append(claim)

    return accepted, rejected


def explanatory_claim(claim, label, labels):

    if not contains_label(claim, label):
        return False

    # A list of concepts is not an explanation.
    if len(labels) >= 3:

        matched = sum(
            contains_label(claim, item)
            for item in labels
        )

        if matched >= 3:
            return False

    if len(normalize(claim).split()) < 7:
        return False

    if re.search(
        r"\b(?:stages|steps|components|tiers)"
        r"\s+(?:are|include|comprise)\b",
        claim,
        re.I
    ):
        return False

    return bool(re.search(
        r"\b(?:"
        r"is|are|occurs?|happens?|"
        r"forms?|changes?|converts?|"
        r"moves?|flows?|stores?|"
        r"processes|process|"
        r"receives?|sends?|handles?|"
        r"contains?|produces?|"
        r"provides?|uses?|"
        r"connects?|transfers?|"
        r"allows?|causes?|"
        r"removes?|reduces?|"
        r"increases?|decreases?|"
        r"returns?|represents?|"
        r"describes?|measures?|"
        r"begins?|ends?|"
        r"includes?|involves?"
        r")\b",
        claim,
        re.I
    ))


def assess_research(topic, report):

    evidence = extract_evidence(report)

    claims = evidence.get("claims", [])

    if not isinstance(claims, list):
        claims = []

    usable, rejected = distinct_claims(claims)

    knowledge = extract_knowledge(
        topic, report
    )

    structure = knowledge.get(
        "structured_visual_knowledge", {}
    )

    labels = structure.get("labels", [])

    if not labels:
        labels = knowledge.get(
            "ordered_stages", []
        )

    labels = list(dict.fromkeys(
        label.strip()
        for label in labels
        if isinstance(label, str)
        and label.strip()
    ))

    coverage = {}

    for label in labels:

        supporting = [
            claim for claim in usable
            if explanatory_claim(
                claim, label, labels
            )
        ]

        coverage[label] = {
            "explanation_available": bool(supporting),
            "supporting_claims": supporting
        }

    missing = [
        label for label, result in coverage.items()
        if not result["explanation_available"]
    ]

    queries = [
        f"{topic} {label} definition function mechanism"
        for label in missing
    ]

    if not labels and len(usable) < 4:

        queries.append(
            f"{topic} principles mechanism examples limitations"
        )

    return {
        "topic": topic,
        "knowledge_kind": knowledge.get("kind"),
        "usable_claims": usable,
        "usable_claim_count": len(usable),
        "rejected_claims": rejected,
        "required_labels": labels,
        "concept_coverage": coverage,
        "missing_explanations": missing,
        "suggested_queries": queries[:4],
        "evidence_sufficient": (
            len(usable) >= 4 and not missing
        ),
        "assessment_method":
            "deterministic_lexical_evidence_coverage",
        "factual_accuracy_verified": False,
        "requires_review": True,
        "additional_ai_calls": 0
    }
