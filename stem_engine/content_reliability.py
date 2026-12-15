
import re


def get_word_limits(target):
    if isinstance(target, bool) or not isinstance(target, int):
        raise ValueError("Target must be an integer.")

    if target <= 0:
        raise ValueError("Target must be positive.")

    minimum = max(5, int(target * 0.6))
    maximum = max(minimum, int(target * 1.5))

    return minimum, maximum


def normalize_sentence(text):
    return " ".join(
        re.findall(r"\w+", text.casefold())
    )


def correct_narration_deterministically(narration, target):

    minimum, maximum = get_word_limits(target)

    original = " ".join(narration.split())
    original_count = len(original.split())

    result = {
        "narration": original,
        "original_word_count": original_count,
        "final_word_count": original_count,
        "minimum_words": minimum,
        "maximum_words": maximum,
        "corrected": False,
        "accepted": minimum <= original_count <= maximum,
        "method": "unchanged",
        "additional_ai_calls": 0,
    }

    if not original:
        result["method"] = "empty_narration"
        return result

    if result["accepted"]:
        return result

    sentences = re.split(
        r"(?<=[.!?])\s+",
        original,
    )

    unique_sentences = []
    seen = set()

    for sentence in sentences:

        key = normalize_sentence(sentence)

        if key not in seen:
            unique_sentences.append(sentence)
            seen.add(key)

    candidate = " ".join(unique_sentences)
    count = len(candidate.split())

    if minimum <= count <= maximum and candidate != original:

        result.update({
            "narration": candidate,
            "final_word_count": count,
            "corrected": True,
            "accepted": True,
            "method": "duplicate_sentence_removal",
        })

        return result

    result["method"] = "requires_grounded_recovery"

    return result
