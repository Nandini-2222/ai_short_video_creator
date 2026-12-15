
"""Deterministic visual pacing and repetition analysis."""

import re
import math

from difflib import SequenceMatcher
from itertools import combinations


READING_WORDS_PER_SECOND = 2.5


def normalize_sentence(text):

    return " ".join(
        re.findall(r"\w+", text.casefold())
    )


def split_sentences(text):

    return [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+", text
        )
        if len(sentence.split()) >= 5
    ]



# CONTAINMENT_DETECTION_V2

def sentence_containment(first, second):

    a = normalize_sentence(first).split()
    b = normalize_sentence(second).split()

    shorter, longer = sorted(
        (a, b), key=len
    )

    if len(shorter) < 6:
        return False

    if len(shorter) / len(longer) < 0.60:
        return False

    return any(
        longer[i:i + len(shorter)] == shorter
        for i in range(
            len(longer) - len(shorter) + 1
        )
    )


def detect_sentence_repetition(
    scenes,
    threshold=0.88,
):

    issues = []

    for first, second in combinations(scenes, 2):

        # A summary may intentionally recap earlier material.
        if second.get("role") == "summary":
            continue

        for a in split_sentences(first["narration"]):

            for b in split_sentences(second["narration"]):

                left = normalize_sentence(a)
                right = normalize_sentence(b)

                if not left or not right:
                    continue

                similarity = SequenceMatcher(
                    None,
                    left,
                    right,
                    autojunk=False,
                ).ratio()

                contained = sentence_containment(a, b)

                if similarity < threshold and not contained:
                    continue

                issues.append({
                    "type": "sentence_repetition",
                    "severity": "warning",
                    "reference_scene": first["scene_number"],
                    "affected_scene": second["scene_number"],
                    "similarity": round(similarity, 4),
                    "containment_detected": contained,
                    "reference_sentence": a,
                    "repeated_sentence": b,
                    "message": (
                        "Repeated sentence detected. "
                        "Review the assigned scene purpose."
                    ),
                })

    return issues


def plan_display_cards(
    lines,
    available_seconds,
    role="",
):

    lines = [
        optimize_display_statement(statement)
        for statement in reconstruct_display_statements(lines)
    ]
    if (
        not math.isfinite(available_seconds)
        or available_seconds <= 0
    ):
        raise ValueError("Invalid display duration.")

    unique = []
    seen = set()

    for line in lines:

        line = str(line).strip()
        key = normalize_sentence(line)

        if line and key not in seen:

            unique.append(line)
            seen.add(key)

    word_budget = max(
        1,
        math.floor(
            max(0, available_seconds - 0.5)
            * READING_WORDS_PER_SECOND
        ),
    )

    if available_seconds < 5:
        maximum_cards = 1
    elif available_seconds < 8:
        maximum_cards = 2
    elif available_seconds < 12:
        maximum_cards = 3
    else:
        maximum_cards = 4

    if role == "introduction":
        maximum_cards = min(maximum_cards, 2)

    selected = []
    used_words = 0

    for line in unique:

        if len(selected) >= maximum_cards:
            break

        words = len(line.split())

        if used_words + words > word_budget:
            continue

        selected.append(line)
        used_words += words

    # Never truncate formulas or scientific statements.
    # If nothing fits, retain the shortest complete line
    # and report that the reading budget is exceeded.

    if not selected and unique:

        selected = [
            min(unique, key=lambda line: len(line.split()))
        ]

        used_words = len(selected[0].split())

    reading_time = (
        used_words / READING_WORDS_PER_SECOND
    )

    reveal_mode = (
        "simultaneous"
        if available_seconds < 8
        else "sequential"
    )

    return {
        "selected_lines": selected,
        "original_card_count": len(lines),
        "selected_card_count": len(selected),
        "word_budget": word_budget,
        "display_words": used_words,
        "estimated_reading_seconds": reading_time,
        "available_seconds": available_seconds,
        "reading_budget_satisfied": (
            used_words <= word_budget
        ),
        "reveal_mode": reveal_mode,
        "additional_ai_calls": 0,
    }



def reconstruct_display_statements(lines):
    import re

    groups = []

    for value in lines:
        line = re.sub(r"\s+", " ", str(value)).strip()

        if not line:
            continue

        if groups:
            previous = groups[-1]

            unfinished = not previous.endswith(
                (".", "!", "?", ";")
            )

            continuation = (
                line[0].islower()
                or bool(re.match(
                    r"^(and|or|but|which|that|with|from|to)\b",
                    line,
                    re.IGNORECASE
                ))
            )

            if unfinished and continuation:
                separator = "" if previous.endswith("-") else " "
                groups[-1] = previous + separator + line
                continue

        groups.append(line)

    statements = []

    for group in groups:

        group = re.sub(
            r"\bnon\s+(negative|linear)\b",
            r"non-\1",
            group,
            flags=re.IGNORECASE
        )

        statements.extend(
            part.strip()
            for part in re.split(
                r"(?<=[.!?])\s+(?=[A-Z])",
                group
            )
            if part.strip()
        )

    return statements




def optimize_display_statement(text):
    import re

    text = str(text).strip()

    replacements = [
        (
            r"\bis a method for finding\b",
            "finds"
        ),
        (
            r"\bis a special algorithm that helps computers solve problems by finding\b",
            "finds"
        ),
        (
            r"\bIt always selects\b",
            "Selects"
        ),
        (
            r"\bIt then examines\b",
            "Examines"
        ),
        (
            r"\bthe smallest known total cost\b",
            "the lowest known total cost"
        ),
        (
            r"\b, ensuring the path found is the shortest possible\b",
            ""
        ),
        (
            r"\b, making it essential for network and routing applications\b",
            ". Useful for network routing"
        ),
        (
            r"\bin order to\b",
            "to"
        ),
        (
            r"\bdue to the fact that\b",
            "because"
        ),
        (
            r"\bhas the ability to\b",
            "can"
        ),
        (
            r"\bis used in order to\b",
            "is used to"
        )
    ]

    for pattern, replacement in replacements:
        text = re.sub(
            pattern,
            replacement,
            text,
            flags=re.IGNORECASE
        )

    text = re.sub(r"\s+", " ", text).strip()

    if text:
        text = text[0].upper() + text[1:]

    return text

