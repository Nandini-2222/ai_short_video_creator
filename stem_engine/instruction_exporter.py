
"""
Educational Animation Instruction Exporter.

Generates validated educational instructions
and saves them as reusable JSON files.

Rendering does not require another AI request.
"""

import json
import re

from pathlib import Path

from .educational_content_generator import (
    generate_structured_animation_instruction,
)

from animation_engine.instructions.instruction_validator import (
    validate_instruction,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INSTRUCTION_DIR = (
    PROJECT_ROOT
    / "outputs"
    / "educational_instructions"
)


def create_safe_filename(topic):

    filename = re.sub(
        r"[^a-zA-Z0-9]+",
        "_",
        topic.lower(),
    ).strip("_")

    return filename[:100] or "educational_topic"


def export_animation_instruction(
    topic,
    level="beginner",
    dimension="2d",
):

    result = generate_structured_animation_instruction(
        topic=topic,
        level=level,
        dimension=dimension,
    )

    if result["status"] != "success":

        return {
            "status": result["status"],
            "topic": topic,
            "instruction_path": None,
            "details": result,
        }

    instruction = result["instruction"]

    validation = validate_instruction(
        instruction
    )

    if not validation["valid"]:

        return {
            "status": "validation_failed",
            "topic": topic,
            "instruction_path": None,
            "errors": validation["errors"],
        }

    INSTRUCTION_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    filename = create_safe_filename(
        topic
    )

    output_path = (
        INSTRUCTION_DIR
        / f"{filename}.json"
    )

    package = {

        "topic": topic,

        "level": level,

        "dimension": dimension,

        "component_type": instruction[
            "component_type"
        ],

        "instruction": instruction,

        "generation_mode": (
            "structured_ai_assisted"
        ),

        "factual_accuracy_verified": False,

    }

    try:

        serialized = json.dumps(
            package,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        )

        output_path.write_text(
            serialized,
            encoding="utf-8",
        )

    except (OSError, TypeError, ValueError) as error:

        return {
            "status": "export_failed",
            "topic": topic,
            "instruction_path": None,
            "message": str(error),
        }

    return {

        "status": "success",

        "topic": topic,

        "component_type": instruction[
            "component_type"
        ],

        "instruction_path": str(
            output_path.resolve()
        ),

        "generation_mode": (
            "structured_ai_assisted"
        ),

        "metadata": instruction[
            "metadata"
        ],

    }


def load_animation_instruction(file_path):

    path = Path(file_path)

    if not path.is_file():

        raise FileNotFoundError(
            f"Instruction file not found: {path}"
        )

    if path.stat().st_size > 2_000_000:

        raise ValueError(
            "Instruction file is too large."
        )

    package = json.loads(
        path.read_text(
            encoding="utf-8"
        )
    )

    if not isinstance(package, dict):

        raise ValueError(
            "Invalid instruction package."
        )

    if "instruction" not in package:

        raise ValueError(
            "Animation instruction is missing."
        )

    validation = validate_instruction(
        package["instruction"]
    )

    if not validation["valid"]:

        raise ValueError(
            f"Invalid animation instruction: "
            f"{validation['errors']}"
        )

    return package
