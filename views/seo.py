"""
Streamlit view for the YouTube SEO Optimizer.

This view:
- Loads the generated production script.
- Calls agents.seo_agent.generate_seo().
- Saves the generated SEO package.
- Calculates reliable statistics from the Markdown package.
- Keeps the UI independent from Ollama/Gemini/Tavily.
"""

from __future__ import annotations

import re

import streamlit as st

from agents.seo_agent import generate_seo
from database.session import (
    get_script,
    get_seo,
    save_seo,
    get_project_id,
)
from database.database import update_seo


# ==========================================================
# SEO STATISTICS HELPERS
# ==========================================================

def _section(text: str, heading: str) -> str:
    """Return the content belonging to one Markdown H1 section."""
    if not text:
        return ""

    clean_heading = re.sub(r"^[^A-Za-z0-9]+", "", heading).strip()
    pattern = rf"(?ims)^#\s+(?:[^A-Za-z0-9\n]+\s*)?{re.escape(clean_heading)}\s*$\s*(.*?)(?=^#\s+|\Z)"
    match = re.search(pattern, text)
    return match.group(1).strip() if match else ""


def count_section_items(text: str, heading: str) -> int:
    """Count numbered Markdown items in a named section."""
    section = _section(text, heading)
    if not section:
        return 0

    return len(
        re.findall(
            r"(?m)^\s*\d+\.\s+",
            section,
        )
    )


def count_hashtags(text: str) -> int:
    """
    Count hashtags only in the Trending Hashtags section.

    Hashtags appearing in Instagram, Shorts, Facebook, etc. are
    deliberately excluded.
    """
    section = _section(text, "🔥 Trending Hashtags")
    if not section:
        # Fallback for a renderer that strips the emoji.
        section = _section(text, "Trending Hashtags") or _section(text, "Relevant Hashtags")

    if not section:
        return 0

    return len(
        re.findall(
            r"(?<![\w#])#[A-Za-z][A-Za-z0-9_]*",
            section,
        )
    )


def count_youtube_tags(text: str) -> int:
    """
    Count comma-separated YouTube tags in the YouTube Tags section.

    This matches the SEO agent's actual output format rather than
    looking for numbered Markdown items.
    """
    section = _section(text, "🏷 YouTube Tags")
    if not section:
        section = _section(text, "YouTube Tags")

    if not section:
        return 0

    # Remove explanatory/formatting lines if present.
    section = re.sub(r"\*.*?\*", "", section, flags=re.DOTALL)
    section = section.replace("---", "").replace("\n", " ")

    tags = [
        tag.strip(" `")
        for tag in section.split(",")
        if tag.strip(" `")
    ]

    return len(tags)


def count_keywords(text: str) -> int:
    """Count secondary + long-tail keywords."""
    return (
        count_section_items(text, "📈 Secondary Keywords")
        + count_section_items(text, "Secondary Keywords")
        + count_section_items(text, "🚀 Long Tail Keywords")
        + count_section_items(text, "Long Tail Keywords")
    )


def _display_count(label: str, value: int) -> str:
    return str(max(0, int(value)))


# ==========================================================
# MAIN SEO VIEW
# ==========================================================

def show_seo():
    st.title("🚀 AI YouTube SEO Optimizer")

    # ======================================================
    # LOAD SCRIPT
    # ======================================================

    from stem_engine.educational_workflow import educational_mode, educational_script_text, get_workflow, save_educational_seo
    educational = educational_mode(st.session_state)
    script = educational_script_text(st.session_state) if educational else get_script()

    if not script:
        st.warning("⚠ Please generate a Script first.")
        return

    saved_seo = get_workflow(st.session_state).get("seo") if educational else get_seo()

    # ======================================================
    # HEADER
    # ======================================================

    st.success("✅ Script Loaded Successfully")
    st.progress(0.80)

    st.info(
        """
### 📌 Production Pipeline

✅ Research

✅ Story Planner

✅ Script

🟢 SEO Optimization

⚪ Thumbnail Creation

⚪ Video Creation
"""
    )

    # ======================================================
    # SCRIPT PREVIEW
    # ======================================================

    with st.expander("📖 Preview Generated Script", expanded=False):
        st.markdown(script)

    st.divider()

    # ======================================================
    # INFORMATION
    # ======================================================

    col1, col2 = st.columns(2)

    with col1:
        st.success(
            """
### SEO Package Includes

✅ Best SEO Title

✅ 10 Alternative Titles

✅ Thumbnail Text

✅ Description

✅ Primary Keyword

✅ Secondary Keywords

✅ Long-tail Keywords

✅ Hashtags

✅ YouTube Tags

✅ Search Intent

✅ Target Audience

✅ Pinned Comment

✅ Community Post

✅ Shorts Caption

✅ Instagram Caption

✅ Twitter/X Post

✅ LinkedIn Post

✅ Facebook Caption

✅ YouTube Chapters

✅ End Screen Strategy

✅ Cards Strategy

✅ Upload Timing Recommendation

✅ Upload Checklist

✅ SEO Quality Assessment
"""
        )

    with col2:
        st.info(
            """
### Optimization Goals

🎯 Higher Click Through Rate

🎯 Better Search Ranking

🎯 Suggested Videos

🎯 Higher Watch Time

🎯 Better Discoverability

🎯 Stronger Viewer Engagement
"""
        )

    st.divider()

    # ======================================================
    # GENERATE SEO
    # ======================================================

    if st.button(
        "🚀 Generate Complete SEO Package",
        use_container_width=True,
        type="primary",
    ):
        with st.spinner("🧠 Building your YouTube SEO package..."):
            try:
                if educational:
                    workflow = get_workflow(st.session_state)
                    from stem_engine.semantic_metadata import seo as semantic_seo
                    seo = semantic_seo(workflow["script"]["adaptive_context"]["content"], (workflow.get("story_plan") or {}).get("audience"))
                else:
                    seo = generate_seo(script)
            except Exception as exc:
                st.error(
                    "🚨 SEO generation failed.\n\n"
                    f"{type(exc).__name__}: {exc}"
                )
                return

        if not seo or not seo.strip():
            st.error("❌ SEO generation returned an empty result.")
            return

        # ==================================================
        # SAVE SEO
        # ==================================================

        try:
            if educational:
                save_educational_seo(st.session_state, seo)
            else:
                save_seo(seo)

            project_id = None if educational else get_project_id()

            if educational:
                st.success("SEO saved to educational project.")
            elif project_id is not None:
                update_seo(project_id, seo)
                st.success(
                    f"✅ SEO Package saved to Project #{project_id}"
                )
            else:
                st.warning(
                    "⚠ Project ID not found. "
                    "SEO saved only in the current session."
                )

            saved_seo = seo

        except Exception as exc:
            # Generation succeeded even if persistence fails.
            st.warning(
                "⚠ SEO was generated successfully, but saving it "
                f"encountered an issue: {type(exc).__name__}: {exc}"
            )
            saved_seo = seo

    # ======================================================
    # DISPLAY SEO
    # ======================================================

    if saved_seo:
        st.divider()
        st.subheader("📊 SEO Package Statistics")

        # ==================================================
        # OBJECTIVE STATISTICS
        # ==================================================

        alternative_title_count = count_section_items(
            saved_seo,
            "10 Alternative Titles",
        )

        thumbnail_count = count_section_items(
            saved_seo,
            "Thumbnail Text Ideas",
        )

        secondary_count = count_section_items(
            saved_seo,
            "📈 Secondary Keywords",
        )

        if secondary_count == 0:
            secondary_count = count_section_items(
                saved_seo,
                "Secondary Keywords",
            )

        long_tail_count = count_section_items(
            saved_seo,
            "🚀 Long Tail Keywords",
        )

        if long_tail_count == 0:
            long_tail_count = count_section_items(
                saved_seo,
                "Long Tail Keywords",
            )

        hashtag_count = count_hashtags(saved_seo)
        tag_count = count_youtube_tags(saved_seo)

        keyword_count = secondary_count + long_tail_count

        # ==================================================
        # STATISTICS DISPLAY
        # ==================================================

        m1, m2, m3, m4 = st.columns(4)

        m1.metric(
            "🔥 Alternative Titles",
            _display_count("titles", alternative_title_count),
        )

        m2.metric(
            "🖼 Thumbnail Ideas",
            _display_count("thumbnails", thumbnail_count),
        )

        m3.metric(
            "🔑 Keywords",
            _display_count("keywords", keyword_count),
        )

        m4.metric(
            "#️⃣ Hashtags",
            _display_count("hashtags", hashtag_count),
        )

        st.divider()

        # ==================================================
        # ADDITIONAL STATISTICS
        # ==================================================

        m5, m6 = st.columns(2)

        m5.metric(
            "🏷 YouTube Tags",
            _display_count("tags", tag_count),
        )

        # Secondary + long-tail are two keyword groups.
        m6.metric(
            "🔑 Keyword Groups",
            2,
        )

        st.divider()

        # ==================================================
        # PACKAGE CONTENT
        # ==================================================

        st.subheader("🚀 Complete SEO Package")

        st.markdown(saved_seo)

        # ==================================================
        # DOWNLOAD
        # ==================================================

        st.divider()

        st.download_button(
            "💾 Download SEO Package",
            saved_seo,
            file_name="youtube_seo_package.md",
            mime="text/markdown",
            use_container_width=True,
        )
