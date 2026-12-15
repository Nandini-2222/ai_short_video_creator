
from copy import deepcopy

from .selector import (
    normalize_text,
    contains_keyword,
)


# Initial educational relationship rules.
# Additional subject-specific rules can be registered later.

RELATIONSHIP_RULES = [

    {
        "rule_id": "light_to_leaf",
        "required_objects": ["sun", "plant"],
        "keywords": [
            "sunlight",
            "light energy",
        ],
        "source": "sun",
        "target": "plant",
        "target_part": "leaves",
        "action": "energy_transfer",
        "movement": "particle_flow",
        "description": "Light energy reaches the leaves.",
        "color": "#FACC15",
        "priority": 10,
    },

    {
        "rule_id": "carbon_dioxide_to_leaf",
        "required_objects": [
            "carbon_dioxide",
            "plant",
        ],
        "keywords": [
            "carbon dioxide",
            "co2",
        ],
        "source": "carbon_dioxide",
        "target": "plant",
        "target_part": "leaves",
        "action": "absorption",
        "movement": "move_to_target",
        "description": "Carbon dioxide enters the leaves.",
        "color": "#FFFFFF",
        "priority": 20,
    },

    {
        "rule_id": "water_to_roots",
        "required_objects": [
            "water_droplet",
            "plant",
        ],
        "keywords": [
            "water",
            "water absorption",
        ],
        "source": "water_droplet",
        "target": "plant",
        "target_part": "roots",
        "action": "absorption",
        "movement": "move_to_target",
        "description": "Roots absorb water.",
        "color": "#38BDF8",
        "priority": 30,
    },

    {
        "rule_id": "water_transport",
        "required_objects": [
            "water_droplet",
            "plant",
        ],
        "keywords": [
            "water",
            "water absorption",
        ],
        "source": "water_droplet",
        "source_anchor": "plant",
        "source_part": "roots",
        "target": "plant",
        "target_part": "stem",
        "target_point": "top",
        "action": "transport",
        "movement": "move_to_target",
        "description": "Water travels upwards through the stem.",
        "color": "#38BDF8",
        "priority": 40,
    },

    {
        "rule_id": "oxygen_release",
        "required_objects": [
            "oxygen",
            "plant",
        ],
        "keywords": [
            "oxygen",
            "o2",
        ],
        "source": "oxygen",
        "source_anchor": "plant",
        "source_part": "leaves",
        "target": "oxygen",
        "target_part": None,
        "action": "release",
        "movement": "move_to_target",
        "description": "Oxygen is released from the leaves.",
        "color": "#60A5FA",
        "priority": 50,
    },

]


def detect_object_relationships(
    selection,
    stage_description="",
    narration="",
):
    """Detect supported educational relationships."""

    selected_ids = {
        item["object_id"]
        for item in selection.get(
            "selected_objects", []
        )
    }

    text = normalize_text(
        stage_description + " " + narration
    )

    topic = normalize_text(
        selection.get("topic", "")
    )

    relationships = []

    # Restrict the initial biological rules to
    # their supported scientific context.
    #
    # Keyword presence alone cannot determine
    # whether oxygen is consumed or released.

    if topic != "photosynthesis":

        return {
            "status": "no_supported_relationships",
            "relationships": [],
            "relationship_count": 0,
            "additional_ai_calls": 0,
        }

    for rule in RELATIONSHIP_RULES:

        required = set(
            rule["required_objects"]
        )

        if not required.issubset(selected_ids):

            continue

        matches = [
            keyword
            for keyword in rule["keywords"]
            if contains_keyword(text, keyword)
        ]

        if not matches:

            continue

        # Require an explicit release cue.
        if rule["rule_id"] == "oxygen_release":

            release_terms = [
                "released",
                "release",
                "releases",
                "produced",
                "produces",
            ]

            if not any(
                contains_keyword(text, term)
                for term in release_terms
            ):

                continue

        relationship = deepcopy(rule)

        relationship["matched_keywords"] = (
            matches
        )

        relationships.append(relationship)

    relationships.sort(
        key=lambda item: item["priority"]
    )

    return {
        "status": (
            "relationships_ready"
            if relationships
            else "no_supported_relationships"
        ),
        "relationships": relationships,
        "relationship_count": len(
            relationships
        ),
        "selection_method": (
            "deterministic_relationship_rules"
        ),
        "additional_ai_calls": 0,
    }
