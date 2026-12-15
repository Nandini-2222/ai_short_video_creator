
from importlib import import_module

from stem_engine.automatic_visual_selector import (
    select_visual
)


RENDERERS = {

    "reusable_diagram": (
        "animation_engine.reusable_diagrams",
        "render_reusable_diagram"
    ),

    "computed_engineering": (
        "animation_engine.computed_engineering_visuals",
        "render_computed_engineering"
    ),

    "generalized_scientific": (
        "animation_engine.generalized_production",
        "render_production_model"
    ),

    "mechanism": (
        "animation_engine.mechanism_renderer",
        "render_compiled_mechanism"
    ),

    "transformation": (
        "animation_engine.transformation_renderer",
        "render_compiled_transformation"
    ),

    "visual_objects": (
        "animation_engine.object_scene_renderer",
        "render_object_scene"
    ),

    "connected_system": (
        "animation_engine.connected_system_renderer",
        "render_connected_system"
    ),

    "relationship": (
        "animation_engine.relationship_visual_renderer",
        "render_relationship_visual"
    ),

}


def render_selected_visual(scene):

    package = scene.package
    data = scene.scene_data

    selection = select_visual(package, data)

    engine = selection.get("engine")
    kind = selection.get("kind")

    print(
        "[UNIFIED VISUAL SELECTION]",
        scene.scene_number,
        engine,
        kind,
        flush=True
    )

    if engine == "structured_dynamic":

        if kind == "timeline":

            module = (
                "animation_engine.dynamic_timeline_renderer"
            )

            function = "render_dynamic_timeline"

        else:

            module = (
                "animation_engine.structured_dynamic_renderer"
            )

            function = "render_structured_dynamic"

    elif engine in RENDERERS:

        module, function = RENDERERS[engine]

    else:

        return False

    renderer = getattr(
        import_module(module),
        function
    )

    start = float(scene.renderer.time)

    rendered = renderer(scene)

    elapsed = float(
        scene.renderer.time
    ) - start

    if rendered:

        if elapsed <= 0:

            raise RuntimeError(
                "Selected renderer produced no animation."
            )

        print(
            "[UNIFIED VISUAL EXECUTED]",
            scene.scene_number,
            engine,
            kind,
            flush=True
        )

        return True

    if elapsed > 0:

        raise RuntimeError(
            "Renderer partially executed before declining."
        )

    print(
        "[UNIFIED VISUAL DECLINED]",
        scene.scene_number,
        engine,
        flush=True
    )

    return False



# SCIENTIFIC_RECOVERY_EXECUTION_A13

def scientific_recovery_candidate(package, data):

    import re

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    from stem_engine.unified_concept_normalizer import (
        normalize_concept
    )

    from animation_engine.scientific_router import (
        select_scientific_route
    )

    from animation_engine.animation_router import (
        select_animation_route
    )

    if scientific_protected(data):
        return None

    if package.get("requested_dimension") == "3d":
        return None

    if data.get("action_narration_ready"):
        return None

    if len(data.get("narration_segments") or []) > 1:
        return None

    if data.get("role") in (
        "intro", "introduction", "summary", "recap"
    ):
        return None

    duration = float(
        data.get("duration_seconds") or 0
    )

    if duration < 6:
        return None

    narration = data.get("narration", "")

    # Do not substitute an illustrative simulation
    # for a specific numerical or conditional example.

    if re.search(
        r"\d|\b(?:if|unless|not|never|twice|half)\b",
        narration,
        re.I
    ):
        return None

    topic = normalize_concept(
        package["topic"]
    )

    route = select_scientific_route(
        topic,
        scene_role=data.get("role", ""),
        scene_title=data.get("scene_title", ""),
        level=package.get("level", "beginner"),
        dimension="2d"
    )

    if not route.get("scientific_animation"):
        return None

    specialized = select_animation_route(topic)

    if specialized.get("route_type") != "specialized":
        return None

    if (
        specialized.get("engine") != route.get("engine")
        or specialized.get("model") != route.get("model")
    ):
        return None

    # Require a connection between the scene narration
    # and the selected scientific concept.

    from animation_engine.animation_router import (
        ANIMATION_ROUTES
    )

    aliases = ANIMATION_ROUTES[
        specialized["engine"]
    ]["models"][specialized["model"]]

    normalized_narration = re.sub(
        r"[\W_]+", " ", narration.casefold()
    )

    if not any(
        re.search(
            r"\b" + re.escape(
                normalize_concept(alias)
            ) + r"\b",
            normalized_narration
        )
        for alias in aliases
    ):
        return None

    return {
        "topic": topic,
        "engine": specialized["engine"],
        "model": specialized["model"],
        "duration": duration
    }


_previous_a13_executor = render_selected_visual


def render_selected_visual(scene):

    selection = select_visual(
        scene.package,
        scene.scene_data
    )

    if selection.get("engine") in (
        "fallback", "relationship"
    ):

        candidate = scientific_recovery_candidate(
            scene.package,
            scene.scene_data
        )

        if candidate:

            from manim import Text, DOWN
            from animation_engine.animation_router import (
                render_specialized_topic
            )

            note = Text(
                "Illustrative scientific model",
                font_size=15
            ).to_edge(DOWN, buff=0.15)

            scene.add(note)

            start = float(scene.renderer.time)

            report = render_specialized_topic(
                scene,
                candidate["topic"],
                playback_duration=max(
                    5.5,
                    candidate["duration"] - 0.5
                )
            )

            if (
                report.get("status")
                != "specialized_render_completed"
            ):
                raise RuntimeError(
                    "Scientific recovery failed."
                )

            if float(scene.renderer.time) <= start:
                raise RuntimeError(
                    "Scientific recovery produced no animation."
                )

            print(
                "[SCIENTIFIC RECOVERY EXECUTED]",
                scene.scene_number,
                candidate["engine"],
                candidate["model"],
                flush=True
            )

            return True

    return _previous_a13_executor(scene)



# SEMANTIC_SCIENTIFIC_RECOVERY_A13

_previous_scientific_candidate = (
    scientific_recovery_candidate
)


def scientific_recovery_candidate(package, data):

    import re

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    from stem_engine.unified_concept_normalizer import (
        normalize_concept
    )

    from animation_engine.scientific_router import (
        select_scientific_route
    )

    from animation_engine.animation_router import (
        select_animation_route
    )

    original = _previous_scientific_candidate(
        package, data
    )

    if original:
        return original

    if scientific_protected(data):
        return None

    if package.get("requested_dimension") == "3d":
        return None

    if data.get("action_narration_ready"):
        return None

    if len(data.get("narration_segments") or []) > 1:
        return None

    if data.get("role") not in (
        "mechanism",
        "visual_demonstration",
        "worked_example"
    ):
        return None

    duration = float(
        data.get("duration_seconds") or 0
    )

    if duration < 8:
        return None

    original_topic = package["topic"]

    topic = normalize_concept(original_topic)

    route = select_scientific_route(
        original_topic,
        scene_role=data.get("role"),
        scene_title=data.get("scene_title", ""),
        level=package.get("level", "beginner"),
        dimension="2d"
    )

    if not route.get("scientific_animation"):
        return None

    specialized = select_animation_route(topic)

    if specialized.get("route_type") != "specialized":
        return None

    if (
        specialized.get("engine") != route.get("engine")
        or specialized.get("model") != route.get("model")
    ):
        return None

    narration = data.get(
        "narration", ""
    ).casefold()

    # Preserve original narration.
    # Only normalize a temporary validation copy.

    validation_text = narration

    # Explicit exclusion of external influences is
    # compatible with an ideal physical simulation.

    if specialized.get("engine") == "physics":

        validation_text = re.sub(
            r"\bnot to objects influenced by "
            r"air resistance or thrust\b",
            "",
            validation_text
        )

        validation_text = re.sub(
            r"\bwithout air resistance\b",
            "",
            validation_text
        )

        validation_text = re.sub(
            r"\bneglecting air resistance\b",
            "",
            validation_text
        )

        validation_text = re.sub(
            r"\bignoring air resistance\b",
            "",
            validation_text
        )

    # Retain conservative protection for other
    # numerical and conditional claims.

    if re.search(
        r"\d|\b(?:if|unless|not|never|twice|half)\b",
        validation_text
    ):
        return None

    if re.search(
        r"\b(?:air resistance|thrust|drag|mars|moon)\b",
        validation_text
    ):
        return None

    normalized_narration = re.sub(
        r"[\W_]+", " ", narration
    )

    if not re.search(
        r"\b" + re.escape(topic) + r"\b",
        normalized_narration
    ):
        return None

    return {
        "topic": topic,
        "engine": specialized["engine"],
        "model": specialized["model"],
        "duration": duration,
        "recovery_reason":
            "compatible_illustrative_scientific_model"
    }

