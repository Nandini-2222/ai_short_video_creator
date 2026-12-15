
"""
Automatic Specialized Educational Animation Scene.

Accepts natural-language topics and automatically
selects and executes the appropriate renderer.
"""

import os
import json
import math

from manim import Scene, config

from animation_engine.animation_router import (
    select_animation_route,
    render_specialized_topic,
)


# ==========================================
# Rendering configuration
# ==========================================

config.pixel_width = 720
config.pixel_height = 1280

config.frame_width = 4.5
config.frame_height = 8

config.frame_rate = 30

config.background_color = "#101827"


# ==========================================
# Input validation
# ==========================================

def get_rendering_input():

    topic = os.environ.get(
        "EDUCATIONAL_TOPIC",
        "",
    ).strip()

    if not topic:

        raise ValueError(
            "EDUCATIONAL_TOPIC is required."
        )

    duration_text = os.environ.get(
        "EDUCATIONAL_DURATION",
        "12",
    )

    try:

        duration = float(duration_text)

    except ValueError:

        raise ValueError(
            "Invalid educational duration."
        )

    if (
        not math.isfinite(duration)
        or not 8 <= duration <= 120
    ):

        raise ValueError(
            "Duration must be between "
            "8 and 120 seconds."
        )

    return topic, duration


# ==========================================
# Automatic rendering scene
# ==========================================

class SpecializedTopicScene(Scene):

    def construct(self):

        topic, duration = (
            get_rendering_input()
        )

        print("\n" + "=" * 60)

        print(
            "AUTOMATIC EDUCATIONAL ANIMATION"
        )

        print("=" * 60)

        print("Topic:", topic)

        print(
            "Requested duration:",
            duration,
        )

        route = select_animation_route(
            topic
        )

        print(
            "Route type:",
            route["route_type"],
        )

        print(
            "Selected engine:",
            route["engine"],
        )

        print(
            "Selected model:",
            route["model"],
        )

        # Generalized topics must be handled
        # by the existing educational pipeline.

        if route["route_type"] != "specialized":

            raise ValueError(

                "This topic requires the existing "
                "generalized educational pipeline. "

                f"Reason: {route['reason']}"

            )

        report = render_specialized_topic(

            scene=self,

            topic=topic,

            playback_duration=duration,

        )

        if report["status"] != (
            "specialized_render_completed"
        ):

            raise RuntimeError(
                "Automatic rendering failed."
            )

        print("\n" + "=" * 60)

        print(
            "AUTOMATIC RENDERING REPORT"
        )

        print("=" * 60)

        print(

            json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
            )

        )

        print(
            "\nFINAL STATUS:",
            report["status"],
        )
