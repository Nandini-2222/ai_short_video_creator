import streamlit as st

from agents.story_planner_agent import generate_story_plan

from database.session import (
    get_research,
    save_story_plan,
    get_project_id,
)

from database.database import update_story_plan


def show_story_planner():

    st.title("🎬 AI Story Planner")

    # ==========================================================
    # Load Research
    # ==========================================================

    research = get_research()

    if not research:
        st.warning("⚠ Please generate the Research report first.")
        return

    st.success("✅ Research Loaded Successfully")

    # ==========================================================
    # Production Pipeline
    # ==========================================================

    st.markdown("### 📌 Production Pipeline")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.success("✅ Research")

    with col2:
        st.info("🟢 Story Planner")

    with col3:
        st.write("⚪ Script")

    with col4:
        st.write("⚪ SEO")

    with col5:
        st.write("⚪ Thumbnail")

    st.divider()

    # ==========================================================
    # Research Preview
    # ==========================================================

    with st.expander("📄 Research Summary", expanded=False):
        st.markdown(research)

    st.divider()

    # ==========================================================
    # Production Configuration
    # ==========================================================

    st.subheader("🎯 Production Configuration")

    left, right = st.columns(2)

    # ==========================================================
    # LEFT COLUMN
    # ==========================================================

    with left:

        audience = st.selectbox(
            "👥 Target Audience",
            [
                "General Audience",
                "Students",
                "Professionals",
                "Content Creators",
                "Gamers",
                "Movie Fans",
                "Tech Enthusiasts",
                "Business Audience",
                "Kids",
                "Teenagers",
            ],
        )

        content_type = st.selectbox(
            "🎬 Content Type",
            [
                "Documentary",
                "News",
                "Explainer",
                "Educational",
                "Commentary",
                "Review",
                "Storytelling",
                "Tutorial",
                "Comparison",
                "Case Study",
                "Biography",
                "Timeline",
            ],
        )

        tone = st.selectbox(
            "🎭 Video Tone",
            [
                "Professional",
                "Cinematic",
                "Energetic",
                "Inspirational",
                "Friendly",
                "Serious",
                "Humorous",
                "Dramatic",
                "Suspenseful",
            ],
        )

        duration = st.selectbox(
            "⏱ Video Length",
            [
                "30 Seconds",
                "60 Seconds",
                "3 Minutes",
                "5 Minutes",
                "8 Minutes",
                "10 Minutes",
                "15 Minutes",
            ],
        )

        goal = st.selectbox(
            "🎯 Primary Goal",
            [
                "Inform",
                "Educate",
                "Entertain",
                "Explain",
                "Review",
                "Compare",
                "Persuade",
            ],
        )
    # ==========================================================
    # RIGHT COLUMN
    # ==========================================================

    with right:

        voice_style = st.selectbox(
            "🎙 Narration Style",
            [
                "Professional Narrator",
                "Documentary",
                "News Anchor",
                "Educational",
                "Storyteller",
                "Conversational",
                "Motivational",
                "Energetic",
                "MrBeast Style",
                "Morgan Freeman Style",
            ],
        )

        visual_style = st.selectbox(
            "🎨 Visual Style",
            [
                "Cinematic",
                "Photorealistic",
                "Modern YouTube",
                "Minimal",
                "Dark",
                "Colorful",
                "Tech",
                "Documentary",
                "News Studio",
                "Ultra Realistic",
            ],
        )

        camera_style = st.multiselect(
            "📷 Preferred Camera Style",
            [
                "Talking Head",
                "Wide Cinematic",
                "Drone Shot",
                "Close Up",
                "Tracking Shot",
                "Slow Motion",
                "Handheld",
                "POV",
                "Overhead",
                "Macro",
                "Dutch Angle",
                "Screen Recording",
            ],
            default=["Wide Cinematic", "Close Up"],
        )

        music_style = st.selectbox(
            "🎵 Background Music",
            [
                "Cinematic",
                "Inspirational",
                "Epic",
                "Corporate",
                "Documentary",
                "News",
                "Electronic",
                "Lo-Fi",
                "Ambient",
                "No Music",
            ],
        )

    st.divider()

    # ==========================================================
    # ADVANCED PRODUCTION SETTINGS
    # ==========================================================

    st.subheader("⚙ Advanced Production Settings")

    adv_left, adv_right = st.columns(2)

    with adv_left:

        excitement_level = st.slider(
            "🔥 Excitement Level",
            1,
            10,
            8,
        )

        emotional_level = st.slider(
            "❤️ Emotional Depth",
            1,
            10,
            7,
        )

        visual_richness = st.slider(
            "🎨 Visual Richness",
            1,
            10,
            9,
        )

    with adv_right:

        cinematic_scale = st.slider(
            "🎥 Cinematic Scale",
            1,
            10,
            9,
        )

        suspense_level = st.slider(
            "😨 Suspense Level",
            1,
            10,
            6,
        )

        comedy_level = st.slider(
            "😂 Comedy Level",
            1,
            10,
            3,
        )

    # ==========================================================
    # STORYTELLING OPTIONS
    # Only visible for Storytelling videos
    # ==========================================================

    if content_type == "Storytelling":

        st.divider()

        st.subheader("📖 Storytelling Configuration")

        story_left, story_right = st.columns(2)

        with story_left:

            main_character = st.text_input(
                "🦸 Main Character",
                placeholder="Example: Tiny obsolete street sweeper robot named Barnaby",
            )

            character_personality = st.multiselect(
                "✨ Character Personality",
                [
                    "Curious",
                    "Brave",
                    "Funny",
                    "Kind",
                    "Shy",
                    "Lonely",
                    "Fearless",
                    "Hopeful",
                    "Stubborn",
                    "Intelligent",
                    "Creative",
                    "Emotional",
                    "Selfless",
                    "Optimistic",
                    "Sarcastic",
                ],
            )

            character_goal = st.text_input(
                "🎯 Character Goal",
                placeholder="Example: Wants to fly again",
            )

            character_fear = st.text_input(
                "😨 Biggest Fear",
                placeholder="Example: Being forgotten forever",
            )

            story_theme = st.selectbox(
                "🌎 Story Theme",
                [
                    "Hope",
                    "Freedom",
                    "Friendship",
                    "Sacrifice",
                    "Innovation",
                    "Adventure",
                    "Love",
                    "Loss",
                    "Dreams",
                    "Survival",
                    "Curiosity",
                    "Redemption",
                ],
            )

        with story_right:

            world_type = st.selectbox(
                "🌍 World Type",
                [
                    "Modern City",
                    "Cyberpunk",
                    "Solarpunk",
                    "Fantasy",
                    "Steampunk",
                    "Post Apocalyptic",
                    "Dystopian",
                    "Space Colony",
                    "Ancient Kingdom",
                    "Alien Planet",
                ],
            )

            conflict_type = st.selectbox(
                "⚔ Main Conflict",
                [
                    "Government",
                    "Nature",
                    "Artificial Intelligence",
                    "Monster",
                    "War",
                    "Internal",
                    "Survival",
                    "Mystery",
                    "Time",
                    "Family",
                ],
            )

            ending = st.selectbox(
                "🏁 Ending Style",
                [
                    "Triumphant",
                    "Hopeful",
                    "Emotional",
                    "Bittersweet",
                    "Mind Blowing",
                    "Unexpected Twist",
                    "Open Ending",
                    "Inspirational",
                ],
            )

            animation_style = st.selectbox(
                "🎨 Animation Style",
                [
                    "Pixar",
                    "Disney",
                    "DreamWorks",
                    "Anime",
                    "Ghibli",
                    "Unreal Engine 5",
                    "Photorealistic",
                    "Stylized CGI",
                ],
            )

            image_style = st.selectbox(
                "🖼 Image Generation Style",
                [
                    "Pixar",
                    "Disney",
                    "DreamWorks",
                    "Anime",
                    "Ghibli",
                    "Photorealistic",
                    "Stylized CGI",
                    "Concept Art",
                ],
            )

    else:

        # Default values for non-storytelling content

        main_character = ""
        character_personality = []
        character_goal = ""
        character_fear = ""
        story_theme = ""
        world_type = ""
        conflict_type = ""
        ending = ""
        animation_style = ""
        image_style = ""

    st.divider()

    # ==========================================================
    # PROJECT SUMMARY
    # ==========================================================

    st.info(
        f"""
### 📋 Production Summary

👥 **Audience:** {audience}

🎬 **Content Type:** {content_type}

🎭 **Tone:** {tone}

🎯 **Goal:** {goal}

⏱ **Duration:** {duration}

🎙 **Narration:** {voice_style}

🎨 **Visual Style:** {visual_style}

📷 **Camera Style:** {", ".join(camera_style) if camera_style else "Default"}

🎵 **Music Style:** {music_style}
"""
    )

    # ==========================================================
    # BUILD PLANNER CONFIG
    # ==========================================================

    planner_config = {

        "research": research,

        "audience": audience,

        "content_type": content_type,

        "tone": tone,

        "duration": duration,

        "goal": goal,

        "voice_style": voice_style,

        "visual_style": visual_style,

        "camera_style": camera_style,

        "music_style": music_style,

        "advanced": {

            "excitement_level": excitement_level,

            "visual_richness": visual_richness,

            "cinematic_scale": cinematic_scale,

            "emotional_level": emotional_level,

            "suspense_level": suspense_level,

            "comedy_level": comedy_level

        },

        "storytelling": {

            "main_character": main_character,

            "personality": character_personality,

            "goal": character_goal,

            "fear": character_fear,

            "theme": story_theme,

            "world_type": world_type,

            "conflict": conflict_type,

            "ending": ending,

            "animation_style": animation_style,

            "image_style": image_style

        }

    }

    # ==========================================================
    # GENERATE BUTTON
    # ==========================================================

    if st.button(
        "🚀 Generate Production Blueprint",
        use_container_width=True,
        type="primary",
    ):

        with st.spinner("🧠 AI is planning your production..."):

            try:

                story_plan = generate_story_plan(
                    planner_config
                )

            except Exception as e:

                st.error("❌ Failed to generate blueprint.")

                st.exception(e)

                return

        # ======================================================
        # Save Session
        # ======================================================

        save_story_plan(story_plan)

        # ======================================================
        # Save Database
        # ======================================================

        project_id = get_project_id()

        if project_id is not None:

            update_story_plan(
                project_id,
                story_plan
            )

            st.success(
                f"✅ Production Blueprint saved to Project #{project_id}"
            )

        else:

            st.warning(
                "Blueprint saved only in current session."
            )

        st.balloons()

        st.divider()
            # ==========================================================
    # BLUEPRINT RESULTS
    # ==========================================================

        st.divider()

        st.subheader("📊 Production Statistics")

        # ------------------------------------------------------
        # Calculate basic statistics
        # ------------------------------------------------------

        word_count = len(story_plan.split())

        scene_count = story_plan.lower().count("scene ")

        image_prompt_count = story_plan.lower().count(
            "image generation prompt"
        )

        video_prompt_count = story_plan.lower().count(
            "video generation prompt"
        )

        # ------------------------------------------------------
        # Statistics Cards
        # ------------------------------------------------------

        stat1, stat2, stat3, stat4 = st.columns(4)

        stat1.metric(
            "📝 Words",
            f"{word_count:,}"
        )

        stat2.metric(
            "🎬 Scenes",
            scene_count
        )

        stat3.metric(
            "🖼 Visual Prompts",
            image_prompt_count
        )

        stat4.metric(
            "🎥 Video Prompts",
            video_prompt_count
        )

        st.divider()

        # ======================================================
        # PRODUCTION BLUEPRINT
        # ======================================================

        st.subheader("🎬 Production Blueprint")

        st.success(
            "✅ Production blueprint generated successfully."
        )

        # ------------------------------------------------------
        # Main Blueprint Viewer
        # ------------------------------------------------------

        with st.expander(
            "📋 View Complete Production Blueprint",
            expanded=True
        ):

            st.markdown(story_plan)

        # ======================================================
        # RAW BLUEPRINT
        # ======================================================

        with st.expander(
            "🔍 View Raw Blueprint Text",
            expanded=False
        ):

            st.text_area(
                "Production Blueprint",
                value=story_plan,
                height=700,
                label_visibility="collapsed"
            )

        # ======================================================
        # DOWNLOAD
        # ======================================================

        st.divider()

        st.subheader("💾 Export Blueprint")

        download_col1, download_col2 = st.columns(2)

        with download_col1:

            st.download_button(
                "📄 Download Markdown",
                data=story_plan,
                file_name="production_blueprint.md",
                mime="text/markdown",
                use_container_width=True
            )

        with download_col2:

            st.download_button(
                "📝 Download Text",
                data=story_plan,
                file_name="production_blueprint.txt",
                mime="text/plain",
                use_container_width=True
            )