import re

from .grounded_candidate_selector import (
    is_formula,
    is_complete_sentence,
)

from .learning_objective_coverage import normalize_terms


ROLE_SECTIONS = {
    "introduction": [
        "introduction", "mechanism", "summary",
    ],
    "foundation": [
        "introduction", "components", "mechanism",
    ],
    "core_components": [
        "components", "introduction", "mechanism", "example",
    ],
    "objective_explanation": [
        "components", "mechanism", "model",
        "summary", "example", "introduction",
    ],
    "mechanism": [
        "mechanism", "components", "summary",
    ],
    "model_explanation": [
        "model", "mechanism", "summary",
    ],
    "worked_example": [
        "example", "model", "mechanism",
    ],
    "visual_demonstration": [
        "example", "mechanism", "components",
    ],
    "summary": [
        "summary", "introduction", "mechanism",
    ],
}


# Reviewed scientific knowledge extensions.
# These are data, not topic-specific recovery algorithms.

KNOWLEDGE_EXTENSIONS = {
    ("physics", "projectile_motion"): {

        "introduction": [
            (
                "Projectile motion combines horizontal "
                "and vertical movement.",
                "Horizontal and vertical motion",
            ),
            (
                "Gravity causes a launched object to "
                "follow a curved trajectory.",
                "Curved trajectory",
            ),
            (
                "The ideal model ignores air resistance "
                "and assumes constant gravity.",
                "Ideal projectile model",
            ),
        ],

        "components": [
            (
                "Initial velocity determines the starting "
                "speed and direction of the projectile.",
                "Initial velocity",
            ),
            (
                "The launch angle determines how velocity "
                "is divided into horizontal and vertical components.",
                "Launch angle",
            ),
            (
                "Gravity changes the vertical velocity "
                "throughout the flight.",
                "Gravitational acceleration",
            ),
            (
                "A thrown ball is a simple real-world "
                "example of projectile motion.",
                "Real-world example: thrown ball",
            ),
        ],

        "mechanism": [
            (
                "The projectile moves horizontally while "
                "gravity accelerates it downward.",
                "Horizontal movement and gravity",
            ),
            (
                "Vertical velocity becomes zero at "
                "the maximum height.",
                "Maximum height",
            ),
            (
                "The projectile accelerates downward "
                "as it returns to its launch height.",
                "Descent",
            ),
        ],

        "model": [
            (
                "Horizontal displacement is the horizontal "
                "velocity multiplied by elapsed time.",
                "x = v*cos(theta)*t",
            ),
            (
                "Vertical displacement depends on initial "
                "vertical velocity, time and gravitational acceleration.",
                "y = v*sin(theta)*t - 0.5*g*t^2",
            ),
            (
                "Maximum height is initial vertical velocity "
                "squared divided by twice gravitational acceleration.",
                "H = v^2*sin(theta)^2/(2*g)",
            ),
            (
                "For equal launch and landing heights, range "
                "is initial speed squared times sine of twice "
                "the launch angle divided by gravity.",
                "R = v^2*sin(2*theta)/g",
            ),
            (
                "A position graph shows a parabolic "
                "trajectory when height is plotted against "
                "horizontal distance.",
                "Position graph: parabolic trajectory",
            ),
            (
                "A vertical velocity graph shows a "
                "straight line with a negative slope.",
                "Vertical velocity graph",
            ),
            (
                "The horizontal velocity graph remains "
                "constant when air resistance is ignored.",
                "Horizontal velocity graph",
            ),
            (
                "Unlike uniform straight-line motion, "
                "projectile motion has changing vertical velocity.",
                "Projectile versus uniform motion",
            ),
            (
                "Circular motion follows a circular path, "
                "while ideal projectile motion follows a parabola.",
                "Projectile versus circular motion",
            ),
        ],

        "summary": [
            (
                "Horizontal velocity stays constant when "
                "air resistance is ignored.",
                "Constant horizontal velocity",
            ),
            (
                "Gravity changes vertical velocity and "
                "produces the curved trajectory.",
                "Changing vertical velocity",
            ),
            (
                "Launch speed and launch angle affect "
                "the maximum height and range.",
                "Speed, angle, height and range",
            ),
        ],
    },
}


def prepare_grounded_entries(scene):

    context = scene.get("scientific_context") or {}
    profile = context.get("reference_profile") or {}

    role = scene.get("role")

    if not context.get("supported") or not profile:
        return []

    sections = ROLE_SECTIONS.get(role, [])

    extensions = KNOWLEDGE_EXTENSIONS.get(
        (context.get("engine"), context.get("model")),
        {},
    )

    entries = []
    seen = set()

    def add(narration, display, section):

        narration = " ".join(narration.split())
        display = " ".join(display.split())

        if not narration or not display:
            return

        if len(display) > 90:
            return

        if not is_complete_sentence(narration):
            return

        key = narration.casefold().rstrip(".")

        if key in seen:
            return

        seen.add(key)

        entries.append({
            "narration": narration,
            "display": display,
            "section": section,
        })

    for section in sections:

        for narration, display in extensions.get(
            section, []
        ):
            add(narration, display, section)

        values = profile.get(section, [])

        if isinstance(values, str):
            values = [values]

        if not isinstance(values, list):
            continue

        for fact in values:

            if not isinstance(fact, str):
                continue

            fact = fact.strip()

            if not fact or is_formula(fact):
                continue

            if "=" in fact or "->" in fact:
                continue

            if ":" in fact:

                label, value = fact.split(":", 1)

                narration = (
                    f"The {label.strip().lower()} "
                    f"is {value.strip()}."
                )

                narration = narration.replace(
                    "m/s", "meters per second"
                )

                narration = re.sub(
                    r"(?<=\d)\s+m\b",
                    " meters",
                    narration,
                )

                narration = re.sub(
                    r"(?<=\d)\s+s\b",
                    " seconds",
                    narration,
                )

                add(narration, fact, section)

                continue

            sentences = re.split(
                r"(?<=[.!?])\s+",
                fact,
            )

            for sentence in sentences:

                sentence = sentence.strip()

                if not sentence:
                    continue

                add(
                    sentence.rstrip(".") + ".",
                    sentence,
                    section,
                )

    objectives = " ".join(
        scene.get("learning_objectives", [])
    )

    terms = normalize_terms(objectives)

    # Rank relevant entries before the selector's
    # bounded combination search.

    if terms:

        entries.sort(
            key=lambda item: (
                -len(
                    terms & normalize_terms(
                        item["narration"]
                    )
                ),
                sections.index(item["section"]),
            )
        )

    return entries
