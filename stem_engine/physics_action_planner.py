
import math

from animation_engine.visual_objects.physics_simulation import (
    prepare_physics_simulation,
    get_simulation_state,
)


PHYSICS_MODEL_MAP = {
    "free_fall": "free_fall",
    "projectile_motion": "projectile",
    "circular_motion": "circular",
    "pendulum": "pendulum",
}


PHYSICS_ACTION_IDS = {
    "free_fall": (
        "initial_position",
        "release",
        "acceleration",
        "impact",
    ),
    "projectile_motion": (
        "launch",
        "ascent",
        "maximum_height",
        "descent",
        "landing",
    ),
    "circular_motion": (
        "initial_position",
        "rotation",
        "centripetal_acceleration",
        "final_position",
    ),
    "pendulum": (
        "initial_displacement",
        "release",
        "equilibrium",
        "oscillation",
    ),
}


def build_physics_action_plan(model, parameters=None):

    if model not in PHYSICS_MODEL_MAP:
        raise ValueError("Unsupported physics action model.")

    simulation = prepare_physics_simulation(
        PHYSICS_MODEL_MAP[model],
        parameters,
    )

    duration = simulation["physical_duration_seconds"]
    settings = simulation["parameters"]

    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid physical duration.")

    if model == "free_fall":

        boundaries = [
            0.0,
            0.0,
            duration * 0.25,
            duration,
            duration,
        ]

    elif model == "projectile_motion":

        angle = math.radians(
            settings["angle_degrees"]
        )

        peak_time = (
            settings["speed"]
            * math.sin(angle)
            / settings["gravity"]
        )

        if not 0 < peak_time < duration:
            raise ValueError("Invalid projectile peak time.")

        boundaries = [
            0.0,
            0.0,
            peak_time,
            peak_time,
            duration,
            duration,
        ]

    elif model == "circular_motion":

        boundaries = [
            0.0,
            0.0,
            duration * 0.5,
            duration,
            duration,
        ]

    else:

        omega = math.sqrt(
            settings["gravity"]
            / settings["length"]
        )

        equilibrium_time = math.pi / (2 * omega)

        if equilibrium_time >= duration:
            raise ValueError(
                "Pendulum duration is too short."
            )

        boundaries = [
            0.0,
            0.0,
            equilibrium_time * 0.5,
            equilibrium_time,
            duration,
        ]

    actions = []

    for index, action_id in enumerate(
        PHYSICS_ACTION_IDS[model]
    ):

        start = boundaries[index]
        end = boundaries[index + 1]

        if not 0 <= start <= end <= duration:
            raise ValueError("Invalid physical action boundary.")

        actions.append({
            "action_number": index + 1,
            "action_id": action_id,
            "physical_start_time": start,
            "physical_end_time": end,
            "physical_duration": end - start,
            "movement_required": end > start,
            "start_state": get_simulation_state(
                simulation, start
            ),
            "end_state": get_simulation_state(
                simulation, end
            ),
        })

    return {
        "status": "physics_action_plan_ready",
        "model": model,
        "renderer_model": PHYSICS_MODEL_MAP[model],
        "simulation": simulation,
        "physical_duration_seconds": duration,
        "action_count": len(actions),
        "actions": actions,
        "data_source": "python_calculation",
        "renderer_synchronization_verified": False,
        "additional_ai_calls": 0,
    }
