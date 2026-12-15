
from copy import deepcopy
import math

from .educational_scene_package import (
    create_scene_package,
    validate_scene_package,
    build_voice_input,
)


SUPPORTED_COMPONENTS = (
    "motion",
    "graph",
    "process",
    "network",
)


def format_value(value):
    """Convert structured values into readable text."""

    if isinstance(value, bool):
        return str(value)

    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Non-finite numerical value.")

        return f"{value:.4f}".rstrip("0").rstrip(".")

    if isinstance(value, (int, str)):
        return str(value)

    if isinstance(value, (list, tuple)):
        return ", ".join(
            format_value(item) for item in value
        )

    if isinstance(value, dict):
        return "; ".join(
            f"{key.replace('_', ' ')}: {format_value(item)}"
            for key, item in value.items()
        )

    return str(value)


def extract_scalar_facts(data, limit=6):
    """Extract readable facts without inventing values."""

    if not isinstance(data, dict):
        return []

    facts = []

    for key, value in data.items():

        if isinstance(value, bool):
            continue

        if isinstance(value, (str, int, float)):
            facts.append({
                "label": key.replace("_", " ").title(),
                "value": format_value(value),
            })

        if len(facts) >= limit:
            break

    return facts


def extract_learning_points(metadata):
    """Reuse existing educational information."""

    points = (
        metadata.get("learning_takeaways")
        or metadata.get("learning_objectives")
        or []
    )

    if not isinstance(points, list):
        return []

    return [
        point.strip()
        for point in points
        if isinstance(point, str) and point.strip()
    ][:4]


def extract_component_content(instruction):
    """Extract educational content from reusable components."""

    component = instruction["component_type"]
    config = instruction["config"]
    metadata = instruction.get("metadata", {})

    if component not in SUPPORTED_COMPONENTS:
        raise ValueError(
            f"Unsupported component: {component}"
        )

    content = {
        "component_type": component,
        "core_elements": [],
        "parameters": [],
        "results": [],
        "formula": (
            metadata.get("formula")
            or metadata.get("objective_function")
        ),
        "mathematical_model": metadata.get(
            "mathematical_model"
        ),
        "learning_points": extract_learning_points(
            metadata
        ),
        "visual_data": {},
    }

    simulation = metadata.get("simulation", {})

    if not isinstance(simulation, dict):
        simulation = {}

    parameters = (
        metadata.get("parameters")
        or simulation.get("parameters")
        or {}
    )

    results = (
        metadata.get("simulation_results")
        or simulation.get("results")
        or {}
    )

    content["parameters"] = extract_scalar_facts(
        parameters
    )

    content["results"] = extract_scalar_facts(
        results
    )

    if component == "motion":

        points = config.get("points", [])

        if len(points) < 2:
            raise ValueError(
                "Motion requires at least two points."
            )

        content["core_elements"] = [
            "Moving object",
            "Motion path",
            "Position",
            "Time progression",
        ]

        content["visual_data"] = {
            "object_type": config.get(
                "object_type", "dot"
            ),
            "point_count": len(points),
            "start_position": deepcopy(points[0]),
            "end_position": deepcopy(points[-1]),
            "has_timestamps": bool(
                config.get("timestamps")
            ),
        }

    elif component == "graph":

        points = config.get("points", [])

        if len(points) < 2:
            raise ValueError(
                "Graph requires at least two points."
            )

        x_label = config.get("x_label", "X")
        y_label = config.get("y_label", "Y")

        content["core_elements"] = [
            x_label,
            y_label,
            "Data points",
            "Mathematical relationship",
        ]

        content["visual_data"] = {
            "title": config.get(
                "title", "Educational Graph"
            ),
            "x_label": x_label,
            "y_label": y_label,
            "point_count": len(points),
            "first_point": deepcopy(points[0]),
            "last_point": deepcopy(points[-1]),
            "minimum_y": min(
                point[1] for point in points
            ),
            "maximum_y": max(
                point[1] for point in points
            ),
        }

    elif component == "process":

        stages = config.get("stages", [])

        if len(stages) < 2:
            raise ValueError(
                "Process requires at least two stages."
            )

        content["core_elements"] = [
            stage["label"] for stage in stages
        ]

        content["visual_data"] = {
            "stage_count": len(stages),
            "stages": deepcopy(stages),
        }

    elif component == "network":

        nodes = config.get("nodes", [])
        connections = config.get("connections", [])

        if len(nodes) < 2 or not connections:
            raise ValueError(
                "Network requires nodes and connections."
            )

        labels = {
            node["id"]: node.get(
                "label", node["id"]
            )
            for node in nodes
        }

        content["core_elements"] = list(
            labels.values()
        )

        content["visual_data"] = {
            "node_count": len(nodes),
            "connection_count": len(connections),
            "directed": config.get("directed", True),
            "nodes": deepcopy(nodes),
            "connections": [
                {
                    "source": labels[edge["source"]],
                    "target": labels[edge["target"]],
                    "label": edge.get("label", ""),
                }
                for edge in connections
            ],
        }

    return content


def build_scene_content(topic, content):
    """Create six educational content blocks."""

    component = content["component_type"]
    elements = content["core_elements"]
    data = content["visual_data"]
    parameters = content["parameters"]
    results = content["results"]
    formula = content["formula"]
    learning_points = content["learning_points"]

    element_text = ", ".join(elements[:6])

    introduction = (
        f"Let us understand {topic} through "
        f"a step-by-step visual explanation."
    )

    components = (
        f"The main elements are {element_text}. "
        "These elements help us understand the concept."
    )

    if component == "motion":

        mechanism = (
            "Observe how the object's position changes "
            "along its path as time progresses."
        )

        model = (
            f"The motion follows the relationship {formula}."
            if formula
            else
            "The motion is represented using a sequence "
            "of calculated positions."
        )

        example = (
            "The animation demonstrates the motion "
            "using calculated position data."
        )

    elif component == "graph":

        mechanism = (
            f"The graph shows how {data['y_label']} "
            f"changes in relation to {data['x_label']}."
        )

        model = (
            f"The governing relationship is {formula}."
            if formula
            else
            "The plotted points represent the "
            "relationship between the two variables."
        )

        first = data["first_point"]
        last = data["last_point"]

        example = (
            f"The plotted example starts at "
            f"{format_value(first[0])}, "
            f"{format_value(first[1])} and ends at "
            f"{format_value(last[0])}, "
            f"{format_value(last[1])}."
        )

    elif component == "process":

        stages = data["stages"]

        mechanism = (
            "The process progresses through "
            + ", ".join(
                stage["label"] for stage in stages
            )
            + "."
        )

        middle = stages[len(stages) // 2]

        model = (
            middle.get("description")
            or f"An important stage is {middle['label']}."
        )

        final_stage = stages[-1]

        example = (
            f"Consider the final stage, "
            f"{final_stage['label']}. "
            + final_stage.get("description", "")
        )

    else:

        relation = data["connections"][0]

        direction = (
            "connects to"
            if data["directed"]
            else "is connected with"
        )

        mechanism = (
            f"Observe how {relation['source']} "
            f"{direction} {relation['target']}."
        )

        model = (
            f"The diagram contains {data['node_count']} "
            f"nodes and {data['connection_count']} "
            "connections."
        )

        example = (
            "Follow the connections to understand "
            "how the represented components interact."
        )

    if parameters:

        parameter_text = "; ".join(
            f"{item['label']} is {item['value']}"
            for item in parameters[:3]
        )

        components += f" In this model, {parameter_text}."

    if results:

        result_text = "; ".join(
            f"{item['label']} is {item['value']}"
            for item in results[:3]
        )

        example = (
            f"The calculated results are {result_text}."
        )

    summary = (
        " ".join(learning_points[:3])
        if learning_points
        else
        f"We have explored the main elements "
        f"and working mechanism of {topic}."
    )

    return [
        {
            "narration": introduction,
            "visual_strategy": "concept_introduction",
            "display_content": [topic],
        },
        {
            "narration": components,
            "visual_strategy": "component_highlighting",
            "display_content": elements,
        },
        {
            "narration": mechanism,
            "visual_strategy": "dynamic_demonstration",
            "display_content": deepcopy(data),
        },
        {
            "narration": model,
            "visual_strategy": "model_explanation",
            "display_content": {
                "formula": formula,
                "parameters": deepcopy(parameters),
                "model": content["mathematical_model"],
            },
        },
        {
            "narration": example,
            "visual_strategy": "example_visualization",
            "display_content": {
                "results": deepcopy(results),
                "visual_data": deepcopy(data),
            },
        },
        {
            "narration": summary,
            "visual_strategy": "learning_summary",
            "display_content": learning_points,
        },
    ]


def generate_scene_content(
    hybrid_result,
    target_duration=60,
):
    """Convert a successful hybrid result into six scenes."""

    if not isinstance(hybrid_result, dict):
        raise ValueError(
            "Hybrid result must be a dictionary."
        )

    if hybrid_result.get("status") != "success":
        raise ValueError(
            "Successful hybrid generation is required."
        )

    if not hybrid_result.get(
        "validation", {}
    ).get("valid"):
        raise ValueError(
            "A validated instruction is required."
        )

    instruction = deepcopy(
        hybrid_result["instruction"]
    )

    content = extract_component_content(
        instruction
    )

    package = create_scene_package(
        topic=hybrid_result["topic"],
        subject=hybrid_result.get("subject") or "Other",
        level=hybrid_result.get("level", "beginner"),
        dimension=hybrid_result.get("dimension", "2d"),
        target_duration=target_duration,
    )

    scene_content = build_scene_content(
        package["topic"],
        content,
    )

    for scene, generated in zip(
        package["scenes"],
        scene_content,
    ):

        scene.update(generated)

        scene["narration_word_count"] = len(
            scene["narration"].split()
        )

    package["source_instruction"] = instruction

    package["source_component"] = content[
        "component_type"
    ]

    package["generation_route"] = hybrid_result.get(
        "generation_route"
    )

    package["educational_content"] = content

    package["total_narration_words"] = sum(
        scene["narration_word_count"]
        for scene in package["scenes"]
    )

    package["status"] = "content_ready"

    validation = validate_scene_package(package)

    if not validation["valid"]:
        raise ValueError(validation["errors"])

    # Ensure all six narrations are available.
    build_voice_input(package)

    return package
