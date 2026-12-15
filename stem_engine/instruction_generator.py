"""
Automatic Educational Animation Instruction Generator.

Converts registered educational topics into structured
animation instructions using deterministic calculations.
"""

import math

from .concept_processor import process_topic

from .simulation_engine.physics import (
    simulate_free_fall,
)

from .simulation_engine.optimization import (
    simulate_gradient_descent,
)

from animation_engine.instructions.instruction_schema import (
    create_instruction,
)

from animation_engine.instructions.instruction_validator import (
    validate_instruction,
)


# =============================================
# 1. Free Fall instruction generator
# =============================================

def generate_free_fall_instruction():

    simulation = simulate_free_fall(
        initial_height=10.0,
        initial_velocity=0.0,
        gravity=9.81,
        fps=30,
    )

    frames = simulation["frames"]

    points = [
        [0, -2.2 + frame["height"] * 0.4]
        for frame in frames
    ]

    timestamps = [
        frame["time"]
        for frame in frames
    ]

    return create_instruction(

        component_type="motion",

        instruction_id="free_fall_001",

        description="Free Fall under Gravity",

        config={
            "points": points,
            "timestamps": timestamps,
            "object_type": "circle",
            "object_size": 0.25,
            "color": "yellow",
            "duration": 4,
            "show_path": True,
        },

        metadata={
            "subject": "Physics",
            "concept_id": "free_fall",
            "formula": "h = h0 + v0*t - 0.5*g*t^2",
            "parameters": simulation["parameters"],
            "simulation_results": simulation["results"],
        },
    )


# =============================================
# 2. Projectile Motion instruction generator
# =============================================

def generate_projectile_instruction():

    initial_speed = 10.0

    launch_angle = 45.0

    gravity = 9.81

    angle = math.radians(launch_angle)

    horizontal_velocity = (
        initial_speed * math.cos(angle)
    )

    vertical_velocity = (
        initial_speed * math.sin(angle)
    )

    flight_time = (
        2 * vertical_velocity / gravity
    )

    maximum_height = (
        vertical_velocity ** 2
        / (2 * gravity)
    )

    horizontal_range = (
        horizontal_velocity * flight_time
    )

    points = []

    timestamps = []

    for index in range(121):

        t = flight_time * index / 120

        x = horizontal_velocity * t

        y = (
            vertical_velocity * t
            - 0.5 * gravity * t ** 2
        )

        y = max(0.0, y)

        points.append([
            -4.0 + x * 0.8,
            -2.0 + y * 0.8,
        ])

        timestamps.append(t)

    return create_instruction(

        component_type="motion",

        instruction_id="projectile_001",

        description="Projectile Motion",

        config={
            "points": points,
            "timestamps": timestamps,
            "object_type": "circle",
            "object_size": 0.25,
            "color": "orange",
            "duration": 5,
            "show_path": True,
        },

        metadata={
            "subject": "Physics",
            "concept_id": "projectile_motion",
            "parameters": {
                "initial_speed_m_s": initial_speed,
                "launch_angle_degrees": launch_angle,
                "gravity_m_s2": gravity,
            },
            "simulation_results": {
                "flight_time_seconds": flight_time,
                "maximum_height_m": maximum_height,
                "horizontal_range_m": horizontal_range,
            },
        },
    )


# =============================================
# 3. Gradient Descent instruction generator
# =============================================

def generate_gradient_descent_instruction():

    simulation = simulate_gradient_descent(

        initial_x=2.5,

        learning_rate=0.2,

        max_iterations=30,

        tolerance=0.001,

    )

    points = [

        [
            step["iteration"],
            step["loss"],
        ]

        for step in simulation["steps"]

    ]

    return create_instruction(

        component_type="graph",

        instruction_id="gradient_descent_001",

        description="Gradient Descent Loss Reduction",

        config={
            "title": "Gradient Descent: Loss Reduction",
            "points": points,
            "x_label": "Iteration",
            "y_label": "Loss",
            "color": "green",
            "duration": 5,
            "show_points": True,
            "animate_marker": True,
            "x_length": 8,
        },

        metadata={
            "subject": "Artificial Intelligence and Machine Learning",
            "concept_id": "gradient_descent",
            "objective_function": "f(x) = x^2",
            "parameters": simulation["parameters"],
            "simulation_results": simulation["results"],
        },
    )


# =============================================
# 4. Ohm's Law instruction generator
# =============================================

def generate_ohms_law_instruction():

    resistance = 5.0

    points = []

    for index in range(21):

        current = index * 0.1

        voltage = current * resistance

        points.append([
            current,
            voltage,
        ])

    return create_instruction(

        component_type="graph",

        instruction_id="ohms_law_001",

        description="Voltage and Current Relationship",

        config={
            "title": "Ohm's Law",
            "points": points,
            "x_label": "Current (A)",
            "y_label": "Voltage (V)",
            "x_range": [0, 2.5, 0.5],
            "y_range": [0, 12, 2],
            "color": "blue",
            "duration": 5,
            "show_points": True,
            "animate_marker": True,
            "x_length": 8,
        },

        metadata={
            "subject": "Electrical and Electronics Engineering",
            "concept_id": "ohms_law",
            "formula": "V = I * R",
            "parameters": {
                "resistance_ohms": resistance,
                "maximum_current_a": 2.0,
            },
            "simulation_results": {
                "maximum_voltage_v": 10.0,
            },
        },
    )

# =============================================
# Reusable process instruction generator
# =============================================

def build_process_instruction(
    concept_id,
    title,
    subject,
    stages,
    takeaways,
    layout="horizontal",
    duration=6,
):

    return create_instruction(

        component_type="process",

        instruction_id=f"{concept_id}_001",

        description=title,

        config={
            "title": title,
            "layout": layout,
            "duration": duration,
            "animate_flow": True,
            "show_descriptions": True,
            "stages": stages,
        },

        metadata={
            "concept_id": concept_id,
            "subject": subject,
            "learning_takeaways": takeaways,
            "visualization_type": "sequential_process",
        },

    )


# =============================================
# Biology: Photosynthesis
# =============================================

def generate_photosynthesis_instruction():

    return build_process_instruction(

        concept_id="photosynthesis",

        title="Photosynthesis",

        subject="Biology",

        stages=[

            {
                "label": "Inputs",
                "description": (
                    "Plants use sunlight, water "
                    "and carbon dioxide."
                ),
                "color": "blue",
            },

            {
                "label": "Photosynthesis",
                "description": (
                    "Chlorophyll captures light energy "
                    "to help produce sugars."
                ),
                "color": "green",
            },

            {
                "label": "Outputs",
                "description": (
                    "Sugars store chemical energy "
                    "and oxygen is released."
                ),
                "color": "yellow",
            },

        ],

        takeaways=[
            "Sunlight provides energy.",
            "Water and carbon dioxide are used.",
            "Plants produce sugars and release oxygen.",
        ],

        duration=6,

    )


# =============================================
# Geography: Water Cycle
# =============================================

def generate_water_cycle_instruction():

    return build_process_instruction(

        concept_id="water_cycle",

        title="Water Cycle",

        subject="Geography",

        stages=[

            {
                "label": "Evaporation",
                "description": (
                    "Solar energy causes liquid "
                    "water to become water vapor."
                ),
                "color": "orange",
            },

            {
                "label": "Condensation",
                "description": (
                    "Water vapor cools and forms "
                    "tiny water droplets."
                ),
                "color": "blue",
            },

            {
                "label": "Precipitation",
                "description": (
                    "Water falls as rain, snow "
                    "or other precipitation."
                ),
                "color": "purple",
            },

            {
                "label": "Collection",
                "description": (
                    "Water collects on Earth's surface "
                    "or enters the ground."
                ),
                "color": "green",
            },

        ],

        takeaways=[
            "Solar energy drives evaporation.",
            "Condensation helps form clouds.",
            "Precipitation returns water to Earth.",
            "The water cycle continuously repeats.",
        ],

        duration=6,

    )


# =============================================
# Computer Science: Compiler Working
# =============================================

def generate_compiler_instruction():

    return build_process_instruction(

        concept_id="compiler_working",

        title="Compiler Working",

        subject="Computer Science",

        layout="vertical",

        stages=[

            {
                "label": "Source Code",
                "description": (
                    "The programmer writes "
                    "instructions in a language."
                ),
                "color": "blue",
            },

            {
                "label": "Lexical Analysis",
                "description": (
                    "Source code is divided "
                    "into meaningful tokens."
                ),
                "color": "green",
            },

            {
                "label": "Syntax Analysis",
                "description": (
                    "The parser checks the "
                    "grammatical structure."
                ),
                "color": "yellow",
            },

            {
                "label": "Semantic Analysis",
                "description": (
                    "The compiler checks meaning, "
                    "types and language rules."
                ),
                "color": "purple",
            },

            {
                "label": "Code Generation",
                "description": (
                    "The compiler produces target code."
                ),
                "color": "orange",
            },

        ],

        takeaways=[
            "Lexical analysis identifies tokens.",
            "Syntax analysis checks structure.",
            "Semantic analysis checks language rules.",
            "Code generation produces target code.",
        ],

        duration=7,

    )


# =============================================
# AI/ML: Model Training
# =============================================

def generate_model_training_instruction():

    return build_process_instruction(

        concept_id="model_training",

        title="Machine Learning Model Training",

        subject=(
            "Artificial Intelligence and Machine Learning"
        ),

        stages=[

            {
                "label": "Data Collection",
                "description": (
                    "Collect relevant data "
                    "for the learning problem."
                ),
                "color": "blue",
            },

            {
                "label": "Preprocessing",
                "description": (
                    "Split and prepare data "
                    "while avoiding data leakage."
                ),
                "color": "orange",
            },

            {
                "label": "Model Training",
                "description": (
                    "The algorithm learns patterns "
                    "from training data."
                ),
                "color": "purple",
            },

            {
                "label": "Evaluation",
                "description": (
                    "Measure model performance "
                    "using held-out data."
                ),
                "color": "green",
            },

        ],

        takeaways=[
            "Relevant data is collected and prepared.",
            "Models learn patterns from training data.",
            "Evaluation measures generalization.",
            "Data leakage must be avoided.",
        ],

        duration=6,

    )


# =============================================
# Reusable network instruction builder
# =============================================

def build_network_instruction(
    concept_id,
    title,
    subject,
    nodes,
    connections,
    takeaways,
    layout="horizontal",
    directed=True,
    show_labels=True,
    signal_path=None,
    duration=6,
    extra_metadata=None,
):

    metadata = {
        "concept_id": concept_id,
        "subject": subject,
        "learning_takeaways": takeaways,
        "visualization_type": "network",
    }

    if extra_metadata:
        metadata.update(extra_metadata)

    return create_instruction(

        component_type="network",

        instruction_id=f"{concept_id}_001",

        description=title,

        config={
            "title": title,
            "layout": layout,
            "directed": directed,
            "animate_flow": True,
            "show_labels": show_labels,
            "duration": duration,
            "nodes": nodes,
            "connections": connections,
            "signal_path": signal_path or [],
        },

        metadata=metadata,

    )


# =============================================
# AI/ML: Artificial Neural Network
# =============================================

def generate_neural_network_instruction():

    nodes = []

    connections = []

    # Define network architecture

    architecture = [2, 3, 1]

    prefixes = ["i", "h", "o"]

    colors = ["blue", "purple", "green"]

    # Automatically generate network nodes

    for layer_index, layer_size in enumerate(
        architecture
    ):

        for node_index in range(layer_size):

            node_id = (
                f"{prefixes[layer_index]}"
                f"{node_index + 1}"
            )

            nodes.append({
                "id": node_id,
                "label": node_id.upper(),
                "layer": layer_index,
                "color": colors[layer_index],
                "shape": "circle",
            })

    # Automatically connect adjacent layers

    for layer_index in range(
        len(architecture) - 1
    ):

        for source_index in range(
            architecture[layer_index]
        ):

            for target_index in range(
                architecture[layer_index + 1]
            ):

                connections.append({

                    "source": (
                        f"{prefixes[layer_index]}"
                        f"{source_index + 1}"
                    ),

                    "target": (
                        f"{prefixes[layer_index + 1]}"
                        f"{target_index + 1}"
                    ),

                    "color": "white",

                })

    return build_network_instruction(

        concept_id="neural_network",

        title="Artificial Neural Network",

        subject=(
            "Artificial Intelligence and Machine Learning"
        ),

        nodes=nodes,

        connections=connections,

        layout="horizontal",

        directed=True,

        show_labels=False,

        duration=7,

        takeaways=[
            "Input neurons receive feature values.",
            "Hidden layers transform input information.",
            "Weights influence neuron outputs.",
            "Activation functions transform weighted inputs.",
            "The output layer produces a prediction.",
        ],

        extra_metadata={
            "network_architecture": architecture,
            "node_count": len(nodes),
            "connection_count": len(connections),
            "animation_type": "conceptual_signal_flow",
        },

    )


# =============================================
# AI/ML: Decision Tree
# =============================================

def generate_decision_tree_instruction():

    # Example input values

    marks = 80

    attendance = 90

    # Define decision thresholds

    marks_threshold = 40

    attendance_threshold = 75

    # Calculate the decision path

    signal_path = ["root"]

    if marks < marks_threshold:

        signal_path.append("fail")

        prediction = "Fail"

    else:

        signal_path.append("attendance")

        if attendance >= attendance_threshold:

            signal_path.append("pass")

            prediction = "Pass"

        else:

            signal_path.append("review")

            prediction = "Review"

    nodes = [

        {
            "id": "root",
            "label": f"Marks >= {marks_threshold}?",
            "layer": 0,
            "color": "blue",
            "shape": "rectangle",
        },

        {
            "id": "attendance",
            "label": f"Attendance >= {attendance_threshold}%?",
            "layer": 1,
            "color": "purple",
            "shape": "rectangle",
        },

        {
            "id": "fail",
            "label": "Fail",
            "layer": 1,
            "color": "red",
            "shape": "rectangle",
        },

        {
            "id": "pass",
            "label": "Pass",
            "layer": 2,
            "color": "green",
            "shape": "rectangle",
        },

        {
            "id": "review",
            "label": "Review",
            "layer": 2,
            "color": "orange",
            "shape": "rectangle",
        },

    ]

    connections = [

        {
            "source": "root",
            "target": "attendance",
            "label": "Yes",
        },

        {
            "source": "root",
            "target": "fail",
            "label": "No",
        },

        {
            "source": "attendance",
            "target": "pass",
            "label": "Yes",
        },

        {
            "source": "attendance",
            "target": "review",
            "label": "No",
        },

    ]

    return build_network_instruction(

        concept_id="decision_tree",

        title="Decision Tree Classification",

        subject=(
            "Artificial Intelligence and Machine Learning"
        ),

        nodes=nodes,

        connections=connections,

        layout="vertical",

        directed=True,

        show_labels=True,

        signal_path=signal_path,

        duration=5,

        takeaways=[
            "Decision nodes evaluate feature values.",
            "Branches represent decision outcomes.",
            f"Example marks: {marks}",
            f"Example attendance: {attendance}%",
            f"Predicted class: {prediction}",
        ],

        extra_metadata={
            "input_values": {
                "marks": marks,
                "attendance": attendance,
            },
            "thresholds": {
                "marks": marks_threshold,
                "attendance": attendance_threshold,
            },
            "prediction": prediction,
            "decision_path": signal_path,
            "animation_type": "rule_based_classification",
        },

    )


# =============================================
# Computer Science: Computer Network
# =============================================

def generate_computer_network_instruction():

    nodes = [

        {
            "id": "client_a",
            "label": "Client A",
            "position": [-4, 1.5],
            "color": "blue",
            "shape": "rectangle",
        },

        {
            "id": "client_b",
            "label": "Client B",
            "position": [-4, -1.5],
            "color": "blue",
            "shape": "rectangle",
        },

        {
            "id": "router",
            "label": "Router",
            "position": [0, 0],
            "color": "purple",
            "shape": "rectangle",
        },

        {
            "id": "server",
            "label": "Server",
            "position": [4, 1.5],
            "color": "green",
            "shape": "rectangle",
        },

        {
            "id": "client_c",
            "label": "Client C",
            "position": [4, -1.5],
            "color": "blue",
            "shape": "rectangle",
        },

    ]

    connections = [

        {
            "source": "client_a",
            "target": "router",
        },

        {
            "source": "client_b",
            "target": "router",
        },

        {
            "source": "router",
            "target": "server",
        },

        {
            "source": "router",
            "target": "client_c",
        },

    ]

    # Request and response transmission path

    request_path = [
        "client_a",
        "router",
        "server",
    ]

    response_path = list(
        reversed(request_path)
    )

    signal_path = (
        request_path + response_path[1:]
    )

    return build_network_instruction(

        concept_id="computer_network",

        title="Computer Network: Data Transmission",

        subject="Computer Science",

        nodes=nodes,

        connections=connections,

        layout="custom",

        directed=False,

        show_labels=False,

        signal_path=signal_path,

        duration=6,

        takeaways=[
            "Clients send requests to servers.",
            "Routers forward packets between networks.",
            "Servers process requests.",
            "Responses return to the requesting client.",
        ],

        extra_metadata={
            "request_path": request_path,
            "response_path": response_path,
            "transmission_path": signal_path,
            "animation_type": "request_response_flow",
        },

    )


# =============================================
# 5. Instruction generator registry
# =============================================

INSTRUCTION_GENERATORS = {

    "free_fall": generate_free_fall_instruction,

    "projectile_motion": generate_projectile_instruction,

    "gradient_descent": generate_gradient_descent_instruction,

    "ohms_law": generate_ohms_law_instruction,

    "photosynthesis": generate_photosynthesis_instruction,

    "water_cycle": generate_water_cycle_instruction,

    "compiler_working": generate_compiler_instruction,

    "model_training": generate_model_training_instruction,

    "neural_network": generate_neural_network_instruction,

    "decision_tree": generate_decision_tree_instruction,

    "computer_network": generate_computer_network_instruction,
}


# =============================================
# 6. Main automatic instruction generator
# =============================================

def generate_animation_instruction(
    topic,
    dimension="2d",
):

    if not isinstance(topic, str):

        raise TypeError(
            "Topic must be a string."
        )

    if not isinstance(dimension, str):

        raise TypeError(
            "Dimension must be a string."
        )

    dimension = dimension.strip().lower()

    # Identify educational concept

    topic_result = process_topic(topic)

    if topic_result["status"] != "matched":

        return {
            "status": topic_result["status"],
            "topic": topic,
            "message": topic_result.get("message"),
            "topic_result": topic_result,
            "instruction": None,
        }

    concept_id = topic_result["concept_id"]

    # Check animation dimension

    if dimension != "2d":

        return {
            "status": "unsupported_dimension",
            "topic": topic,
            "concept_id": concept_id,
            "message": "Only 2D instruction generation is currently implemented.",
            "instruction": None,
        }

    # Select the appropriate generator

    generator = INSTRUCTION_GENERATORS.get(
        concept_id
    )

    if generator is None:

        return {
            "status": "not_implemented",
            "topic": topic,
            "concept_id": concept_id,
            "message": (
                f"The concept '{concept_id}' is recognized, "
                "but its instruction generator is not implemented yet."
            ),
            "instruction": None,
        }

    # Generate structured instruction

    instruction = generator()

    # Validate the generated instruction

    validation_result = validate_instruction(
        instruction
    )

    if not validation_result["valid"]:

        return {
            "status": "validation_failed",
            "topic": topic,
            "concept_id": concept_id,
            "errors": validation_result["errors"],
            "instruction": None,
        }

    # Return successful result

    return {
        "status": "success",
        "topic": topic,
        "concept_id": concept_id,
        "concept_name": topic_result["concept_name"],
        "subject": topic_result["subject"],
        "dimension": dimension,
        "component_type": instruction.component_type,
        "topic_result": topic_result,
        "instruction": instruction.to_dict(),
        "validation": validation_result,
    }


# =============================================
# 7. List available instruction generators
# =============================================

def get_available_generators():

    return list(
        INSTRUCTION_GENERATORS.keys()
    )