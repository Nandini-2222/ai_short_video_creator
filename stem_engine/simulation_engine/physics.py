"""
Physics Simulation Engine

Provides calculation-based simulations for educational
animations without relying on external AI models.
"""

import math


EARTH_GRAVITY = 9.81


def simulate_free_fall(
    initial_height=10.0,
    initial_velocity=0.0,
    gravity=EARTH_GRAVITY,
    fps=30,
):
    """
    Simulate vertical motion under constant gravity.

    Units:
        Height: metres
        Velocity: metres per second
        Gravity: metres per second squared
        Time: seconds

    Positive velocity represents upward motion.
    Air resistance is ignored.
    """

    # 1. Validate input parameters

    if not all(
        math.isfinite(value)
        for value in (
            initial_height,
            initial_velocity,
            gravity,
        )
    ):
        raise ValueError("Inputs must be finite numbers.")

    if initial_height <= 0:
        raise ValueError(
            "Initial height must be greater than zero."
        )

    if gravity <= 0:
        raise ValueError(
            "Gravity must be greater than zero."
        )

    if not isinstance(fps, int) or fps <= 0:
        raise ValueError(
            "FPS must be a positive integer."
        )

    # 2. Calculate time required to reach the ground

    impact_time = (
        initial_velocity
        + math.sqrt(
            initial_velocity ** 2
            + 2 * gravity * initial_height
        )
    ) / gravity

    # 3. Calculate simulation timestamps

    total_steps = math.ceil(impact_time * fps)

    frames = []

    # 4. Calculate motion at each timestamp

    for step in range(total_steps + 1):

        time = min(step / fps, impact_time)

        height = (
            initial_height
            + initial_velocity * time
            - 0.5 * gravity * time ** 2
        )

        velocity = (
            initial_velocity - gravity * time
        )

        acceleration = -gravity

        # Prevent the object from going below ground

        height = max(0.0, height)

        if step == total_steps:
            height = 0.0

        frames.append({
            "frame": step,
            "time": round(time, 6),
            "height": round(height, 6),
            "velocity": round(velocity, 6),
            "acceleration": acceleration,
        })

    # 5. Calculate final impact velocity

    impact_velocity = (
        initial_velocity - gravity * impact_time
    )

    # 6. Return structured simulation data

    return {
        "status": "success",
        "simulation_type": "free_fall",

        "parameters": {
            "initial_height": initial_height,
            "initial_velocity": initial_velocity,
            "gravity": gravity,
            "fps": fps,
        },

        "results": {
            "impact_time": round(impact_time, 6),
            "impact_velocity": round(
                impact_velocity, 6
            ),
            "impact_speed": round(
                abs(impact_velocity), 6
            ),
            "total_frames": len(frames),
        },

        "frames": frames,
    }