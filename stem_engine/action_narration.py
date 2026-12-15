
"""
Prepare action-linked scientific narration.

Uses deterministic narration for verified examples.
Unsupported models retain whole-scene narration.
"""

from copy import deepcopy

from .scientific_action_registry import (
    build_scientific_action_plan,
)

from .adaptive_scene_package import (
    validate_adaptive_scene_package,
)

from .adaptive_content_quality import (
    evaluate_content_quality,
)


# Initial pilot narration provider.

NARRATION_PROVIDERS = {

    ("machine_learning", "kmeans"): {

        "initialize": (
            "We begin with eight data points "
            "and two initial centroids."
        ),

        "assign_1": (
            "Each point joins the cluster "
            "with its nearest centroid."
        ),

        "update_1": (
            "Each centroid moves to the mean "
            "position of its assigned points."
        ),

        "assign_2": (
            "The points are assigned again "
            "using the updated centroids."
        ),

        "update_2": (
            "We recalculate both cluster means "
            "and check whether the centroids change."
        ),

        "convergence": (
            "The centroids stabilize, leaving "
            "two final clusters."
        ),
    },
}


def normalize_text(text):

    return " ".join(text.split())


def validate_action_narration(scene):

    segments = scene.get("narration_segments", [])

    if not segments:
        raise ValueError("Narration segments missing.")

    texts = []

    for number, segment in enumerate(
        segments,
        start=1,
    ):

        if segment["segment_number"] != number:
            raise ValueError("Invalid segment order.")

        narration = segment.get("narration", "")

        if not narration.strip():
            raise ValueError("Empty segment narration.")

        texts.append(narration)

    combined = normalize_text(" ".join(texts))

    if combined != normalize_text(scene["narration"]):

        raise ValueError(
            "Combined segment narration mismatch."
        )

    if scene.get("action_narration_ready"):

        expected_ids = [
            action["action_id"]
            for action in scene[
                "scientific_action_plan"
            ]["actions"]
        ]

        actual_ids = [
            segment["visual_reference"]["action_id"]
            for segment in segments
        ]

        if actual_ids != expected_ids:
            raise ValueError("Scientific action mismatch.")

    return True


def prepare_action_narration(
    package,
    enabled_models=None,
):

    validate_adaptive_scene_package(package)

    if package["status"] != "adaptive_instructions_ready":
        raise ValueError("Adaptive instructions required.")

    result = deepcopy(package)

    enabled_models = set(
        enabled_models or []
    )

    prepared_scenes = []
    fallback_scenes = []

    for scene in result["scenes"]:

        route = scene.get("scientific_route") or {}

        key = (
            route.get("engine"),
            route.get("model"),
        )

        plan = build_scientific_action_plan(route)

        provider = NARRATION_PROVIDERS.get(key)

        scene["scientific_action_plan"] = plan

        scene["action_narration_ready"] = False

        if (
            not plan["movement_sync_candidate"]
            or provider is None
            or key not in enabled_models
            or route.get("selected_dimension") != "2d"
        ):

            validate_action_narration(scene)

            fallback_scenes.append(
                scene["scene_number"]
            )

            continue

        segments = []

        expected_ids = [
            action["action_id"]
            for action in plan["actions"]
        ]

        if set(expected_ids) != set(provider):
            raise ValueError(
                "Narration provider does not match registry."
            )

        for number, action in enumerate(
            plan["actions"],
            start=1,
        ):

            action_id = action["action_id"]

            narration = provider[action_id]

            segments.append({
                "segment_number": number,
                "label": action["label"],
                "narration": narration,
                "visual_reference": {
                    "type": "scientific_action",
                    "action_id": action_id,
                },
            })

        scene["original_narration"] = scene["narration"]

        scene["narration_segments"] = segments

        scene["narration"] = " ".join(
            segment["narration"]
            for segment in segments
        )

        scene["narration_word_count"] = len(
            scene["narration"].split()
        )

        scene["action_narration_ready"] = True

        scene["narration_source"] = (
            "deterministic_scientific_action_provider"
        )

        validate_action_narration(scene)

        prepared_scenes.append(
            scene["scene_number"]
        )

        print(
            "[ACTION NARRATION] Scene",
            scene["scene_number"],
            "| Model:", key[1],
            "| Actions:", len(segments),
        )

    result["total_narration_words"] = sum(
        len(scene["narration"].split())
        for scene in result["scenes"]
    )

    quality = evaluate_content_quality(result)

    if not quality["quality_passed"]:
        raise ValueError(
            "Action narration failed content quality checks."
        )

    result["content_quality_report"] = quality

    result["action_narration_report"] = {
        "status": "completed",
        "prepared_scenes": prepared_scenes,
        "fallback_scenes": fallback_scenes,
        "action_scene_count": len(prepared_scenes),
        "total_segments": sum(
            len(scene["narration_segments"])
            for scene in result["scenes"]
        ),
        "additional_ai_calls": 0,
        "renderer_synchronization_verified": False,
    }

    validate_adaptive_scene_package(result)

    return result


# Additional deterministic ML narration providers.
# Existing K-Means narration remains unchanged.

NARRATION_PROVIDERS.update({

    ("machine_learning", "neural_network"): {

        "input": (
            "Our neural network begins with two input "
            "values, zero point eight and zero point four."
        ),

        "hidden": (
            "Signals travel to the hidden neurons, "
            "where weighted inputs and biases are "
            "processed using an activation function."
        ),

        "output": (
            "The hidden neurons pass their outputs "
            "to the final neuron, which calculates "
            "the network output."
        ),

        "prediction": (
            "The network produces a final prediction "
            "of approximately zero point six six two."
        ),

    },

    ("machine_learning", "linear_regression"): {

        "initialize": (
            "We begin with five training data points "
            "and an initial regression line."
        ),

        "training": (
            "During training, gradient descent "
            "updates the slope and intercept to "
            "reduce prediction error. The regression "
            "line gradually moves closer to the "
            "observed data points."
        ),

        "result": (
            "After two hundred training epochs, "
            "the fitted line closely represents "
            "the relationship between the variables."
        ),

    },

})



# Shared molecular narration providers.
# Each segment corresponds to a verified visual action.

MOLECULAR_NARRATION = {

    "water": (
        "A water molecule contains one oxygen atom "
        "and two hydrogen atoms.",

        "The oxygen atom occupies the central position, "
        "while the two hydrogen atoms are arranged "
        "at an angle around it.",

        "Each hydrogen atom is connected to oxygen "
        "by a single covalent bond.",

        "Water has a bent molecular geometry, "
        "with a hydrogen oxygen hydrogen bond angle "
        "of approximately one hundred and four point "
        "five degrees.",
    ),

    "hydrogen": (
        "A hydrogen molecule contains two hydrogen atoms.",

        "The two hydrogen atoms are positioned "
        "next to each other in this structural model.",

        "They share one pair of electrons, represented "
        "by a single covalent bond.",

        "The completed hydrogen molecule has a simple "
        "linear structure containing two bonded atoms.",
    ),

    "oxygen": (
        "An oxygen molecule consists of two oxygen atoms.",

        "The two oxygen atoms are arranged next to "
        "each other along a straight line.",

        "A double bond connects the oxygen atoms, "
        "represented here by two parallel bond lines.",

        "The completed oxygen molecule is diatomic "
        "and has a linear molecular geometry.",
    ),

    "nitrogen": (
        "A nitrogen molecule contains two nitrogen atoms.",

        "Both nitrogen atoms are positioned along "
        "a straight line in the molecular model.",

        "A triple covalent bond connects the two atoms, "
        "represented by three parallel bond lines.",

        "The final nitrogen molecule has a linear "
        "structure with a strong triple bond.",
    ),

    "carbon_dioxide": (
        "Carbon dioxide contains one carbon atom "
        "and two oxygen atoms.",

        "The carbon atom occupies the central position, "
        "with an oxygen atom on each opposite side.",

        "Carbon is connected to each oxygen atom "
        "by a double covalent bond.",

        "Carbon dioxide has a linear molecular geometry "
        "with a bond angle of one hundred and eighty degrees.",
    ),

    "hydrogen_chloride": (
        "Hydrogen chloride contains one hydrogen atom "
        "and one chlorine atom.",

        "The hydrogen and chlorine atoms are arranged "
        "next to each other in the structural model.",

        "A single polar covalent bond connects the atoms. "
        "Chlorine attracts the shared electrons more strongly.",

        "The completed hydrogen chloride molecule "
        "has a linear structure containing two different atoms.",
    ),
}


MOLECULAR_NARRATION_ACTIONS = (
    "individual_atoms",
    "arrange_atoms",
    "chemical_bonds",
    "geometry",
)


NARRATION_PROVIDERS.update({
    ("molecular_structure", model): dict(
        zip(MOLECULAR_NARRATION_ACTIONS, narration)
    )
    for model, narration in MOLECULAR_NARRATION.items()
})


# DNA_ACTION_INTEGRATION_V1
# Deterministic narration for the synchronized
# DNA replication example.

NARRATION_PROVIDERS.update({

    ("biology", "dna_replication"): {

        "original_dna": (
            "DNA consists of two complementary strands "
            "forming a double helix. Adenine pairs with "
            "thymine, and cytosine pairs with guanine."
        ),

        "separation": (
            "During replication, hydrogen bonds between "
            "the complementary bases are broken. "
            "The original DNA strands separate and "
            "serve as templates."
        ),

        "pairing": (
            "Each original strand guides the formation "
            "of a new complementary strand. "
            "New nucleotides follow the same "
            "complementary base pairing rules."
        ),

        "daughter_molecules": (
            "Two daughter DNA molecules are formed. "
            "Each contains one original strand and "
            "one newly synthesized strand. "
            "This is called semi-conservative replication."
        ),
    },

})

# PHYSICS_ACTION_INTEGRATION_V1
NARRATION_PROVIDERS.update({('physics', 'free_fall'): {'initial_position': 'The object starts at a height of ten metres, with zero initial velocity.', 'release': 'When released, the object begins falling under the influence of gravity.', 'acceleration': "Ignoring air resistance, gravity produces a constant downward acceleration. The object's downward speed increases.", 'impact': 'The object reaches the ground after approximately one point four three seconds of physical time.'}, ('physics', 'projectile_motion'): {'launch': 'The projectile is launched at forty-five degrees with an initial speed of ten metres per second.', 'ascent': 'The projectile moves forward and upward. Gravity gradually reduces its vertical velocity.', 'maximum_height': 'At the highest point, vertical velocity becomes zero, while horizontal velocity remains.', 'descent': 'Gravity increases the downward velocity as the projectile follows its curved trajectory.', 'landing': 'The projectile returns to ground level, completing its parabolic trajectory.'}, ('physics', 'circular_motion'): {'initial_position': 'The object begins on a circular path with a radius of two metres.', 'rotation': 'The object moves around the centre with constant angular speed. Its velocity direction continuously changes.', 'centripetal_acceleration': 'Centripetal acceleration points towards the centre, continuously changing the direction of velocity.', 'final_position': 'The object maintains a constant speed of two metres per second in this uniform circular motion example.'}, ('physics', 'pendulum'): {'initial_displacement': 'A pendulum of length two metres starts ten degrees away from its equilibrium position.', 'release': 'When released, gravity produces a restoring effect that moves the pendulum towards equilibrium.', 'equilibrium': 'The pendulum reaches its lowest position, where its speed is greatest in this idealized model.', 'oscillation': 'The pendulum continues swinging back and forth. For small angles, this motion approximates simple harmonic motion.'}})
