
import re
from decimal import Decimal


CONDITION_RULES = {
    "air_resistance_ignored": (
        r"(?:ignor(?:e|es|ed|ing)\s+air resistance|"
        r"without air resistance|"
        r"no air resistance|"
        r"air resistance\s+(?:is\s+)?"
        r"(?:ignored|neglected|disregarded))"
    ),
    "friction_ignored": (
        r"(?:ignor(?:e|es|ed|ing)\s+friction|"
        r"without friction|"
        r"no friction|frictionless|"
        r"friction\s+(?:is\s+)?"
        r"(?:ignored|neglected))"
    ),
    "constant_temperature": (
        r"(?:constant temperature|"
        r"temperature remains constant|"
        r"temperature is constant)"
    ),
    "constant_pressure": (
        r"(?:constant pressure|"
        r"pressure remains constant|"
        r"pressure is constant)"
    ),
    "zero_initial_velocity": (
        r"(?:zero initial velocity|"
        r"initial velocity is zero|"
        r"starts from rest|"
        r"released from rest)"
    ),
    "constant_acceleration": (
        r"(?:constant (?:downward )?acceleration|"
        r"acceleration remains constant|"
        r"acceleration is constant)"
    ),
}


def extract_conditions(text):

    return {
        name
        for name, pattern in CONDITION_RULES.items()
        if re.search(pattern, text, re.IGNORECASE)
    }


def extract_formulas(text):

    return [
        match.group(0).strip()
        for match in re.finditer(
            r"\bFormula\s*:\s*[^.!?]+"
            r"(?:\.\d+[^.!?]*)*",
            text,
            flags=re.IGNORECASE,
        )
    ]


def normalize_formula(text):

    text = re.sub(
        r"^Formula\s*:\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )

    text = text.replace("?", "^2")
    text = text.replace("?", "^3")
    text = text.replace("?", "-")

    return re.sub(r"\s+", "", text).rstrip(".")


def extract_numbers(text):

    numbers = re.findall(
        r"(?<![A-Za-z0-9_])"
        r"-?\d+(?:\.\d+)?",
        text,
    )

    return {
        str(Decimal(number).normalize())
        for number in numbers
    }


def extract_spoken_number_terms(text):

    pattern = (
        r"\b(?:zero|one|two|three|four|five|six|"
        r"seven|eight|nine|ten|eleven|twelve|"
        r"thirteen|fourteen|fifteen|sixteen|"
        r"seventeen|eighteen|nineteen|twenty|"
        r"thirty|forty|fifty|sixty|seventy|"
        r"eighty|ninety|hundred|thousand|"
        r"million|billion|point|half|quarter)\b"
    )

    return set(
        re.findall(pattern, text.casefold())
    )


def extract_negations(text):

    return set(
        re.findall(
            r"\b(?:not|never|without|no|cannot)\b",
            text.casefold(),
        )
    )


def has_sentence_fragments(text):

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text.strip(),
    )

    for sentence in sentences:

        if not sentence.strip():
            continue

        if sentence.lower().startswith("formula:"):
            continue

        if len(sentence.split()) < 4:
            return True

    return False


def validate_scientific_preservation(
    original,
    candidate,
):

    if not isinstance(original, str):
        raise ValueError("Original narration must be text.")

    if not isinstance(candidate, str):
        raise ValueError("Candidate narration must be text.")

    errors = []

    original_conditions = extract_conditions(original)
    candidate_conditions = extract_conditions(candidate)

    missing_conditions = (
        original_conditions - candidate_conditions
    )

    if missing_conditions:

        errors.append(
            "Scientific assumptions removed: "
            + ", ".join(sorted(missing_conditions))
        )

    original_formulas = {
        normalize_formula(item)
        for item in extract_formulas(original)
    }

    candidate_formulas = {
        normalize_formula(item)
        for item in extract_formulas(candidate)
    }

    if original_formulas != candidate_formulas:

        errors.append(
            "Mathematical formula changed or removed."
        )

    if extract_numbers(original) != extract_numbers(candidate):

        errors.append(
            "Written numerical values changed."
        )

    if (
        extract_spoken_number_terms(original)
        != extract_spoken_number_terms(candidate)
    ):

        errors.append(
            "Spoken numerical terms changed."
        )

    if not extract_negations(original).issubset(
        extract_negations(candidate)
    ):

        errors.append(
            "Original negation markers removed."
        )

    if has_sentence_fragments(candidate):

        errors.append(
            "Possible incomplete sentence detected."
        )

    return {
        "valid": not errors,
        "errors": errors,
        "original_conditions": sorted(original_conditions),
        "candidate_conditions": sorted(candidate_conditions),
        "formula_preservation_checked": True,
        "numerical_preservation_checked": True,
        "semantic_accuracy_verified": False,
        "factual_accuracy_verified": False,
        "additional_ai_calls": 0,
    }
