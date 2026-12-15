"""
Base Animation Component.

Provides a common foundation for reusable educational
animation components across multiple subjects.
"""

from abc import ABC, abstractmethod
from copy import deepcopy
import math


class BaseAnimationComponent(ABC):

    component_type = "base"

    supported_dimensions = ("2d",)

    def __init__(
        self,
        config=None,
        dimension="2d",
    ):

        if config is None:
            config = {}

        if not isinstance(config, dict):
            raise TypeError(
                "Component configuration must be a dictionary."
            )

        if not isinstance(dimension, str):
            raise TypeError(
                "Animation dimension must be a string."
            )

        self.config = deepcopy(config)

        self.dimension = dimension.strip().lower()

        self.validate_dimension()

        self.validate_config()

    # -----------------------------------------
    # 1. Validate animation dimension
    # -----------------------------------------

    def validate_dimension(self):

        if self.dimension not in self.supported_dimensions:

            raise ValueError(
                f"{self.component_type} component does not "
                f"support {self.dimension} animation. "
                f"Supported dimensions: "
                f"{self.supported_dimensions}"
            )

        return True

    # -----------------------------------------
    # 2. Validate required configuration fields
    # -----------------------------------------

    def require_fields(self, *fields):

        missing_fields = [
            field
            for field in fields
            if field not in self.config
        ]

        if missing_fields:

            raise ValueError(
                "Missing required configuration fields: "
                + ", ".join(missing_fields)
            )

        return True

    # -----------------------------------------
    # 3. Validate numeric values
    # -----------------------------------------

    @staticmethod
    def validate_number(
        name,
        value,
        minimum=None,
        maximum=None,
    ):

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
        ):

            raise TypeError(
                f"{name} must be a number."
            )

        if not math.isfinite(value):

            raise ValueError(
                f"{name} must be a finite number."
            )

        if minimum is not None and value < minimum:

            raise ValueError(
                f"{name} must be at least {minimum}."
            )

        if maximum is not None and value > maximum:

            raise ValueError(
                f"{name} must not exceed {maximum}."
            )

        return value

    # -----------------------------------------
    # 4. Validate animation duration
    # -----------------------------------------

    def get_duration(self):

        duration = self.config.get(
            "duration",
            5.0,
        )

        return self.validate_number(
            "duration",
            duration,
            minimum=0.1,
        )

    # -----------------------------------------
    # 5. Return component information
    # -----------------------------------------

    def get_metadata(self):

        return {
            "component_type": self.component_type,
            "dimension": self.dimension,
            "duration": self.get_duration(),
            "supported_dimensions": list(
                self.supported_dimensions
            ),
            "configuration": deepcopy(self.config),
        }

    # -----------------------------------------
    # 6. Validate component-specific settings
    # -----------------------------------------

    @abstractmethod
    def validate_config(self):

        """
        Each child component must implement
        its own configuration validation.
        """

        pass

    # -----------------------------------------
    # 7. Render animation
    # -----------------------------------------

    @abstractmethod
    def render(self, scene):

        """
        Each child component must implement
        its own animation rendering logic.

        The scene parameter represents
        the Manim scene being rendered.
        """

        pass