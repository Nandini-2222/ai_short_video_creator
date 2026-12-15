
"""
Central Educational Animation Router.

Selects specialized renderers using deterministic
topic matching.

Unmatched topics are delegated to the existing
generalized educational pipeline.
"""

import re
from copy import deepcopy
from importlib import import_module


# ==========================================
# Central animation capability registry
# ==========================================

ANIMATION_ROUTES = {

    "physics": {

        "module":
            "animation_engine.visual_objects.physics_renderer",

        "function":
            "render_physics_simulation",

        "models": {

            "free_fall": [
                "free fall",
                "free falling object",
                "falling under gravity",
            ],

            "projectile_motion": [
                "projectile motion",
                "projectile trajectory",
            ],

            "circular_motion": [
                "circular motion",
                "uniform circular motion",
            ],

            "pendulum": [
                "simple pendulum",
                "pendulum motion",
            ],

        },

    },

    "molecular_structure": {

        "module":
            "animation_engine.visual_objects.molecule_renderer",

        "function":
            "render_molecule_animation",

        "models": {

            "water": [
                "water molecule",
                "water molecular structure",
                "h2o structure",
            ],

            "hydrogen": [
                "hydrogen molecule",
                "h2 molecule",
            ],

            "oxygen": [
                "oxygen molecule",
                "o2 molecule",
            ],

            "nitrogen": [
                "nitrogen molecule",
                "n2 molecule",
            ],

            "carbon_dioxide": [
                "carbon dioxide molecule",
                "co2 structure",
                "carbon dioxide molecular structure",
            ],

            "hydrogen_chloride": [
                "hydrogen chloride molecule",
                "hcl structure",
            ],

        },

    },

    "chemical_interaction": {

        "module":
            "animation_engine.visual_objects.chemical_interaction_renderer",

        "function":
            "render_chemical_interaction",

        "models": {

            "sodium_chloride": [
                "ionic bonding",
                "sodium chloride bonding",
                "nacl bonding",
                "nacl formation",
                "sodium chloride formation",
            ],

            "magnesium_oxide": [
                "magnesium oxide bonding",
                "mgo bonding",
                "mgo formation",
                "magnesium oxide formation",
            ],

            "hydrogen": [
                "covalent bonding",
                "hydrogen covalent bonding",
                "h2 bonding",
                "single covalent bond",
            ],

            "oxygen": [
                "oxygen covalent bonding",
                "o2 bonding",
                "double covalent bond",
            ],

            "nitrogen": [
                "nitrogen covalent bonding",
                "n2 bonding",
                "triple covalent bond",
            ],

        },

    },

    "machine_learning": {

        "module":
            "animation_engine.visual_objects.ml_renderer",

        "function":
            "render_ml_animation",

        "models": {

            "neural_network": [
                "artificial neural network",
                "neural network",
                "ann",
                "forward propagation",
                "feedforward neural network",
            ],

            "kmeans": [
                "k means clustering",
                "kmeans clustering",
                "k means",
                "kmeans",
            ],

            "linear_regression": [
                "linear regression",
                "linear regression training",
                "linear regression model training",
            ],

        },

    },

    "engineering": {

        "module":
            "animation_engine.visual_objects.engineering_renderer",

        "function":
            "render_engineering_animation",

        "models": {

            "client_server": [
                "client server",
                "client server communication",
                "client server architecture",
                "request response cycle",
            ],

            "electrical_circuit": [
                "electrical circuit",
                "simple dc circuit",
                "dc circuit",
                "open and closed circuit",
                "ohms law",
                "ohm s law",
            ],

            "gear_transmission": [
                "gear transmission",
                "gear mechanism",
                "gear rotation",
                "gear speed ratio",
                "gear train",
            ],

        },

    },

}


# ==========================================
# Topic normalization
# ==========================================


# ROUTING_ALIAS_EXPANSION_V1

ALIAS_EXTENSIONS = {
    ("machine_learning", "neural_network"): [
        "artificial neural networks",
        "neural networks",
        "feedforward neural networks",
        "anns",
    ],

    ("chemical_interaction", "sodium_chloride"): [
        "ionic bond formation",
        "formation of ionic bonds",
        "ionic bond",
        "ionic bonds",
    ],

    ("chemical_interaction", "hydrogen"): [
        "covalent bond formation",
        "formation of covalent bonds",
    ],

    ("physics", "pendulum"): [
        "pendulum",
        "pendulum oscillation",
        "pendulum oscillations",
    ],

    ("engineering", "electrical_circuit"): [
        "simple electrical circuit",
        "basic electric circuit",
        "electric circuit",
    ],

    ("molecular_structure", "carbon_dioxide"): [
        "carbon dioxide structure",
        "co2 molecule",
        "co2 molecular structure",
    ],

    ("machine_learning", "kmeans"): [
        "k means algorithm",
        "kmeans algorithm",
    ],
}

for (engine, model), aliases in ALIAS_EXTENSIONS.items():

    registered = ANIMATION_ROUTES[engine]["models"][model]

    for alias in aliases:

        if alias not in registered:
            registered.append(alias)


def normalize_topic(topic):

    if not isinstance(topic, str):

        raise ValueError(
            "Topic must be a string."
        )

    topic = topic.casefold()

    topic = topic.translate(
        str.maketrans(
            "₀₁₂₃₄₅₆₇₈₉",
            "0123456789",
        )
    )

    topic = re.sub(
        r"[^a-z0-9\s]",
        " ",
        topic,
    )

    topic = " ".join(
        topic.split()
    )

    if not topic:

        raise ValueError(
            "Topic cannot be empty."
        )

    if len(topic) > 200:

        raise ValueError(
            "Topic is too long."
        )

    return topic


# ==========================================
# Available capabilities
# ==========================================

def get_animation_capabilities():

    return deepcopy(
        ANIMATION_ROUTES
    )


# ==========================================
# Deterministic routing
# ==========================================

def select_animation_route(topic):

    normalized = normalize_topic(
        topic
    )

    candidates = []

    for engine, definition in (
        ANIMATION_ROUTES.items()
    ):

        for model, aliases in (
            definition["models"].items()
        ):

            matches = []

            for alias in aliases:

                phrase = normalize_topic(
                    alias
                )

                pattern = (
                    r"\b"
                    + re.escape(phrase)
                    + r"\b"
                )

                if re.search(
                    pattern,
                    normalized,
                ):

                    score = (
                        len(phrase.split()) * 10
                        + len(phrase)
                    )

                    if phrase == normalized:

                        score += 100

                    matches.append(
                        (score, phrase)
                    )

            if matches:

                score, phrase = max(
                    matches
                )

                candidates.append({

                    "engine": engine,

                    "model": model,

                    "module":
                        definition["module"],

                    "function":
                        definition["function"],

                    "matched_phrase": phrase,

                    "score": score,

                })

    candidates.sort(

        key=lambda item: (
            -item["score"],
            item["engine"],
            item["model"],
        )

    )

    # Comparison and advanced topics
    # should not silently become a
    # single basic demonstration.

    complex_terms = [
        "compare",
        "comparison",
        "versus",
        "vs",
        "backpropagation",
        "back propagation",
        "advanced",
        "3d",
    ]

    complex_topic = any(

        re.search(
            r"\b" + re.escape(term) + r"\b",
            normalized,
        )

        for term in complex_terms

    )

    if not candidates or complex_topic:

        return {

            "status": "route_ready",

            "topic": topic,

            "normalized_topic": normalized,

            "route_type": "generalized",

            "engine": "existing_hybrid_pipeline",

            "model": None,

            "reason": (
                "Complex topic requires generalized planning"
                if complex_topic
                else "No specialized renderer matched"
            ),

            "additional_ai_calls": 0,

        }

    best = candidates[0]

    # If multiple unrelated specialized
    # models match, defer to generalized
    # planning rather than choosing blindly.

    competing = [

        item for item in candidates[1:]

        if (
            item["engine"] != best["engine"]
            or item["model"] != best["model"]
        )

        and item["matched_phrase"]
        not in best["matched_phrase"]

    ]

    if competing:

        return {

            "status": "route_ready",

            "topic": topic,

            "normalized_topic": normalized,

            "route_type": "generalized",

            "engine": "existing_hybrid_pipeline",

            "model": None,

            "reason":
                "Multiple specialized concepts detected",

            "candidates": candidates,

            "additional_ai_calls": 0,

        }

    return {

        "status": "route_ready",

        "topic": topic,

        "normalized_topic": normalized,

        "route_type": "specialized",

        **best,

        "reason":
            "Supported specialized animation matched",

        "additional_ai_calls": 0,

    }


# ==========================================
# Renderer loading
# ==========================================

def load_specialized_renderer(route):

    if route.get("route_type") != "specialized":

        raise ValueError(
            "Route does not use a specialized renderer."
        )

    engine = route.get("engine")

    model = route.get("model")

    if engine not in ANIMATION_ROUTES:

        raise ValueError(
            "Unknown animation engine."
        )

    definition = ANIMATION_ROUTES[engine]

    if model not in definition["models"]:

        raise ValueError(
            "Unsupported animation model."
        )

    module = import_module(
        definition["module"]
    )

    renderer = getattr(
        module,
        definition["function"],
    )

    if not callable(renderer):

        raise TypeError(
            "Renderer is not callable."
        )

    return renderer


# ==========================================
# Specialized animation execution
# ==========================================


def render_specialized_topic(
    scene,
    topic,
    playback_duration=12.0,
):

    route = select_animation_route(
        topic
    )

    if route["route_type"] != "specialized":

        return {

            "status": "generalized_route_required",

            "routing": route,

            "additional_ai_calls": 0,

        }

    renderer = load_specialized_renderer(
        route
    )

    model = route["model"]

    renderer_model = model

    # ==========================================
    # Physics compatibility mapping
    # ==========================================

    if route["engine"] == "physics":

        PHYSICS_MODEL_MAPPING = {

            "free_fall": "free_fall",

            "projectile_motion": "projectile",

            "circular_motion": "circular",

            "pendulum": "pendulum",

        }

        PHYSICS_PARAMETERS = {

            "free_fall": {

                "initial_height": 10,
                "initial_velocity": 0,
                "gravity": 9.81,
                "fps": 30,

            },

            "projectile": {

                "speed": 10,
                "angle_degrees": 45,
                "gravity": 9.81,

            },

            "circular": {

                "radius": 2,
                "angular_speed": 1,
                "duration": 6,

            },

            "pendulum": {

                "length": 2,
                "angle_degrees": 10,
                "gravity": 9.81,
                "duration": 6,

            },

        }

        renderer_model = PHYSICS_MODEL_MAPPING[
            model
        ]

        parameters = PHYSICS_PARAMETERS[
            renderer_model
        ]

        print(
            "[ROUTER] Physics model:",
            model,
            "->",
            renderer_model,
        )

        report = renderer(

            scene=scene,

            model=renderer_model,

            parameters=parameters,

            playback_duration=playback_duration,

        )

    # ==========================================
    # All other specialized engines
    # ==========================================

    else:

        report = renderer(

            scene,

            renderer_model,

            playback_duration=playback_duration,

        )

    # ==========================================
    # Final execution report
    # ==========================================

    return {

        "status":
            "specialized_render_completed",

        "topic": topic,

        "routing": route,

        "renderer_model": renderer_model,

        "render_report": report,

        "additional_ai_calls": 0,

    }
