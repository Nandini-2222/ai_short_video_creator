
from manim import *
import numpy as np
from stem_engine.generalized_model_router import build_visual_data

def label(text, size=26, color=WHITE):
    return Text(str(text), font_size=size, color=color)

def caption(scene, text, duration=0.5):
    item = label(text, 23)
    item.scale_to_fit_width(min(item.width, 3.5))
    item.to_edge(DOWN, buff=0.8)
    scene.play(FadeIn(item), run_time=duration)
    return item

def articulated_chain(scene, data):
    frames = data["frames"]

    def geometry(frame):
        points = [
            np.array([x - 1, y - 0.5, 0]) * 1.35
            for x, y in frame["positions"]
        ]
        links = VGroup(*[
            Line(a, b, color=BLUE, stroke_width=12)
            for a, b in zip(points, points[1:])
        ])
        joints = VGroup(*[
            Dot(p, radius=0.10, color=YELLOW)
            for p in points
        ])
        return VGroup(links, joints)

    arm = geometry(frames[0])
    info = label("Joint angle: 0 degrees")
    info.move_to(DOWN * 2)

    scene.play(Create(arm), Write(info))

    for frame in frames[1:]:
        x, y = frame["end_effector"]
        text = label(
            f'Angle: {frame["angles"][-1]} degrees\n'
            f'Position: ({x:.2f}, {y:.2f}) m',
            24
        ).move_to(info)

        scene.play(
            Transform(arm, geometry(frame)),
            Transform(info, text),
            run_time=0.8
        )

    scene.wait(1)

def force_equilibrium(scene, data):
    span = data["span"]
    beam = Line(LEFT * 1.65, RIGHT * 1.65,
                stroke_width=12, color=BLUE)

    supports = VGroup(*[
        Triangle(color=GREY).scale(0.22)
        .move_to(np.array([x, -0.35, 0]))
        for x in [-1.65, 1.65]
    ])

    scene.play(Create(beam), FadeIn(supports))

    def geometry(frame):
        x = -1.65 + 3.3 * frame["load_position"] / span

        load = Arrow(
            [x, 1.2, 0], [x, 0.1, 0],
            buff=0, color=RED
        )

        reactions = VGroup()

        for xpos, key in [
            (-1.65, "left_reaction"),
            (1.65, "right_reaction")
        ]:
            value = frame[key]
            arrow = Arrow(
                [xpos, -0.8 - value / 100, 0],
                [xpos, -0.8, 0],
                buff=0, color=GREEN
            )
            reactions.add(arrow)

        info = label(
            f'Load: 100 N at {frame["load_position"]} m\n'
            f'Left: {frame["left_reaction"]:.0f} N\n'
            f'Right: {frame["right_reaction"]:.0f} N',
            23
        ).move_to(DOWN * 2.7)

        return VGroup(load, reactions, info)

    moving = geometry(data["frames"][0])
    scene.play(FadeIn(moving))

    for frame in data["frames"][1:]:
        scene.play(
            Transform(moving, geometry(frame)),
            run_time=0.65
        )

    scene.wait(1)

def proportional_transfer(scene, data, model):
    if model == "transformer":
        a = data["input_voltage"]
        b = data["output_voltage"]
        names = ["Primary", "Secondary"]
        units = "V"
        scales = [
            data["primary_turns"],
            data["secondary_turns"]
        ]
    else:
        a = data["input_force"]
        b = data["output_force"]
        names = ["Input piston", "Output piston"]
        units = "N"
        scales = [
            data["input_area_cm2"],
            data["output_area_cm2"]
        ]

    boxes = VGroup(*[
        RoundedRectangle(
            width=1.45, height=1.7,
            corner_radius=0.15,
            color=BLUE
        ).move_to(RIGHT * x)
        for x in [-1.05, 1.05]
    ])

    titles = VGroup(*[
        label(name, 20).next_to(box, UP)
        for name, box in zip(names, boxes)
    ])

    values = VGroup(*[
        label(f"{value:g} {units}", 25, YELLOW)
        .move_to(box)
        for value, box in zip([a, b], boxes)
    ])

    arrow = Arrow(
        boxes[0].get_right(),
        boxes[1].get_left(),
        buff=0.05,
        color=GREEN
    )

    formula = label(data["formula"], 25)
    formula.move_to(DOWN * 1.8)

    ratio = label(
        f"Scale ratio: {scales[1] / scales[0]:g}",
        24
    ).next_to(formula, DOWN)

    scene.play(Create(boxes), Write(titles))
    scene.play(Write(values[0]))
    scene.play(GrowArrow(arrow), Write(formula))
    scene.play(Write(ratio), Write(values[1]))

    for _ in range(3):
        scene.play(
            Indicate(values[0]),
            Indicate(values[1]),
            run_time=0.8
        )

    scene.wait(1)

def pressure_flow(scene, data):
    pipe = Polygon(
        [-1.7, 0.8, 0], [-0.5, 0.8, 0],
        [0.5, 0.4, 0], [1.7, 0.4, 0],
        [1.7, -0.4, 0], [0.5, -0.4, 0],
        [-0.5, -0.8, 0], [-1.7, -0.8, 0],
        color=BLUE
    )

    scene.play(Create(pipe))

    slow = label(
        f'{data["velocity_a"]:g} m/s', 24
    ).move_to([-1, 1.3, 0])

    fast = label(
        f'{data["velocity_b"]:g} m/s', 24
    ).move_to([1, 1.3, 0])

    scene.play(Write(slow), Write(fast))

    for y in [-0.2, 0, 0.2]:
        dot = Dot([-1.6, y, 0], color=YELLOW)
        scene.add(dot)

        scene.play(
            dot.animate.move_to([-0.5, y, 0]),
            run_time=0.8, rate_func=linear
        )

        scene.play(
            dot.animate.move_to([1.6, y, 0]),
            run_time=0.76, rate_func=linear
        )

        scene.remove(dot)

    result = label(
        f'Pressure difference: '
        f'{data["pressure_a_minus_b"]:g} Pa',
        23
    ).move_to(DOWN * 1.8)

    scene.play(Write(result))
    scene.wait(1)

def field_change(scene, data):
    coil = VGroup(*[
        Ellipse(
            width=0.7, height=1.6,
            color=ORANGE
        ).shift(RIGHT * (0.3 + i * 0.15))
        for i in range(7)
    ])

    magnet = VGroup(
        Rectangle(
            width=0.65, height=0.55,
            fill_color=RED, fill_opacity=1
        ),
        Rectangle(
            width=0.65, height=0.55,
            fill_color=BLUE, fill_opacity=1
        )
    ).arrange(RIGHT, buff=0).move_to(LEFT * 1.3)

    scene.play(Create(coil), FadeIn(magnet))

    scene.play(
        magnet.animate.shift(RIGHT * 1.1),
        run_time=2
    )

    info = label(
        f'Flux: {data["initial_flux"]} to '
        f'{data["final_flux"]} Wb\n'
        f'Induced EMF: {data["induced_emf"]:g} V',
        24
    ).move_to(DOWN * 2)

    scene.play(Write(info))
    scene.play(Indicate(coil), run_time=1)
    scene.wait(1)

def membrane_transport(scene, data):
    membrane = DashedLine(
        UP * 1.3, DOWN * 1.3,
        color=WHITE, dash_length=0.15
    )

    container = Rectangle(
        width=3.4, height=2.6,
        color=BLUE
    )

    water = VGroup(*[
        Dot(
            [-1.3 + (i % 3) * 0.4,
             -0.8 + (i // 3) * 0.5, 0],
            radius=0.07, color=BLUE
        )
        for i in range(9)
    ])

    solute = VGroup(*[
        Dot(
            [0.5 + (i % 3) * 0.4,
             -0.8 + (i // 3) * 0.5, 0],
            radius=0.10, color=ORANGE
        )
        for i in range(9)
    ])

    scene.play(
        Create(container),
        Create(membrane),
        FadeIn(water),
        FadeIn(solute)
    )

    info = label("Net water movement", 24)
    info.move_to(DOWN * 1.8)
    scene.play(Write(info))

    for i in range(3):
        scene.play(
            water[i].animate.move_to(
                [0.3 + i * 0.4, 1.0, 0]
            ),
            run_time=0.8
        )

    result = label(
        "Ideal dilute solution example\n"
        f'Osmotic pressure: '
        f'{data["frames"][-1]["osmotic_pressure_pa"]:.1f} Pa',
        21
    ).move_to(DOWN * 2.6)

    scene.play(Write(result))
    scene.wait(1)

def render_generalized_model(scene, topic):
    package = build_visual_data(topic)

    if package is None:
        return False

    model = package["model"]
    primitive = package["primitive"]
    data = package["visual_data"]

    heading = label(
        model.replace("_", " ").title(), 34
    ).to_edge(UP, buff=0.7)

    scene.play(Write(heading), run_time=0.5)

    if primitive == "proportional_transfer":
        proportional_transfer(scene, data, model)
    else:
        handlers = {
            "articulated_chain": articulated_chain,
            "force_equilibrium": force_equilibrium,
            "pressure_flow": pressure_flow,
            "field_change": field_change,
            "membrane_transport": membrane_transport
        }

        handlers[primitive](scene, data)

    return True
