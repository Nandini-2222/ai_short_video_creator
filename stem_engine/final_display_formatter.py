
import re
from copy import deepcopy
from functools import lru_cache


@lru_cache(maxsize=1)
def get_nlp():

    import spacy
    return spacy.load("en_core_web_sm")


def normalize(text):

    return " ".join(
        re.findall(r"\w+", str(text).lower())
    )


def protected(scene):

    route = scene.get("scientific_route") or {}
    context = scene.get("scientific_context") or {}

    return (
        route.get("scientific_animation")
        or context.get("supported")
        or scene.get("visual_dimension") == "3d"
        or scene.get("specialized_rendering")
        or scene.get("visual_motion_plan")
        or scene.get("action_narration_ready")
        or scene.get("production_candidates")
        or len(scene.get("narration_segments") or []) > 1
        or scene.get("visual_strategy") != "text"
        or scene.get("render_type") not in (
            "animated_title",
            "element_highlighting"
        )
    )


def extract_phrases(narration):

    doc = get_nlp()(narration)

    phrases = []

    for chunk in doc.noun_chunks:

        tokens = list(chunk)

        while tokens and (
            tokens[0].pos_ in ("DET", "PRON")
            or tokens[0].is_stop
        ):
            tokens.pop(0)

        if not tokens or len(tokens) > 5:
            continue

        if tokens[-1].pos_ not in ("NOUN", "PROPN"):
            continue

        phrase = " ".join(
            token.text for token in tokens
        ).strip()

        if len(phrase) < 3 or len(phrase) > 38:
            continue

        if normalize(phrase) in (
            "thing", "things", "way",
            "process", "principle", "motion"
        ):
            continue

        phrases.append(phrase)

    return list(dict.fromkeys(phrases))


def valid_label(label, narration):

    label = str(label).strip()

    if not label or len(label) > 42:
        return False

    if normalize(label) not in normalize(narration):
        return False

    doc = get_nlp()(label)

    if not len(doc):
        return False

    if doc[-1].pos_ in (
        "AUX", "ADP", "DET", "PRON",
        "CCONJ", "SCONJ"
    ):
        return False

    if doc[0].pos_ in ("PRON", "SCONJ"):
        return False

    return True


def shorten_title(title, phrases):

    title = str(title).strip()

    if len(title) <= 48:
        return title

    cleaned = re.sub(
        r"^(Explain|Understand|Describe|Discuss|Identify|Define)\s+",
        "",
        title,
        flags=re.I
    )

    if len(cleaned) <= 48:
        return cleaned[0].upper() + cleaned[1:]

    title_words = set(normalize(title).split())

    ranked = sorted(
        phrases,
        key=lambda p: len(
            set(normalize(p).split()) & title_words
        ),
        reverse=True
    )

    if ranked:

        phrase = ranked[0]

        if set(normalize(phrase).split()) & title_words:
            return phrase[0].upper() + phrase[1:]

    return title


def format_display(package):

    result = deepcopy(package)

    changes = []

    for scene in result.get("scenes", []):

        if protected(scene):
            continue

        narration = scene.get("narration", "")

        if not narration:
            continue

        instruction = scene.get("animation_instruction") or {}
        config = instruction.get("config") or {}

        if config.get("component_instruction"):
            continue

        previous = scene.get("display_content") or []

        phrases = extract_phrases(narration)

        labels = [
            label for label in previous
            if valid_label(label, narration)
        ]

        for phrase in phrases:

            if len(labels) >= 4:
                break

            if any(
                normalize(phrase) == normalize(label)
                for label in labels
            ):
                continue

            labels.append(
                phrase[0].upper() + phrase[1:]
            )

        if not labels:
            continue

        labels = labels[:4]

        old_title = scene.get("scene_title", "")
        display_title = shorten_title(old_title, phrases)

        if labels != previous or display_title != old_title:

            scene["display_content"] = labels

            config["lines"] = labels
            config["title"] = display_title

            instruction["config"] = config

            scene["animation_instruction"] = instruction

            changes.append({
                "scene_number": scene["scene_number"],
                "original_title": old_title,
                "display_title": display_title,
                "old_labels": previous,
                "new_labels": labels
            })

    result["final_display_formatting"] = {
        "changes": changes,
        "additional_ai_calls": 0,
        "narration_modified": False
    }

    return result
