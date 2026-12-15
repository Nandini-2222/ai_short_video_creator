"""
Standard Animation Instruction Schema.

Defines a common instruction format for reusable
educational animation components.
"""

import json
from copy import deepcopy
from dataclasses import dataclass, field


# =============================================
# 1. Schema configuration
# =============================================

SCHEMA_VERSION = "1.0"

SUPPORTED_DIMENSIONS = (
    "2d",
    "3d",
)

SUPPORTED_COMPONENT_TYPES = (
    "motion",
    "graph",
    "process",
    "network",
)

PLANNED_COMPONENT_TYPES = (
    "circuit",
    "structure",
    "timeline",
    "geometry",
    "map",
    "mechanical",
    "molecular",
    "text",
)


# =============================================
# 2. Standard animation instruction
# =============================================

@dataclass
class AnimationInstruction:

    component_type: str

    config: dict

    dimension: str = "2d"

    instruction_id: str = "instruction_001"

    description: str = ""

    metadata: dict = field(
        default_factory=dict
    )

    schema_version: str = SCHEMA_VERSION

    # =========================================
    # 3. Basic schema validation
    # =========================================

    def __post_init__(self):

        if not isinstance(
            self.component_type, str
        ):

            raise TypeError(
                "component_type must be a string."
            )

        self.component_type = (
            self.component_type.strip().lower()
        )

        if not self.component_type:

            raise ValueError(
                "component_type cannot be empty."
            )

        if not isinstance(self.dimension, str):

            raise TypeError(
                "dimension must be a string."
            )

        self.dimension = (
            self.dimension.strip().lower()
        )

        if self.dimension not in SUPPORTED_DIMENSIONS:

            raise ValueError(
                f"Unsupported dimension: "
                f"{self.dimension}"
            )

        if not isinstance(self.config, dict):

            raise TypeError(
                "config must be a dictionary."
            )

        if not isinstance(self.metadata, dict):

            raise TypeError(
                "metadata must be a dictionary."
            )

        if not isinstance(
            self.instruction_id, str
        ):

            raise TypeError(
                "instruction_id must be a string."
            )

        if not self.instruction_id.strip():

            raise ValueError(
                "instruction_id cannot be empty."
            )

        if not isinstance(self.description, str):

            raise TypeError(
                "description must be a string."
            )

        if self.schema_version != SCHEMA_VERSION:

            raise ValueError(
                f"Unsupported schema version: "
                f"{self.schema_version}"
            )

        self.config = deepcopy(self.config)

        self.metadata = deepcopy(self.metadata)

    # =========================================
    # 4. Check component availability
    # =========================================

    def is_supported(self):

        return (
            self.component_type
            in SUPPORTED_COMPONENT_TYPES
        )

    def is_planned(self):

        return (
            self.component_type
            in PLANNED_COMPONENT_TYPES
        )

    # =========================================
    # 5. Convert instruction to dictionary
    # =========================================

    def to_dict(self):

        return {

            "schema_version": self.schema_version,

            "instruction_id": self.instruction_id,

            "component_type": self.component_type,

            "dimension": self.dimension,

            "description": self.description,

            "config": deepcopy(self.config),

            "metadata": deepcopy(self.metadata),

        }

    # =========================================
    # 6. Convert instruction to JSON
    # =========================================

    def to_json(self, indent=4):

        return json.dumps(
            self.to_dict(),
            indent=indent,
            ensure_ascii=False,
            allow_nan=False,
        )

    # =========================================
    # 7. Create instruction from dictionary
    # =========================================

    @classmethod
    def from_dict(cls, data):

        if not isinstance(data, dict):

            raise TypeError(
                "Instruction data must be "
                "a dictionary."
            )

        required_fields = (
            "component_type",
            "config",
        )

        missing_fields = [

            name
            for name in required_fields
            if name not in data

        ]

        if missing_fields:

            raise ValueError(
                "Missing instruction fields: "
                + ", ".join(missing_fields)
            )

        allowed_fields = {

            "schema_version",
            "instruction_id",
            "component_type",
            "dimension",
            "description",
            "config",
            "metadata",

        }

        unknown_fields = (
            set(data) - allowed_fields
        )

        if unknown_fields:

            raise ValueError(
                "Unknown instruction fields: "
                + ", ".join(
                    sorted(map(str, unknown_fields))
                )
            )

        return cls(

            component_type=data["component_type"],

            config=data["config"],

            dimension=data.get(
                "dimension", "2d"
            ),

            instruction_id=data.get(
                "instruction_id",
                "instruction_001",
            ),

            description=data.get(
                "description", ""
            ),

            metadata=data.get(
                "metadata", {}
            ),

            schema_version=data.get(
                "schema_version",
                SCHEMA_VERSION,
            ),

        )

    # =========================================
    # 8. Create instruction from JSON
    # =========================================

    @classmethod
    def from_json(cls, json_data):

        if not isinstance(json_data, str):

            raise TypeError(
                "JSON input must be a string."
            )

        data = json.loads(json_data)

        return cls.from_dict(data)


# =============================================
# 9. Instruction creation helper
# =============================================

def create_instruction(
    component_type,
    config,
    dimension="2d",
    instruction_id="instruction_001",
    description="",
    metadata=None,
):

    if metadata is None:

        metadata = {}

    return AnimationInstruction(

        component_type=component_type,

        config=config,

        dimension=dimension,

        instruction_id=instruction_id,

        description=description,

        metadata=metadata,

    )