"""
Story Planner Agent
===================

Production-safe Story Planner for AI Creator Studio.

DESIGN GOALS
------------
1. Research is the single source of truth for factual information.
2. Never copy research-report headings into scenes.
3. Never copy source URLs, domains, source quality, or research-status
   metadata into the production blueprint.
4. Never invent facts.
5. Always return exactly 6 production scenes.
6. Keep the existing public API:

       generate_story_plan(config: dict) -> dict

7. Preserve the production settings used by the existing Story Planner UI.
8. Produce a clean blueprint suitable for the Script Agent.

This implementation intentionally does NOT use the local LLM for factual
planning. A small local model can introduce unsupported claims, repeat
metadata, or turn headings into scene information. The planner therefore
extracts and organizes research deterministically.
"""

import re
from typing import Any, Dict, List


# ============================================================
# CONSTANTS
# ============================================================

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


# ============================================================
# BASIC TEXT UTILITIES
# ============================================================

def clean_text(value: Any) -> str:
    """
    Normalize text while preserving normal word boundaries.
    """

    if value is None:
        return ""

    text = str(value)

    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")
    text = text.replace("\t", " ")

    # Repair common spacing corruption such as:
    # "newtechnology" -> "new technology"
    text = re.sub(
        r"(?<=[a-z])(?=[A-Z])",
        " ",
        text,
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    )

    return text.strip()


def clean_topic(value: Any) -> str:
    """
    Clean topic text.
    """

    return clean_text(value)


def shorten(
    text: str,
    limit: int = 700,
) -> str:
    """
    Safely shorten text at a word boundary.
    """

    text = clean_text(text)

    if len(text) <= limit:
        return text

    shortened = text[:limit].rsplit(" ", 1)[0].strip()

    if not shortened:
        return text[:limit].strip()

    return shortened + "..."


def normalize_spaces(text: str) -> str:
    """
    Normalize whitespace only.
    """

    return re.sub(
        r"\s+",
        " ",
        clean_text(text),
    ).strip()


def normalize_for_match(text: str) -> str:
    """
    Normalize text for comparisons.
    """

    text = clean_text(text)

    text = re.sub(
        r"[^a-z0-9$%.-]+",
        " ",
        text.lower(),
    )

    return re.sub(
        r"\s+",
        " ",
        text,
    ).strip()


# ============================================================
# PRODUCTION SETTINGS
# ============================================================

def get_production_settings(
    config: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Read optional presentation settings from the UI.

    These settings affect visuals/presentation only.
    They never create factual claims.
    """

    advanced = config.get(
        "advanced",
        {},
    )

    if not isinstance(
        advanced,
        dict,
    ):
        advanced = {}

    storytelling = config.get(
        "storytelling",
        {},
    )

    if not isinstance(
        storytelling,
        dict,
    ):
        storytelling = {}

    camera_style = config.get(
        "camera_style",
        ["Wide Cinematic"],
    )

    if isinstance(
        camera_style,
        list,
    ):
        camera_style = ", ".join(
            clean_text(item)
            for item in camera_style
            if clean_text(item)
        )
    else:
        camera_style = clean_text(
            camera_style
        )

    return {
        "tone": (
            clean_text(
                config.get(
                    "tone",
                    DEFAULT_TONE,
                )
            )
            or DEFAULT_TONE
        ),

        "voice_style": (
            clean_text(
                config.get(
                    "voice_style",
                    DEFAULT_VOICE_STYLE,
                )
            )
            or DEFAULT_VOICE_STYLE
        ),

        "visual_style": (
            clean_text(
                config.get(
                    "visual_style",
                    DEFAULT_VISUAL_STYLE,
                )
            )
            or DEFAULT_VISUAL_STYLE
        ),

        "music_style": (
            clean_text(
                config.get(
                    "music_style",
                    DEFAULT_MUSIC_STYLE,
                )
            )
            or DEFAULT_MUSIC_STYLE
        ),

        "camera_style": (
            camera_style
            or "Wide Cinematic"
        ),

        "excitement": advanced.get(
            "excitement_level",
            8,
        ),

        "emotional_depth": advanced.get(
            "emotional_level",
            5,
        ),

        "visual_richness": advanced.get(
            "visual_richness",
            8,
        ),

        "cinematic_scale": advanced.get(
            "cinematic_scale",
            8,
        ),

        "suspense": advanced.get(
            "suspense_level",
            5,
        ),

        "comedy": advanced.get(
            "comedy_level",
            2,
        ),

        "main_character": clean_text(
            storytelling.get(
                "main_character",
                "",
            )
        ),

        "theme": clean_text(
            storytelling.get(
                "theme",
                "",
            )
        ),
    }


# ============================================================
# RESEARCH CLEANING
# ============================================================

def _strip_markdown(text: str) -> str:
    """
    Remove presentation markdown while preserving content.
    """

    text = re.sub(
        r"\*\*(.*?)\*\*",
        r"\1",
        text,
    )

    text = re.sub(
        r"__(.*?)__",
        r"\1",
        text,
    )

    text = re.sub(
        r"`([^`]*)`",
        r"\1",
        text,
    )

    text = re.sub(
        r"\[([^\]]+)\]\([^)]+\)",
        r"\1",
        text,
    )

    text = text.replace(
        "###",
        "",
    )

    text = text.replace(
        "##",
        "",
    )

    text = text.replace(
        "#",
        "",
    )

    return clean_text(text)


def _is_heading(line: str) -> bool:
    """
    Detect research-report headings, including headings followed by
    punctuation such as "Research Brief." or "Research Status:".
    """

    normalized = _strip_markdown(line).strip().lower()
    normalized = re.sub(r"[:\\-–—.!]+$", "", normalized).strip()

    headings = {
        "research brief",
        "summary",
        "key facts",
        "latest",
        "why it matters",
        "video angles",
        "key sources",
        "sources",
        "source",
        "research status",
        "research",
        "topic",
    }

    return normalized in headings


def _is_metadata_line(line: str) -> bool:
    """
    Detect source/report metadata that should never become
    scene information.
    """

    normalized = clean_text(
        line
    ).lower()

    metadata_patterns = [
        r"^domain\s*:",
        r"^url\s*:",
        r"^source quality\s*:",
        r"^source\s*:",
        r"^published\s*:",
        r"^research status\s*:",
        r"^ai synthesis was unavailable",
        r"^web research completed successfully",
        r"^details\s*:$",
    ]

    for pattern in metadata_patterns:
        if re.search(
            pattern,
            normalized,
        ):
            return True

    return False


def _remove_research_report_noise(
    research: str,
) -> str:
    """
    Remove research-report presentation/metadata while preserving the
    actual factual content.

    Important:
    - Summary / Key Facts / Latest / Why It Matters are retained.
    - Key Sources are parsed specially: source titles, domains and URLs
      are discarded, but the text after "Details:" is retained.
    - Research Status and AI-synthesis messages are discarded.
    - Report headings never become claims.
    """

    if not research:
        return ""

    text = research.replace("\\r\\n", "\\n").replace("\\r", "\\n")
    lines = text.split("\\n")

    cleaned_lines: List[str] = []
    current_section = ""

    ignored_sections = {
        "sources",
        "source",
        "video angles",
        "research status",
    }

    active_sections = {
        "summary",
        "key facts",
        "latest",
        "why it matters",
        "key sources",
    }

    def heading_name(value: str) -> str:
        value = _strip_markdown(value).strip().lower()
        value = re.sub(r"[:\\-–—.!]+$", "", value).strip()
        return value

    def extract_inline_details(value: str) -> str:
        """
        If a source record contains:
            Title Domain: ... URL: ... Details: actual facts
        return only the actual facts.
        """
        match = re.search(r"\\bdetails\\s*:\\s*(.*)$", value, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return ""

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue

        stripped = _strip_markdown(line).strip()
        if not stripped:
            continue

        heading = heading_name(stripped)

        # Exact report headings.
        if _is_heading(stripped):
            if heading in ignored_sections:
                current_section = heading
            elif heading in active_sections:
                current_section = heading
            else:
                current_section = ""
            continue

        # Headings with punctuation plus extra text, e.g.
        # "Research Brief. Why Do Dinosaurs Become Extinct?"
        if re.match(r"^research\\s+brief(?:[.:]|\\s*$)", stripped, re.IGNORECASE):
            current_section = ""
            continue

        if re.match(r"^research\\s+status(?:[.:]|\\s*$)", stripped, re.IGNORECASE):
            current_section = "research status"
            continue

        # Source sections need special handling.
        if current_section == "key sources":
            details = extract_inline_details(stripped)

            if details:
                stripped = details
            else:
                # A source title / "Domain:" / "URL:" line is metadata.
                # If a later line contains Details:, that later line will
                # be retained.
                if (
                    re.match(r"^domain\\s*:", stripped, re.IGNORECASE)
                    or re.match(r"^url\\s*:", stripped, re.IGNORECASE)
                    or re.match(r"^source\\s*:", stripped, re.IGNORECASE)
                    or re.match(r"^published\\s*:", stripped, re.IGNORECASE)
                    or re.match(r"^details\\s*:$", stripped, re.IGNORECASE)
                    or re.match(r"^\\d+\\s*[.)]\\s*", stripped)
                ):
                    continue

                # Standalone source-title lines are not factual claims.
                # Keep only lines that clearly look like continuation text,
                # not a publication title.
                continue

        if current_section in ignored_sections:
            continue

        # Drop metadata even when it appears inside an otherwise useful line.
        if _is_metadata_line(stripped):
            continue

        # Drop report-status phrases wherever they occur.
        stripped = re.sub(
            r"\\bweb research completed successfully\\.?\\s*",
            "",
            stripped,
            flags=re.IGNORECASE,
        )
        stripped = re.sub(
            r"\\bai synthesis was unavailable\\.?\\s*",
            "",
            stripped,
            flags=re.IGNORECASE,
        )

        # Remove URLs.
        stripped = re.sub(
            r"https?://\\S+",
            "",
            stripped,
            flags=re.IGNORECASE,
        )

        # Remove inline source metadata labels.
        stripped = re.sub(
            r"\\b(?:domain|url|source quality|published)\\s*:\\s*[^.]+\\.?",
            "",
            stripped,
            flags=re.IGNORECASE,
        )

        # Remove source labels such as "(SOURCE 1, SOURCE 2)".
        stripped = re.sub(
            r"\\s*\\(\\s*SOURCE[^)]*\\)\\s*",
            " ",
            stripped,
            flags=re.IGNORECASE,
        )

        # Remove markdown bullets/numbers.
        stripped = re.sub(
            r"^\\s*(?:[-•*]|\\d+[.)])\\s*",
            "",
            stripped,
        )

        stripped = clean_text(stripped)

        if len(stripped) < 15:
            continue

        cleaned_lines.append(stripped)

    return "\\n".join(cleaned_lines)


# ============================================================
# SENTENCE EXTRACTION
# ============================================================

def _split_sentences(
    text: str,
) -> List[str]:
    """
    Split cleaned research into factual units.
    """

    text = clean_text(
        text
    )

    if not text:
        return []

    # Turn bullets / numbered items into separators.
    text = re.sub(
        r"(?:^|\s)(?:\d+[\.\)]|[-•*])\s+",
        " | ",
        text,
    )

    # Normalize common separators.
    text = text.replace(
        " — ",
        ". ",
    )

    text = text.replace(
        " – ",
        ". ",
    )

    parts = re.split(
        r"(?<=[.!?])\s+|\s*\|\s*",
        text,
    )

    results: List[str] = []

    for part in parts:
        part = _strip_markdown(
            part
        )

        part = re.sub(
            r"\s*\(\s*SOURCE[^)]*\)",
            "",
            part,
            flags=re.IGNORECASE,
        )

        part = clean_text(
            part
        )

        if not part:
            continue

        if len(part) < 20:
            continue

        if _is_heading(part):
            continue

        if _is_metadata_line(part):
            continue

        # Ignore source URLs.
        if re.search(
            r"https?://",
            part,
            flags=re.IGNORECASE,
        ):
            # If the sentence contains useful text before a URL,
            # remove the URL rather than throwing away the whole sentence.
            part = re.sub(
                r"https?://\S+",
                "",
                part,
                flags=re.IGNORECASE,
            )

            part = clean_text(
                part
            )

        if len(part) < 20:
            continue

        results.append(
            part.rstrip(". ") + "."
        )

    return results


# ============================================================
# CLAIM EXTRACTION
# ============================================================

def _split_list_claim(
    sentence: str,
) -> List[str]:
    """
    Split clear 'includes / contains / covers' lists.

    Example:
        "The research includes predictive analytics,
         automated cooling, dynamic workload distribution,
         and energy storage."

    becomes four factual claims.
    """

    match = re.search(
        r"^(.*?\b(?:includes|include|contains|contain|covers|cover)\b)\s+(.+)$",
        sentence,
        flags=re.IGNORECASE,
    )

    if not match:
        return []

    prefix = clean_text(
        match.group(1)
    )

    items_text = clean_text(
        match.group(2)
    )

    if "," not in items_text:
        return []

    items_text = re.sub(
        r",?\s+and\s+",
        ", ",
        items_text,
        flags=re.IGNORECASE,
    )

    items = [
        clean_text(item)
        for item in items_text.split(",")
        if clean_text(item)
    ]

    if not (
        2 <= len(items) <= 8
    ):
        return []

    claims: List[str] = []

    for item in items:
        item = item.rstrip(
            ". "
        )

        if len(item) < 3:
            continue

        claims.append(
            clean_text(
                f"{prefix} {item}."
            )
        )

    return claims


def _deduplicate_claims(
    claims: List[str],
) -> List[str]:
    """
    Deduplicate claims while preserving order.
    """

    unique: List[str] = []
    seen = set()

    for claim in claims:
        claim = clean_text(
            claim
        )

        normalized = normalize_for_match(
            claim
        )

        if not normalized:
            continue

        if normalized in seen:
            continue

        seen.add(
            normalized
        )

        unique.append(
            claim
        )

    return unique


def _extract_claims(
    research: str,
) -> List[str]:
    """
    Extract clean factual claims from the supplied research.

    This is the critical safety boundary between the Research Agent
    and the Story Planner.
    """

    if not research:
        return []

    cleaned_report = (
        _remove_research_report_noise(
            research
        )
    )

    if not cleaned_report:
        return []

    sentences = _split_sentences(
        cleaned_report
    )

    claims: List[str] = []

    for sentence in sentences:
        list_claims = _split_list_claim(
            sentence
        )

        if list_claims:
            claims.extend(
                list_claims
            )
            continue

        claims.append(
            sentence
        )

    return _deduplicate_claims(
        claims
    )


# ============================================================
# CLAIM CLASSIFICATION
# ============================================================

def _claim_score(
    claim: str,
    keywords: List[str],
) -> int:
    """
    Score a claim for a scene purpose.
    """

    lower = claim.lower()

    score = 0

    for keyword in keywords:
        if keyword in lower:
            score += 1

    return score


def _ordered_claims_for_story(
    claims: List[str],
) -> List[str]:
    """
    Arrange claims into a natural explanatory order.

    The function never changes the factual wording.
    It only changes order.
    """

    if not claims:
        return []

    used = set()
    ordered: List[str] = []

    groups = [
        [
            "released",
            "announced",
            "preview",
            "extended look",
            "revealed",
            "showed",
        ],
        [
            "graphics",
            "visual",
            "characters",
            "protagonists",
            "jason",
            "lucia",
            "environment",
            "world",
            "location",
            "vice city",
            "leonida",
        ],
        [
            "new",
            "feature",
            "technology",
            "tool",
            "system",
            "model",
        ],
        [
            "release",
            "launch",
            "november",
            "december",
            "january",
            "february",
            "march",
            "april",
            "may",
            "june",
            "july",
            "august",
            "september",
            "october",
        ],
        [
            "impact",
            "important",
            "matters",
            "benefit",
            "help",
            "improve",
            "reduce",
            "increase",
        ],
    ]

    for keywords in groups:
        candidates = sorted(
            (
                (
                    _claim_score(
                        claim,
                        keywords,
                    ),
                    index,
                    claim,
                )
                for index, claim in enumerate(
                    claims
                )
                if index not in used
            ),
            key=lambda item: (
                -item[0],
                item[1],
            ),
        )

        for score, index, claim in candidates:
            if score <= 0:
                break

            ordered.append(
                claim
            )

            used.add(
                index
            )

            break

    # Add remaining claims in original order.
    for index, claim in enumerate(
        claims
    ):
        if index not in used:
            ordered.append(
                claim
            )

    return ordered


def _claim_for_scene(
    claims: List[str],
    scene_number: int,
) -> str:
    """
    Select a different claim where possible.

    If there are more claims than scenes, the strongest ordered claims
    are used first.

    If there are fewer claims than six scenes, repetition is allowed,
    but never before all unique claims have been used.
    """

    if not claims:
        return ""

    ordered = _ordered_claims_for_story(
        claims
    )

    index = (
        scene_number - 1
    ) % len(ordered)

    return ordered[index]


# ============================================================
# SCENE-SPECIFIC CLAIM SELECTION
# ============================================================

def _select_scene_claims(
    claims: List[str],
) -> List[str]:
    """
    Select six claims specifically for the six narrative purposes.

    The selected claims remain verbatim research claims.
    """

    if not claims:
        return [
            ""
            for _ in range(
                SCENE_COUNT
            )
        ]

    ordered = _ordered_claims_for_story(
        claims
    )

    selected: List[str] = []
    used = set()

    purpose_keywords = {
        "Hook": [
            "released",
            "announced",
            "preview",
            "extended look",
            "revealed",
            "showed",
            "reached",
            "achieved",
            "research focuses",
            "new technology",
        ],

        "Introduction": [
            "set",
            "features",
            "includes",
            "contains",
            "research",
            "technology",
            "game",
            "data center",
        ],

        "Key Facts": [
            "graphics",
            "characters",
            "protagonists",
            "predictive",
            "cooling",
            "monitoring",
            "model",
            "tool",
            "converter",
            "workload",
        ],

        "Latest Development": [
            "release",
            "launch",
            "november",
            "december",
            "january",
            "latest",
            "announced",
            "awarded",
            "grant",
            "deployment",
        ],

        "Impact": [
            "improve",
            "help",
            "benefit",
            "reduce",
            "increase",
            "important",
            "matters",
            "efficiency",
            "sustainability",
            "community",
        ],

        "Conclusion": [
            "overall",
            "research",
            "technology",
            "release",
            "preview",
            "announced",
            "includes",
            "improve",
        ],
    }

    for purpose in SCENE_PURPOSES:
        keywords = purpose_keywords.get(
            purpose,
            [],
        )

        best_index = None
        best_score = -1

        for index, claim in enumerate(
            ordered
        ):
            if index in used:
                continue

            score = _claim_score(
                claim,
                keywords,
            )

            # Slight preference for earlier claims.
            if score > best_score:
                best_score = score
                best_index = index

        if best_index is None:
            # Fallback to first unused claim.
            for index in range(
                len(ordered)
            ):
                if index not in used:
                    best_index = index
                    break

        if best_index is not None:
            selected.append(
                ordered[best_index]
            )

            used.add(
                best_index
            )
        else:
            selected.append(
                ordered[
                    len(selected)
                    % len(ordered)
                ]
            )

    return selected


# ============================================================
# VISUAL DIRECTION
# ============================================================

def _visual_for_scene(
    topic: str,
    purpose: str,
    visual_style: str,
    camera_style: str,
    scene_number: int,
) -> str:
    """
    Produce presentation-only visual direction.

    IMPORTANT:
    This function does not introduce factual claims.
    """

    topic_short = shorten(
        topic,
        120,
    )

    style = (
        visual_style
        or DEFAULT_VISUAL_STYLE
    )

    camera = (
        camera_style
        or "Wide Cinematic"
    )

    templates = {
        "Hook": (
            f"{style} opening visual for "
            f"{topic_short}; {camera} framing, "
            "strong subject focus and clean composition."
        ),

        "Introduction": (
            f"{style} establishing visual for "
            f"{topic_short}; introduce the subject "
            "with relevant contextual imagery."
        ),

        "Key Facts": (
            f"{style} information-focused visual for "
            f"{topic_short}; use clean graphics, "
            "screens, diagrams, interface details, "
            "or relevant supporting imagery."
        ),

        "Latest Development": (
            f"{style} update-focused visual for "
            f"{topic_short}; use restrained newsroom "
            "or contextual imagery and avoid inventing events."
        ),

        "Impact": (
            f"{style} explanatory visual for "
            f"{topic_short}; illustrate the real-world "
            "context of the supplied research without adding claims."
        ),

        "Conclusion": (
            f"{style} closing visual returning attention "
            f"to {topic_short}; calm, memorable final composition."
        ),
    }

    return templates.get(
        purpose,
        (
            f"{style} visual related to "
            f"{topic_short}."
        ),
    )


# ============================================================
# TRANSITIONS
# ============================================================

def _transition_for_scene(
    scene_number: int,
) -> str:
    """
    Clean, reusable transitions.
    """

    transitions = [
        "Fade in",
        "Smooth cut",
        "Gentle push transition",
        "Clean crossfade",
        "Brief cinematic dissolve",
        "Fade out",
    ]

    return transitions[
        (
            scene_number - 1
        ) % len(transitions)
    ]


# ============================================================
# HOOK
# ============================================================

def _build_hook(
    selected_claims: List[str],
    claims: List[str],
    topic: str,
) -> str:
    """
    Build a factual hook only from research.

    Prefer the selected hook claim, then fall back to the first
    available factual claim.
    """

    if selected_claims:
        hook_claim = clean_text(
            selected_claims[0]
        )

        if hook_claim:
            return hook_claim

    if claims:
        return claims[0]

    return (
        f"This video examines "
        f"{clean_topic(topic)} "
        "using the supplied research."
    )


# ============================================================
# STORY SUMMARY
# ============================================================

def _build_story(
    topic: str,
    content_type: str,
    audience: str,
) -> str:
    """
    Build a structural description.

    This is not a factual claim, so it does not contain research
    assertions.
    """

    return clean_text(
        f"Present {topic} as a clear "
        f"{content_type.lower()} for {audience}. "
        "Organize the supplied research into a logical sequence, "
        "use only research-supported facts, give each scene a "
        "distinct narrative purpose, and finish with a concise "
        "research-supported takeaway."
    )


# ============================================================
# ENDING
# ============================================================

def _build_ending(
    selected_claims: List[str],
    claims: List[str],
    topic: str,
) -> str:
    """
    Build a clean conclusion from research claims only.

    Prefer a claim containing a clear outcome/importance signal. Never use
    report metadata, source titles, URLs, or research-status text.
    """

    usable = [
        clean_text(claim)
        for claim in selected_claims
        if clean_text(claim)
    ]

    if not usable:
        usable = [
            clean_text(claim)
            for claim in claims
            if clean_text(claim)
        ]

    usable = [
        claim for claim in usable
        if not _contains_forbidden_research_metadata(claim)
    ]

    if not usable:
        return (
            f"The key takeaway from the supplied research is to understand "
            f"{topic} using only the confirmed information available."
        )

    conclusion_keywords = [
        "asteroid",
        "extinction",
        "survived",
        "flourished",
        "impact",
        "release",
        "launch",
        "overall",
        "important",
        "matters",
        "result",
        "led to",
        "caused",
    ]

    best_claim = usable[-1]
    best_score = -1

    for index, claim in enumerate(usable):
        lower = claim.lower()
        score = sum(1 for word in conclusion_keywords if word in lower)

        # Prefer later claims when scores tie because research summaries often
        # place consequences/takeaways toward the end.
        score += index * 0.01

        if score > best_score:
            best_score = score
            best_claim = claim

    return clean_text(
        f"The key confirmed takeaway is: {best_claim}"
    )


# ============================================================
# RESEARCH USED
# ============================================================

def _build_research_used(
    claims: List[str],
) -> str:
    """
    Return clean factual research only.

    No headings.
    No URLs.
    No source quality.
    No research-status metadata.
    """

    if not claims:
        return (
            "No detailed research was supplied."
        )

    return clean_text(
        " ".join(
            claims
        )
    )


# ============================================================
# FALLBACK / BLUEPRINT BUILDER
# ============================================================

def _build_fallback(
    topic: str,
    research: str,
    content_type: str,
    audience: str,
    duration: str,
    goal: str,
    production_settings: Dict[str, Any] = None,
) -> Dict[str, Any]:
    """
    Deterministic production-safe blueprint builder.

    This is the main Story Planner path.
    """

    if production_settings is None:
        production_settings = {}

    claims = _extract_claims(
        research
    )

    selected_claims = _select_scene_claims(
        claims
    )

    visual_style = production_settings.get(
        "visual_style",
        DEFAULT_VISUAL_STYLE,
    )

    camera_style = production_settings.get(
        "camera_style",
        "Wide Cinematic",
    )

    hook = _build_hook(
        selected_claims=selected_claims,
        claims=claims,
        topic=topic,
    )

    story = _build_story(
        topic=topic,
        content_type=content_type,
        audience=audience,
    )

    ending = _build_ending(
        selected_claims=selected_claims,
        claims=claims,
        topic=topic,
    )

    scenes: List[Dict[str, Any]] = []

    for scene_number, purpose in enumerate(
        SCENE_PURPOSES,
        start=1,
    ):
        information = ""

        if (
            scene_number - 1
            < len(selected_claims)
        ):
            information = clean_text(
                selected_claims[
                    scene_number - 1
                ]
            )

        if not information and claims:
            information = clean_text(
                claims[
                    (scene_number - 1)
                    % len(claims)
                ]
            )

        if not information:
            information = (
                "No specific factual claim was supplied "
                "for this scene. The Script Agent must use "
                "only the available research."
            )

        scenes.append(
            {
                "scene": scene_number,

                "purpose": purpose,

                "visuals": _visual_for_scene(
                    topic=topic,
                    purpose=purpose,
                    visual_style=visual_style,
                    camera_style=camera_style,
                    scene_number=scene_number,
                ),

                "information": shorten(
                    information,
                    700,
                ),

                "transition": _transition_for_scene(
                    scene_number
                ),
            }
        )

    return {
        "topic": topic,

        "content_type": content_type,

        "audience": audience,

        "duration": duration,

        "goal": goal,

        "hook": shorten(
            hook,
            900,
        ),

        "story": story,

        "scenes": scenes,

        "ending": shorten(
            ending,
            900,
        ),

        "research_used": _build_research_used(
            claims
        ),
    }


# ============================================================
# VALIDATION
# ============================================================

def _contains_forbidden_research_metadata(
    text: str,
) -> bool:
    """
    Detect report metadata that must never appear in factual
    blueprint fields.
    """

    lower = clean_text(
        text
    ).lower()

    forbidden_phrases = [
        "research status",
        "ai synthesis was unavailable",
        "web research completed successfully",
        "source quality",
        "domain:",
        "url:",
        "key sources",
        "video angles",
        "research brief",
    ]

    for phrase in forbidden_phrases:
        if phrase in lower:
            return True

    return False


def _claim_is_supported(
    information: str,
    claims: List[str],
) -> bool:
    """
    Verify that a scene's factual information comes from the
    extracted research claims.

    Exact claim matches are preferred.
    Meaningful word overlap is accepted because the planner may
    clean punctuation and formatting.
    """

    information = clean_text(
        information
    )

    if not information:
        return False

    if _contains_forbidden_research_metadata(
        information
    ):
        return False

    info_norm = normalize_for_match(
        information
    )

    if not info_norm:
        return False

    for claim in claims:
        claim_norm = normalize_for_match(
            claim
        )

        if not claim_norm:
            continue

        # Exact claim.
        if info_norm == claim_norm:
            return True

        # Information can be a shortened version of the claim.
        if (
            info_norm in claim_norm
            and len(info_norm) >= 25
        ):
            return True

    # Conservative token overlap.
    info_words = {
        word
        for word in info_norm.split()
        if len(word) >= 4
    }

    if not info_words:
        return False

    best_overlap = 0.0

    for claim in claims:
        claim_norm = normalize_for_match(
            claim
        )

        claim_words = {
            word
            for word in claim_norm.split()
            if len(word) >= 4
        }

        if not claim_words:
            continue

        overlap = (
            len(
                info_words
                & claim_words
            )
            / len(info_words)
        )

        if overlap > best_overlap:
            best_overlap = overlap

    return best_overlap >= 0.55


def _validate_blueprint(
    blueprint: Dict[str, Any],
    claims: List[str],
) -> bool:
    """
    Validate structure, safety, and research grounding.
    """

    if not isinstance(
        blueprint,
        dict,
    ):
        return False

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

    for key in required:
        if key not in blueprint:
            return False

    if _contains_forbidden_research_metadata(
        blueprint.get(
            "hook",
            "",
        )
    ):
        return False

    if _contains_forbidden_research_metadata(
        blueprint.get(
            "ending",
            "",
        )
    ):
        return False

    if _contains_forbidden_research_metadata(
        blueprint.get(
            "research_used",
            "",
        )
    ):
        return False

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

    for index, scene in enumerate(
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
        ) != index:
            return False

        expected_purpose = (
            SCENE_PURPOSES[
                index - 1
            ]
        )

        if clean_text(
            scene.get(
                "purpose"
            )
        ) != expected_purpose:
            return False

        for field in (
            "visuals",
            "information",
            "transition",
        ):
            if not clean_text(
                scene.get(
                    field
                )
            ):
                return False

        if _contains_forbidden_research_metadata(
            scene.get(
                "information",
                "",
            )
        ):
            return False

        if claims:
            if not _claim_is_supported(
                scene.get(
                    "information",
                    "",
                ),
                claims,
            ):
                return False

    if claims:
        if not _claim_is_supported(
            blueprint.get(
                "hook",
                "",
            ),
            claims,
        ):
            return False

        if not _claim_is_supported(
            blueprint.get(
                "ending",
                "",
            ),
            claims,
        ):
            return False

    return True


# ============================================================
# FINAL SANITIZATION
# ============================================================

def _sanitize_blueprint(
    blueprint: Dict[str, Any],
    claims: List[str],
    research: str,
    topic: str,
    content_type: str,
    audience: str,
    duration: str,
    goal: str,
    production_settings: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Final safety pass.

    If anything ever contains research-report metadata, rebuild
    the blueprint deterministically instead of trying to patch
    arbitrary generated text.
    """

    if _validate_blueprint(
        blueprint,
        claims,
    ):
        return blueprint

    print(
        "[STORY PLANNER] "
        "Blueprint failed safety validation."
    )

    print(
        "[STORY PLANNER] "
        "Rebuilding deterministic research-safe blueprint."
    )

    safe_blueprint = _build_fallback(
        topic=topic,
        research=research,
        content_type=content_type,
        audience=audience,
        duration=duration,
        goal=goal,
        production_settings=production_settings,
    )

    if _validate_blueprint(
        safe_blueprint,
        claims,
    ):
        return safe_blueprint

    # Extremely defensive final rebuild using only extracted claims.
    final_claims = claims or [
        "No detailed research was supplied."
    ]

    selected = _select_scene_claims(
        final_claims
    )

    scenes = []

    for index, purpose in enumerate(
        SCENE_PURPOSES,
        start=1,
    ):
        claim = clean_text(
            selected[
                index - 1
            ]
        )

        if not claim:
            claim = final_claims[
                (index - 1)
                % len(final_claims)
            ]

        scenes.append(
            {
                "scene": index,
                "purpose": purpose,
                "visuals": _visual_for_scene(
                    topic=topic,
                    purpose=purpose,
                    visual_style=production_settings.get(
                        "visual_style",
                        DEFAULT_VISUAL_STYLE,
                    ),
                    camera_style=production_settings.get(
                        "camera_style",
                        "Wide Cinematic",
                    ),
                    scene_number=index,
                ),
                "information": claim,
                "transition": _transition_for_scene(
                    index
                ),
            }
        )

    final_blueprint = {
        "topic": topic,
        "content_type": content_type,
        "audience": audience,
        "duration": duration,
        "goal": goal,
        "hook": final_claims[0],
        "story": _build_story(
            topic,
            content_type,
            audience,
        ),
        "scenes": scenes,
        "ending": (
            f"The key confirmed takeaway is: "
            f"{final_claims[-1]}"
        ),
        "research_used": _build_research_used(
            final_claims
        ),
    }

    return final_blueprint


# ============================================================
# PUBLIC API
# ============================================================

def generate_story_plan(
    config: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Generate the final Story Planner blueprint.

    Public API:

        generate_story_plan(config)

    The planner is deterministic and research-first.

    The local AI model is intentionally not used for factual planning.
    This prevents:
        - invented facts
        - report-heading leakage
        - source metadata leakage
        - malformed conclusions
        - unsupported scene information
        - repetitive AI filler

    The next Script Agent receives a clean production blueprint.
    """

    if not isinstance(
        config,
        dict,
    ):
        raise ValueError(
            "Story Planner config must be a dictionary."
        )

    # --------------------------------------------------------
    # Inputs
    # --------------------------------------------------------

    topic = clean_topic(
        config.get(
            "topic"
        )
    )

    research = clean_text(
        config.get(
            "research"
        )
    )

    content_type = (
        clean_text(
            config.get(
                "content_type"
            )
        )
        or DEFAULT_CONTENT_TYPE
    )

    audience = (
        clean_text(
            config.get(
                "audience"
            )
        )
        or DEFAULT_AUDIENCE
    )

    duration = (
        clean_text(
            config.get(
                "duration"
            )
        )
        or DEFAULT_DURATION
    )

    goal = (
        clean_text(
            config.get(
                "goal"
            )
        )
        or DEFAULT_GOAL
    )

    # --------------------------------------------------------
    # Required topic
    # --------------------------------------------------------

    if not topic:
        raise ValueError(
            "Story Planner requires a selected topic."
        )

    # --------------------------------------------------------
    # Research fallback
    # --------------------------------------------------------

    if not research:
        print(
            "[STORY PLANNER] "
            "Warning: no research supplied."
        )

        research = (
            "No detailed research was supplied."
        )

    # --------------------------------------------------------
    # Production settings
    # --------------------------------------------------------

    production_settings = (
        get_production_settings(
            config
        )
    )

    # --------------------------------------------------------
    # Extract clean claims
    # --------------------------------------------------------

    claims = _extract_claims(
        research
    )

    # --------------------------------------------------------
    # Logging
    # --------------------------------------------------------

    print(
        "\n"
        "[STORY PLANNER] Starting Story Planner..."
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

    print(
        f"[STORY PLANNER] Research size: "
        f"{len(research):,} characters"
    )

    print(
        f"[STORY PLANNER] Research claims extracted: "
        f"{len(claims)}"
    )

    # --------------------------------------------------------
    # Build deterministic blueprint
    # --------------------------------------------------------

    blueprint = _build_fallback(
        topic=topic,
        research=research,
        content_type=content_type,
        audience=audience,
        duration=duration,
        goal=goal,
        production_settings=production_settings,
    )

    # --------------------------------------------------------
    # Final safety pass
    # --------------------------------------------------------

    blueprint = _sanitize_blueprint(
        blueprint=blueprint,
        claims=claims,
        research=research,
        topic=topic,
        content_type=content_type,
        audience=audience,
        duration=duration,
        goal=goal,
        production_settings=production_settings,
    )

    # --------------------------------------------------------
    # Final validation
    # --------------------------------------------------------

    if not _validate_blueprint(
        blueprint,
        claims,
    ):
        raise RuntimeError(
            "Story Planner could not produce a "
            "research-safe blueprint."
        )

    # --------------------------------------------------------
    # Logging
    # --------------------------------------------------------

    print(
        "[STORY PLANNER] "
        "Blueprint generated successfully."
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
        "[STORY PLANNER] "
        "Research-safe blueprint: PASSED"
    )

    return blueprint

def show_script_generator():
    import streamlit as st

    st.title("🎬 AI Script Generator")

    st.info(
        "Script Generator is ready. "
        "Generate the script from the Production Blueprint."
    )