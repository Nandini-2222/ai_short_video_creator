
"""
Intelligent Educational Animation Component Selector.

Uses deterministic weighted scoring to recommend
suitable animation components for educational topics.

Does not require an LLM for component selection.
"""

import re

from .component_capabilities import (
    get_all_capabilities,
)


# =============================================
# 1. Selection scoring weights
# =============================================

SCORING_WEIGHTS = {
    "example_match": 40,
    "capability_match": 25,
    "keyword_match": 10,
    "subject_match": 5,
}

MINIMUM_SCORE = 10

AMBIGUITY_MARGIN = 5


# =============================================
# 2. Normalize educational text
# =============================================

def normalize_text(text):

    if not isinstance(text, str):

        raise TypeError(
            "Input must be a string."
        )

    text = text.casefold()

    text = text.replace("&", " and ")

    text = re.sub(
        r"[^a-z0-9]+",
        " ",
        text,
    )

    return " ".join(text.split())


# =============================================
# 3. Check complete phrase matching
# =============================================

def contains_phrase(text, phrase):

    text = normalize_text(text)

    phrase = normalize_text(phrase)

    if not phrase:

        return False

    pattern = (
        r"(?<!\w)"
        + re.escape(phrase)
        + r"(?!\w)"
    )

    return bool(
        re.search(pattern, text)
    )


# =============================================
# 4. Calculate component suitability score
# =============================================

def calculate_component_score(
    topic,
    component_type,
    definition,
    subject="",
    visualization_requirements=None,
):

    requirements = (
        visualization_requirements or []
    )

    score = 0

    matched_examples = []

    matched_keywords = []

    matched_capabilities = []

    matched_subject = False

    # -----------------------------------------
    # Example topic matching
    # -----------------------------------------

    for example in definition["example_topics"]:

        if contains_phrase(topic, example):

            matched_examples.append(example)

    if matched_examples:

        score += SCORING_WEIGHTS[
            "example_match"
        ]

    # -----------------------------------------
    # Keyword matching
    # -----------------------------------------

    for keyword in definition["keywords"]:

        if contains_phrase(topic, keyword):

            matched_keywords.append(keyword)

    score += (
        len(matched_keywords)
        * SCORING_WEIGHTS["keyword_match"]
    )

    # -----------------------------------------
    # Educational capability matching
    # -----------------------------------------

    for capability in definition["capabilities"]:

        capability_text = normalize_text(
            capability
        )

        matched = contains_phrase(
            topic,
            capability_text,
        )

        if not matched:

            matched = any(

                contains_phrase(
                    requirement,
                    capability_text,
                )

                for requirement in requirements

            )

        if matched:

            matched_capabilities.append(
                capability
            )

    score += (
        len(matched_capabilities)
        * SCORING_WEIGHTS["capability_match"]
    )

    # -----------------------------------------
    # Educational subject matching
    # -----------------------------------------

    normalized_subject = normalize_text(
        subject
    )

    if normalized_subject:

        matched_subject = any(

            normalized_subject
            == normalize_text(item)

            for item in definition[
                "applicable_subjects"
            ]

        )

    if matched_subject:

        score += SCORING_WEIGHTS[
            "subject_match"
        ]

    # -----------------------------------------
    # Return detailed scoring information
    # -----------------------------------------

    return {

        "component_type": component_type,

        "component_name": definition["name"],

        "score": score,

        "matched_examples": matched_examples,

        "matched_keywords": matched_keywords,

        "matched_capabilities": (
            matched_capabilities
        ),

        "matched_subject": matched_subject,

        "required_config_fields": definition[
            "required_config_fields"
        ],

        "limitations": definition[
            "limitations"
        ],

    }


# =============================================
# 5. Intelligent component selection
# =============================================

def select_component(
    topic,
    subject="",
    dimension="2d",
    visualization_requirements=None,
):

    # Validate input

    if not isinstance(topic, str):

        raise TypeError(
            "Topic must be a string."
        )

    if not isinstance(subject, str):

        raise TypeError(
            "Subject must be a string."
        )

    if not isinstance(dimension, str):

        raise TypeError(
            "Dimension must be a string."
        )

    topic = topic.strip()

    dimension = dimension.strip().lower()

    if dimension not in ("2d", "3d"):

        raise ValueError(
            "Dimension must be 2d or 3d."
        )

    if not normalize_text(topic):

        return {

            "status": "invalid_input",

            "message": (
                "Educational topic cannot be empty."
            ),

            "selected_component": None,

            "ranked_components": [],

        }

    if visualization_requirements is None:

        visualization_requirements = []

    if not isinstance(
        visualization_requirements,
        (list, tuple),
    ):

        raise TypeError(
            "Visualization requirements must "
            "be a list or tuple."
        )

    if not all(

        isinstance(item, str)

        for item in visualization_requirements

    ):

        raise TypeError(
            "Every visualization requirement "
            "must be a string."
        )

    # Retrieve component capabilities

    capabilities = get_all_capabilities()

    candidates = []

    excluded_components = []

    # Evaluate every available component

    for component_type, definition in (
        capabilities.items()
    ):

        if definition["status"] != "implemented":

            continue

        # Exclude unsupported dimensions

        if dimension not in definition[
            "supported_dimensions"
        ]:

            excluded_components.append(
                component_type
            )

            continue

        result = calculate_component_score(

            topic=topic,

            component_type=component_type,

            definition=definition,

            subject=subject,

            visualization_requirements=(
                visualization_requirements
            ),

        )

        candidates.append(result)

    # Handle unsupported dimensions

    if not candidates:

        return {

            "status": "unsupported_dimension",

            "topic": topic,

            "dimension": dimension,

            "selected_component": None,

            "ranked_components": [],

            "excluded_components": (
                excluded_components
            ),

            "message": (
                f"No implemented components "
                f"support {dimension} animation."
            ),

        }

    # Rank components by suitability score

    candidates.sort(

        key=lambda item: item["score"],

        reverse=True,

    )

    best = candidates[0]

    second_score = (

        candidates[1]["score"]

        if len(candidates) > 1

        else 0

    )

    score_margin = (
        best["score"] - second_score
    )

    result = {

        "topic": topic,

        "subject": subject,

        "dimension": dimension,

        "selected_component": None,

        "best_score": best["score"],

        "score_margin": score_margin,

        "ranked_components": candidates,

        "excluded_components": (
            excluded_components
        ),

    }

    # Reject insufficient evidence

    if best["score"] < MINIMUM_SCORE:

        result.update({

            "status": "insufficient_information",

            "message": (
                "Not enough information to select "
                "a suitable animation component."
            ),

        })

        return result

    # Handle ambiguous component selection

    if (

        len(candidates) > 1

        and score_margin <= AMBIGUITY_MARGIN

    ):

        result.update({

            "status": "needs_clarification",

            "message": (
                "Multiple components have similar "
                "suitability scores. Provide more "
                "specific visualization requirements."
            ),

            "recommended_components": [

                item["component_type"]

                for item in candidates

                if (
                    best["score"] - item["score"]
                    <= AMBIGUITY_MARGIN
                )

            ],

        })

        return result

    # Return successful component selection

    result.update({

        "status": "success",

        "selected_component": (
            best["component_type"]
        ),

        "selection_details": best,

        "message": (
            f"Selected {best['component_name']} "
            f"using weighted suitability scoring."
        ),

    })

    return result


# =============================================
# 6. Recommend ranked animation components
# =============================================

def recommend_components(
    topic,
    subject="",
    dimension="2d",
    visualization_requirements=None,
):

    result = select_component(

        topic=topic,

        subject=subject,

        dimension=dimension,

        visualization_requirements=(
            visualization_requirements
        ),

    )

    return [

        candidate

        for candidate in result.get(
            "ranked_components", []
        )

        if candidate["score"] >= MINIMUM_SCORE

    ]


# =============================================
# 7. Format selection results
# =============================================

def format_selection_result(result):

    lines = [

        "=" * 50,

        "INTELLIGENT COMPONENT SELECTION",

        "=" * 50,

        f"Topic: {result.get('topic', '')}",

        f"Subject: {result.get('subject', '')}",

        f"Status: {result['status']}",

        (
            "Selected Component: "
            f"{result.get('selected_component')}"
        ),

        f"Best Score: {result.get('best_score', 0)}",

        "",

        "COMPONENT RANKING",

        "-" * 50,

    ]

    for candidate in result.get(
        "ranked_components", []
    ):

        lines.append(

            f"{candidate['component_type']}: "
            f"{candidate['score']}"

        )

    lines.extend([

        "",

        result.get("message", ""),

        "=" * 50,

    ])

    return "\n".join(lines)
