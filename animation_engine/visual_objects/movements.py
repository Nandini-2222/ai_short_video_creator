
import math

from manim import (
    Dot,
    Line,
    Arrow,
    FadeIn,
    FadeOut,
    GrowArrow,
    MoveAlongPath,
    linear,
    config,
)


def build_object_lookup(composition):

    return {
        item["object_id"]: item
        for item in composition["objects"]
    }


def resolve_object_part(
    lookup,
    object_id,
    part=None,
):

    if object_id not in lookup:

        raise ValueError(
            f"Unknown object: {object_id}"
        )

    item = lookup[object_id]

    if part is None:

        return item["group"]

    if part not in item["parts"]:

        raise ValueError(
            f"Unknown part: {object_id}.{part}"
        )

    return item["parts"][part]


def resolve_point(
    lookup,
    object_id,
    part=None,
    point="center",
):

    mob = resolve_object_part(
        lookup,
        object_id,
        part,
    )

    if point == "top":

        return mob.get_top()

    if point == "bottom":

        return mob.get_bottom()

    if point == "center":

        return mob.get_center()

    raise ValueError(
        f"Unsupported anchor point: {point}"
    )


def validate_relationship(
    relationship,
    lookup,
):

    resolve_object_part(
        lookup,
        relationship["source"],
    )

    resolve_object_part(
        lookup,
        relationship.get(
            "source_anchor",
            relationship["source"],
        ),
        relationship.get("source_part"),
    )

    resolve_object_part(
        lookup,
        relationship["target"],
        relationship.get("target_part"),
    )

    supported_movements = {
        "particle_flow",
        "move_to_target",
    }

    if (
        relationship["movement"]
        not in supported_movements
    ):

        raise ValueError(
            "Unsupported movement."
        )


def execute_relationship(
    scene,
    relationship,
    lookup,
    duration,
):

    validate_relationship(
        relationship,
        lookup,
    )

    fps = float(config.frame_rate)

    frames = round(duration * fps)

    if frames < 3:

        raise ValueError(
            "Movement requires at least three frames."
        )

    reveal_frames = max(
        1, round(frames * 0.15)
    )

    exit_frames = max(
        1, round(frames * 0.15)
    )

    move_frames = (
        frames - reveal_frames - exit_frames
    )

    source_id = relationship["source"]

    source_anchor = relationship.get(
        "source_anchor",
        source_id,
    )

    start = resolve_point(
        lookup,
        source_anchor,
        relationship.get("source_part"),
    )

    end = resolve_point(
        lookup,
        relationship["target"],
        relationship.get("target_part"),
        relationship.get(
            "target_point", "center"
        ),
    )

    color = relationship.get(
        "color", "#FFFFFF"
    )

    movement = relationship["movement"]

    if movement == "particle_flow":

        moving_object = Dot(
            start,
            radius=0.065,
            color=color,
        )

    else:

        # Move a copy to preserve the original
        # educational composition and labels.

        moving_object = (
            lookup[source_id]["group"].copy()
        )

        if moving_object.width > 0.40:

            moving_object.scale_to_fit_width(
                0.40
            )

        moving_object.move_to(start)

    path = Line(start, end)

    arrow = Arrow(
        start,
        end,
        buff=0.03,
        color=color,
        stroke_width=2,
    )

    scene.play(
        GrowArrow(arrow),
        FadeIn(moving_object),
        run_time=reveal_frames / fps,
    )

    scene.play(
        MoveAlongPath(
            moving_object,
            path,
        ),
        run_time=move_frames / fps,
        rate_func=linear,
    )

    scene.play(
        FadeOut(moving_object),
        FadeOut(arrow),
        run_time=exit_frames / fps,
    )

    print(
        "[MOVEMENT]",
        relationship["rule_id"],
        "|",
        round(frames / fps, 3),
        "seconds",
    )


def animate_relationships(
    scene,
    composition,
    relationships,
    total_duration,
):

    if (
        not math.isfinite(total_duration)
        or total_duration <= 0
    ):

        raise ValueError(
            "Invalid animation duration."
        )

    lookup = build_object_lookup(
        composition
    )

    fps = float(config.frame_rate)

    total_frames = round(
        total_duration * fps
    )

    if total_frames < 1:

        raise ValueError(
            "Duration is shorter than one frame."
        )

    if not relationships:

        scene.wait(total_frames / fps)

        return {
            "status": "no_movements",
            "movement_count": 0,
        }

    for relationship in relationships:

        validate_relationship(
            relationship,
            lookup,
        )

    count = len(relationships)

    if total_frames < count * 3:

        raise ValueError(
            "Insufficient time for all movements."
        )

    origin = scene.renderer.time

    for index, relationship in enumerate(
        relationships
    ):

        # Allocate time using cumulative
        # frame boundaries.

        target_end = origin + (
            round(
                total_frames * (index + 1) / count
            ) / fps
        )

        remaining_frames = round(
            (target_end - scene.renderer.time)
            * fps
        )

        execute_relationship(
            scene,
            relationship,
            lookup,
            remaining_frames / fps,
        )

    return {
        "status": "movements_completed",
        "movement_count": count,
        "rendered_duration": round(
            scene.renderer.time - origin,
            6,
        ),
        "additional_ai_calls": 0,
    }
