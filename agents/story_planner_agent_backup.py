import json
import re

from utils.ai_client import generate_story


# ==========================================================
# SETTINGS
# ==========================================================

SCENE_COUNT = 6

DEFAULT_TOPIC = "Current Topic"
DEFAULT_CONTENT_TYPE = "Explainer"
DEFAULT_AUDIENCE = "General Audience"
DEFAULT_DURATION = "5 Minutes"
DEFAULT_GOAL = "Inform"


# ==========================================================
# TEXT HELPERS
# ==========================================================

def _clean_text(value):
    """
    Clean AI/user text while preserving meaning.
    """

    if value is None:
        return ""

    text = str(value)

    # Remove markdown/code fences.
    text = text.replace("```json", "")
    text = text.replace("```", "")

    # Remove accidental presentation/style pollution.
    text = re.sub(
        r"\s*(?:presentation\s+style|presentation|style)\s*:\s*.*$",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # Remove raw URLs.
    text = re.sub(
        r"https?://\S+",
        "",
        text,
        flags=re.IGNORECASE,
    )

    # Remove markdown links but preserve visible text.
    text = re.sub(
        r"\[([^\]]+)\]\([^)]+\)",
        r"\1",
        text,
    )

    # Normalize whitespace.
    text = re.sub(r"\s+", " ", text).strip()

    return text


def _safe_string(value, default=""):
    value = _clean_text(value)

    if value:
        return value

    return default


def _normalize_for_matching(text):
    """
    Normalize text for conservative research matching.
    """

    text = _clean_text(text).lower()

    words = re.findall(
        r"[a-z0-9]+(?:['-][a-z0-9]+)?",
        text,
    )

    stop_words = {
        "the",
        "and",
        "or",
        "a",
        "an",
        "of",
        "to",
        "in",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "being",
        "has",
        "have",
        "had",
        "for",
        "with",
        "on",
        "at",
        "by",
        "from",
        "this",
        "that",
        "these",
        "those",
        "it",
        "its",
        "as",
        "into",
        "about",
        "also",
        "can",
        "could",
        "may",
        "might",
        "will",
        "would",
        "than",
        "then",
        "their",
        "there",
        "they",
        "them",
        "which",
        "who",
        "what",
        "where",
        "when",
        "while",
        "through",
        "during",
        "over",
        "more",
        "such",
        "only",
        "using",
        "used",
        "use",
    }

    return {
        word
        for word in words
        if len(word) >= 3 and word not in stop_words
    }


def _research_sentences(research):
    """
    Convert research into useful factual units.

    This function never creates new facts.
    """

    text = _clean_text(research)

    if not text:
        return []

    # First split on normal sentence boundaries.
    parts = re.split(
        r"(?<=[.!?])\s+",
        text,
    )

    sentences = []

    for part in parts:
        part = part.strip()

        if len(part) < 20:
            continue

        # Remove source labels at the end where possible.
        part = re.sub(
            r"\s*\(?(?:SOURCE|Source)\s*\d+(?:\s*,\s*(?:SOURCE|Source)\s*\d+)*\)?\.?$",
            "",
            part,
        ).strip()

        if part:
            sentences.append(part)

    # If sentence splitting produced nothing useful,
    # use the research as one factual unit.
    if not sentences and text:
        sentences.append(text)

    return sentences


# ==========================================================
# RESEARCH GROUNDING
# ==========================================================

def _information_is_safe(text, research):
    """
    Determine whether AI-generated information is grounded
    strongly enough in the supplied research.

    This is intentionally conservative.
    """

    text = _clean_text(text)
    research = _clean_text(research)

    if not text or not research:
        return False

    text_words = _normalize_for_matching(text)
    research_words = _normalize_for_matching(research)

    if not text_words or not research_words:
        return False

    overlap = text_words.intersection(research_words)

    # Require at least 4 meaningful research terms.
    if len(overlap) >= 4:
        return True

    # Stronger test for short factual statements.
    if len(text_words) <= 12 and len(overlap) >= 3:
        return True

    return False


def _best_research_sentence(text, research):
    """
    Find the research sentence with the strongest word overlap.
    """

    candidates = _research_sentences(research)

    if not candidates:
        return ""

    text_words = _normalize_for_matching(text)

    best_sentence = candidates[0]
    best_score = -1

    for sentence in candidates:
        sentence_words = _normalize_for_matching(sentence)

        if not sentence_words:
            continue

        overlap = text_words.intersection(sentence_words)

        # Prefer both overlap count and overlap ratio.
        score = (
            len(overlap) * 2
            + (
                len(overlap) / max(len(text_words), 1)
            )
        )

        if score > best_score:
            best_score = score
            best_sentence = sentence

    return best_sentence


# ==========================================================
# VISUAL HELPERS
# ==========================================================

def _topic_visual(topic, purpose):
    """
    Generate a safe generic visual direction.

    Visual descriptions do not introduce factual claims.
    """

    topic = _safe_string(topic, DEFAULT_TOPIC)

    visual_map = {
        "Hook": (
            f"Cinematic opening shot establishing {topic}, "
            "with dramatic composition, relevant on-screen imagery, "
            "and a clear visual focal point."
        ),

        "Introduction": (
            f"Cinematic establishing visuals for {topic}, "
            "showing relevant environments, interfaces, objects, "
            "or source material connected to the topic."
        ),

        "Key Facts": (
            f"Close-up shots of relevant {topic} material, "
            "supported by clean fact callouts, screenshots, "
            "documents, diagrams, or timeline graphics."
        ),

        "Latest Development": (
            f"Current-news visual treatment for {topic}, "
            "using relevant source imagery, screenshots, "
            "headline-style graphics, and close-up detail shots."
        ),

        "Impact": (
            f"Cinematic visuals showing the real-world or audience "
            f"context of {topic}, supported by simple explanatory "
            "graphics and relevant footage."
        ),

        "Conclusion": (
            f"Strong closing visuals returning to {topic}, "
            "with a clean summary graphic and a final cinematic "
            "wide shot."
        ),
    }

    return visual_map.get(
        purpose,
        f"Relevant cinematic visuals connected to {topic}.",
    )


def _clean_visuals(text, topic, purpose):
    """
    Remove common AI presentation filler from visual descriptions.
    """

    text = _clean_text(text)

    bad_patterns = [
        r"\bslide\b",
        r"\bpresentation\b",
        r"\bpowerpoint\b",
        r"\btitle card\b",
        r"\bfuturistic cityscape\b",
        r"\bnews anchor\b",
    ]

    for pattern in bad_patterns:
        text = re.sub(
            pattern,
            "",
            text,
            flags=re.IGNORECASE,
        )

    text = re.sub(
        r"\s+",
        " ",
        text,
    ).strip(" ,.-")

    # If AI produced an empty/generic visual, use our
    # production-ready visual direction.
    if len(text) < 20:
        return _topic_visual(topic, purpose)

    return text


def _clean_transition(text, default):
    """
    Keep transitions short and production-oriented.
    """

    text = _clean_text(text)

    if not text:
        return default

    # Remove presentation language.
    text = re.sub(
        r"\b(move to the next section|next section)\b",
        "Continue the story.",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(
        r"\s+",
        " ",
        text,
    ).strip()

    return text


# ==========================================================
# JSON EXTRACTION
# ==========================================================

def _extract_json(text):
    """
    Extract the first valid JSON object from an AI response.

    Supports:
    - Plain JSON
    - Markdown fenced JSON
    - Extra text before JSON
    - Extra text after JSON
    """

    if not text:
        return None

    raw = str(text).strip()

    # Direct JSON.
    try:
        parsed = json.loads(raw)

        if isinstance(parsed, dict):
            return parsed

    except Exception:
        pass

    # Remove code fences.
    raw = raw.replace("```json", "")
    raw = raw.replace("```", "").strip()

    try:
        parsed = json.loads(raw)

        if isinstance(parsed, dict):
            return parsed

    except Exception:
        pass

    # Balanced-brace extraction.
    start = raw.find("{")

    if start == -1:
        return None

    depth = 0
    in_string = False
    escaped = False

    for index in range(start, len(raw)):
        char = raw[index]

        if escaped:
            escaped = False
            continue

        if char == "\\":
            escaped = True
            continue

        if char == '"':
            in_string = not in_string
            continue

        if in_string:
            continue

        if char == "{":
            depth += 1

        elif char == "}":
            depth -= 1

            if depth == 0:
                candidate = raw[start:index + 1]

                try:
                    parsed = json.loads(candidate)

                    if isinstance(parsed, dict):
                        return parsed

                except Exception:
                    return None

    return None


# ==========================================================
# FALLBACK BLUEPRINT
# ==========================================================

def _build_fallback(
    topic,
    research,
    content_type,
    audience,
    duration,
    goal,
):
    """
    Deterministic research-driven fallback.

    No new factual information is invented.
    """

    topic = _safe_string(
        topic,
        DEFAULT_TOPIC,
    )

    research = _clean_text(research)

    sentences = _research_sentences(research)

    if not sentences:
        sentences = [
            "No detailed research information was supplied."
        ]

    facts = []

    for sentence in sentences:
        if sentence not in facts:
            facts.append(sentence)

    # Make sure we have enough factual units for six scenes.
    while len(facts) < SCENE_COUNT:
        facts.append(
            facts[len(facts) % len(facts)]
        )

    purposes = [
        "Hook",
        "Introduction",
        "Key Facts",
        "Latest Development",
        "Impact",
        "Conclusion",
    ]

    transitions = [
        "Move from the headline into the story.",
        "Establish the key context.",
        "Connect the facts to the latest information.",
        "Explain why the confirmed information matters.",
        "Move toward the final takeaway.",
        "End with the main takeaway.",
    ]

    scenes = []

    for index in range(SCENE_COUNT):
        purpose = purposes[index]

        scenes.append(
            {
                "scene": index + 1,
                "purpose": purpose,
                "visuals": _topic_visual(
                    topic,
                    purpose,
                ),
                "information": facts[index],
                "transition": transitions[index],
            }
        )

    return {
        "topic": topic,
        "content_type": _safe_string(
            content_type,
            DEFAULT_CONTENT_TYPE,
        ),
        "audience": _safe_string(
            audience,
            DEFAULT_AUDIENCE,
        ),
        "duration": _safe_string(
            duration,
            DEFAULT_DURATION,
        ),
        "goal": _safe_string(
            goal,
            DEFAULT_GOAL,
        ),
        "hook": facts[0],
        "story": (
            f"Present {topic} using the supplied research "
            "in a clear factual narrative. Organize the "
            "confirmed information into a logical sequence, "
            "explain its significance only where supported, "
            "and finish with the main takeaway."
        ),
        "scenes": scenes,
        "ending": (
            f"Close by summarizing the main confirmed "
            f"information about {topic}."
        ),
        "research_used": research,
    }


# ==========================================================
# AI BLUEPRINT CLEANING
# ==========================================================

def _clean_ai_blueprint(
    data,
    topic,
    research,
    content_type,
    audience,
    duration,
    goal,
):
    """
    Convert AI output into the stable Story Planner schema.
    """

    if not isinstance(data, dict):
        return None

    research_sentences = _research_sentences(
        research
    )

    result = {
        "topic": _safe_string(
            data.get("topic"),
            topic,
        ),
        "content_type": _safe_string(
            data.get("content_type"),
            content_type,
        ),
        "audience": _safe_string(
            data.get("audience"),
            audience,
        ),
        "duration": _safe_string(
            data.get("duration"),
            duration,
        ),
        "goal": _safe_string(
            data.get("goal"),
            goal,
        ),
        "hook": _safe_string(
            data.get("hook"),
        ),
        "story": _safe_string(
            data.get("story"),
        ),
        "scenes": [],
        "ending": _safe_string(
            data.get("ending"),
        ),
        "research_used": research,
    }

    # Never allow AI to replace the actual topic.
    if (
        not result["topic"]
        or result["topic"].lower()
        in {
            "current topic",
            "the topic",
            "topic",
        }
    ):
        result["topic"] = topic

    # Hook.
    if not result["hook"]:
        result["hook"] = (
            research_sentences[0]
            if research_sentences
            else topic
        )

    # Story.
    if not result["story"]:
        result["story"] = (
            f"Present {topic} using the supplied research "
            "in a clear factual narrative."
        )

    # ------------------------------------------------------
    # SCENES
    # ------------------------------------------------------

    raw_scenes = data.get("scenes", [])

    if not isinstance(raw_scenes, list):
        raw_scenes = []

    # Always initialize the scene list before appending.
    scenes = []

    purposes = [
        "Hook",
        "Introduction",
        "Key Facts",
        "Latest Development",
        "Impact",
        "Conclusion",
    ]

    default_transitions = [
        "Move from the headline into the story.",
        "Establish the key context.",
        "Connect the facts to the latest information.",
        "Explain why the confirmed information matters.",
        "Move toward the final takeaway.",
        "End with the main takeaway.",
    ]

    for index in range(SCENE_COUNT):
        raw_scene = (
            raw_scenes[index]
            if index < len(raw_scenes)
            and isinstance(raw_scenes[index], dict)
            else {}
        )

        purpose = purposes[index]

        information = _safe_string(
            raw_scene.get("information"),
        )

        # --------------------------------------------------
        # Research grounding
        # --------------------------------------------------

        if not _information_is_safe(
            information,
            research,
        ):
            if research_sentences:
                # Prefer the closest research sentence.
                replacement = _best_research_sentence(
                    information,
                    research,
                )

                if not replacement:
                    replacement = research_sentences[
                        index % len(research_sentences)
                    ]

                information = replacement

                print(
                    "[STORY PLANNER] "
                    f"Scene {index + 1} information "
                    "repaired from research."
                )
            else:
                information = (
                    "Use only the supplied research."
                )

        visuals = _clean_visuals(
            raw_scene.get("visuals"),
            topic,
            purpose,
        )

        transition = _clean_transition(
            raw_scene.get("transition"),
            default_transitions[index],
        )

        scenes.append(
            {
                "scene": index + 1,
                "purpose": purpose,
                "visuals": visuals,
                "information": information,
                "transition": transition,
            }
        )

    result["scenes"] = scenes

    # ------------------------------------------------------
    # Ending
    # ------------------------------------------------------

    ending = _safe_string(
        result["ending"],
    )

    # Remove URLs and presentation pollution.
    ending = _clean_text(ending)

    if not ending:
        ending = (
            f"Close by summarizing the main confirmed "
            f"information about {topic}."
        )

    # If ending makes unsupported factual claims,
    # replace it with a safe research-grounded ending.
    if research and not _information_is_safe(
        ending,
        research,
    ):
        ending = (
            f"Close by summarizing the main confirmed "
            f"information about {topic}."
        )

    result["ending"] = ending

    return result


# ==========================================================
# FINAL VALIDATION
# ==========================================================

def _validate_blueprint(
    blueprint,
    research,
):
    """
    Final structural and research-safety validation.
    """

    if not isinstance(blueprint, dict):
        return False

    required_fields = [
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

    for field in required_fields:
        if field not in blueprint:
            return False

    if not isinstance(
        blueprint["scenes"],
        list,
    ):
        return False

    if len(blueprint["scenes"]) != SCENE_COUNT:
        return False

    # Topic must be meaningful.
    if not str(
        blueprint["topic"]
    ).strip():
        return False

    for expected_number, scene in enumerate(
        blueprint["scenes"],
        start=1,
    ):
        required_scene_fields = [
            "scene",
            "purpose",
            "visuals",
            "information",
            "transition",
        ]

        for field in required_scene_fields:
            if field not in scene:
                return False

        if scene["scene"] != expected_number:
            return False

        if not str(
            scene["information"]
        ).strip():
            return False

        if not str(
            scene["visuals"]
        ).strip():
            return False

        # Information must be research-grounded.
        if not _information_is_safe(
            scene["information"],
            research,
        ):
            return False

        # URLs should never be in scene narration.
        if re.search(
            r"https?://",
            scene["information"],
            flags=re.IGNORECASE,
        ):
            return False

        # Presentation pollution should not survive.
        if re.search(
            r"\b(?:presentation style|style):",
            scene["information"],
            flags=re.IGNORECASE,
        ):
            return False

    return True


# ==========================================================
# STORY PLANNER
# ==========================================================

def generate_story_plan(config):
    """
    Generate a research-grounded YouTube production blueprint.

    Works across different:
    - topics
    - categories
    - audiences
    - content types
    - durations
    - goals
    """

    if not isinstance(config, dict):
        raise ValueError(
            "Story Planner config must be a dictionary."
        )

    topic = _safe_string(
        config.get("topic"),
        DEFAULT_TOPIC,
    )

    research = _clean_text(
        config.get("research")
        or config.get("research_text")
        or config.get("research_summary")
        or ""
    )

    content_type = _safe_string(
        config.get("content_type"),
        DEFAULT_CONTENT_TYPE,
    )

    audience = _safe_string(
        config.get("audience"),
        DEFAULT_AUDIENCE,
    )

    duration = _safe_string(
        config.get("duration"),
        DEFAULT_DURATION,
    )

    goal = _safe_string(
        config.get("goal"),
        DEFAULT_GOAL,
    )

    print(
        "[STORY PLANNER] Starting Story Planner..."
    )

    print(
        f"[STORY PLANNER] Topic: {topic}"
    )

    print(
        f"[STORY PLANNER] Content type: {content_type}"
    )

    print(
        f"[STORY PLANNER] Audience: {audience}"
    )

    print(
        f"[STORY PLANNER] Duration: {duration}"
    )

    print(
        f"[STORY PLANNER] Research size: "
        f"{len(research)} characters"
    )

    # ======================================================
    # PROMPT
    # ======================================================

    prompt = f"""
Create a professional YouTube production blueprint.

Return ONLY valid JSON.
Do not write markdown.
Do not write explanations outside JSON.

TOPIC:
{topic}

CONTENT TYPE:
{content_type}

AUDIENCE:
{audience}

DURATION:
{duration}

GOAL:
{goal}

RESEARCH:
{research}

STRICT RULES:

1. The supplied research is the ONLY factual source.
2. Do not invent facts.
3. Do not add unsupported names, dates, numbers,
   products, locations, events, causes, effects,
   reactions, or impact claims.
4. Do not assume information that is not present
   in the research.
5. Create exactly 6 scenes.
6. Use these scene purposes in this exact order:
   Hook
   Introduction
   Key Facts
   Latest Development
   Impact
   Conclusion
7. Scene information must be concise and factual.
8. Visuals must be production-ready shot descriptions.
9. Visuals must NOT be PowerPoint slides,
   presentation slides, generic title cards,
   or generic futuristic backgrounds.
10. Visuals should describe things that can actually
    be shown in a YouTube video:
    footage, screenshots, interfaces, documents,
    close-ups, environments, diagrams, timelines,
    source material, objects, people, or relevant
    cinematic establishing shots.
11. Do not put URLs in hook, story, scene information,
    or ending.
12. Do not write "Style:" or "Presentation style:".
13. Transitions must be short and natural.
14. Do not repeat the same sentence unnecessarily.
15. Keep the topic exactly related to the supplied topic.
16. Do not use "Current Topic" unless the actual topic
    is literally Current Topic.
17. Do not claim that something is the "latest"
    unless the research supports that wording.
18. For the Impact scene, explain significance only
    when supported by the research.
19. The blueprint should work for news, explainers,
    education, technology, gaming, finance, science,
    entertainment, and other topics.

JSON FORMAT:

{{
  "topic": "{topic}",
  "content_type": "{content_type}",
  "audience": "{audience}",
  "duration": "{duration}",
  "goal": "{goal}",
  "hook": "research-supported hook",
  "story": "short factual story structure",
  "scenes": [
    {{
      "scene": 1,
      "purpose": "Hook",
      "visuals": "production-ready cinematic shot description",
      "information": "research-supported fact",
      "transition": "short transition"
    }},
    {{
      "scene": 2,
      "purpose": "Introduction",
      "visuals": "production-ready cinematic shot description",
      "information": "research-supported fact",
      "transition": "short transition"
    }},
    {{
      "scene": 3,
      "purpose": "Key Facts",
      "visuals": "production-ready cinematic shot description",
      "information": "research-supported fact",
      "transition": "short transition"
    }},
    {{
      "scene": 4,
      "purpose": "Latest Development",
      "visuals": "production-ready cinematic shot description",
      "information": "research-supported fact",
      "transition": "short transition"
    }},
    {{
      "scene": 5,
      "purpose": "Impact",
      "visuals": "production-ready cinematic shot description",
      "information": "research-supported fact",
      "transition": "short transition"
    }},
    {{
      "scene": 6,
      "purpose": "Conclusion",
      "visuals": "production-ready cinematic shot description",
      "information": "research-supported fact",
      "transition": "short transition"
    }}
  ],
  "ending": "research-supported ending"
}}
""".strip()

    print(
        f"[STORY PLANNER] Prompt size: "
        f"{len(prompt):,} characters"
    )

    # ======================================================
    # AI GENERATION
    # ======================================================

    try:
        raw_response = generate_story(
            prompt
        )

    except Exception as exc:
        print(
            "[STORY PLANNER] AI generation failed: "
            f"{exc}"
        )

        print(
            "[STORY PLANNER] "
            "Using research-driven fallback."
        )

        return _build_fallback(
            topic,
            research,
            content_type,
            audience,
            duration,
            goal,
        )

    # ======================================================
    # PARSE
    # ======================================================

    parsed = _extract_json(
        raw_response
    )

    if parsed is None:
        print(
            "[STORY PLANNER] Qwen returned invalid JSON."
        )

        print(
            "[STORY PLANNER] Raw response preview:"
        )

        print(
            str(raw_response)[:3000]
        )

        print(
            "[STORY PLANNER] "
            "Using research-driven fallback."
        )

        return _build_fallback(
            topic,
            research,
            content_type,
            audience,
            duration,
            goal,
        )

    # ======================================================
    # CLEAN AI OUTPUT
    # ======================================================

    blueprint = _clean_ai_blueprint(
        parsed,
        topic,
        research,
        content_type,
        audience,
        duration,
        goal,
    )

    if blueprint is None:
        print(
            "[STORY PLANNER] "
            "Could not normalize AI output."
        )

        return _build_fallback(
            topic,
            research,
            content_type,
            audience,
            duration,
            goal,
        )

    # ======================================================
    # VALIDATE
    # ======================================================

    if not _validate_blueprint(
        blueprint,
        research,
    ):
        print(
            "[STORY PLANNER] "
            "Research grounding validation FAILED."
        )

        print(
            "[STORY PLANNER] "
            "Using research-driven fallback."
        )

        return _build_fallback(
            topic,
            research,
            content_type,
            audience,
            duration,
            goal,
        )

    print(
        "[STORY PLANNER] "
        "Blueprint generated successfully."
    )

    print(
        f"[STORY PLANNER] Scenes: "
        f"{len(blueprint['scenes'])}"
    )

    print(
        "[STORY PLANNER] "
        "Research-safe blueprint: PASSED"
    )

    return blueprint