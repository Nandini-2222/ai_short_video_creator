"""Video Creator page.

Automatically generates six scene assets for every Story Planner project
and assembles them against the real Voice Agent narration timeline.

Pipeline:
    Story Planner
        -> six scene directions
        -> automatic scene generation
        -> six moving scene assets
        -> real narration timeline
        -> final 9:16 YouTube Short

No manual scene upload is required.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, List

import streamlit as st

from agents.video_agent import (
    DEFAULT_FPS,
    DEFAULT_HEIGHT,
    DEFAULT_OUTPUT_DIR,
    DEFAULT_WIDTH,
    build_video_package,
    format_video_package,
    generate_character_scene_assets,
    generate_uploaded_scene_assets,
    get_scene_prompts,
)


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

ASSET_DIR = DEFAULT_OUTPUT_DIR / "assets"
SCENE_DIR = DEFAULT_OUTPUT_DIR / "generated_scenes"
UPLOAD_INPUT_DIR = DEFAULT_OUTPUT_DIR / "uploaded_scene_inputs"
UPLOAD_SCENE_DIR = DEFAULT_OUTPUT_DIR / "uploaded_scenes"

ASSET_DIR.mkdir(parents=True, exist_ok=True)
SCENE_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_INPUT_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_SCENE_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _clean(value: Any) -> str:
    """Convert a value to a clean string."""
    if value is None:
        return ""
    return " ".join(str(value).split()).strip()


def _dict_get(item: Any, *keys: str) -> Any:
    """Get the first matching dictionary key, case-insensitive."""
    if not isinstance(item, dict):
        return None

    lowered = {
        str(key).lower(): value
        for key, value in item.items()
    }

    for key in keys:
        value = lowered.get(key.lower())
        if value not in (None, ""):
            return value

    return None


def _topic_from_session() -> str:
    """Find the current topic from Streamlit session state."""
    for key in (
        "topic",
        "research_topic",
        "selected_trending_topic",
        "video_topic",
    ):
        value = _clean(st.session_state.get(key, ""))
        if value:
            return value

    seo = st.session_state.get("seo")

    if isinstance(seo, dict):
        for key in (
            "best title",
            "title",
            "video title",
            "topic",
        ):
            value = _clean(_dict_get(seo, key))
            if value:
                return value

    return "Untitled Video"


def _get_story_plan() -> Any:
    """Get the Story Planner production blueprint."""
    for key in (
        "story_plan",
        "production_blueprint",
        "blueprint",
    ):
        value = st.session_state.get(key)

        if value:
            return value

    return None


def _get_voice_package() -> Any:
    """Get the generated Voice Agent package."""
    return (
        st.session_state.get("voice_package")
        or st.session_state.get("voice")
    )


def _scene_titles(plan: Any) -> List[str]:
    """Return exactly six scene titles."""
    if not isinstance(plan, dict):
        return [f"Scene {i}" for i in range(1, 7)]

    scenes = plan.get("scenes")

    if not isinstance(scenes, (list, tuple)):
        return [f"Scene {i}" for i in range(1, 7)]

    titles: List[str] = []

    for i in range(6):
        scene = scenes[i] if i < len(scenes) else {}

        title = _clean(
            _dict_get(
                scene,
                "scene_title",
                "title",
                "name",
                "purpose",
            )
        )

        if title:
            titles.append(title[:100])
        else:
            titles.append(f"Scene {i + 1}")

    return titles


def _duration_text(seconds: float) -> str:
    """Format seconds as M:SS."""
    seconds = max(0.0, float(seconds))

    minutes = int(seconds // 60)
    remaining = int(round(seconds % 60))

    if remaining >= 60:
        minutes += 1
        remaining = 0

    return f"{minutes}:{remaining:02d}"


def _build(
    voice_package: Any,
    paths: List[Path],
    width: int,
    height: int,
    fps: int,
) -> dict:
    """Build the final video from generated scene assets."""
    output = DEFAULT_OUTPUT_DIR / "final_video.mp4"

    package = build_video_package(
        voice_package,
        paths,
        output,
        width=width,
        height=height,
        fps=fps,
    )

    st.session_state["video"] = package
    st.session_state["video_package"] = package

    return package


def _validate_scene_paths(paths: Any) -> List[Path]:
    """Make sure generation really produced six scene files."""
    if not paths:
        raise RuntimeError(
            "Scene generation returned no scene assets."
        )

    result = [Path(path) for path in paths]

    missing = [
        str(path)
        for path in result
        if not path.exists()
    ]

    if missing:
        raise RuntimeError(
            "Some generated scene assets were not found:\n"
            + "\n".join(missing)
        )

    if len(result) != 6:
        raise RuntimeError(
            f"Expected exactly 6 generated scenes, "
            f"but received {len(result)}."
        )

    return result



def _save_uploaded_scene_images(uploaded_files: List[Any]) -> List[Path]:
    """Save exactly six Streamlit uploaded images to stable local paths."""
    if len(uploaded_files) != 6 or any(item is None for item in uploaded_files):
        raise RuntimeError("Please upload exactly 6 scene images.")

    allowed = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

    for old in UPLOAD_INPUT_DIR.glob("scene_upload_*"):
        try:
            old.unlink()
        except OSError:
            pass

    saved: List[Path] = []

    for index, uploaded in enumerate(uploaded_files, start=1):
        suffix = Path(uploaded.name or "").suffix.lower()

        if suffix not in allowed:
            raise RuntimeError(
                f"Scene {index} has unsupported image type. "
                "Use JPG, JPEG, PNG, WEBP, or BMP."
            )

        data = uploaded.getvalue()
        if not data:
            raise RuntimeError(f"Scene {index} upload is empty.")

        path = UPLOAD_INPUT_DIR / f"scene_upload_{index:02d}{suffix}"
        path.write_bytes(data)
        saved.append(path)

    return saved


# ---------------------------------------------------------------------------
# Main page
# ---------------------------------------------------------------------------

def render_video_creator() -> None:
    """Render the Video Creator page."""

    st.title("🎬 Video Creator")

    st.caption(
        "Create a 9:16 YouTube Short using six topic-specific automatic scenes "
        "or six uploaded images, with motion and the real narration timeline."
    )

    
    from stem_engine.educational_workflow import educational_mode
    if educational_mode(st.session_state):
        from views.educational_video import render_educational_video
        return render_educational_video()

    generation_mode = st.radio(
        "Video Generation Mode",
        [
            "Original AI Video Creator",
            "Dynamic Educational Animation",
        ],
        index=0,
        horizontal=True,
        key="main_video_generation_mode",
    )

    if generation_mode == "Dynamic Educational Animation":

        from views.educational_video import (
            render_educational_video,
        )

        render_educational_video(
            default_topic=_topic_from_session()
        )

        return

    topic = _topic_from_session()
    story_plan = _get_story_plan()
    voice_package = _get_voice_package()


    # -----------------------------------------------------------------------
    # Status
    # -----------------------------------------------------------------------

    c1, c2, c3 = st.columns(3)

    with c1:
        st.success(f"Topic: {topic}")

    with c2:
        if voice_package:
            st.success("Voice package loaded")
        else:
            st.warning("Voice package not generated")

    with c3:
        if story_plan:
            st.success("Story Planner loaded")
        else:
            st.warning("Story Planner not loaded")

    # -----------------------------------------------------------------------
    # Required inputs
    # -----------------------------------------------------------------------

    if not voice_package:
        st.info(
            "Generate the Voice package first. "
            "Video timing comes from the actual narration."
        )
        return

    if not story_plan:
        st.info(
            "Load the Story Planner production blueprint first."
        )
        return

    # -----------------------------------------------------------------------
    # Scene information
    # -----------------------------------------------------------------------

    titles = _scene_titles(story_plan)

    try:
        prompts = get_scene_prompts(story_plan)
    except Exception:
        prompts = [""] * 6

    if not isinstance(prompts, list):
        prompts = list(prompts) if prompts else []

    prompts = [
        _clean(prompts[i]) if i < len(prompts) else ""
        for i in range(6)
    ]

    # -----------------------------------------------------------------------
    # Scene Visuals
    # -----------------------------------------------------------------------

    st.markdown("### 🖼️ Scene Visuals")

    scene_mode = st.radio(
        "Scene input mode",
        [
            "Generate Scenes Automatically",
            "Upload My Own Scene Images",
        ],
        index=0,
        horizontal=True,
        key="video_scene_input_mode",
    )

    if scene_mode == "Generate Scenes Automatically":
        st.success(
            "Automatic mode — Story Planner creates six scene directions, "
            "Pollinations Flux creates a different topic-specific image for "
            "each scene, and FFmpeg adds visible motion."
        )

        st.caption(
            "Pexels and AI Horde are not used for the six automatic subject visuals."
        )

    else:
        st.info(
            "Upload exactly six images. Automatic image generation will be skipped. "
            "FFmpeg motion will still be applied to every uploaded image."
        )

    with st.expander("Preview 6 scene directions", expanded=False):
        for i in range(6):
            st.write(f"**Scene {i + 1} — {titles[i]}**")

            if prompts[i]:
                st.caption(prompts[i])
            else:
                st.caption(
                    "No separate visual direction was returned. "
                    "The Video Agent will use the scene narration and topic."
                )

    uploaded_images: List[Any] = [None] * 6

    if scene_mode == "Upload My Own Scene Images":
        st.markdown("#### Upload 6 Scene Images")

        cols = st.columns(2)

        for i in range(6):
            with cols[i % 2]:
                uploaded_images[i] = st.file_uploader(
                    f"Scene {i + 1} — {titles[i]}",
                    type=["jpg", "jpeg", "png", "webp", "bmp"],
                    accept_multiple_files=False,
                    key=f"video_scene_upload_{i + 1}",
                )

        uploaded_count = sum(
            1 for item in uploaded_images if item is not None
        )

        if uploaded_count == 6:
            st.success("6/6 scene images uploaded.")
        else:
            st.warning(
                f"{uploaded_count}/6 scene images uploaded. "
                "All six are required before building."
            )

    # -----------------------------------------------------------------------
    # Video Settings
    # -----------------------------------------------------------------------

    st.markdown("### ⚙️ Video Settings")

    a, b = st.columns(2)

    with a:

        resolution = st.selectbox(
            "Resolution",
            [
                "1080×1920 — YouTube Shorts",
                "720×1280 — Shorts draft",
            ],
            index=0,
            key="video_resolution",
        )

    with b:

        fps = st.selectbox(
            "Frame rate",
            [30, 24],
            index=0,
            key="video_fps",
        )

    if resolution.startswith("1080"):
        width, height = 1080, 1920
    else:
        width, height = 720, 1280

    # -----------------------------------------------------------------------
    # Generation settings
    # -----------------------------------------------------------------------

    st.markdown("### 🎞️ Generation")

    st.info(
        "The creator will generate exactly 6 separate scenes, "
        "then combine them with the real narration timeline."
    )

    # -----------------------------------------------------------------------
    # Build button
    # -----------------------------------------------------------------------

    st.markdown("### ▶️ Build Video")

    clicked = st.button(
        "🎬 Generate 6 Scenes & Create Final Video",
        type="primary",
        use_container_width=True,
    )

    if clicked:

        try:

            # ---------------------------------------------------------------
            # Generate six scenes
            # ---------------------------------------------------------------

            with st.status(
                "Creating your YouTube Short...",
                expanded=True,
            ) as status:

                st.write(
                    "🧠 Reading the six Story Planner scenes..."
                )

                if scene_mode == "Generate Scenes Automatically":
                    st.write(
                        "🎨 Generating six topic-specific Pollinations Flux scenes..."
                    )

                    paths = generate_character_scene_assets(
                        story_plan,
                        SCENE_DIR,
                        width=width,
                        height=height,
                    )

                else:
                    st.write(
                        "📤 Preparing your six uploaded images..."
                    )

                    source_images = _save_uploaded_scene_images(
                        uploaded_images
                    )

                    st.write(
                        "🎞️ Applying FFmpeg motion to all six uploaded images..."
                    )

                    paths = generate_uploaded_scene_assets(
                        story_plan,
                        source_images,
                        UPLOAD_SCENE_DIR,
                        width=width,
                        height=height,
                        fps=int(fps),
                        voice_package=voice_package,
                    )

                paths = _validate_scene_paths(paths)

                st.write(
                    f"✅ Prepared {len(paths)} moving scene assets."
                )

                # -----------------------------------------------------------
                # Show generated scene files
                # -----------------------------------------------------------

                for i, path in enumerate(paths, 1):

                    st.write(
                        f"Scene {i}: `{path.name}`"
                    )

                # -----------------------------------------------------------
                # Build final video
                # -----------------------------------------------------------

                st.write(
                    "🎬 Assembling scenes with the real narration..."
                )

                package = _build(
                    voice_package,
                    paths,
                    width,
                    height,
                    int(fps),
                )

                status.update(
                    label="Video created successfully!",
                    state="complete",
                )

            # ---------------------------------------------------------------
            # Result
            # ---------------------------------------------------------------

            st.success(
                "🎉 Final YouTube Short created successfully!"
            )

            st.write(
                format_video_package(package)
            )

            duration = float(
                package.get("duration_seconds") or 0
            )

            st.metric(
                "Final Duration",
                _duration_text(duration),
            )

            output_value = package.get("path")

            if not output_value:
                raise RuntimeError(
                    "Video package did not contain an output path."
                )

            output_path = Path(output_value)

            if not output_path.exists():
                raise RuntimeError(
                    f"Final video was not found at: {output_path}"
                )

            # ---------------------------------------------------------------
            # Download
            # ---------------------------------------------------------------

            with open(output_path, "rb") as video_file:

                st.download_button(
                    "⬇️ Download Final MP4",
                    data=video_file.read(),
                    file_name="final_video.mp4",
                    mime="video/mp4",
                    use_container_width=True,
                )

            # ---------------------------------------------------------------
            # Individual scene previews + downloads
            # ---------------------------------------------------------------

            st.markdown("### 🎬 Generated Scenes")
            st.caption(
                "Each scene is shown separately so you can check the visuals "
                "before downloading the final Short. Preview size is reduced "
                "only on this page; the exported video keeps the selected resolution."
            )

            for row_start in range(0, len(paths), 2):
                columns = st.columns(2)

                for offset, column in enumerate(columns):
                    scene_index = row_start + offset
                    if scene_index >= len(paths):
                        continue

                    scene_path = Path(paths[scene_index])

                    with column:
                        st.markdown(
                            f"**Scene {scene_index + 1} — {titles[scene_index]}**"
                        )
                        st.video(
                            str(scene_path),
                            width=300,
                        )

                        with open(scene_path, "rb") as scene_file:
                            st.download_button(
                                f"⬇️ Download Scene {scene_index + 1}",
                                data=scene_file.read(),
                                file_name=scene_path.name,
                                mime="video/mp4",
                                key=f"download_scene_{scene_index + 1}",
                                use_container_width=True,
                            )

            # ---------------------------------------------------------------
            # Final Preview
            # ---------------------------------------------------------------

            st.markdown("### 🎥 Final Preview")

            st.video(
                str(output_path),
                width=360,
            )

        except Exception as exc:

            st.error(
                f"Video creation failed: {exc}"
            )

            with st.expander(
                "Technical error details",
                expanded=True,
            ):
                st.code(
                    str(exc),
                    language="text",
                )

    # -----------------------------------------------------------------------
    # Previously generated video
    # -----------------------------------------------------------------------

    existing = st.session_state.get("video_package")

    if existing and existing.get("path") and not clicked:

        path = Path(existing["path"])

        if path.exists():

            st.markdown("### 📦 Last Generated Video")

            st.write(
                format_video_package(existing)
            )

            st.video(
                str(path),
                width=360,
            )

            with open(path, "rb") as video_file:

                st.download_button(
                    "⬇️ Download Last Video",
                    data=video_file.read(),
                    file_name="final_video.mp4",
                    mime="video/mp4",
                    key="download_existing_video",
                    use_container_width=True,
                )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def show_video_creator() -> None:
    render_video_creator()


def show() -> None:
    render_video_creator()


__all__ = [
    "render_video_creator",
    "show_video_creator",
    "show",
]
