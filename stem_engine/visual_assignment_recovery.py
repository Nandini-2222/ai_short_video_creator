
import re

from copy import deepcopy

from .automatic_content_recovery import (
    protected_scene,
    build_updated_scene
)

from .visual_assignment_quality import (
    evaluate_visual_assignments
)

from .generalized_visual_compiler import (
    assignment_coverage,
    normalize
)


def unique_display(items):

    result = []
    seen = set()

    for item in items:

        if not isinstance(item, str):
            continue

        key = normalize(item)

        if key and key not in seen:

            seen.add(key)
            result.append(item)

    return result


def evidence_sentences(evidence):

    result = []

    for claim in evidence:

        claim = re.sub(
            r"\[\d+(?:,\s*\d+)*\]",
            "",
            claim
        ).replace("**", "")

        for sentence in re.split(
            r"(?<=[.!?])\s+",
            claim
        ):

            sentence = sentence.strip(" -")

            if not 6 <= len(sentence.split()) <= 35:
                continue

            if re.search(
                r"^(?:click|read more|"
                r"here.s|let.s|learn more)",
                sentence,
                re.I
            ):
                continue

            if not sentence.endswith(
                (".", "!", "?")
            ):
                sentence += "."

            result.append(sentence)

    return list(dict.fromkeys(result))


def word_budget(scene, narration):

    target = scene.get(
        "target_word_count"
    )

    if not isinstance(target, (int, float)):

        target = len(
            scene.get("narration", "").split()
        )

    count = len(narration.split())

    return (
        max(6, int(target * 0.60))
        <= count
        <= max(12, int(target * 1.50))
    )


def recover_assigned_narration(scene, assignment):

    original = scene.get("narration", "")

    coverage = assignment_coverage(
        scene, assignment
    )

    if not coverage["missing"]:
        return original

    evidence = evidence_sentences(
        assignment.get(
            "supporting_evidence", []
        )
    )

    required = assignment.get("labels", [])

    selected = []

    for label in required:

        matches = [
            sentence for sentence in evidence
            if re.search(
                r"\b" + re.escape(
                    normalize(label)
                ) + r"\b",
                normalize(sentence)
            )
        ]

        if not matches:
            return None

        matches.sort(
            key=lambda sentence:
                abs(len(sentence.split()) - 15)
        )

        if matches[0] not in selected:
            selected.append(matches[0])

    candidate = " ".join(selected)

    if not word_budget(scene, candidate):
        return None

    if assignment_coverage(
        {"narration": candidate},
        assignment
    )["missing"]:
        return None

    return candidate


def recover_summary(scene, labels):

    labels = list(dict.fromkeys(labels))

    if len(labels) < 2:
        return None

    joined = (
        ", ".join(labels[:-1])
        + " and "
        + labels[-1]
    )

    candidates = [

        "The main concepts covered are "
        + joined + ".",

        "To recap, the main concepts covered "
        "in this explanation are "
        + joined + ".",

        "Remember the key concepts from "
        "this explanation: "
        + joined
        + ". These are the main ideas "
        "covered in this lesson."
    ]

    for candidate in candidates:

        if not word_budget(scene, candidate):
            continue

        if not assignment_coverage(
            {"narration": candidate},
            {"labels": labels}
        )["missing"]:

            return candidate

    return None


def recover_visual_assignments(package):

    result = deepcopy(package)

    before = evaluate_visual_assignments(
        result
    )

    assignments = result.get(
        "visual_aware_planning", {}
    ).get("assignments", {})

    operations = []
    blockers = []

    for index, scene in enumerate(
        result.get("scenes", [])
    ):

        number = scene["scene_number"]

        if protected_scene(scene):
            continue

        if scene.get("visual_strategy") != "text":
            continue

        narration = scene.get("narration", "")

        display = unique_display(
            scene.get("display_content", [])
        )

        assignment = assignments.get(
            str(number)
        )

        if assignment:

            recovered = recover_assigned_narration(
                scene, assignment
            )

            if recovered is None:

                blockers.append({
                    "scene_number": number,
                    "reason":
                        "Insufficient evidence for "
                        "safe assigned-concept recovery"
                })

            elif recovered != narration:

                narration = recovered

                display = assignment["labels"]

        if scene.get("role") == "summary":

            required = before[
                "summary_coverage"
            ]["required"]

            missing = before[
                "summary_coverage"
            ]["missing"]

            if missing:

                recovered = recover_summary(
                    scene, required
                )

                if recovered:

                    narration = recovered

                    display = (
                        required
                        if len(required) <= 4
                        else required[:2] + required[-2:]
                    )

                else:

                    blockers.append({
                        "scene_number": number,
                        "reason":
                            "Summary recovery exceeds "
                            "available word budget"
                    })

        if (
            narration == scene.get("narration")
            and display == scene.get("display_content")
        ):
            continue

        candidate = {
            "title": scene["scene_title"],
            "narration": narration,
            "display_content": display
        }

        try:

            updated = build_updated_scene(
                result,
                scene,
                candidate,
                "text",
                "visual_assignment_recovery"
            )

            route = updated.get(
                "scientific_route"
            )

            if isinstance(route, dict):

                route["scene_title"] = (
                    updated["scene_title"]
                )

            result["scenes"][index] = updated

            operations.append({
                "scene_number": number,
                "narration_changed":
                    narration != scene.get("narration"),
                "display_changed":
                    display != scene.get("display_content")
            })

        except Exception as error:

            blockers.append({
                "scene_number": number,
                "reason": str(error)
            })

    result["total_narration_words"] = sum(
        len(scene.get("narration", "").split())
        for scene in result["scenes"]
    )

    after = evaluate_visual_assignments(
        result
    )

    result["visual_assignment_recovery_report"] = {
        "before": before,
        "after": after,
        "operations": operations,
        "blockers": blockers,
        "additional_ai_calls": 0,
        "semantic_accuracy_verified": False,
        "factual_accuracy_verified": False,
        "production_approved": False
    }

    return result



# PHASE21A12_EVIDENCE_FALLBACK

from .knowledge_grounding import extract_evidence

from .visual_knowledge_extractor import language_model


def recover_display_labels(scene, display):

    display = unique_display(display)

    if len(display) >= 2:
        return display[:4]

    narration = scene.get("narration", "")

    model = language_model()

    document = model(narration)

    candidates = []

    for chunk in document.noun_chunks:

        tokens = list(chunk)

        while tokens and tokens[0].pos_ in {
            "DET", "PRON"
        }:
            tokens.pop(0)

        if not tokens:
            continue

        if any(
            token.pos_ == "PRON"
            for token in tokens
        ):
            continue

        label = " ".join(
            token.text for token in tokens
        ).strip()

        if not 2 <= len(label.split()) <= 5:
            continue

        if not 5 <= len(label) <= 60:
            continue

        if normalize(label) in {
            normalize(item)
            for item in display
        }:
            continue

        if normalize(label) in {
            "final stage",
            "several stages",
            "main process",
            "this process"
        }:
            continue

        candidates.append(label)

    candidates = list(
        dict.fromkeys(candidates)
    )

    for label in candidates:

        display.append(label)

        if len(display) >= 2:
            break

    return unique_display(display)[:4]


def collect_recovery_evidence(package, assignment):

    collected = []

    for item in assignment.get(
        "supporting_evidence", []
    ):

        if isinstance(item, str):
            collected.append(item)

        elif isinstance(item, dict):

            for key in (
                "evidence",
                "supporting_claim",
                "description"
            ):

                if isinstance(item.get(key), str):
                    collected.append(item[key])

    evidence = extract_evidence(
        package.get("research_report")
    )

    collected.extend(
        evidence.get("claims", [])
    )

    return list(dict.fromkeys(
        item for item in collected
        if isinstance(item, str)
    ))


def recover_from_full_evidence(
    package, scene, assignment
):

    labels = assignment.get("labels", [])

    claims = collect_recovery_evidence(
        package, assignment
    )

    selected = []

    for label in labels:

        pattern = (
            r"^\s*" + re.escape(label)
            + r"\s*:\s*(.+)$"
        )

        matches = []

        for claim in claims:

            match = re.match(
                pattern,
                claim,
                re.I
            )

            if not match:
                continue

            explanation = match.group(1).strip()

            if not 6 <= len(
                explanation.split()
            ) <= 30:
                continue

            explanation = (
                explanation[0].lower()
                + explanation[1:]
            )

            sentence = (
                "In the " + label.lower()
                + " step, " + explanation
            )

            if not sentence.endswith("."):
                sentence += "."

            matches.append(sentence)

        if not matches:
            return None

        selected.append(matches[0])

    candidate = " ".join(selected)

    if not word_budget(scene, candidate):
        return None

    if assignment_coverage(
        {"narration": candidate},
        assignment
    )["missing"]:
        return None

    return candidate


_p21a12_recovery = recover_visual_assignments


def recover_visual_assignments(package):

    result = _p21a12_recovery(package)

    report = result[
        "visual_assignment_recovery_report"
    ]

    assignments = result.get(
        "visual_aware_planning", {}
    ).get("assignments", {})

    for index, scene in enumerate(
        result["scenes"]
    ):

        if protected_scene(scene):
            continue

        if scene.get("visual_strategy") != "text":
            continue

        number = scene["scene_number"]

        narration = scene.get("narration", "")

        original_display = scene.get(
            "display_content", []
        )

        display = unique_display(
            original_display
        )

        assignment = assignments.get(
            str(number)
        )

        if assignment and assignment_coverage(
            scene, assignment
        )["missing"]:

            recovered = recover_from_full_evidence(
                result, scene, assignment
            )

            if recovered:

                narration = recovered

                display = unique_display(
                    assignment["labels"]
                )

        temporary = deepcopy(scene)

        temporary["narration"] = narration

        display = recover_display_labels(
            temporary, display
        )

        if len(display) < 2:
            continue

        if (
            narration == scene.get("narration")
            and display == original_display
        ):
            continue

        candidate = {
            "title": scene["scene_title"],
            "narration": narration,
            "display_content": display
        }

        try:

            updated = build_updated_scene(
                result,
                scene,
                candidate,
                "text",
                "full_evidence_assignment_recovery"
            )

            result["scenes"][index] = updated

            report["operations"].append({
                "scene_number": number,
                "method":
                    "full_evidence_and_display_recovery",
                "narration_changed":
                    narration != scene.get("narration"),
                "display_changed":
                    display != original_display
            })

        except Exception as error:

            report["blockers"].append({
                "scene_number": number,
                "reason": str(error)
            })

    result["total_narration_words"] = sum(
        len(scene.get("narration", "").split())
        for scene in result["scenes"]
    )

    report["after"] = evaluate_visual_assignments(
        result
    )

    report["remaining_error_count"] = (
        report["after"]["error_count"]
    )

    report["factual_accuracy_verified"] = False

    report["production_approved"] = False

    return result
