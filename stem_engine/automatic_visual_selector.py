
from copy import deepcopy


def select_visual(package, scene):

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    from animation_engine.reusable_diagrams import (
        diagram_kind
    )

    from animation_engine.computed_engineering_visuals import (
        supports
    )

    from animation_engine.generalized_production import (
        eligible
    )

    from stem_engine.dynamic_visual_planner import (
        plan_dynamic_visual
    )

    from stem_engine.generalized_visual_compiler import (
        compile_scene
    )

    from stem_engine.mechanism_visual_compiler import (
        compile_mechanism_scene
    )

    def result(engine, kind, dynamic=True):

        return {
            "engine": engine,
            "kind": kind,
            "dynamic_candidate": dynamic,
            "render_verified": False,
            "additional_ai_calls": 0
        }

    route = scene.get("scientific_route") or {}

    if (
        scientific_protected(scene)
        or route.get("selected_dimension") == "3d"
        or package.get("requested_dimension") == "3d"
    ):
        return result(
            "existing_scientific",
            "protected_route"
        )

    duration = float(
        scene.get("duration_seconds")
        or scene.get("target_duration")
        or scene.get("target_duration_seconds")
        or 0
    )

    if len(scene.get("narration_segments") or []) > 1:

        return result(
            "existing_segment_renderer",
            "segmented_narration"
        )

    mechanism = compile_mechanism_scene(
        scene, package
    )

    if mechanism and duration >= 6:

        return result(
            "mechanism",
            mechanism.get("kind")
        )

    diagram = diagram_kind(package, scene)

    if diagram and duration >= 8:

        return result(
            "reusable_diagram",
            diagram
        )

    if supports(package, scene):

        return result(
            "computed_engineering",
            "computed_example"
        )

    model = eligible(
        package, scene, duration
    )

    if model:

        return result(
            "generalized_scientific",
            model
        )

    dynamic = plan_dynamic_visual(
        scene, package
    )

    if dynamic and duration >= 6:

        return result(
            "structured_dynamic",
            dynamic.get("kind")
        )

    transformation = compile_scene(
        scene, package
    )

    if transformation and duration >= 6:

        return result(
            "transformation",
            transformation.get("kind")
        )

    instruction = (
        scene.get("animation_instruction") or {}
    )

    config = instruction.get("config") or {}

    if config.get("component_instruction"):

        return result(
            "existing_component",
            scene.get("component_type")
            or scene.get("visual_strategy")
        )

    return result(
        "fallback",
        "text_or_element_highlighting",
        False
    )


def select_package_visuals(package):

    original = deepcopy(package)

    selections = []

    for scene in package.get("scenes", []):

        selection = select_visual(package, scene)

        selection["scene_number"] = scene.get(
            "scene_number"
        )

        selection["title"] = scene.get(
            "scene_title"
        )

        selections.append(selection)

    if package != original:

        raise RuntimeError(
            "Visual selection modified source content."
        )

    return {
        "topic": package.get("topic"),
        "scenes": selections,
        "total_scenes": len(selections),
        "dynamic_candidates": sum(
            item["dynamic_candidate"]
            for item in selections
        ),
        "additional_ai_calls": 0,
        "render_verified": False
    }


# VISUAL_SELECTION_NORMALIZATION_V2

_previous_select_visual = select_visual


def select_visual(package, scene):

    result = _previous_select_visual(
        package, scene
    )

    kind = result.get("kind")

    if isinstance(kind, dict):

        result["model_metadata"] = kind

        result["kind"] = (
            kind.get("model")
            or kind.get("kind")
            or kind.get("primitive")
        )

    result["scene_role"] = scene.get("role")

    result["visual_priority"] = (
        "optional"
        if scene.get("role") in (
            "introduction",
            "intro",
            "summary",
            "recap"
        )
        else "preferred"
    )

    result["needs_visual_improvement"] = (
        result["visual_priority"] == "preferred"
        and not result["dynamic_candidate"]
    )

    return result


_previous_select_package = select_package_visuals


def select_package_visuals(package):

    report = _previous_select_package(package)

    important = [
        item for item in report["scenes"]
        if item["visual_priority"] == "preferred"
    ]

    supported = [
        item for item in important
        if item["dynamic_candidate"]
    ]

    report["important_scenes"] = len(important)

    report["important_dynamic_candidates"] = (
        len(supported)
    )

    report["important_scene_coverage"] = (
        round(len(supported) / len(important) * 100, 2)
        if important else None
    )

    report["visual_improvement_scenes"] = [
        item["scene_number"]
        for item in important
        if item["needs_visual_improvement"]
    ]

    return report




# UNIFIED_VISUAL_SELECTION_A13

_previous_a13_visual_selector = select_visual


def select_visual(package, scene):

    result = _previous_a13_visual_selector(
        package, scene
    )

    engine = result["engine"]

    result["diagram_candidate"] = (
        engine in {
            "reusable_diagram",
            "generalized_scientific",
            "mechanism",
            "structured_dynamic",
            "transformation"
        }
    )

    result["visual_quality_verified"] = False

    result["selection_version"] = "unified_a13"

    if engine != "fallback":
        return result

    duration = float(
        scene.get("duration_seconds")
        or scene.get("target_duration")
        or scene.get("target_duration_seconds")
        or 0
    )

    from stem_engine.visual_object_selector import (
        select_visual_objects
    )

    from stem_engine.connected_system_compiler import (
        compile_connected_system
    )

    from stem_engine.relationship_visual_compiler import (
        compile_relationships
    )

    selected = None

    if duration >= 7:

        objects = select_visual_objects(
            package, scene
        )

        if objects and objects.get("actions"):

            selected = (
                "visual_objects",
                "object_animation",
                objects,
                True
            )

    if selected is None and duration >= 8:

        connected = compile_connected_system(
            package, scene
        )

        if connected:

            selected = (
                "connected_system",
                connected.get("model"),
                connected,
                True
            )

    if selected is None and duration >= 7:

        relationships = compile_relationships(
            package, scene
        )

        if relationships:

            selected = (
                "relationship",
                "relationship_diagram",
                relationships,
                False
            )

    if selected is not None:

        engine, kind, payload, diagram = selected

        result.update({
            "engine": engine,
            "kind": kind,
            "visual_payload": payload,
            "dynamic_candidate": True,
            "diagram_candidate": diagram,
            "needs_visual_improvement": (
                result["visual_priority"] == "preferred"
                and not diagram
            )
        })

    return result


_previous_a13_package_selector = select_package_visuals


def select_package_visuals(package):

    report = _previous_a13_package_selector(
        package
    )

    important = [
        item for item in report["scenes"]
        if item["visual_priority"] == "preferred"
    ]

    diagrams = [
        item for item in important
        if item.get("diagram_candidate")
    ]

    report["important_diagram_candidates"] = (
        len(diagrams)
    )

    report["important_diagram_coverage"] = (
        round(
            100 * len(diagrams) / len(important),
            2
        )
        if important else None
    )

    report["unverified_diagram_scenes"] = [
        item["scene_number"]
        for item in important
        if not item.get("diagram_candidate")
    ]

    report["actual_render_verified"] = False

    return report


# GENERALIZED_VISUAL_PRIORITY_A14

_previous_a14_selector = select_visual


def select_visual(package, scene):

    result = _previous_a14_selector(
        package, scene
    )

    engine = result.get("engine")

    protected = {
        "existing_scientific",
        "existing_segment_renderer",
        "existing_component",
        "mechanism",
        "computed_engineering",
        "reusable_diagram",
        "generalized_scientific",
        "visual_objects",
        "connected_system"
    }

    if engine in protected:

        if engine == "computed_engineering":

            result["diagram_candidate"] = True
            result["needs_visual_improvement"] = False

        return result

    if scene.get("role") in (
        "intro", "introduction",
        "summary", "recap"
    ):
        return result

    duration = float(
        scene.get("duration_seconds")
        or scene.get("target_duration")
        or scene.get("target_duration_seconds")
        or 0
    )

    from stem_engine.visual_object_selector import (
        select_visual_objects
    )

    from stem_engine.connected_system_compiler import (
        compile_connected_system
    )

    candidate = None

    if duration >= 7:

        objects = select_visual_objects(
            package, scene
        )

        if objects and objects.get("actions"):

            candidate = (
                "visual_objects",
                "object_animation",
                objects
            )

    if candidate is None and duration >= 8:

        system = compile_connected_system(
            package, scene
        )

        if system and system.get("edges"):

            candidate = (
                "connected_system",
                system.get("model"),
                system
            )

    if candidate:

        selected_engine, kind, payload = candidate

        result.update({
            "previous_engine": engine,
            "engine": selected_engine,
            "kind": kind,
            "visual_payload": payload,
            "dynamic_candidate": True,
            "diagram_candidate": True,
            "needs_visual_improvement": False,
            "selection_version": "generalized_a14",
            "render_verified": False
        })

    return result



# STRUCTURED_VISUAL_REUSE_A15

_previous_structured_a15 = select_visual


def select_visual(package, scene):

    result = _previous_structured_a15(
        package, scene
    )

    if result.get("engine") not in (
        "fallback", "relationship"
    ):
        return result

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return result

    if package.get("requested_dimension") == "3d":
        return result

    if scene.get("visual_dimension") == "3d":
        return result

    if scene.get("role") in (
        "intro", "introduction",
        "summary", "recap"
    ):
        return result

    if len(scene.get("narration_segments") or []) > 1:
        return result

    duration = float(
        scene.get("duration_seconds")
        or scene.get("target_duration")
        or scene.get("target_duration_seconds")
        or 0
    )

    if duration < 8:
        return result

    from stem_engine.connected_system_compiler import (
        compile_connected_system
    )

    from stem_engine.visual_object_selector import (
        select_visual_objects
    )

    from animation_engine.computed_engineering_visuals import (
        supports
    )

    objects = select_visual_objects(
        package, scene
    )

    system = compile_connected_system(
        package, scene
    )

    candidate = None

    if objects and objects.get("actions"):

        candidate = (
            "visual_objects",
            "object_animation",
            objects
        )

    elif system and system.get("edges"):

        candidate = (
            "connected_system",
            system.get("model") or "connected_system",
            system
        )

    elif supports(package, scene):

        candidate = (
            "computed_engineering",
            "computed_model",
            None
        )

    if candidate is None:
        return result

    engine, kind, payload = candidate

    result.update({
        "previous_engine": result.get("engine"),
        "engine": engine,
        "kind": kind,
        "visual_payload": payload,
        "dynamic_candidate": True,
        "diagram_candidate": True,
        "needs_visual_improvement": False,
        "render_verified": False,
        "selection_version": "structured_reuse_a15"
    })

    return result

