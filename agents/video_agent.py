"""
Video Agent
===========

Creates a 9:16 YouTube Short from exactly six scene-specific
Pexels video assets and the real Voice Agent narration timeline.

Pipeline:

    Story Planner
        |
        v
    Six scene directions
        |
        v
    Scene-specific Pexels searches
        |
        v
    Six separate MP4 scene files
        |
        v
    FFmpeg portrait normalization
        |
        v
    Six-scene concatenation
        |
        v
    Real narration audio
        |
        v
    final_video.mp4

IMPORTANT:
- This version does NOT use Replicate.
- This version does NOT use Wan.
- Pexels is used only for moving footage.
- Pollinations is used for Character Story illustrations.
- Exactly six scene files are created.
- Generic unrelated fallback searches are intentionally disabled.
- Character Story scenes are generated independently so each scene follows its own story event.
- Character Story still images receive stronger scene-specific camera motion in FFmpeg.
- Pollinations uses the authenticated requests/User-Agent approach verified by the project test.
"""

from __future__ import annotations

import base64
import json
import math
import time
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from urllib.request import Request, urlopen
from urllib.parse import quote

import requests

try:
    from google import genai
    from google.genai import types
except ImportError:
    genai = None
    types = None

try:
    from PIL import Image
except ImportError:
    Image = None


# ============================================================
# SETTINGS
# ============================================================

DEFAULT_OUTPUT_DIR = Path("outputs/video")

DEFAULT_WIDTH = 1080
DEFAULT_HEIGHT = 1920
DEFAULT_FPS = 30

SCENE_COUNT = 6

AI_HORDE_URL = "https://aihorde.net/api/v2"
AI_HORDE_ANONYMOUS_KEY = "0000000000"
AI_HORDE_MODEL = "AlbedoBase XL (SDXL)"
AI_HORDE_WIDTH = 512
AI_HORDE_HEIGHT = 768
AI_HORDE_STEPS = 18
AI_HORDE_CFG = 6.5
AI_HORDE_DENOISING = 0.58
# OFF by default: img2img can make every scene resemble the previous scene.
AI_HORDE_USE_REFERENCE = os.getenv("AI_HORDE_USE_REFERENCE", "false").lower() in {"1", "true", "yes", "on"}
AI_HORDE_TIMEOUT = 300

# Pollinations is the primary Character Story image generator.
# This removes the AI Horde queue/kudos dependency from the main pipeline.
POLLINATIONS_IMAGE_URL = "https://gen.pollinations.ai/image"
POLLINATIONS_IMAGE_MODEL = os.getenv("POLLINATIONS_IMAGE_MODEL", "flux").strip()
POLLINATIONS_IMAGE_WIDTH = 512
POLLINATIONS_IMAGE_HEIGHT = 768
POLLINATIONS_IMAGE_TIMEOUT = int(os.getenv("POLLINATIONS_IMAGE_TIMEOUT", "180") or 180)
# Horde generates a low-cost vertical source; locally we prepare the exact
# 9:16 frame size expected by LTX.
CHARACTER_IMAGE_WIDTH = 720
CHARACTER_IMAGE_HEIGHT = 1280

# Optional true image-to-video generation for Character Story scenes.
# When CHARACTER_VIDEO_MODE=auto and LTX_API_KEY is present, LTX is used.
# Without a key, the existing free FFmpeg motion fallback remains active.
CHARACTER_VIDEO_MODE = os.getenv("CHARACTER_VIDEO_MODE", "ffmpeg").strip().lower()
LTX_API_URL = "https://api.ltx.io/v1/image-to-video"
LTX_MODEL = os.getenv("LTX_MODEL", "ltx-2-5-fast").strip()
LTX_RESOLUTION = os.getenv("LTX_RESOLUTION", "720x1280").strip()
LTX_GENERATE_AUDIO = os.getenv("LTX_GENERATE_AUDIO", "false").strip().lower() in {"1", "true", "yes", "on"}
LTX_TIMEOUT = int(os.getenv("LTX_TIMEOUT", "900") or 900)

PEXELS_ASSET_DIR = DEFAULT_OUTPUT_DIR / "pexels_assets"
GENERATED_SCENE_DIR = DEFAULT_OUTPUT_DIR / "generated_scenes"

DEFAULT_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
PEXELS_ASSET_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_SCENE_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# BASIC HELPERS
# ============================================================

def _clean(value: Any) -> str:
    if value is None:
        return ""

    return " ".join(str(value).split()).strip()


def _dict_get(item: Any, *keys: str) -> Any:
    if not isinstance(item, dict):
        return None

    lowered = {
        str(k).lower(): v
        for k, v in item.items()
    }

    for key in keys:
        value = lowered.get(key.lower())

        if value not in (None, ""):
            return value

    return None


def _env_value(name: str, default: str = "") -> str:
    """
    Read an environment variable.

    Also checks .env because this project already uses dotenv-style
    configuration.
    """

    value = os.getenv(name)

    if value:
        return value.strip().strip('"').strip("'")

    candidates = [
        Path(".env"),
        Path(__file__).resolve().parent.parent / ".env",
    ]

    for env_path in candidates:

        if not env_path.exists():
            continue

        try:
            for raw_line in env_path.read_text(
                encoding="utf-8",
                errors="ignore",
            ).splitlines():

                line = raw_line.strip()

                if (
                    not line
                    or line.startswith("#")
                    or "=" not in line
                ):
                    continue

                key, val = line.split("=", 1)

                if key.strip() == name:
                    return (
                        val.strip()
                        .strip('"')
                        .strip("'")
                    )

        except Exception:
            pass

    return default


# ============================================================
# FFMPEG
# ============================================================

def _find_ffmpeg() -> str:
    """
    Find FFmpeg.

    Supports:
    - normal PATH installation
    - the Gyan.FFmpeg WinGet installation
    """

    ffmpeg = shutil.which("ffmpeg")

    if ffmpeg:
        return ffmpeg

    local_appdata = Path(
        os.environ.get(
            "LOCALAPPDATA",
            "",
        )
    )

    winget_root = (
        local_appdata
        / "Microsoft"
        / "WinGet"
        / "Packages"
    )

    if winget_root.exists():

        matches = sorted(
            winget_root.glob(
                "Gyan.FFmpeg*/ffmpeg-*/bin/ffmpeg.exe"
            )
        )

        if matches:
            return str(matches[0])

    raise RuntimeError(
        "FFmpeg was not found.\n\n"
        "Run:\n"
        "ffmpeg -version\n\n"
        "in PowerShell."
    )


def _find_ffprobe() -> Optional[str]:

    ffprobe = shutil.which("ffprobe")

    if ffprobe:
        return ffprobe

    try:
        ffmpeg = Path(_find_ffmpeg())

        candidate = (
            ffmpeg.parent
            / "ffprobe.exe"
        )

        if candidate.exists():
            return str(candidate)

    except Exception:
        pass

    return None


def _run_command(
    command: Sequence[str],
    *,
    timeout: Optional[int] = None,
) -> subprocess.CompletedProcess:

    command = [str(x) for x in command]

    try:

        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
        )

    except FileNotFoundError as exc:

        raise RuntimeError(
            f"Executable not found: {command[0]}"
        ) from exc

    except subprocess.TimeoutExpired as exc:

        raise RuntimeError(
            "Command timed out:\n"
            + " ".join(command)
        ) from exc

    if result.returncode != 0:

        stderr = (
            result.stderr[-8000:]
            if result.stderr
            else "Unknown FFmpeg error."
        )

        raise RuntimeError(
            "Command failed with exit code "
            f"{result.returncode}:\n\n"
            f"{' '.join(command)}\n\n"
            f"{stderr}"
        )

    return result


# ============================================================
# STORY PLAN
# ============================================================

def _get_scenes(
    story_plan: Any,
) -> List[Dict[str, Any]]:

    if not isinstance(
        story_plan,
        dict,
    ):
        return []

    scenes = story_plan.get("scenes")

    if not isinstance(
        scenes,
        (list, tuple),
    ):
        return []

    result = []

    for scene in scenes:

        if isinstance(
            scene,
            dict,
        ):
            result.append(scene)

    return result


def _get_topic(
    story_plan: Any,
) -> str:

    if not isinstance(
        story_plan,
        dict,
    ):
        return ""

    return _clean(
        story_plan.get("topic")
        or story_plan.get("title")
        or story_plan.get("story_theme")
        or story_plan.get("theme")
    )


def get_scene_prompts(
    story_plan: Any,
) -> List[str]:

    scenes = _get_scenes(
        story_plan
    )

    prompts = []

    for scene in scenes[:SCENE_COUNT]:

        value = _dict_get(
            scene,
            "video_prompt",
            "visual_prompt",
            "visual_direction",
            "scene_direction",
            "visual",
            "description",
            "scene_description",
            "action",
            "purpose",
            "prompt",
        )

        prompts.append(
            _clean(value)
        )

    while len(prompts) < SCENE_COUNT:
        prompts.append("")

    return prompts[:SCENE_COUNT]


def _get_scene_title(
    scene: Dict[str, Any],
) -> str:

    return _clean(
        _dict_get(
            scene,
            "scene_title",
            "title",
            "name",
            "beat",
            "story_beat",
            "purpose",
        )
    )


def _get_scene_narration(
    scene: Dict[str, Any],
) -> str:

    return _clean(
        _dict_get(
            scene,
            "narration",
            "voiceover",
            "voice_over",
            "spoken_text",
            "script",
            "dialogue",
        )
    )


def _strip_metadata(
    text: str,
) -> str:

    if not text:
        return ""

    text = re.sub(
        r"Visual Description\s*:",
        "",
        text,
        flags=re.I,
    )

    text = re.sub(
        r"Camera Shot\s*:",
        "",
        text,
        flags=re.I,
    )

    text = re.sub(
        r"Camera Movement\s*:",
        "",
        text,
        flags=re.I,
    )

    text = re.sub(
        r"Lighting\s*:",
        "",
        text,
        flags=re.I,
    )

    return _clean(text)


# ============================================================
# CHARACTER STORY COMPATIBILITY
# ============================================================

def _find_character_bible(value: Any) -> Any:
    """Find a Character Bible anywhere in the Story Planner object."""

    if isinstance(value, dict):
        for key, item in value.items():
            normalized = str(key).strip().lower().replace("-", "_").replace(" ", "_")
            if normalized in {
                "character_bible",
                "characterbible",
                "characters",
                "character_profiles",
            } and item not in (None, "", [], {}):
                return item

        for item in value.values():
            found = _find_character_bible(item)
            if found not in (None, "", [], {}):
                return found

    elif isinstance(value, (list, tuple)):
        for item in value:
            found = _find_character_bible(item)
            if found not in (None, "", [], {}):
                return found

    return None


def _character_bible_text(story_plan: Any) -> str:
    """Convert the Character Bible to compact, readable prompt text."""

    bible = _find_character_bible(story_plan)

    if bible is None:
        return ""

    if isinstance(bible, str):
        return _clean(bible)

    if isinstance(bible, dict):
        lines: List[str] = []
        for name, details in bible.items():
            if isinstance(details, dict):
                lines.append(f"{name}:")
                for key, item in details.items():
                    lines.append(f"- {key}: {_clean(item)}")
            else:
                lines.append(f"{name}: {_clean(details)}")
        return "\n".join(lines)

    if isinstance(bible, (list, tuple)):
        lines = []
        for item in bible:
            if isinstance(item, dict):
                name = _dict_get(item, "name", "character", "id")
                details = []
                for key, value in item.items():
                    if str(key).lower() in {"name", "character", "id"}:
                        continue
                    details.append(f"{key}: {_clean(value)}")
                if name:
                    lines.append(f"{name}: " + "; ".join(details))
                else:
                    lines.append("; ".join(details))
            else:
                lines.append(_clean(item))
        return "\n".join(x for x in lines if x)

    return _clean(bible)


def is_character_story(story_plan: Any) -> bool:
    text = _clean(story_plan).lower()
    return any(x in text for x in ("character bible", "2d animated", "children's story", "cartoon story", "character story", "story mode")) or ("dinosaur" in text and "history" not in text)

    if not isinstance(story_plan, dict):
        return False

    mode = _clean(
        _dict_get(
            story_plan,
            "mode",
            "story_mode",
            "content_mode",
            "content_type",
            "type",
        )
    ).lower().replace("-", "_").replace(" ", "_")

    if mode in {
        "character",
        "character_story",
        "cartoon",
        "fiction",
        "fictional",
        "story",
        "children",
        "children_story",
    }:
        return True

    if _character_bible_text(story_plan):
        return True

    text = json.dumps(
        story_plan,
        ensure_ascii=False,
    ).lower()

    return any(
        marker in text
        for marker in (
            "character bible",
            "character_bible",
            "small green dinosaur",
            "main character",
            "best friend",
        )
    )


# ============================================================
# SCENE SEARCH QUERY
# ============================================================

def _remove_instruction_words(
    text: str,
) -> str:

    text = _strip_metadata(
        text
    )

    remove_words = [
        "short cinematic video",
        "cinematic visuals",
        "realistic natural motion",
        "wide cinematic",
        "close up framing",
        "wide cinematic framing",
        "no invented events",
        "no logos",
        "no unrelated objects",
        "no on-screen text",
        "animate this specific idea",
        "use realistic natural motion",
    ]

    lowered = text

    for phrase in remove_words:

        lowered = re.sub(
            re.escape(phrase),
            " ",
            lowered,
            flags=re.I,
        )

    return _clean(
        lowered
    )


def _meaningful_tokens(text: str, limit: int = 8) -> List[str]:
    """Return useful search words from a scene description.

    Pexels search performs better when we send a short, concrete
    description instead of a long Story Planner paragraph.
    """

    stopwords = {
        "the", "a", "an", "and", "or", "of", "to", "in", "on",
        "with", "for", "from", "into", "over", "under", "about",
        "this", "that", "these", "those", "is", "are", "was", "were",
        "be", "being", "been", "can", "could", "should", "would",
        "show", "shows", "showing", "scene", "video", "footage",
        "cinematic", "cinematically", "realistic", "realistically",
        "visual", "visuals", "camera", "shot", "movement", "moving",
        "close", "up", "wide", "framing", "natural", "motion",
        "documentary", "style", "lighting", "light", "dark",
        "professional", "dramatic", "beautiful", "image", "images",
        "look", "looks", "appears", "appearing", "there", "their",
        "while", "during", "through", "toward", "towards", "near",
        "very", "more", "than", "then", "also", "only", "just",
    }

    words = re.findall(r"[a-zA-Z][a-zA-Z-]{2,}", text.lower())

    result: List[str] = []
    seen = set()

    for word in words:
        word = word.strip("-")
        if not word or word in stopwords or word in seen:
            continue
        seen.add(word)
        result.append(word)
        if len(result) >= limit:
            break

    return result


def _search_query_for_scene(
    story_plan: Any,
    scene_index: int,
) -> str:
    """Build the primary, scene-specific Pexels query."""

    scenes = _get_scenes(story_plan)
    topic = _get_topic(story_plan)

    if scene_index < 0 or scene_index >= len(scenes):
        return " ".join(_meaningful_tokens(topic, 6))[:180]

    scene = scenes[scene_index]
    title = _get_scene_title(scene)
    direction = _remove_instruction_words(
        _dict_get(
            scene,
            "video_prompt", "visual_prompt", "visual_direction",
            "scene_direction", "visual", "description",
            "scene_description", "action", "purpose", "prompt",
        ) or ""
    )
    narration = _remove_instruction_words(_get_scene_narration(scene))

    # Scene-first is intentional. The old implementation put the whole
    # topic first, which made Pexels over-weight the broad subject and
    # return the same generic footage for several scenes.
    scene_text = " ".join(x for x in (title, direction, narration) if x)
    scene_words = _meaningful_tokens(scene_text, 8)
    topic_words = _meaningful_tokens(topic, 3)

    parts = scene_words[:6]

    # Add one or two topic anchors only when they are not already present.
    for word in topic_words:
        if word not in parts:
            parts.append(word)
        if len(parts) >= 8:
            break

    if not parts:
        parts = topic_words or ["nature"]

    return _clean(" ".join(parts))[:180]


def _scene_search_queries(
    story_plan: Any,
    scene_index: int,
) -> List[str]:
    """Create several focused queries for one scene, in priority order.

    These are still scene-specific; there is deliberately no generic
    fallback such as 'nature', 'science' or 'cinematic'.
    """

    scenes = _get_scenes(story_plan)
    topic = _get_topic(story_plan)

    if scene_index < 0 or scene_index >= len(scenes):
        return [_search_query_for_scene(story_plan, scene_index)]

    scene = scenes[scene_index]
    title = _get_scene_title(scene)
    direction = _remove_instruction_words(
        _dict_get(
            scene,
            "video_prompt", "visual_prompt", "visual_direction",
            "scene_direction", "visual", "description",
            "scene_description", "action", "purpose", "prompt",
        ) or ""
    )
    narration = _remove_instruction_words(_get_scene_narration(scene))

    scene_text = " ".join(x for x in (title, direction, narration) if x)
    scene_words = _meaningful_tokens(scene_text, 10)
    topic_words = _meaningful_tokens(topic, 4)

    queries: List[str] = []

    def add(value: str) -> None:
        value = _clean(value)
        if not value:
            return
        value = re.sub(r"[^a-zA-Z0-9\s'-]", " ", value)
        words = []
        seen_words = set()
        for word in value.split():
            key = word.lower()
            if key in seen_words:
                continue
            seen_words.add(key)
            words.append(word)
        value = _clean(" ".join(words))[:180]
        if value and value.lower() not in {q.lower() for q in queries}:
            queries.append(value)

    # 1. Exact scene title + strongest scene concepts.
    title_words = _meaningful_tokens(title, 4)
    add(" ".join(title_words + scene_words[:4]))

    # 2. Strongest visual concepts only.
    add(" ".join(scene_words[:6]))

    # 3. Scene concepts + a topic anchor.
    add(" ".join(scene_words[:5] + topic_words[:2]))

    # 4. Topic + title, but only as a lower-priority query.
    add(" ".join(topic_words[:3] + title_words[:4]))

    # 5. Topic + strongest scene concept, still scene-specific.
    add(" ".join(topic_words[:3] + scene_words[:3]))

    return queries[:5]


# ============================================================
# PEXELS API
# ============================================================

def _pexels_search(
    query: str,
    per_page: int = 15,
    orientation: str = "portrait",
) -> List[Dict[str, Any]]:

    api_key = _env_value(
        "PEXELS_API_KEY"
    )

    if not api_key:

        raise RuntimeError(
            "PEXELS_API_KEY is missing from .env"
        )

    query = _clean(
        query
    )

    if not query:
        return []

    url = (
        "https://api.pexels.com/videos/search"
        f"?query={quote(query)}"
        f"&per_page={per_page}"
        f"&orientation={quote(orientation)}"
    )

    request = Request(
        url,
        headers={
            "Authorization": api_key,
            "User-Agent": "Youtube-Creator-Studio",
        },
    )

    try:

        with urlopen(
            request,
            timeout=45,
        ) as response:

            data = json.loads(
                response.read().decode(
                    "utf-8"
                )
            )

    except Exception as exc:

        raise RuntimeError(
            "Pexels search failed:\n"
            f"{exc}"
        ) from exc

    videos = data.get(
        "videos",
        []
    )

    if not isinstance(
        videos,
        list,
    ):
        return []

    return [
        x
        for x in videos
        if isinstance(
            x,
            dict,
        )
    ]


# ============================================================
# PEXELS VIDEO FILE SELECTION
# ============================================================

def _choose_video_file(
    video: Dict[str, Any],
) -> Optional[str]:

    files = video.get(
        "video_files",
        [],
    )

    if not isinstance(
        files,
        list,
    ):
        return None

    candidates = []

    for item in files:

        if not isinstance(
            item,
            dict,
        ):
            continue

        link = item.get(
            "link"
        )

        if not link:
            continue

        width = item.get(
            "width"
        ) or 0

        height = item.get(
            "height"
        ) or 0

        quality = str(
            item.get(
                "quality",
                ""
            )
        ).lower()

        # Prefer portrait footage.
        portrait_score = (
            1000
            if height > width
            else 0
        )

        # Prefer 720p-ish / 1080p-ish.
        resolution_score = min(
            int(width or 0),
            int(height or 0),
        )

        quality_score = (
            100
            if quality == "hd"
            else 0
        )

        score = (
            portrait_score
            + resolution_score
            + quality_score
        )

        candidates.append(
            (
                score,
                link,
            )
        )

    if not candidates:
        return None

    candidates.sort(
        reverse=True
    )

    return candidates[0][1]


# ============================================================
# PEXELS RESULT RELEVANCE
# ============================================================

def _video_id(video: Dict[str, Any]) -> str:
    value = video.get("id")
    return str(value) if value is not None else ""


def _video_metadata_text(
    video: Dict[str, Any],
) -> str:
    """Collect searchable metadata exposed by the Pexels response."""

    values: List[str] = []

    for key in ("url", "image", "id"):
        value = video.get(key)
        if value:
            values.append(str(value))

    user = video.get("user")
    if isinstance(user, dict):
        for key in ("name", "url"):
            if user.get(key):
                values.append(str(user[key]))

    return " ".join(values).lower()


def _query_tokens(query: str) -> List[str]:
    return _meaningful_tokens(query, 20)


def _score_pexels_result(
    video: Dict[str, Any],
    query: str,
    query_rank: int = 0,
) -> int:
    """Score a Pexels result conservatively.

    Pexels does not return a reliable semantic caption for every video,
    so search relevance is the strongest signal. We therefore give the
    first query a meaningful bonus, then use portrait/HD properties as
    tie-breakers.
    """

    text = _video_metadata_text(video)
    tokens = _query_tokens(query)

    score = max(0, 120 - (query_rank * 20))

    for token in tokens:
        if token in text:
            score += 4

    files = video.get("video_files", [])
    if isinstance(files, list):
        best_width = 0
        best_height = 0
        best_quality = ""

        for item in files:
            if not isinstance(item, dict):
                continue
            width = int(item.get("width") or 0)
            height = int(item.get("height") or 0)
            quality = str(item.get("quality", "")).lower()

            if height > best_height and height >= width:
                best_width = width
                best_height = height
                best_quality = quality

        if best_height > best_width:
            score += 80
        elif best_height and best_width:
            score += 20

        if best_quality == "hd":
            score += 20

    return score


# ============================================================
# DOWNLOAD
# ============================================================

def _download_video(
    url: str,
    output_path: Path,
) -> Path:

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    request = Request(
        url,
        headers={
            "User-Agent":
                "Youtube-Creator-Studio",
        },
    )

    try:

        with urlopen(
            request,
            timeout=180,
        ) as response:

            data = response.read()

    except Exception as exc:

        raise RuntimeError(
            "Could not download Pexels video:\n"
            f"{exc}"
        ) from exc

    if len(data) < 10000:

        raise RuntimeError(
            "Downloaded Pexels video is unexpectedly small."
        )

    output_path.write_bytes(
        data
    )

    return output_path


# ============================================================
# CLEAN OLD GENERATED SCENES
# ============================================================

def _clear_generated_scenes(
    output_dir: Path,
) -> None:

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    for pattern in (
        "scene_*.mp4",
        "scene_*.jpg",
        "scene_*.jpeg",
        "scene_*.png",
        "scene_*.webp",
    ):

        for path in output_dir.glob(
            pattern
        ):

            try:
                path.unlink()

            except OSError:
                pass


# ============================================================
# GENERATE SIX SCENE VIDEOS
# ============================================================


# ============================================================
# AI HORDE CHARACTER-STORY IMAGE GENERATION
# ============================================================

def _character_scene_text(scene: Dict[str, Any]) -> str:
    """Extract only the actual story event from a Story Planner scene."""

    values = [
        _dict_get(
            scene,
            "scene_title",
            "title",
            "name",
            "story_beat",
            "beat",
        ),
        _dict_get(
            scene,
            "narration",
            "voiceover",
            "voice_over",
            "spoken_text",
            "dialogue",
        ),
        _dict_get(
            scene,
            "visual_prompt",
            "visual_direction",
            "scene_direction",
            "visual",
            "description",
            "scene_description",
            "action",
            "purpose",
        ),
    ]

    text = " ".join(
        _strip_metadata(_clean(value))
        for value in values
        if value not in (None, "")
    )

    # Remove production labels if Qwen returned them inside a single field.
    text = re.sub(
        r"\b(?:visual description|camera shot|camera movement|lighting)\s*:\s*",
        "",
        text,
        flags=re.I,
    )

    return _clean(text)


def _character_image_prompt(
    story_plan: Any,
    scene: Dict[str, Any],
    scene_number: int,
    has_reference: bool = False,
) -> str:
    """Build a short, scene-specific AI Horde prompt.

    Every scene is generated independently. The Story Planner event is the
    source of truth for the action, while the Character Bible preserves
    recurring character appearance. The prompt is intentionally compact so
    AI Horde's replacement-filter limit is never exceeded.
    """
    topic = _get_topic(story_plan) or "children's adventure story"
    bible = _character_bible_text(story_plan)
    event = _character_scene_text(scene)
    title = _get_scene_title(scene)

    directions = {
        1: "Hook: show the characters discovering the problem; active pose and strong reaction.",
        2: "Discovery: show active exploring, searching or moving toward the important goal.",
        3: "Challenge: show the obstacle or danger with clear physical action and reaction.",
        4: "Action: show the most dynamic physical moment and interaction with the environment.",
        5: "Resolution: show the characters actively solving the problem or reaching the solution.",
        6: "Ending: show the successful conclusion with celebration, relief or joyful interaction.",
    }

    direction = directions.get(
        scene_number,
        "Show the characters physically performing the exact story event.",
    )

    prompt = f"""Create ONE finished vertical 9:16 frame for a polished 2D children's animated adventure.

STORY: {topic}
SCENE {scene_number}: {title or 'Story beat'}
ACTUAL STORY EVENT: {event or 'Show the next concrete event in the story.'}
SCENE ACTION: {direction}

CHARACTER BIBLE — SOURCE OF TRUTH:
{bible or 'Keep all fictional characters exactly as defined by the Story Planner.'}

IMPORTANT:
The characters MUST visibly perform the ACTUAL STORY EVENT. This is not a portrait or character sheet.
Use a clearly different pose, body position, facial expression, camera angle and composition for this scene.
Make important objects, obstacles, locations and goals from the event visible.

CHARACTER CONTINUITY:
Keep exact species, face, body proportions, colors, clothing and accessories.
Toby stays a small green dinosaur with a bright orange backpack.
Milo stays a small blue dinosaur with a bright yellow scarf.
Luna stays a small purple dinosaur with a bright pink bow.
Do not replace fictional characters with real animals, humans, toys, statues or photographs.

STYLE:
Polished colorful 2D children's animation, expressive faces, clean cartoon shapes, storybook environment,
clear silhouettes, foreground/middle/background depth, cinematic composition, phone-friendly framing.
Characters should be prominent but leave comfortable space around them.

AVOID:
photorealism, real people, random animals, character sheets, lineups, duplicate characters, wrong species,
wrong colors, missing accessories, generic standing poses, repeated backgrounds, text, subtitles, logos,
watermarks, UI, blurry images, cropped faces, deformed characters, extra limbs.

Return only the finished image.""".strip()

    # Keep a large safety margin below AI Horde's 7000-character filter limit.
    if len(prompt) > 6400:
        # Preserve the beginning, event and continuity while trimming the
        # potentially verbose Character Bible first.
        marker = "CHARACTER BIBLE — SOURCE OF TRUTH:"
        bible_start = prompt.find(marker)
        if bible_start >= 0:
            bible_end = prompt.find("\n\nIMPORTANT:", bible_start)
            if bible_end > bible_start:
                available = max(300, 6400 - (len(prompt) - (bible_end - bible_start)))
                compact_bible = _clean(bible)[:available]
                prompt = prompt[:bible_start + len(marker)] + "\n" + compact_bible + prompt[bible_end:]

    if len(prompt) > 6400:
        prompt = prompt[:6350].rstrip() + "\nReturn only the finished image."

    return prompt


def _resize_character_image(path: Path) -> Path:
    if Image is None:
        raise RuntimeError(
            "Pillow is required for character-story image generation. "
            "Run: pip install Pillow"
        )

    from PIL import ImageOps

    with Image.open(path) as image:
        image = image.convert("RGB")

        # AI Horde is intentionally kept at a free-friendly 512x768 input.
        # Crop/resize locally to 9:16 rather than stretching the characters.
        image = ImageOps.fit(
            image,
            (CHARACTER_IMAGE_WIDTH, CHARACTER_IMAGE_HEIGHT),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )

        image.save(
            path,
            "JPEG",
            quality=88,
            optimize=True,
        )

    return path


def _horde_request(
    method: str,
    path: str,
    payload: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Make an AI Horde request using the verified requests/browser headers."""

    api_key = _env_value(
        "AI_HORDE_API_KEY",
        AI_HORDE_ANONYMOUS_KEY,
    ) or AI_HORDE_ANONYMOUS_KEY

    url = f"{AI_HORDE_URL.rstrip('/')}/{path.lstrip('/')}"

    headers = {
        "apikey": api_key,
        "Client-Agent": "Youtube-Creator-Studio:1.0",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/140.0.0.0 Safari/537.36"
        ),
    }

    try:
        response = requests.request(
            method=method.upper(),
            url=url,
            headers=headers,
            json=payload,
            timeout=90,
        )
    except requests.RequestException as exc:
        raise RuntimeError(
            f"AI Horde network request failed ({method} {path}): {exc}"
        ) from exc

    if not response.ok:
        raise RuntimeError(
            f"AI Horde API request failed ({method} {path}) "
            f"HTTP {response.status_code}: {response.text[:10000]}"
        )

    try:
        return response.json()
    except ValueError as exc:
        raise RuntimeError(
            f"AI Horde returned non-JSON data ({method} {path}): "
            f"{response.text[:2000]}"
        ) from exc

def _reference_image_base64(reference_path: Path) -> str:
    """Return a compact WEBP base64 image for AI Horde img2img."""

    if Image is None:
        raise RuntimeError(
            "Pillow is required for character-story image generation. "
            "Run: pip install Pillow"
        )

    from io import BytesIO

    with Image.open(reference_path) as image:
        image = image.convert("RGB")
        image.thumbnail((512, 768), Image.Resampling.LANCZOS)
        buffer = BytesIO()
        image.save(buffer, format="WEBP", quality=82, method=6)
        return base64.b64encode(buffer.getvalue()).decode("ascii")


def _decode_horde_image(value: str) -> bytes:
    """Decode an AI Horde generation result, supporting base64 or a URL."""

    if not value:
        raise RuntimeError("AI Horde returned an empty image result.")

    if value.startswith("http://") or value.startswith("https://"):
        request = Request(
            value,
            headers={"User-Agent": "Youtube-Creator-Studio"},
        )
        with urlopen(request, timeout=120) as response:
            return response.read()

    if value.startswith("data:") and "," in value:
        value = value.split(",", 1)[1]

    try:
        return base64.b64decode(value)
    except Exception as exc:
        raise RuntimeError("AI Horde returned invalid image data.") from exc


def _generate_pollinations_character_image(
    prompt: str,
    output_path: Path,
    scene_number: int = 1,
    story_plan: Any = None,
) -> Path:
    """Generate a Character Story still through Pollinations.

    Pollinations is authenticated with the user's secret sk_ key. The request
    is deliberately kept at 512x768 so image generation is fast and the final
    720x1280 I2V frame is prepared locally. Each scene gets a deterministic
    seed derived from the story topic plus scene number, while the prompt is
    still scene-specific so the six frames are not duplicates.
    """
    api_key = _env_value("POLLINATIONS_API_KEY")
    if not api_key:
        raise RuntimeError(
            "POLLINATIONS_API_KEY is missing from .env. "
            "Add your Pollinations secret key (sk_...)."
        )

    if not prompt.strip():
        raise RuntimeError("Pollinations received an empty character-scene prompt.")

    # Keep the image prompt focused. The Character Bible and exact scene event
    # are already present in _character_image_prompt; do not add a huge second
    # prompt that can cause unnecessary token/cost growth.
    prompt = prompt.strip()
    if len(prompt) > 9000:
        prompt = prompt[:8950].rstrip() + "\nReturn only the finished image."

    topic = _get_topic(story_plan) if story_plan is not None else "children's adventure"
    # Stable per-story seed + scene variation. This helps recurring designs
    # while guaranteeing that scene 1..6 do not intentionally reuse one frame.
    import hashlib
    digest = hashlib.sha256(topic.encode("utf-8", errors="ignore")).hexdigest()
    base_seed = int(digest[:8], 16) % 900000000
    seed = base_seed + int(scene_number)

    encoded_prompt = quote(prompt, safe="")
    url = (
        f"{POLLINATIONS_IMAGE_URL}/{encoded_prompt}"
        f"?model={quote(_env_value('POLLINATIONS_IMAGE_MODEL', POLLINATIONS_IMAGE_MODEL), safe='')}"
        f"&width={POLLINATIONS_IMAGE_WIDTH}"
        f"&height={POLLINATIONS_IMAGE_HEIGHT}"
        f"&seed={seed}"
    )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Accept": "image/jpeg,image/png,image/*",
        "User-Agent": "Youtube-Creator-Studio/1.0",
    }

    print(
        "[Video Agent] Pollinations image: "
        f"model={_env_value('POLLINATIONS_IMAGE_MODEL', POLLINATIONS_IMAGE_MODEL)}, "
        f"size={POLLINATIONS_IMAGE_WIDTH}x{POLLINATIONS_IMAGE_HEIGHT}, "
        f"scene={scene_number}"
    )

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=POLLINATIONS_IMAGE_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise RuntimeError(f"Pollinations image request failed: {exc}") from exc

    if not response.ok:
        detail = response.text[:8000] if response.text else "No response body."
        raise RuntimeError(
            f"Pollinations image generation failed HTTP {response.status_code}: {detail}"
        )

    content_type = response.headers.get("content-type", "").lower()
    if "image" not in content_type:
        # A JSON error can still arrive with a 200 from a proxy. Do not save it
        # as a .jpg and let FFmpeg fail much later.
        raise RuntimeError(
            "Pollinations returned a non-image response "
            f"({content_type or 'unknown content-type'}): {response.text[:2000]}"
        )

    if len(response.content) < 1000:
        raise RuntimeError(
            f"Pollinations returned an unexpectedly small image ({len(response.content)} bytes)."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)

    return _resize_character_image(output_path)


def _generate_ai_horde_character_image(
    prompt: str,
    output_path: Path,
    reference_path: Optional[Path] = None,
) -> Path:
    """Generate one character-story image through the free AI Horde API.

    Scene 1 is text-to-image. Later scenes use the previous scene as an
    img2img reference so the recurring characters have a much better chance
    of retaining their appearance. AI Horde is community-powered and can be
    used anonymously with its lowest-priority API key.
    """

    negative_prompt = (
        "photorealistic, photograph, real person, realistic human, "
        "random animal, dinosaur toy, dinosaur model, museum statue, "
        "character sheet, lineup, extra characters, duplicate character, "
        "different species, different colors, wrong clothing, text, "
        "subtitle, caption, logo, watermark, UI, interface, "
        "production notes, camera labels, lighting labels, "
        "visual description heading, blurry, cropped face, cut off body"
    )

    payload: Dict[str, Any] = {
        "prompt": prompt,
        "params": {
            "width": AI_HORDE_WIDTH,
            "height": AI_HORDE_HEIGHT,
            "steps": AI_HORDE_STEPS,
            "cfg_scale": AI_HORDE_CFG,
            "sampler_name": "k_euler_a",
            "scheduler": "karras",
            "n_iter": 1,
            "use_nsfw_censor": True,
        },
        "models": [
            _env_value("AI_HORDE_MODEL", AI_HORDE_MODEL),
        ],
        "nsfw": False,
        "slow_workers": False,
        "extra_slow_workers": False,
        "trusted_workers": False,
        "validated_backends": True,
        "shared": False,
    }

    print(
        "[Video Agent] Submitting image to AI Horde "
        f"(model={payload['models'][0]}, "
        f"size={AI_HORDE_WIDTH}x{AI_HORDE_HEIGHT})..."
    )

    # Keep the complete request safely below AI Horde's 7000-character
    # replacement-filter limit. The negative prompt is included in the same
    # field because this API accepts the Stable Diffusion convention.
    negative_suffix = f"\n\nNegative prompt: {negative_prompt}"
    max_prompt_chars = 6400
    available_prompt_chars = max_prompt_chars - len(negative_suffix)
    if available_prompt_chars < 1000:
        raise RuntimeError("AI Horde prompt configuration is unexpectedly large.")
    payload["prompt"] = prompt[:available_prompt_chars].rstrip() + negative_suffix

    try:
        response = _horde_request(
            "POST",
            "/generate/async",
            payload,
        )
    except RuntimeError as exc:
        # AI Horde can temporarily require upfront Kudos for larger jobs
        # during heavy demand. Automatically retry once with a smaller,
        # cheaper configuration instead of asking the user to pay.
        detail = str(exc)
        if "KudosUpfront" not in detail and "upfront" not in detail.lower():
            raise

        fallback_width = 448
        fallback_height = 704
        fallback_steps = 14
        print(
            "[Video Agent] AI Horde requested upfront Kudos for the first "
            "configuration. Retrying with free-friendly "
            f"{fallback_width}x{fallback_height}, {fallback_steps} steps..."
        )
        payload["params"]["width"] = fallback_width
        payload["params"]["height"] = fallback_height
        payload["params"]["steps"] = fallback_steps
        response = _horde_request(
            "POST",
            "/generate/async",
            payload,
        )

    request_id = str(response.get("id") or "").strip()
    if not request_id:
        raise RuntimeError(
            "AI Horde did not return a generation request ID: "
            f"{response}"
        )

    print(
        f"[Video Agent] AI Horde request queued: {request_id} "
        f"(kudos={response.get('kudos', 'unknown')})"
    )

    deadline = time.time() + AI_HORDE_TIMEOUT
    last_report = 0.0

    while time.time() < deadline:
        check = _horde_request(
            "GET",
            f"/generate/check/{request_id}",
        )

        now = time.time()
        if now - last_report >= 8:
            print(
                "[Video Agent] AI Horde queue: "
                f"position={check.get('queue_position', '?')} | "
                f"waiting={check.get('waiting', '?')} | "
                f"processing={check.get('processing', '?')} | "
                f"finished={check.get('finished', '?')}"
            )
            last_report = now

        if check.get("faulted"):
            raise RuntimeError(
                f"AI Horde generation faulted: {check}"
            )

        if check.get("is_possible") is False:
            raise RuntimeError(
                "AI Horde currently has no eligible worker for this request. "
                f"Status: {check}"
            )

        if check.get("done") or int(check.get("finished") or 0) > 0:
            break

        time.sleep(5)
    else:
        raise RuntimeError(
            "AI Horde generation timed out after "
            f"{AI_HORDE_TIMEOUT} seconds. Request ID: {request_id}"
        )

    # The full status endpoint is intentionally called only after completion;
    # AI Horde documents it as rate-limited and asks clients to use /check
    # while a request is running.
    status = _horde_request(
        "GET",
        f"/generate/status/{request_id}",
    )

    generations = status.get("generations") or []
    if not generations:
        raise RuntimeError(
            "AI Horde reported completion but returned no generated image. "
            f"Status: {status}"
        )

    generation = generations[0] or {}
    if generation.get("censored"):
        raise RuntimeError("AI Horde censored the generated character scene.")

    image_bytes = _decode_horde_image(
        str(generation.get("img") or "")
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(image_bytes)

    if output_path.stat().st_size < 1000:
        raise RuntimeError(
            f"AI Horde returned an unexpectedly small image: {output_path}"
        )

    return _resize_character_image(output_path)



def _character_motion_prompt(
    story_plan: Any,
    scene: Dict[str, Any],
    scene_number: int,
) -> str:
    """Build a concise, action-first LTX image-to-video prompt.

    The still image is the first frame. The prompt tells LTX what the
    character itself should physically do, instead of asking for generic
    camera motion. It deliberately avoids repeating the whole image prompt.
    """
    topic = _get_topic(story_plan) or "children's animated adventure"
    title = _get_scene_title(scene)
    event = _character_scene_text(scene)
    narration = _get_scene_narration(scene)

    context = _clean(". ".join(x for x in (title, event, narration) if x))
    if len(context) > 1600:
        context = context[:1600].rsplit(" ", 1)[0]

    low = context.lower()

    if any(x in low for x in ("run", "running", "race", "chase", "escape")):
        choreography = (
            "The dinosaur actively runs forward: alternate the legs visibly, swing the arms, "
            "bounce the body naturally, and sway the tail with each step."
        )
    elif any(x in low for x in ("jump", "jumping", "leap", "leaping", "hop")):
        choreography = (
            "The dinosaur bends its knees, pushes off, visibly leaves the ground, moves through "
            "the jump, then lands with a small body bounce and recovery."
        )
    elif any(x in low for x in ("climb", "climbing", "ladder")):
        choreography = (
            "The dinosaur visibly climbs: arms reach and pull while the legs alternate upward, "
            "with the torso and tail balancing the movement."
        )
    elif any(x in low for x in ("search", "searching", "discover", "discovered", "find", "look", "looking")):
        choreography = (
            "The dinosaur actively searches: turn the head from side to side, shift its body, "
            "take a few steps, then lean toward or reach toward the discovered object."
        )
    elif any(x in low for x in ("hide", "hiding", "sneak", "sneaking")):
        choreography = (
            "The dinosaur cautiously sneaks sideways and lowers its body, turns its head to check "
            "the surroundings, and reacts subtly to what it sees."
        )
    elif any(x in low for x in ("help", "helping", "rescue", "save", "pull", "push")):
        choreography = (
            "The dinosaur visibly interacts with the story object or companion: reach with the arms, "
            "shift weight, push or pull, and use the whole body to complete the action."
        )
    elif any(x in low for x in ("danger", "dangerous", "scared", "afraid", "threat", "fall")):
        choreography = (
            "The dinosaur visibly reacts to danger: eyes widen, head turns quickly, body recoils or "
            "steps back, arms move for balance, and the tail follows the motion."
        )
    elif scene_number == 1:
        choreography = (
            "The dinosaur reacts immediately: turn the head, widen the eyes, take a quick step, "
            "move the arms, and sway the tail while looking toward the story problem."
        )
    elif scene_number == 2:
        choreography = (
            "The dinosaur explores actively: walk several small steps, turn the head, look around, "
            "and lean or reach toward the important discovery."
        )
    elif scene_number == 3:
        choreography = (
            "The dinosaur faces the challenge with strong physical action: shift stance, move the "
            "arms and legs, and visibly react to the obstacle."
        )
    elif scene_number == 4:
        choreography = (
            "Make this the most energetic scene: clear full-body movement, active arms and legs, "
            "tail movement, and a readable interaction with the environment."
        )
    elif scene_number == 5:
        choreography = (
            "The dinosaur actively solves the problem: reach, push, pull, step and react as the "
            "solution happens, then show visible relief."
        )
    else:
        choreography = (
            "The dinosaur celebrates naturally: shift its body, move its arms, wag or sway its tail, "
            "smile, and finish with a small wave or happy movement."
        )

    return _clean(f"""
Animate this exact first frame into a short children's animated scene.
Story topic: {topic}
Scene {scene_number}: {context}

REQUIRED CHARACTER ACTION:
{choreography}

The character itself must move throughout the shot, not just the camera. Preserve the exact
character identity from the first frame: same species, face, eye design, body proportions,
colors, clothing, accessories and art style. Keep the original scene and background stable.
Use smooth continuous physical motion with believable weight and follow-through. Add only subtle
environmental movement such as leaves or grass when appropriate.

Do not replace the character, redesign it, add characters, morph the face, change colors, turn it
into a real animal, or create text, subtitles, logos or watermarks. No frozen character with only
camera zoom. No camera spin. No scene replacement.
""")[:5000]


def _image_to_video_ltx(
    image_path: Path,
    output_path: Path,
    motion_prompt: str,
    duration: float,
) -> Path:
    """Generate one true I2V clip through the LTX sync API."""
    api_key = _env_value("LTX_API_KEY")
    if not api_key:
        raise RuntimeError("LTX_API_KEY is missing.")

    if not image_path.exists():
        raise FileNotFoundError(f"I2V source image does not exist: {image_path}")

    raw = image_path.read_bytes()
    if len(raw) > 7 * 1024 * 1024:
        raise RuntimeError("I2V source image is larger than the LTX data-URI limit.")

    image_uri = "data:image/jpeg;base64," + base64.b64encode(raw).decode("ascii")

    # LTX's synchronous image-to-video endpoint accepts an integer duration.
    # Keep the requested clip short so each scene stays close to narration timing.
    requested_duration = max(2, min(8, int(round(float(duration)))))

    payload = {
        "image_uri": image_uri,
        "prompt": motion_prompt[:5000],
        "model": _env_value("LTX_MODEL", LTX_MODEL),
        "duration": requested_duration,
        "resolution": _env_value("LTX_RESOLUTION", LTX_RESOLUTION),
        "fps": 24,
        "generate_audio": False,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "Accept": "video/mp4",
        "User-Agent": "Youtube-Creator-Studio/1.0",
    }

    print(
        f"[Video Agent] True I2V: LTX {payload['model']} "
        f"at {payload['resolution']} ({requested_duration}s)..."
    )

    try:
        response = requests.post(
            LTX_API_URL,
            headers=headers,
            json=payload,
            timeout=LTX_TIMEOUT,
        )
    except requests.RequestException as exc:
        raise RuntimeError(f"LTX image-to-video request failed: {exc}") from exc

    if not response.ok:
        raise RuntimeError(
            f"LTX image-to-video failed HTTP {response.status_code}: "
            f"{response.text[:8000]}"
        )

    content_type = response.headers.get("content-type", "").lower()
    if "video" not in content_type and len(response.content) < 10000:
        raise RuntimeError(
            "LTX returned an unexpected response instead of an MP4: "
            + response.text[:2000]
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(response.content)

    if output_path.stat().st_size < 10000:
        raise RuntimeError(f"LTX returned an unexpectedly small video: {output_path}")

    # LTX returns a valid clip, but normalize its actual duration later against
    # the real narration timeline. This also protects against any model-side
    # duration rounding.
    return output_path


def _generate_character_video(
    story_plan: Any,
    scene: Dict[str, Any],
    scene_number: int,
    image_path: Path,
    output_path: Path,
    duration: float,
    width: int,
    height: int,
    fps: int,
) -> Path:
    """Use LTX for true character motion when configured; otherwise fallback."""
    mode = _env_value("CHARACTER_VIDEO_MODE", CHARACTER_VIDEO_MODE).lower().strip()
    use_ltx = mode in {"ltx", "ltx_api", "image_to_video", "i2v"}
    if mode == "auto":
        use_ltx = bool(_env_value("LTX_API_KEY"))

    if use_ltx:
        motion_prompt = _character_motion_prompt(story_plan, scene, scene_number)
        try:
            return _image_to_video_ltx(
                image_path,
                output_path,
                motion_prompt,
                duration,
            )
        except Exception as exc:
            if mode != "auto":
                raise
            print(
                "[Video Agent] LTX I2V unavailable; falling back to free FFmpeg motion: "
                f"{exc}"
            )

    return _animate_character_image(
        image_path,
        output_path,
        duration,
        width,
        height,
        fps,
        scene_number - 1,
    )

def _animate_character_image(
    image_path: Path,
    output_path: Path,
    duration: float,
    width: int,
    height: int,
    fps: int,
    scene_index: int,
) -> Path:
    """Turn a still image into a real moving camera shot with FFmpeg.

    This is intentionally a free local Ken-Burns renderer, not fake frame
    duplication. The source is looped, zoompan emits one output frame per
    input frame, and the camera position/zoom changes continuously using
    zoompan's documented ``on`` output-frame counter.

    Six scenes use six different restrained camera paths so both generated
    Pollinations images and user-uploaded images visibly move.
    """
    ffmpeg = _find_ffmpeg()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    duration = max(0.8, float(duration))
    frames = max(1, int(math.ceil(duration * fps)))
    movement = scene_index % 6

    # Keep the complete subject inside the frame while providing enough
    # overscan for the camera to travel. zoompan itself performs the final
    # crop from the enlarged input frame.
    source_scale = 1.18
    source_width = int(math.ceil(width * source_scale))
    source_height = int(math.ceil(height * source_scale))

    progress = f"min(on/{frames},1)"

    motions = [
        # Slow push in, with a gentle left -> right drift.
        (
            f"1+0.12*{progress}",
            f"(iw-iw/zoom)*(0.18+0.48*{progress})",
            "(ih-ih/zoom)*0.50",
        ),
        # Slow pull out, with a right -> left drift.
        (
            f"1.12-0.12*{progress}",
            f"(iw-iw/zoom)*(0.66-0.48*{progress})",
            "(ih-ih/zoom)*0.50",
        ),
        # Gentle upward reveal.
        (
            f"1+0.08*{progress}",
            "(iw-iw/zoom)*0.50",
            f"(ih-ih/zoom)*(0.72-0.42*{progress})",
        ),
        # Gentle downward reveal.
        (
            f"1+0.08*{progress}",
            "(iw-iw/zoom)*0.50",
            f"(ih-ih/zoom)*(0.10+0.42*{progress})",
        ),
        # Left -> right cinematic pan.
        (
            f"1+0.06*{progress}",
            f"(iw-iw/zoom)*(0.06+0.82*{progress})",
            "(ih-ih/zoom)*0.50",
        ),
        # Right -> left cinematic pan.
        (
            f"1+0.06*{progress}",
            f"(iw-iw/zoom)*(0.88-0.82*{progress})",
            "(ih-ih/zoom)*0.50",
        ),
    ]

    zoom_expr, x_expr, y_expr = motions[movement]

    filter_graph = (
        f"scale={source_width}:{source_height}:force_original_aspect_ratio=increase,"
        f"crop={source_width}:{source_height},"
        f"zoompan=z='{zoom_expr}':"
        f"x='{x_expr}':"
        f"y='{y_expr}':"
        f"d=1:"
        f"s={width}x{height}:"
        f"fps={fps},"
        "setsar=1,format=yuv420p"
    )

    command = [
        ffmpeg,
        "-y",
        "-loop", "1",
        "-i", str(image_path),
        "-t", f"{duration:.3f}",
        "-vf", filter_graph,
        "-an",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "22",
        "-pix_fmt", "yuv420p",
        "-r", str(fps),
        "-movflags", "+faststart",
        str(output_path),
    ]

    print(
        f"[Video Agent] FFmpeg motion: scene={scene_index + 1} "
        f"path={movement + 1}/6 duration={duration:.2f}s"
    )

    _run_command(
        command,
        timeout=max(180, int(duration * 30)),
    )

    if not output_path.exists() or output_path.stat().st_size < 10000:
        raise RuntimeError(
            f"FFmpeg did not create a valid moving scene: {output_path}"
        )

    return output_path

def _generate_character_story_assets(
    story_plan: Any,
    output_dir: Path,
    width: int,
    height: int,
    fps: int,
) -> List[Path]:
    """Generate six consistent character-story scenes without Pexels."""

    scenes = _get_scenes(story_plan)
    if len(scenes) != SCENE_COUNT:
        raise RuntimeError(
            f"Character Story requires exactly {SCENE_COUNT} scenes; "
            f"received {len(scenes)}."
        )


    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    image_dir = output_dir / "character_images"
    image_dir.mkdir(parents=True, exist_ok=True)

    _clear_generated_scenes(output_dir)
    if GENERATED_SCENE_DIR.resolve() != output_dir.resolve():
        _clear_generated_scenes(GENERATED_SCENE_DIR)

    # Remove old character images so a previous topic can never leak into
    # the current video.
    for pattern in ("scene_*.jpg", "scene_*.jpeg", "scene_*.png", "scene_*.webp"):
        for old in image_dir.glob(pattern):
            try:
                old.unlink()
            except OSError:
                pass

    try:
        import streamlit as st
        voice_package = (
            st.session_state.get("voice_package")
            or st.session_state.get("voice")
        )
    except Exception:
        voice_package = None

    try:
        durations = _scene_durations(voice_package, SCENE_COUNT) if voice_package else [5.0] * SCENE_COUNT
    except Exception:
        durations = [5.0] * SCENE_COUNT

    generated: List[Path] = []
    manifest: List[Dict[str, Any]] = []

    print("\n" + "=" * 70)
    print("[Video Agent] CHARACTER STORY MODE")
    print(f"[Video Agent] Topic: {_get_topic(story_plan)}")
    print(f"[Video Agent] Image model: {_env_value('POLLINATIONS_IMAGE_MODEL', POLLINATIONS_IMAGE_MODEL)} (Pollinations)")
    print("[Video Agent] Pexels is DISABLED for this story.")
    print("[Video Agent] Independent scene generation: ON (no img2img reuse)")
    print("=" * 70)

    for index, scene in enumerate(scenes, start=1):
        image_path = image_dir / f"scene_{index:02d}.jpg"
        video_path = output_dir / f"scene_{index:02d}.mp4"

        prompt = _character_image_prompt(
            story_plan,
            scene,
            index,
            False,
        )

        print(f"\n[Video Agent] Character scene {index}/6")
        print(f"[Video Agent] Story event: {_character_scene_text(scene)}")
        print("[Video Agent] Generating character-consistent illustration...")

        try:
            _generate_pollinations_character_image(
                prompt,
                image_path,
                index,
                story_plan,
            )
        except Exception as exc:
            raise RuntimeError(
                f"Character scene {index} generation failed: {exc}"
            ) from exc

        _generate_character_video(
            story_plan,
            scene,
            index,
            image_path,
            video_path,
            durations[index - 1],
            width,
            height,
            fps,
        )

        generated.append(video_path)

        manifest.append({
            "scene": index,
            "title": _get_scene_title(scene),
            "narration": _get_scene_narration(scene),
            "story_event": _character_scene_text(scene),
            "image_path": str(image_path.resolve()),
            "video_path": str(video_path.resolve()),
            "generator": _env_value("POLLINATIONS_IMAGE_MODEL", POLLINATIONS_IMAGE_MODEL),
            "video_generator": _env_value("CHARACTER_VIDEO_MODE", CHARACTER_VIDEO_MODE),
        })

        print(f"[Video Agent] Scene {index}/6 ready: {video_path}")

    manifest_path = output_dir / "scene_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "mode": "character_story",
                "topic": _get_topic(story_plan),
                "character_bible": _character_bible_text(story_plan),
                "scene_count": SCENE_COUNT,
                "generator": _env_value("POLLINATIONS_IMAGE_MODEL", POLLINATIONS_IMAGE_MODEL),
                "image_size": f"{POLLINATIONS_IMAGE_WIDTH}x{POLLINATIONS_IMAGE_HEIGHT}",
                "scenes": manifest,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    return generated

def _topic_visual_guidance(topic: str, scene_text: str) -> str:
    """Give Pollinations domain-aware instructions for arbitrary topics."""
    text = f"{topic} {scene_text}".lower()

    if any(x in text for x in (
        "heart", "blood", "brain", "lung", "anatomy", "medical", "medicine",
        "body", "organ", "artery", "vein", "cell", "disease", "physiology",
    )):
        return (
            "Show the actual anatomical structure or biological process described. "
            "For medical topics, prefer scientifically accurate anatomy or a clear "
            "scientific visualization. Do not substitute doctors, hospitals, patients, "
            "or generic healthcare stock photography."
        )

    if any(x in text for x in (
        "neural network", "deep learning", "machine learning", "artificial intelligence",
        "ai model", "neuron", "neurons", "weights", "backpropagation", "training data",
    )):
        return (
            "Show the actual AI mechanism described: neurons, layers, nodes, connections, "
            "weights, activations, gradients, data flow, training, or inference as appropriate. "
            "Do not use generic robots, office workers, or people using laptops."
        )

    if any(x in text for x in (
        "cpu", "processor", "computer", "semiconductor", "transistor", "chip",
        "software", "algorithm", "memory", "ram", "database", "server", "internet",
        "network", "protocol", "code",
    )):
        return (
            "Show the actual technical system, architecture, circuit, data path, device, "
            "software concept, or computing process being explained. Prefer technical "
            "visualization over generic technology lifestyle photography."
        )

    if any(x in text for x in (
        "photosynthesis", "plant", "chlorophyll", "chloroplast", "ecosystem", "biology",
        "dna", "rna", "protein", "mitosis", "evolution",
    )):
        return (
            "Show the actual biological object or process: plants, cells, molecules, "
            "energy flow, structures, or organisms that the scene explains."
        )

    if any(x in text for x in (
        "black hole", "galaxy", "space", "planet", "star", "gravity", "orbit",
        "universe", "astronomy", "solar system",
    )):
        return (
            "Show the actual astronomical object or physical process described, including "
            "orbits, gravity, accretion, stars, planets, spacetime, or light paths as appropriate."
        )

    if any(x in text for x in (
        "stock market", "share", "stocks", "trading", "investment", "economy",
        "inflation", "interest rate", "finance", "financial market",
    )):
        return (
            "Show the actual financial mechanism described using meaningful market activity, "
            "price movement, orders, ownership, supply/demand, exchange activity, or clear "
            "conceptual financial visualization. Avoid generic office scenes."
        )

    if any(x in text for x in (
        "history", "historical", "empire", "war", "battle", "revolution", "ancient",
        "medieval", "king", "queen", "civilization", "independence",
    )):
        return (
            "Depict the actual historical event, era, artifact, architecture, clothing, "
            "technology, landscape, or place described by the scene. Keep the period coherent."
        )

    if any(x in text for x in (
        "geography", "continent", "country", "river", "mountain", "desert", "ocean",
        "map", "climate", "volcano", "earthquake", "tectonic",
    )):
        return (
            "Show the actual geographic location, terrain, map relationship, landscape, "
            "geological feature, or geographic process described."
        )

    if any(x in text for x in (
        "math", "mathematics", "equation", "geometry", "algebra", "calculus", "graph",
        "probability", "statistics", "theorem", "fraction",
    )):
        return (
            "Show the actual mathematical concept with clean graphs, geometry, quantities, "
            "relationships, equations, or spatial reasoning. Avoid generic classroom imagery."
        )

    return (
        "Show the actual subject, object, process, mechanism, place, event, or concept "
        "described by this scene. Do not replace it with generic stock photography."
    )


def _topic_scene_image_prompt(
    story_plan: Any,
    scene: Dict[str, Any],
    scene_number: int,
) -> str:
    """Build a separate factual image prompt for every scene."""
    topic = _get_topic(story_plan) or "educational topic"
    title = _get_scene_title(scene) or f"Scene {scene_number}"
    narration = _get_scene_narration(scene)
    direction = _clean(_dict_get(
        scene,
        "video_prompt", "visual_prompt", "visual_direction",
        "scene_direction", "visual", "description", "scene_description",
        "action", "purpose", "prompt",
    ))
    combined = _clean(" ".join(x for x in (title, narration, direction) if x))
    guidance = _topic_visual_guidance(topic, combined)

    return f"""
Create ONE vertical 9:16 educational visual for a YouTube Short.

OVERALL TOPIC:
{topic}

SCENE {scene_number} TITLE:
{title}

SCENE NARRATION:
{narration or "No narration supplied."}

STORY PLANNER VISUAL DIRECTION:
{direction or "Visually explain the exact idea described by this scene."}

SUBJECT-SPECIFIC VISUAL REQUIREMENT:
{guidance}

CRITICAL RULE:
The image must visibly depict the actual subject and process of THIS scene.
Use the topic, title, narration and visual direction together. Every scene must be
visually different and directly relevant to its own explanation.

NEVER SUBSTITUTE WITH:
random people, office workers, classroom scenes, calculators, food, generic laptops,
generic doctors, generic business meetings, generic lifestyle photography, unrelated
stock footage, decorative abstract backgrounds, or a vague symbolic image.

STYLE:
Cinematic educational visualization, detailed, high quality, strong central composition,
clear subject, phone-friendly vertical framing, realistic or scientific illustration as
appropriate to the subject.

DO NOT INCLUDE:
text, captions, subtitles, readable labels, logos, watermarks, UI, branding, charts with
invented text, or unrelated characters.

Return only the finished image.
""".strip()[:8500]


def _prepare_uploaded_scene_image(source_path: Path, output_path: Path) -> Path:
    """Normalize one uploaded image to the project's vertical source format."""
    if Image is None:
        raise RuntimeError("Pillow is required for uploaded scene images.")

    from PIL import ImageOps

    with Image.open(source_path) as image:
        image = image.convert("RGB")
        image = ImageOps.fit(
            image,
            (CHARACTER_IMAGE_WIDTH, CHARACTER_IMAGE_HEIGHT),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.save(output_path, "JPEG", quality=90, optimize=True)

    return output_path


def generate_uploaded_scene_assets(
    story_plan: Any,
    image_paths: Sequence[str | Path],
    output_dir: Path,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    fps: int = DEFAULT_FPS,
    voice_package: Optional[Dict[str, Any]] = None,
) -> List[Path]:
    """Turn exactly six user-uploaded images into six moving scene videos."""
    if len(image_paths) != SCENE_COUNT:
        raise ValueError(
            f"Upload mode requires exactly {SCENE_COUNT} images; "
            f"received {len(image_paths)}."
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    image_dir = output_dir / "uploaded_images"
    image_dir.mkdir(parents=True, exist_ok=True)

    if voice_package is None:
        try:
            import streamlit as st
            voice_package = (
                st.session_state.get("voice_package")
                or st.session_state.get("voice")
            )
        except Exception:
            voice_package = None

    try:
        durations = (
            _scene_durations(voice_package, SCENE_COUNT)
            if voice_package else [5.0] * SCENE_COUNT
        )
    except Exception:
        durations = [5.0] * SCENE_COUNT

    scenes = _get_scenes(story_plan)
    mode_value = _env_value("CHARACTER_VIDEO_MODE", CHARACTER_VIDEO_MODE).lower().strip()
    use_ltx = mode_value in {"ltx", "ltx_api", "image_to_video", "i2v"}

    _clear_generated_scenes(output_dir)

    generated: List[Path] = []
    manifest: List[Dict[str, Any]] = []

    for index, source in enumerate(image_paths, start=1):
        source_path = Path(source)
        if not source_path.exists():
            raise FileNotFoundError(
                f"Uploaded Scene {index} image does not exist: {source_path}"
            )

        prepared = image_dir / f"scene_{index:02d}.jpg"
        video_path = output_dir / f"scene_{index:02d}.mp4"
        _prepare_uploaded_scene_image(source_path, prepared)

        scene = scenes[index - 1] if index - 1 < len(scenes) else {}

        if use_ltx:
            motion_prompt = _character_motion_prompt(story_plan, scene, index)
            _image_to_video_ltx(prepared, video_path, motion_prompt, durations[index - 1])
        else:
            _animate_character_image(
                prepared,
                video_path,
                durations[index - 1],
                width,
                height,
                fps,
                index - 1,
            )

        generated.append(video_path)
        manifest.append({
            "scene": index,
            "title": _get_scene_title(scene),
            "narration": _get_scene_narration(scene),
            "source_image": str(source_path.resolve()),
            "prepared_image": str(prepared.resolve()),
            "video_path": str(video_path.resolve()),
            "image_generator": "User upload",
            "video_generator": "LTX" if use_ltx else "FFmpeg motion",
        })

    manifest_path = output_dir / "scene_manifest.json"
    manifest_path.write_text(
        json.dumps({
            "mode": "uploaded_images",
            "topic": _get_topic(story_plan),
            "scene_count": SCENE_COUNT,
            "video_mode": "LTX" if use_ltx else "FFmpeg motion",
            "scenes": manifest,
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return generated


def generate_character_scene_assets(
    story_plan: Any,
    output_dir: Path,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    mode: Optional[str] = None,
) -> List[Path]:
    """Generate six scene videos while preserving the original public API.

    Character Story mode keeps its existing Character Bible/Pollinations/LTX
    behaviour. Generic factual/documentary topics now use Pollinations Flux for
    six independent topic-specific images, followed by free FFmpeg motion.
    Pexels is retained elsewhere in this module for legacy/optional use but is
    no longer the automatic subject-scene generator.
    """
    if is_character_story(story_plan):
        return _generate_character_story_assets(
            story_plan,
            Path(output_dir),
            width,
            height,
            DEFAULT_FPS,
        )

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    scenes = _get_scenes(story_plan)
    if len(scenes) != SCENE_COUNT:
        raise RuntimeError(
            "Story Planner must provide exactly "
            f"{SCENE_COUNT} scenes. Received: {len(scenes)}"
        )

    # Explicit LTX only. The default is always free FFmpeg motion.
    mode_value = (
        mode
        or _env_value("CHARACTER_VIDEO_MODE", CHARACTER_VIDEO_MODE)
    ).lower().strip()
    use_ltx = mode_value in {"ltx", "ltx_api", "image_to_video", "i2v"}

    prompts = [
        _topic_scene_image_prompt(story_plan, scene, i + 1)
        for i, scene in enumerate(scenes)
    ]

    try:
        import streamlit as st
        voice_package = (
            st.session_state.get("voice_package")
            or st.session_state.get("voice")
        )
    except Exception:
        voice_package = None

    try:
        durations = (
            _scene_durations(voice_package, SCENE_COUNT)
            if voice_package else [5.0] * SCENE_COUNT
        )
    except Exception:
        durations = [5.0] * SCENE_COUNT

    image_dir = output_dir / "pollinations_images"
    image_dir.mkdir(parents=True, exist_ok=True)

    _clear_generated_scenes(output_dir)
    if GENERATED_SCENE_DIR.resolve() != output_dir.resolve():
        _clear_generated_scenes(GENERATED_SCENE_DIR)

    for old in image_dir.glob("scene_*"):
        try:
            old.unlink()
        except OSError:
            pass

    paths: List[Path] = []
    manifest: List[Dict[str, Any]] = []

    print("\n" + "=" * 70)
    print("[Video Agent] GENERIC TOPIC-SPECIFIC SCENE MODE")
    print(f"[Video Agent] Topic: {_get_topic(story_plan)}")
    print(
        "[Video Agent] Image generator: Pollinations "
        f"{_env_value('POLLINATIONS_IMAGE_MODEL', POLLINATIONS_IMAGE_MODEL)}"
    )
    print("[Video Agent] Pexels: DISABLED for automatic subject scenes")
    print("[Video Agent] AI Horde: DISABLED")
    print(
        "[Video Agent] Video motion: "
        + ("LTX (explicitly selected)" if use_ltx else "FFmpeg motion (default)")
    )
    print("=" * 70)

    for i, scene in enumerate(scenes):
        scene_number = i + 1
        image_path = image_dir / f"scene_{scene_number:02d}.jpg"
        output_path = output_dir / f"scene_{scene_number:02d}.mp4"

        print("\n" + "-" * 70)
        print(f"[Video Agent] SCENE {scene_number}/6")
        print(f"[Video Agent] Title: {_get_scene_title(scene)}")
        print(f"[Video Agent] Narration: {_get_scene_narration(scene)[:350]}")
        print(f"[Video Agent] Visual direction: {get_scene_prompts(story_plan)[i][:350]}")
        print("[Video Agent] Generating independent Pollinations Flux subject image...")

        try:
            _generate_pollinations_character_image(
                prompts[i],
                image_path,
                scene_number,
                story_plan,
            )
        except Exception as exc:
            raise RuntimeError(
                f"Pollinations scene {scene_number} generation failed: {exc}"
            ) from exc

        if use_ltx:
            motion_prompt = _character_motion_prompt(
                story_plan,
                scene,
                scene_number,
            )
            _image_to_video_ltx(
                image_path,
                output_path,
                motion_prompt,
                durations[i],
            )
            video_generator = "LTX"
        else:
            _animate_character_image(
                image_path,
                output_path,
                durations[i],
                width,
                height,
                DEFAULT_FPS,
                i,
            )
            video_generator = "FFmpeg motion"

        if not output_path.exists() or output_path.stat().st_size < 10000:
            raise RuntimeError(
                f"Scene {scene_number} video was not created correctly: {output_path}"
            )

        paths.append(output_path)
        manifest.append({
            "scene": scene_number,
            "title": _get_scene_title(scene),
            "narration": _get_scene_narration(scene),
            "visual_direction": get_scene_prompts(story_plan)[i],
            "image_prompt": prompts[i],
            "image_path": str(image_path.resolve()),
            "video_path": str(output_path.resolve()),
            "image_generator": (
                "Pollinations "
                + _env_value("POLLINATIONS_IMAGE_MODEL", POLLINATIONS_IMAGE_MODEL)
            ),
            "video_generator": video_generator,
            "duration_seconds": round(float(durations[i]), 3),
        })

        print(f"[Video Agent] Scene {scene_number}/6 ready: {output_path}")

    if len(paths) != SCENE_COUNT:
        raise RuntimeError(
            f"Video Agent failed to create exactly {SCENE_COUNT} scenes. "
            f"Created {len(paths)}."
        )

    manifest_path = output_dir / "scene_manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "mode": "pollinations_topic_specific",
                "topic": _get_topic(story_plan),
                "scene_count": SCENE_COUNT,
                "generator": (
                    "Pollinations "
                    + _env_value("POLLINATIONS_IMAGE_MODEL", POLLINATIONS_IMAGE_MODEL)
                ),
                "image_size": f"{POLLINATIONS_IMAGE_WIDTH}x{POLLINATIONS_IMAGE_HEIGHT}",
                "video_mode": "LTX" if use_ltx else "FFmpeg motion",
                "scenes": manifest,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\n" + "=" * 70)
    print("[Video Agent] Six topic-specific moving scene videos created successfully.")
    print(f"[Video Agent] Scene manifest: {manifest_path}")
    print("=" * 70)

    return paths


# ============================================================
# NARRATION TIMELINE
# ============================================================

def _extract_audio_path(
    voice_package: Any,
) -> Optional[Path]:

    if not isinstance(
        voice_package,
        dict,
    ):
        return None

    keys = [
        "combined_audio",
        "full_narration_path",
        "combined_path",
        "full_audio_path",
        "audio_path",
        "audio_file",
    ]

    for key in keys:

        value = voice_package.get(
            key
        )

        if value:

            path = Path(
                str(value)
            )

            if path.exists():
                return path

    for parent_key in (
        "audio",
        "full_narration",
    ):

        nested = voice_package.get(
            parent_key
        )

        if isinstance(
            nested,
            dict,
        ):

            for key in (
                "path",
                "file",
                "audio_path",
            ):

                value = nested.get(
                    key
                )

                if value:

                    path = Path(
                        str(value)
                    )

                    if path.exists():
                        return path

    fallback = (
        Path("outputs")
        / "voice"
        / "full_narration.wav"
    )

    if fallback.exists():
        return fallback

    return None


def _audio_duration(
    audio_path: Path,
) -> float:

    ffprobe = _find_ffprobe()

    if not ffprobe:
        return 0.0

    try:

        result = _run_command(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default="
                "noprint_wrappers=1:"
                "nokey=1",
                str(audio_path),
            ],
            timeout=30,
        )

        return max(
            0.0,
            float(
                result.stdout.strip()
            ),
        )

    except Exception:

        return 0.0


def _scene_durations(
    voice_package: Any,
    count: int = SCENE_COUNT,
) -> List[float]:

    if not isinstance(
        voice_package,
        dict,
    ):
        raise ValueError(
            "Voice package is missing."
        )

    values: List[float] = []

    scenes = voice_package.get(
        "scenes"
    )

    if isinstance(
        scenes,
        list,
    ):

        for scene in scenes[:count]:

            value = _dict_get(
                scene,
                "duration_seconds",
                "duration",
                "seconds",
            )

            try:
                number = float(
                    value or 0
                )

            except (
                TypeError,
                ValueError,
            ):
                number = 0.0

            values.append(
                number
            )

    audio_path = _extract_audio_path(
        voice_package
    )

    total = 0.0

    if audio_path:
        total = _audio_duration(
            audio_path
        )

    if (
        len(values) == count
        and all(
            x > 0
            for x in values
        )
    ):

        existing_total = sum(
            values
        )

        if (
            total > 0
            and existing_total > 0
        ):

            scale = (
                total
                / existing_total
            )

            return [
                x * scale
                for x in values
            ]

        return values

    if total <= 0:

        raise ValueError(
            "Could not determine the "
            "narration duration."
        )

    each = (
        total
        / count
    )

    return [
        each
        for _ in range(count)
    ]


# ============================================================
# VIDEO NORMALIZATION
# ============================================================

def _probe_video(
    path: Path,
) -> Tuple[int, int, float]:

    ffprobe = _find_ffprobe()

    if not ffprobe:

        return (
            0,
            0,
            0.0,
        )

    try:

        result = _run_command(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "stream=width,height",
                "-show_entries",
                "format=duration",
                "-of",
                "json",
                str(path),
            ],
            timeout=30,
        )

        data = json.loads(
            result.stdout
        )

        streams = data.get(
            "streams",
            [],
        )

        width = 0
        height = 0

        if streams:

            width = int(
                streams[0].get(
                    "width",
                    0,
                )
                or 0
            )

            height = int(
                streams[0].get(
                    "height",
                    0,
                )
                or 0
            )

        duration = float(
            data.get(
                "format",
                {},
            ).get(
                "duration",
                0,
            )
            or 0
        )

        return (
            width,
            height,
            duration,
        )

    except Exception:

        return (
            0,
            0,
            0.0,
        )


def _normalize_scene(
    input_path: Path,
    output_path: Path,
    duration: float,
    scene_index: int,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    fps: int = DEFAULT_FPS,
) -> Path:

    ffmpeg = _find_ffmpeg()

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    duration = max(
        0.5,
        float(duration),
    )

    # ------------------------------------------------------------
    # IMPORTANT:
    #
    # Do not use:
    #
    #   sin(on/214*PI)
    #
    # The previous FFmpeg command failed because FFmpeg's crop
    # expression parser did not accept that expression.
    #
    # This version uses frame number "n" and a numeric PI value.
    # ------------------------------------------------------------

    frames = max(
        fps,
        int(
            math.ceil(
                duration * fps
            )
        ),
    )

    ratio = (
        width
        / height
    )

    movement = (
        scene_index
        % 4
    )

    if movement == 0:

        crop_x = (
            f"'(iw-{width})/2 + "
            f"({width}*0.06)*"
            f"sin(3.141592653589793*n/{frames})'"
        )

        crop_y = (
            f"'(ih-{height})/2'"
        )

    elif movement == 1:

        crop_x = (
            f"'(iw-{width})/2 - "
            f"({width}*0.06)*"
            f"sin(3.141592653589793*n/{frames})'"
        )

        crop_y = (
            f"'(ih-{height})/2'"
        )

    elif movement == 2:

        crop_x = (
            f"'(iw-{width})/2'"
        )

        crop_y = (
            f"'(ih-{height})/2 + "
            f"({height}*0.04)*"
            f"sin(3.141592653589793*n/{frames})'"
        )

    else:

        crop_x = (
            f"'(iw-{width})/2'"
        )

        crop_y = (
            f"'(ih-{height})/2 - "
            f"({height}*0.04)*"
            f"sin(3.141592653589793*n/{frames})'"
        )

    filter_complex = (

        f"scale="
        f"w='if(gt(a,{ratio}),-1,{width})':"
        f"h='if(gt(a,{ratio}),{height},-1)',"

        f"scale="
        f"'max(iw,{width})':"
        f"'max(ih,{height})',"

        f"crop="
        f"{width}:{height}:"
        f"x={crop_x}:"
        f"y={crop_y},"

        "setsar=1,"
        f"fps={fps},"
        "format=yuv420p"
    )

    command = [
        ffmpeg,

        "-y",

        "-i",
        str(input_path),

        "-t",
        f"{duration:.3f}",

        "-vf",
        filter_complex,

        "-an",

        "-c:v",
        "libx264",

        "-preset",
        "medium",

        "-crf",
        "20",

        "-pix_fmt",
        "yuv420p",

        "-r",
        str(fps),

        "-movflags",
        "+faststart",

        str(output_path),
    ]

    _run_command(
        command,
        timeout=max(
            180,
            int(duration * 20),
        ),
    )

    if not output_path.exists():

        raise RuntimeError(
            "FFmpeg did not create "
            f"{output_path}"
        )

    if output_path.stat().st_size < 10000:

        raise RuntimeError(
            "Generated scene is too small: "
            f"{output_path}"
        )

    return output_path


# ============================================================
# CONCATENATION
# ============================================================

def _create_concat_file(
    scene_paths: Sequence[Path],
    concat_path: Path,
) -> Path:

    lines = []

    for path in scene_paths:

        resolved = (
            path.resolve()
        )

        value = str(
            resolved
        ).replace(
            "\\",
            "/",
        )

        value = value.replace(
            "'",
            "'\\''",
        )

        lines.append(
            f"file '{value}'"
        )

    concat_path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    return concat_path


def _concat_scenes(
    scene_paths: Sequence[Path],
    output_path: Path,
) -> Path:

    ffmpeg = _find_ffmpeg()

    concat_file = (
        output_path.parent
        / "concat_scenes.txt"
    )

    _create_concat_file(
        scene_paths,
        concat_file,
    )

    command = [
        ffmpeg,

        "-y",

        "-f",
        "concat",

        "-safe",
        "0",

        "-i",
        str(concat_file),

        "-c",
        "copy",

        str(output_path),
    ]

    _run_command(
        command,
        timeout=300,
    )

    if not output_path.exists():

        raise RuntimeError(
            "FFmpeg did not create "
            "the combined six-scene video."
        )

    return output_path


# ============================================================
# ADD NARRATION
# ============================================================

def _add_narration(
    video_path: Path,
    audio_path: Path,
    output_path: Path,
) -> Path:

    ffmpeg = _find_ffmpeg()

    command = [
        ffmpeg,

        "-y",

        "-i",
        str(video_path),

        "-i",
        str(audio_path),

        "-map",
        "0:v:0",

        "-map",
        "1:a:0",

        "-c:v",
        "copy",

        "-c:a",
        "aac",

        "-b:a",
        "192k",

        "-shortest",

        "-movflags",
        "+faststart",

        str(output_path),
    ]

    _run_command(
        command,
        timeout=300,
    )

    if not output_path.exists():

        raise RuntimeError(
            "Final video with narration "
            "was not created."
        )

    return output_path


# ============================================================
# BUILD VIDEO
# ============================================================

def build_video(
    voice_package: Dict[str, Any],
    visual_paths: Sequence[str | Path],
    output_path: str | Path | None = None,
    *,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
    fps: int = DEFAULT_FPS,
    transition: float = 0.0,
) -> Dict[str, Any]:

    del transition

    audio_path = _extract_audio_path(
        voice_package
    )

    if not audio_path:

        raise FileNotFoundError(
            "Combined narration audio was not found.\n"
            "Generate the Voice package first."
        )

    paths = [
        Path(p)
        for p in visual_paths
    ]

    if len(paths) != SCENE_COUNT:

        raise ValueError(
            "Video Creator requires exactly "
            f"{SCENE_COUNT} scene visuals; "
            f"received {len(paths)}."
        )

    for index, path in enumerate(
        paths,
        start=1,
    ):

        if not path.exists():

            raise FileNotFoundError(
                f"Scene {index} does not exist:\n"
                f"{path}"
            )

    durations = _scene_durations(
        voice_package,
        SCENE_COUNT,
    )

    output = Path(
        output_path
        or (
            DEFAULT_OUTPUT_DIR
            / "final_video.mp4"
        )
    )

    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    work_dir = (
        output.parent
        / "build"
    )

    work_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    # Remove old normalized files.
    for path in work_dir.glob(
        "normalized_scene_*.mp4"
    ):

        try:
            path.unlink()

        except OSError:
            pass

    normalized_paths = []

    # ------------------------------------------------------------
    # Normalize every scene separately.
    # ------------------------------------------------------------

    for index, (
        path,
        duration,
    ) in enumerate(
        zip(
            paths,
            durations,
        ),
        start=1,
    ):

        print(
            f"[Video Agent] "
            f"Preparing scene {index}/6 "
            f"({duration:.2f}s)"
        )

        normalized = (
            work_dir
            / f"normalized_scene_{index:02d}.mp4"
        )

        _normalize_scene(
            input_path=path,
            output_path=normalized,
            duration=duration,
            scene_index=index - 1,
            width=width,
            height=height,
            fps=fps,
        )

        normalized_paths.append(
            normalized
        )

    if len(normalized_paths) != 6:

        raise RuntimeError(
            "Exactly six normalized scenes "
            "were required."
        )

    # ------------------------------------------------------------
    # Combine six scenes.
    # ------------------------------------------------------------

    silent_video = (
        work_dir
        / "six_scene_video.mp4"
    )

    _concat_scenes(
        normalized_paths,
        silent_video,
    )

    # ------------------------------------------------------------
    # Add narration.
    # ------------------------------------------------------------

    _add_narration(
        silent_video,
        audio_path,
        output,
    )

    # ------------------------------------------------------------
    # Probe final duration.
    # ------------------------------------------------------------

    _, _, duration = _probe_video(
        output
    )

    package = {
        "path": str(
            output.resolve()
        ),

        "duration_seconds": round(
            duration,
            3,
        ),

        "scene_durations": [
            round(
                x,
                3,
            )
            for x in durations
        ],

        "scene_count": 6,

        "width": width,

        "height": height,

        "fps": fps,

        "visuals": [
            str(
                p.resolve()
            )
            for p in paths
        ],

        "scene_files": [
            {
                "scene": index,
                "path": str(p.resolve()),
                "download_name": f"scene_{index:02d}.mp4",
            }
            for index, p in enumerate(paths, start=1)
        ],

        "normalized_scenes": [
            str(
                p.resolve()
            )
            for p in normalized_paths
        ],

        "scene_manifest": str(
            (paths[0].parent / "scene_manifest.json").resolve()
        ) if (paths and (paths[0].parent / "scene_manifest.json").exists()) else "",

        "audio_path": str(
            audio_path.resolve()
        ),

        "visual_mode": (
            "pollinations_character_story"
            if any("character_images" in str(p).replace("\\", "/") for p in paths)
            else (
                "uploaded_images"
                if any("uploaded_images" in str(p).replace("\\", "/") for p in paths)
                else "pollinations_topic_specific"
            )
        ),
    }

    return package


# ============================================================
# COMPATIBILITY WRAPPER
# ============================================================

def build_video_package(
    voice_package: Dict[str, Any],
    visual_paths: Sequence[str | Path],
    output_path: str | Path | None = None,
    **kwargs: Any,
) -> Dict[str, Any]:

    return build_video(
        voice_package,
        visual_paths,
        output_path,
        **kwargs,
    )


# ============================================================
# FORMAT RESULT
# ============================================================

def format_video_package(
    package: Dict[str, Any],
) -> str:

    if not isinstance(
        package,
        dict,
    ):
        return "No video package generated."

    duration = float(
        package.get(
            "duration_seconds",
            0,
        )
        or 0
    )

    lines = [
        "Video created successfully.",
        "",
        f"Path: {package.get('path', '')}",
        f"Scenes: {package.get('scene_count', 6)}",
        (
            "Resolution: "
            f"{package.get('width', DEFAULT_WIDTH)}x"
            f"{package.get('height', DEFAULT_HEIGHT)}"
        ),
        f"FPS: {package.get('fps', DEFAULT_FPS)}",
        f"Duration: {duration:.2f}s",
        (
            "Generator: "
            + (
                (
                    "Pollinations Character Story + LTX/FFmpeg"
                    if package.get("visual_mode") == "pollinations_character_story"
                    else (
                        "User Uploaded Images + LTX/FFmpeg"
                        if package.get("visual_mode") == "uploaded_images"
                        else "Pollinations Flux + FFmpeg/LTX Topic-Specific Scenes"
                    )
                )
            )
        ),
        "",
        "Scene files:",
    ]

    scene_paths = package.get(
        "normalized_scenes"
    )

    if not isinstance(
        scene_paths,
        list,
    ):
        scene_paths = package.get(
            "visuals",
            [],
        )

    for index, path in enumerate(
        scene_paths,
        start=1,
    ):

        lines.append(
            f"Scene {index}: {path}"
        )

    manifest = package.get("scene_manifest")
    if manifest:
        lines.extend([
            "",
            f"Scene manifest: {manifest}",
        ])

    return "\n".join(
        lines
    )


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print(
        "=========================================="
    )

    print(
        "YouTube Creator Video Agent"
    )

    print(
        "=========================================="
    )

    print(
        "FFmpeg:",
        _find_ffmpeg(),
    )

    ffprobe = _find_ffprobe()

    print(
        "FFprobe:",
        ffprobe or "NOT FOUND",
    )

    print(
        "Pexels API key:",
        "SET"
        if _env_value(
            "PEXELS_API_KEY"
        )
        else "NOT SET",
    )

    print(
        "Output directory:",
        DEFAULT_OUTPUT_DIR.resolve(),
    )

    print(
        "Scene count:",
        SCENE_COUNT,
    )

    print(
        "Resolution:",
        f"{DEFAULT_WIDTH}x{DEFAULT_HEIGHT}",
    )

    print(
        "FPS:",
        DEFAULT_FPS,
    )

    print(
        "Pollinations image model:",
        _env_value("POLLINATIONS_IMAGE_MODEL", POLLINATIONS_IMAGE_MODEL),
    )
    print(
        "Pollinations API key:",
        "SET" if _env_value("POLLINATIONS_API_KEY") else "NOT SET",
    )
    print(
        "Video mode:",
        _env_value("CHARACTER_VIDEO_MODE", CHARACTER_VIDEO_MODE),
    )
    print(
        "LTX API key:",
        "SET" if _env_value("LTX_API_KEY") else "NOT SET (FFmpeg fallback)",
    )

    print()
    print(
        "Video Agent is ready."
    )


# ============================================================
# EXPORTS
# ============================================================

__all__ = [
    "DEFAULT_OUTPUT_DIR",
    "DEFAULT_WIDTH",
    "DEFAULT_HEIGHT",
    "DEFAULT_FPS",
    "build_video",
    "build_video_package",
    "format_video_package",
    "get_scene_prompts",
    "generate_character_scene_assets",
    "generate_uploaded_scene_assets",
    "is_character_story",
]