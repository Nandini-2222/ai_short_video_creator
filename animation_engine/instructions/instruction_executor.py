"""
Animation Instruction Execution Engine.

Automatically selects and executes reusable
animation components using validated instructions.
"""

from .instruction_validator import (
    InstructionValidator,
)


# =============================================
# 1. Animation Instruction Executor
# =============================================

class InstructionExecutor:

    def __init__(self):

        self.validator = InstructionValidator()

        self.component_registry = (
            self.validator.component_registry
        )

    # =========================================
    # 2. Prepare a validated instruction
    # =========================================

    def prepare_instruction(self, instruction):

        validation_result = (
            self.validator.validate(instruction)
        )

        if not validation_result["valid"]:

            error_messages = [

                error["message"]

                for error in validation_result["errors"]

            ]

            raise ValueError(

                "Instruction validation failed: "
                + "; ".join(error_messages)

            )

        normalized_instruction = (
            validation_result["instruction"]
        )

        return normalized_instruction

    # =========================================
    # 3. Automatically select component
    # =========================================

    def select_component(self, component_type):

        component_class = (
            self.component_registry.get(
                component_type
            )
        )

        if component_class is None:

            raise ValueError(

                f"No component available for: "
                f"{component_type}"

            )

        return component_class

    # =========================================
    # 4. Create component instance
    # =========================================

    def create_component(self, instruction):

        prepared_instruction = (
            self.prepare_instruction(instruction)
        )

        component_class = self.select_component(

            prepared_instruction["component_type"]

        )

        component = component_class(

            config=prepared_instruction["config"],

            dimension=prepared_instruction["dimension"],

        )

        return component

    # =========================================
    # 5. Preview execution without rendering
    # =========================================

    def preview_execution(self, instruction):

        prepared_instruction = (
            self.prepare_instruction(instruction)
        )

        component_class = self.select_component(

            prepared_instruction["component_type"]

        )

        component = component_class(

            config=prepared_instruction["config"],

            dimension=prepared_instruction["dimension"],

        )

        return {

            "status": "ready",

            "instruction_id": (
                prepared_instruction["instruction_id"]
            ),

            "component_type": (
                prepared_instruction["component_type"]
            ),

            "selected_component": (
                component_class.__name__
            ),

            "dimension": (
                prepared_instruction["dimension"]
            ),

            "component_metadata": (
                component.get_metadata()
            ),

        }

    # =========================================
    # 6. Execute a single animation instruction
    # =========================================

    def execute(self, scene, instruction):

        prepared_instruction = (
            self.prepare_instruction(instruction)
        )

        component_class = self.select_component(

            prepared_instruction["component_type"]

        )

        component = component_class(

            config=prepared_instruction["config"],

            dimension=prepared_instruction["dimension"],

        )

        render_result = component.render(scene)

        return {

            "status": "success",

            "instruction_id": (
                prepared_instruction["instruction_id"]
            ),

            "component_type": (
                prepared_instruction["component_type"]
            ),

            "selected_component": (
                component_class.__name__
            ),

            "dimension": (
                prepared_instruction["dimension"]
            ),

            "component_metadata": (
                component.get_metadata()
            ),

            "render_result": render_result,

        }

    # =========================================
    # 7. Execute multiple instructions
    # =========================================

    def execute_batch(
        self,
        scene,
        instructions,
        clear_between=False,
    ):

        if not isinstance(clear_between, bool):

            raise TypeError(
                "clear_between must be True or False."
            )

        batch_validation = (
            self.validator.validate_batch(
                instructions
            )
        )

        if not batch_validation["valid"]:

            errors = []

            for index, result in enumerate(
                batch_validation["results"]
            ):

                if not result["valid"]:

                    for error in result["errors"]:

                        errors.append(

                            f"Instruction {index + 1}: "
                            f"{error['message']}"

                        )

            raise ValueError(

                "Batch validation failed: "
                + "; ".join(errors)

            )

        results = []

        total = len(instructions)

        for index, instruction in enumerate(
            instructions
        ):

            result = self.execute(

                scene,

                instruction,

            )

            results.append(result)

            if clear_between and index < total - 1:

                scene.clear()

        return {

            "status": "success",

            "total_instructions": total,

            "executed_count": len(results),

            "results": results,

        }

    # =========================================
    # 8. Return available components
    # =========================================

    def get_available_components(self):

        return (
            self.validator.get_supported_components()
        )


# =============================================
# 9. Execution helper function
# =============================================

def execute_instruction(scene, instruction):

    executor = InstructionExecutor()

    return executor.execute(
        scene,
        instruction,
    )