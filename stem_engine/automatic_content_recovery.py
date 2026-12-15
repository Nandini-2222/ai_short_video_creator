
from copy import deepcopy

from .educational_reliability import (
    scientific_protected,
    display_problems,
    summary_coverage,
    scene_issues,
    package_issues,
)

from .narration_visual_compiler import (
    compile_narrated_process,
    recover_complete_display,
)

from .adaptive_scene_generator import (
    validate_generated_content,
    build_adaptive_instruction,
)

from .educational_narration_engine import (
    build_narration_segment,
    validate_narration_segments,
)

from .learning_objective_coverage import (
    evaluate_objective_coverage,
)

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
)

from .universal_batch import validate_visual_labels


def protected_scene(scene):

    if scientific_protected(scene):
        return True

    route = scene.get("scientific_route") or {}

    if route.get("selected_dimension") == "3d":
        return True

    if scene.get("voice_status") not in (None, "pending"):
        return True

    if scene.get("render_status") not in (None, "pending"):
        return True

    for key in (
        "audio_path",
        "video_path",
        "duration_seconds",
        "rendered_duration_seconds",
        "segment_timings",
    ):

        if scene.get(key) is not None and scene.get(key) != []:
            return True

    config = (
        scene.get("animation_instruction") or {}
    ).get("config") or {}

    if config.get("segment_timings"):
        return True

    segments = scene.get("narration_segments") or []

    if len(segments) != 1:
        return True

    segment = segments[0]

    if not isinstance(segment, dict):
        return True

    reference = segment.get("visual_reference") or {}

    if reference.get("type") != "whole_scene":
        return True

    for key in (
        "audio_path",
        "duration_seconds",
        "start_time_seconds",
        "end_time_seconds",
    ):

        if segment.get(key) is not None:
            return True

    return False


def scene_content(scene):

    content = {
        "title": scene["scene_title"],
        "narration": scene["narration"],
        "display_content": deepcopy(
            scene["display_content"]
        ),
    }

    component = scene.get("visual_strategy", "text")

    if component in ("process", "network"):

        structured = scene.get(
            "checkpoint_component_content"
        )

        if isinstance(structured, dict):

            content["component_content"] = deepcopy(
                structured
            )

    return content


def build_updated_scene(
    package,
    scene,
    candidate,
    component,
    method,
    visual_source=None,
):

    if protected_scene(scene):
        raise ValueError("Protected scene.")

    validate_generated_content(
        candidate,
        component,
        scene,
        package["topic"],
    )

    if component in ("process", "network"):

        if not validate_visual_labels(
            candidate, component
        ):
            raise ValueError("Visual labels invalid.")

    instruction = build_adaptive_instruction(
        package,
        scene,
        candidate,
        component,
        visual_source=visual_source,
    )

    result = deepcopy(scene)

    result["scene_title"] = candidate["title"]

    result["narration"] = candidate["narration"]

    result["display_content"] = deepcopy(
        candidate["display_content"]
    )

    result["animation_instruction"] = instruction

    result["render_type"] = instruction["render_type"]

    result["visual_strategy"] = component

    result["visual_dimension"] = instruction["dimension"]

    result["component_type"] = (
        component if component != "text" else None
    )

    result["visual_structure_source"] = visual_source

    result["visual_selection_method"] = method

    result["content_recovery_method"] = method

    result["instruction_validated"] = True

    result["content_status"] = "ready"

    result["visual_selection_status"] = "ready"

    selection = deepcopy(
        result.get("visual_selection") or {}
    )

    selection.update({
        "selected_component": component,
        "selection_method": method,
    })

    result["visual_selection"] = selection

    if component in ("process", "network"):

        result["checkpoint_component_content"] = deepcopy(
            candidate["component_content"]
        )

    else:

        result.pop(
            "checkpoint_component_content",
            None
        )

    # Rebuild segments only when narration changes.
    # Visual-only recovery preserves the original segments.

    if result["narration"] != scene["narration"]:

        original = scene["narration_segments"][0]

        result["narration_segments"] = [
            build_narration_segment(
                segment_number=1,
                label=original["label"],
                narration=result["narration"],
                visual_reference=deepcopy(
                    original["visual_reference"]
                ),
            )
        ]

        result["narration_source"] = (
            "python_deterministic_summary_recovery"
        )

    result["narration_word_count"] = len(
        result["narration"].split()
    )

    validate_narration_segments(result)

    result["learning_objective_coverage"] = (
        evaluate_objective_coverage(
            result,
            result["narration"],
        )
    )

    result["learning_objective_alignment_verified"] = False

    errors = [
        issue for issue in scene_issues(result, result)
        if issue.get("severity") == "error"
    ]

    if errors:
        raise ValueError(str(errors))

    return result


def recover_summary(package, scene, labels):

    if protected_scene(scene):
        return None

    if scene.get("visual_strategy") != "text":
        return None

    if len(labels) < 2:
        return None

    joined = ", ".join(labels[:-1]) + ", and " + labels[-1]

    target = scene["target_word_count"]

    minimum = max(5, int(target * .6))

    maximum = max(minimum, int(target * 1.5))

    alternatives = [
        "This explanation covered " + joined + ".",

        "The main concepts covered in this explanation "
        "are " + joined + ".",

        "This explanation covered " + joined + ". "
        "Each concept contributes to understanding "
        "the overall topic.",
    ]

    # Prefer a complete set of concise labels when the
    # existing display schema permits it.

    all_labels = [
        label[0].upper() + label[1:]
        for label in labels
    ]

    displays = [
        all_labels,
        all_labels[:4],
        [all_labels[0], all_labels[-1]],
    ]

    for narration in alternatives:

        if not minimum <= len(narration.split()) <= maximum:
            continue

        for display in displays:

            candidate = {
                "title": scene["scene_title"],
                "narration": narration,
                "display_content": display,
            }

            try:

                result = build_updated_scene(
                    package,
                    scene,
                    candidate,
                    "text",
                    "deterministic_summary_recovery",
                )

                trial = deepcopy(package)

                for index, item in enumerate(trial["scenes"]):

                    if item["scene_number"] == scene["scene_number"]:
                        trial["scenes"][index] = result
                        break

                if not summary_coverage(trial)["requires_review"]:
                    return result

            except (ValueError, TypeError):
                continue

            except Exception as error:

                # Schema rejection is an expected candidate
                # failure; unexpected errors must remain visible.

                from jsonschema.exceptions import ValidationError

                if isinstance(error, ValidationError):
                    continue

                raise

    return None


def recover_automatic_content(package):

    validate_adaptive_scene_package(package)

    if package.get("status") != "adaptive_instructions_ready":

        raise ValueError(
            "Recovery requires pre-voice adaptive content."
        )

    result = deepcopy(package)

    operations = []

    blockers = []

    protected = []

    for index, scene in enumerate(result["scenes"]):

        number = scene["scene_number"]

        if protected_scene(scene):

            protected.append(number)

            continue

        component = scene.get("visual_strategy", "text")

        # Existing scientific, network and process
        # instructions are not replaced.

        if component != "text":
            continue

        candidate = scene_content(scene)

        try:

            method = None

            visual_source = None

            if display_problems(candidate):

                recovered = recover_complete_display(
                    candidate
                )

                if recovered is not None:

                    candidate = recovered

                    method = "deterministic_display_recovery"

            compiled = compile_narrated_process(
                scene,
                candidate,
            )

            if compiled is not None:

                candidate = compiled

                component = "process"

                method = "deterministic_narration_compiler"

                visual_source = (
                    "python_deterministic_narration_structure"
                )

            if method is None:
                continue

            updated = build_updated_scene(
                result,
                scene,
                candidate,
                component,
                method,
                visual_source,
            )

            result["scenes"][index] = updated

            operations.append({
                "scene_number": number,
                "method": method,
                "component": component,
                "narration_preserved": (
                    scene["narration"] == updated["narration"]
                ),
            })

        except Exception as error:

            blockers.append({
                "scene_number": number,
                "reason": repr(error),
            })

    coverage_before = summary_coverage(result)

    if coverage_before["requires_review"]:

        summaries = [
            (index, scene)
            for index, scene in enumerate(result["scenes"])
            if scene.get("role") == "summary"
            and not protected_scene(scene)
        ]

        # Do not invent a distribution of concepts
        # across multiple independent summaries.

        if len(summaries) == 1:

            index, scene = summaries[0]

            try:

                updated = recover_summary(
                    result,
                    scene,
                    coverage_before["required"],
                )

                if updated is None:
                    raise ValueError(
                        "No valid summary candidate."
                    )

                result["scenes"][index] = updated

                operations.append({
                    "scene_number": scene["scene_number"],
                    "method": "deterministic_summary_recovery",
                    "component": "text",
                    "narration_preserved": False,
                })

            except Exception as error:

                blockers.append({
                    "scene_number": scene["scene_number"],
                    "reason": repr(error),
                })

        else:

            blockers.append({
                "reason":
                    "Summary distribution requires review."
            })

    result["total_narration_words"] = sum(
        len(scene["narration"].split())
        for scene in result["scenes"]
    )

    result["visual_components_used"] = sorted({
        scene["visual_strategy"]
        for scene in result["scenes"]
    })

    result["learning_objective_coverage_report"] = {
        "method": "deterministic_lexical_coverage",
        "scenes_requiring_review": [
            scene["scene_number"]
            for scene in result["scenes"]
            if scene.get(
                "learning_objective_coverage", {}
            ).get("coverage_passed") is False
        ],
        "semantic_alignment_verified": False,
        "factual_accuracy_verified": False,
    }

    coverage_after = summary_coverage(result)

    remaining_issues = package_issues(result)

    result["automatic_recovery_report"] = {
        "operations": operations,
        "protected_scenes": protected,
        "blockers": blockers,
        "summary_before": coverage_before,
        "summary_after": coverage_after,
        "remaining_reliability_issues": remaining_issues,
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False,
        "production_approved": False,
    }

    validate_adaptive_scene_package(result)

    return result


# PHASE21C6_MECHANISM_INTEGRATION

_previous_automatic_content_recovery = (
    recover_automatic_content
)


def recover_automatic_content(package):

    from stem_engine.mechanism_script_recovery import (
        recover_mechanism_scripts,
        recover_direct_narration
    )

    result = _previous_automatic_content_recovery(
        package
    )

    assignments = result.get(
        "visual_aware_planning", {}
    ).get("assignments", {})

    has_mechanisms = any(

        item.get("relationships")

        for item in assignments.values()
    )

    if has_mechanisms:

        result = recover_mechanism_scripts(
            result
        )

        result = recover_direct_narration(
            result
        )

        result["mechanism_recovery_integrated"] = True

    return result




# QUALITY_PRESERVING_RECOVERY_A19

_previous_quality_guard_recovery_a19 = recover_automatic_content


def recover_automatic_content(package):

    from copy import deepcopy
    from stem_engine.adaptive_pipeline import (
        evaluate_content_quality
    )

    original = deepcopy(package)

    before = evaluate_content_quality(
        deepcopy(original)
    )

    candidate = _previous_quality_guard_recovery_a19(
        deepcopy(original)
    )

    after = evaluate_content_quality(candidate)

    if (
        after["error_count"] > before["error_count"]
        or (
            before["quality_passed"]
            and not after["quality_passed"]
        )
    ):

        report = deepcopy(
            candidate["automatic_recovery_report"]
        )

        report["operations"] = []
        report["recovery_rejected"] = True
        report["rejection_reason"] = "quality_regression"
        report["before_errors"] = before["error_count"]
        report["candidate_errors"] = after["error_count"]

        report["summary_after"] = deepcopy(
            report["summary_before"]
        )

        original["automatic_recovery_report"] = report
        original["content_quality_report"] = before

        print(
            "[RECOVERY_GUARD] Rejected:",
            before["error_count"],
            "->",
            after["error_count"]
        )

        return original

    candidate["content_quality_report"] = after

    return candidate

