"""
Thumbnail View
==============
Streamlit UI for the Thumbnail Agent.

Pipeline position:
    Research -> Story Planner -> Script -> SEO -> Thumbnail

This view:
- Loads the completed script and SEO package.
- Passes only the useful SEO title/keyword fields to the Thumbnail Agent.
- Generates six thumbnail concepts.
- Shows the recommended concept.
- Shows thumbnail text separately from the image prompt.
- Allows the user to select a concept.
- Provides copy/download-friendly prompt information.
- Does NOT require an image-generation provider yet.
"""

from __future__ import annotations

from pathlib import Path

import hashlib
import os
import re
from typing import Any, Dict, List, Optional

import streamlit as st

from agents.thumbnail_agent import (
    generate_thumbnails,
    generate_thumbnail_image,
    format_thumbnail_package,
)


# ---------------------------------------------------------------------------
# Page helpers
# ---------------------------------------------------------------------------

def _safe_text(value: Any) -> str:
    """Convert a value to clean display text."""
    if value is None:
        return ""

    if isinstance(value, (list, tuple, set)):
        value = " ".join(str(item) for item in value)

    text = str(value)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def _get_session_value(*keys: str) -> Any:
    """
    Return the first non-empty Streamlit session-state value.

    This keeps the view compatible with different pipeline naming conventions.
    """
    for key in keys:
        if key not in st.session_state:
            continue

        value = st.session_state.get(key)

        if value is None:
            continue

        if isinstance(value, str) and not value.strip():
            continue

        return value

    return None


def _get_script_from_session() -> str:
    """Find the completed script in session state."""
    from stem_engine.educational_workflow import educational_mode, educational_script_text
    if educational_mode(st.session_state):
        return educational_script_text(st.session_state)
    value = _get_session_value(
        "script",
        "generated_script",
        "script_content",
        "script_output",
        "final_script",
        "current_script",
    )

    if isinstance(value, dict):
        for key in (
            "script",
            "content",
            "output",
            "text",
            "generated_script",
        ):
            if value.get(key):
                return _safe_text(value[key])

    return _safe_text(value)


def _get_seo_from_session() -> Any:
    """Find the completed SEO package without losing structured title fields."""
    from stem_engine.educational_workflow import educational_mode, get_workflow
    if educational_mode(st.session_state):
        return get_workflow(st.session_state).get("seo") or ""
    value = _get_session_value(
        "seo",
        "seo_content",
        "seo_output",
        "generated_seo",
        "seo_package",
        "current_seo",
    )

    if isinstance(value, dict):
        # Prefer a real SEO text payload when one exists.
        for key in (
            "seo",
            "content",
            "output",
            "text",
            "generated_seo",
        ):
            nested = value.get(key)
            if nested:
                return nested

        # Some pipeline versions save the SEO result directly as a dict.
        # Preserve the semantic fields instead of converting the whole dict
        # to a string such as "{'title': ..., 'scenes': ...}".
        def first_value(keys: tuple[str, ...]) -> str:
            wanted = {item.lower().replace("_", " ") for item in keys}

            def walk(item: Any) -> str:
                if isinstance(item, dict):
                    for k, v in item.items():
                        if str(k).lower().replace("_", " ") in wanted:
                            cleaned = _safe_text(v)
                            if cleaned:
                                return cleaned
                        found = walk(v)
                        if found:
                            return found
                elif isinstance(item, (list, tuple, set)):
                    for child in item:
                        found = walk(child)
                        if found:
                            return found
                return ""

            return walk(value)

        title = first_value((
            "best seo title",
            "best title",
            "recommended title",
        ))
        keyword = first_value((
            "primary keyword",
            "primary_keyword",
        ))

        if title or keyword:
            parts = []
            if title:
                parts.append(f"Best SEO Title: {title}")
            if keyword:
                parts.append(f"Primary Keyword: {keyword}")
            return "\n".join(parts)

    return _safe_text(value)


def _prepare_seo_context(seo: str) -> str:
    """Extract the SEO title and primary keyword from the SEO package.

    Supports both the compact ``Field: value`` format and the Markdown
    heading format produced by the SEO Agent, for example::

        # 🎯 Best SEO Title
        How Black Holes Form

        # 🔑 Primary Keyword
        how black holes form
    """
    if not seo:
        return ""

    raw = str(seo).replace("\r\n", "\n").replace("\r", "\n")
    lines = raw.splitlines()

    def clean_value(value: str) -> str:
        value = re.sub(r"<[^>]+>", " ", value)
        value = re.sub(r"\[[^\]]*\]\([^)]+\)", " ", value)
        value = re.sub(r"[*_`#]+", "", value)
        value = re.sub(r"\s+\|.*$", "", value)
        return re.sub(r"\s+", " ", value).strip()

    def extract_field(field_names: tuple[str, ...]) -> str:
        wanted = {re.sub(r"\s+", " ", name.lower()).strip() for name in field_names}

        # Format: Field: value
        for line in lines:
            plain = re.sub(r"^\s*#{1,6}\s*", "", line).strip()
            plain = re.sub(r"^[^A-Za-z0-9]*", "", plain)
            match = re.match(
                r"(" + "|".join(re.escape(name) for name in field_names) + r")\s*[:\-]\s*(.+)$",
                plain,
                flags=re.IGNORECASE,
            )
            if match:
                value = clean_value(match.group(2))
                if value:
                    return value

        # Markdown format: heading followed by its value, OR an inline heading
        # such as: ``# 🎯 Best SEO Title how volcanoes form ---``.
        for index, line in enumerate(lines):
            match = re.match(r"^\s*#{1,6}\s*(.+?)\s*$", line)
            if not match:
                continue

            heading_text = match.group(1).strip()
            heading_text = re.sub(r"^[^A-Za-z0-9]*", "", heading_text).strip()

            # The SEO Agent may put multiple sections on one line separated
            # by ``---``. Only inspect the first section for this field.
            # Example: ``Best SEO Title how volcanoes form --- ...``
            heading_text = heading_text.split("---", 1)[0].strip()

            # First handle the SEO Agent's inline format.
            for field_name in field_names:
                inline = re.match(
                    r"^" + re.escape(field_name) + r"(?:\s*[:\-]\s*|\s+)(.+?)\s*(?:---\s*)?$",
                    heading_text,
                    flags=re.IGNORECASE,
                )
                if inline:
                    value = clean_value(inline.group(1))
                    if value:
                        return value

            heading = re.sub(r"[^A-Za-z0-9 ]+$", "", heading_text)
            heading = re.sub(r"\s+", " ", heading).strip().lower()

            if heading not in wanted:
                continue

            for next_line in lines[index + 1:]:
                candidate = next_line.strip()
                if not candidate:
                    continue
                if re.match(r"^\s*#{1,6}\s+", candidate):
                    break
                candidate = re.sub(r"^\s*[-*•]\s*", "", candidate)
                candidate = re.sub(r"^\s*\d+[.)]\s*", "", candidate)
                value = clean_value(candidate)
                if value:
                    return value

        return ""

    title = extract_field((
        "best seo title",
        "best title",
        "recommended title",
    ))
    keyword = extract_field(("primary keyword",))

    parts: List[str] = []
    if title:
        parts.append(f"Best SEO Title: {title}")
    if keyword:
        parts.append(f"Primary Keyword: {keyword}")

    return "\n".join(parts)

def _load_pipeline_data() -> tuple[str, str]:
    """
    Load Script and SEO data.

    The Thumbnail stage depends primarily on the Script. SEO is optional,
    but using it improves topic/keyword extraction.
    """
    script = _get_script_from_session()
    seo = _get_seo_from_session()

    return script, seo


# ---------------------------------------------------------------------------
# Display helpers
# ---------------------------------------------------------------------------

def _render_status() -> None:
    """Show the thumbnail pipeline status."""
    st.markdown("### Pipeline")

    cols = st.columns(5)

    stages = [
        ("Research", True),
        ("Story Planner", True),
        ("Script", True),
        ("SEO", True),
        ("Thumbnail", True),
    ]

    for column, (name, active) in zip(cols, stages):
        with column:
            if active:
                st.success(name)
            else:
                st.info(name)


def _render_package_summary(
    package: Dict[str, Any],
) -> None:
    """Show compact package information."""
    topic = _safe_text(
        package.get("topic")
    )

    keyword = _safe_text(
        package.get("primary_keyword")
    )

    count = package.get(
        "concept_count",
        len(package.get("concepts", [])),
    )

    st.markdown("### Thumbnail Package")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Concepts",
            count,
        )

    with col2:
        st.metric(
            "Format",
            package.get("generation", {}).get("aspect_ratio", "16:9"),
        )

    with col3:
        st.metric(
            "Mode",
            "Prompt Ready",
        )

    if topic:
        st.markdown(
            f"**Video Topic:** {topic}"
        )

    if keyword:
        st.markdown(
            f"**Primary Keyword:** {keyword}"
        )


def _render_text_options(
    package: Dict[str, Any],
) -> None:
    """Display recommended short thumbnail text."""
    options = package.get(
        "recommended_text_options",
        [],
    )

    if not options:
        return

    st.markdown("### Recommended Thumbnail Text")

    st.caption(
        "Keep thumbnail text short. It should complement the video title, "
        "not repeat the full title."
    )

    columns = st.columns(
        min(3, len(options))
    )

    for index, option in enumerate(options):
        with columns[index % len(columns)]:
            st.info(
                f"**{_safe_text(option)}**"
            )


def _render_concept_card(
    concept: Dict[str, Any],
    selected_id: int,
) -> None:
    """Render one thumbnail concept."""
    concept_id = concept.get(
        "id",
        0,
    )

    name = _safe_text(
        concept.get("name")
    ) or f"Concept {concept_id}"

    thumbnail_text = _safe_text(
        concept.get("thumbnail_text")
    ) or "THE KEY IDEA"

    emotion = _safe_text(
        concept.get("emotion")
    )

    visual_concept = _safe_text(
        concept.get("visual_concept")
    )

    visual_direction = _safe_text(
        concept.get("visual_direction")
    )

    image_prompt = _safe_text(
        concept.get("image_prompt")
    )

    negative_prompt = _safe_text(
        concept.get("negative_prompt")
    )

    is_recommended = bool(
        concept.get("recommended")
    )

    is_selected = (
        int(concept_id) == int(selected_id)
    )

    title = f"{concept_id}. {name}"

    if is_recommended:
        title += " ⭐ Recommended"

    if is_selected:
        title += " • Selected"

    with st.container(border=True):

        st.markdown(
            f"#### {title}"
        )

        col1, col2 = st.columns(
            [1, 2]
        )

        with col1:
            st.markdown(
                "**Thumbnail Text**"
            )

            st.markdown(
                f"### `{thumbnail_text}`"
            )

            if emotion:
                st.caption(
                    f"Emotion: {emotion}"
                )

        with col2:

            if visual_concept:
                st.markdown(
                    "**Visual Concept**"
                )

                st.write(
                    visual_concept
                )

            if visual_direction:
                st.markdown(
                    "**Visual Direction**"
                )

                st.write(
                    visual_direction
                )

        st.markdown(
            "**Image Generation Prompt**"
        )

        st.code(
            image_prompt,
            language="text",
        )

        if negative_prompt:
            with st.expander(
                "Negative Prompt"
            ):
                st.code(
                    negative_prompt,
                    language="text",
                )

        if concept.get("recommended"):
            st.success(
                "Recommended starting concept"
            )


def _render_concepts(
    package: Dict[str, Any],
) -> None:
    """Render all generated thumbnail concepts."""
    concepts = package.get(
        "concepts",
        [],
    )

    if not concepts:
        st.warning(
            "No thumbnail concepts were generated."
        )
        return

    recommended_id = package.get(
        "recommended_concept_id",
        concepts[0].get("id", 1),
    )

    state_key = (
        "thumbnail_selected_concept"
    )

    if state_key not in st.session_state:
        st.session_state[state_key] = int(
            recommended_id
        )

    selected_id = int(
        st.session_state[state_key]
    )

    st.markdown(
        "### Thumbnail Concepts"
    )

    st.caption(
        "Choose the concept you want to use for final image generation."
    )

    options = []

    for concept in concepts:
        concept_id = concept.get(
            "id",
            len(options) + 1,
        )

        name = _safe_text(
            concept.get("name")
        ) or f"Concept {concept_id}"

        text = _safe_text(
            concept.get("thumbnail_text")
        )

        label = (
            f"{concept_id}. {name}"
            f" — {text}"
        )

        options.append(
            (int(concept_id), label)
        )

    labels = [
        label
        for _, label in options
    ]

    selected_index = 0

    for index, (concept_id, _) in enumerate(
        options
    ):
        if concept_id == selected_id:
            selected_index = index
            break

    selected_label = st.radio(
        "Selected concept",
        labels,
        index=selected_index,
        key="thumbnail_concept_selector",
    )

    for concept_id, label in options:
        if label == selected_label:
            st.session_state[
                state_key
            ] = concept_id
            selected_id = concept_id
            break

    st.markdown("")

    for concept in concepts:
        _render_concept_card(
            concept,
            selected_id,
        )


def _get_selected_concept(
    package: Dict[str, Any],
) -> Optional[Dict[str, Any]]:
    """Return the currently selected concept."""
    concepts = package.get(
        "concepts",
        [],
    )

    if not concepts:
        return None

    selected_id = st.session_state.get(
        "thumbnail_selected_concept",
        package.get(
            "recommended_concept_id",
            concepts[0].get("id", 1),
        ),
    )

    for concept in concepts:
        if concept.get("id") == selected_id:
            return concept

    return concepts[0]


def _render_selected_concept(
    package: Dict[str, Any],
) -> None:
    """Show a concise final-selection panel."""
    concept = _get_selected_concept(
        package
    )

    if not concept:
        return

    st.markdown(
        "### Selected Thumbnail"
    )

    name = _safe_text(
        concept.get("name")
    )

    text = _safe_text(
        concept.get("thumbnail_text")
    )

    prompt = _safe_text(
        concept.get("image_prompt")
    )

    negative = _safe_text(
        concept.get("negative_prompt")
    )

    col1, col2 = st.columns(
        [1, 2]
    )

    with col1:
        st.markdown(
            f"**Concept:** {name}"
        )

        st.markdown(
            "### "
            f"{text}"
        )

        st.caption(
            "Format: " + str(package.get("generation", {}).get("aspect_ratio", "16:9"))
        )

    with col2:
        st.markdown(
            "**Final Image Prompt**"
        )

        st.code(
            prompt,
            language="text",
        )

    if negative:
        with st.expander(
            "Negative Prompt"
        ):
            st.code(
                negative,
                language="text",
            )


def _render_download(
    package: Dict[str, Any],
) -> None:
    """Provide the complete thumbnail package as a download."""
    try:
        markdown = format_thumbnail_package(
            package
        )
    except Exception as exc:
        st.warning(
            f"Could not prepare thumbnail package: {exc}"
        )
        return

    if not markdown:
        return

    st.download_button(
        label="Download Thumbnail Package",
        data=markdown,
        file_name="thumbnail_package.md",
        mime="text/markdown",
        use_container_width=True,
    )


# ---------------------------------------------------------------------------
# Main View
# ---------------------------------------------------------------------------

def _source_key(script: str, seo: Any) -> str:
    """Fingerprint the current pipeline inputs so old thumbnails cannot survive a topic change."""
    raw = script + "\n---SEO---\n" + _safe_text(seo)
    return hashlib.sha256(raw.encode("utf-8", errors="ignore")).hexdigest()[:16]


def show_thumbnail() -> None:
    """
    Render the complete Thumbnail stage.
    """
    st.title(
        "🎨 Thumbnail Creation"
    )

    st.caption(
        "Create professional YouTube thumbnail concepts from your completed "
        "script and SEO package."
    )

    _render_status()

    st.divider()

    script, seo = _load_pipeline_data()
    seo_context = _prepare_seo_context(seo)

    # A new script/SEO pair is a new thumbnail job. Clear every old result.
    if script:
        source_key = _source_key(script, seo)
        if st.session_state.get("thumbnail_source_key") != source_key:
            st.session_state.pop("thumbnail_package", None)
            st.session_state.pop("thumbnail_image_path", None)
            st.session_state.pop("thumbnail_selected_concept", None)
            st.session_state.pop("thumbnail_concept_selector", None)
            st.session_state["thumbnail_source_key"] = source_key

    # -----------------------------------------------------------------------
    # Missing script
    # -----------------------------------------------------------------------

    if not script:
        st.warning(
            "The completed Script is not available yet."
        )

        st.info(
            "Finish the Script Generator first, then return to Thumbnail "
            "Creation."
        )

        return

    # -----------------------------------------------------------------------
    # Source status
    # -----------------------------------------------------------------------

    st.markdown(
        "### Source Material"
    )

    source_col1, source_col2 = st.columns(
        2
    )

    with source_col1:
        st.success(
            "✓ Script loaded"
        )

    with source_col2:
        if seo:
            st.success(
                "✓ SEO package loaded"
            )
        else:
            st.info(
                "SEO package not found — using Script only"
            )

    # -----------------------------------------------------------------------
    # Generate
    # -----------------------------------------------------------------------

    st.divider()

    from stem_engine.educational_workflow import educational_mode
    if educational_mode(st.session_state):
        from stem_engine.educational_workflow import get_workflow
        saved = get_workflow(st.session_state)
        if not st.session_state.get("thumbnail_package") and saved.get("thumbnail"):
            st.session_state["thumbnail_package"] = saved["thumbnail"]
            st.session_state["thumbnail_image_path"] = saved.get("thumbnail_image_path")
        existing = st.session_state.get("thumbnail_package") or {}
        default_ratio = existing.get("generation", {}).get("aspect_ratio", "9:16")
        ratio = st.radio("Thumbnail aspect ratio", ["9:16", "16:9"], index=int(default_ratio == "16:9"), horizontal=True)
    else:
        ratio = "16:9"
    generate_clicked = st.button(
        "✨ Generate Thumbnail Concepts",
        type="primary",
        use_container_width=True,
    )

    if generate_clicked:

        with st.spinner(
            "Creating thumbnail concepts..."
        ):
            try:
                from stem_engine.educational_workflow import educational_mode, get_workflow
                if educational_mode(st.session_state):
                    from agents.thumbnail_agent import generate_thumbnail_package
                    workflow = get_workflow(st.session_state)
                    scenes = workflow["script"]["adaptive_context"]["content"]["scenes"]
                    visual = " ".join(s["narration"] for s in scenes if s.get("scene_number") in (2, 3))
                    from stem_engine.semantic_metadata import thumbnails
                    package = thumbnails(workflow["script"]["adaptive_context"]["content"], ratio)
                else:
                    package = generate_thumbnails(script, seo_context)

                if not isinstance(
                    package,
                    dict,
                ):
                    raise ValueError(
                        "Thumbnail Agent returned an invalid result."
                    )

                if package.get("status") != "success":
                    raise ValueError(
                        package.get(
                            "error",
                            "Thumbnail generation failed.",
                        )
                    )

                # Safety cleanup for legacy/custom Thumbnail Agent outputs.
                package_topic = _safe_text(package.get("topic"))
                if len(package_topic.split()) > 20 and seo_context:
                    title_match = re.search(
                        r"Best SEO Title\s*:\s*(.+)",
                        seo_context,
                        flags=re.IGNORECASE,
                    )
                    if title_match:
                        package["topic"] = title_match.group(1).strip()

                st.session_state.pop("thumbnail_image_path", None)
                st.session_state[
                    "thumbnail_package"
                ] = package

                st.session_state[
                    "thumbnail_selected_concept"
                ] = package.get(
                    "recommended_concept_id",
                    1,
                )

                from stem_engine.educational_workflow import educational_mode, save_educational_thumbnail
                if educational_mode(st.session_state):
                    save_educational_thumbnail(st.session_state, package)
                st.success(
                    "Thumbnail concepts generated successfully."
                )

            except Exception as exc:
                st.error(
                    f"Thumbnail generation failed: {exc}"
                )
                return

    # -----------------------------------------------------------------------
    # Existing package
    # -----------------------------------------------------------------------

    package = st.session_state.get(
        "thumbnail_package"
    )

    if not package:
        st.info(
            "Click **Generate Thumbnail Concepts** to create your thumbnail "
            "options."
        )

        return

    if not isinstance(
        package,
        dict,
    ):
        st.error(
            "Saved thumbnail package is invalid. Please generate again."
        )

        return

    # -----------------------------------------------------------------------
    # Results
    # -----------------------------------------------------------------------

    st.divider()

    _render_package_summary(
        package
    )

    st.divider()

    _render_text_options(
        package
    )

    st.divider()

    _render_concepts(
        package
    )

    st.divider()

    _render_selected_concept(
        package
    )

    st.divider()

    _render_download(
        package
    )

    # -----------------------------------------------------------------------
    # Future image generation
    # -----------------------------------------------------------------------

    st.divider()

    st.markdown(
        "### 🖼️ Image Generation"
    )

    from stem_engine.educational_workflow import educational_mode, get_workflow, save_educational_thumbnail
    edu = educational_mode(st.session_state)
    st.caption("Uses the current educational video when available. Scientific diagrams, AI image providers and offline covers are also supported." if edu else "Gemini image generation.")
    selected = _get_selected_concept(package)
    if edu and selected and selected.get("aspect_ratio") != ratio:
        st.warning("Aspect ratio changed. Generate Thumbnail Concepts again before rendering.")
        return
    if st.button("Generate Selected Thumbnail", type="primary", key="batch6a_render"):
        try:
            if not selected: raise ValueError("Select a concept first")
            from uuid import uuid4
            output = Path("outputs/thumbnail") / (uuid4().hex + ".png")
            with st.spinner("Rendering thumbnail..."):
                if edu:
                    from agents.thumbnail_agent import generate_thumbnail_with_provider
                    # EDUCATIONAL_FRAME_THUMBNAIL_A16
                    from agents.educational_thumbnail import generate_educational_thumbnail

                    workflow = get_workflow(st.session_state)
                    video = workflow.get("video") or {}
                    video_path = video.get("final_video")

                    context = (workflow.get("script") or {}).get("adaptive_context") or {}
                    voice_ready = context.get("voice_ready") or {}

                    if video_path and Path(video_path).is_file():
                        try:
                            output, provider = generate_educational_thumbnail(
                                selected, output, video_path,
                                voice_ready.get("scenes")
                            )
                        except Exception:
                            output, provider = generate_educational_thumbnail(
                                selected, output
                            )
                    else:
                        try:
                            output, provider = generate_thumbnail_with_provider(
                                selected, output
                            )
                        except Exception:
                            output, provider = generate_educational_thumbnail(
                                selected, output
                            )
                    package["generation"].update(provider=provider, mode="image_ready", image_generation_required=False, selected_concept_id=selected["id"])
                    save_educational_thumbnail(st.session_state, package, output)
                else:
                    output = generate_thumbnail_image(selected, output)
                    provider = "Gemini"
            st.session_state["thumbnail_image_path"] = str(output)
            st.success("Thumbnail generated with " + provider)
        except Exception as exc:
            st.error(f"Thumbnail image generation failed: {exc}")
    image_path = st.session_state.get("thumbnail_image_path")
    if image_path and Path(image_path).is_file():
        st.image(image_path, caption="Generated thumbnail — " + str(package.get("generation",{}).get("provider","Gemini")))
        st.download_button("Download Thumbnail Image", Path(image_path).read_bytes(), file_name="thumbnail.png", mime="image/png")


# ---------------------------------------------------------------------------
# Compatibility aliases
# ---------------------------------------------------------------------------

def show() -> None:
    """Compatibility alias."""
    show_thumbnail()


def render() -> None:
    """Compatibility alias."""
    show_thumbnail()


# ---------------------------------------------------------------------------
# Direct execution
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    show_thumbnail()
