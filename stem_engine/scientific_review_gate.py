import hashlib
import json
from datetime import datetime, timezone


def content_fingerprint(package):
    payload = {
        "topic": package.get("topic"),
        "scenes": [
            {
                "number": scene.get("scene_number"),
                "role": scene.get("role"),
                "title": scene.get("scene_title"),
                "narration": scene.get("narration"),
                "display": scene.get("display_content"),
                "animation": scene.get("animation_instruction"),
                "objectives": scene.get("learning_objectives"),
                "scientific_route": scene.get("scientific_route"),
                "scientific_context": scene.get("scientific_context"),
                "segments": scene.get("narration_segments")
            }
            for scene in package.get("scenes", [])
        ]
    }

    from .production_mechanism_bridge import production_candidates
    payload["computational_candidates"] = production_candidates(package)
    encoded = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False
    ).encode("utf-8")

    return hashlib.sha256(encoded).hexdigest()


def create_review(package):
    scenes = package.get("scenes", [])

    if not scenes:
        raise ValueError("No scenes available for review.")

    return {
        "status": "review_required",
        "fingerprint": content_fingerprint(package),
        "scene_count": len(scenes),
        "approved_scenes": [],
        "reviewer": None,
        "approved_at": None,
        "factual_accuracy_verified": False
    }


def approve_review(package, reviewer, approved_scenes):
    if not isinstance(reviewer, str) or not reviewer.strip():
        raise ValueError("Reviewer name is required.")

    expected = {
        scene["scene_number"]
        for scene in package["scenes"]
    }

    if not expected:
        raise ValueError("No scenes available.")

    if set(approved_scenes) != expected:
        raise ValueError("Every scene must be reviewed.")

    return {
        "status": "human_review_approved",
        "fingerprint": content_fingerprint(package),
        "scene_count": len(expected),
        "approved_scenes": sorted(expected),
        "reviewer": reviewer.strip(),
        "approved_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "factual_accuracy_verified": False
    }


def review_status(package, approval=None):
    if not isinstance(approval, dict):
        return "review_required"

    if approval.get("status") != "human_review_approved":
        return "review_required"

    if approval.get("fingerprint") != content_fingerprint(package):
        return "review_invalidated"

    expected = {
        scene["scene_number"]
        for scene in package.get("scenes", [])
    }

    if not expected:
        return "review_required"

    if set(approval.get("approved_scenes", [])) != expected:
        return "review_required"

    if not approval.get("reviewer"):
        return "review_required"

    return "human_review_approved"


def require_review(package, approval=None):
    status = review_status(package, approval)

    if status != "human_review_approved":
        raise ValueError(
            "Scientific review required before final rendering: "
            + status
        )

    return True


# PHASE8H16_PRODUCTION_GATE

def needs_review(context):
    from .profile_first import match_profile
    content = context.get("content") or {}
    topic = context.get("topic") or content.get("topic")
    level = context.get("level", "beginner")
    return not bool(topic and match_profile(topic, level))


def production_review_status(context):
    if not needs_review(context):
        return "registered_profile_review_exempt"
    approval = context.get("scientific_review") or {}
    if approval.get("content_fingerprint") != content_fingerprint(context["content"]):
        return "review_invalidated" if approval else "review_required"
    return review_status(context["voice_ready"], approval)


def approve_production_review(context, reviewer, numbers):
    if context.get("status") != "voice_prepared":
        raise ValueError("Prepare final narration before scientific review.")
    approval = approve_review(context["voice_ready"], reviewer, numbers)
    approval["content_fingerprint"] = content_fingerprint(context["content"])
    return approval


def require_production_review(context):
    status = production_review_status(context)
    if status not in ("registered_profile_review_exempt", "human_review_approved"):
        raise ValueError("Scientific review required before rendering: " + status)
    return status



# DIRECT_EDUCATIONAL_RENDERING

def require_production_review(context):

    status = production_review_status(context)

    if status in (
        "registered_profile_review_exempt",
        "human_review_approved"
    ):
        return status

    return "unreviewed_render_allowed"

