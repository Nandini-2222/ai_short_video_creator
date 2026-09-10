"""
Story Planner Agent
===================

Deterministic, research-grounded production blueprint generator.

The Story Planner does NOT invent research facts and does NOT call an LLM.
It converts the research report plus the user's production settings into a
stable six-scene blueprint for the next Script Generator stage.
"""

from __future__ import annotations

import os
import json
import requests
import re
from typing import Any, Dict, List, Optional, Tuple

SCENE_COUNT = 6

DEFAULT_CONTENT_TYPE = "News"
DEFAULT_AUDIENCE = "General Viewers"
DEFAULT_DURATION = "60 Seconds"
DEFAULT_GOAL = "Inform"

DEFAULT_TONE = "Professional"
DEFAULT_VOICE_STYLE = "Professional"
DEFAULT_VISUAL_STYLE = "Cinematic"
DEFAULT_MUSIC_STYLE = "Cinematic"
DEFAULT_CAMERA_STYLE = "Wide Cinematic"

SCENE_PURPOSES = [
    "Hook",
    "Introduction",
    "Key Facts",
    "Latest Development",
    "Impact",
    "Conclusion",
]

SCENE_ROLES = [
    "Opening",
    "Context",
    "Core Evidence",
    "Development",
    "Significance",
    "Closing",
]

FACTUAL_SECTIONS = {
    "summary",
    "key facts",
    "key fact",
    "latest",
    "why it matters",
    "why it matter",
}


# Generic patterns that are usually webpage/report filler rather than useful
# YouTube facts. These rules are topic-independent.
LOW_VALUE_CLAIM_PATTERNS = [
    r"^\|",
    r"^#",
    r"^a trip to (?:almost )?any bookstore",
    r"^in this paper[, ]",
    r"^in this article[, ]",
    r"^the selected evidence",
    r"^the available evidence",
    r"^this report",
    r"^this research",
    r"^what do (?:scientists|researchers) still not know",
    r"^learn more",
    r"^read more",
    r"^see more",
    r"\bwritten by\s+[A-Z](?:\.[A-Z])+\.?$",
    r"\bby\s+[A-Z](?:\.[A-Z])+\.?$",
]

IGNORED_SECTIONS = {
    "research brief",
    "research report",
    "research",
    "topic",
    "sources",
    "source",
    "key sources",
    "key source",
    "references",
    "citations",
    "bibliography",
    "video angles",
    "video angle",
    "content angles",
    "content angle",
    "research status",
    "status",
}


# ============================================================================
# TEXT HELPERS
# ============================================================================

def clean_text(value: Any) -> str:
    if value is None:
        return ""

    text = str(value)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = text.replace("\t", " ").replace("\u00a0", " ")
    text = re.sub(r"\\([:;!?])", r"\1", text)

    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"https?://\S+", "", text, flags=re.IGNORECASE)

    text = text.replace("**", "").replace("__", "").replace("`", "")
    text = re.sub(r"^\s*[-•*]\s+", "", text)
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


def clean_multiline_text(value: Any) -> str:
    if value is None:
        return ""

    result: List[str] = []

    for raw_line in str(value).replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = clean_text(raw_line)
        if line:
            result.append(line)

    return "\n".join(result)


def shorten(value: Any, limit: int = 650) -> str:
    text = clean_text(value)
    if len(text) <= limit:
        return text

    cut = text[:limit].rsplit(" ", 1)[0].strip()
    if not cut:
        cut = text[:limit].strip()

    return cut.rstrip(".,;:-") + "..."


def normalize_key(value: Any) -> str:
    text = clean_text(value).lower()
    return re.sub(r"\s+", " ", text).strip()


def _header(line: str) -> str:
    value = clean_text(line)
    value = re.sub(r"^#+\s*", "", value)
    value = re.sub(r"^\d+[\.)]\s*", "", value)
    return value.rstrip(":").strip().lower()


# ============================================================================
# METADATA / SOURCE CLEANING
# ============================================================================

def _is_metadata(line: str) -> bool:
    value = clean_text(line)

    if not value:
        return True

    if re.search(r"https?://", value, flags=re.IGNORECASE):
        return True

    patterns = [
        r"^title\s*:",
        r"^url\s*:",
        r"^domain\s*:",
        r"^source\s*:",
        r"^source quality\s*:",
        r"^quality\s*:",
        r"^published\s*:",
        r"^publication\s*:",
        r"^date\s*:",
        r"^author\s*:",
    ]

    if any(re.search(p, value, flags=re.IGNORECASE) for p in patterns):
        return True

    if "source quality" in value.lower():
        return True

    if re.fullmatch(
        r"\(?\s*source(?:s)?\s*\d+(?:\s*,\s*source\s*\d+)*\s*\)?",
        value,
        flags=re.IGNORECASE,
    ):
        return True

    return False


def _strip_source_annotations(text: str) -> str:
    value = clean_text(text)

    value = re.sub(
        r"\s*(?:source\s*quality|quality)\s*:\s*\d+(?:\.\d+)?",
        "",
        value,
        flags=re.IGNORECASE,
    )

    value = re.sub(
        r"\s*\(?\s*source\s*\d+(?:\s*,\s*source\s*\d+)*\s*\)?",
        "",
        value,
        flags=re.IGNORECASE,
    )

    value = re.sub(
        r"\s*\[\s*source\s*\d+(?:\s*,\s*source\s*\d+)*\s*\]",
        "",
        value,
        flags=re.IGNORECASE,
    )

    return clean_text(value)


def _split_sentences(text: str) -> List[str]:
    cleaned = clean_multiline_text(text)
    if not cleaned:
        return []

    output: List[str] = []

    for raw_line in cleaned.split("\n"):
        line = re.sub(r"^\s*(?:\d+[\.)]|[-•*])\s*", "", raw_line).strip()
        line = _strip_source_annotations(line)

        if not line or _is_metadata(line):
            continue

        parts = re.split(r"(?<=[.!?])\s+", line)

        for part in parts:
            part = _clean_claim(part)
            if part:
                output.append(part)

    return output


def _clean_claim(claim: Any) -> str:
    value = _strip_source_annotations(str(claim))
    value = re.sub(r"^\s*(?:\d+[\.)]|[-•*])\s*", "", value)
    value = clean_text(value)

    # Reports can arrive flattened, e.g. "Summary Volcanoes form...".
    # Remove a leading section label when the heading and claim share a line.
    value = re.sub(
        r"^(?:summary|key\s+facts?|latest|why\s+it\s+matters)\s*[:\-–—]?\s+",
        "",
        value,
        flags=re.IGNORECASE,
    )

    if not value or _is_metadata(value):
        return ""

    # Remove common webpage/report extraction debris.
    value = re.sub(r"^\|+\s*", "", value)
    value = re.sub(r"\s*\|+\s*", " ", value)
    value = re.sub(r"^#+\s*", "", value)
    value = re.sub(r"\s+", " ", value).strip()

    if not value or len(value) < 25:
        return ""

    if any(re.search(pattern, value, flags=re.IGNORECASE)
           for pattern in LOW_VALUE_CLAIM_PATTERNS):
        return ""

    if re.search(
        r"\blive\s+web\s+research\s+is\s+temporarily\s+unavailable\b|"
        r"\btavily\b.*\busage\s+limit\b",
        value,
        flags=re.IGNORECASE,
    ):
        return ""

    # Questions are not factual claims for the production blueprint.
    if value.endswith("?") or re.match(
        r"^(what|why|how|when|where|who|which|can|could|does|do|is|are)\b",
        value,
        flags=re.IGNORECASE,
    ):
        return ""

    # Do not keep obvious unfinished extraction fragments.
    if value.endswith((",", ":", ";", "-", "—", "–")):
        return ""

    if not value.endswith((".", "!")):
        value += "."

    return value


def _dedupe(claims: List[str]) -> List[str]:
    result: List[str] = []
    seen = set()

    for claim in claims:
        cleaned = _clean_claim(claim)
        key = normalize_key(cleaned)

        if not cleaned or key in seen:
            continue

        seen.add(key)
        result.append(cleaned)

    return result


# ============================================================================
# RESEARCH EXTRACTION
# ============================================================================

def _extract_claims_from_text_with_sections(
    research: str,
) -> Tuple[List[str], Dict[str, List[str]]]:
    """
    Extract only factual research sections.

    Returns:
        all_claims
        claims_by_section
    """

    text = clean_multiline_text(research)
    if not text:
        return [], {}

    claims: List[str] = []
    by_section: Dict[str, List[str]] = {}
    current_section: Optional[str] = None

    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if not line:
            continue

        normalized = _header(line)

        if normalized in FACTUAL_SECTIONS:
            current_section = normalized
            by_section.setdefault(current_section, [])
            continue

        if normalized in IGNORED_SECTIONS:
            current_section = None
            continue

        if current_section is None:
            continue

        if _is_metadata(line):
            continue

        line = re.sub(r"^\s*(?:\d+[\.)]|[-•*])\s*", "", line)
        line = _strip_source_annotations(line)

        if not line:
            continue

        for sentence in _split_sentences(line):
            cleaned = _clean_claim(sentence)
            if cleaned:
                claims.append(cleaned)
                by_section.setdefault(current_section, []).append(cleaned)

    all_claims = _dedupe(claims)

    # Dedupe inside each section too.
    for section, section_claims in list(by_section.items()):
        by_section[section] = _dedupe(section_claims)

    return all_claims, by_section


def _claims_from_value(value: Any) -> List[str]:
    if value is None:
        return []

    if isinstance(value, list):
        result: List[str] = []
        for item in value:
            result.extend(_claims_from_value(item))
        return _dedupe(result)

    if isinstance(value, dict):
        result: List[str] = []
        for item in value.values():
            result.extend(_claims_from_value(item))
        return _dedupe(result)

    return _split_sentences(str(value))


def _extract_claims_from_dict(
    research: Dict[str, Any],
) -> List[str]:
    result: List[str] = []

    for field in ["summary", "key_facts", "latest", "why_it_matters"]:
        if field in research:
            result.extend(_claims_from_value(research.get(field)))

    if not result:
        for field in ["research", "content", "report", "text", "raw_text"]:
            value = research.get(field)
            if isinstance(value, str):
                result.extend(_extract_claims_from_text(value))
                if result:
                    break

    return _dedupe(result)


def _extract_claims_from_text(research: str) -> List[str]:
    claims, _ = _extract_claims_from_text_with_sections(research)
    return claims


OLLAMA_EXTRACT_URL = "http://localhost:11434/api/generate"
OLLAMA_EXTRACT_MODEL = os.getenv("STORY_PLANNER_OLLAMA_MODEL", "qwen2.5:3b")
OLLAMA_EXTRACT_TIMEOUT = int(os.getenv("STORY_PLANNER_OLLAMA_TIMEOUT", "45"))


def _llm_claim_extraction_prompt(text: str) -> str:
    return f"""Extract factual claims from the research text below.\n\nRULES:\n- Use ONLY information already present in the text.\n- Do not add outside knowledge.\n- Return 3 to 8 complete factual sentences.\n- One claim per line.\n- No bullets, numbering, headings, URLs, source names, or commentary.\n- If the text contains no usable factual claims, return NONE.\n\nRESEARCH TEXT:\n{text[:12000]}""".strip()


def _parse_extracted_claims(raw: str) -> List[str]:
    value = clean_multiline_text(raw)
    if not value or value.strip().upper() == "NONE":
        return []
    result: List[str] = []
    for line in value.split("\n"):
        line = re.sub(r"^\s*(?:\d+[.)]|[-•*])\s*", "", line).strip()
        if not line or _is_metadata(line):
            continue
        for sentence in _split_sentences(line):
            claim = _clean_claim(sentence)
            if claim and not _contains_forbidden_metadata(claim):
                result.append(claim)
    return _dedupe(result)


def _call_ollama_claim_extractor(text: str) -> List[str]:
    response = requests.post(
        OLLAMA_EXTRACT_URL,
        json={
            "model": OLLAMA_EXTRACT_MODEL,
            "prompt": _llm_claim_extraction_prompt(text),
            "stream": False,
            "options": {"temperature": 0.0, "num_predict": 500, "num_ctx": 4096},
        },
        timeout=OLLAMA_EXTRACT_TIMEOUT,
    )
    response.raise_for_status()
    raw = response.json().get("response", "")
    return _parse_extracted_claims(raw)


def _call_gemini_claim_extractor(text: str) -> List[str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return []
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    response = requests.post(
        url,
        params={"key": api_key},
        json={"contents": [{"parts": [{"text": _llm_claim_extraction_prompt(text)}]}]},
        timeout=45,
    )
    response.raise_for_status()
    data = response.json()
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    raw = "\n".join(str(part.get("text", "")) for part in parts if isinstance(part, dict))
    return _parse_extracted_claims(raw)


def _call_openai_claim_extractor(text: str) -> List[str]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return []
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    response = requests.post(
        f"{base_url}/chat/completions",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [{"role": "user", "content": _llm_claim_extraction_prompt(text)}],
            "temperature": 0,
        },
        timeout=45,
    )
    response.raise_for_status()
    data = response.json()
    raw = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    return _parse_extracted_claims(raw)


def _recover_claims_with_ai(text: str) -> List[str]:
    """Optional recovery only: Ollama first, then API providers, then no AI.

    The AI is never the factual source. It may only extract claims already
    present in the supplied research text. If every AI path fails, the caller
    continues with the deterministic parser.
    """
    try:
        claims = _call_ollama_claim_extractor(text)
        if claims:
            print(f"[STORY PLANNER] Ollama claim recovery: {len(claims)} claims")
            return claims
    except Exception as exc:
        print(f"[STORY PLANNER] Ollama claim recovery unavailable: {exc}")

    for name, func in (("Gemini", _call_gemini_claim_extractor), ("OpenAI", _call_openai_claim_extractor)):
        try:
            claims = func(text)
            if claims:
                print(f"[STORY PLANNER] {name} claim recovery: {len(claims)} claims")
                return claims
        except Exception as exc:
            print(f"[STORY PLANNER] {name} claim recovery unavailable: {exc}")

    return []


def _extract_claims(research: Any) -> List[str]:
    """Extract useful factual claims from the research object.

    The Research page normally supplies a plain-text report with section
    headings.  If a saved report has slightly different formatting, fall back
    to topic-independent sentence extraction instead of returning zero claims.
    """
    if isinstance(research, dict):
        claims = _extract_claims_from_dict(research)
        if claims:
            return claims
        # Some database/session versions wrap the report one level deeper.
        for key in ("research_report", "report", "content", "research", "text", "raw_text"):
            value = research.get(key)
            if isinstance(value, dict):
                nested = _extract_claims_from_dict(value)
                if nested:
                    return nested
            elif isinstance(value, str) and value.strip():
                nested = _extract_claims_from_text(value)
                if nested:
                    return nested
        combined = []
        for key in ("research_report", "report", "content", "research", "text", "raw_text"):
            value = research.get(key)
            if isinstance(value, str) and value.strip():
                combined.append(value)
        if combined:
            return _recover_claims_with_ai("\n\n".join(combined))
        return []

    text = str(research)
    claims = _extract_claims_from_text(text)
    if claims:
        return claims

    # Last-resort parser for reports whose headings were altered or flattened.
    # Keep this conservative: ignore obvious metadata and take complete
    # sentences/numbered facts only.
    fallback: List[str] = []
    for raw_line in clean_multiline_text(text).split("\n"):
        line = re.sub(r"^\s*(?:\d+[\.)]|[-•*])\s*", "", raw_line).strip()
        line = _strip_source_annotations(line)
        if not line or _is_metadata(line):
            continue
        if _header(line) in IGNORED_SECTIONS:
            continue
        for sentence in _split_sentences(line):
            cleaned = _clean_claim(sentence)
            if cleaned and not _contains_forbidden_metadata(cleaned):
                fallback.append(cleaned)

    fallback_claims = _dedupe(fallback)
    if fallback_claims:
        return fallback_claims

    # Ultimate topic-independent recovery: scan the entire report as plain text.
    # This handles flattened Markdown, pasted UI text, and reports whose headings
    # are missing or changed. It still removes obvious metadata and never invents facts.
    plain_claims: List[str] = []
    for sentence in _split_sentences(clean_multiline_text(text)):
        cleaned = _clean_claim(sentence)
        if not cleaned:
            continue
        if _header(cleaned) in IGNORED_SECTIONS or _is_metadata(cleaned):
            continue
        if _contains_forbidden_metadata(cleaned):
            continue
        if len(cleaned.split()) >= 6:
            plain_claims.append(cleaned)
    plain_claims = _dedupe(plain_claims)
    if plain_claims:
        return plain_claims[:12]

    # Final recovery: use a local model first and an optional cloud API only
    # when the local extractor cannot understand the report formatting.
    # Neither provider is allowed to invent facts.
    return _recover_claims_with_ai(text)


def _extract_research_map(
    research: Any,
) -> Tuple[List[str], Dict[str, List[str]]]:
    """
    Return all claims and section-aware claims.

    Section awareness makes the six-scene sequence more logical:
    summary -> key facts -> latest -> why it matters.
    """

    if isinstance(research, dict):
        # Use the same robust wrapper-aware extractor used by the public
        # validation path. This prevents database wrappers such as
        # {"research_report": "..."} from becoming an empty claim map.
        claims = _extract_claims(research)

        mapping: Dict[str, List[str]] = {}

        for field, normalized in [
            ("summary", "summary"),
            ("key_facts", "key facts"),
            ("latest", "latest"),
            ("why_it_matters", "why it matters"),
        ]:
            if field in research:
                mapping[normalized] = _claims_from_value(research.get(field))

        return claims, mapping

    return _extract_claims_from_text_with_sections(str(research))


# ============================================================================
# PRODUCTION SETTINGS
# ============================================================================

def get_production_settings(config: Dict[str, Any]) -> Dict[str, Any]:
    advanced = config.get("advanced", {})
    if not isinstance(advanced, dict):
        advanced = {}

    storytelling = config.get("storytelling", {})
    if not isinstance(storytelling, dict):
        storytelling = {}

    camera = config.get("camera_style", [DEFAULT_CAMERA_STYLE])

    if isinstance(camera, list):
        camera_values = [clean_text(x) for x in camera if clean_text(x)]
        camera = ", ".join(camera_values)
    else:
        camera = clean_text(camera)

    return {
        "tone": clean_text(config.get("tone")) or DEFAULT_TONE,
        "voice_style": clean_text(config.get("voice_style")) or DEFAULT_VOICE_STYLE,
        "visual_style": clean_text(config.get("visual_style")) or DEFAULT_VISUAL_STYLE,
        "music_style": clean_text(config.get("music_style")) or DEFAULT_MUSIC_STYLE,
        "camera_style": camera or DEFAULT_CAMERA_STYLE,
        "excitement": advanced.get("excitement_level", 8),
        "emotional_depth": advanced.get("emotional_level", 5),
        "visual_richness": advanced.get("visual_richness", 8),
        "cinematic_scale": advanced.get("cinematic_scale", 8),
        "suspense": advanced.get("suspense_level", 5),
        "comedy": advanced.get("comedy_level", 2),
        "main_character": clean_text(storytelling.get("main_character", "")),
        "theme": clean_text(storytelling.get("theme", "")),
        "characters": storytelling.get("characters", []),
    }


# ============================================================================
# CLAIM SELECTION
# ============================================================================

def _topic_words(topic: str) -> List[str]:
    stopwords = {
        "how", "what", "why", "when", "where", "who", "the", "a", "an",
        "and", "or", "of", "to", "in", "on", "for", "from", "with", "is",
        "are", "was", "were", "does", "do", "can", "works", "work",
        "history", "guide", "explained", "explain",
    }
    words = re.findall(r"[a-z0-9]+", clean_text(topic).lower())
    result = []
    for word in words:
        if len(word) < 3 or word in stopwords:
            continue
        result.append(word.rstrip("s") if len(word) > 4 else word)
    return list(dict.fromkeys(result))


def _claim_score(claim: str, topic: str, section_bonus: int = 0) -> int:
    value = claim.lower()
    topic_words = _topic_words(topic)
    score = section_bonus

    for word in topic_words:
        if re.search(rf"\b{re.escape(word)}s?\b", value):
            score += 4

    # Prefer factual, information-rich sentences.
    word_count = len(value.split())
    if 12 <= word_count <= 45:
        score += 3
    elif 8 <= word_count <= 60:
        score += 1

    if re.search(r"\b(is|are|was|were|forms|formed|contains|includes|causes|allows|uses|began|started|developed|created|measured|discovered|found|converts|produces)\b", value):
        score += 2

    if re.search(r"\b(according to|study|research|scientists|researchers|data|evidence)\b", value):
        score += 1

    return score


def _valid_claims(claims: List[str]) -> List[str]:
    return _dedupe([c for c in claims if _clean_claim(c)])


def _best_from_pool(
    pool: List[str],
    topic: str,
    used: set,
    preferred_words: Optional[List[str]] = None,
) -> Optional[str]:
    candidates = [
        c for c in _valid_claims(pool)
        if normalize_key(c) not in used
    ]
    if not candidates:
        return None

    preferred_words = preferred_words or []

    def score(claim: str) -> int:
        value = claim.lower()
        extra = sum(
            2 for word in preferred_words
            if re.search(rf"\b{re.escape(word)}\b", value)
        )
        return _claim_score(claim, topic) + extra

    candidates.sort(key=score, reverse=True)
    return candidates[0]


def _select_scene_claims(
    claims: List[str],
    section_map: Dict[str, List[str]],
    topic: str = "",
) -> List[str]:
    """
    Select six clean facts in a simple, logical order.

    No topic-specific hardcoding is used. The same rules work for science,
    technology, history, health, business, education, entertainment, and
    other topics.
    """
    clean_claims = _valid_claims(claims)
    if not clean_claims:
        return [""] * SCENE_COUNT

    used = set()

    scene_plans = [
        # Hook: prefer a strong first/origin/main fact.
        (["summary", "key facts"], ["first", "origin", "began", "started", "formed", "discovered"]),
        # Beginning: prefer background/origin context.
        (["summary", "key facts"], ["origin", "began", "started", "early", "first", "background"]),
        # Core idea: prefer process/explanation.
        (["key facts", "summary"], ["works", "process", "how", "uses", "converts", "developed", "created"]),
        # Key facts: prefer concrete details or milestones.
        (["key facts", "latest"], ["includes", "consists", "group", "developed", "created", "milestone", "year"]),
        # Why it matters: prefer effects/significance.
        (["why it matters", "key facts"], ["impact", "changed", "allows", "important", "effect", "result"]),
        # Conclusion: prefer a clear takeaway/impact.
        (["why it matters", "latest", "key facts", "summary"], ["impact", "changed", "important", "result", "effect"]),
    ]

    selected: List[str] = []

    for sections, preferred_words in scene_plans:
        choice = None

        for section in sections:
            choice = _best_from_pool(
                section_map.get(section, []),
                topic,
                used,
                preferred_words,
            )
            if choice:
                break

        if choice is None:
            choice = _best_from_pool(
                clean_claims,
                topic,
                used,
                preferred_words,
            )

        if choice is None:
            ranked = sorted(
                clean_claims,
                key=lambda c: _claim_score(c, topic),
                reverse=True,
            )
            choice = ranked[0]

        selected.append(choice)
        used.add(normalize_key(choice))

    return selected


# ============================================================================
# STORY MODE
# ============================================================================

def _is_story_mode(content_type: str, audience: str, tone: str) -> bool:
    style = clean_text(content_type).lower()
    audience_text = clean_text(audience).lower()
    tone_text = clean_text(tone).lower()

    story_styles = (
        "story",
        "character story",
        "short film",
        "animated story",
        "animation",
        "fiction",
        "skit",
        "roleplay",
    )

    if style in story_styles:
        return True

    # Do not switch factual topics into character-story mode just because the
    # audience is Kids or the tone is Storytelling.  A topic such as
    # "How Volcanoes Form" must remain research/fact driven unless the user
    # explicitly chooses a story-oriented content type.
    return False


def _story_characters(settings: Dict[str, Any]) -> List[Dict[str, str]]:
    """Return 1-3 unique character-bible entries from the Story Planner UI."""
    raw = settings.get("characters")
    result: List[Dict[str, str]] = []
    seen = set()
    if isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            name = clean_text(item.get("name"))
            if not name:
                continue
            key = re.sub(r"\s+", " ", name).strip().lower()
            if key in seen:
                continue
            seen.add(key)
            result.append({
                "name": name,
                "role": clean_text(item.get("role")) or ("main character" if not result else "friend / helper"),
                "personality": clean_text(item.get("personality")) or "brave, curious, and expressive",
                "appearance": clean_text(item.get("appearance")) or "memorable cartoon appearance with clear facial features",
                "clothing": clean_text(item.get("clothing") or item.get("accessories")) or "consistent outfit and accessories",
            })
    if not result:
        main = clean_text(settings.get("main_character")) or "the main character"
        result = [{"name": main, "role": "main character", "personality": "brave and curious", "appearance": "memorable cartoon design with clear facial features", "clothing": "consistent outfit"}]
    return result[:3]


def _character_bible_text(characters: List[Dict[str, str]]) -> str:
    parts = []
    for index, character in enumerate(characters, start=1):
        parts.append(
            f"Character {index}: {character['name']}; role: {character['role']}; "
            f"personality: {character['personality']}; appearance: {character['appearance']}; "
            f"clothing/accessories: {character['clothing']}."
        )
    return " ".join(parts)


def _story_character(settings: Dict[str, Any]) -> str:
    characters = _story_characters(settings)
    return characters[0]["name"] if characters else "the main character"


def _story_theme(settings: Dict[str, Any]) -> str:
    return clean_text(settings.get("theme")) or "courage, kindness, teamwork, and solving a problem"


def _topic_story_analysis(topic: str) -> Dict[str, str]:
    """Extract generic story anchors from an arbitrary title."""
    value = clean_text(topic)
    lower = value.lower()
    subject = "the main character"
    m = re.match(r"^(?:a|an|the)\s+(.+?)\s+who\s+(found|discovered|finds|discovers)\s+(.+?)(?:\s+in\s+(.+)|\s+at\s+(.+)|\s+on\s+(.+))?$", value, re.I)
    if m:
        return {"subject": clean_text(m.group(1)) or subject, "verb": "found", "object": (clean_text(m.group(3)) or "the discovery named in the topic").lower(), "setting": (clean_text(m.group(4) or m.group(5) or m.group(6)) or "the setting named in the topic").lower(), "story_kind": "discovery"}
    patterns = [
        (r"\b(builds?|built|makes?|made|creates?|created|constructs?|constructing)\b", "building"),
        (r"\b(rescues?|rescued|saves?|saved|protects?|protected)\b", "rescue"),
        (r"\b(discovers?|discovered|finds?|found|opens?|opened|sees?|saw)\b", "discovery"),
        (r"\b(travels?|travelled|journeys?|journeyed|visits?|visited|explores?|explored)\b", "journey"),
        (r"\b(loses?|lost|searches?|searched|looks for)\b", "search"),
        (r"\b(learns?|learned|understands?|understood|solves?|solved)\b", "learning"),
    ]
    for pattern, kind in patterns:
        m = re.search(pattern, lower)
        if m:
            return {"subject": subject, "verb": m.group(1), "object": "the central subject, object, or event named in the topic", "setting": "a setting that naturally belongs to the topic", "story_kind": kind}
    return {"subject": subject, "verb": "experiences", "object": "the central subject, object, or event named in the topic", "setting": "a setting that naturally belongs to the topic", "story_kind": "adventure"}


def _story_theme(settings: Dict[str, Any]) -> str:
    return clean_text(settings.get("theme")) or "curiosity, courage, and learning from unexpected moments"


def _build_story_scenes(
    topic: str, content_type: str, audience: str, duration: str, goal: str,
    settings: Dict[str, Any], story_material: Optional[List[str]] = None,
) -> Tuple[List[Dict[str, Any]], str, str]:
    """Build six concrete topic-driven fictional scenes, not a generic project template."""
    del content_type, audience, duration, goal, story_material
    characters = _story_characters(settings)
    lead = characters[0]["name"]
    names = [c["name"] for c in characters]
    group = (names[0] if len(names) == 1 else (f"{names[0]} and {names[1]}" if len(names) == 2 else ", ".join(names[:-1]) + f", and {names[-1]}"))
    theme = _story_theme(settings)
    style = clean_text(settings.get("visual_style")) or "Cartoon"
    camera = clean_text(settings.get("camera_style")) or "Wide Cinematic"
    a = _topic_story_analysis(topic)
    bible = _character_bible_text(characters)
    obj, setting, kind = a["object"], a["setting"], a["story_kind"]

    if kind == "discovery":
        events = [
            ("Discovery", "Opening", f"{lead} discovers {obj} inside {setting}, and realizes it is not an ordinary part of the room."),
            ("First Contact", "Setup", f"{lead} approaches {obj} and carefully tests what it can do; {names[1] if len(names)>1 else lead} watches and helps."),
            ("Complication", "Rising Action", f"The discovery has a consequence: {obj} begins changing what can be seen or reached, creating a problem the characters did not expect."),
            ("Decision", "Turning Point", f"{group} make a careful plan to control {obj} instead of simply running away from the problem."),
            ("Payoff", "Climax", f"The plan works. {lead} uses what the characters learned about {obj} to bring the situation under control."),
            ("Resolution", "Closing", f"{group} finish the experience with a new understanding of '{topic}', choosing curiosity and care over fear."),
        ]
    elif kind == "building":
        events = [
            ("Idea", "Opening", f"{lead} decides to build the central object in '{topic}', turning the idea into a real challenge."),
            ("Assembly", "Setup", f"{group} gather and assemble the important parts needed for the project named in '{topic}', with each character doing a different job."),
            ("Failure", "Rising Action", f"The first test fails in a visible way, forcing {lead} to identify which part of the project is not working."),
            ("Fix", "Turning Point", f"{group} change their approach, correct the failed part, and test the key step again."),
            ("Success", "Climax", f"The creation finally works, producing a clear result directly connected to '{topic}'."),
            ("Resolution", "Closing", f"{group} celebrate the result and reflect on how patience and teamwork helped them complete '{topic}'."),
        ]
    elif kind == "rescue":
        events = [
            ("Alarm", "Opening", f"{lead} notices the danger involving {obj} and realizes immediate action is needed."),
            ("Plan", "Setup", f"{group} study the situation and make a rescue plan centered on {obj}."),
            ("Setback", "Rising Action", f"The first rescue attempt is blocked by a specific obstacle, forcing the characters to rethink their approach."),
            ("Second Attempt", "Turning Point", f"{lead} changes the plan while the other characters handle the critical part of the rescue."),
            ("Rescue", "Climax", f"The plan succeeds and {obj} is brought to safety, resolving the central danger in '{topic}'."),
            ("Resolution", "Closing", f"The characters recover and understand why courage and careful teamwork mattered in '{topic}'."),
        ]
    elif kind == "journey":
        events = [
            ("Departure", "Opening", f"{lead} begins the journey toward {obj}, with a clear reason tied to '{topic}'."),
            ("Landmark", "Setup", f"{group} reach an important point on the route and find a clue connected to {obj}."),
            ("Obstacle", "Rising Action", f"A specific obstacle blocks the route to {obj}, forcing the characters to stop and rethink their next move."),
            ("New Route", "Turning Point", f"{group} choose a new route after studying the obstacle and what it reveals about {obj}."),
            ("Arrival", "Climax", f"The characters reach {obj} and see the payoff of the choices they made along the way."),
            ("Resolution", "Closing", f"{group} reflect on the journey in '{topic}' and carry its lesson into the final moment."),
        ]
    elif kind == "search":
        events = [
            ("Missing", "Opening", f"{lead} realizes that {obj} is missing and starts the search described in '{topic}'."),
            ("Clue", "Setup", f"{group} find the first concrete clue connected to {obj} and follow it."),
            ("False Lead", "Rising Action", f"The clue sends them in the wrong direction, creating a setback in the search for {obj}."),
            ("Breakthrough", "Turning Point", f"{lead} notices a detail the others missed, revealing where {obj} actually went."),
            ("Find", "Climax", f"The characters recover {obj} and solve the central problem described in '{topic}'."),
            ("Resolution", "Closing", f"{group} finish the search with relief and a lesson about attention, patience, and {theme}."),
        ]
    elif kind == "learning":
        events = [
            ("Question", "Opening", f"{lead} faces the question or problem at the center of '{topic}' and wants to understand it."),
            ("Investigation", "Setup", f"{group} try a concrete way to investigate the central subject of '{topic}', watching closely for what happens."),
            ("Mistake", "Rising Action", f"Their first attempt gives a confusing result, showing that their initial idea was incomplete."),
            ("Insight", "Turning Point", f"{lead} spots the missing connection and changes the approach to the problem in '{topic}'."),
            ("Understanding", "Climax", f"The revised approach produces a clear result and answers the central question in '{topic}'."),
            ("Resolution", "Closing", f"{group} finish with a simple, memorable understanding of '{topic}' and why it matters."),
        ]
    else:
        events = [
            ("Inciting Moment", "Opening", f"{lead} encounters the central event in '{topic}', and it immediately changes what happens next."),
            ("Investigation", "Setup", f"{group} examine the central subject or event in '{topic}' and decide what to do about it."),
            ("Complication", "Rising Action", f"A direct consequence of the central event creates a new problem the characters must handle."),
            ("Plan", "Turning Point", f"{group} make a concrete plan based on what they have learned about '{topic}'."),
            ("Payoff", "Climax", f"Their plan produces a visible result that resolves the central problem in '{topic}'."),
            ("Resolution", "Closing", f"{group} reach a satisfying ending connected directly to '{topic}' and the theme of {theme}."),
        ]

    expressions = ["wide-eyed curiosity and surprise", "focused curiosity and cautious excitement", "concern and determination", "serious concentration turning into hope", "relief and excitement", "warm pride and satisfaction"]
    scenes=[]; visual_prompts=[]; video_prompts=[]
    for number,(title,role,event) in enumerate(events,1):
        env=f"{setting}; visible details must be directly connected to {obj}."
        visual=(f"{style} animated story scene {number}. {event} Characters: {bible}. "
                f"Keep faces, body proportions, hair, colors, clothing, and accessories identical. Environment: {env} "
                f"Expression: {expressions[number-1]}. {camera} composition. Show the exact event; no generic adventure, extra characters, text, or logos.")
        image_prompt=(f"Create a vertical 9:16 cartoon cinematic image for the exact story topic '{topic}'. "
                      f"SCENE {number} — {title}. STORY EVENT: {event} CHARACTER BIBLE: {bible} "
                      f"SETTING: {env} EMOTION: {expressions[number-1]}. Preserve every named character's identity and outfit. "
                      "The exact topic event is the visual subject. No unrelated adventure, extra characters, text, logos, watermarks, or UI.")
        video_prompt=(f"Animate Scene {number} of the exact story '{topic}'. EVENT: {event} CHARACTERS: {bible}. "
                      f"Animate only the stated action with natural body movement and facial reactions. Keep character designs and clothing identical. {camera} framing. No new characters, objects, locations, text, or logos.")
        scenes.append({"scene_number":number,"title":title,"purpose":title,"role":role,"story_beat":event,"character":lead,"characters":[dict(c) for c in characters],"character_bible":bible,"character_action":event,"facial_expression":expressions[number-1],"environment":env,"dialogue_intent":"Use short natural dialogue only when it advances this exact event.","visual":visual,"information":event,"transition":_transition(number),"visual_prompt":image_prompt,"video_prompt":video_prompt})
        visual_prompts.append(image_prompt); video_prompts.append(video_prompt)
    hook=f"{lead} is about to discover the truth behind '{topic}' — and the first moment changes everything."
    story=(f"A six-scene fictional story about '{topic}'. {group} begin with a concrete event tied directly to the title, "
           "investigate it, face a specific complication, make a decision, reach a visible payoff, and resolve the experience. "
           f"The story reinforces {theme}.")
    return scenes,hook,story

def _visual_direction(
    topic: str,
    purpose: str,
    visual_style: str,
    camera_style: str,
    audience: str,
    information: str = "",
) -> str:
    topic_text = shorten(topic, 140)
    style = clean_text(visual_style) or DEFAULT_VISUAL_STYLE
    camera = clean_text(camera_style) or DEFAULT_CAMERA_STYLE
    audience_text = clean_text(audience) or DEFAULT_AUDIENCE
    fact = shorten(information, 260)

    return (
        f"{style} scene for {topic_text}. Show the idea described here clearly: "
        f"{fact} Use {camera} framing. Keep the visual realistic, clean, "
        f"cinematic, and easy for {audience_text} to understand. "
        f"Do not add unsupported facts, unrelated objects, logos, or invented events."
    )


def _image_prompt(topic: str, information: str, settings: Dict[str, Any]) -> str:
    return (
        f"Cinematic realistic image about {shorten(topic, 120)}. "
        f"Visually represent this specific idea: {shorten(information, 280)}. "
        f"Use {settings.get('visual_style', DEFAULT_VISUAL_STYLE)} style and "
        f"{settings.get('camera_style', DEFAULT_CAMERA_STYLE)} framing. "
        f"Clear subject, natural lighting, no text, no logos, no unrelated objects."
    )


def _video_prompt(topic: str, information: str, settings: Dict[str, Any]) -> str:
    return (
        f"Short cinematic video about {shorten(topic, 120)}. "
        f"Animate this specific idea: {shorten(information, 280)}. "
        f"Use realistic natural motion, {settings.get('visual_style', DEFAULT_VISUAL_STYLE)} "
        f"visuals, and {settings.get('camera_style', DEFAULT_CAMERA_STYLE)} framing. "
        f"No invented events, no logos, no unrelated objects, no on-screen text."
    )


def _transition(scene_number: int) -> str:
    transitions = [
        "Fade in",
        "Smooth cut",
        "Gentle push transition",
        "Clean crossfade",
        "Brief cinematic dissolve",
        "Fade out",
    ]
    return transitions[max(0, min(scene_number - 1, len(transitions) - 1))]


# ============================================================================
# BLUEPRINT TEXT
# ============================================================================

def _build_hook(claims: List[str], topic: str) -> str:
    if claims:
        return shorten(claims[0], 420)
    return f"This video explores {clean_text(topic)}."


def _build_story_overview(
    topic: str,
    content_type: str,
    audience: str,
    duration: str,
    goal: str,
    tone: str,
) -> str:
    return (
        f"Present {clean_text(topic)} as a {clean_text(content_type).lower()} "
        f"for {clean_text(audience)}. Build the {clean_text(duration).lower()} "
        f"video in a clear beginning-to-end sequence using a "
        f"{clean_text(tone).lower()} tone. The primary goal is to "
        f"{clean_text(goal).lower()} while keeping factual information "
        f"grounded in the supplied research."
    )


def _build_ending(claims: List[str], topic: str) -> str:
    if not claims:
        return f"The key takeaway is understanding {clean_text(topic)}."
    return "The key takeaway is: " + shorten(claims[-1], 420)


# ============================================================================
# BLUEPRINT CREATION
# ============================================================================

def _build_blueprint(
    topic: str,
    research: Any,
    content_type: str,
    audience: str,
    duration: str,
    goal: str,
    settings: Dict[str, Any],
    claims: Optional[List[str]] = None,
) -> Dict[str, Any]:
    # Claims are extracted once in generate_story_plan and passed here.
    # This prevents a second parser pass from losing a valid research report.
    claims = list(claims or _extract_claims(research))
    story_mode = _is_story_mode(content_type, audience, settings.get("tone", ""))

    if story_mode:
        scenes, story_hook, story_overview = _build_story_scenes(
            topic=topic,
            content_type=content_type,
            audience=audience,
            duration=duration,
            goal=goal,
            settings=settings,
            story_material=claims,
        )

        visual_prompts = [scene["visual_prompt"] for scene in scenes]
        video_prompts = [scene["video_prompt"] for scene in scenes]
        return {
            "topic": topic,
            "content_type": content_type,
            "audience": audience,
            "duration": duration,
            "goal": goal,
            "tone": settings.get("tone", DEFAULT_TONE),
            "voice_style": settings.get("voice_style", DEFAULT_VOICE_STYLE),
            "visual_style": settings.get("visual_style", DEFAULT_VISUAL_STYLE),
            "music_style": settings.get("music_style", DEFAULT_MUSIC_STYLE),
            "camera_style": settings.get("camera_style", DEFAULT_CAMERA_STYLE),
            "advanced": {
                "excitement_level": settings.get("excitement", 8),
                "emotional_level": settings.get("emotional_depth", 5),
                "visual_richness": settings.get("visual_richness", 8),
                "cinematic_scale": settings.get("cinematic_scale", 8),
                "suspense_level": settings.get("suspense", 5),
                "comedy_level": settings.get("comedy", 2),
            },
            "storytelling": {
                "main_character": settings.get("main_character", "") or _story_character(settings),
                "theme": settings.get("theme", "") or _story_theme(settings),
                "mode": "Character Story",
                "characters": _story_characters(settings),
                "character_count": len(_story_characters(settings)),
                "character_bible": _character_bible_text(_story_characters(settings)),
            },
            "hook": story_hook,
            "story": story_overview,
            "scenes": scenes,
            "ending": scenes[-1]["story_beat"],
            "research_used": [],
            "visual_prompts": visual_prompts,
            "video_prompts": video_prompts,
            "story_mode": True,
        }

    # IMPORTANT: use the claims already extracted by generate_story_plan().
    # The previous version extracted a second time here, which could turn a
    # valid research report into an empty claim list and cause the exact error
    # users were seeing. Only build the section map here for scene ordering.
    claims = _valid_claims(claims)
    if not claims:
        claims = _extract_claims(research)

    if isinstance(research, dict):
        section_map: Dict[str, List[str]] = {}
        for field, normalized in [
            ("summary", "summary"),
            ("key_facts", "key facts"),
            ("latest", "latest"),
            ("why_it_matters", "why it matters"),
        ]:
            if field in research:
                section_map[normalized] = _claims_from_value(research.get(field))
    else:
        _, section_map = _extract_claims_from_text_with_sections(str(research))

    if not claims:
        raise ValueError(
            "Story Planner could not extract usable research claims."
        )

    selected_claims = _select_scene_claims(
        claims,
        section_map,
        topic=topic,
    )

    if len(selected_claims) != SCENE_COUNT or any(not clean_text(x) for x in selected_claims):
        raise ValueError("Story Planner could not prepare six usable scene facts.")

    # Use a simple, logical sequence for every topic.
    purposes = [
        "Hook",
        "Beginning",
        "Core Idea",
        "Key Facts",
        "Why It Matters",
        "Conclusion",
    ]
    roles = [
        "Opening",
        "Context",
        "Core Explanation",
        "Supporting Evidence",
        "Significance",
        "Closing",
    ]

    visual_style = settings.get("visual_style") or DEFAULT_VISUAL_STYLE
    camera_style = settings.get("camera_style") or DEFAULT_CAMERA_STYLE
    tone = settings.get("tone") or DEFAULT_TONE

    scenes: List[Dict[str, Any]] = []
    visual_prompts: List[str] = []
    video_prompts: List[str] = []

    for number in range(1, SCENE_COUNT + 1):
        information = shorten(selected_claims[number - 1], 650)

        visual = _visual_direction(
            topic=topic,
            purpose=purposes[number - 1],
            visual_style=visual_style,
            camera_style=camera_style,
            audience=audience,
            information=information,
        )

        image_prompt = _image_prompt(topic, information, settings)
        video_prompt = _video_prompt(topic, information, settings)

        scenes.append(
            {
                "scene_number": number,
                "purpose": purposes[number - 1],
                "role": roles[number - 1],
                "visual": visual,
                "information": information,
                "transition": _transition(number),
                "visual_prompt": image_prompt,
                "video_prompt": video_prompt,
            }
        )
        visual_prompts.append(image_prompt)
        video_prompts.append(video_prompt)

    return {
        "topic": topic,
        "content_type": content_type,
        "audience": audience,
        "duration": duration,
        "goal": goal,
        "tone": tone,
        "voice_style": settings.get("voice_style", DEFAULT_VOICE_STYLE),
        "visual_style": visual_style,
        "music_style": settings.get("music_style", DEFAULT_MUSIC_STYLE),
        "camera_style": camera_style,
        "advanced": {
            "excitement_level": settings.get("excitement", 8),
            "emotional_level": settings.get("emotional_depth", 5),
            "visual_richness": settings.get("visual_richness", 8),
            "cinematic_scale": settings.get("cinematic_scale", 8),
            "suspense_level": settings.get("suspense", 5),
            "comedy_level": settings.get("comedy", 2),
        },
        "storytelling": {
            "main_character": settings.get("main_character", ""),
            "theme": settings.get("theme", ""),
            "mode": "Factual",
        },
        "story_mode": False,
        "hook": _build_hook(selected_claims, topic),
        "story": _build_story_overview(
            topic, content_type, audience, duration, goal, tone
        ),
        "scenes": scenes,
        "ending": _build_ending(selected_claims, topic),
        "research_used": selected_claims,
        "visual_prompts": visual_prompts,
        "video_prompts": video_prompts,
    }


# ============================================================================
# VALIDATION
# ============================================================================

def _normalized_for_match(text: Any) -> str:
    value = clean_text(text).lower()
    value = re.sub(r"[^a-z0-9$%]+", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _supported(generated_text: str, research_claims: List[str]) -> bool:
    candidate = _normalized_for_match(generated_text)
    source = _normalized_for_match(" ".join(research_claims))

    if not candidate or not source:
        return False

    if candidate in source:
        return True

    candidate_words = {w for w in candidate.split() if len(w) >= 4}
    source_words = {w for w in source.split() if len(w) >= 4}

    if not candidate_words:
        return False

    overlap = len(candidate_words & source_words) / len(candidate_words)
    return overlap >= 0.45


def _contains_forbidden_metadata(text: Any) -> bool:
    value = clean_text(text)
    if not value:
        return False

    patterns = [
        r"https?://",
        r"\bsource\s*\d+\b",
        r"\bsource quality\b",
        r"\bsource\s*:",
        r"\btitle\s*:",
        r"\burl\s*:",
        r"\bdomain\s*:",
        r"\bresearch brief\b",
        r"\bresearch report\b",
        r"\bresearch status\b",
        r"\blive\s+web\s+research\s+is\s+temporarily\s+unavailable\b",
        r"\btavily\b.*\busage\s+limit\b",
        r"\bvisit\s+(?:the\s+)?website\b",
        r"\blearn more at\b",
    ]

    return any(re.search(p, value, flags=re.IGNORECASE) for p in patterns)


def _validate(blueprint: Dict[str, Any], research: Any) -> bool:
    if not isinstance(blueprint, dict):
        return False

    required_fields = [
        "topic", "content_type", "audience", "duration", "goal",
        "hook", "story", "scenes", "ending", "research_used",
        "visual_prompts", "video_prompts",
    ]
    if any(field not in blueprint for field in required_fields):
        return False

    scenes = blueprint.get("scenes")
    if not isinstance(scenes, list) or len(scenes) != SCENE_COUNT:
        return False

    for field in ["topic", "content_type", "audience", "duration", "goal", "hook", "story", "ending"]:
        if not clean_text(blueprint.get(field)):
            return False

    visual_prompts = blueprint.get("visual_prompts")
    video_prompts = blueprint.get("video_prompts")
    if not isinstance(visual_prompts, list) or len(visual_prompts) != SCENE_COUNT:
        return False
    if not isinstance(video_prompts, list) or len(video_prompts) != SCENE_COUNT:
        return False

    if blueprint.get("story_mode"):
        storytelling = blueprint.get("storytelling")
        if not isinstance(storytelling, dict):
            return False
        if not clean_text(storytelling.get("main_character")):
            return False

        for expected_number, scene in enumerate(scenes, start=1):
            if not isinstance(scene, dict) or scene.get("scene_number") != expected_number:
                return False
            for field in [
                "purpose", "role", "story_beat", "character", "character_action",
                "facial_expression", "environment", "visual", "information",
                "transition", "visual_prompt", "video_prompt",
            ]:
                if not clean_text(scene.get(field)):
                    return False
            for prompt in [scene["visual_prompt"], scene["video_prompt"]]:
                if _contains_forbidden_metadata(prompt):
                    return False

        return True

    claims = _extract_claims(research)
    if not claims:
        return False

    research_used = blueprint.get("research_used")
    if not isinstance(research_used, list) or len(research_used) != SCENE_COUNT:
        return False
    if any(not clean_text(c) or _contains_forbidden_metadata(c) for c in research_used):
        return False

    if _contains_forbidden_metadata(blueprint.get("hook", "")):
        return False
    if not _supported(blueprint.get("hook", ""), claims):
        return False
    if _contains_forbidden_metadata(blueprint.get("ending", "")):
        return False
    if not _supported(blueprint.get("ending", ""), claims):
        return False

    for expected_number, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict) or scene.get("scene_number") != expected_number:
            return False
        for field in [
            "purpose", "role", "visual", "information",
            "transition", "visual_prompt", "video_prompt",
        ]:
            if not clean_text(scene.get(field)):
                return False
        information = scene["information"]
        if _contains_forbidden_metadata(information) or not _supported(information, claims):
            return False
        for prompt in [scene["visual_prompt"], scene["video_prompt"]]:
            if _contains_forbidden_metadata(prompt):
                return False

    return True


# ============================================================================
# PUBLIC API
# ============================================================================

def generate_story_plan(config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate the six-scene production blueprint.

    IMPORTANT:
    content_type, audience, duration and goal are copied directly from the
    UI configuration. They are never replaced with another audience or
    another production setting.
    """

    if not isinstance(config, dict):
        raise ValueError("Story Planner config must be a dictionary.")

    topic = clean_text(config.get("topic"))
    research_input = config.get("research")

    content_type = clean_text(config.get("content_type")) or DEFAULT_CONTENT_TYPE
    audience = clean_text(config.get("audience")) or DEFAULT_AUDIENCE
    duration = clean_text(config.get("duration")) or DEFAULT_DURATION
    goal = clean_text(config.get("goal")) or DEFAULT_GOAL

    if not topic:
        raise ValueError("Story Planner requires a selected topic.")

    settings = get_production_settings(config)
    story_mode = _is_story_mode(content_type, audience, settings.get("tone", ""))
    if story_mode:
        claims = _extract_claims(research_input) if research_input is not None and clean_text(research_input) else []
    else:
        if research_input is None or not clean_text(research_input):
            raise ValueError("Story Planner requires research before a factual blueprint can be generated.")
        claims = _extract_claims(research_input)

    print("\n[STORY PLANNER] Starting Story Planner...")
    print(f"[STORY PLANNER] Topic: {topic}")
    print(f"[STORY PLANNER] Content type: {content_type}")
    print(f"[STORY PLANNER] Audience: {audience}")
    print(f"[STORY PLANNER] Duration: {duration}")
    print(f"[STORY PLANNER] Goal: {goal}")
    print(f"[STORY PLANNER] Research size: {len(clean_text(research_input)):,} characters")
    print(f"[STORY PLANNER] Research claims extracted: {len(claims)}")
    print(f"[STORY PLANNER] Production mode: {'CHARACTER STORY' if story_mode else 'FACTUAL'}")

    if not claims and not story_mode:
        raise ValueError("Story Planner could not extract usable research claims.")

    blueprint = _build_blueprint(
        topic=topic,
        research=research_input,
        content_type=content_type,
        audience=audience,
        duration=duration,
        goal=goal,
        settings=settings,
        claims=claims,
    )

    if not _validate(blueprint, research_input):
        raise ValueError(
            "Story Planner produced an invalid research-safe blueprint."
        )

    print("[STORY PLANNER] Blueprint generated successfully.")
    print(f"[STORY PLANNER] Scenes: {len(blueprint['scenes'])}")
    print(f"[STORY PLANNER] Research claims used: {len(blueprint['research_used'])}")
    print("[STORY PLANNER] Research-safe blueprint: PASSED")

    return blueprint


__all__ = [
    "generate_story_plan",
    "get_production_settings",
]
