
import re

from .registry import get_available_objects


def normalize_text(value):

    text = str(value).casefold()

    text = text.replace("₂", "2")

    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text,
    )

    return " ".join(text.split())


def contains_keyword(text, keyword):

    keyword = normalize_text(keyword)

    if not keyword:
        return False

    pattern = (
        r"(?<!\w)"
        + re.escape(keyword)
        + r"(?!\w)"
    )

    return bool(
        re.search(pattern, text)
    )


def select_visual_objects(
    topic,
    narration="",
    stage_label="",
    stage_description="",
    max_objects=6,
):
    """Select registered visual objects using deterministic rules."""

    if not isinstance(topic, str) or not topic.strip():

        raise ValueError(
            "A valid topic is required."
        )

    if (
        isinstance(max_objects, bool)
        or not isinstance(max_objects, int)
        or max_objects < 1
    ):

        raise ValueError(
            "max_objects must be a positive integer."
        )

    fields = {
        "topic": normalize_text(topic),
        "narration": normalize_text(narration),
        "stage_label": normalize_text(stage_label),
        "stage_description": normalize_text(
            stage_description
        ),
    }

    weights = {
        "topic": 3,
        "narration": 2,
        "stage_label": 4,
        "stage_description": 5,
    }

    registry = get_available_objects()

    candidates = []

    for object_id, definition in registry.items():

        score = 0

        matched_keywords = set()

        matched_fields = set()

        for field_name, text in fields.items():

            field_matches = []

            for keyword in definition["keywords"]:

                if contains_keyword(text, keyword):

                    field_matches.append(keyword)

                    matched_keywords.add(keyword)

                    matched_fields.add(field_name)

            if field_matches:

                score += weights[field_name]

        if score > 0:

            candidates.append({
                "object_id": object_id,
                "name": definition["name"],
                "category": definition["category"],
                "score": score,
                "matched_keywords": sorted(
                    matched_keywords
                ),
                "matched_fields": sorted(
                    matched_fields
                ),
            })

    candidates.sort(
        key=lambda item: (
            -item["score"],
            item["object_id"],
        )
    )

    selected = candidates[:max_objects]

    return {
        "status": (
            "matched"
            if selected
            else "no_matching_objects"
        ),
        "topic": topic,
        "stage_label": stage_label,
        "selected_objects": selected,
        "object_count": len(selected),
        "selection_method": (
            "deterministic_keyword_scoring"
        ),
        "additional_ai_calls": 0,
    }
