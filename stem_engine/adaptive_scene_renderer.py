import json
import math
import os
import subprocess
import sys

from copy import deepcopy
from pathlib import Path
from fractions import Fraction
from uuid import uuid4

from .path_manager import (
    allocate_render_directory,
)

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
)

from .adaptive_video_assembly import (
    probe_media,
    run_command,
)

from animation_engine.scientific_router import (
    build_scientific_scene_routes,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RENDERER_FILE = (
    PROJECT_ROOT
    / "animation_engine"
    / "educational_scene_renderer.py"
)

SCIENTIFIC_RENDERER_FILE = (
    PROJECT_ROOT
    / "animation_engine"
    / "adaptive_scientific_renderer.py"
)

def resolve_scientific_routes(package):

    scenes = package["scenes"]

    grounding = package.get("scientific_grounding")

    stored_routes = [
        scene.get("scientific_route")
        for scene in scenes
    ]

    has_all_routes = all(
        isinstance(route, dict)
        for route in stored_routes
    )

    has_any_routes = any(
        route is not None
        for route in stored_routes
    )

    # Reuse routes selected before narration generation.

    if grounding is not None:

        if not has_all_routes:
            raise ValueError(
                "Grounded package is missing scientific routes."
            )

        report = deepcopy(
            grounding["routing_report"]
        )

        if report["routes"] != stored_routes:
            raise ValueError(
                "Stored routes do not match the grounding report."
            )

        routing_source = "preserved_grounding"

    elif has_all_routes:

        report = {
            "status": "scientific_routes_ready",
            "topic": package["topic"],
            "scene_count": len(scenes),
            "routes": deepcopy(stored_routes),
            "additional_ai_calls": 0,
        }

        routing_source = "preserved_scene_routes"

    elif has_any_routes:

        raise ValueError(
            "Incomplete scientific routing metadata."
        )

    else:

        # Backward compatibility with older packages.

        report = build_scientific_scene_routes(
            package
        )

        routing_source = "legacy_route_selection"

    routes = report["routes"]

    if report["topic"] != package["topic"]:
        raise ValueError("Scientific route topic mismatch.")

    if len(routes) != len(scenes):
        raise ValueError("Scientific route count mismatch.")

    if report["scene_count"] != len(scenes):
        raise ValueError("Invalid routing report scene count.")

    valid_routes = {
        "generalized_2d": "2d",
        "scientific_2d": "2d",
        "specialized_2d": "2d",
        "specialized_3d": "3d",
    }

    for scene, route in zip(scenes, routes):

        number = scene["scene_number"]

        if route["scene_number"] != number:
            raise ValueError(
                f"Scientific route order mismatch: {number}"
            )

        route_type = route["route_type"]

        if route_type not in valid_routes:
            raise ValueError(
                f"Unsupported route: {route_type}"
            )

        if (
            route["selected_dimension"]
            != valid_routes[route_type]
        ):
            raise ValueError(
                f"Dimension mismatch in scene {number}."
            )

        expected_scientific = (
            route_type != "generalized_2d"
        )

        if route["scientific_animation"] is not expected_scientific:
            raise ValueError(
                f"Invalid scientific flag in scene {number}."
            )

        duration = float(
            scene["duration_seconds"]
        )

        if not math.isfinite(duration) or duration <= 0:
            raise ValueError(
                f"Invalid duration in scene {number}."
            )

        if expected_scientific:

            if not route.get("engine") or not route.get("model"):
                raise ValueError(
                    f"Missing scientific model in scene {number}."
                )

            # Avoid excessively compressed demonstrations.

            if duration < 6.0:

                raise ValueError(
                    f"Scene {number} requires at least "
                    "6 seconds of narration for a readable "
                    "scientific demonstration. "
                    "Expand narration before rendering."
                )

    report["scientific_scene_count"] = sum(
        route["scientific_animation"]
        for route in routes
    )

    report["routing_source"] = routing_source

    report["additional_ai_calls"] = 0

    return report

def render_adaptive_scenes(
    package,
    output_dir=None,
    progress_callback=None,
    computational_review_approved=False,
):

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_voice_ready":
        raise ValueError(
            "Adaptive voice-ready package required."
        )

    result = deepcopy(package)

    scenes = result["scenes"]
    count = len(scenes)

        # Preserve scientific routes selected before
    # narration generation.

    routing_report = resolve_scientific_routes(
        result
    )

    for scene, route in zip(
        scenes,
        routing_report["routes"],
    ):

        scene["scientific_route"] = deepcopy(
            route
        )

    result["scientific_routing_report"] = (
        routing_report
    )

    print(
        "[SCIENTIFIC ROUTING] Source:",
        routing_report["routing_source"],
        flush=True,
    )

    print(
        "[SCIENTIFIC ROUTING] Selected scenes:",
        routing_report["scientific_scene_count"],
        flush=True,
    )

    # Match the existing renderer configuration.

    width = 720
    height = 1280
    fps = 30

    if output_dir is None:
        output_dir = (
            Path.home() / "adaptive_renders"
        )

    run_dir = allocate_render_directory(
        output_dir
    )

    media_dir = run_dir / "media"

    package_path = (
        run_dir / "voice_ready_package.json"
    )

    package_path.write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    from .production_mechanism_bridge import production_candidates
    candidates = production_candidates(result) if computational_review_approved else {}
    visual_paths = []
    render_manifest = []

    # PHASE22A_EXECUTION_VALIDATION
    from .renderer_execution_guard import (
        mechanism_requirements,
        verify_mechanism_execution,
    )

    execution_manifest = []

    print(
        "[ADAPTIVE RENDERER] Topic:",
        result["topic"],
        flush=True,
    )

    print(
        "[ADAPTIVE RENDERER] Scenes:",
        count,
        flush=True,
    )

    for index, scene in enumerate(
        scenes,
        start=1,
    ):

        if scene["scene_number"] != index:
            raise ValueError(
                "Invalid scene order."
            )

        if scene.get("voice_status") != "ready":
            raise ValueError(
                f"Scene {index} voice not ready."
            )

        if not scene.get("instruction_validated"):
            raise ValueError(
                f"Scene {index} instruction not validated."
            )

        route = scene["scientific_route"]

        route_type = route["route_type"]

        if route["scene_number"] != index:
            raise RuntimeError(
                f"Scientific route mismatch in scene {index}."
            )

        if route_type == "generalized_2d":

            renderer_file = RENDERER_FILE

            renderer_class = (
                "EducationalSceneRenderer"
            )

        elif route_type in (
            "scientific_2d",
            "specialized_2d",
        ):

            renderer_file = SCIENTIFIC_RENDERER_FILE

            renderer_class = (
                "AdaptiveScientific2DRenderer"
            )

        elif route_type == "specialized_3d":

            renderer_file = SCIENTIFIC_RENDERER_FILE

            renderer_class = (
                "AdaptiveScientific3DRenderer"
            )

        else:

            raise ValueError(
                f"Unsupported animation route: {route_type}"
            )

        if not renderer_file.is_file():

            raise FileNotFoundError(
                renderer_file
            )

        target_duration = float(
            scene["duration_seconds"]
        )

        if (
            not math.isfinite(target_duration)
            or target_duration <= 0
        ):
            raise ValueError(
                f"Invalid duration for scene {index}."
            )

        name = f"adaptive_scene_{index:02d}"

        env = os.environ.copy()

        env["EDUCATIONAL_SCENE_FILE"] = str(
            package_path
        )

        env["EDUCATIONAL_SCENE_NUMBER"] = str(
            index
        )

        env["PYTHONIOENCODING"] = "utf-8"

        action_ready = bool(
            scene.get("action_narration_ready")
        )

        action_report_path = (
            run_dir / f"scene_{index:02d}_action_report.json"
        )

        env["EDUCATIONAL_ACTION_REPORT"] = str(
            action_report_path
        )

        candidate = candidates.get(str(index))
        if candidate is not None:
            if action_ready or route_type != "generalized_2d":
                raise RuntimeError("Unsafe computational override")
            renderer_file = PROJECT_ROOT / "animation_engine" / "scientific_mechanism_renderer.py"
            renderer_class = candidate["computation"]["renderer"]
            model_path = run_dir / f"mechanism_{index:02d}.json"
            model_path.write_text(json.dumps(candidate["computation"], allow_nan=False), encoding="utf-8")
            env["STEM_MECHANISM_RESULTS"] = str(model_path.resolve())
            env["STEM_MECHANISM_DURATION"] = str(target_duration)
            print("[COMPUTATIONAL OVERRIDE]", index, renderer_class, flush=True)

        expected_mechanism = None

        if (
            route_type == "generalized_2d"
            and candidate is None
        ):
            expected_mechanism = mechanism_requirements(
                scene, result
            )

        command = [
            sys.executable,
            "-m",
            "manim",
            "--disable_caching",
            "--media_dir",
            str(media_dir),
            "-r",
            f"{width},{height}",
            "--fps",
            str(fps),
            "-o",
            name,
            str(renderer_file),
            renderer_class,
        ]

        print(
            f"[RENDERING] Scene {index}/{count}"
            f" | Route: {route_type}"
            f" | Model: {route.get('model')}"
            f" | Renderer: {renderer_class}",
            flush=True,
        )

        log_path = (
            run_dir / f"scene_{index:02d}_render.log"
        )

        with log_path.open(
            "w",
            encoding="utf-8",
        ) as log_file:

            process = subprocess.run(
                command,
                cwd=str(PROJECT_ROOT),
                env=env,
                stdout=log_file,
                stderr=subprocess.STDOUT,
                timeout=900,
            )

        if process.returncode != 0:

            error_log = log_path.read_text(
                encoding="utf-8",
                errors="replace",
            )

            raise RuntimeError(
                f"Scene {index} rendering failed.\n"
                f"{error_log[-6000:]}"
            )

        execution_log = log_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

        execution = verify_mechanism_execution(
            index,
            expected_mechanism,
            execution_log
        )

        execution["renderer_class"] = renderer_class
        execution["route_type"] = route_type
        execution["log_path"] = str(log_path)

        execution_manifest.append(execution)

        scene["renderer_execution"] = execution

        print(
            "[RENDER EXECUTION]",
            index,
            execution,
            flush=True
        )

        matches = [
            path
            for path in media_dir.rglob(
                f"{name}.mp4"
            )
            if "partial_movie_files" not in path.parts
        ]

        if len(matches) != 1:
            raise RuntimeError(
                f"Expected one video for scene {index}, "
                f"found {len(matches)}."
            )

        video_path = matches[0].resolve()

        media = probe_media(video_path)

        video = next(
            (
                stream
                for stream in media["streams"]
                if stream["codec_type"] == "video"
            ),
            None,
        )

        if video is None:
            raise RuntimeError(
                f"No video stream in scene {index}."
            )

        if any(
            stream["codec_type"] == "audio"
            for stream in media["streams"]
        ):
            raise RuntimeError(
                f"Unexpected audio in scene {index}."
            )

        if (
            video["width"] != width
            or video["height"] != height
        ):
            raise RuntimeError(
                f"Resolution mismatch in scene {index}."
            )

        actual_fps = float(
            Fraction(video["r_frame_rate"])
        )

        if abs(actual_fps - fps) > 0.01:
            raise RuntimeError(
                f"FPS mismatch in scene {index}."
            )

        actual_duration = float(
            video.get("duration")
            or media["format"]["duration"]
        )

        if (
            not math.isfinite(actual_duration)
            or actual_duration <= 0
        ):
            raise RuntimeError(
                f"Invalid rendered duration in scene {index}."
            )

        difference = abs(
            actual_duration - target_duration
        )

        original_rendered_duration = actual_duration

        duration_normalized = False

        if action_ready:

            if not action_report_path.is_file():
                raise RuntimeError(
                    "Action synchronization report missing."
                )

            sync_report = json.loads(
                action_report_path.read_text(
                    encoding="utf-8"
                )
            )

            timeline = scene["action_timeline"]

            if (
                sync_report["status"]
                != "action_rendering_completed"
            ):
                raise RuntimeError("Action rendering incomplete.")

            if (
                sync_report["action_count"]
                != timeline["action_count"]
            ):
                raise RuntimeError("Action count mismatch.")

            if (
                sync_report["maximum_boundary_error_frames"]
                > 1
            ):
                raise RuntimeError("Action boundary mismatch.")

            expected_frames = timeline["total_frames"]

            if sync_report["expected_frames"] != expected_frames:
                raise RuntimeError("Timeline frame mismatch.")

            if abs(
                sync_report["actual_frames"] - expected_frames
            ) > 1:
                raise RuntimeError("Renderer frame mismatch.")

            if int(video["nb_frames"]) != expected_frames:
                raise RuntimeError("Encoded frame mismatch.")

            if difference > 1 / fps:
                raise RuntimeError("Action duration mismatch.")

            expected_actions = timeline["actions"]
            actual_actions = sync_report["actions"]

            if len(actual_actions) != len(expected_actions):
                raise RuntimeError("Action report length mismatch.")

            for expected, actual in zip(
                expected_actions,
                actual_actions,
            ):
                if actual["action_id"] != expected["action_id"]:
                    raise RuntimeError("Action order mismatch.")

                if abs(
                    actual["actual_start_frame"]
                    - expected["start_frame"]
                ) > 1:
                    raise RuntimeError("Action start mismatch.")

                if abs(
                    actual["actual_end_frame"]
                    - expected["end_frame"]
                ) > 1:
                    raise RuntimeError("Action end mismatch.")

            scene["action_synchronization_report"] = sync_report
            scene["action_rendering_verified"] = True

            print(
                "[ACTION VERIFIED]",
                index,
                "| Frames:", expected_frames,
                "| Actions:", sync_report["action_count"],
                flush=True,
            )

        if (
            not action_ready
            and difference > 0.15
        ):

            speed_factor = (
                target_duration / actual_duration
            )

            target_frames = round(
                target_duration * fps
            )

            normalized_path = (
                run_dir
                / f"scientific_normalized_{index:02d}.mp4"
            )

            print(
                f"[NORMALIZING SCIENTIFIC SCENE] {index}"
                f" | Original: {actual_duration:.3f}s"
                f" | Target: {target_duration:.3f}s",
                flush=True,
            )

            run_command([
                "ffmpeg",
                "-y",
                "-i",
                str(video_path),
                "-vf",
                (
                    f"setpts={speed_factor:.10f}*PTS,"
                    f"fps={fps},"
                    "tpad=stop_mode=clone:stop_duration=1"
                ),
                "-frames:v",
                str(target_frames),
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "18",
                "-pix_fmt",
                "yuv420p",
                str(normalized_path),
            ])

            video_path = normalized_path.resolve()

            normalized_media = probe_media(video_path)

            normalized_video = next(
                (
                    stream
                    for stream in normalized_media["streams"]
                    if stream["codec_type"] == "video"
                ),
                None,
            )

            if normalized_video is None:
                raise RuntimeError(
                    "Normalized video stream missing."
                )

            if (
                normalized_video["width"] != width
                or normalized_video["height"] != height
            ):
                raise RuntimeError(
                    "Normalized resolution mismatch."
                )

            if abs(
                float(
                    Fraction(
                        normalized_video["r_frame_rate"]
                    )
                ) - fps
            ) > 0.01:
                raise RuntimeError(
                    "Normalized FPS mismatch."
                )

            actual_duration = float(
                normalized_video.get("duration")
                or normalized_media["format"]["duration"]
            )

            if (
                not math.isfinite(actual_duration)
                or actual_duration <= 0
            ):
                raise RuntimeError(
                    "Invalid normalized duration."
                )

            difference = abs(
                actual_duration - target_duration
            )

            duration_normalized = True

        if difference > 0.15:
            raise RuntimeError(
                f"Duration mismatch in scene {index}: "
                f"{difference:.3f} seconds."
            )

        scene.update({
            "video_path": str(video_path),
            "rendered_duration_seconds": actual_duration,
            "render_status": "ready",
            "executed_route": route_type,
            "executed_dimension": route["selected_dimension"],
            "renderer_class": renderer_class,
            "duration_normalized": duration_normalized,
        })

        visual_paths.append(str(video_path))

        render_manifest.append({
            "scene_number": index,
            "video_path": str(video_path),
            "target_duration": target_duration,
            "rendered_duration": actual_duration,
            "duration_difference": difference,
            "route_type": route_type,
            "engine": route.get("engine"),
            "model": route.get("model"),
            "dimension": route["selected_dimension"],
            "renderer_class": renderer_class,
            "computational_candidate": candidate,
            "original_rendered_duration": original_rendered_duration,
            "duration_normalized": duration_normalized,
            "width": width,
            "height": height,
            "fps": fps,
            "log_path": str(log_path),
            "action_rendering_verified": scene.get(
                "action_rendering_verified", False
            ),
            "action_synchronization_report": scene.get(
                "action_synchronization_report"
            ),
        })

        print(
            f"[COMPLETED] Scene {index}/{count} "
            f"| Difference: {difference:.4f}s",
            flush=True,
        )

        if progress_callback is not None:

            progress_callback({
                "stage": "animation",
                "completed_scenes": index,
                "total_scenes": count,
                "progress": index / count,
            })

    result.update({
        "rendering_completed": True,
        "visual_paths": visual_paths,
        "render_report": {
            "status": "completed",
            "scene_count": count,
            "width": width,
            "height": height,
            "fps": fps,
            "additional_ai_calls": 0,
            "scene_manifest": render_manifest,
            "renderer_execution_manifest":
                execution_manifest,
            "required_mechanisms_verified": all(
                item["execution_verified"] is True
                for item in execution_manifest
                if item["mechanism_required"]
            ),
        },
    })

    # Keep adaptive_voice_ready status because
    # the existing assembly module requires it.

    validate_adaptive_scene_package(result)

    manifest_path = (
        run_dir / "rendered_package.json"
    )

    result["render_manifest_path"] = str(
        manifest_path
    )

    manifest_path.write_text(
        json.dumps(
            result,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(
        "[ADAPTIVE RENDERER] All scenes completed.",
        flush=True,
    )

    print(
        "Manifest:",
        manifest_path,
        flush=True,
    )

    return result

# GENERALIZED_DURATION_NORMALIZATION_A19
