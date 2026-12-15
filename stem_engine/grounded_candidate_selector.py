import re

from itertools import combinations
from difflib import SequenceMatcher

from .content_reliability import get_word_limits
from .learning_objective_coverage import normalize_terms


def normalize(text):

    return " ".join(
        re.findall(r"\w+", text.casefold())
    )


def is_formula(text):

    return bool(
        "=" in text
        and re.search(r"[+*/^()]|sin|cos|sqrt", text)
    )


def is_complete_sentence(text):

    if not isinstance(text, str):
        return False

    text = text.strip()

    if len(text.split()) < 5:
        return False

    if is_formula(text):
        return False

    return bool(
        re.search(
            r"\b(is|are|was|were|has|have|"
            r"contains?|moves?|changes?|"
            r"stays?|remains?|reaches?|"
            r"combines?|depends?|affects?|"
            r"increases?|decreases?|"
            r"represents?|shows?|"
            r"follows?|forms?|"
            r"uses?|produces?|"
            r"determines?|returns?|"
            r"accelerates?|"
            r"becomes?|acts?|"
            r"travels?|explains?)\b",
            text,
            flags=re.IGNORECASE,
        )
    )


def select_grounded_candidate(
    scene,
    entries,
    other_narrations=None,
    similarity_threshold=0.8,
):

    target = scene["target_word_count"]

    minimum, maximum = get_word_limits(target)

    other_narrations = other_narrations or []

    objectives = " ".join(
        scene.get("learning_objectives", [])
    )

    objective_terms = set(
        normalize_terms(objectives)
    )

    valid_entries = []
    seen = set()

    for entry in entries:

        narration = entry.get("narration", "")
        display = entry.get("display", "")

        if not isinstance(narration, str):
            continue

        if not isinstance(display, str):
            continue

        narration = " ".join(narration.split())
        display = " ".join(display.split())

        if not is_complete_sentence(narration):
            continue

        if not display or len(display) > 90:
            continue

        if len(narration.split()) > maximum:
            continue

        if normalize(narration) in seen:
            continue

        seen.add(normalize(narration))

        valid_entries.append({
            "narration": narration.rstrip(".") + ".",
            "display": display,
        })

    candidates = []

    # Limit search size for predictable performance.
    valid_entries = valid_entries[:20]

    for size in range(
        2,
        min(4, len(valid_entries)) + 1,
    ):

        for group in combinations(
            valid_entries,
            size,
        ):

            narration = " ".join(
                item["narration"]
                for item in group
            )

            word_count = len(narration.split())

            if not minimum <= word_count <= maximum:
                continue

            display = list(dict.fromkeys(
                item["display"]
                for item in group
            ))

            if len(display) < 2:
                continue

            similarity = max(
                (
                    SequenceMatcher(
                        None,
                        normalize(narration),
                        normalize(previous),
                    ).ratio()
                    for previous in other_narrations
                    if isinstance(previous, str)
                    and previous.strip()
                ),
                default=0.0,
            )

            if similarity >= similarity_threshold:
                continue

            narration_terms = set(
                normalize_terms(narration)
            )

            matched = (
                objective_terms & narration_terms
            )

            coverage = (
                len(matched) / len(objective_terms)
                if objective_terms
                else 0.0
            )

            candidates.append({
                "narration": narration,
                "display_content": display,
                "word_count": word_count,
                "maximum_similarity": similarity,
                "objective_coverage": coverage,
                "matched_objective_terms": sorted(
                    matched
                ),
                "missing_objective_terms": sorted(
                    objective_terms - matched
                ),
                "distance": abs(word_count - target),
            })

    if not candidates:

        return {
            "accepted": False,
            "method": "no_valid_grounded_candidate",
            "content": None,
            "additional_ai_calls": 0,
        }

    best = min(
        candidates,
        key=lambda item: (
            -item["objective_coverage"],
            item["distance"],
            item["maximum_similarity"],
        ),
    )

    return {
        "accepted": True,
        "method": "objective_ranked_grounded_recovery",
        "content": {
            "title": (
                scene.get("scene_title")
                or "Scientific Concept"
            )[:80],
            "narration": best["narration"],
            "display_content": best["display_content"],
        },
        "word_count": best["word_count"],
        "maximum_similarity": best[
            "maximum_similarity"
        ],
        "objective_coverage": best[
            "objective_coverage"
        ],
        "matched_objective_terms": best[
            "matched_objective_terms"
        ],
        "missing_objective_terms": best[
            "missing_objective_terms"
        ],
        "candidate_count": len(candidates),
        "semantic_alignment_verified": False,
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0,
    }
