
"""
Reusable STEM 3D Animation Engine.

Supported mechanisms:
1. Molecular structures
2. Mathematical optimization
3. Physical trajectories

Uses Manim 3D objects and deterministic calculations.
"""

import math
import numpy as np

from manim import *

from .ml_renderer import make_text

from .physics_simulation import (
    prepare_physics_simulation,
)


# ==========================================
# Shared 3D rendering context
# ==========================================

class STEM3DContext:

    def __init__(self, scene, title, duration):

        self.scene = scene
        self.duration = duration
        self.start = scene.renderer.time

        self.fps = float(config.frame_rate)

        self.total_frames = round(
            duration * self.fps
        )

        scene.set_camera_orientation(
            phi=65 * DEGREES,
            theta=-45 * DEGREES,
            zoom=0.85,
        )

        self.title = make_text(
            title,
            font_size=34,
            color=BLUE,
        ).to_edge(UP, buff=0.35)

        self.stage = make_text(
            "Initialization",
            font_size=23,
            color=YELLOW,
        ).next_to(
            self.title,
            DOWN,
            buff=0.25,
        )

        self.info = make_text(
            "Preparing visualization",
            font_size=21,
        ).move_to(DOWN * 2.65)

        self.footer = make_text(
            "Simplified 3D educational model",
            font_size=15,
            color=GREY_B,
        ).to_edge(DOWN, buff=0.30)

        scene.add_fixed_in_frame_mobjects(
            self.title,
            self.stage,
            self.info,
            self.footer,
        )

    
    def update_stage(self, label, info):

        # Remove previous labels from the
        # fixed-in-frame camera registry.

        self.scene.remove_fixed_in_frame_mobjects(
            self.stage,
            self.info,
        )

        self.scene.remove(
            self.stage,
            self.info,
        )

        # Create fresh stage label.

        self.stage = make_text(
            label,
            font_size=23,
            color=YELLOW,
        ).next_to(
            self.title,
            DOWN,
            buff=0.25,
        )

        # Create fresh information label.

        self.info = make_text(
            info,
            font_size=21,
            color=WHITE,
        ).move_to(
            DOWN * 2.65
        )

        # Register every new label as
        # a fixed-in-frame object.

        self.scene.add_fixed_in_frame_mobjects(
            self.stage,
            self.info,
        )

        print("[3D STAGE]", label)


    def remaining_frames(self, fraction):

        target = round(
            self.total_frames * fraction
        )

        elapsed = round(
            (
                self.scene.renderer.time
                - self.start
            ) * self.fps
        )

        return max(0, target - elapsed)

    def play_until(self, fraction, *animations):

        frames = self.remaining_frames(
            fraction
        )

        if frames <= 0:

            raise ValueError(
                "3D animation frame budget exhausted."
            )

        self.scene.play(
            *animations,
            run_time=frames / self.fps,
        )

    def camera_until(
        self,
        fraction,
        phi,
        theta,
    ):

        frames = self.remaining_frames(
            fraction
        )

        if frames > 0:

            self.scene.move_camera(
                phi=phi,
                theta=theta,
                run_time=frames / self.fps,
            )

    def finish(self):

        frames = self.remaining_frames(1.0)

        if frames > 0:

            self.scene.wait(
                frames / self.fps
            )


# ==========================================
# Reusable 3D visual objects
# ==========================================

ATOM_COLORS = {

    "H": "#E2E8F0",
    "O": "#EF4444",
    "C": "#64748B",
    "N": "#3B82F6",
    "Cl": "#22C55E",

}


ATOM_RADII = {

    "H": 0.20,
    "O": 0.34,
    "C": 0.35,
    "N": 0.32,
    "Cl": 0.38,

}


def create_3d_atom(symbol, position):

    if symbol not in ATOM_COLORS:

        raise ValueError(
            f"Unsupported atom: {symbol}"
        )

    atom = Sphere(
        radius=ATOM_RADII[symbol],
        resolution=(12, 24),
    )

    atom.set_color(
        ATOM_COLORS[symbol]
    )

    atom.move_to(
        np.array(position, dtype=float)
    )

    return atom


def create_3d_bond(start, end):

    start = np.array(
        start,
        dtype=float,
    )

    end = np.array(
        end,
        dtype=float,
    )

    direction = end - start

    length = np.linalg.norm(
        direction
    )

    if length <= 0:

        raise ValueError(
            "Bond length must be positive."
        )

    bond = Cylinder(

        radius=0.065,

        height=length,

        direction=direction / length,

        resolution=(8, 16),

    )

    bond.set_color(GREY_B)

    bond.move_to(
        (start + end) / 2
    )

    return bond


# ==========================================
# 1. Reusable molecular structure engine
# ==========================================

def get_3d_molecule_definition(model):

    if model == "water":

        half_angle = math.radians(
            104.5 / 2
        )

        length = 1.05

        x = length * math.sin(
            half_angle
        )

        z = -length * math.cos(
            half_angle
        )

        return {

            "formula": "H2O",

            "geometry": "Bent",

            "bond_angle": 104.5,

            "atoms": [

                ("O", [0, 0, 0]),

                ("H", [-x, 0, z]),

                ("H", [x, 0, z]),

            ],

            "bonds": [
                (0, 1),
                (0, 2),
            ],

        }

    if model == "methane":

        # Tetrahedral unit vectors

        directions = [

            [1, 1, 1],

            [1, -1, -1],

            [-1, 1, -1],

            [-1, -1, 1],

        ]

        atoms = [
            ("C", [0, 0, 0])
        ]

        for direction in directions:

            position = (
                np.array(
                    direction,
                    dtype=float,
                )
                / math.sqrt(3)
            )

            atoms.append(
                ("H", position.tolist())
            )

        return {

            "formula": "CH4",

            "geometry": "Tetrahedral",

            "bond_angle": 109.47,

            "atoms": atoms,

            "bonds": [
                (0, 1),
                (0, 2),
                (0, 3),
                (0, 4),
            ],

        }

    raise ValueError(
        f"Unsupported 3D molecule: {model}"
    )


def render_3d_molecule(ctx, model):

    definition = get_3d_molecule_definition(
        model
    )

    atoms = VGroup()

    bonds = VGroup()

    positions = []

    for symbol, position in definition["atoms"]:

        positions.append(
            np.array(
                position,
                dtype=float,
            )
        )

        atom = create_3d_atom(
            symbol,
            position,
        )

        atom.move_to(
            np.array(position) * 1.40
        )

        atoms.add(atom)

    for source, target in definition["bonds"]:

        bonds.add(

            create_3d_bond(
                positions[source],
                positions[target],
            )

        )

    ctx.update_stage(

        "Individual atoms",

        f"{len(atoms)} atoms",

    )

    ctx.play_until(
        0.15,
        FadeIn(atoms),
    )

    ctx.update_stage(

        "Molecular assembly",

        "Arrange atoms in spatial geometry",

    )

    ctx.play_until(

        0.35,

        *[

            atom.animate.move_to(position)

            for atom, position in zip(
                atoms,
                positions,
            )

        ],

    )

    ctx.update_stage(

        "Chemical bonds",

        f"{len(bonds)} covalent bonds",

    )

    ctx.play_until(
        0.50,
        FadeIn(bonds),
    )

    molecule = VGroup(
        bonds,
        atoms,
    )

    ctx.update_stage(

        definition["geometry"] + " geometry",

        f"Bond angle: "
        f"{definition['bond_angle']:g} degrees",

    )

    ctx.play_until(

        0.80,

        Rotate(

            molecule,

            angle=PI,

            axis=UP,

            about_point=ORIGIN,

            rate_func=linear,

        ),

    )

    ctx.camera_until(

        0.94,

        phi=75 * DEGREES,

        theta=30 * DEGREES,

    )

    ctx.finish()

    return {

        "model": model,

        "formula": definition["formula"],

        "geometry": definition["geometry"],

        "atom_count": len(atoms),

        "bond_count": len(bonds),

        "bond_angle_degrees":
            definition["bond_angle"],

        "data_source":
            "structured_molecular_geometry",

    }


# ==========================================
# 2. 3D mathematical optimization
# ==========================================

def calculate_gradient_descent_3d(
    initial_x=1.4,
    initial_y=1.1,
    learning_rate=0.15,
    iterations=12,
):

    x = float(initial_x)
    y = float(initial_y)

    if (
        not math.isfinite(x)
        or not math.isfinite(y)
        or not 0 < learning_rate < 1
        or type(iterations) is not int
        or not 1 <= iterations <= 100
    ):

        raise ValueError(
            "Invalid optimization parameters."
        )

    history = []

    for step in range(iterations + 1):

        loss = x * x + y * y

        history.append({

            "step": step,

            "x": x,

            "y": y,

            "loss": loss,

        })

        if step < iterations:

            # Gradient of f(x,y) = x^2 + y^2

            gradient_x = 2 * x

            gradient_y = 2 * y

            x -= learning_rate * gradient_x

            y -= learning_rate * gradient_y

    return history


def render_3d_gradient_descent(ctx):

    history = calculate_gradient_descent_3d()

    axes = ThreeDAxes(

        x_range=[-2, 2, 1],

        y_range=[-2, 2, 1],

        z_range=[0, 8, 2],

        x_length=2.8,

        y_length=2.8,

        z_length=2.3,

        axis_config={
            "include_numbers": False,
            "color": GREY_B,
        },

    )

    surface = Surface(

        lambda u, v: axes.c2p(
            u,
            v,
            u * u + v * v,
        ),

        u_range=[-2, 2],

        v_range=[-2, 2],

        resolution=(16, 16),

        checkerboard_colors=[
            BLUE_D,
            TEAL_D,
        ],

        fill_opacity=0.45,

        stroke_width=0.5,

    )

    def position(item):

        return axes.c2p(

            item["x"],

            item["y"],

            item["loss"],

        )

    marker = Sphere(

        radius=0.095,

        resolution=(10, 16),

    ).set_color(YELLOW)

    marker.move_to(
        position(history[0])
    )

    minimum = Sphere(

        radius=0.075,

        resolution=(10, 16),

    ).set_color(GREEN)

    minimum.move_to(
        axes.c2p(0, 0, 0)
    )

    ctx.update_stage(

        "3D loss surface",

        "Loss = x squared + y squared",

    )

    ctx.play_until(

        0.20,

        FadeIn(axes),

        FadeIn(surface),

        FadeIn(marker),

        FadeIn(minimum),

    )

    # Follow the actual calculated
    # optimization history.

    iterations = len(history) - 1

    for index, item in enumerate(
        history[1:]
    ):

        ctx.update_stage(

            f"Optimization step {item['step']}",

            f"Loss: {item['loss']:.5f}",

        )

        boundary = (

            0.20

            + 0.60 * (index + 1)
            / iterations

        )

        ctx.play_until(

            boundary,

            marker.animate.move_to(
                position(item)
            ),

        )

    ctx.update_stage(

        "Approaching minimum",

        f"Final loss: "
        f"{history[-1]['loss']:.6f}",

    )

    ctx.camera_until(

        0.94,

        phi=70 * DEGREES,

        theta=25 * DEGREES,

    )

    ctx.finish()

    return {

        "model": "gradient_descent",

        "iterations": iterations,

        "initial_loss":
            history[0]["loss"],

        "final_loss":
            history[-1]["loss"],

        "final_x":
            history[-1]["x"],

        "final_y":
            history[-1]["y"],

        "data_source":
            "python_calculation",

    }


# ==========================================
# 3. 3D physical trajectory engine
# ==========================================

def render_3d_projectile(ctx):

    simulation = prepare_physics_simulation(

        model="projectile",

        parameters={

            "speed": 10,

            "angle_degrees": 45,

            "gravity": 9.81,

        },

    )

    points = np.asarray(

        simulation["points"],

        dtype=float,

    )

    timestamps = np.asarray(

        simulation["timestamps"],

        dtype=float,

    )

    distance = float(
        np.max(points[:, 0])
    )

    height = float(
        np.max(points[:, 1])
    )

    # Uniform scale preserves
    # the trajectory's physical proportions.

    scale = min(

        2.8 / max(distance, 0.01),

        1.7 / max(height, 0.01),

    )

    def map_position(point):

        return np.array([

            point[0] * scale
            - distance * scale / 2,

            0,

            point[1] * scale,

        ])

    ground = Rectangle(

        width=3.2,

        height=1.8,

        fill_color="#334155",

        fill_opacity=0.65,

        stroke_color=GREY_B,

        stroke_width=1,

    )

    trajectory = VMobject(

        color=BLUE,

        stroke_width=3,

    )

    trajectory.set_points_as_corners([

        map_position(point)

        for point in points

    ])

    ball = Sphere(

        radius=0.12,

        resolution=(12, 20),

    ).set_color(YELLOW)

    ball.move_to(

        map_position(points[0])

        + OUT * 0.12

    )

    ctx.update_stage(

        "Projectile launch",

        "Initial speed: 10 m/s | Angle: 45 degrees",

    )

    ctx.play_until(

        0.20,

        FadeIn(ground),

        Create(trajectory),

        FadeIn(ball),

    )

    tracker = ValueTracker(
        timestamps[0]
    )

    def update_ball(mob):

        time = tracker.get_value()

        x = np.interp(

            time,

            timestamps,

            points[:, 0],

        )

        y = np.interp(

            time,

            timestamps,

            points[:, 1],

        )

        mob.move_to(

            map_position([x, y])

            + OUT * 0.12

        )

    ball.add_updater(
        update_ball
    )

    ctx.update_stage(

        "Calculated projectile motion",

        "Gravity: 9.81 m/s squared",

    )

    frames = ctx.remaining_frames(
        0.75
    )

    ctx.scene.play(

        tracker.animate.set_value(
            timestamps[-1]
        ),

        run_time=frames / ctx.fps,

        rate_func=linear,

    )

    ball.clear_updaters()

    update_ball(ball)

    ctx.update_stage(

        "Projectile landed",

        f"Range: {distance:.2f} m",

    )

    ctx.camera_until(

        0.94,

        phi=70 * DEGREES,

        theta=35 * DEGREES,

    )

    ctx.finish()

    return {

        "model": "projectile",

        "range_meters": distance,

        "maximum_height_meters": height,

        "physical_duration_seconds":
            float(timestamps[-1]),

        "point_count": len(points),

        "data_source":
            "python_calculation",

    }


# ==========================================
# Combined 3D renderer registry
# ==========================================

SUPPORTED_3D_MODELS = {

    "water": "3D Water Molecule",

    "methane": "3D Methane Molecule",

    "gradient_descent": "3D Gradient Descent",

    "projectile": "3D Projectile Motion",

}


def render_stem_3d(
    scene,
    model,
    playback_duration=12.0,
):

    if model not in SUPPORTED_3D_MODELS:

        raise ValueError(
            f"Unsupported 3D model: {model}"
        )

    if not isinstance(scene, ThreeDScene):

        raise TypeError(
            "A ThreeDScene is required."
        )

    if (

        isinstance(playback_duration, bool)

        or not isinstance(
            playback_duration,
            (int, float),
        )

        or not math.isfinite(
            playback_duration
        )

        or playback_duration < 8

    ):

        raise ValueError(
            "Duration must be at least 8 seconds."
        )

    ctx = STEM3DContext(

        scene,

        SUPPORTED_3D_MODELS[model],

        playback_duration,

    )

    if model in ("water", "methane"):

        result = render_3d_molecule(
            ctx,
            model,
        )

    elif model == "gradient_descent":

        result = render_3d_gradient_descent(
            ctx
        )

    else:

        result = render_3d_projectile(
            ctx
        )

    duration = (
        scene.renderer.time - ctx.start
    )

    difference = (
        duration - playback_duration
    )

    if abs(difference) > 0.10:

        raise ValueError(
            f"3D duration mismatch: {difference}"
        )

    report = {

        "status": "stem_3d_render_completed",

        "dimension": "3d",

        **result,

        "requested_duration":
            playback_duration,

        "rendered_duration":
            round(duration, 6),

        "duration_difference":
            round(difference, 6),

        "additional_ai_calls": 0,

    }

    print("\n[STEM 3D RENDERING REPORT]")

    for key, value in report.items():

        print(f"{key}: {value}")

    return report
