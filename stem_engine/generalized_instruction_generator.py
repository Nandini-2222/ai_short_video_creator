
"""
Generalized Educational Animation Instruction Generator.

Converts structured educational data into reusable
animation instructions.

Supports:
    - Motion
    - Graph
    - Process
    - Network

Uses the existing component selector, capability
registry, instruction schema and validation engine.
"""

import math
from copy import deepcopy

from .component_selector import select_component

from .component_capabilities import (
    get_component_capability,
    get_configuration_requirements,
)

from animation_engine.instructions.instruction_schema import (
    create_instruction,
)

from animation_engine.instructions.instruction_validator import (
    validate_instruction,
)


# =============================================
# 1. General configuration defaults
# =============================================

DEFAULT_CONFIGURATIONS = {

    "motion": {
        "object_type": "circle",
        "object_size": 0.25,
        "color": "yellow",
        "duration": 5,
        "show_path": True,
    },

    "graph": {
        "x_label": "X",
        "y_label": "Y",
        "color": "blue",
        "duration": 5,
        "show_points": False,
        "animate_marker": True,
        "x_length": 8,
    },

    "process": {
        "layout": "horizontal",
        "duration": 6,
        "animate_flow": True,
        "show_descriptions": True,
    },

    "network": {
        "layout": "horizontal",
        "directed": True,
        "animate_flow": True,
        "show_labels": True,
        "signal_path": [],
        "duration": 6,
    },

}

STAGE_COLORS = [
    "blue",
    "purple",
    "orange",
    "green",
    "yellow",
    "red",
]


# =============================================
# 2. Validate numerical data points
# =============================================

def validate_points(points, maximum_points=1000):

    if not isinstance(points, (list, tuple)):
        raise TypeError(
            "Points must be a list or tuple."
        )

    if not 2 <= len(points) <= maximum_points:
        raise ValueError(
            f"Points must contain between 2 and "
            f"{maximum_points} coordinates."
        )

    validated_points = []

    for index, point in enumerate(points):

        if not isinstance(point, (list, tuple)):
            raise TypeError(
                f"Point {index} must be a coordinate pair."
            )

        if len(point) != 2:
            raise ValueError(
                f"Point {index} must contain X and Y."
            )

        validated_point = []

        for value in point:

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
            ):
                raise TypeError(
                    "Coordinates must be numerical."
                )

            if not math.isfinite(value):
                raise ValueError(
                    "Coordinates must be finite."
                )

            validated_point.append(float(value))

        validated_points.append(validated_point)

    return validated_points


# =============================================
# 3. Motion configuration builder
# =============================================

def build_motion_config(topic, data):

    config = deepcopy(
        DEFAULT_CONFIGURATIONS["motion"]
    )

    config.update(deepcopy(data))

    if "points" not in config:
        raise ValueError(
            "Motion requires trajectory points."
        )

    config["points"] = validate_points(
        config["points"]
    )

    return config


# =============================================
# 4. Graph configuration builder
# =============================================

def build_graph_config(topic, data):

    config = deepcopy(
        DEFAULT_CONFIGURATIONS["graph"]
    )

    config["title"] = topic

    config.update(deepcopy(data))

    if "points" not in config:
        raise ValueError(
            "Graph requires numerical data points."
        )

    config["points"] = validate_points(
        config["points"]
    )

    return config


# =============================================
# 5. Process configuration builder
# =============================================

def build_process_config(topic, data):

    config = deepcopy(
        DEFAULT_CONFIGURATIONS["process"]
    )

    config["title"] = topic

    config.update(deepcopy(data))

    stages = config.get("stages")

    if not isinstance(stages, list):
        raise TypeError(
            "Process stages must be a list."
        )

    if not 2 <= len(stages) <= 8:
        raise ValueError(
            "A process requires 2 to 8 stages."
        )

    normalized_stages = []

    for index, stage in enumerate(stages):

        # Accept a simple stage name

        if isinstance(stage, str):

            stage = {
                "label": stage,
            }

        elif isinstance(stage, dict):

            stage = deepcopy(stage)

        else:

            raise TypeError(
                "Each stage must be a string "
                "or dictionary."
            )

        allowed_stage_fields = {
            "id",
            "label",
            "description",
            "color",
        }

        unknown_fields = (
            set(stage) - allowed_stage_fields
        )

        if unknown_fields:
            raise ValueError(
                f"Unknown stage fields: "
                f"{sorted(unknown_fields)}"
            )

        stage.setdefault(
            "id",
            f"stage_{index + 1}",
        )

        stage.setdefault(
            "description",
            "",
        )

        stage.setdefault(
            "color",
            STAGE_COLORS[
                index % len(STAGE_COLORS)
            ],
        )

        normalized_stages.append(stage)

    config["stages"] = normalized_stages

    return config


# =============================================
# 6. Network configuration builder
# =============================================

def build_network_config(topic, data):

    config = deepcopy(
        DEFAULT_CONFIGURATIONS["network"]
    )

    config["title"] = topic

    config.update(deepcopy(data))

    nodes = config.get("nodes")

    connections = config.get("connections")

    if not isinstance(nodes, list):
        raise TypeError(
            "Network nodes must be a list."
        )

    if not isinstance(connections, list):
        raise TypeError(
            "Network connections must be a list."
        )

    if not 2 <= len(nodes) <= 30:
        raise ValueError(
            "Network requires 2 to 30 nodes."
        )

    if not 1 <= len(connections) <= 100:
        raise ValueError(
            "Network requires 1 to 100 connections."
        )

    allowed_node_fields = {
        "id",
        "label",
        "layer",
        "color",
        "shape",
        "position",
    }

    allowed_connection_fields = {
        "source",
        "target",
        "label",
        "color",
        "weight",
    }

    normalized_nodes = []

    for node in nodes:

        if not isinstance(node, dict):
            raise TypeError(
                "Each node must be a dictionary."
            )

        node = deepcopy(node)

        unknown_fields = (
            set(node) - allowed_node_fields
        )

        if unknown_fields:
            raise ValueError(
                f"Unknown node fields: "
                f"{sorted(unknown_fields)}"
            )

        node.setdefault(
            "label",
            node.get("id", ""),
        )

        node.setdefault("color", "blue")

        node.setdefault("shape", "circle")

        node.setdefault("layer", 0)

        normalized_nodes.append(node)

    normalized_connections = []

    for connection in connections:

        if not isinstance(connection, dict):
            raise TypeError(
                "Each connection must be a dictionary."
            )

        connection = deepcopy(connection)

        unknown_fields = (
            set(connection)
            - allowed_connection_fields
        )

        if unknown_fields:
            raise ValueError(
                f"Unknown connection fields: "
                f"{sorted(unknown_fields)}"
            )

        connection.setdefault(
            "color",
            "white",
        )

        normalized_connections.append(
            connection
        )

    config["nodes"] = normalized_nodes

    config["connections"] = (
        normalized_connections
    )

    return config


# =============================================
# 7. Configuration builder registry
# =============================================

CONFIG_BUILDERS = {

    "motion": build_motion_config,

    "graph": build_graph_config,

    "process": build_process_config,

    "network": build_network_config,

}


# =============================================
# 8. Validate configuration field names
# =============================================

def validate_configuration_fields(
    component_type,
    data,
):

    requirements = (
        get_configuration_requirements(
            component_type
        )
    )

    allowed_fields = set(
        requirements["required_fields"]
        + requirements["optional_fields"]
    )

    unknown_fields = (
        set(data) - allowed_fields
    )

    if unknown_fields:

        raise ValueError(
            f"Unsupported configuration fields: "
            f"{sorted(unknown_fields)}"
        )

    missing_fields = [

        field

        for field in requirements[
            "required_fields"
        ]

        if field not in data

    ]

    if missing_fields:

        raise ValueError(
            f"Missing required fields: "
            f"{missing_fields}"
        )

    return True


# =============================================
# 9. Generalized instruction generation
# =============================================

def generate_generalized_instruction(
    topic,
    educational_data,
    subject="",
    dimension="2d",
    component_type=None,
    visualization_requirements=None,
    learning_takeaways=None,
):

    selection_result = None

    try:

        # -------------------------------------
        # Validate input
        # -------------------------------------

        if not isinstance(topic, str):
            raise TypeError(
                "Topic must be a string."
            )

        topic = topic.strip()

        if not topic:
            raise ValueError(
                "Topic cannot be empty."
            )

        if len(topic) > 200:
            raise ValueError(
                "Topic cannot exceed 200 characters."
            )

        if not isinstance(subject, str):
            raise TypeError(
                "Subject must be a string."
            )

        if not isinstance(
            educational_data, dict
        ):
            raise TypeError(
                "Educational data must be a dictionary."
            )

        if not isinstance(dimension, str):
            raise TypeError(
                "Dimension must be a string."
            )

        dimension = dimension.strip().lower()

        if dimension not in ("2d", "3d"):
            raise ValueError(
                "Dimension must be 2d or 3d."
            )

        if learning_takeaways is None:
            learning_takeaways = []

        if not isinstance(
            learning_takeaways, list
        ):
            raise TypeError(
                "Learning takeaways must be a list."
            )

        if len(learning_takeaways) > 5:
            raise ValueError(
                "A maximum of 5 takeaways is allowed."
            )

        if not all(
            isinstance(item, str)
            and 0 < len(item.strip()) <= 180
            for item in learning_takeaways
        ):
            raise ValueError(
                "Each takeaway must be a non-empty "
                "string of at most 180 characters."
            )

        # -------------------------------------
        # Automatically select component
        # -------------------------------------

        if component_type is None:

            selection_result = select_component(

                topic=topic,

                subject=subject,

                dimension=dimension,

                visualization_requirements=(
                    visualization_requirements
                ),

            )

            if selection_result["status"] != "success":

                return {

                    "status": selection_result[
                        "status"
                    ],

                    "topic": topic,

                    "instruction": None,

                    "selection": selection_result,

                    "message": selection_result.get(
                        "message"
                    ),

                }

            component_type = selection_result[
                "selected_component"
            ]

        else:

            if not isinstance(component_type, str):
                raise TypeError(
                    "Component type must be a string."
                )

            component_type = (
                component_type.strip().lower()
            )

        # -------------------------------------
        # Check component compatibility
        # -------------------------------------

        capability = get_component_capability(
            component_type
        )

        if (
            capability is None
            or component_type not in CONFIG_BUILDERS
        ):
            raise ValueError(
                f"Unsupported component: "
                f"{component_type}"
            )

        if dimension not in capability[
            "supported_dimensions"
        ]:

            return {

                "status": "unsupported_dimension",

                "topic": topic,

                "component_type": component_type,

                "instruction": None,

                "message": (
                    f"{component_type} does not "
                    f"support {dimension} animation."
                ),

            }

        # -------------------------------------
        # Validate configuration fields
        # -------------------------------------

        validate_configuration_fields(
            component_type,
            educational_data,
        )

        # -------------------------------------
        # Build component configuration
        # -------------------------------------

        builder = CONFIG_BUILDERS[
            component_type
        ]

        config = builder(
            topic,
            educational_data,
        )

        # Bound the requested animation duration

        duration = config.get("duration", 5)

        if (
            isinstance(duration, bool)
            or not isinstance(duration, (int, float))
            or not math.isfinite(duration)
            or not 0.1 <= duration <= 30
        ):
            raise ValueError(
                "Duration must be between "
                "0.1 and 30 seconds."
            )

        # -------------------------------------
        # Create standard animation instruction
        # -------------------------------------

        instruction = create_instruction(

            component_type=component_type,

            dimension=dimension,

            instruction_id=(
                f"generalized_{component_type}_001"
            ),

            description=topic,

            config=config,

            metadata={

                "topic": topic,

                "subject": subject,

                "generation_mode": "generalized",

                "data_source": (
                    "provided_structured_data"
                ),

                "learning_takeaways": (
                    learning_takeaways
                ),

                "selection_method": (
                    "automatic"
                    if selection_result is not None
                    else "explicit"
                ),

                "factual_accuracy_verified": False,

            },

        )

        # -------------------------------------
        # Reuse existing Instruction Validator
        # -------------------------------------

        validation_result = validate_instruction(
            instruction
        )

        if not validation_result["valid"]:

            return {

                "status": "validation_failed",

                "topic": topic,

                "component_type": component_type,

                "instruction": None,

                "errors": validation_result[
                    "errors"
                ],

                "validation": validation_result,

            }

        # -------------------------------------
        # Return successful instruction
        # -------------------------------------

        return {

            "status": "success",

            "topic": topic,

            "subject": subject,

            "dimension": dimension,

            "component_type": component_type,

            "generation_mode": "generalized",

            "instruction": instruction.to_dict(),

            "selection": selection_result,

            "validation": validation_result,

        }

    except (
        TypeError,
        ValueError,
        KeyError,
        OverflowError,
    ) as error:

        return {

            "status": "generation_failed",

            "topic": topic,

            "component_type": component_type,

            "instruction": None,

            "errors": [

                {
                    "error_type": type(error).__name__,
                    "message": str(error),
                }

            ],

        }


# =============================================
# 10. List available configuration builders
# =============================================

def get_available_builders():

    return list(
        CONFIG_BUILDERS.keys()
    )


# =============================================
# 11. Format generation results
# =============================================

def format_generation_result(result):

    lines = [

        "=" * 55,

        "GENERALIZED INSTRUCTION GENERATION",

        "=" * 55,

        f"Topic: {result.get('topic')}",

        f"Status: {result.get('status')}",

        (
            "Component: "
            f"{result.get('component_type')}"
        ),

        (
            "Generation Mode: "
            f"{result.get('generation_mode')}"
        ),

    ]

    if result.get("instruction"):

        instruction = result["instruction"]

        lines.append(
            f"Instruction ID: "
            f"{instruction['instruction_id']}"
        )

        lines.append(
            f"Dimension: "
            f"{instruction['dimension']}"
        )

        lines.append(
            f"Configuration Fields: "
            f"{list(instruction['config'].keys())}"
        )

    for error in result.get("errors", []):

        lines.append(
            f"Error: {error['message']}"
        )

    if result.get("message"):

        lines.append(result["message"])

    lines.append("=" * 55)

    return "\n".join(lines)
