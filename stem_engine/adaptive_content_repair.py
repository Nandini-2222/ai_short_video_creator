import json

from copy import deepcopy

from .grounded_content_recovery import (
    recover_grounded_content,
)

from .adaptive_content_quality import (
    evaluate_content_quality,
    calculate_narration_similarity,
)

from .adaptive_scene_generator import (
    generate_local,
    MODEL,
    parse_educational_response,
    build_scene_response_schema,
    validate_generated_content,
    ensure_unique_scene_title,
    build_adaptive_instruction,
    build_narration_segment,
    validate_narration_segments,
)

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
    build_adaptive_voice_input,
)


def repair_adaptive_content(
    package,
    additional_scenes=None,
    repair_guidance=None,
    max_attempts=2,
):

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Content must be ready before repair.")

    result = deepcopy(package)

    initial_report = evaluate_content_quality(result)

    repair_numbers = sorted(
        set(initial_report["repair_scenes"])
        | set(additional_scenes or [])
    )

    repair_guidance = repair_guidance or {}

    repair_log = []
    total_calls = 0

    for number in repair_numbers:

        if not 1 <= number <= len(result["scenes"]):
            raise ValueError(f"Invalid scene number: {number}")

        index = number - 1
        scene = result["scenes"][index]

        other_scenes = [
            {
                "number": other["scene_number"],
                "role": other["role"],
                "title": other["scene_title"],
                "narration": other["narration"],
            }
            for other in result["scenes"]
            if other["scene_number"] != number
        ]

        target = scene["target_word_count"]
        minimum = max(5, int(target * 0.6))
        maximum = max(minimum, int(target * 1.5))

        context = {
            "topic": result["topic"],
            "subject": result["subject"],
            "level": result["level"],
            "role": scene["role"],
            "purpose": scene["purpose"],
            "learning_objectives": scene["learning_objectives"],
            "scientific_context": scene.get(
                "scientific_context", {}
            ),
            "research_evidence": __import__("stem_engine.knowledge_grounding", fromlist=["prompt_context"]).prompt_context(result.get("research_report")),
            "original_narration": scene["narration"],
            "other_scenes": other_scenes,
            "repair_guidance": repair_guidance.get(
                number, ""
            ),
        }

        # PHASE15C_TARGETED_RECOVERY

        from .educational_reliability import (
            scene_issues,
            scientific_protected,
            assigned_stages
        )

        from .structured_stage_generator import (
            generate_structured_stage_content
        )

        from .knowledge_grounding import clean_display

        from .narration_visual_compiler import (
            recover_complete_display
        )

        reliability_issues = scene_issues(scene, scene)

        relevant_issues = [
            issue for issue in initial_report["issues"]
            if issue.get("affected_scene") == number
        ]

        context["detected_errors"] = [
            issue.get("message", str(issue))
            for issue in relevant_issues
        ]

        context["required_stages"] = assigned_stages(scene)

        prompt = f"""
Rewrite one scene of an educational STEM video.

Context:
{json.dumps(context, ensure_ascii=False)}

Requirements:
1. Teach only the assigned educational purpose.
2. Do not copy narration from other scenes.
3. Use a meaningful, unique title.
4. Introduce a distinct educational point.
5. Preserve scientific facts and example values.
6. Follow the provided repair guidance.
7. Use simple, natural spoken English.
8. Narration must contain {minimum} to {maximum} words.
9. Target approximately {target} words.
10. Provide two to four short display statements.
11. Do not invent scientific measurements.
12. Return only the required JSON object.
13. Start with a factual statement, not a learning objective or teaching command.
14. For a summary, synthesize the main result and a limitation rather than copying an earlier scene.
15. For a worked example, explain a concrete input, operation and result where supported by known facts.
16. Do not merely paraphrase the original duplicate; choose a different factual focus.
17. Write complete factual sentences with distinct information.
18. Correct every detected error in the context.
19. Explain every required stage using its exact name.
20. Never narrate teaching instructions or describe a teacher.
21. Display lines must be complete phrases, without trailing commas.
22. Do not repeat an earlier scene's explanation.
""".strip()

        schema = build_scene_response_schema("text")

        last_error = None
        calls_for_scene = 0

        grounded = recover_grounded_content(
            scene,
            other_narrations=[
                other["narration"]
                for other in other_scenes
            ],
        )

        attempts = list(range(1, max_attempts + 1))

        deterministic_candidate = None
        deterministic_component = "text"

        if not scientific_protected(scene):

            local_content = {
                "title": scene["scene_title"],
                "narration": scene["narration"],
                "display_content": deepcopy(
                    scene["display_content"]
                )
            }

            existing_component = scene.get(
                "visual_strategy", "text"
            )

            existing_structure = scene.get(
                "checkpoint_component_content"
            )

            if (
                existing_component in ("process", "network")
                and isinstance(existing_structure, dict)
            ):
                local_content["component_content"] = deepcopy(
                    existing_structure
                )
                deterministic_component = existing_component

            local_content = clean_display(local_content)

            if deterministic_component == "text":

                recovered = recover_complete_display(
                    local_content
                )

                if recovered is not None:
                    local_content = recovered

            try:

                validate_generated_content(
                    local_content,
                    deterministic_component,
                    scene,
                    result["topic"]
                )

                if deterministic_component != "text":

                    from .universal_batch import (
                        validate_visual_labels
                    )

                    if not validate_visual_labels(
                        local_content,
                        deterministic_component
                    ):
                        raise ValueError(
                            "Existing diagram is misaligned."
                        )

                deterministic_candidate = local_content

            except Exception:

                deterministic_candidate = None

        if grounded["accepted"]:
            attempts.insert(0, 0)

        if assigned_stages(scene):
            attempts.insert(0, -1)

        if deterministic_candidate is not None:
            attempts.insert(0, -2)

        for attempt in attempts:

            print(
                f"[CONTENT REPAIR] Scene {number} "
                f"| Attempt {attempt}/{max_attempts}"
            )

            try:

                candidate_component = "text"
                candidate_source = None

                if attempt == -2:

                    content = deepcopy(
                        deterministic_candidate
                    )

                    candidate_component = (
                        deterministic_component
                    )

                    candidate_source = scene.get(
                        "visual_structure_source"
                    )

                    repair_method = (
                        "deterministic_display_recovery"
                    )

                elif attempt == -1:

                    structured = (
                        generate_structured_stage_content(
                            result, scene
                        )
                    )

                    used = structured.get(
                        "additional_ai_calls", 0
                    )

                    total_calls += used
                    calls_for_scene += used

                    if structured.get("status") != (
                        "structured_stage_ready"
                    ):
                        raise ValueError(
                            structured.get(
                                "reason",
                                "Structured stage recovery rejected."
                            )
                        )

                    content = deepcopy(
                        structured["content"]
                    )

                    candidate_component = "process"

                    candidate_source = (
                        "python_research_stage_structure"
                    )

                    repair_method = (
                        "research_structured_stage_recovery"
                    )

                elif attempt == 0:
                    content = deepcopy(grounded["content"])
                    repair_method = "deterministic_profile_recovery"
                    print("[CONTENT REPAIR] Using grounded recovery.")
                else:
                    repair_method = "qwen_content_repair"
                    total_calls += 1
                    calls_for_scene += 1

                    raw = generate_local(
                        prompt=prompt,
                        model=MODEL,
                        temperature=0.2,
                        num_predict=600,
                        num_ctx=4096,
                        timeout=300 if scientific_protected(scene) else 90,
                        retries=1,
                        response_format=schema,
                    )

                    content = parse_educational_response(raw)
                    from .adaptive_scene_generator import correct_narration_length, strip_teaching_preface
                    if not (scene.get("scientific_context") or {}).get("supported"):
                        cleaned = strip_teaching_preface(content["narration"].strip())
                        if minimum <= len(cleaned.split()) <= maximum:
                            content["narration"] = cleaned
                    if not minimum <= len(content["narration"].split()) <= maximum:
                        total_calls += 1
                        calls_for_scene += 1
                        content, used = correct_narration_length(content, scene)
                        total_calls += used - 1
                        calls_for_scene += used - 1
                if not scientific_protected(scene):

                    content = clean_display(content)

                validate_generated_content(
                    content,
                    candidate_component,
                    scene,
                    result["topic"],
                )

                used_titles = {
                    other["title"].strip().casefold()
                    for other in other_scenes
                }

                content, title_corrected = ensure_unique_scene_title(
                    content,
                    scene,
                    list(used_titles),
                )

                if title_corrected:
                    print(
                        "[CONTENT REPAIR] "
                        "Duplicate title corrected by Python."
                    )

                if not scientific_protected(scene):

                    content = clean_display(content)

                validate_generated_content(
                    content,
                    candidate_component,
                    scene,
                    result["topic"],
                )

                similarities = [
                    calculate_narration_similarity(
                        content["narration"],
                        other["narration"],
                    )
                    for other in other_scenes
                ]

                highest_similarity = max(
                    similarities,
                    default=0.0,
                )

                from .adaptive_content_quality import normalize_narration
                if any(normalize_narration(content["narration"]) == normalize_narration(other["narration"]) for other in other_scenes) or (scene["role"] != "summary" and highest_similarity >= 0.80):
                    raise ValueError(
                        "Narration remains too similar "
                        "to another scene."
                    )

                # PHASE14D_UPGRADE

                from .knowledge_grounding import clean_display
                from .narration_visual_compiler import (
                    compile_narrated_process,
                )
                from .automatic_composite_planner import (
                    check_protection,
                )

                content = clean_display(content)

                repaired_component = candidate_component
                visual_source = candidate_source

                if (
                    repaired_component == "text"
                    and not check_protection(scene)
                ):

                    compiled = compile_narrated_process(
                        scene,
                        content,
                    )

                    if compiled is not None:

                        validate_generated_content(
                            compiled,
                            "process",
                            scene,
                            result["topic"],
                        )

                        content = compiled
                        repaired_component = "process"

                        visual_source = (
                            "python_deterministic_narration_structure"
                        )

                validate_generated_content(
                    content,
                    repaired_component,
                    scene,
                    result["topic"],
                )

                instruction = build_adaptive_instruction(
                    result,
                    scene,
                    content,
                    repaired_component,
                    visual_source=visual_source,
                )

                updated = deepcopy(scene)

                narration = content["narration"].strip()

                updated.update({
                    "scene_title": content["title"],
                    "narration": narration,
                    "narration_word_count": len(
                        narration.split()
                    ),
                    "display_content": content["display_content"],
                    "component_type": (
                        repaired_component
                        if repaired_component != "text"
                        else None
                    ),
                    "visual_strategy": repaired_component,
                    "checkpoint_component_content": (
                        deepcopy(content.get("component_content"))
                        if repaired_component != "text"
                        else None
                    ),
                    "visual_structure_source": visual_source,
                    "visual_selection": {
                        "selected_component": repaired_component,
                        "selection_method": (
                            "research_structured_stage"
                            if visual_source == "python_research_stage_structure"
                            else (
                                "deterministic_narration_compiler"
                                if visual_source == "python_deterministic_narration_structure"
                                else "targeted_content_repair"
                            )
                        ),
                        "additional_ai_calls": 0,
                    },
                    "visual_selection_status": "ready",
                    "visual_dimension": "2d",
                    "render_type": instruction["render_type"],
                    "animation_instruction": instruction,
                    "instruction_validated": True,
                    "content_status": "ready",
                    "content_repaired": True,
                    "repair_method": repair_method,
                    "repair_title_corrected": title_corrected,
                    "repair_ai_calls": calls_for_scene,
                    "additional_ai_calls": (
                        scene.get("additional_ai_calls", 0)
                        + calls_for_scene
                    ),
                })

                updated["narration_segments"] = [
                    build_narration_segment(
                        segment_number=1,
                        label=content["title"],
                        narration=narration,
                        visual_reference={
                            "type": "whole_scene",
                        },
                    )
                ]

                validate_narration_segments(updated)

                from .learning_objective_coverage import (
                    evaluate_objective_coverage
                )

                updated["learning_objective_coverage"] = (
                    evaluate_objective_coverage(
                        scene, narration
                    )
                )

                updated["learning_objective_alignment_verified"] = False

                # Reject candidates that retain reliability errors.

                remaining = scene_issues(updated, updated)

                if remaining:
                    raise ValueError(
                        "Repair retains reliability errors: "
                        + str(remaining)
                    )

                # Prevent repeated sentences across scenes.

                from .educational_reliability import package_issues

                trial = deepcopy(result)
                trial["scenes"][index] = updated

                if any(
                    issue["type"] == "cross_scene_repetition"
                    and (
                        issue.get("affected_scene") == number
                        or issue.get("reference_scene") == number
                    )
                    for issue in package_issues(trial)
                ):
                    raise ValueError(
                        "Repair retains cross-scene repetition."
                    )


                # PHASE21C2_UNIFIED_REPAIR_VALIDATION

                trial_quality = evaluate_content_quality(trial)

                unresolved = [
                    issue
                    for issue in trial_quality.get("issues", [])
                    if issue.get("severity") == "error"
                    and issue.get("affected_scene") == number
                ]

                if unresolved:

                    raise ValueError(
                        "Unified validation rejected repair: "
                        + " | ".join(
                            issue.get("type", "unknown")
                            + ": "
                            + issue.get("message", "")
                            for issue in unresolved
                        )
                    )

                current_quality = evaluate_content_quality(result)

                def error_identity(issue):

                    return (
                        issue.get("type"),
                        issue.get("affected_scene"),
                        issue.get("reference_scene"),
                        issue.get("message")
                    )

                previous_errors = {
                    error_identity(issue)
                    for issue in current_quality.get("issues", [])
                    if issue.get("severity") == "error"
                }

                introduced_errors = [
                    issue
                    for issue in trial_quality.get("issues", [])
                    if issue.get("severity") == "error"
                    and error_identity(issue) not in previous_errors
                ]

                if introduced_errors:

                    raise ValueError(
                        "Repair introduced new package errors: "
                        + str(introduced_errors)
                    )

                result["scenes"][index] = updated

                repair_log.append({
                    "scene_number": number,
                    "status": "repaired",
                    "repair_method": repair_method,
                    "title_corrected": title_corrected,
                    "attempts": attempt,
                    "highest_similarity": round(
                        highest_similarity, 4
                    ),
                })

                print(
                    f"[PASS] Scene {number} repaired."
                )

                break

            except Exception as error:

                last_error = str(error)

                print(
                    "[CONTENT REPAIR] Failed:",
                    last_error,
                )

                prompt += (
                    "\nCorrect this error: "
                    + last_error[:500]
                )

        else:

            repair_log.append({
                "scene_number": number,
                "status": "repair_failed",
                "error": last_error,
                "attempts": max_attempts,
            })

    final_report = evaluate_content_quality(result)

    result["total_narration_words"] = sum(
        scene["narration_word_count"]
        for scene in result["scenes"]
    )

    result["visual_components_used"] = sorted({
        scene["visual_strategy"]
        for scene in result["scenes"]
    })

    result["additional_ai_calls"] = (
        package.get("additional_ai_calls", 0)
        + total_calls
    )

    result["content_quality_report"] = final_report

    result["content_repair_report"] = {
        "requested_scenes": repair_numbers,
        "repair_log": repair_log,
        "additional_ai_calls": total_calls,
        "repair_completed": (
            all(
                item["status"] == "repaired"
                for item in repair_log
            )
            and final_report["quality_passed"]
        ),
        "factual_accuracy_verified": False,
        "scientific_alignment_verified": False,
    }

    validate_adaptive_scene_package(result)

    build_adaptive_voice_input(result)

    return result