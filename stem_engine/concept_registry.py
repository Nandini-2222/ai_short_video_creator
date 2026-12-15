"""Registry of concepts the STEM engine can currently recognize.

Recognition does not mean that a concept's animation renderer is implemented yet.
The registry is deliberately separate from renderers so concepts can be added safely.
"""

CONCEPTS = {
    "free_fall": {
        "name": "Free Fall",
        "subject": "Physics",
        "aliases": ["free fall", "falling object", "object falling under gravity"],
        "keywords": ["gravity", "falling", "free fall"],
        "description": "Motion of an object under gravity, neglecting air resistance.",
        "visualization_types": ["2d", "3d"],
        "renderer_status": "planned",
        "learning_objectives": [
            "Show the object's vertical displacement over time.",
            "Explain how velocity changes under constant gravitational acceleration.",
            "Connect the motion to position-time and velocity-time graphs.",
        ],
        "required_inputs": ["initial_height_m", "initial_velocity_m_s", "gravity_m_s2"],
    },
    "projectile_motion": {
        "name": "Projectile Motion",
        "subject": "Physics",
        "aliases": ["projectile motion", "projectile", "parabolic motion"],
        "keywords": ["projectile", "trajectory", "horizontal velocity"],
        "description": "Two-dimensional motion under a constant downward gravitational acceleration.",
        "visualization_types": ["2d", "3d"],
        "renderer_status": "planned",
        "learning_objectives": [
            "Separate horizontal and vertical motion.",
            "Trace the projectile trajectory.",
            "Explain the effect of launch angle and initial speed.",
        ],
        "required_inputs": ["initial_speed_m_s", "launch_angle_degrees", "gravity_m_s2"],
    },
    "gradient_descent": {
        "name": "Gradient Descent",
        "subject": "Artificial Intelligence and Machine Learning",
        "aliases": ["gradient descent", "gradient-based optimization", "optimizing a loss function"],
        "keywords": ["gradient", "loss function", "learning rate", "optimization"],
        "description": "An iterative optimization method that updates parameters in the direction that reduces a differentiable objective.",
        "visualization_types": ["2d", "3d"],
        "renderer_status": "planned",
        "learning_objectives": [
            "Visualize a loss function.",
            "Show parameter updates over successive iterations.",
            "Explain the role of the learning rate and gradient.",
        ],
        "required_inputs": ["objective_function", "initial_parameter", "learning_rate", "iterations"],
    },
    "neural_network": {
        "name": "Artificial Neural Network",
        "subject": "Artificial Intelligence and Machine Learning",
        "aliases": ["neural network", "artificial neural network", "forward propagation", "backpropagation"],
        "keywords": ["neuron", "hidden layer", "weights", "backpropagation", "forward propagation"],
        "description": "A layered computational model that transforms inputs through weighted connections and activation functions.",
        "visualization_types": ["2d", "3d"],
        "renderer_status": "planned",
        "learning_objectives": [
            "Identify input, hidden and output layers.",
            "Visualize signals moving across weighted connections.",
            "Explain how weights influence the output.",
        ],
        "required_inputs": ["network_architecture", "input_values", "weights", "activation_function"],
    },
    "cnn": {
        "name": "Convolutional Neural Network",
        "subject": "Artificial Intelligence and Machine Learning",
        "aliases": ["cnn", "convolutional neural network", "convolution", "edge detection with cnn"],
        "keywords": ["convolution", "kernel", "filter", "feature map", "image pixels", "edge detection"],
        "description": "A neural network architecture that uses learned filters to extract spatial features from grid-like inputs such as images.",
        "visualization_types": ["2d", "3d"],
        "renderer_status": "planned",
        "learning_objectives": [
            "Represent an image as a pixel grid.",
            "Move a convolution kernel across the image.",
            "Show how convolution produces a feature map.",
        ],
        "required_inputs": ["input_image_or_matrix", "kernel", "stride", "padding"],
    },
    "decision_tree": {
        "name": "Decision Tree",
        "subject": "Artificial Intelligence and Machine Learning",
        "aliases": ["decision tree", "decision trees", "tree-based classification"],
        "keywords": ["entropy", "information gain", "classification", "branch"],
        "description": "A supervised learning model that predicts by applying feature-based decisions along a tree.",
        "visualization_types": ["2d", "3d"],
        "renderer_status": "planned",
        "learning_objectives": [
            "Show decision nodes and branches.",
            "Trace an example through the tree.",
            "Explain how a prediction is reached.",
        ],
        "required_inputs": ["feature_values", "tree_structure"],
    },
    "ohms_law": {
        "name": "Ohm's Law",
        "subject": "Electrical and Electronics Engineering",
        "aliases": ["ohms law", "ohm's law", "voltage current resistance"],
        "keywords": ["voltage", "current", "resistance", "circuit"],
        "description": "The relationship between voltage, current and resistance in an ohmic component.",
        "visualization_types": ["2d", "3d"],
        "renderer_status": "planned",
        "learning_objectives": [
            "Identify voltage, current and resistance in a simple circuit.",
            "Show how changing resistance affects current at fixed voltage.",
            "Connect the circuit to the voltage-current relationship.",
        ],
        "required_inputs": ["voltage_volts", "resistance_ohms"],
    },
}

# =============================================
# Additional educational concepts
# =============================================

CONCEPTS.update({

    "photosynthesis": {
        "name": "Photosynthesis",
        "subject": "Biology",
        "aliases": [
            "photosynthesis",
            "how plants make food",
        ],
        "keywords": [
            "chlorophyll",
            "photosynthesis",
            "light energy",
        ],
        "description": (
            "The process by which plants use light "
            "energy to produce sugars from water "
            "and carbon dioxide."
        ),
        "visualization_types": ["2d"],
        "renderer_status": "implemented",
        "learning_objectives": [
            "Identify the inputs of photosynthesis.",
            "Explain the role of chlorophyll.",
            "Identify the products of photosynthesis.",
        ],
        "required_inputs": [],
    },

    "water_cycle": {
        "name": "Water Cycle",
        "subject": "Geography",
        "aliases": [
            "water cycle",
            "hydrological cycle",
        ],
        "keywords": [
            "evaporation",
            "condensation",
            "precipitation",
        ],
        "description": (
            "The continuous movement of water "
            "between Earth's surface and atmosphere."
        ),
        "visualization_types": ["2d"],
        "renderer_status": "implemented",
        "learning_objectives": [
            "Explain evaporation and condensation.",
            "Understand precipitation and collection.",
            "Understand how the water cycle repeats.",
        ],
        "required_inputs": [],
    },

    "compiler_working": {
        "name": "Compiler Working",
        "subject": "Computer Science",
        "aliases": [
            "compiler",
            "compiler working",
            "phases of compiler",
            "compiler design",
        ],
        "keywords": [
            "lexical analysis",
            "syntax analysis",
            "semantic analysis",
            "code generation",
        ],
        "description": (
            "The process of translating source code "
            "into a target representation."
        ),
        "visualization_types": ["2d"],
        "renderer_status": "implemented",
        "learning_objectives": [
            "Identify the major compiler stages.",
            "Understand how source code is analyzed.",
            "Explain target code generation.",
        ],
        "required_inputs": [],
    },

    "model_training": {
        "name": "Machine Learning Model Training",
        "subject": (
            "Artificial Intelligence and Machine Learning"
        ),
        "aliases": [
            "model training",
            "machine learning model training",
            "machine learning workflow",
            "how machine learning models learn",
        ],
        "keywords": [
            "data collection",
            "preprocessing",
            "training data",
            "model evaluation",
        ],
        "description": (
            "A workflow for preparing data, training "
            "a machine learning model and evaluating "
            "its performance."
        ),
        "visualization_types": ["2d"],
        "renderer_status": "implemented",
        "learning_objectives": [
            "Understand data preparation.",
            "Explain how models learn from training data.",
            "Understand model evaluation on held-out data.",
        ],
        "required_inputs": [],
    },

})

# =============================================
# Additional network concepts
# =============================================

CONCEPTS.update({

    "computer_network": {
        "name": "Computer Network",

        "subject": "Computer Science",

        "aliases": [
            "computer network",
            "computer networking",
            "network topology",
            "data transmission in computer networks",
            "client server communication",
        ],

        "keywords": [
            "router",
            "data packet",
            "network topology",
            "client server",
        ],

        "description": (
            "A system of interconnected computing "
            "devices that exchange data."
        ),

        "visualization_types": ["2d"],

        "renderer_status": "implemented",

        "learning_objectives": [
            "Identify connected network devices.",
            "Visualize data transmission.",
            "Understand request and response flow.",
        ],

        "required_inputs": [],
    },

})

def get_concept(concept_id):
    """Return a concept definition, or None if it is not registered."""
    return CONCEPTS.get(concept_id)

def list_concepts():
    """Return compact information for UI dropdowns."""
    return [
        {"id": concept_id, "name": item["name"], "subject": item["subject"],
         "renderer_status": item["renderer_status"]}
        for concept_id, item in CONCEPTS.items()
    ]
