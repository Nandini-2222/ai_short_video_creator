import json
import re

import streamlit as st

from agents.story_planner_agent import generate_story_plan

from database.session import (
    get_research,
    save_story_plan,
    get_project_id,
)

from database.database import update_story_plan


# ==========================================================
# HELPERS
# ==========================================================


def _value_to_text(value, level=0):
    """
    Convert Story Planner output into readable Markdown text.

    Supports:
        - string
        - dictionary
        - list
        - numbers
        - booleans
        - None
    """

    if value is None:
        return ""

    # ------------------------------------------------------
    # STRING
    # ------------------------------------------------------

    if isinstance(value, str):
        return value.strip()

    # ------------------------------------------------------
    # SIMPLE VALUES
    # ------------------------------------------------------

    if isinstance(value, (int, float, bool)):
        return str(value)

    # ------------------------------------------------------
    # LIST
    # ------------------------------------------------------

    if isinstance(value, list):

        parts = []

        for item in value:

            if item is None:
                continue

            if isinstance(item, dict):

                item_text = _dict_to_markdown(
                    item,
                    level=level,
                )

                if item_text:
                    parts.append(item_text)

            elif isinstance(item, list):

                item_text = _value_to_text(
                    item,
                    level=level,
                )

                if item_text:
                    parts.append(item_text)

            else:

                item_text = _value_to_text(
                    item,
                    level=level,
                )

                if item_text:
                    parts.append(
                        f"- {item_text}"
                    )

        return "\n\n".join(
            part
            for part in parts
            if part
        )

    # ------------------------------------------------------
    # DICTIONARY
    # ------------------------------------------------------

    if isinstance(value, dict):

        return _dict_to_markdown(
            value,
            level=level,
        )

    # ------------------------------------------------------
    # FINAL FALLBACK
    # ------------------------------------------------------

    try:

        return json.dumps(
            value,
            indent=2,
            ensure_ascii=False,
        )

    except Exception:

        return str(value)


def _dict_to_markdown(data, level=0):
    """
    Convert a dictionary returned by the Story Planner
    into readable Markdown.

    Nested dictionaries and lists are supported.
    """

    if not isinstance(data, dict):

        return _value_to_text(
            data,
            level=level,
        )

    parts = []

    for key, value in data.items():

        if value is None:
            continue

        title = (
            str(key)
            .replace("_", " ")
            .strip()
            .title()
        )

        # --------------------------------------------------
        # DICTIONARY
        # --------------------------------------------------

        if isinstance(value, dict):

            parts.append(
                f"### {title}"
            )

            nested = _dict_to_markdown(
                value,
                level=level + 1,
            )

            if nested:
                parts.append(nested)

        # --------------------------------------------------
        # LIST
        # --------------------------------------------------

        elif isinstance(value, list):

            parts.append(
                f"### {title}"
            )

            for item in value:

                if item is None:
                    continue

                if isinstance(item, dict):

                    item_text = _dict_to_markdown(
                        item,
                        level=level + 1,
                    )

                    if item_text:
                        parts.append(
                            item_text
                        )

                elif isinstance(item, list):

                    item_text = _value_to_text(
                        item,
                        level=level + 1,
                    )

                    if item_text:
                        parts.append(
                            item_text
                        )

                else:

                    item_text = _value_to_text(
                        item,
                        level=level + 1,
                    )

                    if item_text:
                        parts.append(
                            f"- {item_text}"
                        )

        # --------------------------------------------------
        # NORMAL VALUE
        # --------------------------------------------------

        else:

            text = _value_to_text(
                value,
                level=level + 1,
            )

            if text:

                parts.append(
                    f"**{title}:** {text}"
                )

    return "\n\n".join(
        part
        for part in parts
        if part
    )


def _get_current_topic(research):
    """
    Safely determine the current research topic.

    Priority:
        1. Explicit topic saved in session state
        2. Common topic/title session-state keys
        3. Topic inside research dictionary
        4. First useful research title
        5. Current Topic fallback

    This avoids requiring a get_topic() function that may
    not exist in database.session.
    """

    # ------------------------------------------------------
    # SESSION STATE KEYS
    # ------------------------------------------------------

    possible_keys = [
        "topic",
        "research_topic",
        "selected_topic",
        "current_topic",
        "selected_research_topic",
        "trending_topic",
        "research_title",
    ]

    for key in possible_keys:

        value = st.session_state.get(
            key
        )

        if isinstance(value, str):

            value = value.strip()

            if value:
                return value

    # ------------------------------------------------------
    # RESEARCH DICTIONARY
    # ------------------------------------------------------

    if isinstance(research, dict):

        for key in [
            "topic",
            "title",
            "name",
        ]:

            value = research.get(key)

            if isinstance(value, str):

                value = value.strip()

                if value:
                    return value

    # ------------------------------------------------------
    # RESEARCH STRING
    # ------------------------------------------------------

    if isinstance(research, str):

        text = research.strip()

        # Try Markdown heading.
        heading_match = re.search(
            r"(?im)^#\s+(?:research(?:\s+brief)?|topic)\s*:?\s*(.+)$",
            text,
        )

        if heading_match:

            title = heading_match.group(1).strip()

            if title:
                return title

    # ------------------------------------------------------
    # FALLBACK
    # ------------------------------------------------------

    return "Current Topic"


def _count_story_content(
    text,
    story_data=None,
):
    """
    Calculate safe production statistics.

    Structured Story Planner data is preferred over
    searching the rendered Markdown.
    """

    if text is None:
        text = ""

    text = str(text)

    # ------------------------------------------------------
    # WORD COUNT
    # ------------------------------------------------------

    words = len(
        text.split()
    )

    # ------------------------------------------------------
    # DEFAULT COUNTS
    # ------------------------------------------------------

    scene_count = 0
    image_prompt_count = 0
    video_prompt_count = 0

    # ------------------------------------------------------
    # STRUCTURED DATA
    # ------------------------------------------------------

    if isinstance(story_data, dict):

        scenes = story_data.get(
            "scenes",
            [],
        )

        if isinstance(scenes, list):

            scene_count = len(
                [
                    scene
                    for scene in scenes
                    if isinstance(scene, dict)
                    or scene
                ]
            )

            for scene in scenes:

                if not isinstance(scene, dict):
                    continue

                image_prompt = scene.get(
                    "image_generation_prompt"
                )

                video_prompt = scene.get(
                    "video_generation_prompt"
                )

                if image_prompt:
                    image_prompt_count += 1

                if video_prompt:
                    video_prompt_count += 1

        # --------------------------------------------------
        # OTHER POSSIBLE PROMPT LOCATIONS
        # --------------------------------------------------

        if image_prompt_count == 0:

            image_prompts = story_data.get(
                "image_prompts"
            )

            if isinstance(image_prompts, list):
                image_prompt_count = len(
                    image_prompts
                )

        if video_prompt_count == 0:

            video_prompts = story_data.get(
                "video_prompts"
            )

            if isinstance(video_prompts, list):
                video_prompt_count = len(
                    video_prompts
                )

    # ------------------------------------------------------
    # TEXT FALLBACK FOR SCENES
    # ------------------------------------------------------

    if scene_count == 0:

        scene_patterns = [
            r"\*\*scene:\*\*",
            r"\*\*scene\s+\d+",
            r"(?im)^scene\s+\d+\s*:",
            r"(?im)^scene\s+\d+\s*$",
        ]

        for pattern in scene_patterns:

            matches = re.findall(
                pattern,
                text,
            )

            if matches:

                scene_count = len(
                    matches
                )

                break

    # ------------------------------------------------------
    # TEXT FALLBACK FOR IMAGE PROMPTS
    # ------------------------------------------------------

    if image_prompt_count == 0:

        image_prompt_count = len(
            re.findall(
                r"image generation prompt",
                text,
                flags=re.IGNORECASE,
            )
        )

    # ------------------------------------------------------
    # TEXT FALLBACK FOR VIDEO PROMPTS
    # ------------------------------------------------------

    if video_prompt_count == 0:

        video_prompt_count = len(
            re.findall(
                r"video generation prompt",
                text,
                flags=re.IGNORECASE,
            )
        )

    return {
        "words": words,
        "scenes": scene_count,
        "image_prompts": image_prompt_count,
        "video_prompts": video_prompt_count,
    }


# ==========================================================
# STORY PLANNER PAGE
# ==========================================================


def show_story_planner():

    st.title(
        "🎬 AI Story Planner"
    )

    st.caption(
        "Transform research into a detailed production blueprint "
        "powered by local AI."
    )

    # ======================================================
    # LOAD RESEARCH
    # ======================================================

    research = get_research()

    if not research:

        st.warning(
            "⚠️ Please generate the Research report first."
        )

        return

    st.success(
        "✅ Research Loaded Successfully"
    )

    # ======================================================
    # PRODUCTION PIPELINE
    # ======================================================

    st.markdown(
        "### 📌 Production Pipeline"
    )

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

    # ======================================================
    # RESEARCH PREVIEW
    # ======================================================

    with st.expander(
        "📄 Research Summary",
        expanded=False,
    ):

        if isinstance(research, str):

            st.markdown(
                research
            )

        else:

            st.json(
                research
            )

    st.divider()

    # ======================================================
    # GET CURRENT TOPIC
    # ======================================================

    topic = _get_current_topic(
        research
    )

    # ======================================================
    # PRODUCTION CONFIGURATION
    # ======================================================

    st.subheader(
        "🎯 Production Configuration"
    )

    left, right = st.columns(2)

    # ======================================================
    # LEFT COLUMN
    # ======================================================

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

    # ======================================================
    # RIGHT COLUMN
    # ======================================================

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
            default=[
                "Wide Cinematic",
                "Close Up",
            ],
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

    # ======================================================
    # ADVANCED PRODUCTION SETTINGS
    # ======================================================

    st.subheader(
        "⚙️ Advanced Production Settings"
    )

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

    # ======================================================
    # STORYTELLING OPTIONS
    # ======================================================

    if content_type == "Storytelling":

        st.divider()

        st.subheader(
            "📖 Storytelling Configuration"
        )

        story_left, story_right = st.columns(2)

        with story_left:

            main_character = st.text_input(
                "🦸 Main Character",
                placeholder=(
                    "Example: Tiny obsolete street sweeper "
                    "robot named Barnaby"
                ),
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
                placeholder=(
                    "Example: Wants to fly again"
                ),
            )

            character_fear = st.text_input(
                "😨 Biggest Fear",
                placeholder=(
                    "Example: Being forgotten forever"
                ),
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
                "⚔️ Main Conflict",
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

            ending_style = st.selectbox(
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
                "🖼️ Image Generation Style",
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

        main_character = ""
        character_personality = []
        character_goal = ""
        character_fear = ""
        story_theme = ""
        world_type = ""
        conflict_type = ""
        ending_style = ""
        animation_style = ""
        image_style = ""

    st.divider()

    # ======================================================
    # PRODUCTION SUMMARY
    # ======================================================

    st.info(
        f"""
### 📋 Production Summary

📌 **Topic:** {topic}

👥 **Audience:** {audience}

🎬 **Content Type:** {content_type}

🎭 **Tone:** {tone}

🎯 **Goal:** {goal}

⏱ **Duration:** {duration}

🎙 **Narration:** {voice_style}

🎨 **Visual Style:** {visual_style}

📷 **Camera Style:** {
    ", ".join(camera_style)
    if camera_style
    else "Default"
}

🎵 **Music Style:** {music_style}
"""
    )

    # ======================================================
    # BUILD PLANNER CONFIG
    # ======================================================

    planner_config = {

        # IMPORTANT:
        # The topic was previously missing here.
        "topic": topic,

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

            "comedy_level": comedy_level,
        },

        "storytelling": {

            "main_character": main_character,

            "personality": character_personality,

            "goal": character_goal,

            "fear": character_fear,

            "theme": story_theme,

            "world_type": world_type,

            "conflict": conflict_type,

            "ending": ending_style,

            "animation_style": animation_style,

            "image_style": image_style,
        },
    }

    # ======================================================
    # GENERATE BUTTON
    # ======================================================

    if st.button(
        "🚀 Generate Production Blueprint",
        use_container_width=True,
        type="primary",
    ):

        with st.spinner(
            "🧠 AI is planning your production..."
        ):

            try:

                generated_plan = (
                    generate_story_plan(
                        planner_config
                    )
                )

            except Exception as e:

                st.error(
                    "❌ Failed to generate production blueprint."
                )

                st.exception(e)

                return

        # ==================================================
        # VALIDATE RESULT
        # ==================================================

        if generated_plan is None:

            st.error(
                "❌ Story Planner returned no result."
            )

            return

        # ==================================================
        # KEEP ORIGINAL STRUCTURED RESULT
        # ==================================================

        st.session_state[
            "story_plan_data"
        ] = generated_plan

        # ==================================================
        # CONVERT TO DISPLAY TEXT
        # ==================================================

        story_plan_text = _value_to_text(
            generated_plan
        )

        if not story_plan_text.strip():

            st.error(
                "❌ Story Planner returned an empty blueprint."
            )

            return

        st.session_state[
            "story_plan_text"
        ] = story_plan_text

        # ==================================================
        # SAVE SESSION
        # ==================================================

        try:

            save_story_plan(
                generated_plan
            )

        except Exception as e:

            st.warning(
                "⚠️ Blueprint generated, but session save failed."
            )

            st.caption(
                str(e)
            )

        # ==================================================
        # SAVE DATABASE
        # ==================================================

        project_id = get_project_id()

        if project_id is not None:

            try:

                update_story_plan(
                    project_id,
                    generated_plan,
                )

                st.success(
                    f"✅ Production Blueprint saved to "
                    f"Project #{project_id}"
                )

            except Exception as e:

                st.warning(
                    "⚠️ Blueprint generated, but database save failed."
                )

                st.caption(
                    str(e)
                )

        else:

            st.success(
                "✅ Production Blueprint generated successfully."
            )

            st.info(
                "Blueprint is currently saved in this session."
            )

    # ======================================================
    # GET GENERATED BLUEPRINT
    # ======================================================

    story_plan_data = st.session_state.get(
        "story_plan_data"
    )

    story_plan_text = st.session_state.get(
        "story_plan_text",
        "",
    )

    # ======================================================
    # NOTHING GENERATED YET
    # ======================================================

    if story_plan_data is None or not story_plan_text:

        return

    # ======================================================
    # BLUEPRINT RESULTS
    # ======================================================

    st.divider()

    st.subheader(
        "📊 Production Statistics"
    )

    # ======================================================
    # CALCULATE SAFE STATISTICS
    # ======================================================

    stats = _count_story_content(
        story_plan_text,
        story_plan_data,
    )

    word_count = stats[
        "words"
    ]

    scene_count = stats[
        "scenes"
    ]

    image_prompt_count = stats[
        "image_prompts"
    ]

    video_prompt_count = stats[
        "video_prompts"
    ]

    # ======================================================
    # STATISTICS CARDS
    # ======================================================

    stat1, stat2, stat3, stat4 = st.columns(4)

    stat1.metric(
        "📝 Words",
        f"{word_count:,}",
    )

    stat2.metric(
        "🎬 Scenes",
        scene_count,
    )

    stat3.metric(
        "🖼️ Visual Prompts",
        image_prompt_count,
    )

    stat4.metric(
        "🎥 Video Prompts",
        video_prompt_count,
    )

    st.divider()

    # ======================================================
    # PRODUCTION BLUEPRINT
    # ======================================================

    st.subheader(
        "🎬 Production Blueprint"
    )

    st.success(
        "✅ Production blueprint generated successfully."
    )

    # ======================================================
    # MAIN BLUEPRINT VIEWER
    # ======================================================

    with st.expander(
        "📋 View Complete Production Blueprint",
        expanded=True,
    ):

        st.markdown(
            story_plan_text
        )

    # ======================================================
    # RAW BLUEPRINT
    # ======================================================

    with st.expander(
        "🔍 View Raw Blueprint Text",
        expanded=False,
    ):

        st.text_area(
            "Production Blueprint",
            value=story_plan_text,
            height=700,
            label_visibility="collapsed",
        )

    # ======================================================
    # STRUCTURED DATA
    # ======================================================

    if isinstance(
        story_plan_data,
        dict,
    ):

        with st.expander(
            "🔧 View Structured AI Output",
            expanded=False,
        ):

            st.json(
                story_plan_data
            )

    # ======================================================
    # DOWNLOAD
    # ======================================================

    st.divider()

    st.subheader(
        "💾 Export Blueprint"
    )

    download_col1, download_col2 = st.columns(2)

    with download_col1:

        st.download_button(
            "📄 Download Markdown",
            data=story_plan_text,
            file_name="production_blueprint.md",
            mime="text/markdown",
            use_container_width=True,
        )

    with download_col2:

        st.download_button(
            "📝 Download Text",
            data=story_plan_text,
            file_name="production_blueprint.txt",
            mime="text/plain",
            use_container_width=True,
        )