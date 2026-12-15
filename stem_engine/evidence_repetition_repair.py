
from copy import deepcopy
from difflib import SequenceMatcher
from itertools import combinations
import re

from stem_engine.automatic_content_recovery import (
    build_updated_scene,
    protected_scene
)


def normalize(text):

    return " ".join(
        re.findall(r"\w+", str(text).lower())
    )


def words(text):

    return set(normalize(text).split())


def sentences(text):

    return [
        item.strip()
        for item in re.split(
            r"(?<=[.!?])\s+", str(text)
        )
        if item.strip()
    ]


def similarity(a, b):

    a, b = normalize(a), normalize(b)

    if not a or not b:
        return 0

    if a in b or b in a:
        return 1

    return SequenceMatcher(None, a, b).ratio()


def clean_claim(text):

    text = str(text).strip()

    text = re.sub(
        r"^The Rotor Spins the Shaft\s+",
        "",
        text
    )

    text = re.sub(
        r"^The Generator Converts Mechanical Energy into Electrical Energy\s+",
        "",
        text
    )

    return text


def recover_repeated_content(package, evaluator):

    result = deepcopy(package)

    report = evaluator(result)

    claims = (
        report.get("research_evidence", {}).get("claims")
        or result.get("structured_knowledge", {}).get(
            "relevant_claims", []
        )
    )

    claims = list(dict.fromkeys(
        clean_claim(c)
        for c in claims
        if isinstance(c, str)
    ))

    repaired = []

    for number in report.get("repair_scenes", []):

        index = number - 1
        scene = result["scenes"][index]

        if protected_scene(scene):
            continue

        if scene.get("visual_strategy") != "text":
            continue

        if scene.get("role") in (
            "summary", "recap"
        ):
            continue

        if "Required stages:" in scene.get("purpose", ""):
            continue

        issues = [
            item for item in report.get("issues", [])
            if item.get("affected_scene") == number
        ]

        if not issues or any(
            item.get("type") not in (
                "sentence_repetition",
                "cross_scene_repetition"
            )
            for item in issues
        ):
            continue

        other_sentences = [
            sentence
            for other in result["scenes"]
            if other["scene_number"] != number
            for sentence in sentences(
                other.get("narration", "")
            )
        ]

        focus = words(
            scene.get("scene_title", "") + " " +
            scene.get("purpose", "") + " " +
            " ".join(scene.get("learning_objectives", []))
        )

        topic_words = words(result["topic"])

        specific_focus = focus - topic_words

        available = []

        for claim in claims:

            if len(claim.split()) < 8:
                continue

            if any(
                similarity(claim, old) >= .8
                for old in other_sentences
            ):
                continue

            relevance = len(
                words(claim) & specific_focus
            )

            if relevance < 1:
                continue

            available.append((relevance, claim))

        available.sort(reverse=True)

        available = [
            claim for _, claim in available[:8]
        ]

        target = scene.get("target_word_count") or 30

        candidates = []

        for size in (1, 2, 3):

            for group in combinations(available, size):

                narration = " ".join(group)

                count = len(narration.split())

                if not target*.6 <= count <= target*1.5:
                    continue

                coverage = len(
                    words(narration) & specific_focus
                )

                score = (
                    coverage * 4
                    - abs(count-target)*.15
                )

                candidates.append(
                    (score, narration)
                )

        candidates.sort(reverse=True)

        for _, narration in candidates[:20]:

            labels = []

            for label in scene.get("display_content", []):

                if normalize(label) in normalize(narration):
                    labels.append(label)

            for label in re.findall(
                r"\b(?:[A-Za-z]+(?:\s+[A-Za-z]+){1,3})\b",
                narration
            ):

                if len(labels) >= 4:
                    break

                if words(label) & specific_focus:
                    labels.append(label.strip().capitalize())

            labels = list(dict.fromkeys(labels))[:4]

            if not labels:
                continue

            candidate = {
                "title": scene["scene_title"],
                "narration": narration,
                "display_content": labels
            }

            try:

                updated = build_updated_scene(
                    result,
                    scene,
                    candidate,
                    "text",
                    "unused_evidence_repair"
                )

                trial = deepcopy(result)
                trial["scenes"][index] = updated

                quality = evaluator(trial)

                if number in quality.get("repair_scenes", []):
                    continue

                if quality.get("error_count", 0) >= report.get(
                    "error_count", 0
                ):
                    continue

                result = trial
                report = quality
                repaired.append(number)

                print(
                    "[EVIDENCE REPAIR]",
                    "Scene", number,
                    "|", narration
                )

                break

            except Exception:
                continue

    result["evidence_repetition_repair"] = {
        "repaired_scenes": repaired,
        "additional_ai_calls": 0,
        "quality_passed": report.get(
            "quality_passed", False
        ),
        "factual_accuracy_verified": False
    }

    return result
