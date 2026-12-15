
"""
Scientific Action Registry.

Defines supported scientific animation actions.
Independent of Qwen and Manim.

Action definitions describe existing renderer behavior.
Registration does not imply synchronization is verified.
"""

from copy import deepcopy


def action(action_id, label, purpose):

    return {
        "action_id": action_id,
        "label": label,
        "purpose": purpose,
    }


ACTION_REGISTRY = {

    # ======================================
    # Machine Learning
    # ======================================

    ("machine_learning", "kmeans"): [

        action(
            "initialize",
            "Initialize centroids",
            "Introduce eight data points and two centroids."
        ),

        action(
            "assign_1",
            "First assignment",
            "Assign points to their nearest centroid."
        ),

        action(
            "update_1",
            "First centroid update",
            "Calculate cluster means and move centroids."
        ),

        action(
            "assign_2",
            "Second assignment",
            "Repeat assignment using updated centroids."
        ),

        action(
            "update_2",
            "Second centroid update",
            "Recalculate means and check stability."
        ),

        action(
            "convergence",
            "Final clusters",
            "Explain convergence and final clusters."
        ),
    ],

    ("machine_learning", "neural_network"): [

        action(
            "input",
            "Input data",
            "Introduce input values and network layers."
        ),

        action(
            "hidden",
            "Hidden layer processing",
            "Explain weighted sums, bias and activation."
        ),

        action(
            "output",
            "Output layer processing",
            "Explain calculation of the output value."
        ),

        action(
            "prediction",
            "Final prediction",
            "Explain the calculated prediction."
        ),
    ],

    ("machine_learning", "linear_regression"): [

        action(
            "initialize",
            "Initialize model",
            "Introduce data points and initial model."
        ),

        action(
            "training",
            "Train model",
            "Explain how parameter updates reduce loss."
        ),

        action(
            "result",
            "Training completed",
            "Explain the final fitted line and loss."
        ),
    ],

    # ======================================
    # Biology
    # ======================================

    ("biology", "dna_replication"): [

        action(
            "original_dna",
            "Original DNA",
            "Introduce the original double-stranded DNA."
        ),

        action(
            "separation",
            "Strand separation",
            "Explain separation of complementary strands."
        ),

        action(
            "pairing",
            "Complementary pairing",
            "Explain complementary nucleotide pairing."
        ),

        action(
            "daughter_molecules",
            "Daughter molecules",
            "Explain semi-conservative replication."
        ),
    ],
}


# ==========================================
# Molecular structure action definitions
# ==========================================

MOLECULAR_ACTIONS = [

    action(
        "individual_atoms",
        "Individual atoms",
        "Introduce the atoms in the molecule."
    ),

    action(
        "arrange_atoms",
        "Arrange atoms",
        "Explain the arrangement of atoms."
    ),

    action(
        "chemical_bonds",
        "Chemical bonds",
        "Explain bonds between the atoms."
    ),

    action(
        "geometry",
        "Molecular geometry",
        "Explain the molecular shape and geometry."
    ),
]


MOLECULAR_MODELS = (

    "water",
    "hydrogen",
    "oxygen",
    "nitrogen",
    "carbon_dioxide",
    "hydrogen_chloride",
)


for model in MOLECULAR_MODELS:

    ACTION_REGISTRY[
        ("molecular_structure", model)
    ] = deepcopy(MOLECULAR_ACTIONS)


# ==========================================
# 1. Validate registered actions
# ==========================================

def validate_action_definitions(actions):

    if not isinstance(actions, list) or not actions:

        raise ValueError(
            "Action definitions are required."
        )

    used_ids = set()

    for item in actions:

        for field in (
            "action_id",
            "label",
            "purpose",
        ):

            value = item.get(field)

            if (
                not isinstance(value, str)
                or not value.strip()
            ):

                raise ValueError(
                    f"Invalid action field: {field}"
                )

        action_id = item["action_id"]

        if action_id in used_ids:

            raise ValueError(
                f"Duplicate action ID: {action_id}"
            )

        used_ids.add(action_id)

    return True


# ==========================================
# 2. Retrieve scientific action definitions
# ==========================================

def get_scientific_actions(engine, model):

    definitions = ACTION_REGISTRY.get(
        (engine, model)
    )

    if definitions is None:
        return []

    result = deepcopy(definitions)

    validate_action_definitions(result)

    for index, item in enumerate(
        result,
        start=1
    ):

        item["action_number"] = index

    return result


# ==========================================
# 3. Prepare action plan from scientific route
# ==========================================

def build_scientific_action_plan(route):

    engine = route.get("engine")
    model = route.get("model")

    scientific = (
        route.get("scientific_animation") is True
    )

    actions = (
        get_scientific_actions(engine, model)
        if scientific
        else []
    )

    return {

        "status": "scientific_action_plan_ready",

        "engine": engine,

        "model": model,

        "action_definitions_available": bool(actions),

        "action_count": len(actions),

        "actions": actions,

        "synchronization_level": "scene_level",

        "movement_sync_candidate": bool(actions),

        "renderer_synchronization_verified": False,

        "additional_ai_calls": 0,
    }


# ==========================================
# 4. List supported models
# ==========================================

def list_registered_action_models():

    return [

        {
            "engine": engine,
            "model": model,
            "action_count": len(actions),
        }

        for (engine, model), actions
        in sorted(ACTION_REGISTRY.items())
    ]

# PHYSICS_ACTION_INTEGRATION_V1
ACTION_REGISTRY.update({('physics', 'free_fall'): [{'action_id': 'initial_position', 'label': 'Initial position', 'purpose': 'The object starts at a height of ten metres, with zero initial velocity.'}, {'action_id': 'release', 'label': 'Release under gravity', 'purpose': 'When released, the object begins falling under the influence of gravity.'}, {'action_id': 'acceleration', 'label': 'Gravitational acceleration', 'purpose': "Ignoring air resistance, gravity produces a constant downward acceleration. The object's downward speed increases."}, {'action_id': 'impact', 'label': 'Ground contact', 'purpose': 'The object reaches the ground after approximately one point four three seconds of physical time.'}], ('physics', 'projectile_motion'): [{'action_id': 'launch', 'label': 'Projectile launch', 'purpose': 'The projectile is launched at forty-five degrees with an initial speed of ten metres per second.'}, {'action_id': 'ascent', 'label': 'Upward motion', 'purpose': 'The projectile moves forward and upward. Gravity gradually reduces its vertical velocity.'}, {'action_id': 'maximum_height', 'label': 'Maximum height', 'purpose': 'At the highest point, vertical velocity becomes zero, while horizontal velocity remains.'}, {'action_id': 'descent', 'label': 'Downward motion', 'purpose': 'Gravity increases the downward velocity as the projectile follows its curved trajectory.'}, {'action_id': 'landing', 'label': 'Projectile landing', 'purpose': 'The projectile returns to ground level, completing its parabolic trajectory.'}], ('physics', 'circular_motion'): [{'action_id': 'initial_position', 'label': 'Initial position', 'purpose': 'The object begins on a circular path with a radius of two metres.'}, {'action_id': 'rotation', 'label': 'Circular movement', 'purpose': 'The object moves around the centre with constant angular speed. Its velocity direction continuously changes.'}, {'action_id': 'centripetal_acceleration', 'label': 'Centripetal acceleration', 'purpose': 'Centripetal acceleration points towards the centre, continuously changing the direction of velocity.'}, {'action_id': 'final_position', 'label': 'Motion summary', 'purpose': 'The object maintains a constant speed of two metres per second in this uniform circular motion example.'}], ('physics', 'pendulum'): [{'action_id': 'initial_displacement', 'label': 'Initial displacement', 'purpose': 'A pendulum of length two metres starts ten degrees away from its equilibrium position.'}, {'action_id': 'release', 'label': 'Pendulum release', 'purpose': 'When released, gravity produces a restoring effect that moves the pendulum towards equilibrium.'}, {'action_id': 'equilibrium', 'label': 'Equilibrium position', 'purpose': 'The pendulum reaches its lowest position, where its speed is greatest in this idealized model.'}, {'action_id': 'oscillation', 'label': 'Repeated oscillation', 'purpose': 'The pendulum continues swinging back and forth. For small angles, this motion approximates simple harmonic motion.'}]})
