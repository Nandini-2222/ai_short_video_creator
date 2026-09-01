"""
Story Planner Agent
-------------------

Production-safe deterministic story planner.

Pipeline:
    Research -> factual claims -> 6-scene blueprint -> Script Generator

Design rules:
    - Research is the source of truth.
    - Research headings are never scene information.
    - Source names, URLs, domains, source quality and status text are ignored.
    - Video angles are ignored as factual claims.
    - Exactly 6 scenes are always returned.
    - Scene information comes only from extracted research claims.
    - Visual descriptions are production directions, not factual claims.
    - No CTA is added.
    - No external LLM is required.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


SCENE_COUNT = 6

DEFAULT_CONTENT_TYPE = "News"
DEFAULT_AUDIENCE = "General Viewers"
DEFAULT_DURATION = "5 Minutes"
DEFAULT_GOAL = "Inform"

DEFAULT_TONE = "Professional"
DEFAULT_VISUAL_STYLE = "Cinematic"
DEFAULT_MUSIC_STYLE = "Cinematic"
DEFAULT_VOICE_STYLE = "Professional"

SCENE_PURPOSES = [
    "Hook",
    "Introduction",
    "Key Facts",
    "Latest Development",
    "Impact",
    "Conclusion",
]


# ============================================================================
# BASIC CLEANING
# ============================================================================

def clean_text(value: Any) -> str:
    """Convert any value into clean plain text."""
    if value is None:
        return ""

    text = str(value)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = text.replace("\t", " ")
    text = text.replace("\u00a0", " ")

    # Markdown links -> visible label
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)

    # Remove URLs
    text = re.sub(r"https?://\S+", "", text, flags=re.IGNORECASE)

    # Remove common markdown formatting
    text = text.replace("**", "")
    text = text.replace("__", "")
    text = text.replace("`", "")

    # Normalize whitespace
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


def clean_multiline_text(value: Any) -> str:
    """Clean text while preserving line boundaries."""
    if value is None:
        return ""

    text = str(value)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = text.replace("\t", " ")
    text = text.replace("\u00a0", " ")

    cleaned_lines: List[str] = []

    for raw_line in text.split("\n"):
        line = raw_line.strip()

        if not line:
            continue

        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        line = re.sub(r"https?://\S+", "", line, flags=re.IGNORECASE)

        line = line.replace("**", "")
        line = line.replace("__", "")
        line = line.replace("`", "")

        line = re.sub(r"[ \t]+", " ", line).strip()

        if line:
            cleaned_lines.append(line)

    return "\n".join(cleaned_lines)


def shorten(text: str, limit: int = 700) -> str:
    """Shorten text without cutting a word in half."""
    text = clean_text(text)

    if len(text) <= limit:
        return text

    shortened = text[:limit].rsplit(" ", 1)[0].strip()
    shortened = shortened.rstrip(".,;:-")

    if not shortened:
        shortened = text[:limit].strip()

    return shortened + "..."


def clean_topic(value: Any) -> str:
    return clean_text(value)


# ============================================================================
# PRODUCTION SETTINGS
# ============================================================================

def get_production_settings(config: Dict[str, Any]) -> Dict[str, Any]:
    """Read optional production settings without changing the public API."""

    advanced = config.get("advanced", {})
    if not isinstance(advanced, dict):
        advanced = {}

    storytelling = config.get("storytelling", {})
    if not isinstance(storytelling, dict):
        storytelling = {}

    camera = config.get("camera_style", ["Wide Cinematic"])

    if isinstance(camera, list):
        camera_items = []

        for item in camera:
            value = clean_text(item)
            if value:
                camera_items.append(value)

        camera = ", ".join(camera_items)

    else:
        camera = clean_text(camera)

    return {
        "tone": clean_text(config.get("tone")) or DEFAULT_TONE,
        "voice_style": (
            clean_text(config.get("voice_style"))
            or DEFAULT_VOICE_STYLE
        ),
        "visual_style": (
            clean_text(config.get("visual_style"))
            or DEFAULT_VISUAL_STYLE
        ),
        "music_style": (
            clean_text(config.get("music_style"))
            or DEFAULT_MUSIC_STYLE
        ),
        "camera_style": camera or "Wide Cinematic",

        "excitement": advanced.get("excitement_level", 8),
        "emotional_depth": advanced.get("emotional_level", 5),
        "visual_richness": advanced.get("visual_richness", 8),
        "cinematic_scale": advanced.get("cinematic_scale", 8),
        "suspense": advanced.get("suspense_level", 5),
        "comedy": advanced.get("comedy_level", 2),

        "main_character": clean_text(
            storytelling.get("main_character", "")
        ),
        "theme": clean_text(
            storytelling.get("theme", "")
        ),
    }


# ============================================================================
# RESEARCH HEADING DETECTION
# ============================================================================

def _header(line: str) -> str:
    """
    Normalize a research heading.

    Examples:
        '# Summary' -> 'summary'
        '## Key Facts' -> 'key facts'
        '1. Sources' -> 'sources'
    """

    line = clean_text(line)

    # Remove markdown heading symbols
    line = re.sub(r"^#+\s*", "", line)

    # Remove numbered heading prefixes
    line = re.sub(r"^\d+[\.)]\s*", "", line)

    return line.rstrip(":").strip().lower()


def _is_section_heading(line: str, names: set[str]) -> bool:
    return _header(line) in names


def _is_source_heading(line: str) -> bool:
    return _is_section_heading(
        line,
        {
            "key sources",
            "key source",
            "sources",
            "source",
            "references",
            "citations",
            "bibliography",
            "key sources:",
            "sources:",
        },
    )


def _is_video_angle_heading(line: str) -> bool:
    return _is_section_heading(
        line,
        {
            "video angles",
            "video angle",
            "content angles",
            "content angle",
        },
    )


def _is_status_heading(line: str) -> bool:
    return _is_section_heading(
        line,
        {
            "research status",
            "status",
        },
    )


def _is_research_header(line: str) -> bool:
    """
    Research report headings that must NEVER become factual claims.
    """

    return _is_section_heading(
        line,
        {
            "research brief",
            "research report",
            "research",
            "topic",
            "summary",
            "key facts",
            "latest",
            "why it matters",
            "key sources",
            "sources",
            "video angles",
            "research status",
            "status",
        },
    )


# ============================================================================
# METADATA FILTERING
# ============================================================================

def _is_metadata(line: str) -> bool:
    """Return True when a line is source/report metadata."""

    text = clean_text(line)

    if not text:
        return True

    # URLs
    if re.search(r"https?://", text, flags=re.IGNORECASE):
        return True

    # Common metadata labels
    if re.match(
        r"^(title|url|domain|source quality|quality|"
        r"source|published|publication|date|author)\s*:",
        text,
        flags=re.IGNORECASE,
    ):
        return True

    # Source quality appearing anywhere
    if "source quality" in text.lower():
        return True

    return False


def _strip_metadata(text: str) -> str:
    """
    Remove source annotations that sometimes appear inside factual text.
    """

    text = clean_text(text)

    # Source Quality: 129.5
    text = re.sub(
        r"\s*(?:source\s*quality|quality)\s*:\s*"
        r"[0-9]+(?:\.[0-9]+)?",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # (Source 1), (Source 1, Source 2)
    text = re.sub(
        r"\s*\(?\s*source\s*\d+"
        r"(?:\s*,\s*source\s*\d+)*\s*\)?",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # (SOURCE 1, SOURCE 2)
    text = re.sub(
        r"\s+\((?:source|sources)\s*[^)]*\)",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # [Source 1]
    text = re.sub(
        r"\s*\[\s*source\s*\d+(?:\s*,\s*source\s*\d+)*\s*\]",
        "",
        text,
        flags=re.IGNORECASE,
    )

    return clean_text(text)


def _repair_copy_errors(text: str) -> str:
    """
    Repair common formatting errors from copied research.

    Example:
        66 million -> $66 million is NOT changed.
        1 billion -> $1 billion is repaired because source reports
        occasionally lose the currency symbol.
    """

    text = _strip_metadata(text)

    # Repair missing currency symbols only for financial quantities.
    text = re.sub(
        r"(?<![\w$])"
        r"([0-9]+(?:\.[0-9]+)?)\s+"
        r"(billion|million|thousand)\b",
        r"$\1 \2",
        text,
        flags=re.IGNORECASE,
    )

    # Repair percentage ranges.
    text = re.sub(
        r"(\d+)\s*-\s*(\d+)\s*%",
        r"\1-\2%",
        text,
    )

    return clean_text(text)


# ============================================================================
# SENTENCE EXTRACTION
# ============================================================================

def _split_sentences(text: str) -> List[str]:
    """
    Convert research paragraphs/list items into factual sentences.
    """

    output: List[str] = []

    cleaned = clean_multiline_text(text)

    if not cleaned:
        return output

    for raw_line in cleaned.split("\n"):
        line = raw_line.strip()

        if not line:
            continue

        # Remove bullet / numbered prefixes
        line = re.sub(
            r"^\s*(?:\d+[\.)]|[-•*])\s*",
            "",
            line,
        )

        line = _repair_copy_errors(line)

        if not line:
            continue

        if _is_metadata(line):
            continue

        # Split normal sentences.
        parts = re.split(
            r"(?<=[.!?])\s+",
            line,
        )

        for part in parts:
            part = _repair_copy_errors(part).strip()

            if not part:
                continue

            if len(part) < 15:
                continue

            if _is_metadata(part):
                continue

            # Avoid raw headings
            if _is_research_header(part):
                continue

            if not part.endswith((".", "!", "?")):
                part += "."

            output.append(part)

    return output


def _split_list_claim(sentence: str) -> List[str]:
    """
    Split simple list-style factual claims.

    Example:
        "Updates include faster models, creative tools, and satellites."

    becomes:
        "Updates include faster models."
        "Updates include creative tools."
        "Updates include satellites."
    """

    sentence = clean_text(sentence)

    match = re.match(
        r"^(.*?\b"
        r"(?:includes|include|contains|contain|"
        r"covers|cover|features|feature))\s+(.+)$",
        sentence,
        flags=re.IGNORECASE,
    )

    if not match:
        return []

    prefix = clean_text(match.group(1))
    items_text = clean_text(match.group(2))

    if "," not in items_text:
        return []

    items_text = re.sub(
        r",?\s+and\s+",
        ", ",
        items_text,
        flags=re.IGNORECASE,
    )

    items = [
        clean_text(item).rstrip(".")
        for item in items_text.split(",")
        if clean_text(item)
    ]

    if not 2 <= len(items) <= 8:
        return []

    result = []

    for item in items:
        if len(item) >= 3:
            result.append(
                f"{prefix} {item}."
            )

    return result


def _dedupe(claims: List[str]) -> List[str]:
    """Remove duplicate factual claims while preserving order."""

    output: List[str] = []
    seen: set[str] = set()

    for claim in claims:
        claim = _repair_copy_errors(claim)

        if not claim:
            continue

        if not claim.endswith((".", "!", "?")):
            claim += "."

        key = re.sub(
            r"\s+",
            " ",
            claim.lower(),
        ).strip()

        if key in seen:
            continue

        seen.add(key)
        output.append(claim)

    return output


# ============================================================================
# RESEARCH CLAIM EXTRACTION
# ============================================================================

def _claims_from_value(value: Any) -> List[str]:
    """
    Extract factual sentences from one research field.
    """

    if value is None:
        return []

    if isinstance(value, list):
        claims: List[str] = []

        for item in value:
            claims.extend(
                _claims_from_value(item)
            )

        return claims

    text = clean_multiline_text(value)

    if not text:
        return []

    claims: List[str] = []

    for sentence in _split_sentences(text):

        split_claims = _split_list_claim(sentence)

        if split_claims:
            claims.extend(split_claims)
        else:
            claims.append(sentence)

    return claims


def _extract_claims_from_dict(research: Dict[str, Any]) -> List[str]:
    """
    Extract claims from structured research dictionaries.

    Supported fields:
        summary
        key_facts
        latest
        why_it_matters

    Other fields such as:
        topic
        sources
        key_sources
        video_angles
        research_status

    are intentionally ignored.
    """

    claims: List[str] = []

    factual_fields = [
        "summary",
        "key_facts",
        "latest",
        "why_it_matters",
    ]

    for field in factual_fields:
        if field not in research:
            continue

        claims.extend(
            _claims_from_value(
                research.get(field)
            )
        )

    return _dedupe(claims)


def _extract_claims_from_text(research: str) -> List[str]:
    """
    Extract factual claims from a complete research report.

    Only these sections are accepted:

        Summary
        Key Facts
        Latest
        Why It Matters

    Source sections and report metadata are excluded.
    """

    text = clean_multiline_text(research)

    if not text:
        return []

    factual_sections = {
        "summary",
        "key facts",
        "latest",
        "why it matters",
    }

    claims: List[str] = []

    current_section: Optional[str] = None

    for raw_line in text.split("\n"):
        line = raw_line.strip()

        if not line:
            continue

        normalized = _header(line)

        # ------------------------------------------------------------
        # Start factual section
        # ------------------------------------------------------------

        if normalized in factual_sections:
            current_section = normalized
            continue

        # ------------------------------------------------------------
        # Stop factual extraction when source/angle/status begins
        # ------------------------------------------------------------

        if (
            _is_source_heading(line)
            or _is_video_angle_heading(line)
            or _is_status_heading(line)
        ):
            current_section = None
            continue

        # ------------------------------------------------------------
        # Report metadata
        # ------------------------------------------------------------

        if normalized in {
            "research brief",
            "research report",
            "research",
            "topic",
        }:
            continue

        # ------------------------------------------------------------
        # Ignore everything outside factual sections
        # ------------------------------------------------------------

        if current_section is None:
            continue

        # ------------------------------------------------------------
        # Ignore metadata
        # ------------------------------------------------------------

        if _is_metadata(line):
            continue

        # ------------------------------------------------------------
        # Remove bullets/numbers
        # ------------------------------------------------------------

        line = re.sub(
            r"^\s*(?:\d+[\.)]|[-•*])\s*",
            "",
            line,
        )

        line = _repair_copy_errors(line)

        if not line:
            continue

        # ------------------------------------------------------------
        # Extract sentences
        # ------------------------------------------------------------

        sentences = _split_sentences(line)

        for sentence in sentences:

            if _is_research_header(sentence):
                continue

            split_claims = _split_list_claim(sentence)

            if split_claims:
                claims.extend(split_claims)
            else:
                claims.append(sentence)

    return _dedupe(claims)


def _extract_claims(research: Any) -> List[str]:
    """
    Main research extraction function.

    Handles both:
        1. structured dictionaries
        2. complete research-report strings
    """

    if isinstance(research, dict):
        claims = _extract_claims_from_dict(research)

        # Some application versions may store the complete report
        # under one of these fields.
        if not claims:
            for fallback_key in (
                "research",
                "content",
                "report",
                "text",
                "raw_text",
            ):
                fallback_value = research.get(
                    fallback_key
                )

                if isinstance(fallback_value, str):
                    claims = _extract_claims_from_text(
                        fallback_value
                    )

                    if claims:
                        break

        return _dedupe(claims)

    return _extract_claims_from_text(
        str(research)
    )


# ============================================================================
# SCENE HELPERS
# ============================================================================

def _claim_for_scene(
    claims: List[str],
    scene_number: int,
) -> str:
    """
    Select a factual claim for a scene.

    If fewer than 6 claims exist, repeat the final supported
    claim rather than inventing information.
    """

    if not claims:
        return ""

    index = scene_number - 1

    if index < len(claims):
        return claims[index]

    return claims[-1]


def _visual(
    topic: str,
    purpose: str,
    style: str,
    camera: str,
) -> str:
    """
    Create production-only visual directions.

    These descriptions do not add factual claims.
    """

    topic_text = shorten(
        topic,
        140,
    )

    style_text = (
        clean_text(style)
        or DEFAULT_VISUAL_STYLE
    )

    camera_text = (
        clean_text(camera)
        or "Wide Cinematic"
    )

    templates = {
        "Hook": (
            f"{style_text} opening visual establishing "
            f"the topic: {topic_text}; "
            f"{camera_text} framing, strong subject "
            f"separation, clean composition."
        ),

        "Introduction": (
            f"{style_text} establishing visual for "
            f"the topic: {topic_text}; "
            f"show relevant context without adding "
            f"unsupported factual details."
        ),

        "Key Facts": (
            f"{style_text} information-focused visual "
            f"for the topic: {topic_text}; "
            f"use clean graphics, diagrams, screens, "
            f"or supporting imagery to illustrate "
            f"the research claim."
        ),

        "Latest Development": (
            f"{style_text} update-focused visual for "
            f"the topic: {topic_text}; "
            f"use contextual imagery without inventing "
            f"events or unsupported details."
        ),

        "Impact": (
            f"{style_text} explanatory visual for "
            f"the topic: {topic_text}; "
            f"show the real-world context of the "
            f"supplied research without adding "
            f"unsupported outcomes."
        ),

        "Conclusion": (
            f"{style_text} closing visual returning "
            f"attention to the topic: {topic_text}; "
            f"calm, memorable final composition."
        ),
    }

    return templates[purpose]


def _transition(scene_number: int) -> str:
    transitions = [
        "Fade in",
        "Smooth cut",
        "Gentle push transition",
        "Clean crossfade",
        "Brief cinematic dissolve",
        "Fade out",
    ]

    return transitions[
        scene_number - 1
    ]


# ============================================================================
# HOOK / ENDING
# ============================================================================

def _build_hook(
    claims: List[str],
    topic: str,
) -> str:
    """
    Build a factual hook.

    Never use:
        Research Brief
        Topic
        Sources
        Research Status
    """

    if not claims:
        return (
            f"This video explores "
            f"{clean_topic(topic)}."
        )

    return shorten(
        claims[0],
        420,
    )


def _build_ending(
    claims: List[str],
    topic: str,
) -> str:
    """
    Build a simple factual ending.

    No CTA.
    No source metadata.
    """

    if not claims:
        return (
            f"The key takeaway is "
            f"{clean_topic(topic)}."
        )

    return (
        "The key takeaway is: "
        + shorten(
            claims[-1],
            400,
        )
    )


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
) -> Dict[str, Any]:

    claims = _extract_claims(
        research
    )

    visual_style = (
        settings.get("visual_style")
        or DEFAULT_VISUAL_STYLE
    )

    camera_style = (
        settings.get("camera_style")
        or "Wide Cinematic"
    )

    scenes: List[Dict[str, Any]] = []

    for number, purpose in enumerate(
        SCENE_PURPOSES,
        start=1,
    ):

        information = _claim_for_scene(
            claims,
            number,
        )

        if not information:
            information = (
                "Use only the supplied research "
                "for this scene."
            )

        scenes.append(
            {
                "scene": number,
                "purpose": purpose,

                "visuals": _visual(
                    topic=topic,
                    purpose=purpose,
                    style=visual_style,
                    camera=camera_style,
                ),

                "information": shorten(
                    information,
                    700,
                ),

                "transition": _transition(
                    number
                ),
            }
        )

    return {
        "topic": topic,
        "content_type": content_type,
        "audience": audience,
        "duration": duration,
        "goal": goal,

        "hook": _build_hook(
            claims,
            topic,
        ),

        "story": (
            f"Present {topic} as a clear "
            f"{content_type.lower()} for "
            f"{audience}. Organize the supplied "
            f"research into a logical sequence "
            f"and keep factual statements "
            f"grounded in that research."
        ),

        "scenes": scenes,

        "ending": _build_ending(
            claims,
            topic,
        ),

        "research_used": " ".join(
            claims
        ),
    }


# ============================================================================
# VALIDATION
# ============================================================================

def _normalise_for_matching(
    text: str,
) -> str:

    return re.sub(
        r"[^a-z0-9$%]+",
        " ",
        clean_text(text).lower(),
    ).strip()


def _supported(
    information: str,
    research: str,
) -> bool:
    """
    Check that generated factual text is supported
    by extracted research claims.
    """

    candidate = _normalise_for_matching(
        information
    )

    source = _normalise_for_matching(
        research
    )

    if not candidate or not source:
        return False

    # Exact support
    if candidate in source:
        return True

    candidate_words = {
        word
        for word in candidate.split()
        if len(word) >= 4
    }

    source_words = {
        word
        for word in source.split()
        if len(word) >= 4
    }

    if not candidate_words:
        return False

    overlap = (
        len(
            candidate_words
            & source_words
        )
        / len(candidate_words)
    )

    return overlap >= 0.45


def _contains_forbidden_metadata(
    text: str,
) -> bool:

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

        r"^research brief\b",
        r"^research report\b",
        r"^research status\b",

        r"\bvisit\s+(?:the\s+)?"
        r"(?:website|site)\b",

        r"\blearn more at\b",
    ]

    return any(
        re.search(
            pattern,
            value,
            flags=re.IGNORECASE,
        )
        for pattern in patterns
    )


def _validate(
    blueprint: Dict[str, Any],
    research: Any,
) -> bool:

    required = [
        "topic",
        "content_type",
        "audience",
        "duration",
        "goal",
        "hook",
        "story",
        "scenes",
        "ending",
        "research_used",
    ]

    if not isinstance(
        blueprint,
        dict,
    ):
        return False

    # ------------------------------------------------------------
    # Required fields
    # ------------------------------------------------------------

    for field in required:
        if field not in blueprint:
            return False

    # ------------------------------------------------------------
    # Exactly 6 scenes
    # ------------------------------------------------------------

    scenes = blueprint.get(
        "scenes"
    )

    if not isinstance(
        scenes,
        list,
    ):
        return False

    if len(scenes) != SCENE_COUNT:
        return False

    # ------------------------------------------------------------
    # Claims
    # ------------------------------------------------------------

    claims = _extract_claims(
        research
    )

    if not claims:
        return False

    claim_text = " ".join(
        claims
    )

    # ------------------------------------------------------------
    # Hook / ending / research_used
    # ------------------------------------------------------------

    for field in (
        "hook",
        "ending",
        "research_used",
    ):

        value = blueprint.get(
            field
        )

        if not clean_text(value):
            return False

        if _contains_forbidden_metadata(
            value
        ):
            return False

    # Hook must be research-supported.
    if not _supported(
        blueprint["hook"],
        claim_text,
    ):
        return False

    # Ending must be research-supported.
    if not _supported(
        blueprint["ending"],
        claim_text,
    ):
        return False

    # ------------------------------------------------------------
    # Scene validation
    # ------------------------------------------------------------

    for expected_number, scene in enumerate(
        scenes,
        start=1,
    ):

        if not isinstance(
            scene,
            dict,
        ):
            return False

        if scene.get(
            "scene"
        ) != expected_number:
            return False

        for field in (
            "purpose",
            "visuals",
            "information",
            "transition",
        ):

            if not clean_text(
                scene.get(field)
            ):
                return False

        # No source metadata in scene information.
        if _contains_forbidden_metadata(
            scene["information"]
        ):
            return False

        # No source metadata in visuals.
        if _contains_forbidden_metadata(
            scene["visuals"]
        ):
            return False

        # Scene factual information must be
        # supported by research.
        if not _supported(
            scene["information"],
            claim_text,
        ):
            return False

    return True


# ============================================================================
# PUBLIC API
# ============================================================================

def generate_story_plan(
    config: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Generate the production blueprint.

    Required:
        topic
        research
        content_type
        audience
        duration
        goal

    Optional:
        tone
        voice_style
        visual_style
        music_style
        camera_style
        advanced
        storytelling
    """

    if not isinstance(
        config,
        dict,
    ):
        raise ValueError(
            "Story Planner config must be a dictionary."
        )

    # ------------------------------------------------------------
    # Required input
    # ------------------------------------------------------------

    topic = clean_topic(
        config.get("topic")
    )

    research_input = config.get(
        "research"
    )

    content_type = (
        clean_text(
            config.get("content_type")
        )
        or DEFAULT_CONTENT_TYPE
    )

    audience = (
        clean_text(
            config.get("audience")
        )
        or DEFAULT_AUDIENCE
    )

    duration = (
        clean_text(
            config.get("duration")
        )
        or DEFAULT_DURATION
    )

    goal = (
        clean_text(
            config.get("goal")
        )
        or DEFAULT_GOAL
    )

    # ------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------

    if not topic:
        raise ValueError(
            "Story Planner requires a selected topic."
        )

    if research_input is None:
        raise ValueError(
            "Story Planner requires research before "
            "a blueprint can be generated."
        )

    # ------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------

    settings = get_production_settings(
        config
    )

    # ------------------------------------------------------------
    # Extract claims
    # ------------------------------------------------------------

    claims = _extract_claims(
        research_input
    )

    print(
        "\n[STORY PLANNER] Starting Story Planner..."
    )

    print(
        f"[STORY PLANNER] Topic: {topic}"
    )

    print(
        f"[STORY PLANNER] Content type: "
        f"{content_type}"
    )

    print(
        f"[STORY PLANNER] Audience: "
        f"{audience}"
    )

    print(
        f"[STORY PLANNER] Duration: "
        f"{duration}"
    )

    # Calculate research size safely.
    research_for_size = clean_text(
        research_input
    )

    print(
        f"[STORY PLANNER] Research size: "
        f"{len(research_for_size):,} characters"
    )

    print(
        f"[STORY PLANNER] Research claims extracted: "
        f"{len(claims)}"
    )

    if not claims:
        raise ValueError(
            "Story Planner could not extract usable "
            "research claims."
        )

    # ------------------------------------------------------------
    # Build blueprint
    # ------------------------------------------------------------

    blueprint = _build_blueprint(
        topic=topic,
        research=research_input,
        content_type=content_type,
        audience=audience,
        duration=duration,
        goal=goal,
        settings=settings,
    )

    # ------------------------------------------------------------
    # Validate blueprint
    # ------------------------------------------------------------

    if not _validate(
        blueprint,
        research_input,
    ):
        raise ValueError(
            "Story Planner produced an invalid "
            "research-safe blueprint."
        )

    # ------------------------------------------------------------
    # Success logs
    # ------------------------------------------------------------

    print(
        "[STORY PLANNER] Blueprint generated successfully."
    )

    print(
        f"[STORY PLANNER] Scenes: "
        f"{len(blueprint['scenes'])}"
    )

    print(
        f"[STORY PLANNER] Research claims used: "
        f"{len(claims)}"
    )

    print(
        "[STORY PLANNER] Research-safe blueprint: PASSED"
    )

    return blueprint


__all__ = [
    "generate_story_plan",
    "get_production_settings",
]