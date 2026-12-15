"""Map a user's topic text to a registered STEM concept."""

import re
from .concept_registry import CONCEPTS

def _normalize(text):
    text = (text or "").lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9']+", " ", text)
    return " ".join(text.split())

def process_topic(topic):
    """Return a structured match or a safe unsupported-topic result.

    This first phase uses deterministic matching. An LLM-assisted classifier can
    be added later, but it must still resolve to a registered concept.
    """
    original = (topic or "").strip()
    normalized = _normalize(original)

    if not normalized:
        return {
            "status": "invalid_input",
            "message": "Please enter a STEM topic or select a concept.",
            "topic": original,
        }

    scored = []
    for concept_id, concept in CONCEPTS.items():
        phrases = [concept["name"]] + concept.get("aliases", []) + concept.get("keywords", [])
        score = 0
        matched = []
        for phrase in phrases:
            p = _normalize(phrase)
            if p and re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", normalized):
                score += max(2, len(p.split()) * 2)
                matched.append(phrase)
        if score:
            scored.append((score, concept_id, matched))

    if not scored:
        return {
            "status": "unsupported",
            "message": (
                "This topic is not mapped to a supported concept yet. "
                "Add and validate a concept module before generating its animation."
            ),
            "topic": original,
            "normalized_topic": normalized,
            "suggested_next_step": "Choose a registered concept or implement a new concept definition and renderer.",
        }

    scored.sort(key=lambda item: item[0], reverse=True)
    best_score, concept_id, matched = scored[0]
    if len(scored) > 1 and scored[1][0] == best_score:
        return {
            "status": "needs_clarification",
            "message": "The topic matches more than one concept. Please choose the intended concept.",
            "topic": original,
            "candidates": [
                {"id": item[1], "name": CONCEPTS[item[1]]["name"]}
                for item in scored if item[0] == best_score
            ],
        }

    concept = CONCEPTS[concept_id]
    return {
        "status": "matched",
        "topic": original,
        "concept_id": concept_id,
        "concept_name": concept["name"],
        "subject": concept["subject"],
        "description": concept["description"],
        "learning_objectives": list(concept["learning_objectives"]),
        "required_inputs": list(concept["required_inputs"]),
        "visualization_types": list(concept["visualization_types"]),
        "renderer_status": concept["renderer_status"],
        "matched_terms": matched,
        "match_score": best_score,
    }
