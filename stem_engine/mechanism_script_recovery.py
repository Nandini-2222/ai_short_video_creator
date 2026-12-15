
import re

from copy import deepcopy

from stem_engine.mechanism_knowledge import (
    extract_mechanisms
)

from stem_engine.automatic_content_recovery import (
    protected_scene,
    build_updated_scene
)


def normalize(value):

    return " ".join(
        re.findall(
            r"\w+",
            str(value or "").lower()
        )
    )


def signature(relation):

    return (

        normalize(relation.get("kind")),

        normalize(relation.get("subject")),

        normalize(relation.get("action")),

        normalize(relation.get("object")),

        tuple(sorted(

            (
                normalize(key),
                normalize(value)
            )

            for key, value in relation.get(
                "locations", {}
            ).items()
        ))
    )


def relationship_coverage(narration, required):

    extracted = extract_mechanisms(
        [narration]
    ).get("relationships", [])

    observed = {
        signature(item)
        for item in extracted
    }

    missing = [

        item

        for item in required

        if signature(item) not in observed
    ]

    return {

        "required": len(required),

        "covered": len(required) - len(missing),

        "missing": missing,

        "passed": not missing,

        "factual_accuracy_verified": False
    }


def clean_evidence(value):

    value = re.sub(
        r"\[\d+\]",
        "",
        str(value)
    )

    value = value.replace("**", "")

    return " ".join(value.split()).strip()


def within_budget(scene, narration):

    target = int(
        scene.get("target_word_count")
        or len(scene.get("narration", "").split())
        or 25
    )

    count = len(narration.split())

    return (
        max(6, int(target * 0.6))
        <= count
        <= max(12, int(target * 1.5))
    )


def relationship_labels(relations):

    labels = []

    for relation in relations:

        candidates = [

            relation.get("subject"),

            relation.get("object"),

            *relation.get(
                "locations", {}
            ).values()
        ]

        for candidate in candidates:

            if not candidate:
                continue

            candidate = str(candidate).strip()

            if len(candidate) > 60:
                continue

            if normalize(candidate) not in {

                normalize(item)
                for item in labels
            }:

                labels.append(candidate)

    return labels[:4]


def recover_mechanism_scripts(package):

    result = deepcopy(package)

    metadata = result.get(
        "visual_aware_planning", {}
    )

    assignments = metadata.get(
        "assignments", {}
    )

    operations = []
    blockers = []
    preserved = []

    for index, scene in enumerate(
        result.get("scenes", [])
    ):

        number = scene["scene_number"]

        assignment = assignments.get(
            str(number), {}
        )

        required = assignment.get(
            "relationships", []
        )

        if not required:
            continue

        if protected_scene(scene):

            preserved.append(number)
            continue

        if scene.get("component_type") not in {
            None, "text"
        }:

            preserved.append(number)
            continue

        original = scene.get("narration", "")

        coverage = relationship_coverage(
            original, required
        )

        if coverage["passed"]:

            preserved.append(number)
            continue

        evidence = list(dict.fromkeys(

            clean_evidence(
                relation["supporting_evidence"]
            )

            for relation in required

            if relation.get("supporting_evidence")
        ))

        candidate_narration = " ".join(evidence)

        candidate_narration = expand_evidence(
            result,
            scene,
            candidate_narration,
            required
        )

        if not within_budget(
            scene, candidate_narration
        ):

            blockers.append({

                "scene_number": number,

                "reason": "evidence_outside_word_budget",

                "candidate_narration":
                    candidate_narration
            })

            continue

        coverage = relationship_coverage(
            candidate_narration,
            required
        )

        if not coverage["passed"]:

            blockers.append({

                "scene_number": number,

                "reason":
                    "relationship_coverage_incomplete",

                "coverage": coverage
            })

            continue

        display = relationship_labels(required)

        if len(display) < 2:

            blockers.append({

                "scene_number": number,

                "reason":
                    "insufficient_display_labels"
            })

            continue

        candidate = {

            "title": scene["scene_title"],

            "narration": candidate_narration,

            "display_content": display
        }

        try:

            updated = build_updated_scene(

                result,

                scene,

                candidate,

                "text",

                "deterministic_mechanism_recovery"
            )

            updated["narration_source"] = (
                "python_evidence_mechanism_recovery"
            )

            updated["mechanism_relationships"] = (
                deepcopy(required)
            )

            updated["mechanism_coverage"] = coverage

            result["scenes"][index] = updated

            operations.append({

                "scene_number": number,

                "before": original,

                "after": candidate_narration,

                "relationship_coverage": coverage
            })

        except Exception as exc:

            blockers.append({

                "scene_number": number,

                "reason": str(exc)
            })

    result["total_narration_words"] = sum(

        len(scene.get("narration", "").split())

        for scene in result.get("scenes", [])
    )

    audit = []

    for scene in result.get("scenes", []):

        number = scene["scene_number"]

        required = assignments.get(
            str(number), {}
        ).get("relationships", [])

        if required:

            audit.append({

                "scene_number": number,

                **relationship_coverage(
                    scene.get("narration", ""),
                    required
                )
            })

    result["mechanism_recovery_report"] = {

        "operations": operations,

        "blockers": blockers,

        "preserved_scenes": preserved,

        "relationship_audit": audit,

        "assigned_scenes": len(audit),

        "covered_scenes": sum(
            item["passed"]
            for item in audit
        ),

        "additional_ai_calls": 0,

        "factual_accuracy_verified": False,

        "production_approved": False
    }

    return result


# PHASE21C6_RECOVERY_CORRECTION

from stem_engine.knowledge_grounding import (
    extract_evidence
)

from stem_engine.educational_reliability import (
    DIRECT_EDUCATIONAL_PATTERN,
    sentences,
    scene_issues
)


def expand_evidence(
    package,
    scene,
    narration,
    required
):

    if within_budget(scene, narration):
        return narration

    report = extract_evidence(
        package.get("research_report", "")
    )

    claims = report.get("claims", [])

    keywords = set()

    for relation in required:

        values = [

            relation.get("subject"),

            relation.get("object"),

            *relation.get(
                "locations", {}
            ).values()
        ]

        for value in values:

            keywords.update(
                normalize(value).split()
            )

    keywords -= {
        "the", "a", "an", "of",
        "to", "from", "through",
        "in", "one", "them", "that"
    }

    used = {

        normalize(sentence)

        for other in package.get("scenes", [])

        if other["scene_number"]
        != scene["scene_number"]

        for sentence in sentences(
            other.get("narration", "")
        )
    }

    candidates = []

    for claim in claims:

        if not isinstance(claim, str):
            continue

        for sentence in sentences(
            clean_evidence(claim)
        ):

            sentence = sentence.strip(" -")

            key = normalize(sentence)

            if key in used:
                continue

            if key in normalize(narration):
                continue

            if not 6 <= len(
                sentence.split()
            ) <= 35:
                continue

            if re.search(
                r"\b(diagram|animation|click|"
                r"read more|video|if|unless|"
                r"might|could)\b",
                sentence,
                re.I
            ):
                continue

            if DIRECT_EDUCATIONAL_PATTERN.search(
                sentence
            ):
                continue

            overlap = len(

                keywords.intersection(
                    key.split()
                )
            )

            if overlap < 2:
                continue

            if not sentence.endswith(
                (".", "!", "?")
            ):
                sentence += "."

            candidates.append(
                (overlap, sentence)
            )

    candidates.sort(
        key=lambda item: (
            -item[0],
            len(item[1].split())
        )
    )

    for _, sentence in candidates:

        trial = narration + " " + sentence

        if not within_budget(scene, trial):
            continue

        if not relationship_coverage(
            trial, required
        )["passed"]:
            continue

        return trial

    return narration


def recover_direct_narration(package):

    result = deepcopy(package)

    operations = []
    blockers = []

    for index, scene in enumerate(
        result.get("scenes", [])
    ):

        if protected_scene(scene):
            continue

        if scene.get("component_type") not in {
            None, "text"
        }:
            continue

        original = scene.get("narration", "")

        parts = sentences(original)

        retained = [

            sentence

            for sentence in parts

            if not DIRECT_EDUCATIONAL_PATTERN.search(
                sentence
            )

            and not re.search(
                r"\b(?:we|you)\s+(?:have\s+)?"
                r"(?:seen|watched)\b",
                sentence,
                re.I
            )
        ]

        if len(retained) == len(parts):
            continue

        narration = " ".join(retained)

        if not within_budget(scene, narration):

            blockers.append({

                "scene_number":
                    scene["scene_number"],

                "reason":
                    "remaining_narration_too_short"
            })

            continue

        candidate = {

            "title": scene["scene_title"],

            "narration": narration,

            "display_content": deepcopy(
                scene.get("display_content", [])
            )
        }

        try:

            updated = build_updated_scene(

                result,

                scene,

                candidate,

                "text",

                "deterministic_direct_narration"
            )

            updated["narration_source"] = (
                "python_direct_narration_recovery"
            )

            result["scenes"][index] = updated

            operations.append({

                "scene_number":
                    scene["scene_number"],

                "before": original,

                "after": narration
            })

        except Exception as exc:

            blockers.append({

                "scene_number":
                    scene["scene_number"],

                "reason": str(exc)
            })

    result["total_narration_words"] = sum(

        len(scene.get("narration", "").split())

        for scene in result.get("scenes", [])
    )

    result["direct_narration_recovery_report"] = {

        "operations": operations,

        "blockers": blockers,

        "additional_ai_calls": 0
    }

    return result


# PHASE21C7_FINAL_RECOVERY

from itertools import combinations

from stem_engine.visual_assignment_quality import (
    evaluate_visual_assignments
)


def clean_spoken_evidence(narration):

    narration = re.sub(
        r"([^.!?]+):\s*-\s*",
        "",
        narration
    )

    narration = re.sub(
        r"\s+-\s+(?=[A-Z])",
        " ",
        narration
    )

    return " ".join(narration.split()).strip()


def finalize_mechanism_content(package):

    result = deepcopy(package)

    assignments = result.get(
        "visual_aware_planning", {}
    ).get("assignments", {})

    operations = []
    blockers = []

    if not any(
        item.get("relationships")
        for item in assignments.values()
    ):
        return result

    for index, scene in enumerate(result["scenes"]):

        if protected_scene(scene):
            continue

        if scene.get("component_type") not in {
            None, "text"
        }:
            continue

        original = scene["narration"]

        narration = clean_spoken_evidence(original)

        display = deepcopy(
            scene["display_content"]
        )

        required = assignments.get(
            str(scene["scene_number"]), {}
        ).get("relationships", [])

        if required:

            if not relationship_coverage(
                narration, required
            )["passed"]:

                blockers.append({
                    "scene_number": scene["scene_number"],
                    "reason": "cleaning_changed_relationship"
                })

                continue

        if scene.get("role") == "summary":

            labels = list(dict.fromkeys(

                relation["subject"]

                for assignment in assignments.values()

                for relation in assignment.get(
                    "relationships", []
                )
            ))

            evidence = list(dict.fromkeys(

                clean_spoken_evidence(
                    relation["supporting_evidence"]
                )

                for assignment in assignments.values()

                for relation in assignment.get(
                    "relationships", []
                )
            ))

            candidates = []

            for count in range(
                1, min(4, len(evidence)) + 1
            ):

                for group in combinations(
                    evidence, count
                ):

                    trial = " ".join(group)

                    if not within_budget(
                        scene, trial
                    ):
                        continue

                    normalized = normalize(trial)

                    if not all(
                        re.search(
                            r"\b"
                            + re.escape(normalize(label))
                            + r"\b",
                            normalized
                        )
                        for label in labels
                    ):
                        continue

                    candidates.append(trial)

            if not candidates:

                blockers.append({
                    "scene_number": scene["scene_number"],
                    "reason":
                        "no_complete_summary_within_budget"
                })

                continue

            narration = min(
                candidates,
                key=lambda text: abs(
                    len(text.split())
                    - scene["target_word_count"]
                )
            )

            display = labels[:4]

        if narration == original and display == scene[
            "display_content"
        ]:
            continue

        if not within_budget(scene, narration):

            blockers.append({
                "scene_number": scene["scene_number"],
                "reason": "final_narration_outside_budget"
            })

            continue

        try:

            candidate = {
                "title": scene["scene_title"],
                "narration": narration,
                "display_content": display
            }

            updated = build_updated_scene(
                result,
                scene,
                candidate,
                "text",
                "mechanism_final_recovery"
            )

            updated["narration_source"] = (
                "python_evidence_finalization"
            )

            result["scenes"][index] = updated

            operations.append({
                "scene_number": scene["scene_number"],
                "before": original,
                "after": narration
            })

        except Exception as exc:

            blockers.append({
                "scene_number": scene["scene_number"],
                "reason": str(exc)
            })

    result["total_narration_words"] = sum(
        len(scene["narration"].split())
        for scene in result["scenes"]
    )

    result["mechanism_finalization_report"] = {
        "operations": operations,
        "blockers": blockers,
        "assignment_quality":
            evaluate_visual_assignments(result),
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False
    }

    return result


# PHASE21C7_FORMATTING_FIX

def clean_spoken_evidence(narration):

    narration = re.sub(
        r"(^|(?<=[.!?]))\s*[^.!?]+:\s*-\s*",
        " ",
        narration
    )

    narration = re.sub(
        r"\s+-\s+(?=[A-Z])",
        " ",
        narration
    )

    return " ".join(narration.split()).strip()


# PHASE21C8_RELATIONSHIP_SUMMARY

_previous_finalize_mechanism = finalize_mechanism_content


def compact_relationship_sentence(relation):

    subject = str(
        relation.get("subject") or ""
    ).strip()

    action = normalize(
        relation.get("action")
    )

    verbs = {
        "flow": "flows",
        "pass": "passes",
        "move": "moves",
        "travel": "travels",
        "transfer": "transfers",
        "carry": "carries",
        "enter": "enters",
        "leave": "leaves",
        "exit": "exits",
        "transport": "transports"
    }

    if not subject or action not in verbs:
        return None

    # Avoid uncertain grammatical agreement.
    if subject.lower().endswith("s"):
        return None

    parts = [subject, verbs[action]]

    if relation.get("object"):
        parts.append(
            str(relation["object"])
        )

    locations = relation.get("locations", {})

    for key in ("from", "through", "to", "into", "in"):

        value = locations.get(key)

        if value:

            value = str(value).strip()

            if not value.lower().startswith(
                ("the ", "a ", "an ")
            ):
                value = "the " + value

            parts.extend([key, value])

    if not locations and not relation.get("object"):
        return None

    sentence = " ".join(parts)

    return (
        sentence[0].upper()
        + sentence[1:]
        + "."
    )


def recover_compact_mechanism_summary(package):

    result = deepcopy(package)

    assignments = result.get(
        "visual_aware_planning", {}
    ).get("assignments", {})

    relations = []

    for assignment in assignments.values():

        for relation in assignment.get(
            "relationships", []
        ):

            if signature(relation) not in {
                signature(item)
                for item in relations
            }:
                relations.append(relation)

    if not relations:
        return result

    for index, scene in enumerate(result["scenes"]):

        if scene.get("role") != "summary":
            continue

        if protected_scene(scene):
            continue

        if scene.get("component_type") not in {
            None, "text"
        }:
            continue

        parts = [
            compact_relationship_sentence(item)
            for item in relations
        ]

        if any(item is None for item in parts):
            continue

        narration = " ".join(parts)

        if not within_budget(scene, narration):
            continue

        coverage = relationship_coverage(
            narration, relations
        )

        if not coverage["passed"]:
            continue

        labels = list(dict.fromkeys(
            item["subject"]
            for item in relations
        ))

        if len(labels) < 2:
            continue

        candidate = {
            "title": scene["scene_title"],
            "narration": narration,
            "display_content": labels[:4]
        }

        try:

            updated = build_updated_scene(
                result,
                scene,
                candidate,
                "text",
                "compact_mechanism_summary"
            )

            updated["narration_source"] = (
                "python_relationship_summary"
            )

            trial = deepcopy(result)

            trial["scenes"][index] = updated

            audit = evaluate_visual_assignments(
                trial
            )

            if audit["error_count"] != 0:
                continue

            result = trial

            result["compact_summary_report"] = {
                "status": "recovered",
                "scene_number": scene["scene_number"],
                "before": scene["narration"],
                "after": narration,
                "relationship_coverage": coverage,
                "additional_ai_calls": 0,
                "factual_accuracy_verified": False
            }

        except Exception as exc:

            result["compact_summary_report"] = {
                "status": "rejected",
                "reason": str(exc)
            }

    result["total_narration_words"] = sum(
        len(scene["narration"].split())
        for scene in result["scenes"]
    )

    return result


def finalize_mechanism_content(package):

    result = _previous_finalize_mechanism(
        package
    )

    audit = evaluate_visual_assignments(result)

    if audit["error_count"]:

        result = recover_compact_mechanism_summary(
            result
        )

    return result
