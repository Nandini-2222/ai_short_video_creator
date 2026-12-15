
import os
from manim import Scene
from animation_engine.generalized_scientific_visuals import (
    render_generalized_model
)

class GeneralizedModelDemo(Scene):
    def construct(self):
        topic = os.environ["STEM_DEMO_TOPIC"]

        if not render_generalized_model(self, topic):
            raise ValueError("Unsupported topic: " + topic)
