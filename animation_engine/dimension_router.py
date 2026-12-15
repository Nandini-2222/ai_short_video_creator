
"""
Automatic Educational Animation Dimension Router.

Combines existing 2D routing with supported
3D educational animation capabilities.

Supported preferences:
- auto
- 2d
- 3d

No additional AI calls are required.
"""

import re

from copy import deepcopy

from animation_engine.animation_router import (
    normalize_topic,
    select_animation_route,
)


# ==========================================
# 3D capability registry
# ==========================================

THREE_D_CAPABILITIES = {

    "water": {

        "aliases": [

            "water molecule",
            "water molecular structure",
            "h2o structure",
            "h2o molecule",

        ],

        "prefer_3d": True,

        "reason":
            "Spatial molecular geometry",

    },

    "methane": {

        "aliases": [

            "methane",
            "methane molecule",
            "methane molecular structure",
            "ch4 structure",
            "ch4 molecule",

        ],

        "prefer_3d": True,

        "reason":
            "Tetrahedral molecular geometry",

    },

    "gradient_descent": {

        "aliases": [

            "gradient descent",
            "gradient descent optimization",
            "gradient descent algorithm",
            "gradient descent loss surface",

        ],

        "prefer_3d": True,

        "reason":
            "Two-variable optimization surface",

    },

    "projectile": {

        "aliases": [

            "projectile motion",
            "projectile trajectory",

        ],

        "prefer_3d": False,

        "reason":
            "Spatial view of physical trajectory",

    },

}


# ==========================================
# Capability access
# ==========================================

def get_3d_capabilities():

    return deepcopy(
        THREE_D_CAPABILITIES
    )


# ==========================================
# Dimension validation
# ==========================================

def normalize_dimension(dimension):

    if not isinstance(dimension, str):

        raise ValueError(
            "Dimension must be a string."
        )

    dimension = dimension.strip().casefold()

    if dimension == "automatic":

        dimension = "auto"

    if dimension not in (
        "auto",
        "2d",
        "3d",
    ):

        raise ValueError(
            "Dimension must be auto, 2d or 3d."
        )

    return dimension


# ==========================================
# Detect supported 3D concepts
# ==========================================

def detect_3d_model(topic):

    normalized = normalize_topic(
        topic
    )

    # Do not simplify comparisons or
    # advanced topics into a basic demo.

    complex_terms = [

        "compare",
        "comparison",
        "versus",
        "vs",
        "advanced",
        "backpropagation",
        "back propagation",
        "stochastic",
        "mini batch",
        "momentum",
        "adam",
        "air resistance",
        "drag",
        "combustion",
        "reaction",

    ]

    for term in complex_terms:

        if re.search(
            r"\b" + re.escape(term) + r"\b",
            normalized,
        ):

            return None

    matches = []

    for model, definition in (
        THREE_D_CAPABILITIES.items()
    ):

        for alias in definition["aliases"]:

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

                matches.append({

                    "model": model,

                    "matched_phrase": phrase,

                    "score":
                        len(phrase.split()) * 10
                        + len(phrase),

                    "prefer_3d":
                        definition["prefer_3d"],

                    "reason":
                        definition["reason"],

                })

    if not matches:

        return None

    distinct_models = {

        item["model"]

        for item in matches

    }

    # Avoid selecting only one model
    # when multiple concepts are detected.

    if len(distinct_models) > 1:

        return None

    matches.sort(

        key=lambda item: -item["score"]

    )

    return matches[0]


# ==========================================
# Unified dimension and engine selection
# ==========================================

def select_dimension_route(
    topic,
    dimension="auto",
):

    requested = normalize_dimension(
        dimension
    )

    normalized = normalize_topic(
        topic
    )

    # Allow inputs such as
    # "3D projectile motion".

    explicit_3d = bool(

        re.search(
            r"\b3d\b",
            normalized,
        )

    )

    routing_topic = re.sub(

        r"\b(?:2d|3d)\b",

        " ",

        normalized,

    )

    routing_topic = " ".join(
        routing_topic.split()
    )

    if not routing_topic:

        raise ValueError(
            "An educational concept is required."
        )

    route_2d = select_animation_route(
        routing_topic
    )

    route_3d = detect_3d_model(
        routing_topic
    )

    use_3d = False

    fallback = False

    # ======================================
    # Explicit dimension preference
    # ======================================

    if requested == "3d":

        if route_3d:

            use_3d = True

        else:

            fallback = True

    elif requested == "auto":

        if route_3d:

            use_3d = (

                route_3d["prefer_3d"]

                or explicit_3d

            )

        elif explicit_3d:

            fallback = True

    # Explicit 2D always takes priority
    # over automatic 3D preferences.

    # ======================================
    # Specialized 3D route
    # ======================================

    if use_3d:

        return {

            "status": "dimension_route_ready",

            "topic": topic,

            "requested_dimension": requested,

            "selected_dimension": "3d",

            "route_type": "specialized_3d",

            "engine": "stem_3d",

            "model": route_3d["model"],

            "module":
                "animation_engine.visual_objects.stem_3d_renderer",

            "function":
                "render_stem_3d",

            "reason": route_3d["reason"],

            "fallback_used": False,

            "additional_ai_calls": 0,

        }

    # ======================================
    # Existing 2D route
    # ======================================

    specialized = (

        route_2d["route_type"]
        == "specialized"

    )

    return {

        "status": "dimension_route_ready",

        "topic": topic,

        "requested_dimension": requested,

        "selected_dimension": "2d",

        "route_type": (

            "specialized_2d"

            if specialized

            else "generalized_2d"

        ),

        "engine": route_2d["engine"],

        "model": route_2d["model"],

        "reason": (

            "Requested 3D model is unavailable; "
            "using a 2D fallback"

            if fallback

            else route_2d["reason"]

        ),

        "fallback_used": fallback,

        "routing_topic": routing_topic,

        "routing_2d": route_2d,

        "additional_ai_calls": 0,

    }
