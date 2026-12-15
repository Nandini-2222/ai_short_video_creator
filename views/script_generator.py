"""
Simple, topic-independent YouTube Script Agent.

Public API:
    generate_script(story_plan, length, tone, audience, content_style)

Uses:
    - Ollama / Qwen 2.5 7B for spoken narration when available.
    - Story Planner blueprint as the source of truth for factual videos.
    - Story Planner character bible for Character Story / Story / Short Film videos.
    - Deterministic fallback if Ollama is unavailable.

Important:
    Fictional character stories are allowed to invent a concrete story plot.
    Factual/documentary videos must not invent facts.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

import requests

from database.session import save_script


OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"
OLLAMA_TIMEOUT_SECONDS = 90

# Faster generation for YouTube scripts
OLLAMA_NUM_PREDICT = 900
OLLAMA_NUM_CTX = 2048

DURATION_RULES = {
    "30 Seconds": (65, 75),
    "60 Seconds": (130, 150),
    "90 Seconds": (195, 225),
    "3 Minutes": (390, 450),
    "5 Minutes": (650, 750),
}
DEFAULT_RANGE = (130, 150)


# ---------------------------------------------------------------------------
# Basic helpers
# ---------------------------------------------------------------------------

def _clean(value: Any) -> str:
    if value is None:
        return ""
    text = str(value)
    text = text.replace("\\:", ":").replace("\\-", "-")
    text = text.replace("\\'", "'").replace('\\"', '"')
    text = text.replace("\\,", ",").replace("\\;", ";")
    return " ".join(text.split()).strip()


def _word_count(text: str) -> int:
    return len(_clean(text).split())


def _count_spoken_words(script: str) -> int:
    blocks = re.findall(
        r"(?ims)^###\s*Narration\s*$\s*(.*?)(?=^###\s|\Z)",
        script,
    )
    return _word_count(" ".join(blocks))


def _duration_range(length: str) -> Tuple[int, int]:
    return DURATION_RULES.get(_clean(length), DEFAULT_RANGE)


def _duration_each(length: str) -> str:
    return {
        "30 Seconds": "5-7 seconds",
        "60 Seconds": "9-12 seconds",
        "90 Seconds": "12-16 seconds",
        "3 Minutes": "25-35 seconds",
        "5 Minutes": "45-55 seconds",
    }.get(_clean(length), "9-12 seconds")


def _remove_markdown_fences(text: str) -> str:
    value = _clean(text)
    value = re.sub(r"^```(?:text|markdown)?\s*", "", value, flags=re.I)
    value = re.sub(r"\s*```$", "", value)
    return _clean(value)


def _remove_noise(value: Any) -> str:
    text = _clean(value)
    if not text:
        return ""
    text = re.sub(r"https?://\S+", "", text)
    return _clean(text)


def _sentence_list(text: str) -> List[str]:
    text = _clean(text)
    if not text:
        return []
    return [
        _clean(x)
        for x in re.split(r"(?<=[.!?])\s+", text)
        if _clean(x)
    ]


# ---------------------------------------------------------------------------
# Story Planner extraction
# ---------------------------------------------------------------------------

def _scene_number(scene: Dict[str, Any], fallback: int) -> int:
    value = scene.get("scene_number", scene.get("scene", fallback))
    try:
        return int(value)
    except Exception:
        return fallback


def _extract_scenes(story_plan: Any) -> List[Dict[str, Any]]:
    if isinstance(story_plan, dict):
        raw = story_plan.get("scenes", [])
        if isinstance(raw, list):
            result = [x for x in raw if isinstance(x, dict)]
            result.sort(key=lambda x: _scene_number(x, 999))
            return result

    text = _clean(story_plan)
    if not text:
        return []

    matches = list(re.finditer(r"(?im)^##\s*Scene\s+(\d+)\s*$", text))
    scenes: List[Dict[str, Any]] = []

    def field(block: str, name: str) -> str:
        found = re.search(
            rf"(?ims)^###\s*{re.escape(name)}\s*$\s*(.*?)(?=^###\s|\Z)",
            block,
        )
        return _clean(found.group(1)) if found else ""

    for i, match in enumerate(matches):
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[start:end]
        scenes.append(
            {
                "scene_number": int(match.group(1)),
                "title": field(block, "Scene Title"),
                "purpose": field(block, "Purpose"),
                "information": field(block, "Information"),
                "visual": field(block, "Visual Description") or field(block, "Visuals"),
                "transition": field(block, "Transition"),
                "visual_prompt": field(block, "Image Prompt"),
                "video_prompt": field(block, "Video Prompt"),
            }
        )
    return scenes


def _storytelling_data(story_plan: Any) -> Dict[str, Any]:
    if not isinstance(story_plan, dict):
        return {}
    data = story_plan.get("storytelling")
    return data if isinstance(data, dict) else {}


def _extract_characters(story_plan: Any) -> List[Dict[str, str]]:
    """Read the exact character bible created by Story Planner."""
    candidates: Any = None

    if isinstance(story_plan, dict):
        data = _storytelling_data(story_plan)
        candidates = (
            data.get("characters")
            or story_plan.get("characters")
            or story_plan.get("character_bible")
        )

    if isinstance(candidates, dict):
        candidates = list(candidates.values())

    if not isinstance(candidates, list):
        candidates = []

    characters: List[Dict[str, str]] = []
    for item in candidates[:3]:
        if isinstance(item, dict):
            name = _clean(item.get("name"))
            role = _clean(item.get("role"))
            personality = _clean(item.get("personality"))
            appearance = _clean(item.get("appearance"))
            clothing = _clean(
                item.get("clothing")
                or item.get("accessories")
                or item.get("clothing_accessories")
            )
        else:
            name = _clean(item)
            role = personality = appearance = clothing = ""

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

    # Some planner versions store characters inside each scene.
    if not characters and isinstance(story_plan, dict):
        for scene in _extract_scenes(story_plan):
            raw = scene.get("characters")
            if isinstance(raw, list):
                for item in raw[:3]:
                    if isinstance(item, dict) and _clean(item.get("name")):
                        characters.append(
                            {
                                "name": _clean(item.get("name")),
                                "role": _clean(item.get("role")),
                                "personality": _clean(item.get("personality")),
                                "appearance": _clean(item.get("appearance")),
                                "clothing": _clean(
                                    item.get("clothing")
                                    or item.get("accessories")
                                    or item.get("clothing_accessories")
                                ),
                            }
                        )
                break

    # Remove duplicates while preserving order.
    unique: List[Dict[str, str]] = []
    seen = set()
    for char in characters:
        key = char["name"].lower()
        if key not in seen:
            seen.add(key)
            unique.append(char)
    return unique[:3]


def _is_story_mode(content_style: str, story_plan: Any) -> bool:
    style = _clean(content_style).lower()
    story_words = (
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
    )
    if any(word in style for word in story_words):
        return True

    if _extract_characters(story_plan):
        data = _storytelling_data(story_plan)
        mode = _clean(data.get("mode")).lower()
        if "story" in mode or "character" in mode:
            return True

    return False


def _scene_information(scene: Dict[str, Any]) -> str:
    return _remove_noise(
        scene.get("information")
        or scene.get("claim")
        or scene.get("narration")
        or ""
    )


def _scene_visual(scene: Dict[str, Any]) -> str:
    """Return only useful scene direction, not duplicated planner metadata."""
    text = _remove_noise(
        scene.get("visual")
        or scene.get("visuals")
        or scene.get("visual_description")
        or ""
    )
    if not text:
        return ""

    # Story Planner V3 may place its full character bible and instructions
    # inside Visual Description. Keep only the scene-specific direction.
    match = re.search(r"(?is)Scene\s+\d+\s*:\s*(.*?)(?=\s*Character action\s*:|\s*Facial expression\s*:|\s*A colorful, child-friendly)", text)
    if match:
        text = match.group(1)

    text = re.sub(r"(?is)Character bible:.*?(?=Scene\s+\d+\s*:|$)", "", text)
    text = re.sub(r"(?is)All listed characters must keep.*?(?=Scene\s+\d+\s*:|$)", "", text)
    text = re.sub(r"(?is)Use Wide Cinematic.*", "", text)
    text = _clean(text)
    return text or "Child-friendly story setting showing the scene action clearly."


def _compact_blueprint(
    story_plan: Any,
    length: str,
    tone: str,
    audience: str,
    content_style: str,
) -> Dict[str, Any]:
    if isinstance(story_plan, dict):
        topic = _clean(story_plan.get("topic"))
        goal = _clean(story_plan.get("goal"))
        hook = _clean(story_plan.get("hook"))
        story = _clean(story_plan.get("story") or story_plan.get("story_overview"))
        ending = _clean(story_plan.get("ending") or story_plan.get("conclusion"))
    else:
        topic = goal = hook = story = ending = ""

    scenes_raw = _extract_scenes(story_plan)
    scenes: List[Dict[str, Any]] = []

    for i, scene in enumerate(scenes_raw, 1):
        scenes.append(
            {
                "scene": _scene_number(scene, i),
                "title": _clean(scene.get("title") or scene.get("name") or scene.get("purpose")),
                "purpose": _clean(scene.get("purpose")),
                "information": _scene_information(scene),
                "visual": _scene_visual(scene),
                "transition": _clean(scene.get("transition")),
                "image_prompt": _clean(scene.get("visual_prompt")),
                "video_prompt": _clean(scene.get("video_prompt")),
            }
        )

    story_mode = _is_story_mode(content_style, story_plan)
    characters = _extract_characters(story_plan)

    # Character Story should be recognized even if the UI content_style is
    # slightly different, as long as the planner supplied a character bible.
    if characters and isinstance(story_plan, dict):
        data = _storytelling_data(story_plan)
        if _clean(data.get("mode")).lower() in {
            "story", "character story", "short film", "storytelling"
        }:
            story_mode = True

    return {
        "topic": topic,
        "goal": goal,
        "hook": hook,
        "story": story,
        "ending": ending,
        "length": _clean(length) or "60 Seconds",
        "tone": _clean(tone) or "Professional",
        "audience": _clean(audience) or "General Viewers",
        "content_style": _clean(content_style) or "Documentary",
        "story_mode": story_mode,
        "characters": characters,
        "scenes": scenes,
    }


def _character_bible(blueprint: Dict[str, Any]) -> str:
    chars = blueprint.get("characters", [])
    if not chars:
        return "No explicit character bible was supplied."

    parts = []
    for i, char in enumerate(chars, 1):
        parts.append(
            f"Character {i}: {char['name']}; "
            f"role: {char['role'] or 'not specified'}; "
            f"personality: {char['personality'] or 'not specified'}; "
            f"appearance: {char['appearance'] or 'not specified'}; "
            f"clothing/accessories: {char['clothing'] or 'not specified'}."
        )
    return " ".join(parts)


def _scene_packet(blueprint: Dict[str, Any]) -> str:
    lines = []
    for scene in blueprint["scenes"]:
        lines.append(
            f"SCENE {scene['scene']} ({scene['title'] or 'Scene'}): "
            f"purpose={scene['purpose'] or 'not specified'}; "
            f"information={scene['information'] or 'not specified'}; "
            f"visual={scene['visual'] or 'not specified'}"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Ollama
# ---------------------------------------------------------------------------

def _call_ollama(prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
             "temperature": 0.55,
             "top_p": 0.90,
             "num_predict": OLLAMA_NUM_PREDICT,
             "num_ctx": OLLAMA_NUM_CTX,
        },
    }
    response = requests.post(
        OLLAMA_URL,
        json=payload,
        timeout=OLLAMA_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    result = _clean(response.json().get("response"))
    if not result:
        raise RuntimeError("Ollama returned an empty response.")
    return result


def _build_prompt(blueprint: Dict[str, Any]) -> str:
    minimum, maximum = _duration_range(blueprint["length"])
    count = len(blueprint["scenes"])

    if blueprint["story_mode"]:
        mode_rules = f"""
CHARACTER STORY MODE
- This is a fictional character-led story.
- The topic is the story title/theme: {blueprint['topic']}.
- The supplied character bible is the SOURCE OF TRUTH for character identity.
- You MAY invent a concrete fictional plot, problem, setting details, actions,
  small events, and dialogue because this is fiction.
- Do NOT turn the story into a documentary or research explanation.
- Do NOT invent real-world facts, statistics, dates, real people, companies,
  or claims presented as factual.
- Use the named characters naturally. Do not replace them with Alex, Maya,
  or any other invented characters.
- Keep the same names, appearance, colors, clothing and personalities.
- Give the story a real cause-and-effect sequence:
  discovery -> problem -> plan -> action -> resolution -> warm ending.
- Every scene must move the plot forward.
- Make the central discovery/problem CONCRETE. Never write placeholders such
  as "something unusual", "central object", "the situation", or "the problem"
  when a specific story detail can be written instead.
- Dialogue is optional, but at least 2-3 short lines across the whole story
  are encouraged when they make the characters feel alive.
"""
    else:
        mode_rules = """
FACTUAL / DOCUMENTARY MODE
- Write narrator-led content.
- Use ONLY information explicitly present in the Story Planner blueprint.
- Do not invent facts, dates, numbers, people, locations, causes, outcomes,
  statistics, quotes, or events.
- Do not create fictional dialogue.
"""

    return f"""
You are a skilled human YouTube writer.

Write a complete spoken script from the Story Planner blueprint.

TOPIC: {blueprint['topic']}
CONTENT STYLE: {blueprint['content_style']}
AUDIENCE: {blueprint['audience']}
TONE: {blueprint['tone']}
GOAL: {blueprint['goal']}
LENGTH: {blueprint['length']}
TOTAL SPOKEN WORD TARGET: {minimum}-{maximum}
EXACT SCENES: {count}

HOOK:
{blueprint['hook']}

STORY OVERVIEW:
{blueprint['story']}

ENDING:
{blueprint['ending']}

CHARACTER BIBLE:
{_character_bible(blueprint)}

SCENE PLAN:
{_scene_packet(blueprint)}

GENERAL WRITING RULES
- Write natural spoken English, not production notes.
- No generic AI filler.
- Do not repeat the same sentence or idea.
- Do not say "this gives us", "the central idea", "the next step becomes
  clearer", "the information", "the story becomes clearer", or similar
  template phrases.
- Do not mention the Story Planner, blueprint, research, sources, prompts,
  metadata, word counts, or the writing process.
- Exactly {minimum}-{maximum} spoken words in total.
- Exactly {count} scenes.
- Give every scene meaningful narration.
- Keep each scene roughly balanced for its duration.
- Return ONLY the requested scene format.

{mode_rules}

RETURN EXACTLY:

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

For factual mode use DIALOGUE: NONE.
For story mode, use short dialogue only where useful.
""".strip()


def _build_repair_prompt(blueprint: Dict[str, Any], raw: str) -> str:
    minimum, maximum = _duration_range(blueprint["length"])
    mode_note = (
        "This is fiction. Make the plot concrete and keep the supplied character "
        "bible exactly consistent."
        if blueprint["story_mode"]
        else
        "This is factual. Use only information already present in the blueprint."
    )
    return f"""
Repair the draft into a natural YouTube script.

Topic: {blueprint['topic']}
Length: {blueprint['length']}
Target words: {minimum}-{maximum}
Scenes: {len(blueprint['scenes'])}

{mode_note}

Character Bible:
{_character_bible(blueprint)}

Scene Plan:
{_scene_packet(blueprint)}

Rules:
- Keep exactly 6 scenes.
- Make every scene meaningful.
- Remove generic filler.
- Never use placeholders such as "something unusual", "central object",
  "the situation", or "the problem" in fiction when a concrete event can be used.
- Never mention blueprint, research, sources, prompts, metadata, or writing.
- Keep character names and descriptions consistent.
- Total narration must be {minimum}-{maximum} words.
- Return only SCENE/NARRATION/DIALOGUE blocks.

DRAFT:
{raw}
""".strip()


# ---------------------------------------------------------------------------
# Parsing / validation
# ---------------------------------------------------------------------------

def _parse_qwen_output(text: str, expected: int) -> Tuple[List[str], List[str]]:
    value = _remove_markdown_fences(text)
    matches = list(re.finditer(r"(?im)(?:^|\n)\s*SCENE\s+(\d+)\s*:\s*", value))
    if len(matches) != expected:
        return [], []

    narrations: List[str] = []
    dialogues: List[str] = []

    for i, match in enumerate(matches):
        if int(match.group(1)) != i + 1:
            return [], []

        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(value)
        block = value[start:end]

        nm = re.search(
            r"(?is)NARRATION\s*:\s*(.*?)(?=\n\s*DIALOGUE\s*:|\Z)",
            block,
        )
        dm = re.search(r"(?is)DIALOGUE\s*:\s*(.*?)(?=\Z)", block)

        narration = _clean(nm.group(1)) if nm else ""
        dialogue = _clean(dm.group(1)) if dm else ""
        if dialogue.upper() == "NONE":
            dialogue = ""

        narrations.append(narration)
        dialogues.append(dialogue)

    return narrations, dialogues


BAD_META = (
    "story planner",
    "production blueprint",
    "according to the blueprint",
    "available research",
    "supplied research",
    "the writing process",
    "word count",
    "metadata",
)


def _has_bad_meta(text: str) -> bool:
    low = _clean(text).lower()
    return any(x in low for x in BAD_META)


def _valid_narration(
    blocks: List[str],
    blueprint: Dict[str, Any],
) -> bool:
    minimum, maximum = _duration_range(blueprint["length"])
    if len(blocks) != len(blueprint["scenes"]):
        return False

    total = _word_count(" ".join(blocks))

    # The old agent required 70+ words PER SCENE, which made a 130-150 word
    # six-scene script mathematically impossible. Use balanced scene bounds.
    per_min = max(12, int(minimum / len(blocks) * 0.55))
    per_max = max(55, int(maximum / len(blocks) * 2.0))

    for block in blocks:
        cleaned = _clean(block)
        count = _word_count(cleaned)
        if count < per_min or count > per_max:
            return False
        if _has_bad_meta(cleaned):
            return False
        if not re.search(r"[.!?]$", cleaned):
            return False

    return minimum <= total <= maximum


# ---------------------------------------------------------------------------
# Character production metadata
# ---------------------------------------------------------------------------

def _character_actions(blueprint: Dict[str, Any], index: int) -> str:
    names = [x["name"] for x in blueprint.get("characters", [])]
    if not names:
        return "No character action required."

    stage_actions = [
        f"{names[0]} notices the discovery while the other characters react and move closer.",
        f"{names[0]} investigates the discovery; {', '.join(names[1:])} react according to their personalities.",
        f"{names[0]} proposes a plan while {', '.join(names[1:])} help prepare.",
        f"{', '.join(names)} work together, each contributing a visible action.",
        f"{', '.join(names)} see the problem improve and react with relief and excitement.",
        f"{', '.join(names)} share a warm final moment together.",
    ]
    return stage_actions[min(index, len(stage_actions) - 1)]


def _character_expressions(index: int) -> str:
    return [
        "Curious and alert.",
        "Surprised and curious.",
        "Worried but determined.",
        "Brave and focused.",
        "Relieved and happy.",
        "Joyful and proud.",
    ][min(index, 5)]


def _character_body(index: int) -> str:
    return [
        "Leaning forward, looking toward the discovery, with alert posture.",
        "Moving closer and reacting naturally to what was discovered.",
        "Focused posture while preparing to act together.",
        "Active body movement showing teamwork and effort.",
        "Relaxed posture with visible relief and excitement.",
        "Relaxed, friendly posture during the final shared moment.",
    ][min(index, 5)]


def _assemble_script(
    blueprint: Dict[str, Any],
    narrations: List[str],
    dialogues: List[str],
) -> str:
    output = ["# Final Production Script"]
    duration = _duration_each(blueprint["length"])
    chars = blueprint.get("characters", [])
    bible = _character_bible(blueprint)

    for i, scene in enumerate(blueprint["scenes"]):
        visual = _clean(scene.get("visual"))
        if not visual:
            visual = f"Visual scene for {blueprint['topic']}."

        narration = _clean(narrations[i]) if i < len(narrations) else ""
        dialogue = _clean(dialogues[i]) if i < len(dialogues) else ""

        if blueprint["story_mode"] and chars:
            actions = _character_actions(blueprint, i)
            expression = _character_expressions(i)
            body = _character_body(i)
            environment = (
                f"{visual} Keep the same child-friendly setting across scenes. "
                f"Character bible: {bible}"
            )

            image_prompt = (
                f"Create a 16:9 2D animated children's story image for "
                f"'{blueprint['topic']}'. CHARACTER BIBLE: {bible} "
                f"SCENE ACTION: {actions} "
                f"SCENE NARRATION CONTEXT: {narration} "
                f"EXPRESSION: {expression} "
                f"Keep every named character visually identical across scenes. "
                f"No text, logos, watermarks, or unrelated characters."
            )

            video_prompt = (
                f"Animate a 16:9 children's cartoon scene for "
                f"'{blueprint['topic']}'. CHARACTER BIBLE: {bible} "
                f"Animate: {actions} "
                f"Expression: {expression} "
                f"Body language: {body} "
                f"Use gentle natural movement and keep character design, "
                f"clothing, colors and proportions consistent. No text or logos."
            )
            emotion = expression
        else:
            actions = "None"
            expression = "None"
            body = "None"
            environment = visual
            image_prompt = (
                f"Create a 16:9 visual for '{blueprint['topic']}'. "
                f"Show this scene clearly: {visual}. No text, logos, or unrelated objects."
            )
            video_prompt = (
                f"Animate a 16:9 scene about '{blueprint['topic']}'. "
                f"Show the described scene clearly with restrained natural motion. "
                f"No text or logos."
            )
            emotion = "Focused and informative."

        output.extend(
            [
                "",
                f"## Scene {i + 1}",
                "### Scene Title",
                _clean(scene.get("title")) or f"Scene {i + 1}",
                "### Purpose",
                _clean(scene.get("purpose")) or "Story development",
                "### Estimated Duration",
                duration,
                "### Narration",
                narration,
                "### Voice Over Style",
                f"{blueprint['tone']} narrator, clear delivery, natural pacing.",
                "### Character",
                bible if blueprint["story_mode"] and chars else "None",
                "### Dialogue",
                dialogue if dialogue else "None",
                "### Character Actions",
                actions,
                "### Facial Expressions",
                expression,
                "### Body Language",
                body,
                "### Environment Details",
                environment,
                "### Visual Description",
                visual,
                "### Camera Shot",
                "Wide cinematic or medium shot, with close-up emphasis when the story requires it.",
                "### Camera Movement",
                "Gentle push-in, tracking, or controlled movement that follows the scene action.",
                "### Lighting",
                "Warm, coherent lighting appropriate to the selected visual style.",
                "### Color Palette",
                "Consistent palette matching the visual style and story world.",
                "### Background Music",
                "Low-volume music supporting the narration and emotion.",
                "### Sound Effects",
                "Subtle effects only when they support the action.",
                "### Image Prompt",
                image_prompt,
                "### Video Prompt",
                video_prompt,
                "### Negative Prompt",
                "low quality, blurry, distorted, duplicate characters, inconsistent character design, watermark, text, logos",
                "### Transition",
                _clean(scene.get("transition")) or "Clean cut",
                "### Editing Notes",
                "Match scene timing and cuts to narration and character action.",
                "### Emotion",
                emotion,
            ]
        )

    return "\n".join(output).strip()


# ---------------------------------------------------------------------------
# Deterministic fallback
# ---------------------------------------------------------------------------

def _fallback_story(blueprint: Dict[str, Any]) -> List[str]:
    """
    Topic-driven fallback for Character Story mode.

    IMPORTANT:
    Never use a hard-coded unrelated story.

    The fallback follows the CURRENT:
    - topic
    - characters
    - Story Planner scenes

    If Story Planner scenes are available, they are used directly.
    """

    chars = blueprint.get("characters", [])

    names = [
        str(x.get("name", "")).strip()
        for x in chars
        if isinstance(x, dict) and x.get("name")
    ]

    if not names:
        names = ["the main character"]

    a = names[0]
    b = names[1] if len(names) > 1 else a
    c = names[2] if len(names) > 2 else b

    topic = str(
        blueprint.get("topic", "")
    ).strip()

    if not topic:
        topic = "their project"

    scenes = blueprint.get("scenes", [])

    # ------------------------------------------------------
    # FIRST PRIORITY:
    # Use the actual Story Planner scenes.
    #
    # This is the important fix. It prevents the Script
    # Generator from creating a completely different story.
    # ------------------------------------------------------

    result = []

    if isinstance(scenes, list):

        for scene in scenes:

            if not isinstance(scene, dict):
                continue

            text = (
                scene.get("event")
                or scene.get("action")
                or scene.get("narration")
                or scene.get("story")
                or scene.get("description")
            )

            if text:

                text = str(text).strip()

                if text:
                    result.append(text)

    # ------------------------------------------------------
    # If Planner gave us six usable scenes, use them.
    # ------------------------------------------------------

    if len(result) >= 6:
        return result[:6]

    # ------------------------------------------------------
    # SAFE CURRENT-TOPIC FALLBACK
    #
    # Never use the old red-kite story here.
    # ------------------------------------------------------

    return [

        (
            f"{a} begins working on {topic}. "
            f"{b} and {c} join in and help turn the idea "
            f"into a real project."
        ),

        (
            f"The friends gather the materials they need "
            f"for {topic}. {a} leads the project while "
            f"{b} and {c} carefully help."
        ),

        (
            f"As they work on {topic}, the friends discover "
            f"a problem. They stop, discuss what happened, "
            f"and decide how to fix it together."
        ),

        (
            f"{a}, {b}, and {c} test their work on {topic}. "
            f"They make a small adjustment and try again."
        ),

        (
            f"Their idea begins to work. "
            f"{a}, {b}, and {c} observe the result of "
            f"{topic} and realize how much they have learned."
        ),

        (
            f"By the end, {a}, {b}, and {c} are proud of "
            f"{topic}. They learn that curiosity, patience, "
            f"and teamwork can turn a simple idea into "
            f"something useful."
        ),
    ]


def _fallback_factual(
    blueprint: Dict[str, Any],
) -> List[str]:

    scenes = blueprint["scenes"]

    blocks = []

    for i, scene in enumerate(scenes):

        info = _scene_information(scene)

        if info:

            blocks.append(info)

        else:

            blocks.append(
                f"{blueprint['topic']} is explained "
                f"through the specific detail shown "
                f"in this scene."
            )

    return blocks


def _force_story_target(
    blueprint: Dict[str, Any],
    narrations: List[str],
) -> List[str]:

    """Guarantee the requested spoken-word range for story fallback."""

    minimum, maximum = _duration_range(
        blueprint["length"]
    )

    total = _word_count(
        " ".join(narrations)
    )

    if minimum <= total <= maximum:
        return narrations

    # ------------------------------------------------------
    # 60-second production target
    # ------------------------------------------------------

    if blueprint["length"] == "60 Seconds":

        if total < minimum:

            extra = (
                " Their teamwork turns the challenge "
                "into a meaningful learning experience."
            )

            narrations[-1] = _clean(
                narrations[-1] + " " + extra
            )

        while _word_count(
            " ".join(narrations)
        ) > maximum:

            idx = max(
                range(len(narrations)),
                key=lambda i: _word_count(
                    narrations[i]
                ),
            )

            sentences = _sentence_list(
                narrations[idx]
            )

            if len(sentences) <= 1:
                break

            sentences.pop()

            narrations[idx] = " ".join(
                sentences
            )

        return narrations

    # ------------------------------------------------------
    # Other durations
    # ------------------------------------------------------

    while _word_count(
        " ".join(narrations)
    ) > maximum:

        idx = max(
            range(len(narrations)),
            key=lambda i: _word_count(
                narrations[i]
            ),
        )

        sentences = _sentence_list(
            narrations[idx]
        )

        if len(sentences) <= 1:
            break

        sentences.pop()

        narrations[idx] = " ".join(
            sentences
        )

    return narrations


def _expand_factual_target(
    blueprint: Dict[str, Any],
    narrations: List[str],
) -> List[str]:

    """
    Bring factual fallback into the requested word range
    without inventing facts.
    """

    minimum, maximum = _duration_range(
        blueprint["length"]
    )

    if not narrations:
        return narrations

    transitions = [

        "Here is the key idea to understand.",

        "This is the part that makes the process work.",

        "The important point is how these pieces connect.",

        "In simple terms, this explains what is happening.",

        "Together, these details show the process more clearly.",

        "That is why this step matters.",
    ]

    index = 0

    while _word_count(
        " ".join(narrations)
    ) < minimum:

        target = min(
            range(len(narrations)),
            key=lambda i: _word_count(
                narrations[i]
            ),
        )

        base = _clean(
            narrations[target]
        ).rstrip(".!?")

        addition = transitions[
            index % len(transitions)
        ]

        narrations[target] = _clean(
            f"{base}. {addition}"
        )

        index += 1

        if index > 50:
            break

    # ------------------------------------------------------
    # Never exceed maximum
    # ------------------------------------------------------

    while _word_count(
        " ".join(narrations)
    ) > maximum:

        target = max(
            range(len(narrations)),
            key=lambda i: _word_count(
                narrations[i]
            ),
        )

        sentences = _sentence_list(
            narrations[target]
        )

        if len(sentences) <= 1:
            break

        sentences.pop()

        narrations[target] = " ".join(
            sentences
        )

    return narrations


def _build_fallback(
    blueprint: Dict[str, Any],
) -> str:

    narrations = (

        _fallback_story(blueprint)

        if blueprint["story_mode"]

        else _fallback_factual(blueprint)
    )

    if blueprint["story_mode"]:

        narrations = _force_story_target(
            blueprint,
            narrations,
        )

    else:

        narrations = _expand_factual_target(
            blueprint,
            narrations,
        )

    return _assemble_script(
        blueprint,
        narrations,
        [""] * len(
            blueprint["scenes"]
        ),
    )

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def generate_script(
    story_plan: Any,
    length: str,
    tone: str,
    audience: str,
    content_style: str,
) -> str:
    blueprint = _compact_blueprint(
        story_plan,
        length,
        tone,
        audience,
        content_style,
    )

    if not blueprint["scenes"]:
        raise ValueError("The Story Planner blueprint contains no usable scenes.")

    print("\n[SCRIPT AGENT] Starting script generation...")
    print(f"[SCRIPT AGENT] Model: {OLLAMA_MODEL}")
    print(f"[SCRIPT AGENT] Mode: {'CHARACTER STORY' if blueprint['story_mode'] else 'FACTUAL'}")
    print(f"[SCRIPT AGENT] Characters: {len(blueprint['characters'])}")
    print(f"[SCRIPT AGENT] Scenes: {len(blueprint['scenes'])}")
    print(f"[SCRIPT AGENT] Target narration: {_duration_range(blueprint['length'])} words")

    prompt = _build_prompt(blueprint)

    try:
        raw = _call_ollama(prompt)
        narrations, dialogues = _parse_qwen_output(raw, len(blueprint["scenes"]))

        if _valid_narration(narrations, blueprint):
            print(
                f"[SCRIPT AGENT] Qwen narration accepted: "
                f"{_word_count(' '.join(narrations))} words"
            )
            return _assemble_script(blueprint, narrations, dialogues)

        print("[SCRIPT AGENT] First Qwen draft failed validation; running one repair pass.")

        repaired = _call_ollama(
            _build_repair_prompt(
                blueprint,
                raw,
            )
        )

        repaired_narrations, repaired_dialogues = _parse_qwen_output(
            repaired,
            len(blueprint["scenes"]),
        )

        if _valid_narration(repaired_narrations, blueprint):
            print(
                f"[SCRIPT AGENT] Repaired narration accepted: "
                f"{_word_count(' '.join(repaired_narrations))} words"
            )
            return _assemble_script(
                blueprint,
                repaired_narrations,
                repaired_dialogues,
            )

        print("[SCRIPT AGENT] Repair failed validation; using fallback.")

    except requests.exceptions.Timeout:
        print("[SCRIPT AGENT] Ollama timed out; using fallback.")
    except requests.exceptions.RequestException as exc:
        print(f"[SCRIPT AGENT] Ollama request failed: {exc}; using fallback.")
    except Exception as exc:
        print(f"[SCRIPT AGENT] Local model error: {exc}; using fallback.")

    result = _build_fallback(blueprint)
    print(f"[SCRIPT AGENT] Fallback spoken words: {_count_spoken_words(result)}")
    return result


__all__ = ["generate_script"]

# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------

def show_script_generator():
    """Render the Script Generator page."""

    import streamlit as st

    st.title("📝 AI Script Generator")
    st.caption(
        "Generate a complete YouTube Shorts script from your Story Planner."
    )

    production_mode = st.radio(
        "Production Mode",
        [
            "Original AI Video",
            "STEM Educational Animation",
        ],
        index=(
            1 if st.session_state.get(
                "story_production_mode"
            ) == "STEM Educational Animation"
            else 0
        ),
        horizontal=True,
        key="script_production_mode",
    )

    st.session_state["active_production_mode"] = production_mode

    if production_mode == "STEM Educational Animation":

        from views.educational_script import (
            render_educational_script,
        )

        render_educational_script()

        return

    story_plan = (
        st.session_state.get("story_plan")
        or st.session_state.get("story_blueprint")
        or st.session_state.get("story")
    )

    if not story_plan:
        st.warning(
            "No Story Planner output is available. "
            "Please generate a story plan first."
        )
        return

    st.success("? Story Planner output loaded.")

    # ------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:
        length = st.selectbox(
            "Video Length",
            [
                "30 Seconds",
                "45 Seconds",
                "60 Seconds",
                "90 Seconds",
                "120 Seconds",
            ],
            index=2,
        )

        tone = st.selectbox(
            "Tone",
            [
                "Friendly",
                "Engaging",
                "Exciting",
                "Educational",
                "Funny",
                "Dramatic",
                "Inspirational",
            ],
            index=0,
        )

    with col2:
        audience = st.selectbox(
            "Target Audience",
            [
                "General Audience",
                "Kids",
                "Teenagers",
                "Young Adults",
                "Adults",
            ],
            index=0,
        )

        content_style = st.selectbox(
            "Content Style",
            [
                "Shorts",
                "Storytelling",
                "Educational",
                "Cinematic",
                "Fast-paced",
            ],
            index=0,
        )

    # ------------------------------------------------------------
    # Generate
    # ------------------------------------------------------------

    if st.button(
        "?? Generate Script",
        type="primary",
        use_container_width=True,
    ):
        # Clear previous script/output before generating a new one.
        st.session_state["script"] = ""
        st.session_state["generated_script"] = ""
        st.session_state["voice"] = None
        st.session_state["voice_package"] = None
        with st.spinner("Generating script with Qwen..."):
            try:
                print("========== STORY PLAN SENT TO SCRIPT GENERATOR ==========")
                print(story_plan)
                print("==========================================================")
                script = generate_script(
                    story_plan=story_plan,
                    length=length,
                    tone=tone,
                    audience=audience,
                    content_style=content_style,
                )

                if not script or not script.strip():
                    st.error("Script generation returned an empty result.")
                    return

                # ------------------------------------------------------------
                # Save the NEW script as the single current script
                # ------------------------------------------------------------

                st.session_state["script"] = script
                st.session_state["generated_script"] = script

                # Clear downstream outputs because they belong to the previous script.
                st.session_state["voice"] = None
                st.session_state["voice_package"] = None

                try:
                    save_script(script)
                    print("[SCRIPT VIEW] New script saved successfully.")
                except Exception as exc:
                    print(f"[SCRIPT VIEW] Could not save script: {exc}")

                st.success("✅ Script generated successfully.")

            except Exception as exc:
                st.error(
                    f"Script generation failed: {exc}"
                )

    # ------------------------------------------------------------
    # Display generated script
    # ------------------------------------------------------------

    script = st.session_state.get("generated_script")

    if script:
        st.markdown("---")
        st.subheader("?? Generated Script")

        st.text_area(
            "Script",
            value=script,
            height=500,
            key="script_output",
        )

        st.download_button(
            "?? Download Script",
            data=script,
            file_name="generated_script.txt",
            mime="text/plain",
            use_container_width=True,
        )


__all__ = ["generate_script", "show_script_generator"]
