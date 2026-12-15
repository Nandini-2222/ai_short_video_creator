
import math
from xml.dom.minidom import Text
import numpy as np

from manim import *

from .registry import create_visual_object

from .physics_simulation import (
    prepare_physics_simulation,
    get_simulation_state,
)


MODEL_TITLES = {
    "free_fall": "Free Fall",
    "projectile": "Projectile Motion",
    "circular": "Circular Motion",
    "pendulum": "Simple Pendulum",
}


def make_text(
    content,
    font_size=24,
    color=WHITE,
    max_width=3.8,
):

    mob = Text(
        str(content),
        font_size=font_size,
        color=color,
    )

    if mob.width > max_width:

        mob.scale_to_fit_width(
            max_width
        )

    return mob


def create_coordinate_mapper(
    simulation,
    ball_radius=0.14,
):

    points = np.asarray(
        simulation["points"],
        dtype=float,
    )

    bounds = points.copy()

    model = simulation["model"]

    if model == "pendulum":

        bounds = np.vstack([
            bounds,
            [0, 0],
        ])

    elif model == "circular":

        radius = simulation[
            "parameters"
        ]["radius"]

        bounds = np.vstack([
            bounds,
            [-radius, -radius],
            [radius, radius],
        ])

    elif model in (
        "free_fall",
        "projectile",
    ):

        bounds = np.vstack([
            bounds,
            [0, 0],
        ])

    minimum = bounds.min(axis=0)
    maximum = bounds.max(axis=0)

    span = np.maximum(
        maximum - minimum,
        0.001,
    )

    center = (
        minimum + maximum
    ) / 2

    available_width = (
        float(config.frame_width) * 0.65
        - 2 * ball_radius
    )

    available_height = (
        float(config.frame_height) * 0.43
        - 2 * ball_radius
    )

    scale = min(
        available_width / span[0],
        available_height / span[1],
    )

    def map_point(point):

        point = np.asarray(
            point,
            dtype=float,
        )

        mapped = (
            point - center
        ) * scale

        return np.array([
            mapped[0],
            mapped[1] + 0.30,
            0.0,
        ])

    return map_point


def create_measurement(
    label,
    unit,
    position,
    color=WHITE,
):

    heading = make_text(
        label,
        font_size=18,
        color=GREY_B,
    )

    number = DecimalNumber(
        0,
        num_decimal_places=2,
        font_size=25,
        color=color,
        mob_class=Text,
    )

    unit_text = make_text(
        unit,
        font_size=17,
        color=color,
    )

    value_group = VGroup(
        number,
        unit_text,
    ).arrange(
        RIGHT,
        buff=0.08,
    )

    group = VGroup(
        heading,
        value_group,
    ).arrange(
        DOWN,
        aligned_edge=LEFT,
        buff=0.08,
    )

    group.move_to(position)

    return {
        "group": group,
        "number": number,
        "unit": unit_text,
        "value_group": value_group,
        "heading": heading,
    }


def render_physics_simulation(
    scene,
    model,
    parameters=None,
    playback_duration=8.0,
):

    if (
        isinstance(playback_duration, bool)
        or not math.isfinite(playback_duration)
        or playback_duration < 1
    ):

        raise ValueError(
            "Playback duration must be at least 1 second."
        )

    simulation = prepare_physics_simulation(
        model=model,
        parameters=parameters,
    )

    physical_duration = simulation[
        "physical_duration_seconds"
    ]

    fps = float(config.frame_rate)

    total_frames = round(
        playback_duration * fps
    )

    origin = scene.renderer.time

    # -----------------------------------
    # 1. Title and model information
    # -----------------------------------

    title = make_text(
        MODEL_TITLES[model],
        font_size=34,
        color=BLUE,
    )

    title.to_edge(
        UP,
        buff=0.35,
    )

    playback_ratio = (
        physical_duration
        / playback_duration
    )

    subtitle = make_text(
        f"Simulation playback: "
        f"{playback_ratio:.2f}x",
        font_size=19,
        color=GREY_B,
    )

    subtitle.next_to(
        title,
        DOWN,
        buff=0.18,
    )

    # -----------------------------------
    # 2. Create moving object
    # -----------------------------------

    ball = create_visual_object(
        "ball",
        parameters={
            "radius": 0.14,
        },
    )["group"]

    radius = ball.height / 2

    map_point = create_coordinate_mapper(
        simulation,
        ball_radius=radius,
    )

    tracker = ValueTracker(0.0)

    def current_state():

        return get_simulation_state(
            simulation,
            tracker.get_value(),
        )

    def get_ball_position():

        position = map_point(
            current_state()["position"]
        )

        # Place the ball above the surface.
        if model in (
            "free_fall",
            "projectile",
        ):

            position += UP * radius

        return position

    ball.move_to(
        get_ball_position()
    )

    ball.add_updater(
        lambda mob: mob.move_to(
            get_ball_position()
        )
    )

    # -----------------------------------
    # 3. Physical environment
    # -----------------------------------

    environment = VGroup()

    if model in (
        "free_fall",
        "projectile",
    ):

        ground_data = create_visual_object(
            "ground"
        )

        ground = ground_data["group"]

        ground.move_to(
            [0, map_point([0, 0])[1], 0]
        )

        ground.shift(
            DOWN * (
                ground_data["parts"][
                    "surface"
                ].get_top()[1]
                - map_point([0, 0])[1]
            )
        )

        environment.add(ground)

    elif model == "pendulum":

        support_data = create_visual_object(
            "support"
        )

        support = support_data["group"]

        pivot = map_point([0, 0])

        support.shift(
            pivot
            - support_data["parts"][
                "pivot"
            ].get_center()
        )

        environment.add(support)

        string = always_redraw(
            lambda: Line(
                pivot,
                get_ball_position(),
                color=WHITE,
                stroke_width=3,
            )
        )

        environment.add(string)

    elif model == "circular":

        radius_m = simulation[
            "parameters"
        ]["radius"]

        center = map_point([0, 0])

        radius_scene = np.linalg.norm(
            map_point([radius_m, 0])
            - center
        )

        orbit = Circle(
            radius=radius_scene,
            color=BLUE,
            stroke_width=2,
        ).move_to(center)

        center_dot = Dot(
            center,
            radius=0.04,
            color=WHITE,
        )

        radial_line = always_redraw(
            lambda: Line(
                center,
                get_ball_position(),
                color=GREY_B,
                stroke_width=2,
            )
        )

        environment.add(
            orbit,
            center_dot,
            radial_line,
        )

    # -----------------------------------
    # 4. Calculated trajectory
    # -----------------------------------

    trajectory_points = []

    for point in simulation["points"]:

        mapped = map_point(point)

        if model in (
            "free_fall",
            "projectile",
        ):

            mapped += UP * radius

        trajectory_points.append(mapped)

    trajectory = VMobject(
        color=BLUE,
        stroke_width=2,
        stroke_opacity=0.5,
    )

    trajectory.set_points_as_corners(
        trajectory_points
    )

    # -----------------------------------
    # 5. Gravity indicator
    # -----------------------------------

    gravity_indicator = None

    if model in (
        "free_fall",
        "projectile",
        "pendulum",
    ):

        gravity_indicator = (
            create_visual_object(
                "force_arrow",
                parameters={
                    "length": 0.48,
                    "direction": "down",
                    "label": "g",
                },
            )["group"]
        )

        gravity_indicator.add_updater(
            lambda mob: mob.next_to(
                ball,
                RIGHT,
                buff=0.12,
            )
        )

        gravity_indicator.next_to(
            ball,
            RIGHT,
            buff=0.12,
        )

    # -----------------------------------
    # 6. Live measurement panel
    # -----------------------------------

    panel = RoundedRectangle(
        width=3.9,
        height=1.55,
        corner_radius=0.15,
        stroke_width=1,
        stroke_color="#334155",
        fill_color="#1E293B",
        fill_opacity=1,
    )

    panel.to_edge(
        DOWN,
        buff=0.60,
    )

    panel_center = panel.get_center()

    time_measurement = create_measurement(
        "Physical time",
        "s",
        panel_center
        + LEFT * 0.95
        + UP * 0.36,
    )

    speed_measurement = create_measurement(
        "Speed",
        "m/s",
        panel_center
        + RIGHT * 0.95
        + UP * 0.36,
        color=BLUE,
    )

    if model in (
        "free_fall",
        "projectile",
    ):

        position_label = "Height"

    elif model == "pendulum":

        position_label = "Vertical position"

    else:

        position_label = "X position"

    position_measurement = create_measurement(
        position_label,
        "m",
        panel_center
        + LEFT * 0.95
        + DOWN * 0.36,
        color=GREEN,
    )

    if simulation["gravity"] is not None:

        fourth_label = "Gravity"
        fourth_unit = "m/s²"
        fourth_value = simulation["gravity"]

    else:

        fourth_label = "Radius"
        fourth_unit = "m"
        fourth_value = simulation[
            "parameters"
        ]["radius"]

    fourth_measurement = create_measurement(
        fourth_label,
        fourth_unit,
        panel_center
        + RIGHT * 0.95
        + DOWN * 0.36,
        color=YELLOW,
    )

    def update_measurement(
        measurement,
        value,
    ):

        measurement["number"].set_value(
            value
        )

        measurement["unit"].next_to(
            measurement["number"],
            RIGHT,
            buff=0.08,
        )

        measurement["value_group"].next_to(
            measurement["heading"],
            DOWN,
            aligned_edge=LEFT,
            buff=0.08,
        )

    time_measurement["group"].add_updater(
        lambda mob: update_measurement(
            time_measurement,
            current_state()["time"],
        )
    )

    speed_measurement["group"].add_updater(
        lambda mob: update_measurement(
            speed_measurement,
            current_state()["speed"],
        )
    )

    position_measurement["group"].add_updater(
        lambda mob: update_measurement(
            position_measurement,
            current_state()["position"][
                0 if model == "circular"
                else 1
            ],
        )
    )

    update_measurement(
        fourth_measurement,
        fourth_value,
    )

    measurements = VGroup(
        time_measurement["group"],
        speed_measurement["group"],
        position_measurement["group"],
        fourth_measurement["group"],
    )

    # -----------------------------------
    # 7. Render within playback budget
    # -----------------------------------

    scene.add(
        title,
        subtitle,
        environment,
        trajectory,
        ball,
        panel,
        measurements,
    )

    if gravity_indicator is not None:

        scene.add(gravity_indicator)

    scene.play(
        tracker.animate.set_value(
            physical_duration
        ),
        run_time=total_frames / fps,
        rate_func=linear,
    )

    ball.clear_updaters()

    if gravity_indicator is not None:

        gravity_indicator.clear_updaters()

    for measurement in (
        time_measurement,
        speed_measurement,
        position_measurement,
    ):

        measurement["group"].clear_updaters()

    environment.clear_updaters()

    final_state = get_simulation_state(
        simulation,
        physical_duration,
    )

    rendered_duration = (
        scene.renderer.time - origin
    )

    difference = (
        rendered_duration
        - playback_duration
    )

    if abs(difference) > 0.10:

        raise ValueError(
            "Physics playback duration mismatch."
        )

    report = {
        "status": "physics_render_completed",
        "model": model,
        "physical_duration_seconds": (
            physical_duration
        ),
        "requested_playback_duration": (
            playback_duration
        ),
        "rendered_duration": round(
            rendered_duration, 6
        ),
        "duration_difference": round(
            difference, 6
        ),
        "final_state": final_state,
        "point_count": simulation["point_count"],
        "additional_ai_calls": 0,
    }

    print("\n[PHYSICS RENDER REPORT]")

    for key, value in report.items():

        print(f"{key}: {value}")

    return report
