
"""
Reusable mathematical models for educational animations.

Python calculates numerical coordinates.
AI may suggest model parameters, but it does
not generate executable mathematical expressions.
"""

import math


GRAPH_MODELS = (
    "linear",
    "quadratic",
    "sine",
    "cosine",
    "exponential",
)

MOTION_MODELS = (
    "free_fall",
    "projectile",
    "circular",
    "pendulum",
)


def get_supported_models():

    return {
        "graph": list(GRAPH_MODELS),
        "motion": list(MOTION_MODELS),
    }


def validate_number(
    name,
    value,
    minimum,
    maximum,
):

    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
    ):

        raise ValueError(
            f"{name} must be a finite number."
        )

    if not minimum <= value <= maximum:

        raise ValueError(
            f"{name} must be between "
            f"{minimum} and {maximum}."
        )

    return float(value)


def validate_samples(samples):

    if (
        isinstance(samples, bool)
        or not isinstance(samples, int)
        or not 2 <= samples <= 500
    ):

        raise ValueError(
            "Samples must be an integer "
            "between 2 and 500."
        )

    return samples


def validate_parameters(parameters, allowed):

    if not isinstance(parameters, dict):

        raise TypeError(
            "Parameters must be a dictionary."
        )

    unknown = set(parameters) - set(allowed)

    if unknown:

        raise ValueError(
            f"Unknown parameters: {sorted(unknown)}"
        )


# ==================================================
# GRAPH MODEL CALCULATIONS
# ==================================================

def generate_graph_data(
    model,
    parameters=None,
    samples=121,
):

    if model not in GRAPH_MODELS:

        raise ValueError(
            f"Unsupported graph model: {model}"
        )

    samples = validate_samples(samples)

    if parameters is None:
        parameters = {}

    model_fields = {
        "linear": ("a", "b"),
        "quadratic": ("a", "b", "c"),
        "sine": ("amplitude", "frequency", "phase"),
        "cosine": ("amplitude", "frequency", "phase"),
        "exponential": ("a", "rate"),
    }

    validate_parameters(
        parameters,
        ("x_min", "x_max") + model_fields[model],
    )

    x_min = validate_number(
        "x_min",
        parameters.get("x_min", -5),
        -20,
        20,
    )

    x_max = validate_number(
        "x_max",
        parameters.get("x_max", 5),
        -20,
        20,
    )

    if x_max <= x_min:

        raise ValueError(
            "x_max must be greater than x_min."
        )

    if model in ("linear", "quadratic", "exponential"):

        a = validate_number(
            "a", parameters.get("a", 1), -10, 10
        )

    if model in ("linear", "quadratic"):

        b = validate_number(
            "b", parameters.get("b", 0), -10, 10
        )

    if model == "quadratic":

        c = validate_number(
            "c", parameters.get("c", 0), -10, 10
        )

    if model in ("sine", "cosine"):

        amplitude = validate_number(
            "amplitude",
            parameters.get("amplitude", 1),
            0.1,
            10,
        )

        frequency = validate_number(
            "frequency",
            parameters.get("frequency", 1),
            0.1,
            5,
        )

        phase = validate_number(
            "phase",
            parameters.get("phase", 0),
            -2 * math.pi,
            2 * math.pi,
        )

    if model == "exponential":

        rate = validate_number(
            "rate",
            parameters.get("rate", 0.2),
            -2,
            2,
        )

    points = []

    for index in range(samples):

        x = x_min + (
            (x_max - x_min)
            * index / (samples - 1)
        )

        if model == "linear":

            y = a * x + b

        elif model == "quadratic":

            y = a * x ** 2 + b * x + c

        elif model == "sine":

            y = amplitude * math.sin(
                frequency * x + phase
            )

        elif model == "cosine":

            y = amplitude * math.cos(
                frequency * x + phase
            )

        else:

            y = a * math.exp(rate * x)

        if not math.isfinite(y) or abs(y) > 100000:

            raise ValueError(
                "Graph values exceed supported bounds."
            )

        points.append([
            round(x, 8),
            round(y, 8),
        ])

    return {
        "status": "success",
        "model": model,
        "component_type": "graph",
        "points": points,
        "point_count": len(points),
        "data_source": "python_calculation",
        "parameters": dict(parameters),
    }


# ==================================================
# MOTION MODEL CALCULATIONS
# ==================================================

def generate_motion_data(
    model,
    parameters=None,
    samples=121,
):

    if model not in MOTION_MODELS:

        raise ValueError(
            f"Unsupported motion model: {model}"
        )

    samples = validate_samples(samples)

    if parameters is None:
        parameters = {}

    model_fields = {
        "free_fall": (
            "height",
            "gravity",
        ),
        "projectile": (
            "speed",
            "angle_degrees",
            "gravity",
        ),
        "circular": (
            "radius",
            "angular_speed",
            "duration",
        ),
        "pendulum": (
            "length",
            "angle_degrees",
            "gravity",
            "duration",
        ),
    }

    validate_parameters(
        parameters,
        model_fields[model],
    )

    if model in (
        "free_fall",
        "projectile",
        "pendulum",
    ):

        gravity = validate_number(
            "gravity",
            parameters.get("gravity", 9.81),
            0.1,
            30,
        )

    points = []
    timestamps = []

    # ----------------------------------------------
    # Free fall from rest
    # ----------------------------------------------

    if model == "free_fall":

        height = validate_number(
            "height",
            parameters.get("height", 10),
            0.1,
            100,
        )

        total_time = math.sqrt(
            2 * height / gravity
        )

        for index in range(samples):

            t = total_time * index / (samples - 1)

            y = max(
                0,
                height - 0.5 * gravity * t ** 2,
            )

            points.append([0, y])
            timestamps.append(t)

    # ----------------------------------------------
    # Projectile motion
    # ----------------------------------------------

    elif model == "projectile":

        speed = validate_number(
            "speed",
            parameters.get("speed", 10),
            0.1,
            100,
        )

        angle = math.radians(
            validate_number(
                "angle_degrees",
                parameters.get("angle_degrees", 45),
                1,
                89,
            )
        )

        vx = speed * math.cos(angle)
        vy = speed * math.sin(angle)

        total_time = 2 * vy / gravity

        for index in range(samples):

            t = total_time * index / (samples - 1)

            x = vx * t

            y = max(
                0,
                vy * t - 0.5 * gravity * t ** 2,
            )

            points.append([x, y])
            timestamps.append(t)

    # ----------------------------------------------
    # Uniform circular motion
    # ----------------------------------------------

    elif model == "circular":

        radius = validate_number(
            "radius",
            parameters.get("radius", 2),
            0.1,
            10,
        )

        angular_speed = validate_number(
            "angular_speed",
            parameters.get("angular_speed", 1),
            0.1,
            5,
        )

        total_time = validate_number(
            "duration",
            parameters.get("duration", 6),
            0.5,
            20,
        )

        for index in range(samples):

            t = total_time * index / (samples - 1)

            theta = angular_speed * t

            x = radius * math.cos(theta)
            y = radius * math.sin(theta)

            points.append([x, y])
            timestamps.append(t)

    # ----------------------------------------------
    # Small-angle simple pendulum
    # ----------------------------------------------

    else:

        length = validate_number(
            "length",
            parameters.get("length", 2),
            0.1,
            10,
        )

        initial_angle = math.radians(
            validate_number(
                "angle_degrees",
                parameters.get("angle_degrees", 10),
                1,
                15,
            )
        )

        total_time = validate_number(
            "duration",
            parameters.get("duration", 6),
            0.5,
            20,
        )

        angular_frequency = math.sqrt(
            gravity / length
        )

        for index in range(samples):

            t = total_time * index / (samples - 1)

            theta = initial_angle * math.cos(
                angular_frequency * t
            )

            x = length * math.sin(theta)
            y = -length * math.cos(theta)

            points.append([x, y])
            timestamps.append(t)

    # Preserve the original physical coordinates.
    physical_points = [
        [round(x, 8), round(y, 8)]
        for x, y in points
    ]

    # Fit the trajectory inside the Manim scene
    # using the same scale for both axes.

    min_x = min(p[0] for p in points)
    max_x = max(p[0] for p in points)

    min_y = min(p[1] for p in points)
    max_y = max(p[1] for p in points)

    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2

    span_x = max(max_x - min_x, 0.001)
    span_y = max(max_y - min_y, 0.001)

    scale = min(
        8 / span_x,
        4 / span_y,
    )

    scene_points = [

        [
            round((x - center_x) * scale, 8),
            round((y - center_y) * scale, 8),
        ]

        for x, y in points

    ]

    return {

        "status": "success",

        "model": model,

        "component_type": "motion",

        "points": scene_points,

        "physical_points": physical_points,

        "timestamps": timestamps,

        "point_count": len(scene_points),

        "physical_duration_seconds": total_time,

        "scene_scale": scale,

        "data_source": "python_calculation",

        "parameters": dict(parameters),

        "assumptions": {
            "free_fall": "Released from rest; no air resistance.",
            "projectile": "Level launch and landing; no air resistance.",
            "circular": "Constant angular speed.",
            "pendulum": "Small-angle approximation; no damping.",
        }[model],

    }
