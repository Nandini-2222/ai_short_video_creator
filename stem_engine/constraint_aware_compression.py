"""Bounded deterministic narration compression."""

import re
from collections import deque

from .duration_candidate_generator import (
    validate_candidate,
    deterministic_candidate,
)


COMPRESSION_RULES = (
    (r"\bFor example,\s*", ""),
    (r"\bFor instance,\s*", ""),
    (r"\bapproximately\b", "about"),
    (r"\bin order to\b", "to"),
    (r"\bdue to the fact that\b", "because"),
    (r"\bas a result of\b", "because of"),
    (r"\bat this point in time\b", "now"),
    (r"\bwith the exception of\b", "except"),
    (r"\bhas the ability to\b", "can"),
    (r"\bis able to\b", "can"),
    (r"\bmake use of\b", "use"),
    (r"\ba total of\s+", ""),
    (r"\bthe process of\s+", ""),
    (r"\bIt is important to note that\s+", ""),
    (r"\bIt should be noted that\s+", ""),
)


def normalize_candidate(text):

    text = " ".join(text.split())

    if text:
        text = text[0].upper() + text[1:]

    return text


def generate_variants(text):

    for pattern, replacement in COMPRESSION_RULES:

        revised = re.sub(
            pattern,
            replacement,
            text,
            flags=re.IGNORECASE,
        )

        revised = normalize_candidate(revised)

        if revised != text:
            yield revised


def compress_narration(
    scene,
    maximum_words,
    other_narrations=None,
    max_states=300,
):

    if type(maximum_words) is not int or maximum_words < 1:
        raise ValueError("Invalid word budget.")

    if type(max_states) is not int or max_states < 1:
        raise ValueError("Invalid search limit.")

    if (
        scene.get("action_narration_ready")
        or (scene.get("scientific_route") or {}).get(
            "scientific_animation"
        )
    ):
        raise ValueError("Scientific scene is protected.")

    original = normalize_candidate(scene["narration"])

    queue = deque([original])
    visited = {original}
    valid = []
    examined = 0

    while queue and examined < max_states:

        text = queue.popleft()
        examined += 1

        if len(text.split()) <= maximum_words:

            try:

                candidate = validate_candidate(
                    scene,
                    text,
                    maximum_words,
                    other_narrations,
                )

                valid.append(candidate)

            except ValueError:
                pass

        modified_scene = dict(scene)
        modified_scene["narration"] = text

        selected = deterministic_candidate(
            modified_scene,
            maximum_words,
            other_narrations,
        )

        if selected:

            try:

                candidate = validate_candidate(
                    scene,
                    selected,
                    maximum_words,
                    other_narrations,
                )

                valid.append(candidate)

            except ValueError:
                pass

        for revised in generate_variants(text):

            if revised in visited:
                continue

            if len(visited) >= max_states:
                break

            visited.add(revised)
            queue.append(revised)

    valid = list(set(valid))

    valid.sort(
        key=lambda text: (
            -len(text.split()),
            text != original,
            text,
        )
    )

    return {
        "status": (
            "compression_candidate_ready"
            if valid
            else "compression_requires_review"
        ),
        "candidate": valid[0] if valid else None,
        "maximum_words": maximum_words,
        "examined_states": examined,
        "valid_candidates": len(valid),
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False,
        "semantic_alignment_verified": False,
    }
