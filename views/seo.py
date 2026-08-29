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

def count_section_items(text, heading):
    """
    Count numbered items under a Markdown heading.
    """

    if not text:
        return 0

    pattern = rf"{re.escape(heading)}.*?(?=\n#|\Z)"

    match = re.search(
        pattern,
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )

    if not match:
        return 0

    section = match.group(0)

    numbered_items = re.findall(
        r"^\s*\d+\.",
        section,
        flags=re.MULTILINE,
    )

    return len(numbered_items)


def count_trending_hashtags(text):
    """
    Count hashtags only inside the
    'Trending Hashtags' section.

    This prevents hashtags from Instagram,
    Shorts, Facebook, X, etc. being counted.
    """

    if not text:
        return 0

    pattern = (
        r"#\s*🔥?\s*Trending Hashtags"
        r".*?"
        r"(?=\n#|\Z)"
    )

    match = re.search(
        pattern,
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )

    if not match:
        return 0

    section = match.group(0)

    hashtags = re.findall(
        r"(?<!\w)#\w+",
        section,
    )

    return len(hashtags)


# ==========================================================
# MAIN SEO VIEW
# ==========================================================

def show_seo():

    st.title("🚀 AI YouTube SEO Optimizer")

    # ======================================================
    # LOAD SCRIPT
    # ======================================================

    script = get_script()

    if not script:

        st.warning(
            "⚠ Please generate a Script first."
        )

        return

    saved_seo = get_seo()

    # ======================================================
    # HEADER
    # ======================================================

    st.success(
        "✅ Script Loaded Successfully"
    )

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

    with st.expander(
        "📖 Preview Generated Script",
        expanded=False,
    ):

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

        with st.spinner(
            "🧠 Optimizing your video for YouTube..."
        ):

            try:

                seo = generate_seo(
                    script
                )

            except Exception as e:

                st.error(
                    f"🚨 SEO generation failed.\n\n{e}"
                )

                return

        if not seo:

            st.error(
                "❌ SEO generation returned an empty result."
            )

            return

        # ==================================================
        # SAVE SEO
        # ==================================================

        save_seo(
            seo
        )

        project_id = get_project_id()

        if project_id is not None:

            update_seo(
                project_id,
                seo,
            )

            st.success(
                f"✅ SEO Package saved to Project #{project_id}"
            )

        else:

            st.warning(
                "⚠ Project ID not found.\n"
                "SEO saved only in the current session."
            )

        saved_seo = seo

    # ======================================================
    # DISPLAY SEO
    # ======================================================

    if saved_seo:

        st.divider()

        st.subheader(
            "📊 SEO Package Statistics"
        )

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
            "Secondary Keywords",
        )

        long_tail_count = count_section_items(
            saved_seo,
            "Long Tail Keywords",
        )

        tag_count = count_section_items(
            saved_seo,
            "YouTube Tags",
        )

        hashtag_count = count_trending_hashtags(
            saved_seo
        )

        keyword_count = (
            secondary_count
            + long_tail_count
        )

        # ==================================================
        # STATISTICS DISPLAY
        # ==================================================

        m1, m2, m3, m4 = st.columns(4)

        m1.metric(
            "🔥 Alternative Titles",
            alternative_title_count,
        )

        m2.metric(
            "🖼 Thumbnail Ideas",
            thumbnail_count,
        )

        m3.metric(
            "🔑 Keywords",
            keyword_count,
        )

        m4.metric(
            "#️⃣ Trending Hashtags",
            hashtag_count,
        )

        st.divider()

        # ==================================================
        # ADDITIONAL STATISTICS
        # ==================================================

        m5, m6 = st.columns(2)

        m5.metric(
            "🏷 YouTube Tags",
            tag_count,
        )

        m6.metric(
            "🔑 Keyword Groups",
            2,
        )

        st.divider()

        # ==================================================
        # PACKAGE CONTENT
        # ==================================================

        st.subheader(
            "🚀 Complete SEO Package"
        )

        st.markdown(
            saved_seo
        )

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