"""
Shared educational workflow state.

Connects Research, Story Planner, Script Generator,
Voice Creator, Animation Studio and Video Creator.

This module does not import Manim or execute AI models.
"""

from copy import deepcopy
from uuid import uuid4


WORKFLOW_KEY = "educational_workflow"

STAGES = (
    "research",
    "story_plan",
    "script",
    "voice",
    "animation",
    "video",
)


def create_workflow(topic=""):

    return {
        "workflow_id": uuid4().hex,
        "topic": str(topic).strip(),
        "domain": "STEM Education",
        "status": "initialized",

        "settings": {
            "level": "beginner",
            "dimension": "auto",
            "target_duration": 75,
            "width": 720,
            "height": 1280,
            "fps": 30,
        },

        "research": None,
        "story_plan": None,
        "script": None,
        "seo": None,
        "voice": None,
        "animation": None,
        "video": None,
    }


def get_workflow(state):

    workflow = state.get(WORKFLOW_KEY)

    if not isinstance(workflow, dict):
        workflow = create_workflow()
        state[WORKFLOW_KEY] = workflow

    return workflow


def set_workflow_topic(state, topic):

    topic = str(topic).strip()

    if not topic:
        raise ValueError("Topic cannot be empty.")

    if len(topic) > 200:
        raise ValueError("Topic exceeds 200 characters.")

    workflow = get_workflow(state)

    if workflow["topic"].casefold() != topic.casefold():

        workflow = create_workflow(topic)

    else:

        workflow = deepcopy(workflow)
        workflow["topic"] = topic

    state[WORKFLOW_KEY] = workflow

    return workflow


def update_workflow_settings(state, **settings):

    workflow = deepcopy(get_workflow(state))

    updated = {
        **workflow["settings"],
        **settings,
    }

    if updated["level"] not in (
        "beginner",
        "intermediate",
        "advanced",
    ):
        raise ValueError("Invalid difficulty level.")

    if updated["dimension"] not in (
        "auto",
        "2d",
        "3d",
    ):
        raise ValueError("Invalid animation dimension.")

    if updated["fps"] not in (24, 30, 60):
        raise ValueError("Invalid frame rate.")

    width = updated["width"]
    height = updated["height"]

    if (
        not isinstance(width, int)
        or not isinstance(height, int)
        or width <= 0
        or height <= 0
        or width % 2
        or height % 2
        or width * 16 != height * 9
    ):
        raise ValueError("Invalid portrait resolution.")

    if updated["target_duration"] <= 0:
        raise ValueError("Invalid target duration.")

    if updated != workflow["settings"]:

        workflow["settings"] = updated
        workflow["seo"] = None

        for stage in STAGES[1:]:
            workflow[stage] = None

        workflow["status"] = (
            "research_ready"
            if workflow["research"] is not None
            else "initialized"
        )

    state[WORKFLOW_KEY] = workflow

    return workflow


def save_workflow_stage(state, stage, output):

    if stage not in STAGES:
        raise ValueError(f"Unknown workflow stage: {stage}")

    if output is None:
        raise ValueError("Stage output cannot be empty.")

    workflow = deepcopy(get_workflow(state))

    if not workflow["topic"]:
        raise ValueError("Select a topic first.")

    index = STAGES.index(stage)

    for previous_stage in STAGES[:index]:

        if workflow[previous_stage] is None:

            raise ValueError(
                f"Complete {previous_stage} before {stage}."
            )

    workflow[stage] = deepcopy(output)
    if index <= STAGES.index("script"):
        workflow["seo"] = None

    # Invalidate old downstream results.
    for next_stage in STAGES[index + 1:]:
        workflow[next_stage] = None

    workflow["status"] = f"{stage}_ready"

    state[WORKFLOW_KEY] = workflow

    return workflow


def get_workflow_progress(state):

    workflow = get_workflow(state)

    completed = [
        stage
        for stage in STAGES
        if workflow[stage] is not None
    ]

    pending = [
        stage
        for stage in STAGES
        if workflow[stage] is None
    ]

    return {
        "topic": workflow["topic"],
        "completed": completed,
        "pending": pending,
        "next_stage": pending[0] if pending else None,
        "progress": round(
            len(completed) / len(STAGES) * 100
        ),
        "status": workflow["status"],
    }


def reset_workflow(state):

    state[WORKFLOW_KEY] = create_workflow()

    return state[WORKFLOW_KEY]


# BATCH2_SHARED_CONTENT_V1

def educational_mode(state):
    return state.get("active_production_mode", state.get("story_production_mode")) == "STEM Educational Animation"


def educational_script_text(state):
    workflow = get_workflow(state)
    result = workflow.get("script") or {}
    context = result.get("adaptive_context") or {}
    if context.get("status") != "content_prepared":
        return ""
    if context.get("topic", "").strip().casefold() != workflow["topic"].strip().casefold():
        return ""
    content = context["content"]
    lines = ["# " + workflow["topic"]]
    for scene in content["scenes"]:
        lines.append(f"## Scene {scene['scene_number']} - {scene.get('title', scene.get('scene_title', ''))}\n{scene['narration']}")
    return "\n\n".join(lines)


def save_educational_seo(state, seo):
    if not educational_script_text(state):
        raise ValueError("Generate adaptive educational script first.")
    workflow = deepcopy(get_workflow(state))
    workflow["seo"] = seo
    state[WORKFLOW_KEY] = workflow

# BATCH3_VOICE_HANDOFF_V1
def save_educational_voice(state, context):
    workflow = deepcopy(get_workflow(state))
    previous = (workflow.get("script") or {}).get("adaptive_context") or {}
    if previous.get("status") != "content_prepared" or context.get("status") != "voice_prepared":
        raise ValueError("Prepared script and approved voice required.")
    if previous.get("run_directory") != context.get("run_directory") or previous.get("topic") != context.get("topic"):
        raise ValueError("Voice belongs to another production run.")
    if not context.get("duration_report", {}).get("rendering_allowed"):
        raise ValueError("Duration validation failed.")
    revised = deepcopy(previous)
    revised["content"] = deepcopy(context["content"])
    if revised["content"] != previous["content"]:
        workflow["seo"] = None
    workflow["script"]["adaptive_context"] = revised
    workflow["voice"] = deepcopy(context)
    workflow["animation"] = workflow["video"] = None
    workflow["status"] = "voice_ready"
    state[WORKFLOW_KEY] = workflow
    return workflow

# FINAL_BATCH1_PERSISTENCE_V1
from database.educational_store import save as _persist_educational

def persist_current(state):
    workflow = get_workflow(state)
    if not workflow.get("story_plan") and not workflow.get("project_id"):
        return None
    workflow = deepcopy(workflow)
    workflow["project_id"] = workflow["workflow_id"]
    _persist_educational(workflow)
    state[WORKFLOW_KEY] = workflow
    return workflow["project_id"]

_stage_without_persistence = save_workflow_stage
def save_workflow_stage(state, stage, output):
    before = get_workflow(state)
    result = _stage_without_persistence(state, stage, output)
    if stage in ("research", "story_plan", "script"):
        result.pop("thumbnail", None)
        result.pop("thumbnail_image_path", None)
    try:
        persist_current(state)
    except Exception:
        state[WORKFLOW_KEY] = before
        raise
    return get_workflow(state)

_settings_without_persistence = update_workflow_settings
def update_workflow_settings(state, **settings):
    before = get_workflow(state)
    result = _settings_without_persistence(state, **settings)
    if result["settings"] != before["settings"]:
        result.pop("thumbnail", None)
        result.pop("thumbnail_image_path", None)
        try: persist_current(state)
        except Exception:
            state[WORKFLOW_KEY] = before
            raise
    return get_workflow(state)

_seo_without_persistence = save_educational_seo
def save_educational_seo(state, seo):
    before = get_workflow(state)
    _seo_without_persistence(state, seo)
    get_workflow(state).pop("thumbnail", None)
    get_workflow(state).pop("thumbnail_image_path", None)
    try: persist_current(state)
    except Exception:
        state[WORKFLOW_KEY] = before
        raise

_voice_without_persistence = save_educational_voice
def save_educational_voice(state, context):
    before = get_workflow(state)
    result = _voice_without_persistence(state, context)
    if result.get("seo") != before.get("seo"):
        result.pop("thumbnail", None)
        result.pop("thumbnail_image_path", None)
    try: persist_current(state)
    except Exception:
        state[WORKFLOW_KEY] = before
        raise
    return get_workflow(state)

def save_educational_thumbnail(state, package, image_path=None):
    before = get_workflow(state)
    if not before.get("script"): raise ValueError("Script required")
    workflow = deepcopy(before)
    workflow["thumbnail"] = deepcopy(package)
    workflow["thumbnail_image_path"] = str(image_path) if image_path else None
    state[WORKFLOW_KEY] = workflow
    try: persist_current(state)
    except Exception:
        state[WORKFLOW_KEY] = before
        raise


# PHASE8H16_REVIEW_PERSISTENCE

def save_scientific_review(state, reviewer, numbers, expected_fingerprint):
    from .scientific_review_gate import approve_production_review, content_fingerprint
    before = get_workflow(state)
    workflow = deepcopy(before)
    voice = workflow.get("voice") or {}
    if content_fingerprint(voice["voice_ready"]) != expected_fingerprint:
        raise ValueError("Content changed; review the current scenes again.")
    voice["scientific_review"] = approve_production_review(voice, reviewer, numbers)
    state[WORKFLOW_KEY] = workflow
    try:
        persist_current(state)
    except Exception:
        state[WORKFLOW_KEY] = before
        raise
    return get_workflow(state)
