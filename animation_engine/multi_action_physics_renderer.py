# LATEX_FREE_PHYSICS_NUMBERS_V1

"""
Shared action-synchronized physics renderer.

Physical simulation time is independent of
narration playback time.
"""

import math
import numpy as np

from manim import (
    VGroup,
    Text,
    Dot,
    Line,
    Arrow,
    VMobject,
    DashedLine,
    ValueTracker,
    FadeIn,
    Transform,
    UpdateFromFunc,
    config,
    UP,
    DOWN,
    LEFT,
    RIGHT,
    WHITE,
    BLUE_B,
    GREY,
    YELLOW,
    GREEN,
    RED,
    linear,
)

from stem_engine.physics_action_planner import (
    build_physics_action_plan,
    PHYSICS_MODEL_MAP,
)

from stem_engine.action_timeline import (
    validate_action_timeline,
)

from animation_engine.visual_objects.physics_simulation import (
    get_simulation_state,
)

from animation_engine.multi_action_render_context import (
    MultiActionRenderContext,
)


MODEL_TITLES = {
    "free_fall": "Free Fall",
    "projectile_motion": "Projectile Motion",
    "circular_motion": "Circular Motion",
    "pendulum": "Simple Pendulum",
}


ACTION_LABELS = {
    "initial_position": "Initial Position",
    "release": "Release",
    "acceleration": "Gravitational Acceleration",
    "impact": "Ground Contact",
    "launch": "Projectile Launch",
    "ascent": "Upward Motion",
    "maximum_height": "Maximum Height",
    "descent": "Downward Motion",
    "landing": "Landing",
    "rotation": "Circular Movement",
    "centripetal_acceleration": "Centripetal Acceleration",
    "final_position": "Motion Summary",
    "initial_displacement": "Initial Displacement",
    "equilibrium": "Equilibrium Position",
    "oscillation": "Repeated Oscillation",
}


def render_multi_action_physics(
    scene,
    model,
    timeline,
    parameters=None,
):

    if model not in PHYSICS_MODEL_MAP:
        raise ValueError("Unsupported physics model.")

    validate_action_timeline(timeline)

    if abs(config.frame_rate - timeline["fps"]) > 0.001:
        raise ValueError("Renderer FPS mismatch.")

    if parameters is None:

        from animation_engine.specialized_scene_renderer import (
            PHYSICS_PARAMETERS,
        )

        parameters = PHYSICS_PARAMETERS[
            PHYSICS_MODEL_MAP[model]
        ].copy()

    plan = build_physics_action_plan(
        model,
        parameters,
    )

    simulation = plan["simulation"]
    actions = plan["actions"]

    expected_ids = [
        item["action_id"]
        for item in actions
    ]

    actual_ids = [
        item["action_id"]
        for item in timeline["actions"]
    ]

    if expected_ids != actual_ids:
        raise ValueError("Physics action sequence mismatch.")

    context = MultiActionRenderContext(
        scene,
        timeline,
    )

    # =====================================
    # 1. Safe vertical layout
    # =====================================

    width = config.frame_width
    height = config.frame_height

    def fitted_text(
        content,
        size=26,
        color=WHITE,
    ):

        text = Text(
            content,
            font_size=size,
            color=color,
        )

        if text.width > width * 0.88:
            text.scale_to_fit_width(width * 0.88)

        return text

    title = fitted_text(
        MODEL_TITLES[model],
        36,
        BLUE_B,
    )

    title.to_edge(UP, buff=0.35)

    stage = fitted_text(
        ACTION_LABELS[expected_ids[0]],
        25,
        YELLOW,
    )

    stage.move_to(
        UP * height * 0.34
    )

    footer = fitted_text(
        "Physical time shown | Playback adjusted",
        17,
        GREY,
    )

    footer.to_edge(DOWN, buff=0.25)

    # =====================================
    # 2. Map physical coordinates to screen
    # =====================================

    points = np.asarray(
        simulation["points"],
        dtype=float,
    )

    layout_points = points.copy()

    if model in (
        "circular_motion",
        "pendulum",
    ):

        layout_points = np.vstack([
            layout_points,
            [0.0, 0.0],
        ])

    minimum = layout_points.min(axis=0)
    maximum = layout_points.max(axis=0)

    span = maximum - minimum

    center = (minimum + maximum) / 2

    scale = min(
        width * 0.65 / max(span[0], 0.001),
        height * 0.38 / max(span[1], 0.001),
    )

    def screen_point(position):

        point = (
            np.asarray(position, dtype=float)
            - center
        ) * scale

        return np.array([
            point[0],
            point[1] + 0.1,
            0.0,
        ])

    path = VMobject(
        color=BLUE_B,
        stroke_width=2,
    )

    path.set_points_as_corners([
        screen_point(point)
        for point in points
    ])

    path.set_stroke(opacity=0.55)

    background = VGroup(path)

    if model in (
        "free_fall",
        "projectile_motion",
    ):

        ground_y = screen_point(
            [0.0, 0.0]
        )[1]

        ground = Line(
            [-width * 0.40, ground_y, 0],
            [width * 0.40, ground_y, 0],
            color=GREY,
            stroke_width=3,
        )

        background.add(ground)

    elif model == "circular_motion":

        center_dot = Dot(
            screen_point([0.0, 0.0]),
            radius=0.045,
            color=WHITE,
        )

        background.add(center_dot)

    else:

        pivot = screen_point([0.0, 0.0])

        support = Line(
            pivot + LEFT * 0.3,
            pivot + RIGHT * 0.3,
            color=WHITE,
            stroke_width=4,
        )

        equilibrium_line = DashedLine(
            pivot,
            screen_point([
                0.0,
                -simulation["parameters"]["length"],
            ]),
            color=GREY,
        )

        background.add(
            support,
            equilibrium_line,
        )

    # =====================================
    # 3. Dynamic simulation objects
    # =====================================

    clock = ValueTracker(0.0)

    initial = get_simulation_state(
        simulation,
        0.0,
    )

    ball = Dot(
        screen_point(initial["position"]),
        radius=0.105,
        color=YELLOW,
    )

    def current_state():

        return get_simulation_state(
            simulation,
            clock.get_value(),
        )

    def update_ball(mobject):

        state = current_state()

        mobject.move_to(
            screen_point(state["position"])
        )

    ball.add_updater(update_ball)

    def vector_arrow(
        position,
        vector,
        color,
        length=0.55,
    ):

        start = screen_point(position)

        vector = np.asarray(
            vector,
            dtype=float,
        )

        magnitude = np.linalg.norm(vector)

        if magnitude < 1e-8:

            arrow = Arrow(
                start,
                start + RIGHT * 0.01,
                buff=0,
                color=color,
            )

            arrow.set_opacity(0)

            return arrow

        direction = vector / magnitude

        end = start + np.array([
            direction[0],
            direction[1],
            0,
        ]) * length

        return Arrow(
            start,
            end,
            buff=0,
            color=color,
            stroke_width=3,
            max_tip_length_to_length_ratio=0.25,
        )

    velocity = vector_arrow(
        initial["position"],
        initial["velocity"],
        GREEN,
    )

    def update_velocity(mobject):

        state = current_state()

        mobject.become(
            vector_arrow(
                state["position"],
                state["velocity"],
                GREEN,
            )
        )

    velocity.add_updater(update_velocity)

    def acceleration_vector(state):

        if model == "circular_motion":

            return [
                -state["position"][0],
                -state["position"][1],
            ]

        return [0.0, -1.0]

    acceleration = vector_arrow(
        initial["position"],
        acceleration_vector(initial),
        RED,
        length=0.45,
    )

    def update_acceleration(mobject):

        state = current_state()

        mobject.become(
            vector_arrow(
                state["position"],
                acceleration_vector(state),
                RED,
                length=0.45,
            )
        )

    acceleration.add_updater(
        update_acceleration
    )

    dynamic_objects = VGroup(
        ball,
        velocity,
        acceleration,
    )

    if model == "pendulum":

        rod = Line(
            screen_point([0.0, 0.0]),
            screen_point(initial["position"]),
            color=WHITE,
            stroke_width=3,
        )

        def update_rod(mobject):

            state = current_state()

            mobject.put_start_and_end_on(
                screen_point([0.0, 0.0]),
                screen_point(state["position"]),
            )

        rod.add_updater(update_rod)

        dynamic_objects.add_to_back(rod)

    # =====================================
    # 4. Physical measurement display
    # =====================================

    from manim import DecimalNumber

    time_value = DecimalNumber(
        0,
        num_decimal_places=2,
        font_size=23,
        color=WHITE,
    mob_class=Text, )

    speed_value = DecimalNumber(
        initial["speed"],
        num_decimal_places=2,
        font_size=23,
        color=GREEN,
    mob_class=Text, )

    time_label = fitted_text(
        "Time (s):",
        23,
    )

    speed_label = fitted_text(
        "Speed (m/s):",
        23,
    )

    time_row = VGroup(
        time_label,
        time_value,
    ).arrange(RIGHT, buff=0.15)

    speed_row = VGroup(
        speed_label,
        speed_value,
    ).arrange(RIGHT, buff=0.15)

    measurements = VGroup(
        time_row,
        speed_row,
    ).arrange(
        DOWN,
        buff=0.16,
        aligned_edge=LEFT,
    )

    measurements.move_to(
        DOWN * height * 0.30
    )

    time_anchor = time_value.get_left().copy()
    speed_anchor = speed_value.get_left().copy()

    def update_time(mobject):

        mobject.set_value(
            clock.get_value()
        )

        mobject.shift(
            time_anchor - mobject.get_left()
        )

    def update_speed(mobject):

        mobject.set_value(
            current_state()["speed"]
        )

        mobject.shift(
            speed_anchor - mobject.get_left()
        )

    time_value.add_updater(update_time)
    speed_value.add_updater(update_speed)

    red_label = (
        "Inward acceleration"
        if model == "circular_motion"
        else "Gravity direction"
    )

    legend = VGroup(
        fitted_text("Green: Velocity direction", 17, GREEN),
        fitted_text("Red: " + red_label, 17, RED),
    ).arrange(DOWN, buff=0.08)

    legend.move_to(
        DOWN * height * 0.39
    )

    scene.add(
        title,
        footer,
        stage,
        background,
        dynamic_objects,
        measurements,
        legend,
    )

    # =====================================
    # 5. Narration-linked scientific actions
    # =====================================

    physical_reports = []

    for action in actions:

        action_id = action["action_id"]

        start = action["physical_start_time"]
        end = action["physical_end_time"]

        if abs(clock.get_value() - start) > 1e-7:
            raise ValueError(
                "Physical action continuity mismatch."
            )

        target_label = fitted_text(
            ACTION_LABELS[action_id],
            25,
            YELLOW,
        )

        target_label.move_to(stage)

        context.begin_action(
            action_id,
            [1, 4],
        )

        context.execute_movement(
            Transform(stage, target_label)
        )

        if end > start:

            context.execute_movement(
                clock.animate(
                    rate_func=linear
                ).set_value(end)
            )

        else:

            context.execute_movement()

        context.finish_action()

        state = current_state()

        if abs(state["time"] - end) > 1e-7:
            raise ValueError(
                "Physical endpoint mismatch."
            )

        physical_reports.append({
            "action_id": action_id,
            "physical_start_time": start,
            "physical_end_time": end,
            "actual_physical_end_time": state["time"],
            "end_position": state["position"],
            "end_speed": state["speed"],
        })

    synchronization = (
        context.get_synchronization_report()
    )

    final_state = current_state()

    if abs(
        final_state["time"]
        - plan["physical_duration_seconds"]
    ) > 1e-7:

        raise ValueError(
            "Incomplete physical simulation."
        )

    for mobject in (
        ball,
        velocity,
        acceleration,
        time_value,
        speed_value,
    ):

        mobject.clear_updaters()

    if model == "pendulum":
        rod.clear_updaters()

    return {
        "status": "physics_animation_rendered",
        "model": model,
        "parameters": simulation["parameters"],
        "physical_duration_seconds": (
            plan["physical_duration_seconds"]
        ),
        "playback_duration_seconds": (
            timeline["animation_duration"]
        ),
        "physical_action_reports": physical_reports,
        "final_physical_state": final_state,
        "physical_endpoint_validated": True,
        "action_synchronization_report": synchronization,
        "data_source": "python_calculation",
        "additional_ai_calls": 0,
    }
