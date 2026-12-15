
from copy import deepcopy
import hashlib
import json

from stem_engine.automatic_visual_selector import (
    select_package_visuals
)

from animation_engine.scientific_router import (
    select_scientific_route
)


OPTIONAL_ROLES = {
    "intro",
    "introduction",
    "summary",
    "recap"
}

DIAGRAM_ENGINES = {
    "existing_scientific",
    "reusable_diagram",
    "generalized_scientific",
    "computed_engineering",
    "mechanism",
    "structured_dynamic",
    "transformation",
    "visual_objects",
    "connected_system",
    "existing_component"
}


def narration_fingerprint(scene):

    return hashlib.sha256(
        scene.get("narration", "").encode("utf-8")
    ).hexdigest()


def build_visual_plan(package):

    original = deepcopy(package)

    report = select_package_visuals(package)

    selections = {
        item["scene_number"]: item
        for item in report["scenes"]
    }

    plans = []

    for scene in package.get("scenes", []):

        number = scene["scene_number"]

        selection = selections[number]

        role = scene.get("role", "")

        required = role not in OPTIONAL_ROLES

        engine = selection["engine"]

        kind = selection.get("kind")

        route = scene.get("scientific_route") or {}

        candidate_route = None

        if (
            required
            and engine == "fallback"
            and not route.get("scientific_animation")
            and not scene.get("action_narration_ready")
            and len(scene.get("narration_segments") or []) <= 1
            and package.get("requested_dimension") != "3d"
        ):

            candidate = select_scientific_route(
                package["topic"],
                scene_role=role,
                scene_title=scene.get("scene_title", ""),
                level=package.get("level", "beginner"),
                dimension=package.get(
                    "requested_dimension", "auto"
                )
            )

            if candidate.get("scientific_animation"):

                candidate_route = candidate

        plans.append({
            "scene_number": number,
            "scene_title": scene.get("scene_title"),
            "role": role,
            "visual_required": required,
            "selected_engine": engine,
            "visual_kind": kind,
            "visual_payload": selection.get(
                "visual_payload"
            ),
            "scientific_route_candidate": candidate_route,
            "diagram_candidate": (
                engine in DIAGRAM_ENGINES
            ),
            "narration_fingerprint":
                narration_fingerprint(scene),
            "duration_seconds": scene.get(
                "duration_seconds"
            ),
            "render_verified": False,
            "semantic_alignment_verified": False
        })

    important = [
        item for item in plans
        if item["visual_required"]
    ]

    supported = [
        item for item in important
        if item["diagram_candidate"]
    ]

    missing = [
        item["scene_number"]
        for item in important
        if not item["diagram_candidate"]
    ]

    if package != original:

        raise RuntimeError(
            "Visual planner modified original content."
        )

    return {
        "version": "unified_visual_plan_v1",
        "topic": package.get("topic"),
        "scenes": plans,
        "total_scenes": len(plans),
        "important_scenes": len(important),
        "diagram_candidates": len(supported),
        "candidate_coverage": (
            round(
                100 * len(supported) / len(important),
                2
            )
            if important else None
        ),
        "improvement_scenes": missing,
        "scientific_route_candidates": [
            item["scene_number"]
            for item in plans
            if item["scientific_route_candidate"]
        ],
        "additional_ai_calls": 0,
        "render_verified": False
    }


def validate_visual_plan(package, plan):

    scenes = package.get("scenes", [])

    entries = plan.get("scenes", [])

    if len(scenes) != len(entries):

        raise ValueError(
            "Visual plan scene count mismatch."
        )

    for scene, entry in zip(scenes, entries):

        if scene["scene_number"] != entry["scene_number"]:

            raise ValueError(
                "Visual plan scene order mismatch."
            )

        if (
            narration_fingerprint(scene)
            != entry["narration_fingerprint"]
        ):

            raise ValueError(
                "Visual plan is outdated after narration change."
            )

        if (
            scene.get("duration_seconds")
            != entry.get("duration_seconds")
        ):

            raise ValueError(
                "Visual plan is outdated after timing change."
            )

    return True


def attach_visual_plan(package):

    result = deepcopy(package)

    plan = build_visual_plan(result)

    validate_visual_plan(result, plan)

    result["unified_visual_plan"] = plan

    return result


# EXECUTION_ALIGNED_VISUAL_PLAN_A14

_previous_a14_visual_plan = build_visual_plan


def build_visual_plan(package):

    from animation_engine.unified_visual_executor import (
        scientific_recovery_candidate
    )

    original = deepcopy(package)

    report = _previous_a14_visual_plan(package)

    strong_engines = {
        "reusable_diagram",
        "computed_engineering",
        "generalized_scientific",
        "mechanism",
        "visual_objects",
        "connected_system"
    }

    for scene, entry in zip(
        package.get("scenes", []),
        report["scenes"]
    ):

        engine = entry["selected_engine"]

        entry["diagram_candidate"] = (
            engine in strong_engines
        )

        entry["scientific_route_candidate"] = None

        route = scene.get("scientific_route") or {}

        if engine == "existing_scientific":

            entry["diagram_candidate"] = bool(
                route.get("scientific_animation")
            )

        if engine in ("fallback", "relationship"):

            candidate = scientific_recovery_candidate(
                package, scene
            )

            if candidate:

                entry["scientific_route_candidate"] = (
                    candidate
                )

                entry["planned_execution_engine"] = (
                    "scientific_recovery"
                )

                entry["diagram_candidate"] = True

        entry.setdefault(
            "planned_execution_engine",
            engine
        )

        entry["render_verified"] = False
        entry["semantic_alignment_verified"] = False

    important = [
        item for item in report["scenes"]
        if item["visual_required"]
    ]

    supported = [
        item for item in important
        if item["diagram_candidate"]
    ]

    report.update({
        "version": "execution_aligned_a14",

        "diagram_candidates": len(supported),

        "candidate_coverage": (
            round(
                100 * len(supported) / len(important),
                2
            )
            if important else None
        ),

        "improvement_scenes": [
            item["scene_number"]
            for item in important
            if not item["diagram_candidate"]
        ],

        "scientific_route_candidates": [
            item["scene_number"]
            for item in report["scenes"]
            if item["scientific_route_candidate"]
        ],

        "render_verified": False
    })

    if package != original:

        raise RuntimeError(
            "Visual planning modified source content."
        )

    return report

