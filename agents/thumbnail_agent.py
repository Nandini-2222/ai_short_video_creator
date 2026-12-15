"""Dynamic YouTube Thumbnail Agent.

Purpose
-------
Create topic-driven thumbnail concepts without hard-coded story subjects.

Design rules
------------
* The current topic is the source of truth.
* Story thumbnails use the actual narration/story moment when available.
* Thumbnail text is derived from the current topic instead of a fixed story.
* Character identity comes from the Character Bible when available.
* The renderer remains Gemini-compatible through generate_thumbnail_image().
* Existing public function names are preserved for compatibility.
"""

from __future__ import annotations

import ast
import base64
import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import requests


CONCEPT_COUNT = 6
MAX_THUMBNAIL_TEXT_WORDS = 6

_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "in", "into", "is", "it", "of", "on", "or",
    "that", "the", "their", "this", "to", "was", "were", "what", "when",
    "where", "which", "who", "why", "with", "your", "you", "her", "his",
    "our", "my", "they", "them", "than", "then", "while", "very",
}

_META_WORDS = {
    "research", "source", "sources", "evidence", "citation", "citations",
    "report", "article", "reference", "url", "website", "search", "summary",
    "facts", "fact", "scene", "scenes", "narration", "voiceover", "voice",
    "visual", "visuals", "prompt", "prompts", "thumbnail", "thumbnails",
    "seo", "production", "script", "description", "descriptions", "keywords",
    "keyword", "title", "titles", "hook", "purpose", "duration", "minutes",
    "minute", "seconds", "second", "style", "character", "characters",
    "audience", "tone", "format", "role", "camera", "lighting", "music",
    "sound", "effects", "editing", "notes", "concept", "concepts",
    "negative", "generation", "provider", "mode", "image", "aspect", "ratio",
    "recommended", "recommendation", "emotion", "environment", "details",
    "clothing", "appearance", "personality", "accessories",
}

_BAD = {
    "untitled video",
    "video",
    "script",
    "final script",
    "production script",
    "thumbnail package",
    "thumbnail creation",
    "seo package",
}


def _clean(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple, set)):
        value = " ".join(str(x) for x in value if x is not None)
    text = str(value)
    text = re.sub(r"<[^>]+>|https?://\S+", " ", text)
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def _norm(value: Any) -> str:
    return re.sub(
        r"\s+",
        " ",
        re.sub(r"[^a-z0-9\s]", " ", _clean(value).lower()),
    ).strip()


def _dedupe(items: Iterable[str], limit: Optional[int] = None) -> List[str]:
    result: List[str] = []
    seen = set()

    for item in items:
        value = _clean(item)
        key = _norm(value)
        if not key or key in seen:
            continue
        seen.add(key)
        result.append(value)

        if limit and len(result) >= limit:
            break

    return result


def _parse(value: Any) -> Any:
    if isinstance(value, str):
        text = value.strip()
        if text.startswith(("{", "[")):
            try:
                return ast.literal_eval(text)
            except Exception:
                return None
    return None


def _walk(data: Any, keys: Iterable[str]) -> List[Any]:
    wanted = {_norm(k) for k in keys}
    found: List[Any] = []

    def walk(value: Any) -> None:
        parsed = _parse(value)
        if parsed is not None:
            walk(parsed)
            return

        if isinstance(value, dict):
            for key, child in value.items():
                if _norm(key) in wanted:
                    found.append(child)
                walk(child)

        elif isinstance(value, (list, tuple, set)):
            for child in value:
                walk(child)

    walk(data)
    return found


def _source(data: Any) -> str:
    if data is None:
        return ""

    parsed = _parse(data)
    if parsed is not None:
        return _source(parsed)

    if isinstance(data, str):
        return data

    if isinstance(data, dict):
        pieces = []
        for key, value in data.items():
            child = _source(value)
            if child:
                pieces.append(f"{key}: {child}")
        return "\n".join(pieces)

    if isinstance(data, (list, tuple, set)):
        return "\n".join(_source(x) for x in data)

    return _clean(data)


def _candidate_ok(value: str) -> bool:
    value = _clean(value).strip(" :-|#*`")
    normalized = _norm(value)

    if not value or normalized in _BAD:
        return False

    words = value.split()
    if not 2 <= len(words) <= 18:
        return False

    useful = [
        word
        for word in normalized.split()
        if word not in _META_WORDS and word not in _STOPWORDS
    ]
    return len(useful) >= 2


def _topic(script: Any, seo: Any) -> str:
    candidates = (
        _walk(
            seo,
            (
                "best seo title",
                "best title",
                "recommended title",
                "video topic",
                "topic",
            ),
        )
        + _walk(
            script,
            (
                "video topic",
                "topic",
                "title",
            ),
        )
    )

    for value in candidates:
        value = re.sub(r"[*_`]+", "", _clean(value))
        value = value.split("---", 1)[0].strip(" :-#")

        if _candidate_ok(value):
            return value[:180]

    raw = _source(seo) + "\n" + _source(script)

    patterns = [
        r"^\s*(?:video\s+topic|topic|best\s+seo\s+title|best\s+title|recommended\s+title)\s*[:\-]\s*(.+)$",
        r"^\s*#{1,6}\s*(?:video\s+topic|topic|best\s+seo\s+title|best\s+title|recommended\s+title)\s*(.+)$",
    ]

    for pattern in patterns:
        for match in re.finditer(pattern, raw, re.I | re.M):
            value = re.sub(r"[*_`]+", "", match.group(1))
            value = value.strip(" :-#")
            if _candidate_ok(value):
                return value[:180]

    return "Untitled Video"


def _primary(seo: Any, topic: str) -> str:
    for value in _walk(seo, ("primary keyword", "primary_keyword", "keyword")):
        value = _clean(value)
        if value and len(value.split()) <= 10:
            return value[:120]

    match = re.search(
        r"^\s*primary\s+keyword\s*[:\-]\s*(.+)$",
        _source(seo),
        re.I | re.M,
    )

    return _clean(match.group(1))[:120] if match else topic


def _clean_narration(value: Any) -> str:
    text = _clean(value)
    if not text:
        return ""

    fields = (
        r"(?:purpose|estimated duration|visual description|camera shot|"
        r"camera movement|lighting|color palette|background music|"
        r"sound effects|image prompt|video prompt|composition|"
        r"visual direction|production notes|environment details|music|effects)"
    )

    text = re.split(
        rf"(?is)\b{fields}\b\s*[:\-]",
        text,
        maxsplit=1,
    )[0]

    text = re.sub(
        r"(?is)#{1,6}\s*(?:scene title|purpose|estimated duration|"
        r"visual description|camera shot|camera movement|lighting|"
        r"color palette|background music|sound effects|image prompt|"
        r"video prompt|composition|visual direction)\b.*$",
        " ",
        text,
    )

    return re.sub(r"\s+", " ", text).strip(" :-")


def _narration(script: Any) -> str:
    values = _walk(script, ("narration", "voiceover", "voice over"))
    parts = [_clean_narration(value) for value in values]
    parts = [part for part in parts if part]

    if parts:
        return " ".join(parts)[:8000]

    raw = _source(script)

    matches = re.findall(
        r"(?is)(?:^|\n)\s*(?:#{1,6}\s*)?narration\s*[:\-]?\s*(.+?)"
        r"(?=\n\s*#{1,6}\s+|\n\s*(?:purpose|estimated duration|"
        r"visual description|camera shot|camera movement|lighting|"
        r"color palette|background music|sound effects|image prompt|"
        r"video prompt|composition|visual direction)\b|$)",
        raw,
    )

    cleaned = []
    for match in matches:
        item = _clean_narration(match)
        if item:
            cleaned.append(item)

    return " ".join(cleaned)[:8000]


def _story_details(script: Any) -> str:
    text = _narration(script)
    if not text:
        return ""

    sentences = re.split(r"(?<=[.!?])\s+", text)
    useful = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.split()) >= 4
    ]

    # Prefer the first concrete action rather than generic intro text.
    action_words = (
        "build", "builds", "built", "make", "makes", "made", "find",
        "finds", "found", "discover", "discovers", "discovers", "test",
        "tests", "tries", "opens", "creates", "creates", "climb",
        "climbs", "runs", "helps", "fixes", "measures", "collects",
        "plants", "draws", "cooks", "explores", "rides",
    )

    action_sentences = [
        sentence
        for sentence in useful
        if any(word in _norm(sentence).split() for word in action_words)
    ]

    selected = action_sentences[:2] if action_sentences else useful[:2]
    return " ".join(selected)[:700]


def _character_bible(script: Any) -> str:
    values = _walk(script, ("character bible", "character_bible"))

    if values:
        return _clean(values[0])[:1800]

    raw = _source(script)

    match = re.search(
        r"(?is)(?:character\s+bible|character_bible)\s*[:\-]?\s*(.+?)"
        r"(?=\n\s*#{1,6}\s+|\n\s*(?:environment|scene|visual|video|"
        r"narration|production)\b|$)",
        raw,
    )

    return _clean(match.group(1))[:1800] if match else ""


def _is_story(topic: str, seo: Any, script: Any) -> bool:
    combined = (
        _norm(topic)
        + " "
        + _norm(_source(seo))
        + " "
        + _norm(_source(script))
    )

    markers = (
        "character bible",
        "children's story",
        "childrens story",
        "animated story",
        "cartoon story",
        "kids story",
        "character story",
        "story mode",
        "fiction",
        "short film",
        "main character",
    )

    return any(marker in combined for marker in markers)


def _topic_terms(topic: str) -> List[str]:
    words = re.findall(r"[A-Za-z][A-Za-z0-9'-]*", topic)
    result = []

    for word in words:
        lower = word.lower()

        if lower in _STOPWORDS or lower in _META_WORDS:
            continue
        if len(lower) < 3:
            continue

        result.append(word)

    return _dedupe(result, 10)


def _topic_subject(topic: str) -> str:
    """Return a readable topic phrase for prompts, without filler words."""
    words = re.findall(r"[A-Za-z][A-Za-z0-9'-]*", topic)

    useful = [
        word
        for word in words
        if word.lower() not in _STOPWORDS
        and word.lower() not in _META_WORDS
    ]

    if useful:
        return " ".join(useful)

    return topic


def _topic_object(topic: str) -> str:
    """Infer the most visually important object from the topic."""
    text = _norm(topic)

    patterns = [
        r"\bmini\s+(.+)$",
        r"\btiny\s+(.+)$",
        r"\bbuild(?:s)?\s+(?:a|an|the)?\s*(.+)$",
        r"\bmake(?:s)?\s+(?:a|an|the)?\s*(.+)$",
        r"\bcreates?\s+(?:a|an|the)?\s*(.+)$",
        r"\bfor\s+(?:a|an|the)?\s*(.+)$",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            candidate = match.group(1).strip()
            if 1 <= len(candidate.split()) <= 8:
                return candidate

    terms = _topic_terms(topic)
    return " ".join(terms[-4:]) if terms else topic


def _text_candidates(topic: str, narration: str, story: bool) -> List[str]:
    """Generate thumbnail text from the current topic only.

    There are deliberately no subject-specific branches here. This prevents
    one test story from contaminating future topics.
    """
    clean_topic = _clean(topic).strip(" .!?")
    subject = _topic_subject(clean_topic)
    lower = _norm(clean_topic)

    # Strong action phrases are derived from the current title.
    if re.search(r"\bbuild(?:s|ing)?\b", lower):
        object_phrase = _topic_object(clean_topic)
        candidates = [
            f"LOOK WHAT SHE BUILT!",
            f"SHE BUILT IT!",
            f"THE NEW {object_phrase.upper()}!",
            f"CAN SHE BUILD IT?",
            f"HER BIG BUILD!",
            f"A TINY {object_phrase.upper()}!",
        ]
    elif re.search(r"\bmake(?:s|ing)?\b|\bcreat(?:e|es|ing)\b", lower):
        candidates = [
            "SHE MADE THIS!",
            "LOOK WHAT SHE MADE!",
            f"THE AMAZING {subject.upper()}!",
            "CAN SHE DO IT?",
            "THE BIG CREATION!",
            "WHAT HAPPENS NEXT?",
        ]
    elif re.search(r"\bdiscover(?:s|y)?\b|\bexplor(?:e|es|ing)\b|\bfind(?:s)?\b", lower):
        candidates = [
            "SHE FOUND IT!",
            "A BIG DISCOVERY!",
            "WHAT DID SHE FIND?",
            f"THE SECRET OF {subject.upper()}!",
            "LOOK WHAT SHE DISCOVERED!",
            "THE ADVENTURE BEGINS!",
        ]
    elif re.search(r"\bhow\b|\bwhy\b|\bwhat\b", lower) and not story:
        candidates = [
            subject.upper(),
            "HOW DOES IT WORK?",
            "THE BIG QUESTION!",
            "HERE'S WHY!",
            "THE REAL ANSWER!",
            "WHAT REALLY HAPPENS?",
        ]
    else:
        # Topic-derived short forms. Never use an unrelated fixed story.
        candidates = [
            subject.upper(),
            f"THE BIG {subject.upper()}!",
            f"WHAT HAPPENS NEXT?",
            "A BIG SURPRISE!",
            "LOOK AT THIS!",
            "THE ADVENTURE BEGINS!" if story else "THE KEY IDEA!",
        ]

    # If narration contains a concrete action, use one topic-independent hook.
    n = _norm(narration)
    if story and any(word in n.split() for word in ("fails", "failed", "problem", "broken", "wrong")):
        candidates.insert(0, "CAN SHE FIX IT?")

    if story and any(word in n.split() for word in ("works", "worked", "success", "successful")):
        candidates.insert(0, "IT WORKED!")

    result = []
    for candidate in candidates:
        candidate = _clean(candidate).upper()
        words = candidate.split()

        if 1 <= len(words) <= MAX_THUMBNAIL_TEXT_WORDS:
            result.append(candidate)

    return _dedupe(result, 6)


def _styles(story: bool) -> List[Dict[str, str]]:
    if story:
        return [
            {
                "name": "Hero + Main Subject",
                "composition": (
                    "Place the main character large in the foreground actively "
                    "interacting with the most important object or event from "
                    "the story. Keep the story subject unmistakable."
                ),
                "visual": (
                    "Polished colorful 2D animated storybook art, expressive "
                    "face, clean silhouette, simple readable environment."
                ),
                "emotion": "Excitement and curiosity",
            },
            {
                "name": "Finished Result",
                "composition": (
                    "Make the completed result or most important outcome the "
                    "hero visual, with the main character reacting proudly beside it."
                ),
                "visual": (
                    "Bright child-friendly animation, clear focal hierarchy, "
                    "strong shapes, uncluttered background."
                ),
                "emotion": "Pride and delight",
            },
            {
                "name": "Action Moment",
                "composition": (
                    "Freeze the most visually interesting action from the actual "
                    "story moment, with the main character clearly leading the action."
                ),
                "visual": (
                    "Dynamic 2D cartoon framing, expressive pose, cinematic depth, "
                    "clear action."
                ),
                "emotion": "Energy and anticipation",
            },
            {
                "name": "Problem Moment",
                "composition": (
                    "Show the concrete problem from the story prominently, with "
                    "the characters reacting to it rather than a generic obstacle."
                ),
                "visual": (
                    "Colorful cartoon drama, strong silhouettes, readable subject, "
                    "simple environment."
                ),
                "emotion": "Curiosity and suspense",
            },
            {
                "name": "Character Reaction",
                "composition": (
                    "Use a closer view of the main character's strongest emotional "
                    "reaction to the actual story event, keeping the key object visible."
                ),
                "visual": (
                    "Expressive eyes, polished 2D animation, warm cinematic lighting, "
                    "soft storybook background."
                ),
                "emotion": "Wonder and emotion",
            },
            {
                "name": "Wide Story World",
                "composition": (
                    "Show the main character, supporting characters, important object, "
                    "and setting together in one clean cinematic frame."
                ),
                "visual": (
                    "Wide animated storybook composition, layered depth, clean colors, "
                    "strong character consistency."
                ),
                "emotion": "Adventure and wonder",
            },
        ]

    return [
        {
            "name": "Hero Subject",
            "composition": (
                "Make the single most important visual subject from the topic large "
                "and instantly recognizable, occupying most of the frame."
            ),
            "visual": "Cinematic, crisp, high mobile readability, simple background.",
            "emotion": "Curiosity and impact",
        },
        {
            "name": "Cause and Effect",
            "composition": (
                "Show the most important cause-and-result relationship directly "
                "supported by the topic."
            ),
            "visual": "Clear visual storytelling, restrained supporting elements.",
            "emotion": "Discovery and clarity",
        },
        {
            "name": "Inside the Process",
            "composition": (
                "Reveal the mechanism, structure, tool, or process that best represents "
                "the current topic."
            ),
            "visual": "Educational but dramatic, layered depth, realistic detail.",
            "emotion": "Intrigue and discovery",
        },
        {
            "name": "Scale and Drama",
            "composition": (
                "Present the topic at its most impressive or visually dramatic scale "
                "using only topic-relevant elements."
            ),
            "visual": "Wide cinematic framing, strong depth, atmospheric perspective.",
            "emotion": "Awe and urgency",
        },
        {
            "name": "Before and After",
            "composition": (
                "Show two meaningful states or outcomes that are actually implied "
                "by the current topic."
            ),
            "visual": "Strong directional flow, obvious contrast, balanced composition.",
            "emotion": "Surprise and understanding",
        },
        {
            "name": "Close-Up Discovery",
            "composition": (
                "Use a tight cinematic view of the most visually important detail "
                "from the current topic."
            ),
            "visual": "Crisp subject, contextual elements secondary, uncluttered background.",
            "emotion": "Intrigue and curiosity",
        },
    ]


def _base_prompt(
    topic: str,
    primary: str,
    style: Dict[str, str],
    story: bool,
    bible: str,
    moment: str,
) -> str:
    subject = _topic_subject(topic)

    if story:
        moment_text = moment or (
            f"the main character actively working with the central subject of {subject}"
        )

        return (
            f"Create a premium 16:9 YouTube thumbnail for the fictional children's "
            f"story '{topic}'. "
            f"Show this specific story moment: {moment_text}. "
            f"The central visual subject must clearly come from this topic: {topic}. "
            f"Character consistency: {bible or 'Use the named main character from the story.'} "
            f"Composition: {style['composition']} "
            f"Visual direction: {style['visual']} "
            f"Emotion: {style['emotion']}. "
            "Use polished colorful 2D animated storybook art, expressive faces, "
            "readable silhouettes, cinematic lighting, and a clean mobile-friendly "
            "background. "
            "Only include characters, objects, actions, and locations supported by "
            "the current topic or story moment. Never introduce an unrelated rescue, "
            "kite, bird, tree, toy, animal, machine, or adventure. "
            "Do not render words, letters, captions, logos, watermarks, UI, fake "
            "headlines, or production metadata. Leave clear negative space for text "
            "to be added separately."
        )

    return (
        f"Create a premium 16:9 YouTube thumbnail for the video topic '{topic}'. "
        f"Primary keyword: {primary}. "
        f"Main visual subject: {subject}. "
        f"Composition: {style['composition']} "
        f"Visual direction: {style['visual']} "
        f"Emotion: {style['emotion']}. "
        "Use concrete imagery directly relevant to the current topic. "
        "Do not invent unrelated people, objects, events, brands, production "
        "metadata, UI, logos, watermarks, or text. "
        "Leave clear negative space for separately added thumbnail text."
    )


def _negative(story: bool) -> str:
    base = (
        "blurry, low resolution, distorted anatomy, duplicate characters, "
        "malformed faces, clutter, tiny subject, unreadable text, random letters, "
        "watermark, logo, UI, unrelated objects"
    )

    if story:
        base += (
            ", photorealistic, documentary, editorial, stock photo, unrelated "
            "rescue, kite, bird, tree, toy, random animal, random adventure"
        )

    return base


def _generate_gemini_thumbnail_image(
    concept: Dict[str, Any],
    output_path: str | Path = "outputs/thumbnail/thumbnail_gemini.png",
    reference_path: str | Path | None = None,
) -> Path:
    """Render the selected concept with Gemini."""

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    model = os.getenv(
        "GEMINI_IMAGE_MODEL",
        "gemini-3.1-flash-image",
    ).strip()

    prompt = _clean(concept.get("image_prompt"))
    negative = _clean(concept.get("negative_prompt"))

    if not prompt:
        raise ValueError("Selected thumbnail concept has no image prompt.")

    prompt += (
        "\n\nFINAL THUMBNAIL RENDER RULES: Do not render any words, letters, "
        "captions, logos, watermarks, UI, or interface elements. Keep the "
        "composition clean so thumbnail text can be added separately."
    )

    if negative:
        prompt += f"\nAvoid: {negative}"

    parts: List[Dict[str, Any]] = [{"text": prompt}]

    if reference_path:
        reference = Path(reference_path)

        if reference.exists():
            mime = (
                "image/png"
                if reference.suffix.lower() == ".png"
                else "image/jpeg"
            )

            parts.append(
                {
                    "inline_data": {
                        "mime_type": mime,
                        "data": base64.b64encode(
                            reference.read_bytes()
                        ).decode("ascii"),
                    }
                }
            )

    image_config: Dict[str, Any] = {"aspectRatio": concept.get("aspect_ratio", "16:9")}

    if model.startswith("gemini-3"):
        image_config["imageSize"] = os.getenv(
            "GEMINI_IMAGE_SIZE",
            "1K",
        )

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent"
    )

    response = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{"parts": parts}],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "imageConfig": image_config,
            },
        },
        timeout=int(os.getenv("GEMINI_IMAGE_TIMEOUT", "180")),
    )

    if response.status_code >= 400:
        try:
            detail = response.json().get(
                "error",
                {},
            ).get(
                "message",
                response.text,
            )
        except Exception:
            detail = response.text

        raise RuntimeError(
            f"Gemini image API error ({response.status_code}): {detail}"
        )

    for candidate in response.json().get("candidates", []):
        for part in (candidate.get("content") or {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")

            if inline and inline.get("data"):
                path = Path(output_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(
                    base64.b64decode(inline["data"])
                )
                return path

    raise RuntimeError("Gemini returned no thumbnail image data.")


def generate_thumbnail_package(
    script: Any,
    seo: Any = None,
    *, topic_override=None, visual_context="",
) -> Dict[str, Any]:
    """Create six fully topic-driven thumbnail concepts."""

    topic = _clean(topic_override) if topic_override else _topic(script, seo)
    primary = _norm(topic) if topic_override else _primary(seo, topic)
    narration = _narration(script)

    story = False if topic_override else _is_story(topic, seo, script)
    bible = _character_bible(script) if story else ""
    moment = _story_details(script) if story else ""

    styles = _styles(story)
    texts = _text_candidates(topic, narration, story)
    terms = _topic_terms(topic)

    if not texts:
        texts = [topic.upper()]

    concepts: List[Dict[str, Any]] = []

    for index, style in enumerate(styles, start=1):
        thumbnail_text = texts[(index - 1) % len(texts)]

        concepts.append(
            {
                "id": index,
                "name": style["name"],
                "recommended": index == 1,
                "thumbnail_text": thumbnail_text,
                "visual_concept": style["composition"],
                "visual_direction": style["visual"],
                "emotion": style["emotion"],
                "subject": topic,
                "story_moment": moment,
                "image_prompt": _base_prompt(
                    topic,
                    primary,
                    style,
                    story,
                    bible,
                    moment,
                ),
                "negative_prompt": _negative(story),
                "aspect_ratio": "16:9",
            }
        )

    if topic_override:
        for concept in concepts:
            concept["image_prompt"] += " Educational visual reference from the validated script: " + visual_context[:1800] + ". Use only relevant scientific elements; preserve their relationships."
    seo_keywords = _dedupe(
        _walk(
            seo,
            (
                "primary keyword",
                "keyword",
                "keywords",
            ),
        ),
        20,
    )

    return {
        "status": "success",
        "topic": topic,
        "primary_keyword": primary,
        "topic_terms": terms,
        "seo_keywords": seo_keywords,
        "recommended_text_options": texts,
        "concept_count": len(concepts),
        "concepts": concepts,
        "recommendations": [
            {
                "id": concept["id"],
                "name": concept["name"],
                "thumbnail_text": concept["thumbnail_text"],
                "recommended": concept["recommended"],
            }
            for concept in concepts
        ],
        "recommended_concept_id": 1,
        "generation": {
            "provider": "not_connected",
            "mode": "prompt_only",
            "image_generation_required": True,
            "aspect_ratio": "16:9",
        },
    }


# ---------------------------------------------------------------------------
# Backward-compatible public API
# ---------------------------------------------------------------------------

def generate_thumbnail_concepts(
    script: Any,
    seo: Any = None,
) -> Dict[str, Any]:
    return generate_thumbnail_package(script, seo)


def generate_thumbnails(
    script: Any,
    seo: Any = None,
) -> Dict[str, Any]:
    return generate_thumbnail_package(script, seo)


def generate_thumbnail(
    script: Any,
    seo: Any = None,
) -> Dict[str, Any]:
    return generate_thumbnail_package(script, seo)


def format_thumbnail_package(package: Dict[str, Any]) -> str:
    if not isinstance(package, dict):
        return ""

    lines = [
        "# Thumbnail Package",
        "",
        f"**Video Topic:** {package.get('topic', 'Untitled Video')}",
        f"**Primary Keyword:** {package.get('primary_keyword', '')}",
        "",
        f"**Concepts:** {len(package.get('concepts', []))}",
        "",
        "## Recommended Thumbnail Text",
    ]

    lines += [
        f"- {value}"
        for value in package.get(
            "recommended_text_options",
            [],
        )[:6]
    ]

    for concept in package.get("concepts", []):
        lines += [
            "",
            f"## {concept.get('id')}. {concept.get('name')}",
            f"**Thumbnail Text:** {concept.get('thumbnail_text', '')}",
            f"**Emotion:** {concept.get('emotion', '')}",
            f"**Story Moment:** {concept.get('story_moment', '')}",
            "",
            "### Image Generation Prompt",
            concept.get("image_prompt", ""),
            "",
            "### Negative Prompt",
            concept.get("negative_prompt", ""),
        ]

    return "\n".join(lines)


__all__ = [
    "generate_thumbnails",
    "generate_thumbnail_package",
    "generate_thumbnail_concepts",
    "generate_thumbnail",
    "generate_thumbnail_image",
    "format_thumbnail_package",
]


def generate_thumbnail_with_provider(concept, output_path, reference_path=None):
    from agents.thumbnail_fallback import render_thumbnail
    return render_thumbnail(concept, output_path, _generate_gemini_thumbnail_image, reference_path)

def generate_thumbnail_image(concept, output_path="outputs/thumbnail/thumbnail_gemini.png", reference_path=None):
    # Preserve legacy public API and provider behaviour.
    return _generate_gemini_thumbnail_image(concept, output_path, reference_path)
