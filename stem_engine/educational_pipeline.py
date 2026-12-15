
import json
import time
import traceback

from pathlib import Path
from uuid import uuid4

from .unified_topic_planner import (
    create_unified_topic_plan,
)

from .unified_scene_adapter import (
    build_specialized_scene_package,
)

from .hybrid_generator import (
    generate_hybrid_instruction,
)

from .scene_content_generator import (
    generate_scene_content,
)

from .scene_instruction_builder import (
    build_scene_instructions,
)

from .educational_narration_engine import (
    improve_educational_narration,
)

from .segment_voice_integration import (
    generate_segment_educational_voice,
)

from .automatic_scene_renderer import (
    render_all_educational_scenes,
    create_safe_name,
)

from .educational_video_assembly import (
    assemble_educational_video,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_PIPELINE_OUTPUT = (
    PROJECT_ROOT
    / "outputs"
    / "educational_pipeline"
)


def save_json(data, file_path):
    """Save a generation checkpoint."""

    path = Path(file_path).resolve()

    path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    path.write_text(
        json.dumps(
            data,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        ),
        encoding="utf-8",
    )

    return str(path)


def validate_pipeline_inputs(
    topic,
    level,
    dimension,
    width,
    height,
    fps,
):
    """Validate inputs before starting generation."""

    if (
        not isinstance(topic, str)
        or not topic.strip()
        or len(topic.strip()) > 200
    ):
        raise ValueError(
            "Topic must contain 1 to 200 characters."
        )

    if level not in (
        "beginner",
        "intermediate",
        "advanced",
    ):
        raise ValueError(
            "Invalid educational level."
        )

    if dimension not in ("auto", "2d", "3d"):
        raise ValueError(
            "Dimension must be auto, 2d or 3d."
        )

    if (
        type(width) is not int
        or type(height) is not int
        or width <= 0
        or height <= 0
        or width % 2 != 0
        or height % 2 != 0
        or width * 16 != height * 9
    ):
        raise ValueError(
            "A valid 9:16 resolution is required."
        )

    if (
        type(fps) is not int
        or fps not in (24, 30, 60)
    ):
        raise ValueError(
            "Unsupported frame rate."
        )

    return True


def require_status(
    result,
    expected_status,
    stage,
):
    """Prevent incomplete results from continuing."""

    if not isinstance(result, dict):
        raise RuntimeError(
            f"{stage} returned an invalid result."
        )

    actual_status = result.get("status")

    if actual_status != expected_status:

        message = result.get(
            "message",
            result.get("errors", ""),
        )

        raise RuntimeError(
            f"{stage} failed. "
            f"Expected: {expected_status}. "
            f"Received: {actual_status}. "
            f"Details: {message}"
        )

    return result


def generate_complete_educational_video(
    topic,
    level="beginner",
    dimension="2d",
    width=720,
    height=1280,
    fps=30,
    output_dir=None,
    render_output_dir=None,
    progress_callback=None,
):
    """Generate a complete educational short video."""

    validate_pipeline_inputs(
        topic,
        level,
        dimension,
        width,
        height,
        fps,
    )

    topic = topic.strip()

    start_time = time.perf_counter()

    root = (
        Path(output_dir)
        if output_dir is not None
        else DEFAULT_PIPELINE_OUTPUT
    )

    safe_topic = create_safe_name(topic)[:20]

    run_dir = (
        root.resolve()
        / f"{safe_topic}_{uuid4().hex[:12]}"
    )

    run_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    report_path = (
        run_dir / "pipeline_report.json"
    )

    report = {
        "status": "running",
        "topic": topic,
        "level": level,
        "dimension": dimension,
        "width": width,
        "height": height,
        "fps": fps,
        "scene_count": 6,
        "generation_route": None,
        "subject": None,
        "component_type": None,
        "stages": [],
        "checkpoints": {},
        "failed_stage": None,
        "error": None,
        "final_video_path": None,
        "factual_accuracy_verified": False,
        "output_directory": str(run_dir),
        "report_path": str(report_path),
    }

    current_stage = "initialization"

    def notify(stage, message, progress):

        print(
            f"[PIPELINE] {progress}% "
            f"{stage}: {message}",
            flush=True,
        )

        if progress_callback is not None:

            try:

                progress_callback({
                    "stage": stage,
                    "message": message,
                    "progress": progress,
                })

            except Exception as error:

                print(
                    "[PIPELINE] Progress callback warning:",
                    error,
                )

    def execute_stage(
        name,
        function,
        expected_status,
        checkpoint_name,
        progress,
    ):

        nonlocal current_stage

        current_stage = name

        stage_start = time.perf_counter()

        stage_report = {
            "stage": name,
            "status": "running",
            "execution_seconds": None,
        }

        report["stages"].append(
            stage_report
        )

        notify(
            name,
            "Started",
            progress,
        )

        try:

            result = function()

            # Save the result even if its status is a failure.
            checkpoint_path = save_json(
                result,
                run_dir / checkpoint_name,
            )

            report["checkpoints"][name] = (
                checkpoint_path
            )

            require_status(
                result,
                expected_status,
                name,
            )

            stage_report["status"] = "success"

            return result

        except Exception as error:

            stage_report["status"] = "failed"

            stage_report["error"] = str(error)

            raise

        finally:

            stage_report["execution_seconds"] = round(
                time.perf_counter() - stage_start,
                3,
            )

            save_json(
                report,
                report_path,
            )

            print(
                f"[PIPELINE] {name}: "
                f"{stage_report['status']} "
                f"({stage_report['execution_seconds']}s)",
                flush=True,
            )

    try:

        save_json(
            report,
            report_path,
        )

        # ==================================================
        # STAGE 1: Hybrid generation
        # ==================================================

        plan = execute_stage(
            name="topic_planning",
            function=lambda: create_unified_topic_plan(
                topic=topic,
                level=level,
                dimension=dimension,
            ),
            expected_status="unified_topic_plan_ready",
            checkpoint_name="00_topic_plan.json",
            progress=3,
        )

        report["requested_dimension"] = (
            plan["requested_dimension"]
        )

        report["selected_dimension"] = (
            plan["selected_dimension"]
        )

        report["engine"] = plan["engine"]
        report["model"] = plan["model"]
        report["route_type"] = plan["route_type"]
        report["fallback_used"] = plan["fallback_used"]
        report["routing_reason"] = plan["reason"]

        if plan["specialized"]:

            instruction_package = execute_stage(
                name="specialized_scene_generation",
                function=lambda: build_specialized_scene_package(
                    plan
                ),
                expected_status="instructions_ready",
                checkpoint_name="03_scene_instructions.json",
                progress=30,
            )

            report["generation_route"] = (
                "specialized_deterministic"
            )

            report["subject"] = plan["subject"]
            report["component_type"] = "specialized"
            report["additional_ai_calls"] = 0

        else:

            hybrid_result = execute_stage(
                name="hybrid_generation",
                function=lambda: generate_hybrid_instruction(
                    topic=topic,
                    level=level,
                    dimension=plan["selected_dimension"],
                ),
                expected_status="success",
                checkpoint_name="01_hybrid_result.json",
                progress=5,
            )

            report["generation_route"] = (
                hybrid_result.get("generation_route")
            )

            report["subject"] = (
                hybrid_result.get("subject")
            )

            report["component_type"] = (
                hybrid_result.get("component_type")
            )

            # ==================================================
            # STAGE 2: Six-scene educational content
            # ==================================================

            content_package = execute_stage(
                name="scene_content_generation",
                function=lambda: generate_scene_content(
                    hybrid_result
                ),
                expected_status="content_ready",
                checkpoint_name="02_scene_content.json",
                progress=20,
            )

            # ==================================================
            # STAGE 3: Animation instructions
            # ==================================================

            instruction_package = execute_stage(
                name="scene_instruction_building",
                function=lambda: build_scene_instructions(
                    content_package
                ),
                expected_status="instructions_ready",
                checkpoint_name="03_scene_instructions.json",
                progress=30,
            )

        report["scene_dimensions"] = [
            scene["animation_instruction"]["dimension"]
            for scene in instruction_package["scenes"]
        ]


        # ==================================================
        # STAGE 4A: Prepare final narration segments
        # ==================================================

        instruction_package = execute_stage(
            name="narration_preparation",
            function=lambda: improve_educational_narration(
                instruction_package,
                words_per_minute=150,
            ),
            expected_status="instructions_ready",
            checkpoint_name="03b_narration_ready.json",
            progress=35,
        )

        report["narration_report"] = (
            instruction_package.get(
                "narration_report", {}
            )
        )

        # ==================================================
        # STAGE 4B: Generate synchronized narration
        # ==================================================

        voice_package = execute_stage(
            name="voice_generation",
            function=lambda: generate_segment_educational_voice(
                educational_package=instruction_package,
                output_dir=run_dir / "audio",
                rate=150,
            ),
            expected_status="voice_ready",
            checkpoint_name="04_voice_ready.json",
            progress=40,
        )

        report["segment_voice_report"] = (
            voice_package.get(
                "segment_voice_report", {}
            )
        )

        report["target_duration"] = (
            voice_package.get("target_duration")
        )

        report["narration_duration"] = (
            voice_package.get("actual_duration")
        )

        # ==================================================
        # STAGE 5: Automatic six-scene rendering
        # ==================================================

        render_result = execute_stage(
            name="automatic_rendering",
            function=lambda: render_all_educational_scenes(
                educational_package=voice_package,
                output_dir=render_output_dir,
                width=width,
                height=height,
                fps=fps,
            ),
            expected_status="rendering_completed",
            checkpoint_name="05_render_result.json",
            progress=55,
        )

        report["render_manifest"] = (
            render_result["manifest_path"]
        )

        # ==================================================
        # STAGE 6: Final video assembly
        # ==================================================

        final_package = execute_stage(
            name="video_assembly",
            function=lambda: assemble_educational_video(
                educational_package=(
                    render_result["educational_package"]
                ),
                visual_paths=(
                    render_result["visual_paths"]
                ),
                output_dir=run_dir / "video",
                width=width,
                height=height,
                fps=fps,
            ),
            expected_status="video_ready",
            checkpoint_name="06_final_package.json",
            progress=85,
        )

        final_info = final_package["final_video"]

        report["final_video_path"] = (
            final_info["path"]
        )

        report["final_duration"] = (
            final_info["duration_seconds"]
        )

        report["has_audio"] = (
            final_info["has_audio"]
        )

        report["final_manifest"] = (
            final_package["manifest_path"]
        )

        report["status"] = "success"

        notify(
            "completed",
            "Educational video generated successfully.",
            100,
        )

    except Exception as error:

        report["status"] = "failed"

        report["failed_stage"] = current_stage

        report["error"] = str(error)

        report["error_type"] = (
            type(error).__name__
        )

        error_path = run_dir / "error.log"

        error_path.write_text(
            traceback.format_exc(),
            encoding="utf-8",
        )

        report["error_log"] = str(error_path)

        print(
            f"[PIPELINE] Failed at {current_stage}: "
            f"{error}",
            flush=True,
        )

    finally:

        report["total_execution_seconds"] = round(
            time.perf_counter() - start_time,
            3,
        )

        save_json(
            report,
            report_path,
        )

    print(
        "[PIPELINE] Report:",
        report_path,
        flush=True,
    )

    return report
