
"""
Educational Animation Component Capability Registry.

Defines the capabilities, configuration requirements,
supported dimensions and limitations of reusable
animation components.

This registry is used for educational animation planning
and intelligent component selection.
"""

from copy import deepcopy


# =============================================
# 1. Component capability definitions
# =============================================

COMPONENT_CAPABILITIES = {

    # -----------------------------------------
    # Motion Component
    # -----------------------------------------

    "motion": {

        "name": "Motion Component",

        "description": (
            "Visualizes the movement of an object "
            "along a defined path."
        ),

        "supported_dimensions": ["2d"],

        "capabilities": [
            "object_motion",
            "trajectory",
            "position_change",
            "time_based_movement",
            "path_following",
        ],

        "keywords": [
            "motion",
            "movement",
            "moving",
            "trajectory",
            "velocity",
            "acceleration",
            "gravity",
            "falling",
            "rotation",
            "oscillation",
            "pendulum",
            "displacement",
            "position",
            "path",
            "projectile",
        ],

        "applicable_subjects": [
            "Physics",
            "Mechanical Engineering",
            "Mathematics",
            "Computer Science",
            "Robotics",
            "Astronomy",
        ],

        "required_config_fields": [
            "points",
        ],

        "optional_config_fields": [
            "timestamps",
            "object_type",
            "object_size",
            "color",
            "duration",
            "show_path",
        ],

        "example_topics": [
            "Free Fall",
            "Projectile Motion",
            "Simple Pendulum",
            "Circular Motion",
            "Piston Movement",
        ],

        "limitations": [
            "Currently supports 2D animation only.",
            "Moves one primary object along a path.",
            "Requires valid trajectory coordinates.",
            "Does not simulate collisions automatically.",
            "Does not automatically calculate physical laws.",
        ],

        "status": "implemented",

    },


    # -----------------------------------------
    # Graph Component
    # -----------------------------------------

    "graph": {

        "name": "Graph Component",

        "description": (
            "Visualizes numerical data, mathematical "
            "functions and relationships between variables."
        ),

        "supported_dimensions": ["2d"],

        "capabilities": [
            "mathematical_function",
            "data_visualization",
            "variable_relationship",
            "numerical_trend",
            "optimization_progress",
            "curve_visualization",
        ],

        "keywords": [
            "graph",
            "plot",
            "function",
            "equation",
            "curve",
            "relationship",
            "trend",
            "growth",
            "decay",
            "waveform",
            "optimization",
            "loss",
            "sine",
            "cosine",
            "quadratic",
            "exponential",
        ],

        "applicable_subjects": [
            "Mathematics",
            "Physics",
            "Statistics",
            "Artificial Intelligence",
            "Machine Learning",
            "Electrical Engineering",
            "Economics",
            "Chemistry",
        ],

        "required_config_fields": [
            "points",
        ],

        "optional_config_fields": [
            "title",
            "x_label",
            "y_label",
            "x_range",
            "y_range",
            "x_length",
            "y_length",
            "color",
            "duration",
            "show_points",
            "animate_marker",
        ],

        "example_topics": [
            "Gradient Descent",
            "Ohm's Law",
            "Exponential Growth",
            "Sine Wave",
            "Quadratic Function",
        ],

        "limitations": [
            "Currently supports 2D animation only.",
            "Requires valid numerical data points.",
            "Supports a single primary plotted path.",
            "Does not derive mathematical equations automatically.",
        ],

        "status": "implemented",

    },


    # -----------------------------------------
    # Process Component
    # -----------------------------------------

    "process": {

        "name": "Process Component",

        "description": (
            "Visualizes educational processes through "
            "ordered stages and animated transitions."
        ),

        "supported_dimensions": ["2d"],

        "capabilities": [
            "sequential_process",
            "workflow",
            "step_by_step_explanation",
            "stage_progression",
            "algorithm_workflow",
            "event_sequence",
        ],

        "keywords": [
            "process",
            "steps",
            "stages",
            "workflow",
            "sequence",
            "procedure",
            "cycle",
            "transformation",
            "mechanism",
            "phases",
            "algorithm",
            "development",
            "production",
            "lifecycle",
            "chronology",
        ],

        "applicable_subjects": [
            "Biology",
            "Chemistry",
            "Geography",
            "History",
            "Computer Science",
            "Artificial Intelligence",
            "Machine Learning",
            "Mechanical Engineering",
            "Environmental Science",
        ],

        "required_config_fields": [
            "stages",
        ],

        "optional_config_fields": [
            "title",
            "layout",
            "duration",
            "animate_flow",
            "show_descriptions",
        ],

        "example_topics": [
            "Photosynthesis",
            "Water Cycle",
            "Compiler Working",
            "Cell Division",
            "Binary Search",
            "Rock Cycle",
        ],

        "limitations": [
            "Currently supports 2D animation only.",
            "Supports between 2 and 8 stages.",
            "Represents processes using sequential diagrams.",
            "Does not directly support branching processes.",
            "Does not automatically close cyclic processes.",
            "Does not simulate realistic biological structures.",
        ],

        "status": "implemented",

    },


    # -----------------------------------------
    # Network Component
    # -----------------------------------------

    "network": {

        "name": "Network Component",

        "description": (
            "Visualizes connected entities, branching "
            "decisions and information transmission."
        ),

        "supported_dimensions": ["2d"],

        "capabilities": [
            "connected_entities",
            "network_topology",
            "branching_decisions",
            "signal_transmission",
            "information_flow",
            "hierarchical_structure",
            "layered_architecture",
        ],

        "keywords": [
            "network",
            "node",
            "nodes",
            "connection",
            "connections",
            "neural",
            "neuron",
            "layers",
            "tree",
            "branch",
            "classification",
            "hierarchy",
            "router",
            "packet",
            "topology",
            "transmission",
            "architecture",
        ],

        "applicable_subjects": [
            "Computer Science",
            "Artificial Intelligence",
            "Machine Learning",
            "Information Technology",
            "Electrical Engineering",
            "Biology",
            "Data Science",
        ],

        "required_config_fields": [
            "nodes",
            "connections",
        ],

        "optional_config_fields": [
            "title",
            "layout",
            "directed",
            "animate_flow",
            "show_labels",
            "signal_path",
            "duration",
        ],

        "example_topics": [
            "Artificial Neural Network",
            "Decision Tree",
            "Computer Network",
            "Binary Tree",
            "Random Forest",
            "Food Web",
        ],

        "limitations": [
            "Currently supports 2D animation only.",
            "Supports between 2 and 30 nodes.",
            "Supports between 1 and 100 connections.",
            "Requires valid node identifiers.",
            "Does not calculate neural activations automatically.",
            "Does not simulate actual network protocols.",
        ],

        "status": "implemented",

    },

}


# =============================================
# 2. Get a specific component capability
# =============================================

def get_component_capability(component_type):

    if not isinstance(component_type, str):

        raise TypeError(
            "Component type must be a string."
        )

    component_type = (
        component_type.strip().lower()
    )

    capability = COMPONENT_CAPABILITIES.get(
        component_type
    )

    if capability is None:

        return None

    return deepcopy(capability)


# =============================================
# 3. Get all available capabilities
# =============================================

def get_all_capabilities():

    return deepcopy(
        COMPONENT_CAPABILITIES
    )


# =============================================
# 4. List available component types
# =============================================

def list_component_types():

    return list(
        COMPONENT_CAPABILITIES.keys()
    )


# =============================================
# 5. Find components supporting a dimension
# =============================================

def get_components_by_dimension(dimension):

    if not isinstance(dimension, str):

        raise TypeError(
            "Dimension must be a string."
        )

    dimension = dimension.strip().lower()

    if dimension not in ("2d", "3d"):

        raise ValueError(
            "Dimension must be 2d or 3d."
        )

    return [

        component_type

        for component_type, capability
        in COMPONENT_CAPABILITIES.items()

        if dimension in capability[
            "supported_dimensions"
        ]

    ]


# =============================================
# 6. Find components by educational capability
# =============================================

def find_components_by_capability(
    capability_name
):

    if not isinstance(capability_name, str):

        raise TypeError(
            "Capability name must be a string."
        )

    capability_name = (
        capability_name.strip()
        .lower()
        .replace(" ", "_")
    )

    return [

        component_type

        for component_type, definition
        in COMPONENT_CAPABILITIES.items()

        if capability_name in definition[
            "capabilities"
        ]

    ]


# =============================================
# 7. Find components by educational subject
# =============================================

def get_components_for_subject(subject):

    if not isinstance(subject, str):

        raise TypeError(
            "Subject must be a string."
        )

    subject = subject.strip().casefold()

    return [

        component_type

        for component_type, capability
        in COMPONENT_CAPABILITIES.items()

        if subject in [

            item.casefold()

            for item in capability[
                "applicable_subjects"
            ]

        ]

    ]


# =============================================
# 8. Get configuration requirements
# =============================================

def get_configuration_requirements(
    component_type
):

    capability = get_component_capability(
        component_type
    )

    if capability is None:

        raise ValueError(
            f"Unknown component: {component_type}"
        )

    return {

        "component_type": (
            component_type.strip().lower()
        ),

        "required_fields": capability[
            "required_config_fields"
        ],

        "optional_fields": capability[
            "optional_config_fields"
        ],

        "supported_dimensions": capability[
            "supported_dimensions"
        ],

    }


# =============================================
# 9. Generate a compact capability summary
# =============================================

def get_capability_summary():

    return [

        {
            "component_type": component_type,

            "name": capability["name"],

            "supported_dimensions": capability[
                "supported_dimensions"
            ].copy(),

            "capability_count": len(
                capability["capabilities"]
            ),

            "status": capability["status"],
        }

        for component_type, capability
        in COMPONENT_CAPABILITIES.items()

    ]
