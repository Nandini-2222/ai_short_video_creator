
"""
Educational Relationship Profiles.

Defines reusable relationship requirements
for different educational network structures.

Uses deterministic Python rules.
"""

import re
from copy import deepcopy


# ==================================================
# 1. RELATIONSHIP PROFILE REGISTRY
# ==================================================

RELATIONSHIP_PROFILES = {

    "bidirectional_communication": {

        "description": (
            "Information travels between "
            "communicating entities in both directions."
        ),

        "keywords": [
            "client server architecture",
            "client server communication",
            "client server model",
            "two way communication",
            "bidirectional communication",
            "request response architecture",
        ],

        "required_checks": [
            "bidirectional_paths",
        ],

        "requires_directed": True,

        "prompt_guidance": (
            "Show complete communication paths "
            "between participating entities. "
            "Include forward and return connections."
        ),
    },

    "forward_flow": {

        "description": (
            "Information moves through successive "
            "layers or processing components."
        ),

        "keywords": [
            "feedforward neural network",
            "feed forward neural network",
            "forward propagation",
            "data pipeline",
            "processing pipeline",
        ],

        "required_checks": [
            "acyclic",
            "forward_layers",
            "source_and_sink",
        ],

        "requires_directed": True,

        "prompt_guidance": (
            "Arrange entities in logical layers. "
            "Connections must move towards higher "
            "layers without directed cycles."
        ),
    },

    "hierarchical_tree": {

        "description": (
            "A hierarchical structure with "
            "one root and unique parent relationships."
        ),

        "keywords": [
            "decision tree",
            "binary tree",
            "rooted tree",
            "classification tree",
            "organization tree",
            "hierarchical tree",
        ],

        "required_checks": [
            "rooted_tree",
        ],

        "requires_directed": True,

        "prompt_guidance": (
            "Use one root node. Each non-root "
            "node must have exactly one parent. "
            "Avoid cycles."
        ),
    },

    "dependency_graph": {

        "description": (
            "A directed acyclic network "
            "representing prerequisite relationships."
        ),

        "keywords": [
            "directed acyclic graph",
            "acyclic dependency graph",
            "task dependency dag",
            "prerequisite dag",
        ],

        "required_checks": [
            "acyclic",
        ],

        "requires_directed": True,

        "prompt_guidance": (
            "Represent dependency direction "
            "consistently. Do not create "
            "circular dependencies."
        ),
    },

    "feedback_system": {

        "description": (
            "A system containing a feedback path "
            "that returns information."
        ),

        "keywords": [
            "closed loop control system",
            "feedback control system",
            "negative feedback loop",
            "positive feedback loop",
        ],

        "required_checks": [
            "directed_cycle",
        ],

        "requires_directed": True,

        "prompt_guidance": (
            "Include the complete feedback path "
            "returning information to an earlier "
            "component in the system."
        ),
    },

    "general_network": {

        "description": (
            "A general educational network "
            "without additional topology restrictions."
        ),

        "keywords": [],

        "required_checks": [],

        "requires_directed": False,

        "prompt_guidance": (
            "Use meaningful entities and "
            "educationally appropriate connections."
        ),
    },
}


# ==================================================
# 2. NORMALIZE TOPIC
# ==================================================

def normalize_topic(topic):

    if not isinstance(topic, str):

        raise TypeError(
            "Topic must be a string."
        )

    normalized = re.sub(
        r"[\W_]+",
        " ",
        topic.casefold(),
    )

    return " ".join(
        normalized.split()
    )


# ==================================================
# 3. PHRASE MATCHING
# ==================================================

def contains_phrase(text, phrase):

    return (
        f" {phrase} "
        in f" {text} "
    )


# ==================================================
# 4. PROFILE RETRIEVAL
# ==================================================

def get_relationship_profile(profile_name):

    if profile_name not in RELATIONSHIP_PROFILES:

        raise ValueError(
            f"Unknown relationship profile: "
            f"{profile_name}"
        )

    return deepcopy(
        RELATIONSHIP_PROFILES[profile_name]
    )


def get_available_profiles():

    return list(
        RELATIONSHIP_PROFILES.keys()
    )


# ==================================================
# 5. AUTOMATIC PROFILE SELECTION
# ==================================================

def select_relationship_profile(topic):

    normalized = normalize_topic(topic)

    if not normalized:

        raise ValueError(
            "Topic cannot be empty."
        )

    candidates = []

    for profile_name, profile in (
        RELATIONSHIP_PROFILES.items()
    ):

        if profile_name == "general_network":

            continue

        matched_keywords = []

        for keyword in profile["keywords"]:

            if contains_phrase(
                normalized,
                normalize_topic(keyword),
            ):

                matched_keywords.append(
                    keyword
                )

        if matched_keywords:

            score = max(
                len(keyword.split())
                for keyword in matched_keywords
            )

            candidates.append({
                "profile": profile_name,
                "score": score,
                "matched_keywords": (
                    matched_keywords
                ),
            })

    candidates.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    # No known profile: use general validation.

    if not candidates:

        selected = "general_network"

        method = "general_fallback"

    # Multiple matching profiles may indicate
    # a compound or ambiguous topic.

    elif len(candidates) > 1:

        selected = "general_network"

        method = "ambiguous_fallback"

    else:

        selected = candidates[0]["profile"]

        method = "deterministic_phrase_match"

    profile = get_relationship_profile(
        selected
    )

    return {
        "status": "success",
        "topic": topic,
        "selected_profile": selected,
        "selection_method": method,
        "required_checks": (
            profile["required_checks"]
        ),
        "requires_directed": (
            profile["requires_directed"]
        ),
        "prompt_guidance": (
            profile["prompt_guidance"]
        ),
        "candidates": candidates,
        "factual_accuracy_verified": False,
    }
