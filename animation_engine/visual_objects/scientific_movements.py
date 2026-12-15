import math
import numpy as np

from manim import (
    AnimationGroup,
    FadeIn,
    Rotate,
    Transform,
    MoveAlongPath,
    VMobject,
    LEFT,
    RIGHT,
    ORIGIN,
    linear,
    config,
)

from stem_engine.scientific_rules import (
    calculate_orbital_position,
    calculate_projectile_position,
    calculate_gear_speed,
)


def validate_duration(duration):

    duration = float(duration)

    if not math.isfinite(duration):
        raise ValueError("Invalid movement duration.")

    if duration < 1 / config.frame_rate:
        raise ValueError(
            "Movement duration is shorter than one frame."
        )

    return duration


def separate_objects(
    scene,
    first,
    second,
    distance=0.6,
    duration=2.0,
):

    duration = validate_duration(duration)

    if not math.isfinite(distance) or distance <= 0:
        raise ValueError("Invalid separation distance.")

    scene.play(
        first.animate.shift(LEFT * distance),
        second.animate.shift(RIGHT * distance),
        run_time=duration,
    )


def pair_objects(
    scene,
    moving_object,
    target_position,
    duration=1.0,
):

    duration = validate_duration(duration)

    target = np.asarray(
        target_position,
        dtype=float,
    )

    if target.shape != (3,) or not np.all(
        np.isfinite(target)
    ):
        raise ValueError("Invalid target position.")

    scene.play(
        moving_object.animate.move_to(target),
        run_time=duration,
    )


def rotate_object(
    scene,
    object_group,
    angle=2 * math.pi,
    duration=3.0,
):

    duration = validate_duration(duration)

    if not math.isfinite(angle):
        raise ValueError("Invalid rotation angle.")

    scene.play(
        Rotate(
            object_group,
            angle=angle,
            about_point=object_group.get_center(),
        ),
        run_time=duration,
        rate_func=linear,
    )


def transform_object(
    scene,
    original,
    target,
    duration=2.0,
):

    duration = validate_duration(duration)

    scene.play(
        Transform(original, target),
        run_time=duration,
    )


def animate_orbit(
    scene,
    object_group,
    center=ORIGIN,
    radius=1.0,
    revolutions=1.0,
    duration=4.0,
):

    duration = validate_duration(duration)

    if not math.isfinite(revolutions):
        raise ValueError("Invalid revolution count.")

    center = np.asarray(center, dtype=float)

    if center.shape != (3,) or not np.all(
        np.isfinite(center)
    ):
        raise ValueError("Invalid orbit center.")

    angular_velocity = (
        2 * math.pi * revolutions / duration
    )

    points = []

    samples = max(
        120,
        int(abs(revolutions) * 120),
    )

    for time in np.linspace(
        0,
        duration,
        samples,
    ):

        position = calculate_orbital_position(
            radius,
            angular_velocity,
            time,
        )

        points.append(
            center + np.array(position)
        )

    path = VMobject()

    path.set_points_as_corners(points)

    object_group.move_to(points[0])

    scene.play(
        MoveAlongPath(
            object_group,
            path,
        ),
        run_time=duration,
        rate_func=linear,
    )


def animate_projectile(
    scene,
    object_group,
    speed=10,
    angle_degrees=45,
    gravity=9.81,
    visual_scale=0.25,
    origin=ORIGIN,
    duration=4.0,
):

    duration = validate_duration(duration)

    if speed <= 0 or gravity <= 0:
        raise ValueError(
            "Speed and gravity must be positive."
        )

    if not 0 < angle_degrees < 90:
        raise ValueError(
            "Launch angle must be between 0 and 90."
        )

    if visual_scale <= 0:
        raise ValueError(
            "Visual scale must be positive."
        )

    flight_time = (
        2
        * speed
        * math.sin(math.radians(angle_degrees))
        / gravity
    )

    origin = np.asarray(origin, dtype=float)

    object_group.move_to(origin)

    def update_position(mob, alpha):

        physical_time = alpha * flight_time

        x, y = calculate_projectile_position(
            speed,
            angle_degrees,
            physical_time,
            gravity,
        )

        position = origin + np.array([
            x * visual_scale,
            y * visual_scale,
            0,
        ])

        mob.move_to(position)

    from manim import UpdateFromAlphaFunc

    scene.play(
        UpdateFromAlphaFunc(
            object_group,
            update_position,
        ),
        run_time=duration,
        rate_func=linear,
    )


def animate_meshed_gears(
    scene,
    driver,
    driven,
    driver_teeth=12,
    driven_teeth=24,
    driver_rpm=60,
    duration=3.0,
):

    duration = validate_duration(duration)

    driven_rpm = calculate_gear_speed(
        driver_teeth,
        driven_teeth,
        driver_rpm,
    )

    driver_angle = (
        driver_rpm / 60
        * 2 * math.pi
        * duration
    )

    driven_angle = (
        driven_rpm / 60
        * 2 * math.pi
        * duration
    )

    scene.play(
        AnimationGroup(
            Rotate(
                driver,
                angle=driver_angle,
                about_point=driver.get_center(),
            ),
            Rotate(
                driven,
                angle=driven_angle,
                about_point=driven.get_center(),
            ),
            lag_ratio=0,
        ),
        run_time=duration,
        rate_func=linear,
    )

    return {
        "driver_rpm": driver_rpm,
        "driven_rpm": driven_rpm,
        "additional_ai_calls": 0,
    }