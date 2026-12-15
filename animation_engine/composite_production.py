"""Reviewed composite preview integration."""

import hashlib
import json
import math
import os
import wave

from copy import deepcopy
from pathlib import Path

from animation_engine.deterministic_visual_router import (
    select_deterministic_visual
)


def fingerprint(scene, plan, topic=""):

    payload = {
        "topic": topic,
        "scene_number": scene.get("scene_number"),
        "narration": scene.get("narration"),
        "display_content": scene.get("display_content"),
        "plan": plan
    }

    return hashlib.sha256(
        json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False
        ).encode("utf-8")
    ).hexdigest()


def measured_duration(scene):

    try:

        path = Path(scene["audio_path"])

        with wave.open(str(path), "rb") as audio:

            duration = (
                audio.getnframes()
                / audio.getframerate()
            )

        if math.isfinite(duration) and 6 <= duration <= 60:
            return duration

    except (
        KeyError, TypeError, ValueError,
        OSError, wave.Error, EOFError
    ):
        pass

    return None


def prepare_reviewed_preview(package, scene, approvals):

    if package.get("status") not in (
        "voice_ready", "adaptive_voice_ready"
    ):
        return None

    if package.get("requested_dimension") == "3d":
        return None

    if package.get("selected_dimension") == "3d":
        return None

    if scene.get("render_type") != "element_highlighting":
        return None

    duration = measured_duration(scene)

    if duration is None:
        return None

    try:

        stored = float(scene["duration_seconds"])

    except (KeyError, TypeError, ValueError):
        return None

    if not math.isfinite(stored):
        return None

    if abs(stored - duration) > 0.1:
        return None

    candidate_scene = deepcopy(scene)

    candidate_scene["duration_seconds"] = duration

    candidate = select_deterministic_visual(
        candidate_scene
    )

    if candidate.get("route") != "composite":
        return None

    plan = candidate["plan"]

    key = fingerprint(
        scene, plan, package.get("topic", "")
    )

    if key not in approvals:
        return None

    return {
        "plan": plan,
        "fingerprint": key,
        "duration": duration,
        "preview_only": True,
        "production_render_allowed": False
    }


def render_reviewed_composite(scene):

    if os.environ.get(
        "STEM_COMPOSITE_PREVIEW"
    ) != "1":
        return False

    approval_path = os.environ.get(
        "STEM_COMPOSITE_APPROVALS"
    )

    if not approval_path:
        return False

    try:

        approvals = json.loads(
            Path(approval_path).read_text(
                encoding="utf-8-sig"
            )
        )

        if not isinstance(approvals, list):
            return False

        candidate = prepare_reviewed_preview(
            scene.package,
            scene.scene_data,
            approvals
        )

    except (
        OSError, ValueError, TypeError, KeyError
    ):
        return False

    if candidate is None:
        return False

    from animation_engine.composite_motion import (
        render_composite_motion
    )

    from manim import config

    plan = deepcopy(candidate["plan"])

    available = min(
        scene.target_duration,
        candidate["duration"]
    ) - scene.renderer.time

    # Reserve frames for Manim rounding.
    available -= 0.5

    if available < 6:
        return False

    plan["duration"] = available

    render_composite_motion(scene, plan)

    print(
        "[COMPOSITE PREVIEW]",
        candidate["fingerprint"]
    )

    return True
