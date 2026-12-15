
import re

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "be", "been", "being", "of", "to", "in",
    "on", "at", "for", "with", "by", "from",
    "and", "or", "as", "it", "its", "their",
    "this", "that", "these", "those", "how",
    "what", "why", "which", "can", "will",
    "about", "into", "using", "used", "use",
    "define", "explain", "describe", "identify",
    "understand", "learn", "discuss", "introduce",
    "demonstrate", "illustrate", "show",
    "compare", "calculate", "recognize",
    "basic", "concept", "concepts", "role",
    "importance", "example", "examples",
}


def normalize_terms(text):

    if not isinstance(text, str):
        return set()

    tokens = re.findall(
        r"[a-z0-9]+",
        text.casefold(),
    )

    terms = set()

    for token in tokens:

        if token in STOP_WORDS:
            continue

        if len(token) < 2:
            continue

        # Lightweight plural normalization.
        if token.endswith("ies") and len(token) > 4:
            token = token[:-3] + "y"

        elif (
            token.endswith("s")
            and len(token) > 3
            and not token.endswith(
                ("ss", "us", "is")
            )
        ):
            token = token[:-1]

        terms.add(token)

    return terms


def evaluate_objective_coverage(
    scene,
    narration,
    minimum_coverage=0.75,
):

    if not 0 < minimum_coverage <= 1:
        raise ValueError(
            "Coverage threshold must be within (0, 1]."
        )

    objectives = scene.get(
        "learning_objectives", []
    ) or []

    narration_terms = normalize_terms(narration)

    reports = []

    for objective in objectives:

        objective_terms = normalize_terms(
            objective
        )

        matched = (
            objective_terms & narration_terms
        )

        missing = (
            objective_terms - narration_terms
        )

        coverage = (
            len(matched) / len(objective_terms)
            if objective_terms
            else None
        )

        reports.append({
            "objective": objective,
            "objective_terms": sorted(
                objective_terms
            ),
            "matched_terms": sorted(matched),
            "missing_terms": sorted(missing),
            "coverage": coverage,
            "coverage_passed": (
                coverage is not None
                and coverage >= minimum_coverage
            ),
        })

    assessed = [
        item for item in reports
        if item["coverage"] is not None
    ]

    applicable = bool(assessed)

    passed = (
        all(
            item["coverage_passed"]
            for item in assessed
        )
        if applicable
        else None
    )

    return {
        "status": "objective_coverage_checked",
        "method": "deterministic_lexical_coverage",
        "applicable": applicable,
        "coverage_passed": passed,
        "minimum_coverage": minimum_coverage,
        "objective_count": len(objectives),
        "assessed_objective_count": len(assessed),
        "objectives": reports,
        "missing_terms": sorted({
            term
            for item in reports
            for term in item["missing_terms"]
        }),
        "semantic_alignment_verified": False,
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0,
    }
