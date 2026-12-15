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
    from stem_engine.educational_workflow import educational_mode
    if educational_mode(st.session_state):
        return render_staged_educational_voice()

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


def render_staged_educational_voice():
    from stem_engine.educational_workflow import get_workflow, educational_script_text, save_educational_voice
    from stem_engine.adaptive_pipeline import prepare_adaptive_voice
    st.title("Educational Voice Creator")
    workflow = get_workflow(st.session_state)
    if not educational_script_text(st.session_state):
        st.warning("Complete the educational Script Generator first.")
        return
    context = workflow["script"]["adaptive_context"]
    st.write(workflow["topic"])
    st.caption(f"Target: {workflow['settings']['target_duration']} seconds; tolerance: 5%")
    voices = list_voices()

    if not voices:
        st.error("No installed narration voices found.")
        return

    voices = sorted(
        voices,
        key=lambda v: (
            "david" not in v["name"].lower(),
            v["name"]
        )
    )

    from stem_engine.voice_approval_guard import (
        selection_key, request_selection, approval_error
    )

    voice_options = {v["id"]: v["name"] for v in voices}

    current_run = str(context["run_directory"])

    if st.session_state.get("edu_voice_widget_run") != current_run:
        saved = (workflow.get("voice") or {}).get(
            "requested_voice_selection"
        )

        if saved and str(saved[0]) == current_run:
            if saved[1] in voice_options:
                st.session_state["staged_edu_voice_id"] = saved[1]

            if int(saved[2]) in range(160, 211, 5):
                st.session_state["staged_edu_natural_rate"] = int(saved[2])

        st.session_state["edu_voice_widget_run"] = current_run

    voice_id = st.selectbox(
        "Narration Voice",
        options=list(voice_options),
        format_func=lambda value: voice_options[value],
        key="staged_edu_voice_id"
    )

    rate = st.slider(
        "Narration Speed",
        160, 210, 165, 5,
        key="staged_edu_natural_rate"
    )

    st.caption(
        "Your selected narrator is preserved throughout "
        "the video. Duration optimization avoids slow narration."
    )
    # PHASE8F4B_VOICE_PREVIEW
    import hashlib
    import subprocess
    import sys

    preview_key = hashlib.sha256(
        f"{voice_id}|{rate}".encode()
    ).hexdigest()[:16]

    preview_dir = Path.home() / "stem_runs" / "ui_voice_previews"
    preview_dir.mkdir(parents=True, exist_ok=True)

    preview_path = preview_dir / f"{preview_key}.wav"

    if not preview_path.is_file():
        preview_code = """
import sys
import pyttsx3

engine = pyttsx3.init()
engine.setProperty("voice", sys.argv[1])
engine.setProperty("rate", int(sys.argv[2]))
engine.setProperty("volume", 1.0)
engine.save_to_file(
    "Welcome! Let us explore an interesting concept "
    "through a simple visual explanation.",
    sys.argv[3]
)
engine.runAndWait()
"""
        try:
            with st.spinner("Loading voice preview..."):
                subprocess.run(
                    [
                        sys.executable, "-c", preview_code,
                        voice_id, str(rate), str(preview_path)
                    ],
                    capture_output=True,
                    check=True,
                    timeout=30
                )

        except Exception as exc:
            preview_path.unlink(missing_ok=True)
            st.warning(f"Voice preview unavailable: {exc}")

    if preview_path.is_file():
        st.caption("Preview of your selected narrator")
        st.audio(preview_path.read_bytes(), format="audio/wav")

    selection = selection_key(
        context["run_directory"], voice_id, rate
    )

    request_selection(st.session_state, selection)

    if st.button("Prepare Educational Voice", type="primary", key="staged_edu_voice"):
        st.session_state["edu_approved_voice_selection"] = None
        try:
            with st.spinner("Preparing and validating synchronized narration..."):
                import json

                original_path = (
                    Path(context["run_directory"]) /
                    "04_stage_context.json"
                )

                original_context = context

                if original_path.is_file():
                    candidate = json.loads(
                        original_path.read_text(encoding="utf-8")
                    )

                    if (
                        candidate.get("status") == "content_prepared"
                        and candidate.get("topic") == context.get("topic")
                        and candidate.get("run_directory") == context.get("run_directory")
                    ):
                        original_context = candidate

                approved = prepare_adaptive_voice(
                    original_context,
                    voice_rate=rate,
                    voice_id=voice_id
                )

            approved["requested_voice_selection"] = list(selection)
            save_educational_voice(st.session_state, approved)
            st.session_state["edu_approved_voice_selection"] = selection
            st.success("Voice approved. Continue to Video Creator.")
        except Exception as exc:
            st.error(str(exc))
            report = Path(context["run_directory"]) / "05_duration_report.json"
            if report.is_file():
                import json
                with st.expander("Duration diagnostics"):
                    st.json(json.loads(report.read_text(encoding="utf-8")))
            st.info("Your script is preserved. You can retry voice preparation; rendering requires approved audio.")
    voice = get_workflow(st.session_state).get("voice")

    if voice and approval_error(st.session_state, voice):
        st.info(
            "Prepare narration for the current voice and speed. "
            "Previously generated audio is not shown here."
        )
        return

    if voice:
        package = voice["voice_ready"]
        audio = Path(package["combined_audio"])
        if audio.is_file():
            st.audio(str(audio))
            st.download_button("Download narration", audio.read_bytes(), "educational_narration.wav")
        else:
            st.warning("Saved audio file is missing. Prepare voice again.")
        st.subheader("Individual scene narrations")
        for scene in package["scenes"]:
            number = scene["scene_number"]
            title = scene.get("scene_title", scene.get("title", ""))
            with st.expander(f"Scene {number} - {title} ({scene.get('duration_seconds', 0):.2f}s)"):
                st.write(scene["narration"])
                path = Path(scene["audio_path"])
                if path.is_file():
                    st.audio(str(path))
                    st.download_button("Download scene audio", path.read_bytes(), f"scene_{number:02d}.wav", key=f"edu_audio_{number}")
                else:
                    st.warning("Scene audio file missing.")
        with st.expander("Duration validation details"):
            st.json(voice["duration_report"], expanded=False)
