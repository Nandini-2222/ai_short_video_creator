
"""Topic-independent STEM visual extraction."""

import json
import urllib.request
from copy import deepcopy

from stem_engine.universal_visual_planner import (
    plan_structured_scene
)



def build_extraction_prompt(topic, scene):

    payload = {
        "topic": topic,
        "role": scene.get("role"),
        "title": scene.get("title") or scene.get("scene_title"),
        "narration": scene.get("narration", ""),
        "display_content": scene.get("display_content", []),
        "objectives": scene.get("learning_objectives", []),
        "research_evidence": scene.get("research_evidence", [])
    }

    return (
        "You are a STEM educational diagram planner. "
        "Create a small conceptual diagram using the supplied context. "
        "Use English labels under 30 characters. "
        "Choose ONE JSON format.\n"
        "For a process:\n"
        '{"stages":[{"label":"Step A"},{"label":"Step B"}]}\n'
        "For related scientific objects:\n"
        '{"nodes":[{"id":"a","label":"Object A"},'
        '{"id":"b","label":"Object B"}],'
        '"connections":[{"source":"a","target":"b"}]}\n'
        "Use 2 to 4 meaningful objects or stages. "
        "Do not copy placeholder labels from examples. "
        "Do not invent equations, measurements or causal claims. "
        "Use stages only for genuinely ordered steps. "
        "Connections represent conceptual relationships, "
        "not necessarily physical flow or causation. "
        "A simple illustrative diagram is acceptable. "
        "Return {} only when no meaningful diagram is possible. "
        "Return JSON only.\n"
        "Scientific context:\n"
        + json.dumps(payload, ensure_ascii=False)
    )


def request_structure(prompt):

    payload = {
        "model": "qwen2.5:3b",
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0,
            "num_predict": 240,
            "num_ctx": 2048
        }
    }

    request = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(
        request, timeout=60
    ) as response:

        result = json.loads(response.read())

    return json.loads(result["response"])


def extract_visual_plan(topic, scene, requester=None):

    original = deepcopy(scene)

    existing = plan_structured_scene(original)

    if existing.get("plan"):
        existing["extraction_source"] = "existing_structure"
        existing["ai_calls"] = 0
        return existing

    if scene.get("role") in {
        "introduction", "summary"
    }:
        return {
            "status": "protected_scene",
            "plan": None,
            "ai_calls": 0
        }

    if not str(scene.get("narration", "")).strip():
        return {
            "status": "missing_narration",
            "plan": None,
            "ai_calls": 0
        }

    requester = requester or request_structure

    try:

        structure = requester(
            build_extraction_prompt(topic, scene)
        )

        if not isinstance(structure, dict):
            raise ValueError("Invalid extraction")

        if not structure:
            return {
                "status": "insufficient_semantics",
                "plan": None,
                "ai_calls": 1
            }

        candidate = deepcopy(scene)
        candidate["component_content"] = structure

        result = plan_structured_scene(candidate)

        result["extraction_source"] = "semantic_extraction"
        result["ai_calls"] = 1
        result["extracted_structure"] = structure
        result["factual_accuracy_verified"] = False
        result["requires_review"] = True

        return result

    except Exception as error:

        return {
            "status": "extraction_failed",
            "reason": str(error),
            "plan": None,
            "ai_calls": 1
        }
