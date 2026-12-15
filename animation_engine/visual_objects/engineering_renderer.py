
"""
Combined Engineering Animation Engine.

Supports:
1. Client-server communication
2. Electrical circuit operation
3. Mechanical gear transmission
"""

import math
import numpy as np

from manim import *

from .ml_renderer import (
    RenderContext,
    make_text,
)


# ==========================================
# 1. Computer Science
# ==========================================

def create_computer():

    screen = RoundedRectangle(
        width=1.05,
        height=0.72,
        corner_radius=0.08,
        stroke_color=BLUE,
        fill_color="#1E3A8A",
        fill_opacity=1,
    )

    stand = Line(
        DOWN * 0.36,
        DOWN * 0.58,
        color=GREY_B,
        stroke_width=5,
    )

    base = Line(
        LEFT * 0.30 + DOWN * 0.58,
        RIGHT * 0.30 + DOWN * 0.58,
        color=GREY_B,
        stroke_width=5,
    )

    return VGroup(
        screen,
        stand,
        base,
    )


def create_server():

    body = RoundedRectangle(
        width=0.90,
        height=1.30,
        corner_radius=0.08,
        stroke_color=GREY_B,
        fill_color="#334155",
        fill_opacity=1,
    )

    rows = VGroup()

    for y in [0.40, 0, -0.40]:

        row = RoundedRectangle(
            width=0.70,
            height=0.26,
            corner_radius=0.04,
            fill_color="#64748B",
            fill_opacity=1,
            stroke_width=0,
        ).move_to(UP * y)

        light = Dot(
            row.get_right() + LEFT * 0.12,
            radius=0.045,
            color=GREEN,
        )

        rows.add(
            VGroup(row, light)
        )

    return VGroup(body, rows)


def create_packet(color=YELLOW):

    body = RoundedRectangle(
        width=0.40,
        height=0.26,
        corner_radius=0.04,
        fill_color=color,
        fill_opacity=1,
        stroke_width=0,
    )

    label = make_text(
        "DATA",
        font_size=13,
        color=BLACK,
        max_width=0.32,
    ).move_to(body)

    return VGroup(body, label)


def render_client_server(ctx):

    scene = ctx.scene

    client = create_computer().move_to(
        UP * 1.10
    )

    server = create_server().move_to(
        DOWN * 0.85
    )

    client_label = make_text(
        "Client",
        font_size=21,
    ).next_to(client, LEFT, buff=0.25)

    server_label = make_text(
        "Server",
        font_size=21,
    ).next_to(server, LEFT, buff=0.25)

    request_path = Line(
        client.get_bottom() + RIGHT * 0.18,
        server.get_top() + RIGHT * 0.18,
        color=YELLOW,
        stroke_width=2,
    )

    response_path = Line(
        server.get_top() + LEFT * 0.18,
        client.get_bottom() + LEFT * 0.18,
        color=GREEN,
        stroke_width=2,
    )

    ctx.set_stage("Client and server")

    ctx.set_info(
        "Client initiates communication"
    )

    ctx.play_until(
        0.18,
        FadeIn(client),
        FadeIn(server),
        FadeIn(client_label),
        FadeIn(server_label),
        Create(request_path),
        Create(response_path),
    )

    ctx.set_stage("Send request")

    ctx.set_info(
        "Request travels to the server"
    )

    request = create_packet(
        YELLOW
    ).move_to(request_path.get_start())

    scene.add(request)

    ctx.play_until(
        0.42,
        MoveAlongPath(
            request,
            request_path,
            rate_func=linear,
        ),
    )

    scene.remove(request)

    ctx.set_stage("Process request")

    ctx.set_info(
        "Server processes the request"
    )

    ctx.play_until(
        0.62,
        Indicate(
            server,
            color=YELLOW,
            scale_factor=1.08,
        ),
    )

    ctx.set_stage("Return response")

    ctx.set_info(
        "Response travels to the client"
    )

    response = create_packet(
        GREEN
    ).move_to(response_path.get_start())

    scene.add(response)

    ctx.play_until(
        0.85,
        MoveAlongPath(
            response,
            response_path,
            rate_func=linear,
        ),
    )

    scene.remove(response)

    ctx.set_stage("Communication completed")

    ctx.set_info(
        "Request-response cycle complete"
    )

    ctx.play_until(
        0.94,
        Indicate(
            client,
            color=GREEN,
            scale_factor=1.08,
        ),
    )

    ctx.finish()

    return {
        "model": "client_server",
        "requests": 1,
        "responses": 1,
        "communication_completed": True,
        "data_source": "structured_process",
    }


# ==========================================
# 2. Electrical Engineering
# ==========================================

def calculate_current(voltage, resistance):

    if (
        not math.isfinite(voltage)
        or not math.isfinite(resistance)
        or voltage < 0
        or resistance <= 0
    ):

        raise ValueError(
            "Invalid circuit parameters."
        )

    return voltage / resistance


def render_electrical_circuit(ctx):

    scene = ctx.scene

    voltage = 6.0
    resistance = 3.0

    current = calculate_current(
        voltage,
        resistance,
    )

    # Circuit coordinates

    top_left = np.array([-1.30, 1.20, 0])
    top_right = np.array([1.30, 1.20, 0])

    bottom_left = np.array([-1.30, -1.20, 0])
    bottom_right = np.array([1.30, -1.20, 0])

    battery_top = np.array([-1.30, 0.15, 0])
    battery_bottom = np.array([-1.30, -0.15, 0])

    switch_left = np.array([-0.30, 1.20, 0])
    switch_right = np.array([0.30, 1.20, 0])

    resistor_top = np.array([1.30, 0.45, 0])
    resistor_bottom = np.array([1.30, -0.45, 0])

    def wire(start, end):

        return Line(
            start,
            end,
            color=GREY_B,
            stroke_width=3,
        )

    wires = VGroup(

        wire(battery_top, top_left),

        wire(top_left, switch_left),

        wire(switch_right, top_right),

        wire(top_right, resistor_top),

        wire(resistor_bottom, bottom_right),

        wire(bottom_right, bottom_left),

        wire(bottom_left, battery_bottom),

    )

    battery = VGroup(

        Line(
            battery_top + LEFT * 0.27,
            battery_top + RIGHT * 0.27,
            color=BLUE,
            stroke_width=4,
        ),

        Line(
            battery_bottom + LEFT * 0.16,
            battery_bottom + RIGHT * 0.16,
            color=BLUE,
            stroke_width=4,
        ),

    )

    battery_label = make_text(
        "6 V",
        font_size=22,
        color=BLUE,
    ).move_to(
        np.array([-0.75, 0, 0])
    )

    resistor = Rectangle(
        width=0.36,
        height=0.90,
        color=YELLOW,
        fill_color="#854D0E",
        fill_opacity=1,
    ).move_to(
        np.array([1.30, 0, 0])
    )

    resistor_label = make_text(
        "3 Ω",
        font_size=22,
        color=YELLOW,
    ).move_to(
        np.array([0.70, 0, 0])
    )

    switch_contacts = VGroup(

        Dot(
            switch_left,
            radius=0.055,
            color=WHITE,
        ),

        Dot(
            switch_right,
            radius=0.055,
            color=WHITE,
        ),

    )

    switch_arm = Line(

        switch_left,

        switch_left + np.array([
            0.52, 0.30, 0
        ]),

        color=WHITE,
        stroke_width=4,
    )

    switch_label = make_text(
        "Switch",
        font_size=18,
    ).move_to(
        UP * 1.80
    )

    formula = make_text(
        "I = V / R",
        font_size=25,
    ).move_to(
        DOWN * 2.85
    )

    ctx.set_stage("Open circuit")

    ctx.set_info(
        "Switch open | Current = 0 A"
    )

    ctx.play_until(
        0.20,
        Create(wires),
        FadeIn(battery),
        FadeIn(resistor),
        FadeIn(battery_label),
        FadeIn(resistor_label),
        FadeIn(switch_contacts),
        Create(switch_arm),
        FadeIn(switch_label),
        FadeIn(formula),
    )

    ctx.set_stage("Close the switch")

    closed_arm = Line(
        switch_left,
        switch_right,
        color=GREEN,
        stroke_width=4,
    )

    ctx.play_until(
        0.35,
        Transform(
            switch_arm,
            closed_arm,
        ),
    )

    ctx.set_stage("Conventional current flow")

    ctx.set_info(
        f"Current = {voltage:g} / "
        f"{resistance:g} = {current:g} A"
    )

    # Schematic closed-loop current markers.

    path = VMobject()

    path.set_points_as_corners([

        top_left,
        top_right,
        bottom_right,
        bottom_left,
        top_left,

    ])

    tracker = ValueTracker(0)

    markers = VGroup()

    for index in range(8):

        marker = Dot(
            radius=0.055,
            color=BLUE,
        )

        offset = index / 8

        def update_marker(
            mob,
            offset=offset,
        ):

            progress = (
                tracker.get_value()
                + offset
            ) % 1.0

            mob.move_to(
                path.point_from_proportion(
                    progress
                )
            )

        marker.add_updater(
            update_marker
        )

        update_marker(marker)

        markers.add(marker)

    scene.add(markers)

    frames = ctx.remaining_frames(
        0.80
    )

    scene.play(

        tracker.animate.set_value(2),

        run_time=frames / ctx.fps,

        rate_func=linear,

    )

    for marker in markers:

        marker.clear_updaters()

    ctx.set_stage("Open the switch again")

    ctx.play_until(
        0.90,
        FadeOut(markers),
        Transform(
            switch_arm,
            Line(
                switch_left,
                switch_left + np.array([
                    0.52, 0.30, 0
                ]),
                color=WHITE,
                stroke_width=4,
            ),
        ),
    )

    ctx.set_info(
        "Circuit interrupted | Current = 0 A"
    )

    ctx.finish()

    return {
        "model": "electrical_circuit",
        "voltage": voltage,
        "resistance": resistance,
        "closed_current": current,
        "open_current": 0.0,
        "data_source": "python_calculation",
    }


# ==========================================
# 3. Mechanical Engineering
# ==========================================

def calculate_gear_speed(
    driver_teeth,
    driven_teeth,
    driver_rpm,
):

    if (
        type(driver_teeth) is not int
        or type(driven_teeth) is not int
        or driver_teeth <= 0
        or driven_teeth <= 0
        or not math.isfinite(driver_rpm)
    ):

        raise ValueError(
            "Invalid gear parameters."
        )

    # Negative sign indicates opposite
    # rotation for external gears.

    return (
        -driver_rpm
        * driver_teeth
        / driven_teeth
    )


def create_gear(
    teeth,
    pitch_radius,
    color,
):

    points = []

    for index in range(teeth):

        base_angle = (
            2 * math.pi
            * index / teeth
        )

        tooth_angle = (
            2 * math.pi / teeth
        )

        profile = [

            (0.00, pitch_radius - 0.07),
            (0.22, pitch_radius + 0.07),
            (0.58, pitch_radius + 0.07),
            (0.80, pitch_radius - 0.07),

        ]

        for fraction, radius in profile:

            angle = (
                base_angle
                + fraction * tooth_angle
            )

            points.append(

                np.array([

                    radius * math.cos(angle),

                    radius * math.sin(angle),

                    0,

                ])

            )

    body = Polygon(
        *points,
        stroke_color=color,
        stroke_width=2,
        fill_color=color,
        fill_opacity=0.30,
    )

    hub = Circle(
        radius=0.14,
        stroke_color=color,
        fill_color="#101827",
        fill_opacity=1,
    )

    pointer = Line(
        ORIGIN,
        RIGHT * pitch_radius * 0.75,
        color=WHITE,
        stroke_width=3,
    )

    return VGroup(
        body,
        hub,
        pointer,
    )


def render_gear_transmission(ctx):

    scene = ctx.scene

    driver_teeth = 12
    driven_teeth = 24

    driver_rpm = 60.0

    driven_rpm = calculate_gear_speed(
        driver_teeth,
        driven_teeth,
        driver_rpm,
    )

    driver_radius = 0.55
    driven_radius = 1.10

    driver_center = np.array([
        -1.10, 0.30, 0
    ])

    driven_center = np.array([
        0.55, 0.30, 0
    ])

    driver = create_gear(
        driver_teeth,
        driver_radius,
        BLUE,
    ).move_to(driver_center)

    driven = create_gear(
        driven_teeth,
        driven_radius,
        YELLOW,
    ).move_to(driven_center)

    driven.rotate(
        PI / driven_teeth,
        about_point=driven_center,
    )

    driver_label = make_text(
        "Driver",
        font_size=21,
        color=BLUE,
    ).move_to(
        np.array([-1.10, 1.85, 0])
    )

    driven_label = make_text(
        "Driven",
        font_size=21,
        color=YELLOW,
    ).move_to(
        np.array([0.55, 1.85, 0])
    )

    details = VGroup(

        make_text(
            "Driver: 12 teeth | 60 RPM",
            font_size=20,
            color=BLUE,
        ),

        make_text(
            "Driven: 24 teeth | 30 RPM",
            font_size=20,
            color=YELLOW,
        ),

    ).arrange(
        DOWN,
        buff=0.18,
    ).move_to(DOWN * 1.65)

    formula = make_text(
        "Speed ratio = 12 / 24 = 0.5",
        font_size=20,
    ).move_to(DOWN * 2.85)

    ctx.set_stage("Gear arrangement")

    ctx.set_info(
        "External gear transmission"
    )

    ctx.play_until(
        0.20,
        FadeIn(driver),
        FadeIn(driven),
        FadeIn(driver_label),
        FadeIn(driven_label),
        FadeIn(details),
        FadeIn(formula),
    )

    ctx.set_stage("Transfer rotational motion")

    ctx.set_info(
        "Gears rotate in opposite directions"
    )

    # Slow-motion visualization.
    # The physical angular speed ratio
    # remains consistent.

    driver_angle = 4 * PI

    driven_angle = (
        driver_angle
        * driven_rpm
        / driver_rpm
    )

    frames = ctx.remaining_frames(
        0.85
    )

    scene.play(

        Rotate(
            driver,
            angle=driver_angle,
            about_point=driver_center,
        ),

        Rotate(
            driven,
            angle=driven_angle,
            about_point=driven_center,
        ),

        run_time=frames / ctx.fps,

        rate_func=linear,

    )

    ctx.set_stage("Speed reduction")

    ctx.set_info(
        "Driven gear rotates at half speed"
    )

    ctx.finish()

    return {
        "model": "gear_transmission",
        "driver_teeth": driver_teeth,
        "driven_teeth": driven_teeth,
        "driver_rpm": driver_rpm,
        "driven_rpm": driven_rpm,
        "speed_ratio": abs(
            driven_rpm / driver_rpm
        ),
        "opposite_rotation": True,
        "data_source": "python_calculation",
    }


# ==========================================
# Combined engineering routing
# ==========================================

ENGINEERING_RENDERERS = {

    "client_server": (
        "Client Server Communication",
        render_client_server,
    ),

    "electrical_circuit": (
        "Electrical Circuit",
        render_electrical_circuit,
    ),

    "gear_transmission": (
        "Gear Transmission",
        render_gear_transmission,
    ),

}


def render_engineering_animation(
    scene,
    model,
    playback_duration=12.0,
):

    if model not in ENGINEERING_RENDERERS:

        raise ValueError(
            f"Unsupported engineering model: {model}"
        )

    if (
        isinstance(playback_duration, bool)
        or not isinstance(
            playback_duration,
            (int, float),
        )
        or not math.isfinite(playback_duration)
        or playback_duration < 8
    ):

        raise ValueError(
            "Duration must be at least 8 seconds."
        )

    title, renderer = (
        ENGINEERING_RENDERERS[model]
    )

    ctx = RenderContext(
        scene,
        title,
        playback_duration,
    )

    ctx.footer.become(

        make_text(
            "Simplified engineering model",
            font_size=15,
            color=GREY_B,
        ).to_edge(
            DOWN,
            buff=0.25,
        )

    )

    result = renderer(ctx)

    duration = (
        scene.renderer.time - ctx.start
    )

    difference = (
        duration - playback_duration
    )

    if abs(difference) > 0.10:

        raise ValueError(
            f"Duration mismatch: {difference}"
        )

    report = {

        "status":
            "engineering_render_completed",

        **result,

        "requested_duration":
            playback_duration,

        "rendered_duration":
            round(duration, 6),

        "duration_difference":
            round(difference, 6),

        "additional_ai_calls": 0,

    }

    print("\n[ENGINEERING ANIMATION REPORT]")

    for key, value in report.items():

        print(f"{key}: {value}")

    return report
