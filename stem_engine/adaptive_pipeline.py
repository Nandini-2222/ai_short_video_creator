import json
import time

from pathlib import Path
from uuid import uuid4

from .path_manager import (
    allocate_pipeline_paths,
    publish_final_video,
)

from .adaptive_topic_understanding import (
    understand_adaptive_topic,
)

from .adaptive_scene_planner import (
    create_adaptive_scene_plan,
)

from .adaptive_scene_package import (
    create_adaptive_scene_package,
)

from .adaptive_scene_generator import (
    generate_adaptive_scene_content,
)

from .adaptive_content_quality import (
    evaluate_content_quality,
)

from .adaptive_content_repair import (
    repair_adaptive_content,
)

from .action_narration import (
    prepare_action_narration,
)

from .adaptive_segment_voice import (
    generate_adaptive_segment_voice,
)

from .adaptive_voice_integration import (
    generate_adaptive_voice,
)

from .adaptive_scene_renderer import (
    render_adaptive_scenes,
    resolve_scientific_routes,
)

from .automatic_duration_manager import (
    manage_automatic_duration,
)

from .adaptive_video_assembly import (
    assemble_adaptive_video,
)


# ADAPTIVE_STAGE_SEPARATION_V1
from copy import deepcopy


def _stage_helpers(context, progress_callback):
    run_dir = Path(context["run_directory"])
    def checkpoint(name, data):
        path = run_dir / f"{name}.json"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        print("[CHECKPOINT]", path, flush=True)
    def notify(stage, progress):
        print(f"[PIPELINE] {stage} | Progress: {progress}%", flush=True)
        if progress_callback is not None:
            progress_callback({"stage": stage, "progress": progress / 100})
    def require_status(data, expected):
        if data.get("status") != expected:
            raise RuntimeError(f"Expected {expected}; received {data.get('status')}")
    return checkpoint, notify, require_status


def prepare_adaptive_content(topic, level="beginner", dimension="auto",
                             target_duration="auto", scene_count="auto",
                             research_report=None, output_dir="outputs/adaptive_pipeline",
                             progress_callback=None, audience=None, explanation_style=None, prepared_blueprint=None):
    from copy import deepcopy
    run_dir, export_dir = allocate_pipeline_paths(output_dir)
    stage_times = {}
    context = {"run_directory": str(run_dir), "export_directory": str(export_dir),
               "topic": topic, "level": level, "dimension": dimension,
               "stage_times": stage_times}
    checkpoint, notify, require_status = _stage_helpers(context, progress_callback)
    # =====================================
    # 1. Adaptive topic understanding
    # =====================================

    from .knowledge_grounding import resolve_research

    research_start = time.perf_counter()

    research_report, research_metadata = resolve_research(
        topic, level, research_report
    )

    context["knowledge_grounding"] = research_metadata

    stage_times["knowledge_retrieval"] = (
        time.perf_counter() - research_start
    )

    checkpoint("01_knowledge_grounding", research_metadata)

    print("[KNOWLEDGE GROUNDING]", research_metadata)

    notify("topic_understanding", 5)

    start = time.perf_counter()

    if prepared_blueprint is not None:
        from .adaptive_scene_planner import validate_adaptive_plan
        saved = prepared_blueprint
        expected = (topic, level, dimension, target_duration, scene_count, research_report, audience, explanation_style)
        actual = tuple(saved.get(k) for k in ("topic", "level", "dimension", "duration", "scene_count", "research_report", "audience", "explanation_style"))
        if actual != expected:
            raise ValueError("Blueprint settings or research changed. Regenerate Story Planner.")
        topic_data = deepcopy(saved["adaptive_topic_data"])
        saved_plan = deepcopy(saved["adaptive_plan"])
        validate_adaptive_plan(saved_plan)
        if (saved_plan["topic"], saved_plan["level"], saved_plan["target_duration"], saved_plan["scene_count"], saved_plan.get("research_report")) != (topic, level, target_duration, scene_count, research_report):
            raise ValueError("Saved adaptive plan does not match current inputs.")
        if topic_data.get("topic") != topic or topic_data.get("level") != level:
            raise ValueError("Saved topic classification mismatch.")
        context["blueprint_reused"] = True
    else:
        topic_data = understand_adaptive_topic(topic, level=level, research_report=research_report)

    require_status(
        topic_data,
        "adaptive_topic_ready",
    )

    checkpoint("01_topic", topic_data)

    stage_times["topic_understanding"] = (
        time.perf_counter() - start
    )

    # =====================================
    # 2. Adaptive scene planning
    # =====================================


    notify("scene_planning", 15)

    start = time.perf_counter()

    plan = saved_plan if prepared_blueprint is not None else create_adaptive_scene_plan(
        topic_data, target_duration=target_duration, scene_count=scene_count,
        research_report=research_report,
    )

    require_status(
        plan,
        "adaptive_scene_plan_ready",
    )

    # REUSED_BLUEPRINT_PLANNER_REFRESH

    generic_titles = {
        "definition and context",
        "main concepts",
        "principles and relationships",
        "applications and limitations"
    }

    if (
        prepared_blueprint is not None
        and dimension != "3d"
        and plan.get("scene_count") == 6
        and not plan.get("research_stage_planning")
        and not plan.get("research_concept_planning")
        and not plan.get("simple_research_planning")
        and all(
            s.get("scene_title", "").strip().lower()
            in generic_titles
            for s in plan["scenes"][1:-1]
        )
    ):

        from .profile_first import match_profile

        if not match_profile(topic, level):

            refreshed = create_adaptive_scene_plan(
                topic_data,
                target_duration=plan["target_duration"],
                scene_count=plan["scene_count"],
                research_report=research_report
            )

            if refreshed.get("simple_research_planning"):

                plan = refreshed

                context["blueprint_reused"] = False
                context["blueprint_refreshed"] = True

                print(
                    "[PLANNER] Generic blueprint upgraded.",
                    flush=True
                )

            else:

                print(
                    "[PLANNER] No safe research upgrade available.",
                    flush=True
                )

    checkpoint("02_scene_plan", plan)

    package = create_adaptive_scene_package(
        plan,
        dimension=dimension,
    )

    from copy import deepcopy

    for metadata_key in (
        "structured_knowledge",
        "visual_aware_planning",
        "knowledge_category_planning",
        "research_stage_planning",
        "research_concept_planning",
        "generalized_planning_report",
    ):
        if metadata_key in plan:
            package[metadata_key] = deepcopy(plan[metadata_key])

    package["research_report"] = research_report
    package["knowledge_grounding"] = research_metadata
    package["audience"] = audience
    package["explanation_style"] = explanation_style
    checkpoint("03_scene_package", package)

    stage_times["scene_planning"] = (
        time.perf_counter() - start
    )

    # =====================================
    # 3. Grounded educational content
    # =====================================

    notify("content_generation", 25)

    start = time.perf_counter()

    content = generate_adaptive_scene_content(
        package,
        checkpoint_dir=run_dir / "scene_checkpoints",
    )

    require_status(
        content,
        "adaptive_instructions_ready",
    )

    checkpoint("04_grounded_content", content)

    # PHASE16A4_AUTOMATIC_CONTENT_RECOVERY

    from .automatic_content_recovery import (
        recover_automatic_content,
    )

    recovery_start = time.perf_counter()

    notify("automatic_content_recovery", 30)

    content = recover_automatic_content(content)

    recovery_report = content["automatic_recovery_report"]

    checkpoint(
        "04_automatic_recovery_report",
        recovery_report,
    )

    checkpoint(
        "04_automatically_recovered_content",
        content,
    )

    stage_times["automatic_content_recovery"] = (
        time.perf_counter() - recovery_start
    )

    print(
        "[AUTOMATIC RECOVERY] Operations:",
        len(recovery_report["operations"]),
        flush=True,
    )

    print(
        "[AUTOMATIC RECOVERY] Blockers:",
        len(recovery_report["blockers"]),
        flush=True,
    )

    print(
        "[AUTOMATIC RECOVERY] Additional AI calls:",
        recovery_report["additional_ai_calls"],
        flush=True,
    )


    stage_times["content_generation"] = (
        time.perf_counter() - start
    )

    grounding = content.get(
        "scientific_grounding", {}
    )

    print(
        "[GROUNDING] Supported:",
        grounding.get("supported"),
    )

    print(
        "[GROUNDING] Model:",
        grounding.get("model"),
    )


    # =====================================
    # 3A. Content quality and repair
    # =====================================

    notify("content_quality_validation", 35)

    start = time.perf_counter()

    initial_quality = evaluate_content_quality(
        content
    )

    checkpoint(
        "04_initial_quality_report",
        initial_quality,
    )

    repair_triggered = False
    repair_ai_calls = 0
    repaired_scene_numbers = []

    print(
        "[QUALITY] Initial errors:",
        initial_quality["error_count"],
    )

    print(
        "[QUALITY] Initial warnings:",
        initial_quality["warning_count"],
    )

    if not initial_quality["quality_passed"]:

        repair_triggered = True

        notify("content_repair", 40)

        repair_numbers = initial_quality[
            "repair_scenes"
        ]

        print(
            "[QUALITY] Scenes requiring repair:",
            repair_numbers,
        )

        repair_guidance = {}

        for number in repair_numbers:

            scene = content["scenes"][number - 1]

            guidance = (
                "Teach a distinct educational point. "
                "Follow the assigned scene purpose. "
                "Avoid repeating other scenes. "
                "Use a meaningful educational title."
            )

            route = scene.get(
                "scientific_route", {}
            )

            if route.get("scientific_animation"):

                guidance += (
                    " Explain the actual scientific "
                    "reference example and mechanism. "
                    "Preserve all reference values."
                )

            repair_guidance[number] = guidance

        content = repair_adaptive_content(
            content,
            repair_guidance=repair_guidance,
            max_attempts=2,
        )

        checkpoint(
            "04_repaired_content",
            content,
        )

        repair_report = content[
            "content_repair_report"
        ]

        repair_ai_calls = repair_report[
            "additional_ai_calls"
        ]

        repaired_scene_numbers = [
            item["scene_number"]
            for item in repair_report["repair_log"]
            if item["status"] == "repaired"
        ]

        if not repair_report["repair_completed"]:

            raise RuntimeError(
                "Automatic content repair failed. "
                "Inspect the saved repair report."
            )

    else:

        print(
            "[QUALITY] Content passed. "
            "No repair AI calls required."
        )

    # PHASE17B42_POST_REPAIR_RECOVERY
    if repair_triggered:
        first_recovery = deepcopy(content.get("automatic_recovery_report", {}))
        content = recover_automatic_content(content)
        second_recovery = deepcopy(content["automatic_recovery_report"])
        checkpoint("04_post_repair_recovery_report", second_recovery)
        content["post_repair_recovery_report"] = second_recovery
        content["automatic_recovery_report"]["operations"] = (
            first_recovery.get("operations", []) + second_recovery.get("operations", [])
        )
        content["automatic_recovery_report"]["summary_before"] = first_recovery.get(
            "summary_before", second_recovery["summary_before"]
        )

    final_quality = evaluate_content_quality(
        content
    )

    checkpoint(
        "04_final_quality_report",
        final_quality,
    )

    if not final_quality["quality_passed"]:

        raise RuntimeError(
            "Content quality errors remain unresolved."
        )

    content["content_quality_report"] = (
        final_quality
    )

    content["automatic_quality_report"] = {
        "status": "completed",
        "quality_passed": True,
        "initial_error_count": (
            initial_quality["error_count"]
        ),
        "final_error_count": (
            final_quality["error_count"]
        ),
        "final_warning_count": (
            final_quality["warning_count"]
        ),
        "repair_triggered": repair_triggered,
        "repaired_scenes": repaired_scene_numbers,
        "repair_ai_calls": repair_ai_calls,
        "factual_accuracy_verified": False,
        "scientific_alignment_verified": False,
    }

    checkpoint(
        "04_validated_content",
        content,
    )

    stage_times["content_quality"] = (
        time.perf_counter() - start
    )

    print(
        "[QUALITY] Final validation passed."
    )


    start = time.perf_counter()
    content = prepare_action_narration(
        content,
        enabled_models={
            ("biology", "dna_replication"),
            ("machine_learning", "kmeans"),
            ("machine_learning", "linear_regression"),
            ("machine_learning", "neural_network"),
            ("molecular_structure", "carbon_dioxide"),
            ("molecular_structure", "hydrogen"),
            ("molecular_structure", "hydrogen_chloride"),
            ("molecular_structure", "nitrogen"),
            ("molecular_structure", "oxygen"),
            ("molecular_structure", "water"),
            ("physics", "circular_motion"),
            ("physics", "free_fall"),
            ("physics", "pendulum"),
            ("physics", "projectile_motion"),
        },
    )

    final_quality = content["content_quality_report"]

    content["automatic_quality_report"][
        "final_warning_count"
    ] = final_quality["warning_count"]

    from .educational_reliability import summary_coverage

    content["summary_coverage_report"] = (
        summary_coverage(content)
    )

    checkpoint(
        "04_summary_coverage_report",
        content["summary_coverage_report"],
    )

    checkpoint("04_action_content", content)

    stage_times["action_narration"] = time.perf_counter() - start
    context.update(status="content_prepared", content=content, grounding=grounding,
                   initial_quality=initial_quality, repair_triggered=repair_triggered,
                   repair_ai_calls=repair_ai_calls, repaired_scene_numbers=repaired_scene_numbers)
    checkpoint("04_stage_context", context)
    return context


def prepare_adaptive_voice(context, voice_rate=165, voice_id=None, progress_callback=None):
    if context.get("status") != "content_prepared":
        raise ValueError("A prepared content context is required.")
    context = deepcopy(context)
    run_dir = Path(context["run_directory"])
    stage_times = context["stage_times"]
    content = context["content"]
    checkpoint, notify, require_status = _stage_helpers(context, progress_callback)
    notify("voice_generation", 45)
    start = time.perf_counter()
    from uuid import uuid4

    attempt_id = uuid4().hex[:10]

    duration_result = manage_automatic_duration(
        package=content,
        output_dir=run_dir / "d" / attempt_id,
        rate=voice_rate,
        voice_id=voice_id,
        fps=30,
        tolerance=0.05,
        allow_ai=True,
    )

    duration_report = duration_result["report"]

    checkpoint(
        "05_duration_report",
        duration_report,
    )

    voice_ready = duration_result["package"]
    content = duration_result["content"]

    checkpoint("05_voice_ready", voice_ready)

    if not duration_report["rendering_allowed"]:

        raise RuntimeError(
            "Automatic duration recovery requires review. "
            "See 05_duration_report.json. "
            "Content and audio checkpoints are preserved."
        )

    final_quality = evaluate_content_quality(content)

    if not final_quality["quality_passed"]:
        raise RuntimeError(
            "Post-duration content validation failed."
        )

    require_status(
        voice_ready,
        "adaptive_voice_ready",
    )

    checkpoint("05_voice_ready", voice_ready)

    stage_times["voice_generation"] = (
        time.perf_counter() - start
    )

    from .educational_reliability import summary_coverage

    post_duration_coverage = summary_coverage(content)

    voice_coverage = summary_coverage(voice_ready)

    summary_report = {
        "content": post_duration_coverage,
        "voice_ready": voice_coverage,
        "requires_review": bool(
            post_duration_coverage["requires_review"]
            or voice_coverage["requires_review"]
        ),
        "narration_modified": False,
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False,
    }

    checkpoint(
        "05_summary_coverage_report",
        summary_report,
    )

    if summary_report["requires_review"]:

        print(
            "[SUMMARY REVIEW] Coverage requires review.",
            flush=True,
        )

    context["post_duration_summary_report"] = summary_report

    context.update(status="voice_prepared", content=content, voice_ready=voice_ready,
                   duration_report=duration_report, final_quality=final_quality)
    context["requested_voice_selection"] = [
        str(run_dir), str(voice_id), int(voice_rate)
    ]

    context["voice_attempt_id"] = attempt_id

    checkpoint("05_stage_context", context)
    return context


def render_adaptive_video(context, progress_callback=None):
    if context.get("status") != "voice_prepared" or not context.get("duration_report", {}).get("rendering_allowed"):
        raise ValueError("Approved voice context is required.")
    context = deepcopy(context)
    run_dir = Path(context["run_directory"])
    export_dir = Path(context["export_directory"])
    run_id = run_dir.name
    stage_times = context["stage_times"]
    checkpoint, notify, require_status = _stage_helpers(context, progress_callback)
    topic, level, dimension = (context[k] for k in ("topic", "level", "dimension"))
    content, grounding, initial_quality, repair_triggered, repair_ai_calls, repaired_scene_numbers, voice_ready, duration_report, final_quality = (context[k] for k in ("content", "grounding", "initial_quality", "repair_triggered", "repair_ai_calls", "repaired_scene_numbers", "voice_ready", "duration_report", "final_quality"))
    require_status(voice_ready, "adaptive_voice_ready")
    from .scientific_review_gate import require_production_review
    scientific_review_status = require_production_review(context)
    # Verify scientific routes before rendering.

    routing_report = resolve_scientific_routes(
        voice_ready
    )

    checkpoint(
        "06_scientific_routes",
        routing_report,
    )

    # =====================================
    # 5. Automatic dynamic animation
    # =====================================

    notify("animation_rendering", 60)

    start = time.perf_counter()

    def render_progress(event):

        fraction = event.get("progress", 0)

        notify(
            "animation_rendering",
            round(60 + fraction * 30, 2),
        )

    rendered = render_adaptive_scenes(
        voice_ready,
        output_dir=run_dir / "r",
        progress_callback=render_progress,
        computational_review_approved=(scientific_review_status == "human_review_approved"),
    )

    if not rendered.get("rendering_completed"):

        raise RuntimeError(
            "Animation rendering is incomplete."
        )

    # PHASE22A_ASSEMBLY_GATE
    execution_report = rendered["render_report"]

    execution_manifest = execution_report[
        "renderer_execution_manifest"
    ]

    checkpoint(
        "07_renderer_execution_report",
        execution_manifest,
    )

    if len(execution_manifest) != len(voice_ready["scenes"]):
        raise RuntimeError("Incomplete renderer execution report.")

    if not execution_report["required_mechanisms_verified"]:
        raise RuntimeError(
            "Required animation missing. Assembly blocked."
        )

    checkpoint("07_rendered_package", rendered)

    stage_times["animation_rendering"] = (
        time.perf_counter() - start
    )

    # =====================================
    # 6. Final video assembly
    # =====================================

    notify("video_assembly", 92)

    start = time.perf_counter()

    final = assemble_adaptive_video(
        rendered,
        rendered["visual_paths"],
        output_dir=run_dir / "v",
    )

    require_status(
        final,
        "adaptive_video_ready",
    )

    stage_times["video_assembly"] = (
        time.perf_counter() - start
    )

    # =====================================
    # Verify assembled video duration before reporting success.

    actual_video_duration = float(
        final["final_video_duration"]
    )

    planned_video_duration = float(
        final["target_duration"]
    )

    final_duration_valid = (
        abs(actual_video_duration - planned_video_duration)
        / planned_video_duration <= 0.05
    )

    duration_report["final_video_duration"] = (
        actual_video_duration
    )

    duration_report["final_video_within_tolerance"] = (
        final_duration_valid
    )

    checkpoint("07_assembled_video", final)
    checkpoint("07_final_duration_report", duration_report)

    if not final_duration_valid:

        raise RuntimeError(
            "Assembled video duration is outside tolerance. "
            "Generated video and checkpoints are preserved."
        )

    # =====================================
    # 7. Pipeline report
    # =====================================

    final["pipeline_report"] = {
        "status": "completed",
        "run_id": run_id,
        "topic": topic,
        "level": level,
        "requested_dimension": dimension,
        "scene_count": final["scene_count"],
        "planned_duration": final["target_duration"],
        "actual_duration": final["final_video_duration"],
        "scientific_grounding_supported": (
            grounding.get("supported", False)
        ),
        "scientific_model": grounding.get("model"),
        "scientific_scene_count": (
            routing_report["scientific_scene_count"]
        ),
        "routing_source": (
            routing_report["routing_source"]
        ),
        "stage_times_seconds": stage_times,
        "total_execution_seconds": (
            sum(stage_times.values())
        ),
        "content_ai_calls_reported": (
            content.get("additional_ai_calls")
        ),
        "content_quality_passed": (
            final_quality["quality_passed"]
        ),
        "initial_content_errors": (
            initial_quality["error_count"]
        ),
        "final_content_errors": (
            final_quality["error_count"]
        ),
        "content_repair_triggered": (
            repair_triggered
        ),
        "repaired_scene_numbers": (
            repaired_scene_numbers
        ),
        "repair_ai_calls": repair_ai_calls,
        "automatic_duration_report": duration_report,
        "automatic_content_recovery": content.get(
            "automatic_recovery_report", {}
        ),
        "post_duration_summary_report": context.get(
            "post_duration_summary_report", {}
        ),
        "renderer_execution_manifest": execution_manifest,
        "required_mechanisms_verified":
            execution_report["required_mechanisms_verified"],
        "scientific_review_status": scientific_review_status,
        "scientific_review": context.get("scientific_review"),
        "scientific_alignment_verified": False,
        "movement_level_sync_verified": False,
        "action_synchronization_report": final.get(
            "action_synchronization_report", {}
        ),
        "action_narration_report": content.get(
            "action_narration_report", {}
        ),
        "run_directory": str(run_dir),
    }

    working_video = final["final_video"]

    final["final_video"] = publish_final_video(
        working_video,
        export_dir,
    )

    final["pipeline_report"]["working_video"] = (
        working_video
    )

    final["pipeline_report"]["export_directory"] = (
        str(export_dir)
    )

    final["pipeline_report"]["short_path_management"] = True

    checkpoint("08_final_package", final)

    notify("completed", 100)

    print(
        "[FINAL VIDEO]",
        final["final_video"],
        flush=True,
    )

    return final


def generate_complete_adaptive_video(topic, level="beginner", dimension="auto", target_duration="auto", scene_count="auto", research_report=None, output_dir="outputs/adaptive_pipeline", voice_rate=165, voice_id=None, progress_callback=None):
    context = prepare_adaptive_content(topic, level, dimension, target_duration, scene_count, research_report, output_dir, progress_callback)
    context = prepare_adaptive_voice(context, voice_rate, voice_id, progress_callback)
    return render_adaptive_video(context, progress_callback)


# UNIFIED_VISUAL_PIPELINE_A13

from functools import wraps

from stem_engine.unified_visual_planner import (
    attach_visual_plan,
    validate_visual_plan
)


def refresh_unified_visual_plan(context, package_key):

    package = context.get(package_key)

    if not isinstance(package, dict):
        raise ValueError(
            "Missing visual planning package: "
            + package_key
        )

    updated = attach_visual_plan(package)

    plan = updated["unified_visual_plan"]

    validate_visual_plan(updated, plan)

    context[package_key] = updated

    context["unified_visual_plan"] = plan

    checkpoint, _, _ = _stage_helpers(
        context, None
    )

    checkpoint(
        package_key + "_unified_visual_plan",
        plan
    )

    print(
        "[UNIFIED VISUAL PLAN]",
        plan["diagram_candidates"],
        "/",
        plan["important_scenes"],
        "important diagram candidates",
        flush=True
    )

    print(
        "[VISUAL IMPROVEMENT SCENES]",
        plan["improvement_scenes"],
        flush=True
    )

    return context


_previous_a13_prepare_content = (
    prepare_adaptive_content
)


@wraps(_previous_a13_prepare_content)
def prepare_adaptive_content(*args, **kwargs):

    context = _previous_a13_prepare_content(
        *args, **kwargs
    )

    return refresh_unified_visual_plan(
        context, "content"
    )


_previous_a13_prepare_voice = (
    prepare_adaptive_voice
)


@wraps(_previous_a13_prepare_voice)
def prepare_adaptive_voice(*args, **kwargs):

    context = _previous_a13_prepare_voice(
        *args, **kwargs
    )

    return refresh_unified_visual_plan(
        context, "voice_ready"
    )



# EVIDENCE_REPETITION_REPAIR_A17

_previous_content_repair_a17 = repair_adaptive_content


def repair_adaptive_content(
    package,
    additional_scenes=None,
    repair_guidance=None,
    max_attempts=2,
):

    from stem_engine.evidence_repetition_repair import (
        recover_repeated_content
    )

    recovered = recover_repeated_content(
        package,
        evaluate_content_quality
    )

    numbers = recovered.get(
        "evidence_repetition_repair", {}
    ).get("repaired_scenes", [])

    quality = evaluate_content_quality(recovered)

    remaining = set(additional_scenes or []) - set(numbers)

    if quality["quality_passed"] and not remaining:

        recovered["content_quality_report"] = quality

        recovered["content_repair_report"] = {
            "requested_scenes": numbers,
            "repair_log": [
                {
                    "scene_number": number,
                    "status": "repaired",
                    "method": "unused_evidence_repair",
                    "attempts": 1
                }
                for number in numbers
            ],
            "additional_ai_calls": 0,
            "repair_completed": True,
            "factual_accuracy_verified": False,
            "scientific_alignment_verified": False
        }

        return recovered

    return _previous_content_repair_a17(
        recovered,
        additional_scenes=sorted(remaining),
        repair_guidance=repair_guidance,
        max_attempts=max_attempts
    )



# FINAL_DISPLAY_FORMATTING_A17

_previous_prepare_content_a17 = prepare_adaptive_content


def prepare_adaptive_content(*args, **kwargs):

    context = _previous_prepare_content_a17(
        *args, **kwargs
    )

    from stem_engine.final_display_formatter import (
        format_display
    )

    original = context.get("content")

    if not isinstance(original, dict):
        return context

    try:

        candidate = format_display(original)

        before = evaluate_content_quality(original)
        after = evaluate_content_quality(candidate)

        if after["error_count"] > before["error_count"]:
            return context

        if before["quality_passed"] and not after["quality_passed"]:
            return context

        context["content"] = candidate
        context["final_quality"] = after

    except Exception as exc:

        print("[DISPLAY FORMATTER FALLBACK]", str(exc))

    return context



# FINAL_RENDER_DISPLAY_A19

_previous_render_adaptive_video_a19 = render_adaptive_video


def render_adaptive_video(context, *args, **kwargs):

    from copy import deepcopy
    from stem_engine.final_display_formatter import format_display

    candidate = deepcopy(context)

    try:

        original_content = candidate.get("content")

        if isinstance(original_content, dict):

            formatted = format_display(original_content)

            before = evaluate_content_quality(original_content)
            after = evaluate_content_quality(formatted)

            if after["error_count"] > before["error_count"]:
                raise ValueError("Display validation failed")

            if before["quality_passed"] and not after["quality_passed"]:
                raise ValueError("Content quality regression")

            candidate["content"] = formatted
            candidate["final_quality"] = after

        original_voice = candidate.get("voice_ready")

        if isinstance(original_voice, dict):

            formatted_voice = format_display(original_voice)

            for old, new in zip(
                original_voice["scenes"],
                formatted_voice["scenes"]
            ):

                if old["narration"] != new["narration"]:
                    raise ValueError("Narration changed")

            candidate["voice_ready"] = formatted_voice

            changes = formatted_voice[
                "final_display_formatting"
            ]["changes"]

            print(
                "[FINAL_DISPLAY_FORMATTING]",
                "Changed scenes:", len(changes)
            )

    except Exception as exc:

        print("[FINAL_DISPLAY_FALLBACK]", str(exc))

        candidate = context

    return _previous_render_adaptive_video_a19(
        candidate, *args, **kwargs
    )

