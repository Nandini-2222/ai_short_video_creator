"""Validation helpers for STEM topic results and scene plans."""

def validate_topic_result(result):
    errors = []
    if not isinstance(result, dict):
        return ["Topic result must be a dictionary."]
    if result.get("status") != "matched":
        errors.append("Topic has not been matched to a registered concept.")
    for key in ("concept_id", "concept_name", "subject", "learning_objectives", "required_inputs"):
        if not result.get(key):
            errors.append(f"Missing required topic-result field: {key}")
    return errors

def validate_scene_plan(plan):
    errors = []
    if not isinstance(plan, dict):
        return ["Scene plan must be a dictionary."]
    scenes = plan.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != 6:
        errors.append("Scene plan must contain exactly six scenes.")
        return errors
    for index, scene in enumerate(scenes, start=1):
        if scene.get("scene_number") != index:
            errors.append(f"Scene {index} has an incorrect scene_number.")
        for key in ("scene_title", "purpose", "learning_objective", "visualization_type"):
            if not scene.get(key):
                errors.append(f"Scene {index} is missing {key}.")
    return errors
