
import re

from difflib import SequenceMatcher
from .content_reliability import get_word_limits


ROLE_SECTIONS = {
    "introduction": ["introduction", "components"],
    "foundation": ["introduction", "components"],
    "core_components": ["components", "model"],
    "mechanism": ["mechanism", "model"],
    "model_explanation": ["model", "components"],
    "worked_example": ["example", "model"],
    "visual_demonstration": ["example", "mechanism"],
    "summary": ["summary", "components"],
}


def normalize(text):
    return " ".join(
        re.findall(r"\w+", text.casefold())
    )


def similarity(first, second):
    return SequenceMatcher(
        None,
        normalize(first),
        normalize(second),
    ).ratio()


def suspicious_display_line(text):

    if not isinstance(text, str) or not text.strip():
        return True

    patterns = [
        r"\b[a-zA-Z]\w*(?:_\w+){2,}\s*=",
        r"^\s*(?:import|from)\s+\w+",
        r"^\s*def\s+\w+\s*\(",
        r"^\s*print\s*\(",
        r"```",
        r"<\?php",
    ]

    return any(
        re.search(pattern, text)
        for pattern in patterns
    )


def get_profile_facts(profile, sections):

    facts = []
    seen = set()

    for section in sections:

        values = profile.get(section, [])

        if isinstance(values, str):
            values = [values]

        if not isinstance(values, list):
            continue

        for value in values:

            if not isinstance(value, str):
                continue

            value = value.strip()

            if suspicious_display_line(value):
                continue

            key = normalize(value)

            if key and key not in seen:
                facts.append(value)
                seen.add(key)

    return facts


def as_sentence(fact):

    fact = fact.strip().rstrip(".!?")

    if not fact:
        return ""

    if ":" in fact:
        label, value = fact.split(":", 1)
        return f"The {label.strip().lower()} is {value.strip()}."

    if fact[0].isdigit():
        return f"The structure contains {fact}."

    return fact[0].upper() + fact[1:] + "."


def recover_grounded_content(
    scene,
    other_narrations=None,
    similarity_threshold=0.8,
):

    context = scene.get("scientific_context") or {}
    profile = context.get("reference_profile") or {}
    role = scene.get("role")

    result = {
        "accepted": False,
        "content": None,
        "method": "grounded_recovery_unavailable",
        "additional_ai_calls": 0,
    }

    if not context.get("supported") or not profile:
        return result

    if role not in ROLE_SECTIONS:
        result["method"] = "unsupported_scene_role"
        return result

    minimum, maximum = get_word_limits(
        scene["target_word_count"]
    )

    facts = get_profile_facts(
        profile,
        ROLE_SECTIONS[role],
    )

    if len(facts) < 2:
        result["method"] = "insufficient_grounded_facts"
        return result

    sentences = [
        as_sentence(fact)
        for fact in facts
    ]

    other_narrations = other_narrations or []

    candidates = []

    for start in range(len(sentences)):

        selected = []
        selected_facts = []

        for index in range(start, len(sentences)):

            candidate = " ".join(
                selected + [sentences[index]]
            )

            count = len(candidate.split())

            if count > maximum:
                continue

            selected.append(sentences[index])
            selected_facts.append(facts[index])

            if len(selected_facts) < 2:
                continue

            if count < minimum:
                continue

            score = max(
                (
                    similarity(candidate, other)
                    for other in other_narrations
                    if other.strip()
                ),
                default=0.0,
            )

            if score >= similarity_threshold:
                continue

            candidates.append({
                "narration": candidate,
                "display_content": selected_facts[:4],
                "word_count": count,
                "similarity": score,
                "distance": abs(
                    count - scene["target_word_count"]
                ),
            })

    if not candidates:
        result["method"] = "no_valid_grounded_candidate"
        return result

    best = min(
        candidates,
        key=lambda item: (
            item["distance"],
            item["similarity"],
        ),
    )

    title = scene.get("scene_title") or profile.get(
        "title", "Scientific Concept"
    )

    result.update({
        "accepted": True,
        "method": "deterministic_profile_recovery",
        "content": {
            "title": title[:80],
            "narration": best["narration"],
            "display_content": best["display_content"],
        },
        "word_count": best["word_count"],
        "maximum_similarity": best["similarity"],
        "profile_model": context.get("model"),
        "scene_role": role,
        "factual_accuracy_verified": False,
    })

    return result



# ==========================================
# Schema-aware grounded content safeguards
# ==========================================

def select_schema_safe_display(lines):

    selected = []
    seen = set()

    for line in lines:

        if not isinstance(line, str):
            continue

        line = " ".join(line.split())

        if suspicious_display_line(line):
            continue

        if len(line) > 90:
            continue

        key = line.casefold()

        if key in seen:
            continue

        seen.add(key)
        selected.append(line)

        if len(selected) == 4:
            break

    return selected


_original_as_sentence = as_sentence


def as_sentence(fact):

    import re

    match = re.fullmatch(
        r"Total\s+(atoms|bonds):\s*(\d+)\.?",
        fact.strip(),
        flags=re.IGNORECASE,
    )

    if match:

        noun = match.group(1).lower()
        count = int(match.group(2))

        if count == 1:
            return f"There is 1 {noun[:-1]} in total."

        return f"There are {count} {noun} in total."

    return _original_as_sentence(fact)


_original_recover_grounded_content = recover_grounded_content


def recover_grounded_content(
    scene,
    other_narrations=None,
    similarity_threshold=0.8,
):

    result = _original_recover_grounded_content(
        scene,
        other_narrations=other_narrations,
        similarity_threshold=similarity_threshold,
    )

    if not result.get("accepted"):
        return result

    content = result["content"]

    display = select_schema_safe_display(
        content["display_content"]
    )

    if len(display) < 2:

        return {
            "accepted": False,
            "reason": "Insufficient schema-safe display facts.",
            "additional_ai_calls": 0,
            "factual_accuracy_verified": False,
        }

    content["display_content"] = display

    result["display_schema_checked"] = True
    result["display_maximum_characters"] = 90

    return result


# OBJECTIVE_RANKED_RECOVERY_V1

from .grounded_fact_preparation import (
    prepare_grounded_entries,
    ROLE_SECTIONS as IMPROVED_ROLE_SECTIONS,
)

from .grounded_candidate_selector import (
    select_grounded_candidate,
)

from .learning_objective_coverage import (
    evaluate_objective_coverage,
)

ROLE_SECTIONS.update(IMPROVED_ROLE_SECTIONS)

_legacy_grounded_recovery = recover_grounded_content


def recover_grounded_content(
    scene,
    other_narrations=None,
    similarity_threshold=0.8,
):

    context = scene.get("scientific_context") or {}

    if not context.get("supported"):
        return {
            "accepted": False,
            "content": None,
            "method": "grounded_recovery_unavailable",
            "additional_ai_calls": 0,
        }

    entries = prepare_grounded_entries(scene)

    entries = [
        entry for entry in entries
        if not suspicious_display_line(entry["display"])
    ]

    result = select_grounded_candidate(
        scene,
        entries,
        other_narrations=other_narrations,
        similarity_threshold=similarity_threshold,
    )

    if result.get("accepted"):

        content = result["content"]

        display = select_schema_safe_display(
            content["display_content"]
        )

        if len(display) >= 2:

            content["display_content"] = display

            result.update({
                "profile_model": context.get("model"),
                "scene_role": scene.get("role"),
                "display_schema_checked": True,
                "display_maximum_characters": 90,
                "legacy_fallback_used": False,
                "objective_coverage_report":
                    evaluate_objective_coverage(
                        scene,
                        content["narration"],
                    ),
                "factual_accuracy_verified": False,
                "semantic_alignment_verified": False,
            })

            return result

    legacy = _legacy_grounded_recovery(
        scene,
        other_narrations=other_narrations,
        similarity_threshold=similarity_threshold,
    )

    legacy["legacy_fallback_used"] = True

    if legacy.get("accepted"):

        legacy["objective_coverage_report"] = (
            evaluate_objective_coverage(
                scene,
                legacy["content"]["narration"],
            )
        )

    return legacy
