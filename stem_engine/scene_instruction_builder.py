
from copy import deepcopy

from .educational_scene_package import (
    validate_scene_package,
    build_voice_input,
)

from animation_engine.instructions.instruction_validator import (
    validate_instruction,
)


SCENE_RENDER_TYPES = (
    "animated_title",
    "element_highlighting",
    "component_animation",
    "model_explanation",
    "result_visualization",
    "animated_summary",
)


def clean_text(value):
    return str(value).strip()


def format_facts(facts):
    return [
        f"{item['label']}: {item['value']}"
        for item in facts
    ]


def improve_free_fall_content(package):
    """Improve narration using existing calculated values."""

    instruction = package["source_instruction"]
    metadata = instruction.get("metadata", {})

    if package.get("generation_route") != "deterministic":
        return package

    if metadata.get("concept_id") != "free_fall":
        return package

    parameters = metadata.get("parameters", {})
    results = metadata.get("simulation_results", {})

    height = parameters["initial_height"]
    velocity = parameters["initial_velocity"]
    gravity = parameters["gravity"]

    impact_time = results["impact_time"]
    impact_speed = results["impact_speed"]

    scenes = package["scenes"]

    scenes[0]["narration"] = (
        "Why does a falling object move faster "
        "as it approaches the ground? "
        "Let us understand free fall under gravity."
    )

    scenes[1]["narration"] = (
        f"Our object starts at a height of {height:g} metres, "
        f"with an initial velocity of {velocity:g} metres per second. "
        f"Gravitational acceleration is {gravity:g} "
        "metres per second squared."
    )

    scenes[1]["display_content"] = [
        f"Initial height: {height:g} m",
        f"Initial velocity: {velocity:g} m/s",
        f"Gravity: {gravity:g} m/s²",
    ]

    scenes[2]["narration"] = (
        "Gravity accelerates the object downwards. "
        "Its downward speed increases as it falls. "
        "This simulation assumes negligible air resistance."
    )

    scenes[3]["narration"] = (
        "The height equals the initial height, "
        "plus initial velocity times time, "
        "minus half the gravitational acceleration "
        "times time squared."
    )

    scenes[3]["display_content"] = {
        "formula": metadata["formula"],
        "parameters": [
            {"label": "h", "value": "Current height"},
            {"label": "h0", "value": "Initial height"},
            {"label": "v0", "value": "Initial velocity"},
            {"label": "g", "value": "Gravity"},
            {"label": "t", "value": "Time"},
        ],
    }

    scenes[4]["narration"] = (
        f"The object reaches the ground after "
        f"approximately {impact_time:.2f} seconds, "
        f"with an impact speed of "
        f"{impact_speed:.2f} metres per second."
    )

    scenes[4]["display_content"]["results"] = [
        {
            "label": "Impact time",
            "value": f"{impact_time:.2f} s",
        },
        {
            "label": "Impact speed",
            "value": f"{impact_speed:.2f} m/s",
        },
    ]

    points = [
        "Gravity accelerates objects downwards.",
        "Downward speed increases during the fall.",
        "Height changes with time.",
    ]

    scenes[5]["display_content"] = points
    scenes[5]["narration"] = " ".join(points)

    return package


def build_model_lines(content):
    lines = []

    formula = content.get("formula")

    if formula:
        lines.append(clean_text(formula))

    model = content.get("model")

    if model:
        lines.append(
            clean_text(model).replace("_", " ").title()
        )

    lines.extend(
        format_facts(content.get("parameters", []))
    )

    return lines


def build_example_lines(content, component):
    results = content.get("results", [])

    if results:
        return format_facts(results)

    data = content.get("visual_data", {})

    if component == "graph":
        x_label = data["x_label"]
        y_label = data["y_label"]

        first = data["first_point"]
        last = data["last_point"]

        return [
            f"{x_label}: {first[0]:.4g}",
            f"{y_label}: {first[1]:.4g}",
            f"{x_label}: {last[0]:.4g}",
            f"{y_label}: {last[1]:.4g}",
        ]

    if component == "process":
        stage = data["stages"][-1]

        return [
            stage["label"],
            stage.get("description") or stage["label"],
        ]

    if component == "network":
        return [
            f"{edge['source']} -> {edge['target']}"
            if data["directed"]
            else f"{edge['source']} -- {edge['target']}"
            for edge in data["connections"][:3]
        ]

    return [
        "Observe the calculated motion path."
    ]


def create_render_instruction(
    scene,
    package,
    source_instruction,
):
    """Create a scene-level rendering specification."""

    number = scene["scene_number"]
    content = scene["display_content"]
    component = package["source_component"]

    render_type = SCENE_RENDER_TYPES[number - 1]

    config = {
        "title": scene["scene_title"],
        "lines": [],
        "component_instruction": None,
    }

    if number == 1:

        config["title"] = package["topic"]
        config["lines"] = [
            package["subject"],
            "Visual Learning",
        ]

    elif number == 2:

        config["lines"] = deepcopy(content)

    elif number == 3:

        config["component_instruction"] = deepcopy(
            source_instruction
        )

    elif number == 4:

        config["lines"] = build_model_lines(content)

        if not config["lines"]:
            config["lines"] = [
                scene["narration"]
            ]

    elif number == 5:

        config["lines"] = build_example_lines(
            content,
            component,
        )

        if (
            component == "motion"
            and not content.get("results")
        ):
            config["component_instruction"] = deepcopy(
                source_instruction
            )

    elif number == 6:

        config["lines"] = deepcopy(content)

        if not config["lines"]:
            config["lines"] = [
                scene["narration"]
            ]

    return {
        "schema_version": "1.0",
        "scene_number": number,
        "render_type": render_type,
        "dimension": package["dimension"],
        "aspect_ratio": package["aspect_ratio"],
        "estimated_duration": scene["estimated_duration"],
        "config": config,
    }


def validate_render_instruction(instruction):
    errors = []

    if not isinstance(instruction, dict):
        return {
            "valid": False,
            "errors": ["Instruction must be a dictionary."],
        }

    render_type = instruction.get("render_type")

    if render_type not in SCENE_RENDER_TYPES:
        errors.append("Unsupported render type.")

    if instruction.get("dimension") != "2d":
        errors.append("Only 2D rendering is implemented.")

    if instruction.get("aspect_ratio") != "9:16":
        errors.append("Expected vertical aspect ratio.")

    config = instruction.get("config")

    if not isinstance(config, dict):
        return {
            "valid": False,
            "errors": errors + ["Missing configuration."],
        }

    title = config.get("title")

    if not isinstance(title, str) or not title.strip():
        errors.append("Missing scene title.")

    lines = config.get("lines", [])

    if not isinstance(lines, list):
        errors.append("Scene lines must be a list.")

    elif any(
        not isinstance(line, str) or not line.strip()
        for line in lines
    ):
        errors.append("Invalid scene text.")

    nested = config.get("component_instruction")

    if render_type == "component_animation" and not nested:
        errors.append("Missing component instruction.")

    if nested is not None:

        validation = validate_instruction(nested)

        if not validation["valid"]:
            errors.append(
                "Invalid nested animation instruction."
            )

    if not lines and not nested:
        errors.append("Scene has no visual content.")

    return {
        "valid": not errors,
        "errors": errors,
    }


def build_scene_instructions(content_package):
    """Build six validated scene rendering specifications."""

    package = deepcopy(content_package)

    if package.get("status") != "content_ready":
        raise ValueError("Scene content must be ready.")

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    if package["dimension"] != "2d":
        raise ValueError("Only 2D rendering is supported.")

    source_instruction = package["source_instruction"]

    validation = validate_instruction(
        source_instruction
    )

    if not validation["valid"]:
        raise ValueError(
            "Invalid source animation instruction."
        )

    package = improve_free_fall_content(package)

    for scene in package["scenes"]:

        instruction = create_render_instruction(
            scene,
            package,
            source_instruction,
        )

        validation = validate_render_instruction(
            instruction
        )

        if not validation["valid"]:
            raise ValueError(
                f"Scene {scene['scene_number']}: "
                f"{validation['errors']}"
            )

        scene["animation_instruction"] = instruction

        scene["render_type"] = instruction["render_type"]

        nested = instruction["config"][
            "component_instruction"
        ]

        scene["component_type"] = (
            nested["component_type"]
            if nested
            else None
        )

        scene["instruction_validated"] = True

        scene["narration_word_count"] = len(
            scene["narration"].split()
        )

    package["total_narration_words"] = sum(
        scene["narration_word_count"]
        for scene in package["scenes"]
    )

    build_voice_input(package)

    package["status"] = "instructions_ready"

    return package
