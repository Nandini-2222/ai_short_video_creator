
import re

from copy import deepcopy

from .universal_batch import validate_visual_labels

from .automatic_composite_planner import check_protection


def extract_assigned_stages(scene):

    if check_protection(scene):
        return []

    if scene.get("role") != "mechanism":
        return []

    purpose = scene.get("purpose", "")

    match = re.search(
        r"Teach only these consecutive stages:\s*(.+?)\.",
        purpose,
        re.I
    )

    if not match:
        return []

    stages = [
        item.strip()
        for item in match.group(1).split(",")
    ]

    if not 2 <= len(stages) <= 4:
        return []

    if len({s.casefold() for s in stages}) != len(stages):
        return []

    if not all(
        2 <= len(stage) <= 40
        and re.fullmatch(r"[A-Za-z][A-Za-z -]*", stage)
        for stage in stages
    ):
        return []

    return stages


def build_stage_schema(stages):

    properties = {
        f"stage_{index + 1}": {
            "type": "string",
            "minLength": 20,
            "maxLength": 180
        }
        for index in range(len(stages))
    }

    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False
    }


def build_stage_prompt(package, scene, stages):

    assignments = "\n".join(
        f"stage_{index + 1}: {stage}"
        for index, stage in enumerate(stages)
    )

    target = scene["target_word_count"]

    words_per_stage = max(
        10,
        min(20, round(target / len(stages)) - 1)
    )

    return f"""
Topic: {package["topic"]}
Subject: {package["subject"]}
Level: {package["level"]}

Explain these exact stages separately:

{assignments}

For each JSON field:
- Begin with the exact assigned stage name.
- Write one complete factual sentence.
- Explain its specific operation and result.
- Distinguish it from the other assigned stages.
- Use accurate subject-specific terminology.
- Use approximately {words_per_stage} words.
- Do not include First, Next, Then or Finally.
- Do not give teaching instructions.
- Do not invent numerical values.
- Return only the required JSON object.
"""


def assemble_stage_content(scene, stages, response):

    expected = {
        f"stage_{index + 1}"
        for index in range(len(stages))
    }

    if not isinstance(response, dict):
        raise ValueError("Expected stage response object")

    if set(response) != expected:
        raise ValueError("Missing or unexpected stage fields")

    descriptions = []
    narration_parts = []
    visual_stages = []

    for index, label in enumerate(stages):

        value = response[f"stage_{index + 1}"]

        if not isinstance(value, str):
            raise ValueError("Invalid stage explanation")

        sentence = value.strip()

        if not sentence.casefold().startswith(
            label.casefold() + " "
        ):
            raise ValueError(
                "Assigned stage name missing: " + label
            )

        if not sentence.endswith("."):
            raise ValueError("Incomplete explanation")

        if sentence.count(".") != 1:
            raise ValueError("Expected one sentence")

        # PHASE14I3_ADAPTIVE_STAGE_BUDGET
        stage_words = len(sentence.split())

        target = scene["target_word_count"]

        scene_maximum = max(
            5,
            int(target * 1.5)
        )

        stage_minimum = max(
            6,
            len(label.split()) + 3
        )

        stage_maximum = min(
            30,
            scene_maximum
            - (len(stages) - 1) * 6
            - len(stages)
        )

        if not stage_minimum <= stage_words <= stage_maximum:

            raise ValueError(
                f"Stage word budget exceeded: "
                f"{label}: {stage_words} words; "
                f"expected {stage_minimum}-{stage_maximum}"
            )

        if re.search(r"[\{\}\[\]]", sentence):
            raise ValueError("Invalid serialized content")

        descriptions.append(sentence)

        if index == 0:
            marker = "First"
        elif index == len(stages) - 1:
            marker = "Finally"
        else:
            marker = "Next"

        narration_parts.append(
            marker + ", " + sentence
        )

        visual_stages.append({
            "label": label[0].upper() + label[1:],
            "description": sentence
        })

    if len({
        item.casefold()
        for item in descriptions
    }) != len(descriptions):

        raise ValueError("Repeated stage explanations")

    title = " and ".join(
        stage["label"]
        for stage in visual_stages
    )

    content = {
        "title": title,
        "narration": " ".join(narration_parts),
        "display_content": [
            stage["label"]
            for stage in visual_stages
        ],
        "component_content": {
            "title": title,
            "stages": visual_stages,
            "learning_takeaways": [
                descriptions[0],
                descriptions[-1]
            ]
        }
    }

    target = scene["target_word_count"]

    minimum = max(5, int(target * 0.6))
    maximum = max(minimum, int(target * 1.5))

    count = len(content["narration"].split())

    if not minimum <= count <= maximum:
        raise ValueError(
            f"Narration words {count}; "
            f"expected {minimum}-{maximum}"
        )

    if not validate_visual_labels(content, "process"):
        raise ValueError("Visual label alignment failed")

    return content


def generate_structured_stage_content(
    package,
    scene,
    requester=None
):

    stages = extract_assigned_stages(scene)

    if not stages:
        return {
            "status": "not_applicable",
            "content": None,
            "additional_ai_calls": 0
        }

    from . import adaptive_scene_generator as generator

    requester = requester or generator.generate_local

    try:

        raw = requester(
            prompt=build_stage_prompt(
                package,
                scene,
                stages
            ),
            model=generator.MODEL,
            temperature=0,
            num_predict=250,
            num_ctx=4096,
            timeout=90,
            retries=1,
            response_format=build_stage_schema(stages)
        )

        response = (
            generator.parse_educational_response(raw)
        )

        response = normalize_stage_response(
            stages,
            response
        )

        content = assemble_stage_content(
            scene,
            stages,
            response
        )

        generator.validate_generated_content(
            content,
            "process",
            scene,
            package["topic"]
        )

        instruction = generator.build_adaptive_instruction(
            package,
            scene,
            content,
            "process",
            visual_source=(
                "python_research_stage_structure"
            )
        )

        return {
            "status": "structured_stage_ready",
            "content": content,
            "instruction": instruction,
            "assigned_stages": stages,
            "additional_ai_calls": 1,
            "visual_structure_source": (
                "python_research_stage_structure"
            ),
            "factual_accuracy_verified": False,
            "requires_review": True
        }

    except Exception as error:

        return {
            "status": "structured_stage_rejected",
            "content": None,
            "reason": str(error),
            "additional_ai_calls": 1
        }


# PHASE14I1_RECOVERY

def build_stage_prompt(package, scene, stages):

    assignments = "\n".join(
        f"stage_{i + 1}: {stage}"
        for i, stage in enumerate(stages)
    )

    topic = package["topic"]

    return f"""
Topic: {topic}

Explain these exact stages separately:

{assignments}

For each JSON field:
- Explain only its assigned stage.
- Write one factual complete sentence.
- Begin with the exact assigned stage name.
- Explain what the stage does.
- Use 12 to 20 words.
- Use simple educational English.
- Do not include First, Next, Then or Finally.
- Do not repeat another stage.
- Do not invent numerical values.
- Return only the required JSON object.
"""


def normalize_stage_response(stages, response):

    from copy import deepcopy
    from .narration_visual_compiler import (
        load_linguistic_model
    )

    if not isinstance(response, dict):
        raise ValueError("Invalid stage response")

    result = deepcopy(response)

    for index, label in enumerate(stages):

        key = f"stage_{index + 1}"

        value = result.get(key)

        if not isinstance(value, str):
            continue

        sentence = value.strip()

        # Normalize whitespace only.
        sentence = " ".join(sentence.split())

        # Accept a harmless stage-name separator.
        sentence = re.sub(
            r"^" + re.escape(label) + r"\s*:\s*",
            label + " ",
            sentence,
            flags=re.I
        )

        if not sentence.casefold().startswith(
            label.casefold() + " "
        ):
            result[key] = sentence
            continue

        # Add a missing period only when linguistic
        # analysis suggests a complete statement.
        if not sentence.endswith("."):

            if sentence.endswith(
                (",", ";", ":", "-", "?", "!")
            ):
                result[key] = sentence
                continue

            nlp = load_linguistic_model()

            doc = nlp(sentence)

            tokens = [
                token for token in doc
                if not token.is_space
                and not token.is_punct
            ]

            if tokens:

                last = tokens[-1]

                has_verb = any(
                    token.pos_ in {"VERB", "AUX"}
                    for token in tokens
                )

                has_subject = any(
                    token.dep_ in {
                        "nsubj",
                        "nsubjpass"
                    }
                    for token in tokens
                )

                safe_ending = last.pos_ in {
                    "NOUN",
                    "PROPN",
                    "ADJ",
                    "ADV",
                    "PRON"
                }

                if (
                    has_verb
                    and has_subject
                    and safe_ending
                    and 10 <= len(sentence.split()) <= 22
                ):
                    sentence += "."

        result[key] = sentence

    return result


# PHASE14I2_NORMALIZATION

def normalize_stage_response(stages, response):

    from copy import deepcopy

    if not isinstance(response, dict):
        raise ValueError("Invalid stage response")

    result = deepcopy(response)

    incomplete_endings = {
        "the", "a", "an", "of", "to",
        "with", "and", "or", "by",
        "for", "from", "into", "in",
        "using", "that", "which",
        "because", "such", "as",
        "is", "are", "was", "were",
        "can", "could", "will",
        "would", "should"
    }

    for index, label in enumerate(stages):

        key = f"stage_{index + 1}"

        value = result.get(key)

        if not isinstance(value, str):
            continue

        sentence = " ".join(value.strip().split())

        sentence = re.sub(
            r"^" + re.escape(label) + r"\s*:\s*",
            label + " ",
            sentence,
            flags=re.I
        )

        if not sentence.casefold().startswith(
            label.casefold() + " "
        ):
            result[key] = sentence
            continue

        if sentence.endswith("."):
            result[key] = sentence
            continue

        if sentence.endswith(
            (",", ";", ":", "-", "?", "!")
        ):
            result[key] = sentence
            continue

        if re.search(r"[\{\}\[\]]", sentence):
            result[key] = sentence
            continue

        words = sentence.split()

        if not 10 <= len(words) <= 22:
            result[key] = sentence
            continue

        last_word = words[-1].casefold()

        if last_word in incomplete_endings:
            result[key] = sentence
            continue

        from .narration_visual_compiler import (
            load_linguistic_model
        )

        nlp = load_linguistic_model()

        doc = nlp(sentence)

        has_verb = any(
            token.pos_ in {"VERB", "AUX"}
            for token in doc
        )

        if has_verb and last_word.isalpha():
            sentence += "."

        result[key] = sentence

    return result
