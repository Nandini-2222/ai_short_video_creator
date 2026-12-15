
import math
import numpy as np

from stem_engine.simulation_engine.physics import (
    simulate_free_fall,
)

from stem_engine.simulation_engine.mathematical_models import (
    generate_motion_data,
)


SUPPORTED_PHYSICS_MODELS = (
    "free_fall",
    "projectile",
    "circular",
    "pendulum",
)


def prepare_physics_simulation(
    model,
    parameters=None,
):

    if model not in SUPPORTED_PHYSICS_MODELS:

        raise ValueError(
            f"Unsupported Physics model: {model}"
        )

    parameters = dict(parameters or {})

    if model == "free_fall":

        simulation = simulate_free_fall(
            **parameters
        )

        frames = simulation["frames"]

        points = [
            [0.0, frame["height"]]
            for frame in frames
        ]

        timestamps = [
            frame["time"]
            for frame in frames
        ]

        velocities = [
            [0.0, frame["velocity"]]
            for frame in frames
        ]

        effective_parameters = simulation[
            "parameters"
        ]

        gravity = effective_parameters["gravity"]

        assumptions = (
            "Constant gravity; no air resistance."
        )

    else:

        simulation = generate_motion_data(
            model=model,
            parameters=parameters,
            samples=241,
        )

        points = simulation["physical_points"]

        timestamps = simulation["timestamps"]

        gravity = float(
            parameters.get("gravity", 9.81)
        )

        velocities = []

        if model == "projectile":

            speed = float(
                parameters.get("speed", 10)
            )

            angle = math.radians(
                parameters.get(
                    "angle_degrees", 45
                )
            )

            vx = speed * math.cos(angle)
            vy = speed * math.sin(angle)

            velocities = [
                [vx, vy - gravity * t]
                for t in timestamps
            ]

            effective_parameters = {
                "speed": speed,
                "angle_degrees": math.degrees(angle),
                "gravity": gravity,
            }

        elif model == "circular":

            radius = float(
                parameters.get("radius", 2)
            )

            omega = float(
                parameters.get(
                    "angular_speed", 1
                )
            )

            velocities = [
                [
                    -radius * omega
                    * math.sin(omega * t),

                    radius * omega
                    * math.cos(omega * t),
                ]
                for t in timestamps
            ]

            effective_parameters = {
                "radius": radius,
                "angular_speed": omega,
                "duration": timestamps[-1],
            }

            gravity = None

        else:

            length = float(
                parameters.get("length", 2)
            )

            theta0 = math.radians(
                parameters.get(
                    "angle_degrees", 10
                )
            )

            omega = math.sqrt(
                gravity / length
            )

            for t in timestamps:

                theta = theta0 * math.cos(
                    omega * t
                )

                theta_dot = (
                    -theta0 * omega
                    * math.sin(omega * t)
                )

                velocities.append([
                    length * math.cos(theta)
                    * theta_dot,

                    length * math.sin(theta)
                    * theta_dot,
                ])

            effective_parameters = {
                "length": length,
                "angle_degrees": math.degrees(
                    theta0
                ),
                "gravity": gravity,
                "duration": timestamps[-1],
            }

        assumptions = simulation["assumptions"]

    points = np.asarray(
        points,
        dtype=float,
    )

    timestamps = np.asarray(
        timestamps,
        dtype=float,
    )

    velocities = np.asarray(
        velocities,
        dtype=float,
    )

    if len(points) < 2:

        raise ValueError(
            "Insufficient simulation points."
        )

    if not (
        len(points)
        == len(timestamps)
        == len(velocities)
    ):

        raise ValueError(
            "Simulation data length mismatch."
        )

    if (
        not np.all(np.isfinite(points))
        or not np.all(np.isfinite(timestamps))
        or not np.all(np.isfinite(velocities))
    ):

        raise ValueError(
            "Non-finite simulation data."
        )

    if np.any(np.diff(timestamps) <= 0):

        raise ValueError(
            "Timestamps must be increasing."
        )

    speeds = np.linalg.norm(
        velocities,
        axis=1,
    )

    return {
        "status": "simulation_ready",
        "model": model,
        "parameters": effective_parameters,
        "points": points.tolist(),
        "timestamps": timestamps.tolist(),
        "velocities": velocities.tolist(),
        "speeds": speeds.tolist(),
        "gravity": gravity,
        "physical_duration_seconds": float(
            timestamps[-1]
        ),
        "point_count": len(points),
        "assumptions": assumptions,
        "data_source": "python_calculation",
        "additional_ai_calls": 0,
    }


def get_simulation_state(
    simulation,
    physical_time,
):

    if (
        isinstance(physical_time, bool)
        or not math.isfinite(physical_time)
    ):

        raise ValueError(
            "Physical time must be finite."
        )

    timestamps = np.asarray(
        simulation["timestamps"],
        dtype=float,
    )

    points = np.asarray(
        simulation["points"],
        dtype=float,
    )

    velocities = np.asarray(
        simulation["velocities"],
        dtype=float,
    )

    t = float(
        np.clip(
            physical_time,
            timestamps[0],
            timestamps[-1],
        )
    )

    x = float(
        np.interp(
            t,
            timestamps,
            points[:, 0],
        )
    )

    y = float(
        np.interp(
            t,
            timestamps,
            points[:, 1],
        )
    )

    vx = float(
        np.interp(
            t,
            timestamps,
            velocities[:, 0],
        )
    )

    vy = float(
        np.interp(
            t,
            timestamps,
            velocities[:, 1],
        )
    )

    return {
        "time": t,
        "position": [x, y],
        "velocity": [vx, vy],
        "speed": math.hypot(vx, vy),
    }
