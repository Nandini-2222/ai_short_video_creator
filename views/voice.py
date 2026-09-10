"""
Voice Creator View
------------------
Generates narration from the CURRENT production script.

Important:
- The current topic is treated as the source-of-truth for this page.
- Old scripts from previous projects are rejected when they do not match
  the current topic.
- Voice output is isolated per script so old WAV files cannot leak into
  a new project.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional
import hashlib
import re
import shutil

import streamlit as st

from agents.voice_agent import (
    extract_scene_narrations,
    generate_voice_package,
    list_voices,
)

try:
    from database.session import get_script
except Exception:
    get_script = None


BASE_OUTPUT_DIR = Path("outputs") / "voice"


# ============================================================
# BASIC HELPERS
# ============================================================

def _clean(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _normalize_text(value: Any) -> str:
    """
    Normalize text for topic/script comparisons.
    """
    text = _clean(value).lower()

    text = re.sub(r"[*_`#>\[\](){}:;,.!?\"']", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def _first_session_value(*keys: str) -> Any:
    """
    Return the first non-empty session-state value.
    """
    for key in keys:
        try:
            value = st.session_state.get(key)
        except Exception:
            value = None

        if value not in (None, "", [], {}):
            return value

    return None


# ============================================================
# TOPIC EXTRACTION
# ============================================================

def _topic_from_value(value: Any) -> str:
    """
    Extract a topic from strings/dictionaries/lists.
    """

    if value is None:
        return ""

    if isinstance(value, str):
        return _clean(value)

    if isinstance(value, dict):
        preferred_keys = (
            "topic",
            "video_topic",
            "title",
            "name",
            "story_title",
            "subject",
            "main_topic",
        )

        for key in preferred_keys:
            if key in value:
                candidate = _clean(value.get(key))
                if candidate:
                    return candidate

        # Search one level deeper.
        for child in value.values():
            if isinstance(child, (dict, list, tuple)):
                candidate = _topic_from_value(child)
                if candidate:
                    return candidate

    if isinstance(value, (list, tuple)):
        for item in value:
            candidate = _topic_from_value(item)
            if candidate:
                return candidate

    return ""


def _topic_from_script(script: Any) -> str:
    """
    Extract a topic/title from the production script.
    """

    if not script:
        return ""

    # Structured script
    if isinstance(script, dict):

        for key in (
            "topic",
            "video_topic",
            "title",
            "story_title",
            "name",
        ):
            value = script.get(key)

            if value:
                candidate = _clean(value)

                if candidate:
                    return candidate

        # Nested payloads
        for key in (
            "script",
            "content",
            "output",
            "text",
            "generated_script",
        ):
            nested = script.get(key)

            if nested:
                candidate = _topic_from_script(nested)

                if candidate:
                    return candidate

        return ""

    text = _clean(script)

    if not text:
        return ""

    patterns = (
        # Markdown
        r"(?im)^\s*#{1,6}\s*Topic\s*$\n\s*(.+?)\s*$",

        # **Video Topic:** ...
        r"(?im)^\s*\*\*Video Topic:\*\*\s*(.+?)\s*$",

        # Video Topic: ...
        r"(?im)^\s*Video Topic\s*:\s*(.+?)\s*$",

        # Topic: ...
        r"(?im)^\s*Topic\s*:\s*(.+?)\s*$",

        # Story Title: ...
        r"(?im)^\s*Story Title\s*:\s*(.+?)\s*$",

        # Title: ...
        r"(?im)^\s*Title\s*:\s*(.+?)\s*$",
    )

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:
            value = _clean(match.group(1))

            value = value.strip("#* ")

            if value:
                return value

    return ""


# ============================================================
# CURRENT TOPIC
# ============================================================

def _get_current_topic() -> str:
    """
    Determine the topic of the CURRENT project.

    Priority:
        topic
        video_topic
        selected_trending_topic
        research_topic
        story_plan
        seo
    """

    topic_value = _first_session_value(
        "topic",
        "video_topic",
        "selected_trending_topic",
        "research_topic",
    )

    candidate = _topic_from_value(topic_value)

    if candidate:
        return candidate

    story_plan = st.session_state.get("story_plan")

    candidate = _topic_from_script(story_plan)

    if candidate:
        return candidate

    seo = st.session_state.get("seo")

    if isinstance(seo, dict):

        for key in (
            "best title",
            "title",
            "video title",
            "topic",
        ):

            value = _clean(seo.get(key))

            if value:
                return value

    elif seo:

        candidate = _topic_from_script(seo)

        if candidate:
            return candidate

    return "Untitled Video"


# ============================================================
# SCRIPT VALIDATION
# ============================================================

def _script_mentions_topic(script: Any, topic: str) -> bool:
    """
    Check whether a script appears to belong to the current topic.

    This intentionally does NOT require an exact title match because
    generated scripts may paraphrase the topic.

    It looks for meaningful topic words.
    """

    if not script or not topic:
        return False

    script_text = _normalize_text(script)
    topic_text = _normalize_text(topic)

    if not script_text or not topic_text:
        return False

    # Exact topic phrase is strongest evidence.
    if topic_text in script_text:
        return True

    topic_words = [
        word
        for word in topic_text.split()
        if len(word) >= 4
        and word not in {
            "story",
            "video",
            "girl",
            "boy",
            "young",
            "first",
            "every",
            "from",
            "with",
            "that",
            "this",
            "into",
        }
    ]

    if not topic_words:
        return True

    matches = sum(
        1
        for word in topic_words
        if word in script_text
    )

    # At least half of the meaningful topic words should occur.
    required = max(1, len(topic_words) // 2)

    return matches >= required


# ============================================================
# SCRIPT SOURCES
# ============================================================

def _collect_script_candidates() -> list[tuple[str, Any]]:
    """
    Collect every possible script source in priority order.

    IMPORTANT:
    generated_script is checked before the generic database/session
    script because the generic `script` key is commonly left over from
    an older generation.
    """

    candidates: list[tuple[str, Any]] = []

    keys = (
        "generated_script",
        "current_script",
        "production_script",
        "final_script",
        "script_content",
        "script_output",
        "script",
    )

    for key in keys:

        try:
            value = st.session_state.get(key)
        except Exception:
            value = None

        if value not in (None, "", [], {}):

            candidates.append(
                (f"session:{key}", value)
            )

    # Story plan may contain the actual production/script content in
    # some versions of the application.
    story_plan = st.session_state.get("story_plan")

    if story_plan not in (None, "", [], {}):

        candidates.append(
            ("session:story_plan", story_plan)
        )

    # Database/session fallback.
    if get_script is not None:

        try:

            saved = get_script()

            if saved not in (None, "", [], {}):

                candidates.append(
                    ("database:get_script", saved)
                )

        except Exception as exc:

            print(
                f"[VOICE VIEW] Could not read saved script: {exc}"
            )

    return candidates


def _get_script() -> Any:
    """
    Get the script belonging to the CURRENT topic.

    This is the key fix for the old-story problem.
    """

    current_topic = _get_current_topic()

    candidates = _collect_script_candidates()

    if not candidates:
        return None

    # --------------------------------------------------------
    # First: choose a script that matches the current topic.
    # --------------------------------------------------------

    for source, script in candidates:

        if _script_mentions_topic(
            script,
            current_topic,
        ):

            print(
                f"[VOICE VIEW] Using current script from {source}"
            )

            return script

    # --------------------------------------------------------
    # If only one script exists, allow it.
    #
    # This is useful for topics whose generated script does not
    # repeat the exact topic wording.
    # --------------------------------------------------------

    if len(candidates) == 1:

        source, script = candidates[0]

        print(
            f"[VOICE VIEW] Using only available script from {source}"
        )

        return script

    # --------------------------------------------------------
    # Do NOT silently use an old script.
    # --------------------------------------------------------

    print(
        "[VOICE VIEW] No script matched the current topic. "
        "Old script rejected."
    )

    return None


# ============================================================
# SCRIPT SIGNATURE
# ============================================================

def _script_signature(script: Any, topic: str) -> str:
    """
    Create a stable ID for the current topic + script.

    This prevents scene_01.wav from a previous topic being reused.
    """

    raw = (
        _normalize_text(topic)
        + "\n---SCRIPT---\n"
        + _normalize_text(script)
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:16]


def _output_dir_for_script(
    script: Any,
    topic: str,
) -> Path:

    signature = _script_signature(
        script,
        topic,
    )

    return BASE_OUTPUT_DIR / signature


# ============================================================
# OLD VOICE STATE PROTECTION
# ============================================================

def _invalidate_old_voice_if_script_changed(
    script: Any,
    topic: str,
) -> None:

    signature = _script_signature(
        script,
        topic,
    )

    previous_signature = st.session_state.get(
        "_voice_script_signature"
    )

    if previous_signature == signature:
        return

    # New script/project detected.
    print(
        "[VOICE VIEW] New script detected. "
        "Invalidating previous voice package."
    )

    st.session_state["_voice_script_signature"] = signature

    st.session_state.pop(
        "voice",
        None,
    )

    st.session_state.pop(
        "voice_package",
        None,
    )


# ============================================================
# TOPIC DISPLAY
# ============================================================

def _get_topic(script: Any = None) -> str:

    current_topic = _get_current_topic()

    if current_topic != "Untitled Video":
        return current_topic

    script_topic = _topic_from_script(script)

    if script_topic:
        return script_topic

    return "Untitled Video"


# ============================================================
# FORMAT
# ============================================================

def _format_seconds(seconds: float) -> str:

    seconds = max(
        0.0,
        float(seconds),
    )

    minutes = int(
        seconds // 60
    )

    remaining = int(
        round(seconds % 60)
    )

    if remaining == 60:
        minutes += 1
        remaining = 0

    return f"{minutes}:{remaining:02d}"


# ============================================================
# AUDIO PLAYER
# ============================================================

def _audio_player(path: str) -> None:

    audio_path = Path(path)

    if not audio_path.exists():

        st.warning(
            f"Audio file not found: {audio_path}"
        )

        return

    try:

        st.audio(
            str(audio_path),
            format="audio/wav",
        )

    except Exception as exc:

        st.warning(
            f"Could not load audio preview: {exc}"
        )


# ============================================================
# VOICE SELECTOR
# ============================================================

def _render_voice_selector() -> Optional[str]:

    try:

        voices = list_voices()

    except Exception as exc:

        st.error(
            f"Could not read Windows TTS voices: {exc}"
        )

        return None

    if not voices:

        st.error(
            "No Windows text-to-speech voices were found."
        )

        return None

    selected_index = st.selectbox(
        "Voice",
        range(len(voices)),
        format_func=lambda index: voices[index]["name"],
        help=(
            "These are the voices installed on "
            "your Windows system."
        ),
    )

    selected = voices[selected_index]

    with st.expander("Voice details"):

        st.caption(
            f"{selected['name']} | {selected['id']}"
        )

    return selected["id"]


# ============================================================
# MAIN VIEW
# ============================================================

def render_voice() -> None:

    st.title(
        "🎙️ Voice Creator"
    )

    st.caption(
        "Generate local narration audio from your current production script."
    )

    # --------------------------------------------------------
    # CURRENT SCRIPT
    # --------------------------------------------------------

    script = _get_script()

    # --------------------------------------------------------
    # CURRENT TOPIC
    # --------------------------------------------------------

    topic = _get_topic(script)

    st.markdown(
        f"**Video Topic:** {topic}"
    )

    # --------------------------------------------------------
    # No valid current script
    # --------------------------------------------------------

    if not script:

        st.warning(
            "No production script matching the current topic "
            "is available yet. Please complete the Script Generator "
            "for this topic first."
        )

        st.info(
            "If you changed the topic, regenerate the script before "
            "opening Voice Creator."
        )

        return

    # --------------------------------------------------------
    # IMPORTANT:
    # Invalidate old voice state when topic/script changes.
    # --------------------------------------------------------

    _invalidate_old_voice_if_script_changed(
        script,
        topic,
    )

    # --------------------------------------------------------
    # Extract current scene narration.
    # --------------------------------------------------------

    scenes = extract_scene_narrations(
        script
    )

    if not scenes:

        st.error(
            "The CURRENT production script does not contain readable "
            "scene narration."
        )

        st.info(
            "Expected six scenes containing Scene + Narration sections."
        )

        return

    # --------------------------------------------------------
    # Current script confirmation.
    # --------------------------------------------------------

    st.success(
        f"Found {len(scenes)} scene narrations from the CURRENT script."
    )

    total_words = sum(
        int(
            scene.get(
                "word_count",
                0,
            )
        )
        for scene in scenes
    )

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Scenes",
            len(scenes),
        )

    with col2:

        st.metric(
            "Narration Words",
            total_words,
        )

    # --------------------------------------------------------
    # Scene narration
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "Scene Narration"
    )

    for scene in scenes:

        number = scene.get(
            "scene_number",
            0,
        )

        narration = _clean(
            scene.get(
                "narration",
                "",
            )
        )

        words = int(
            scene.get(
                "word_count",
                0,
            )
        )

        with st.expander(
            f"Scene {number} — {words} words",
            expanded=False,
        ):

            st.write(
                narration
            )

    # --------------------------------------------------------
    # Voice settings
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "Voice Settings"
    )

    voice_id = _render_voice_selector()

    rate = st.slider(
        "Speech Rate",
        min_value=120,
        max_value=210,
        value=165,
        step=5,
        help=(
            "Higher values speak faster. "
            "165 is a natural starting point."
        ),
    )

    volume = st.slider(
        "Volume",
        min_value=0.5,
        max_value=1.0,
        value=1.0,
        step=0.05,
    )

    # --------------------------------------------------------
    # Generate
    # --------------------------------------------------------

    if st.button(
        "🎙️ Generate Voice",
        type="primary",
        use_container_width=True,
        disabled=voice_id is None,
    ):

        # Every topic/script gets its own directory.
        output_dir = _output_dir_for_script(
            script,
            topic,
        )

        # Ensure it exists.
        output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        # ----------------------------------------------------
        # Remove old files inside THIS script directory.
        # This makes regeneration clean.
        # ----------------------------------------------------

        for old_file in output_dir.glob(
            "*.wav"
        ):

            try:
                old_file.unlink()
            except OSError:
                pass

        with st.spinner(
            "Generating scene narration audio... "
            "This may take a little while."
        ):

            try:

                package = generate_voice_package(
                    script,
                    output_dir=output_dir,
                    rate=rate,
                    volume=volume,
                    voice_id=voice_id,
                )

                # Add project metadata.
                package["_topic"] = topic

                package["_script_signature"] = (
                    _script_signature(
                        script,
                        topic,
                    )
                )

                # Store BOTH keys because Video Creator may read either.
                st.session_state["voice"] = package

                st.session_state[
                    "voice_package"
                ] = package

                st.session_state[
                    "_voice_script_signature"
                ] = package[
                    "_script_signature"
                ]

                st.success(
                    "Voice generation completed for the CURRENT script."
                )

            except Exception as exc:

                st.error(
                    f"Voice generation failed: {exc}"
                )

    # --------------------------------------------------------
    # Generated package
    # --------------------------------------------------------

    package = st.session_state.get(
        "voice_package"
    )

    if not isinstance(
        package,
        dict,
    ):

        package = st.session_state.get(
            "voice"
        )

    if not isinstance(
        package,
        dict,
    ):

        return

    # --------------------------------------------------------
    # Safety check:
    # Do not display an old package.
    # --------------------------------------------------------

    package_signature = package.get(
        "_script_signature"
    )

    current_signature = _script_signature(
        script,
        topic,
    )

    if (
        package_signature
        and package_signature != current_signature
    ):

        st.warning(
            "A voice package from another script was detected "
            "and will not be displayed."
        )

        return

    # --------------------------------------------------------
    # Generated voice
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "Generated Voice"
    )

    total_duration = float(
        package.get(
            "total_duration_seconds",
            0.0,
        )
    )

    generated_words = int(
        package.get(
            "total_words",
            0,
        )
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Scenes",
            package.get(
                "scene_count",
                0,
            ),
        )

    with col2:

        st.metric(
            "Words",
            generated_words,
        )

    with col3:

        st.metric(
            "Audio Duration",
            _format_seconds(
                total_duration
            ),
        )

    st.caption(
        "The duration shown here is the actual generated audio duration, "
        "not the nominal video duration."
    )

    # --------------------------------------------------------
    # Full narration
    # --------------------------------------------------------

    combined_audio = package.get(
        "combined_audio"
    )

    if combined_audio:

        st.subheader(
            "Full Narration"
        )

        _audio_player(
            combined_audio
        )

        combined_path = Path(
            combined_audio
        )

        if combined_path.exists():

            st.download_button(
                "⬇️ Download Full Narration",
                data=combined_path.read_bytes(),
                file_name="full_narration.wav",
                mime="audio/wav",
                use_container_width=True,
            )

    # --------------------------------------------------------
    # Scene audio
    # --------------------------------------------------------

    st.subheader(
        "Scene Audio"
    )

    for scene in package.get(
        "scenes",
        [],
    ):

        number = scene.get(
            "scene_number"
        )

        duration = float(
            scene.get(
                "duration_seconds",
                0.0,
            )
        )

        words = int(
            scene.get(
                "word_count",
                0,
            )
        )

        path = scene.get(
            "path",
            "",
        )

        st.markdown(
            f"**Scene {number}** — "
            f"{words} words — "
            f"{_format_seconds(duration)}"
        )

        _audio_player(
            path
        )

        audio_path = Path(
            path
        )

        if audio_path.exists():

            st.download_button(
                f"⬇️ Download Scene {number}",
                data=audio_path.read_bytes(),
                file_name=(
                    f"scene_{int(number):02d}.wav"
                ),
                mime="audio/wav",
                key=(
                    f"download_voice_scene_"
                    f"{package.get('_script_signature', 'current')}_"
                    f"{number}"
                ),
            )


# ============================================================
# COMPATIBILITY ENTRY POINTS
# ============================================================

def show() -> None:
    render_voice()


def voice_page() -> None:
    render_voice()


__all__ = [
    "render_voice",
    "show",
    "voice_page",
]