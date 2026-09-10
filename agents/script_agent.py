"""
AI Creator Studio - Script Agent

Purpose:
    Generate a 6-scene YouTube production script from the Story Planner
    blueprint.

Supports:
    - Factual / documentary videos
    - Character stories
    - Story / short-film style videos
    - 1-3 persistent characters
    - Topic-specific narration
    - Topic-specific visual prompts
    - Topic-specific video prompts

Public API:
    generate_script(
        story_plan,
        length,
        tone,
        audience,
        content_style
    )
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

import requests


# ==========================================================
# OLLAMA SETTINGS
# ==========================================================

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"

OLLAMA_TIMEOUT_SECONDS = 90
OLLAMA_NUM_PREDICT = 900
OLLAMA_NUM_CTX = 2048


# ==========================================================
# DURATION SETTINGS
# ==========================================================

DURATION_RULES = {
    "30 Seconds": (65, 75),
    "60 Seconds": (130, 150),
    "90 Seconds": (195, 225),
    "3 Minutes": (390, 450),
    "5 Minutes": (650, 750),
}

DEFAULT_RANGE = (130, 150)


def _duration_range(length: str) -> Tuple[int, int]:
    return DURATION_RULES.get(
        _clean(length),
        DEFAULT_RANGE,
    )


def _duration_each(length: str) -> str:
    return {
        "30 Seconds": "5-7 seconds",
        "60 Seconds": "9-12 seconds",
        "90 Seconds": "12-16 seconds",
        "3 Minutes": "25-35 seconds",
        "5 Minutes": "45-55 seconds",
    }.get(
        _clean(length),
        "9-12 seconds",
    )


# ==========================================================
# BASIC HELPERS
# ==========================================================

def _clean(value: Any) -> str:
    if value is None:
        return ""

    text = str(value)

    replacements = {
        "\\:": ":",
        "\\-": "-",
        "\\'": "'",
        '\\"': '"',
        "\\,": ",",
        "\\;": ";",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return " ".join(text.split()).strip()


def _word_count(text: str) -> int:
    return len(_clean(text).split())


def _remove_markdown_fences(text: str) -> str:
    value = _clean(text)

    value = re.sub(
        r"^```(?:text|markdown)?\s*",
        "",
        value,
        flags=re.I,
    )

    value = re.sub(
        r"\s*```$",
        "",
        value,
    )

    return _clean(value)


def _remove_noise(value: Any) -> str:
    text = _clean(value)

    if not text:
        return ""

    text = re.sub(
        r"https?://\S+",
        "",
        text,
    )

    return _clean(text)


def _sentence_list(text: str) -> List[str]:
    text = _clean(text)

    if not text:
        return []

    return [
        _clean(x)
        for x in re.split(
            r"(?<=[.!?])\s+",
            text,
        )
        if _clean(x)
    ]


# ==========================================================
# SCENE EXTRACTION
# ==========================================================

def _scene_number(
    scene: Dict[str, Any],
    fallback: int,
) -> int:

    value = scene.get(
        "scene_number",
        scene.get(
            "scene",
            fallback,
        ),
    )

    try:
        return int(value)
    except Exception:
        return fallback


def _extract_scenes(
    story_plan: Any,
) -> List[Dict[str, Any]]:

    # ------------------------------------------------------
    # Normal Story Planner dictionary
    # ------------------------------------------------------

    if isinstance(story_plan, dict):

        raw = story_plan.get(
            "scenes",
            [],
        )

        if isinstance(raw, list):

            result = [
                item
                for item in raw
                if isinstance(item, dict)
            ]

            result.sort(
                key=lambda x: _scene_number(
                    x,
                    999,
                )
            )

            return result

    # ------------------------------------------------------
    # Markdown fallback
    # ------------------------------------------------------

    text = _clean(story_plan)

    if not text:
        return []

    matches = list(
        re.finditer(
            r"(?im)^##\s*Scene\s+(\d+)\s*$",
            text,
        )
    )

    scenes: List[Dict[str, Any]] = []

    def field(
        block: str,
        name: str,
    ) -> str:

        found = re.search(
            rf"(?ims)^###\s*{re.escape(name)}\s*$"
            rf"\s*(.*?)(?=^###\s|\Z)",
            block,
        )

        if not found:
            return ""

        return _clean(
            found.group(1)
        )

    for index, match in enumerate(matches):

        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(text)
        )

        block = text[start:end]

        scenes.append(
            {
                "scene_number": int(
                    match.group(1)
                ),
                "title": field(
                    block,
                    "Scene Title",
                ),
                "purpose": field(
                    block,
                    "Purpose",
                ),
                "information": field(
                    block,
                    "Information",
                ),
                "visual": (
                    field(
                        block,
                        "Visual Description",
                    )
                    or
                    field(
                        block,
                        "Visuals",
                    )
                ),
                "transition": field(
                    block,
                    "Transition",
                ),
                "visual_prompt": field(
                    block,
                    "Image Prompt",
                ),
                "video_prompt": field(
                    block,
                    "Video Prompt",
                ),
            }
        )

    return scenes


# ==========================================================
# STORY DATA
# ==========================================================

def _storytelling_data(
    story_plan: Any,
) -> Dict[str, Any]:

    if not isinstance(
        story_plan,
        dict,
    ):
        return {}

    data = story_plan.get(
        "storytelling"
    )

    return (
        data
        if isinstance(data, dict)
        else {}
    )


# ==========================================================
# CHARACTER EXTRACTION
# ==========================================================

def _extract_characters(
    story_plan: Any,
) -> List[Dict[str, str]]:

    candidates = None

    if isinstance(
        story_plan,
        dict,
    ):

        storytelling = _storytelling_data(
            story_plan
        )

        candidates = (
            storytelling.get(
                "characters"
            )
            or story_plan.get(
                "characters"
            )
            or story_plan.get(
                "character_bible"
            )
        )

    if isinstance(
        candidates,
        dict,
    ):
        candidates = list(
            candidates.values()
        )

    if not isinstance(
        candidates,
        list,
    ):
        candidates = []

    characters = []

    for item in candidates[:3]:

        if isinstance(
            item,
            dict,
        ):

            name = _clean(
                item.get("name")
            )

            role = _clean(
                item.get("role")
            )

            personality = _clean(
                item.get("personality")
            )

            appearance = _clean(
                item.get("appearance")
            )

            clothing = _clean(
                item.get("clothing")
                or item.get("accessories")
                or item.get(
                    "clothing_accessories"
                )
            )

        else:

            name = _clean(item)

            role = ""
            personality = ""
            appearance = ""
            clothing = ""

        if name:

            characters.append(
                {
                    "name": name,
                    "role": role,
                    "personality": personality,
                    "appearance": appearance,
                    "clothing": clothing,
                }
            )

    # ------------------------------------------------------
    # Scene-level character fallback
    # ------------------------------------------------------

    if (
        not characters
        and isinstance(
            story_plan,
            dict,
        )
    ):

        for scene in _extract_scenes(
            story_plan
        ):

            raw = scene.get(
                "characters"
            )

            if not isinstance(
                raw,
                list,
            ):
                continue

            for item in raw[:3]:

                if (
                    isinstance(
                        item,
                        dict,
                    )
                    and _clean(
                        item.get("name")
                    )
                ):

                    characters.append(
                        {
                            "name": _clean(
                                item.get(
                                    "name"
                                )
                            ),
                            "role": _clean(
                                item.get(
                                    "role"
                                )
                            ),
                            "personality": _clean(
                                item.get(
                                    "personality"
                                )
                            ),
                            "appearance": _clean(
                                item.get(
                                    "appearance"
                                )
                            ),
                            "clothing": _clean(
                                item.get(
                                    "clothing"
                                )
                                or item.get(
                                    "accessories"
                                )
                            ),
                        }
                    )

            break

    # ------------------------------------------------------
    # Remove duplicates
    # ------------------------------------------------------

    unique = []
    seen = set()

    for character in characters:

        key = character[
            "name"
        ].lower()

        if key not in seen:

            seen.add(key)

            unique.append(
                character
            )

    return unique[:3]


# ==========================================================
# STORY MODE DETECTION
# ==========================================================

def _is_story_mode(
    content_style: str,
    story_plan: Any,
) -> bool:

    style = _clean(
        content_style
    ).lower()

    story_keywords = [
        "character story",
        "story",
        "short film",
        "storytelling",
        "fiction",
        "drama",
        "roleplay",
        "role play",
        "skit",
        "animated story",
    ]

    if any(
        keyword in style
        for keyword in story_keywords
    ):
        return True

    characters = _extract_characters(
        story_plan
    )

    if characters:

        data = _storytelling_data(
            story_plan
        )

        mode = _clean(
            data.get("mode")
        ).lower()

        if (
            "story" in mode
            or "character" in mode
            or "film" in mode
        ):
            return True

    return False


# ==========================================================
# SCENE HELPERS
# ==========================================================

def _scene_information(
    scene: Dict[str, Any],
) -> str:

    return _remove_noise(
        scene.get("information")
        or scene.get("claim")
        or scene.get("narration")
        or scene.get("event")
        or scene.get("action")
        or scene.get("story")
        or scene.get("description")
        or ""
    )


def _scene_visual(
    scene: Dict[str, Any],
) -> str:

    visual = _remove_noise(
        scene.get(
            "visual"
        )
        or scene.get(
            "visuals"
        )
        or scene.get(
            "visual_description"
        )
        or ""
    )

    if not visual:
        return (
            "A child-friendly scene "
            "showing the story action clearly."
        )

    # Remove oversized character-bible blocks
    # if Story Planner included them.
    visual = re.sub(
        r"(?is)Character bible:.*?(?=Scene\s+\d+\s*:|$)",
        "",
        visual,
    )

    visual = re.sub(
        r"(?is)All listed characters must keep.*",
        "",
        visual,
    )

    visual = _clean(
        visual
    )

    return (
        visual
        or
        "A child-friendly scene "
        "showing the story action clearly."
    )


# ==========================================================
# COMPACT BLUEPRINT
# ==========================================================

def _compact_blueprint(
    story_plan: Any,
    length: str,
    tone: str,
    audience: str,
    content_style: str,
) -> Dict[str, Any]:

    if isinstance(
        story_plan,
        dict,
    ):

        topic = _clean(
            story_plan.get(
                "topic"
            )
        )

        goal = _clean(
            story_plan.get(
                "goal"
            )
        )

        hook = _clean(
            story_plan.get(
                "hook"
            )
        )

        story = _clean(
            story_plan.get(
                "story"
            )
            or story_plan.get(
                "story_overview"
            )
        )

        ending = _clean(
            story_plan.get(
                "ending"
            )
            or story_plan.get(
                "conclusion"
            )
        )

    else:

        topic = ""
        goal = ""
        hook = ""
        story = ""
        ending = ""

    raw_scenes = _extract_scenes(
        story_plan
    )

    scenes = []

    for index, scene in enumerate(
        raw_scenes,
        1,
    ):

        scenes.append(
            {
                "scene": _scene_number(
                    scene,
                    index,
                ),
                "title": _clean(
                    scene.get(
                        "title"
                    )
                    or scene.get(
                        "name"
                    )
                    or scene.get(
                        "purpose"
                    )
                ),
                "purpose": _clean(
                    scene.get(
                        "purpose"
                    )
                ),
                "information": _scene_information(
                    scene
                ),
                "visual": _scene_visual(
                    scene
                ),
                "transition": _clean(
                    scene.get(
                        "transition"
                    )
                ),
            }
        )

    characters = _extract_characters(
        story_plan
    )

    story_mode = _is_story_mode(
        content_style,
        story_plan,
    )

    # Strong recognition from planner.
    if characters:

        data = _storytelling_data(
            story_plan
        )

        mode = _clean(
            data.get("mode")
        ).lower()

        if (
            "story" in mode
            or "character" in mode
            or "film" in mode
        ):
            story_mode = True

    return {
        "topic": topic,
        "goal": goal,
        "hook": hook,
        "story": story,
        "ending": ending,
        "length": (
            _clean(length)
            or "60 Seconds"
        ),
        "tone": (
            _clean(tone)
            or "Natural"
        ),
        "audience": (
            _clean(audience)
            or "General Viewers"
        ),
        "content_style": (
            _clean(content_style)
            or "Documentary"
        ),
        "story_mode": story_mode,
        "characters": characters,
        "scenes": scenes,
    }


# ==========================================================
# CHARACTER BIBLE
# ==========================================================

def _character_bible(
    blueprint: Dict[str, Any],
) -> str:

    characters = blueprint.get(
        "characters",
        [],
    )

    if not characters:
        return (
            "No explicit character "
            "bible was supplied."
        )

    parts = []

    for index, character in enumerate(
        characters,
        1,
    ):

        parts.append(
            f"Character {index}: "
            f"{character['name']}; "
            f"role: "
            f"{character['role'] or 'not specified'}; "
            f"personality: "
            f"{character['personality'] or 'not specified'}; "
            f"appearance: "
            f"{character['appearance'] or 'not specified'}; "
            f"clothing/accessories: "
            f"{character['clothing'] or 'not specified'}."
        )

    return " ".join(parts)


# ==========================================================
# SCENE PACKET
# ==========================================================

def _scene_packet(
    blueprint: Dict[str, Any],
) -> str:

    lines = []

    for scene in blueprint[
        "scenes"
    ]:

        lines.append(
            f"SCENE {scene['scene']}: "
            f"title={scene['title'] or 'not specified'}; "
            f"purpose={scene['purpose'] or 'not specified'}; "
            f"information={scene['information'] or 'not specified'}; "
            f"visual={scene['visual'] or 'not specified'}"
        )

    return "\n".join(lines)


# ==========================================================
# OLLAMA
# ==========================================================

def _call_ollama(
    prompt: str,
) -> str:

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.65,
            "top_p": 0.90,
            "num_predict": OLLAMA_NUM_PREDICT,
            "num_ctx": OLLAMA_NUM_CTX,
        },
    }

    print(
        f"[SCRIPT AGENT] Calling Ollama "
        f"{OLLAMA_MODEL}..."
    )

    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=OLLAMA_TIMEOUT_SECONDS,
    )

    response.raise_for_status()

    data = response.json()

    result = _clean(
        data.get(
            "response"
        )
    )

    if not result:
        raise RuntimeError(
            "Ollama returned an empty response."
        )

    return result


# ==========================================================
# PROMPT
# ==========================================================

def _build_prompt(
    blueprint: Dict[str, Any],
) -> str:

    minimum, maximum = _duration_range(
        blueprint["length"]
    )

    scene_count = len(
        blueprint["scenes"]
    )

    characters = _character_bible(
        blueprint
    )

    scene_packet = _scene_packet(
        blueprint
    )

    if blueprint[
        "story_mode"
    ]:

        mode_rules = f"""
CHARACTER STORY MODE

This is a FICTIONAL STORY.

CENTRAL TOPIC:
{blueprint['topic']}

The topic is the actual subject of the story.

CRITICAL RULES:

1. Build a real story ABOUT the topic.

2. Do NOT replace the topic with a random generic adventure.

3. Do NOT use the old red-kite story.

4. Do NOT use a kite, bird, tree-climbing rescue,
   lost toy, or unrelated adventure unless the topic
   itself specifically requires it.

5. The topic must affect the actual events of every
   relevant scene.

6. Use the exact character names from the character bible.

7. Never replace the characters with Maya, Tara, Alex,
   Ananya, etc.

8. Keep all character identities consistent.

9. Use the supplied personalities and roles.

10. The story should have:
    discovery -> problem -> plan -> action ->
    challenge -> resolution.

11. Each scene must move the story forward.

12. The central object/problem must be specific to
    the topic.

13. If the topic is:
    "A Girl Builds a Tiny Weather Station"

    the story should actually involve:
    building the weather station,
    sensors/instruments,
    observing weather,
    collecting measurements,
    a weather-related challenge,
    and learning from the results.

14. Do NOT turn a fictional story into a documentary.

15. Fictional plot events are allowed.

16. Dialogue may be used naturally.

17. Every scene must contain meaningful narration.

18. Do not use generic filler such as:
    "something unusual happened",
    "the situation changed",
    "the problem became clear",
    "they learned something important".

Instead, describe the actual event.
"""

    else:

        mode_rules = """
FACTUAL / DOCUMENTARY MODE

Use ONLY information supplied by the Story Planner.

Do not invent:
- facts
- dates
- statistics
- people
- locations
- quotes
- scientific claims
- historical events

Do not create fictional dialogue.
"""

    return f"""
You are an expert YouTube Shorts script writer.

Create a complete six-scene spoken script.

TOPIC:
{blueprint['topic']}

CONTENT STYLE:
{blueprint['content_style']}

AUDIENCE:
{blueprint['audience']}

TONE:
{blueprint['tone']}

GOAL:
{blueprint['goal']}

VIDEO LENGTH:
{blueprint['length']}

TOTAL SPOKEN WORD TARGET:
{minimum}-{maximum}

NUMBER OF SCENES:
{scene_count}

HOOK:
{blueprint['hook']}

STORY OVERVIEW:
{blueprint['story']}

ENDING:
{blueprint['ending']}

CHARACTER BIBLE:
{characters}

STORY PLANNER SCENES:
{scene_packet}

{mode_rules}

GENERAL RULES:

- Write natural spoken English.
- Make the narration engaging.
- Do not mention Story Planner.
- Do not mention blueprint.
- Do not mention AI.
- Do not mention metadata.
- Do not mention word count.
- Do not mention prompts.
- Do not repeat sentences.
- Do not use generic template stories.
- Exactly {scene_count} scenes.
- Each scene must have narration.
- Keep the total narration around
  {minimum}-{maximum} words.

RETURN ONLY THIS FORMAT:

SCENE 1:
NARRATION: ...
DIALOGUE: ...

SCENE 2:
NARRATION: ...
DIALOGUE: ...

SCENE 3:
NARRATION: ...
DIALOGUE: ...

SCENE 4:
NARRATION: ...
DIALOGUE: ...

SCENE 5:
NARRATION: ...
DIALOGUE: ...

SCENE 6:
NARRATION: ...
DIALOGUE: ...

For factual videos:
DIALOGUE: NONE
""".strip()


# ==========================================================
# PARSER
# ==========================================================

def _parse_output(
    text: str,
    expected: int,
) -> Tuple[
    List[str],
    List[str],
]:

    value = _remove_markdown_fences(
        text
    )

    matches = list(
        re.finditer(
            r"(?im)(?:^|\n)\s*SCENE\s+(\d+)\s*:\s*",
            value,
        )
    )

    if len(matches) != expected:
        return [], []

    narrations = []
    dialogues = []

    for index, match in enumerate(
        matches
    ):

        number = int(
            match.group(1)
        )

        if number != index + 1:
            return [], []

        start = match.end()

        end = (
            matches[index + 1].start()
            if index + 1 < len(matches)
            else len(value)
        )

        block = value[
            start:end
        ]

        narration_match = re.search(
            r"(?is)NARRATION\s*:\s*(.*?)(?=\n\s*DIALOGUE\s*:|\Z)",
            block,
        )

        dialogue_match = re.search(
            r"(?is)DIALOGUE\s*:\s*(.*?)(?=\Z)",
            block,
        )

        narration = (
            _clean(
                narration_match.group(1)
            )
            if narration_match
            else ""
        )

        dialogue = (
            _clean(
                dialogue_match.group(1)
            )
            if dialogue_match
            else ""
        )

        if dialogue.upper() == "NONE":
            dialogue = ""

        narrations.append(
            narration
        )

        dialogues.append(
            dialogue
        )

    return (
        narrations,
        dialogues,
    )


# ==========================================================
# VALIDATION
# ==========================================================

def _topic_words(topic: str) -> List[str]:
    """Return meaningful words from the current topic."""
    words = re.findall(r"[A-Za-z0-9]+", _clean(topic).lower())
    stop = {
        "a", "an", "the", "who", "that", "this", "and", "of",
        "to", "from", "with", "for", "in", "on", "is", "are",
        "was", "were", "girl", "boy", "young", "person", "kid",
        "kids", "child", "children",
    }
    return [w for w in words if w not in stop and len(w) > 2]


def _legacy_story_detected(
    narrations: List[str],
    blueprint: Dict[str, Any],
) -> bool:
    """Reject the known old kite/bird story when the current topic is unrelated."""
    text = _clean(" ".join(narrations)).lower()
    topic = _clean(blueprint.get("topic", "")).lower()

    legacy_terms = {
        "kite", "bird", "tree", "rope", "hill", "branch",
        "happy bird", "safest way back", "caught in a tree",
    }

    topic_mentions_legacy = any(term in topic for term in legacy_terms)
    return (not topic_mentions_legacy) and any(term in text for term in legacy_terms)


def _topic_relevant(
    narrations: List[str],
    blueprint: Dict[str, Any],
) -> bool:
    """Make sure an accepted Qwen draft is actually about the current topic."""
    topic = _clean(blueprint.get("topic", ""))
    if not topic:
        return True

    text = _clean(" ".join(narrations)).lower()
    words = _topic_words(topic)

    # The known legacy story is always invalid unless the topic itself asks for it.
    if _legacy_story_detected(narrations, blueprint):
        return False

    if not words:
        return True

    # For a topic such as "A Girl Builds a Tiny Weather Station", requiring
    # at least two meaningful topic terms prevents generic adventures while
    # still allowing natural narration that does not repeat the full title.
    matches = sum(1 for word in set(words) if re.search(rf"\b{re.escape(word)}\b", text))
    required = 1 if len(words) == 1 else min(3, len(words))

    return matches >= required


def _valid_narration(
    narrations: List[str],
    blueprint: Dict[str, Any],
) -> bool:
    if len(narrations) != len(blueprint["scenes"]):
        return False

    minimum, maximum = _duration_range(blueprint["length"])
    total = _word_count(" ".join(narrations))

    if not (minimum <= total <= maximum):
        return False

    per_scene_min = max(
        10,
        int(minimum / len(narrations) * 0.50),
    )

    per_scene_max = max(
        55,
        int(maximum / len(narrations) * 2.0),
    )

    for narration in narrations:
        count = _word_count(narration)
        if count < per_scene_min or count > per_scene_max:
            return False
        if not re.search(r"[.!?]$", _clean(narration)):
            return False

    # This is the critical fix: valid formatting/word count is not enough.
    # The generated narration must also belong to the current topic.
    if not _topic_relevant(narrations, blueprint):
        print("[SCRIPT AGENT] Rejected narration because it does not match the current topic.")
        return False

    return True


# ==========================================================
# TOPIC-SPECIFIC FALLBACK
# ==========================================================

def _topic_phrase(
    blueprint: Dict[str, Any],
) -> str:
    topic = _clean(blueprint.get("topic"))
    return topic or "the current project"


def _fallback_scene_text(
    scene: Dict[str, Any],
) -> str:
    """Get the actual Story Planner event/action text, not just factual information."""
    candidates = [
        scene.get("narration"),
        scene.get("event"),
        scene.get("action"),
        scene.get("story"),
        scene.get("description"),
        scene.get("purpose"),
        scene.get("information"),
        scene.get("claim"),
    ]

    for value in candidates:
        text = _remove_noise(value)
        if text:
            return text

    return ""


def _fallback_story(
    blueprint: Dict[str, Any],
) -> List[str]:
    """
    Topic-driven fallback for Character Story mode.

    Priority:
        1. Use the actual Story Planner scene events.
        2. Otherwise create a topic-specific six-scene story.

    IMPORTANT:
        Never use a hard-coded unrelated adventure.
    """
    topic = _topic_phrase(blueprint)

    characters = blueprint.get("characters", [])
    names = [
        _clean(item.get("name"))
        for item in characters
        if isinstance(item, dict) and _clean(item.get("name"))
    ]

    if not names:
        names = ["the main character"]

    a = names[0]
    b = names[1] if len(names) > 1 else a
    c = names[2] if len(names) > 2 else b

    scenes = blueprint.get("scenes", [])
    planner_text: List[str] = []

    if isinstance(scenes, list):
        for scene in scenes:
            if isinstance(scene, dict):
                text = _fallback_scene_text(scene)
                if text:
                    planner_text.append(text)

    # If the planner has meaningful scene material, preserve it. This is the
    # safest fallback because it cannot silently switch to another story.
    if len(planner_text) >= len(scenes) and len(planner_text) >= 1:
        return planner_text[:len(scenes)]

    # If some planner scenes are usable, combine them with topic-specific
    # bridge narration rather than discarding the useful planner information.
    if planner_text and len(scenes) == 6:
        result = []
        for i, scene in enumerate(scenes):
            text = _fallback_scene_text(scene) if isinstance(scene, dict) else ""
            if text:
                result.append(text)
            else:
                result.append(
                    f"{a} continues working on {topic}. {b} and {c} help with the next planned step."
                )
        return result

    # Safe topic-specific fallback. It contains no kite/bird/tree rescue plot.
    return [
        (
            f"{a} begins working on {topic}. "
            f"{b} and {c} join in, helping turn the idea into a real project."
        ),
        (
            f"The friends gather the materials needed for {topic}. "
            f"{a} leads the project while {b} and {c} carefully prepare each part."
        ),
        (
            f"While building {topic}, the friends notice a problem. "
            f"They stop, examine what happened, and decide what needs to change."
        ),
        (
            f"{a}, {b}, and {c} test {topic} again. "
            f"They make a useful adjustment and watch closely to see what happens."
        ),
        (
            f"The new approach begins to work. "
            f"The friends observe the result of {topic} and become excited about what they discovered."
        ),
        (
            f"By the end, {a}, {b}, and {c} are proud of {topic}. "
            f"They learn that curiosity, patience, careful testing, and teamwork can turn a simple idea into something useful."
        ),
    ]


# ==========================================================
# FACTUAL FALLBACK
# ==========================================================

def _fallback_factual(
    blueprint: Dict[str, Any],
) -> List[str]:
    scenes = blueprint["scenes"]
    result: List[str] = []

    for index, scene in enumerate(scenes, 1):
        information = _scene_information(scene)
        if information:
            result.append(information)
        else:
            result.append(
                f"{_topic_phrase(blueprint)} is explained through the specific detail planned for scene {index}."
            )

    return result


# ==========================================================
# FALLBACK WORD ADJUSTMENT
# ==========================================================

def _adjust_story_length(
    blueprint: Dict[str, Any],
    narrations: List[str],
) -> List[str]:
    minimum, maximum = _duration_range(blueprint["length"])

    if not narrations:
        return narrations

    additions = [
        "The friends carefully check the result before continuing.",
        "Each step helps them understand the project better.",
        "Working together makes the challenge easier to solve.",
        "They keep testing until the idea makes sense.",
        "The result gives them a useful lesson from the experience.",
    ]

    index = 0
    while _word_count(" ".join(narrations)) < minimum:
        target = min(
            range(len(narrations)),
            key=lambda i: _word_count(narrations[i]),
        )
        base = _clean(narrations[target]).rstrip(".!?")
        narrations[target] = _clean(
            f"{base}. {additions[index % len(additions)]}"
        )
        index += 1
        if index > 30:
            break

    while _word_count(" ".join(narrations)) > maximum:
        target = max(
            range(len(narrations)),
            key=lambda i: _word_count(narrations[i]),
        )
        sentences = _sentence_list(narrations[target])
        if len(sentences) <= 1:
            break
        sentences.pop()
        narrations[target] = _clean(" ".join(sentences))

    return narrations


# ==========================================================
# FALLBACK BUILDER
# ==========================================================

def _build_fallback(
    blueprint: Dict[str, Any],
) -> str:
    if blueprint["story_mode"]:
        narrations = _fallback_story(blueprint)
        narrations = _adjust_story_length(blueprint, narrations)
    else:
        narrations = _fallback_factual(blueprint)

    expected = len(blueprint["scenes"])

    if len(narrations) < expected:
        while len(narrations) < expected:
            narrations.append(
                f"{_topic_phrase(blueprint)} continues through the next planned step."
            )

    narrations = narrations[:expected]

    return _assemble_script(
        blueprint,
        narrations,
        [""] * expected,
    )


# ==========================================================
# CHARACTER ACTIONS
# ==========================================================

def _character_actions(
    blueprint: Dict[str, Any],
    index: int,
) -> str:

    characters = blueprint.get(
        "characters",
        [],
    )

    names = [
        item["name"]
        for item in characters
        if item.get("name")
    ]

    if not names:
        return "No character action required."

    if index == 0:
        return (
            f"{names[0]} discovers or begins "
            f"the topic-related situation while "
            f"{', '.join(names[1:]) or 'the others'} react naturally."
        )

    if index == 1:
        return (
            f"{names[0]} investigates the problem. "
            f"{', '.join(names[1:]) or 'The others'} "
            f"help understand what went wrong."
        )

    if index == 2:
        return (
            f"{names[0]} proposes a plan while "
            f"{', '.join(names[1:]) or 'the others'} "
            f"help put the plan into action."
        )

    if index == 3:
        return (
            f"{', '.join(names)} work together, "
            f"with each character contributing a visible action."
        )

    if index == 4:
        return (
            f"{', '.join(names)} see progress and "
            f"react with relief, excitement, and determination."
        )

    return (
        f"{', '.join(names)} share a warm final moment "
        f"after completing the topic-related challenge."
    )


# ==========================================================
# CHARACTER EXPRESSIONS
# ==========================================================

def _character_expression(
    index: int,
) -> str:

    expressions = [
        "curious and alert",
        "surprised and thoughtful",
        "worried but determined",
        "focused and energetic",
        "relieved and excited",
        "happy and proud",
    ]

    return expressions[
        min(
            index,
            len(expressions) - 1,
        )
    ]


# ==========================================================
# ASSEMBLE FINAL SCRIPT
# ==========================================================

def _assemble_script(
    blueprint: Dict[str, Any],
    narrations: List[str],
    dialogues: List[str],
) -> str:

    output = [
        "# Final Production Script"
    ]

    duration = _duration_each(
        blueprint["length"]
    )

    character_bible = _character_bible(
        blueprint
    )

    story_mode = blueprint[
        "story_mode"
    ]

    for index, scene in enumerate(
        blueprint["scenes"]
    ):

        narration = (
            _clean(
                narrations[index]
            )
            if index < len(
                narrations
            )
            else ""
        )

        dialogue = (
            _clean(
                dialogues[index]
            )
            if index < len(
                dialogues
            )
            else ""
        )

        visual = _scene_visual(
            scene
        )

        if story_mode:

            actions = _character_actions(
                blueprint,
                index,
            )

            expression = _character_expression(
                index
            )

            image_prompt = (
                f"Create a 16:9 child-friendly "
                f"2D animated scene for the story "
                f"'{blueprint['topic']}'. "
                f"CHARACTER BIBLE: "
                f"{character_bible}. "
                f"SCENE ACTION: "
                f"{actions}. "
                f"SCENE NARRATION: "
                f"{narration}. "
                f"FACIAL EXPRESSION: "
                f"{expression}. "
                f"VISUAL SETTING: "
                f"{visual}. "
                f"Keep all named characters visually "
                f"consistent across every scene. "
                f"No text, watermark, logo, or unrelated characters."
            )

            video_prompt = (
                f"Animate a 16:9 children's cartoon scene "
                f"for '{blueprint['topic']}'. "
                f"Use the exact character bible: "
                f"{character_bible}. "
                f"Animate this action: "
                f"{actions}. "
                f"Characters should show "
                f"{expression} expressions. "
                f"Keep clothing, colors, facial features, "
                f"body proportions and character identities "
                f"consistent with previous scenes. "
                f"Use gentle natural movement. "
                f"No text or logos."
            )

            character_actions = actions
            emotion = expression

        else:

            image_prompt = (
                f"Create a 16:9 visual explaining "
                f"'{blueprint['topic']}'. "
                f"Show: {visual}. "
                f"Make the scene clear and visually relevant "
                f"to the topic. "
                f"No text, watermark, or logos."
            )

            video_prompt = (
                f"Animate a 16:9 scene about "
                f"'{blueprint['topic']}'. "
                f"Show the described visual naturally: "
                f"{visual}. "
                f"Use restrained camera movement "
                f"and no unrelated content."
            )

            character_actions = "None"
            emotion = "Focused and informative"

        output.extend(
            [
                "",
                f"## Scene {index + 1}",

                "### Scene Title",
                (
                    _clean(
                        scene.get(
                            "title"
                        )
                    )
                    or
                    f"Scene {index + 1}"
                ),

                "### Purpose",
                (
                    _clean(
                        scene.get(
                            "purpose"
                        )
                    )
                    or
                    "Story development"
                ),

                "### Estimated Duration",
                duration,

                "### Narration",
                narration,

                "### Voice Over Style",
                (
                    f"{blueprint['tone']} narrator, "
                    f"clear delivery, natural pacing."
                ),

                "### Character",
                (
                    character_bible
                    if story_mode
                    else
                    "None"
                ),

                "### Dialogue",
                (
                    dialogue
                    if dialogue
                    else
                    "None"
                ),

                "### Character Actions",
                character_actions,

                "### Facial Expressions",
                emotion,

                "### Body Language",
                (
                    "Natural movement matching the scene "
                    "and character emotions."
                    if story_mode
                    else
                    "None"
                ),

                "### Environment Details",
                visual,

                "### Visual Description",
                visual,

                "### Camera Shot",
                (
                    "Wide or medium cinematic shot, "
                    "with close-up emphasis when useful."
                ),

                "### Camera Movement",
                (
                    "Gentle push-in, tracking, "
                    "or controlled movement matching the action."
                ),

                "### Lighting",
                (
                    "Warm, coherent lighting appropriate "
                    "to the story and visual style."
                ),

                "### Color Palette",
                (
                    "Consistent colors matching the "
                    "story world and visual style."
                ),

                "### Background Music",
                (
                    "Low-volume background music "
                    "supporting the narration."
                ),

                "### Sound Effects",
                (
                    "Subtle effects supporting "
                    "important scene actions."
                ),

                "### Image Prompt",
                image_prompt,

                "### Video Prompt",
                video_prompt,

                "### Negative Prompt",
                (
                    "blurry, low quality, distorted face, "
                    "duplicate character, extra character, "
                    "inconsistent character design, "
                    "different clothing, watermark, text, logo"
                ),

                "### Transition",
                (
                    _clean(
                        scene.get(
                            "transition"
                        )
                    )
                    or
                    "Clean cut"
                ),

                "### Editing Notes",
                (
                    "Synchronize scene timing with "
                    "narration, character actions, "
                    "and visual movement."
                ),

                "### Emotion",
                emotion,
            ]
        )

    return "\n".join(
        output
    ).strip()


# ==========================================================
# FALLBACK WORD ADJUSTMENT
# ==========================================================

def _adjust_story_length(
    blueprint: Dict[str, Any],
    narrations: List[str],
) -> List[str]:

    minimum, maximum = _duration_range(
        blueprint["length"]
    )

    total = _word_count(
        " ".join(
            narrations
        )
    )

    # ------------------------------------------------------
    # Add a little material if needed.
    # ------------------------------------------------------

    if total < minimum:

        narrations[-1] = _clean(
            narrations[-1]
            + " Their teamwork helps turn the challenge into a useful lesson."
        )

    # ------------------------------------------------------
    # Trim only if necessary.
    # ------------------------------------------------------

    while (
        _word_count(
            " ".join(
                narrations
            )
        )
        > maximum
    ):

        index = max(
            range(
                len(
                    narrations
                )
            ),
            key=lambda i:
            _word_count(
                narrations[i]
            ),
        )

        sentences = _sentence_list(
            narrations[index]
        )

        if len(sentences) <= 1:
            break

        sentences.pop()

        narrations[index] = _clean(
            " ".join(
                sentences
            )
        )

    return narrations


# ==========================================================
# MAIN PUBLIC FUNCTION
# ==========================================================

def generate_script(
    story_plan: Any,
    length: str,
    tone: str,
    audience: str,
    content_style: str,
) -> str:

    blueprint = _compact_blueprint(
        story_plan=story_plan,
        length=length,
        tone=tone,
        audience=audience,
        content_style=content_style,
    )

    if not blueprint[
        "scenes"
    ]:

        raise ValueError(
            "Story Planner blueprint contains "
            "no usable scenes."
        )

    print("")
    print(
        "=============================================="
    )
    print(
        "[SCRIPT AGENT] STARTING"
    )
    print(
        "=============================================="
    )

    print(
        f"[SCRIPT AGENT] Topic: "
        f"{blueprint['topic']}"
    )

    print(
        f"[SCRIPT AGENT] Mode: "
        f"{'CHARACTER STORY' if blueprint['story_mode'] else 'FACTUAL'}"
    )

    print(
        f"[SCRIPT AGENT] Characters: "
        f"{len(blueprint['characters'])}"
    )

    print(
        "[SCRIPT AGENT] Character names: "
        + ", ".join(
            x["name"]
            for x in blueprint[
                "characters"
            ]
        )
    )

    print(
        f"[SCRIPT AGENT] Scenes: "
        f"{len(blueprint['scenes'])}"
    )

    print(
        f"[SCRIPT AGENT] Target: "
        f"{_duration_range(blueprint['length'])} words"
    )

    print(
        "=============================================="
    )

    # ------------------------------------------------------
    # DIAGNOSTIC
    # ------------------------------------------------------

    if blueprint[
        "story_mode"
    ]:

        print(
            "[SCRIPT AGENT] CHARACTER STORY TOPIC:"
        )

        print(
            blueprint["topic"]
        )

        print(
            "[SCRIPT AGENT] CHARACTER BIBLE:"
        )

        print(
            _character_bible(
                blueprint
            )
        )

    # ------------------------------------------------------
    # Ask Qwen
    # ------------------------------------------------------

    try:

        prompt = _build_prompt(
            blueprint
        )

        raw = _call_ollama(
            prompt
        )

        narrations, dialogues = _parse_output(
            raw,
            len(
                blueprint[
                    "scenes"
                ]
            ),
        )

        if _valid_narration(
            narrations,
            blueprint,
        ):

            print(
                "[SCRIPT AGENT] "
                "Qwen output accepted."
            )

            print(
                "[SCRIPT AGENT] "
                f"Spoken words: "
                f"{_word_count(' '.join(narrations))}"
            )

            return _assemble_script(
                blueprint,
                narrations,
                dialogues,
            )

        print(
            "[SCRIPT AGENT] Qwen output failed "
            "validation."
        )

        print(
            "[SCRIPT AGENT] Using "
            "TOPIC-DRIVEN fallback."
        )

    except requests.exceptions.Timeout:

        print(
            "[SCRIPT AGENT] Ollama timeout."
        )

        print(
            "[SCRIPT AGENT] Using "
            "TOPIC-DRIVEN fallback."
        )

    except requests.exceptions.RequestException as exc:

        print(
            f"[SCRIPT AGENT] Ollama request failed: {exc}"
        )

        print(
            "[SCRIPT AGENT] Using "
            "TOPIC-DRIVEN fallback."
        )

    except Exception as exc:

        print(
            f"[SCRIPT AGENT] Error: {exc}"
        )

        print(
            "[SCRIPT AGENT] Using "
            "TOPIC-DRIVEN fallback."
        )

    # ------------------------------------------------------
    # FALLBACK
    # ------------------------------------------------------

    if blueprint[
        "story_mode"
    ]:

        narrations = _fallback_story(
            blueprint
        )

        narrations = _adjust_story_length(
            blueprint,
            narrations,
        )

    else:

        narrations = _fallback_factual(
            blueprint
        )

    dialogues = [
        ""
        for _ in blueprint[
            "scenes"
        ]
    ]

    result = _assemble_script(
        blueprint,
        narrations,
        dialogues,
    )

    print(
        "[SCRIPT AGENT] Fallback generated."
    )

    print(
        f"[SCRIPT AGENT] Fallback spoken words: "
        f"{_word_count(' '.join(narrations))}"
    )

    return result


# ==========================================================
# PUBLIC API
# ==========================================================

__all__ = [
    "generate_script"
]