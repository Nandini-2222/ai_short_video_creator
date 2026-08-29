import re
import streamlit as st

from agents.script_agent import generate_script

from database.session import (
    get_story_plan,
    get_script,
    save_script,
    get_project_id,
)

from database.database import update_script


# ==========================================================
# HELPERS
# ==========================================================

def count_spoken_words(script):
    """
    Count words from Narration sections only.

    Production instructions such as camera directions,
    image prompts, video prompts, editing notes, etc.
    are not included.
    """

    if not script:
        return 0

    narration_blocks = re.findall(
        r"###\s*Narration\s*\n(.*?)(?=\n###|\n##\s*Scene|\Z)",
        script,
        flags=re.DOTALL | re.IGNORECASE,
    )

    narration_text = " ".join(
        block.strip()
        for block in narration_blocks
    )

    if not narration_text:
        return 0

    return len(narration_text.split())


def count_scenes(script):
    """
    Count scene headings from the generated script.
    """

    if not script:
        return 0

    matches = re.findall(
        r"(?:##\s*)?Scene\s+\d+",
        script,
        flags=re.IGNORECASE,
    )

    return len(matches)


# ==========================================================
# MAIN VIEW
# ==========================================================

def show_script_generator():

    st.title("🎬 AI Cinematic Script Generator")

    # ======================================================
    # LOAD STORY PLAN
    # ======================================================

    story_plan = get_story_plan()

    if not story_plan:
        st.warning("⚠ Please generate a Story Plan first.")
        return

    saved_script = get_script()

    # ======================================================
    # HEADER
    # ======================================================

    st.success("✅ Story Blueprint Loaded")

    st.progress(0.60)

    st.info(
        """
### 📌 Production Pipeline

✅ Research Completed

✅ Story Planner Completed

🟢 Script Generation

⚪ SEO Optimization

⚪ Thumbnail Creation

⚪ Video Creation
"""
    )

    # ======================================================
    # STORY PREVIEW
    # ======================================================

    with st.expander(
        "📖 Story Blueprint Preview",
        expanded=False
    ):
        st.markdown(story_plan)

    st.divider()

    # ======================================================
    # SETTINGS
    # ======================================================

    left, right = st.columns([2, 1])

    # ======================================================
    # SCRIPT SOURCE
    # ======================================================

    with left:

        st.subheader("📋 Script Source")

        st.success(
            """
The script will be generated directly from the
Production Blueprint.

It will preserve:

• Content Structure
• Key Facts
• Research Findings
• Scene Breakdown
• Visual Suggestions
• Camera Directions
• Audio Design
• B-Roll Requirements
• Graphics
• AI Image Prompts
• AI Video Prompts
• Editing Instructions

For Storytelling content, character and
world-building details from the blueprint
will also be preserved.
"""
        )

    # ======================================================
    # SCRIPT SETTINGS
    # ======================================================

    with right:

        length = st.selectbox(
            "⏱ Script Length",
            [
                "30 Seconds",
                "60 Seconds",
                "90 Seconds",
            ],
            key="script_length",
        )

        tone = st.selectbox(
            "🎭 Tone",
            [
                "Educational",
                "Professional",
                "Storytelling",
                "Casual",
                "Exciting",
                "Funny",
                "Inspirational",
                "Suspenseful",
            ],
            key="script_tone",
        )

        audience = st.selectbox(
            "👥 Target Audience",
            [
                "Kids",
                "Students",
                "General Audience",
                "Content Creators",
                "Developers",
                "Professionals",
            ],
            key="script_audience",
        )

        content_style = st.selectbox(
            "🎬 Content Style",
            [
                "YouTube Shorts",
                "Documentary",
                "Storytelling",
                "Educational",
                "Viral Explainer",
                "Tech Review",
                "Business Case Study",
                "Kids Learning",
                "Motivational",
                "Horror Story",
                "Mystery",
                "History",
                "Finance",
                "AI & Technology",
                "Science",
                "Gaming",
            ],
            key="script_content_style",
        )

    # ======================================================
    # GENERATION SUMMARY
    # ======================================================

    st.divider()

    st.info(
        f"""
### 🎯 Generation Settings

**Audience:** {audience}

**Style:** {content_style}

**Tone:** {tone}

**Length:** {length}
"""
    )

    # ======================================================
    # GENERATE SCRIPT
    # ======================================================

    if st.button(
        "🎬 Generate Cinematic Script",
        use_container_width=True,
        type="primary",
    ):

        with st.spinner(
            "🧠 Creating production-ready YouTube script..."
        ):

            try:

                script = generate_script(
                    story_plan,
                    length,
                    tone,
                    audience,
                    content_style,
                )

            except Exception as e:

                st.error(
                    f"🚨 Script generation failed.\n\n{e}"
                )
                return

        if not script:

            st.error(
                "❌ Script generation returned an empty result."
            )
            return

        # ==================================================
        # SAVE SCRIPT
        # ==================================================

        save_script(script)

        # Store the actual generation settings
        # so displayed statistics remain consistent
        # after Streamlit reruns.

        st.session_state["generated_script_length"] = length
        st.session_state["generated_script_tone"] = tone
        st.session_state["generated_script_audience"] = audience
        st.session_state["generated_script_content_style"] = (
            content_style
        )

        # ==================================================
        # SAVE TO DATABASE
        # ==================================================

        project_id = get_project_id()

        if project_id is not None:

            update_script(
                project_id,
                script,
            )

            st.success(
                f"✅ Script generated successfully!\n\n"
                f"Saved to Project #{project_id}"
            )

        else:

            st.warning(
                "⚠ Project ID not found.\n"
                "Script saved only in the current session."
            )

        saved_script = script

    # ======================================================
    # DISPLAY SCRIPT
    # ======================================================

    if saved_script:

        st.divider()

        st.subheader("📊 Script Statistics")

        # ==================================================
        # WORD STATISTICS
        # ==================================================

        production_words = len(
            saved_script.split()
        )

        spoken_words = count_spoken_words(
            saved_script
        )

        scenes = count_scenes(
            saved_script
        )

        characters = len(
            saved_script
        )

        # ==================================================
        # GENERATED DURATION
        # ==================================================

        generated_length = st.session_state.get(
            "generated_script_length",
            length,
        )

        duration_display = {
            "30 Seconds": "≈ 30 sec",
            "60 Seconds": "≈ 60 sec",
            "90 Seconds": "≈ 90 sec",
        }.get(
            generated_length,
            generated_length,
        )

        # ==================================================
        # STATISTICS CARDS
        # ==================================================

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "🗣 Spoken Words",
            f"{spoken_words:,}",
        )

        c2.metric(
            "📄 Production Words",
            f"{production_words:,}",
        )

        c3.metric(
            "🎬 Scenes",
            scenes,
        )

        c4.metric(
            "⏱ Duration",
            duration_display,
        )

        # ==================================================
        # WORD COUNT GUIDANCE
        # ==================================================

        if generated_length == "60 Seconds":

            if 130 <= spoken_words <= 150:

                st.success(
                    "✅ Spoken narration is within the "
                    "recommended 60-second range."
                )

            elif spoken_words > 150:

                st.warning(
                    f"⚠ Spoken narration is {spoken_words} words. "
                    "The target for 60 seconds is approximately "
                    "130–150 words."
                )

            elif spoken_words > 0:

                st.info(
                    f"ℹ Spoken narration is {spoken_words} words. "
                    "The target for 60 seconds is approximately "
                    "130–150 words."
                )

        elif generated_length == "30 Seconds":

            if 65 <= spoken_words <= 75:

                st.success(
                    "✅ Spoken narration is within the "
                    "recommended 30-second range."
                )

            elif spoken_words > 75:

                st.warning(
                    f"⚠ Spoken narration is {spoken_words} words. "
                    "The target for 30 seconds is approximately "
                    "65–75 words."
                )

        elif generated_length == "90 Seconds":

            if 195 <= spoken_words <= 225:

                st.success(
                    "✅ Spoken narration is within the "
                    "recommended 90-second range."
                )

            elif spoken_words > 225:

                st.warning(
                    f"⚠ Spoken narration is {spoken_words} words. "
                    "The target for 90 seconds is approximately "
                    "195–225 words."
                )

        # ==================================================
        # SCRIPT QUALITY INFORMATION
        # ==================================================

        st.divider()

        st.subheader("⭐ Script Overview")

        q1, q2, q3 = st.columns(3)

        q1.success(
            "Production Ready\n\n"
            "Blueprint-Based"
        )

        q2.success(
            "Fact-Aware\n\n"
            "Research Guided"
        )

        q3.success(
            "Cinematic\n\n"
            "Visual Production"
        )

        # ==================================================
        # GENERATED SCRIPT
        # ==================================================

        st.divider()

        st.subheader("🎥 Generated Script")

        with st.expander(
            "📜 View Complete Script",
            expanded=True,
        ):

            st.markdown(
                saved_script
            )

        # ==================================================
        # RAW SCRIPT
        # ==================================================

        with st.expander(
            "🔍 View Raw Script Text",
            expanded=False,
        ):

            st.text_area(
                "Generated Script",
                value=saved_script,
                height=700,
                label_visibility="collapsed",
            )

        # ==================================================
        # DOWNLOAD
        # ==================================================

        st.divider()

        st.download_button(
            "💾 Download Script",
            saved_script,
            file_name="youtube_script.md",
            mime="text/markdown",
            use_container_width=True,
        )