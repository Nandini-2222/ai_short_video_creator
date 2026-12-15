"""
Animation Instruction Validation Engine.

Validates structured animation instructions
before they are passed to the rendering engine.
"""

from animation_engine.components.process_component import ProcessComponent

from .instruction_schema import (
    AnimationInstruction,
    SUPPORTED_COMPONENT_TYPES,
    PLANNED_COMPONENT_TYPES,
)

from animation_engine.components.motion_component import (
    MotionComponent,
)

from animation_engine.components.graph_component import (
    GraphComponent,
)

from animation_engine.components.process_component import (
    ProcessComponent,
)

from animation_engine.components.network_component import (
    NetworkComponent,
)

# =============================================
# 1. Component registry
# =============================================

COMPONENT_REGISTRY = {

    "motion": MotionComponent,

    "graph": GraphComponent,

    "process": ProcessComponent,

    "network": NetworkComponent,

}


# =============================================
# 2. Animation Instruction Validator
# =============================================

class InstructionValidator:

    def __init__(self):

        self.component_registry = (
            COMPONENT_REGISTRY.copy()
        )

    # =========================================
    # 3. Normalize instruction input
    # =========================================

    def normalize_instruction(self, instruction):

        if isinstance(
            instruction,
            AnimationInstruction,
        ):

            return AnimationInstruction.from_dict(
                instruction.to_dict()
            )

        if isinstance(instruction, dict):

            return AnimationInstruction.from_dict(
                instruction
            )

        if isinstance(instruction, str):

            return AnimationInstruction.from_json(
                instruction
            )

        raise TypeError(
            "Instruction must be an "
            "AnimationInstruction, dictionary "
            "or JSON string."
        )

    # =========================================
    # 4. Validate component availability
    # =========================================

    def validate_component_type(
        self,
        component_type,
    ):

        if component_type in self.component_registry:

            return True

        if component_type in PLANNED_COMPONENT_TYPES:

            raise NotImplementedError(
                f"The '{component_type}' component "
                "is planned but not implemented yet."
            )

        raise ValueError(
            f"Unknown animation component: "
            f"{component_type}"
        )

    # =========================================
    # 5. Validate animation dimension
    # =========================================

    def validate_dimension(
        self,
        component_type,
        dimension,
    ):

        component_class = (
            self.component_registry[component_type]
        )

        supported_dimensions = (
            component_class.supported_dimensions
        )

        if dimension not in supported_dimensions:

            raise ValueError(
                f"The '{component_type}' component "
                f"does not support {dimension} animation. "
                f"Supported dimensions: "
                f"{supported_dimensions}"
            )

        return True

    # =========================================
    # 6. Validate component configuration
    # =========================================

    def validate_configuration(
        self,
        instruction,
    ):

        component_class = (
            self.component_registry[
                instruction.component_type
            ]
        )

        component = component_class(

            config=instruction.config,

            dimension=instruction.dimension,

        )

        return component

    # =========================================
    # 7. Validate complete instruction
    # =========================================

    def validate(self, instruction):

        normalized = None

        validation_stage = "schema"

        try:

            # Validate instruction structure

            normalized = (
                self.normalize_instruction(
                    instruction
                )
            )

            # Check JSON compatibility

            normalized.to_json()

            # Validate component availability

            validation_stage = "component_type"

            self.validate_component_type(
                normalized.component_type
            )

            # Validate animation dimension

            validation_stage = "dimension"

            self.validate_dimension(

                normalized.component_type,

                normalized.dimension,

            )

            # Validate component configuration

            validation_stage = "configuration"

            component = (
                self.validate_configuration(
                    normalized
                )
            )

            # Return successful validation

            return {

                "status": "valid",

                "valid": True,

                "instruction_id": (
                    normalized.instruction_id
                ),

                "component_type": (
                    normalized.component_type
                ),

                "dimension": normalized.dimension,

                "instruction": normalized.to_dict(),

                "component_metadata": (
                    component.get_metadata()
                ),

                "errors": [],

            }

        except (
            TypeError,
            ValueError,
            NotImplementedError,
            OverflowError,
        ) as error:

            return {

                "status": "invalid",

                "valid": False,

                "instruction_id": (
                    normalized.instruction_id
                    if normalized is not None
                    else None
                ),

                "component_type": (
                    normalized.component_type
                    if normalized is not None
                    else None
                ),

                "validation_stage": validation_stage,

                "errors": [

                    {

                        "error_type": (
                            type(error).__name__
                        ),

                        "message": str(error),

                    }

                ],

            }

    # =========================================
    # 8. Validate multiple instructions
    # =========================================

    def validate_batch(self, instructions):

        if not isinstance(
            instructions,
            (list, tuple),
        ):

            raise TypeError(
                "Instructions must be a list "
                "or tuple."
            )

        if not instructions:

            raise ValueError(
                "At least one instruction "
                "is required."
            )

        results = []

        for instruction in instructions:

            result = self.validate(instruction)

            results.append(result)

        valid_count = sum(

            result["valid"]

            for result in results

        )

        invalid_count = (
            len(results) - valid_count
        )

        return {

            "status": (
                "valid"
                if invalid_count == 0
                else "invalid"
            ),

            "valid": invalid_count == 0,

            "total_instructions": len(results),

            "valid_count": valid_count,

            "invalid_count": invalid_count,

            "results": results,

        }

    # =========================================
    # 9. Get supported components
    # =========================================

    def get_supported_components(self):

        return {

            name: {

                "supported_dimensions": list(
                    component.supported_dimensions
                )

            }

            for name, component
            in self.component_registry.items()

        }


# =============================================
# 10. Validation helper function
# =============================================

def validate_instruction(instruction):

    validator = InstructionValidator()

    return validator.validate(instruction)