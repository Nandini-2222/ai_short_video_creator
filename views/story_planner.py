"""
Story Planner UI (Streamlit view)

Router entry point:
    show_story_planner()

Important:
    Every newly generated Story Planner blueprint starts a fresh downstream
    pipeline state. Old Script / Voice / Thumbnail / Video artifacts are
    cleared from Streamlit session state so later pages cannot accidentally
    display content belonging to the previous topic.
"""

from __future__ import annotations

from typing import Any, Dict

import streamlit as st

from agents.story_planner_agent import generate_story_plan

try:
    from database.session import (
        get_research,
        save_story_plan,
        get_story_plan,
    )
except Exception:

    def get_research() -> Any:
        return st.session_state.get("research", "")

    def save_story_plan(bp: Any) -> None:
        st.session_state["story_plan"] = bp
        st.session_state["story_plan_data"] = bp

    def get_story_plan() -> Any:
        return st.session_state.get("story_plan")


# ============================================================================
# PRODUCTION CONFIGURATION
# ============================================================================

def _production_config(research: str) -> Dict[str, Any]:
    """Render controls and return exactly the values selected by the user."""

    st.subheader("🎛️ Production Configuration")

    col1, col2 = st.columns(2)

    # ------------------------------------------------------------------
    # Left column
    # ------------------------------------------------------------------

    with col1:

        content_type = st.selectbox(
            "Content Type",
            [
                "Documentary",
                "Explainer",
                "Educational",
                "News",
                "Review",
                "Story",
                "Character Story",
                "Short Film",
                "Storytelling",
                "Commentary",
                "Interview",
            ],
            index=0,
            key="story_content_type",
        )

        audience = st.selectbox(
            "Target Audience",
            [
                "General Viewers",
                "Kids",
                "Teens",
                "Movie Fans",
                "Professionals",
                "Students",
            ],
            index=0,
            key="story_target_audience",
        )

        duration = st.selectbox(
            "Video Length",
            [
                "30 Seconds",
                "60 Seconds",
                "90 Seconds",
                "3 Minutes",
                "5 Minutes",
            ],
            index=1,
            key="story_video_length",
        )

        goal = st.selectbox(
            "Primary Goal",
            [
                "Inform",
                "Educate",
                "Entertain",
                "Inspire",
                "Tell a Story",
                "Explain",
                "Persuade",
            ],
            index=0,
            key="story_primary_goal",
        )

    # ------------------------------------------------------------------
    # Right column
    # ------------------------------------------------------------------

    with col2:

        tone = st.selectbox(
            "Video Tone",
            [
                "Educational",
                "Professional",
                "Storytelling",
                "Casual",
                "Exciting",
                "Funny",
                "Inspirational",
                "Suspenseful",
                "Dramatic",
                "Cinematic",
            ],
            index=0,
            key="story_video_tone",
        )

        voice_style = st.selectbox(
            "Narration Style",
            [
                "Professional",
                "Conversational",
                "Storyteller",
                "Friendly",
                "Warm",
                "Energetic",
                "Calm",
                "Dramatic",
            ],
            index=0,
            key="story_narration_style",
        )

        visual_style = st.selectbox(
            "Visual Style",
            [
                "Cinematic",
                "Documentary",
                "Cartoon",
                "2D Animation",
                "3D Animation",
                "Realistic",
                "Minimalist",
                "Vibrant",
            ],
            index=0,
            key="story_visual_style",
        )

        music_style = st.selectbox(
            "Background Music",
            [
                "Cinematic",
                "Ambient",
                "Upbeat",
                "Tense",
                "None",
            ],
            index=0,
            key="story_music_style",
        )

    # ------------------------------------------------------------------
    # Camera
    # ------------------------------------------------------------------

    camera_style = st.multiselect(
        "Preferred Camera Style",
        [
            "Wide Cinematic",
            "Close Up",
            "Medium Shot",
            "Aerial",
            "Tracking Shot",
            "Handheld",
            "Static",
            "Over-the-Shoulder",
        ],
        default=[
            "Wide Cinematic",
            "Close Up",
        ],
        key="story_camera_style",
    )

    # ------------------------------------------------------------------
    # Advanced settings
    # ------------------------------------------------------------------

    with st.expander(
        "⚙️ Advanced Production Settings"
    ):

        a1, a2, a3 = st.columns(3)

        with a1:

            excitement = st.slider(
                "Excitement Level",
                0,
                10,
                8,
                key="story_excitement",
            )

            emotional = st.slider(
                "Emotional Depth",
                0,
                10,
                5,
                key="story_emotional",
            )

        with a2:

            visual_richness = st.slider(
                "Visual Richness",
                0,
                10,
                8,
                key="story_visual_richness",
            )

            cinematic_scale = st.slider(
                "Cinematic Scale",
                0,
                10,
                8,
                key="story_cinematic_scale",
            )

        with a3:

            suspense = st.slider(
                "Suspense Level",
                0,
                10,
                5,
                key="story_suspense",
            )

            comedy = st.slider(
                "Comedy Level",
                0,
                10,
                2,
                key="story_comedy",
            )

    # =========================================================================
    # STORY / CHARACTER CONFIGURATION
    # =========================================================================

    is_character_story = content_type in {
        "Story",
        "Character Story",
        "Short Film",
        "Storytelling",
    }

    main_character = ""
    theme = ""
    characters = []

    with st.expander(
        "📖 Storytelling Configuration",
        expanded=is_character_story,
    ):

        main_character = st.text_input(
            "Main Character",
            "",
            key="story_main_character",
            help=(
                "Enter the main character name for character-driven stories."
            ),
        )

        theme = st.text_input(
            "Story Theme",
            "",
            key="story_theme",
        )

        if is_character_story:

            st.markdown(
                "### 🎭 Cartoon / Character Setup"
            )

            character_count = st.selectbox(
                "Number of Characters",
                [1, 2, 3],
                index=0,
                key="story_character_count",
            )

            st.caption(
                "The same character identity, appearance and outfit are "
                "carried through every scene."
            )

            for number in range(
                1,
                character_count + 1,
            ):

                with st.container(border=True):

                    st.markdown(
                        f"**Character {number}**"
                    )

                    c1, c2 = st.columns(2)

                    with c1:

                        name = st.text_input(
                            "Name",
                            ""
                            if number > 1
                            else main_character,
                            key=f"story_character_{number}_name",
                        )

                        role = st.text_input(
                            "Role",
                            (
                                "Main character"
                                if number == 1
                                else "Friend / helper"
                            ),
                            key=f"story_character_{number}_role",
                        )

                        personality = st.text_input(
                            "Personality",
                            (
                                "Brave and curious"
                                if number == 1
                                else "Friendly and helpful"
                            ),
                            key=(
                                f"story_character_"
                                f"{number}_personality"
                            ),
                        )

                    with c2:

                        appearance = st.text_input(
                            "Appearance",
                            "Memorable cartoon design",
                            key=(
                                f"story_character_"
                                f"{number}_appearance"
                            ),
                        )

                        clothing = st.text_input(
                            "Clothing / Accessories",
                            "Consistent outfit",
                            key=(
                                f"story_character_"
                                f"{number}_clothing"
                            ),
                        )

                    if name.strip():

                        characters.append(
                            {
                                "name": name.strip(),
                                "role": role.strip(),
                                "personality": personality.strip(),
                                "appearance": appearance.strip(),
                                "clothing": clothing.strip(),
                            }
                        )

        else:

            st.caption(
                "Character setup appears when Story, Character Story, "
                "Short Film, or Storytelling is selected."
            )

    # =========================================================================
    # CURRENT TOPIC
    # =========================================================================

    topic = (
        st.session_state.get("topic", "")
        or st.session_state.get("research_topic", "")
        or st.session_state.get("video_topic", "")
    )

    topic = str(topic).strip()

    # =========================================================================
    # FINAL CONFIG SENT TO AGENT
    # =========================================================================

    return {
        "topic": topic,

        "research": research,

        "content_type": content_type,

        "audience": audience,

        "duration": duration,

        "goal": goal,

        "tone": tone,

        "voice_style": voice_style,

        "visual_style": visual_style,

        "music_style": music_style,

        "camera_style": camera_style,

        "advanced": {
            "excitement_level": excitement,
            "emotional_level": emotional,
            "visual_richness": visual_richness,
            "cinematic_scale": cinematic_scale,
            "suspense_level": suspense,
            "comedy_level": comedy,
        },

        "storytelling": {
            "main_character": main_character.strip(),
            "theme": theme.strip(),
            "characters": characters,
        },
    }


# ============================================================================
# IMPORTANT PIPELINE RESET
# ============================================================================

def _clear_downstream_state() -> None:
    """
    Start a fresh downstream pipeline for the newly generated blueprint.

    This prevents the following pages from displaying artifacts generated
    for the previous topic:

        Script Generator
        SEO
        Thumbnail
        Voice Creator
        Video Creator

    We intentionally DO NOT delete files from outputs/.
    Only the active Streamlit session artifacts are invalidated.
    """

    stale_keys = [
        # Script
        "generated_script",
        "script",
        "production_script",
        "final_script",

        # SEO
        "seo",

        # Thumbnail
        "thumbnail",
        "thumbnail_package",

        # Voice
        "voice",
        "voice_package",

        # Video
        "video",
        "video_package",
    ]

    for key in stale_keys:
        st.session_state.pop(
            key,
            None,
        )

    # Give this pipeline run a unique generation number.
    previous_id = st.session_state.get(
        "pipeline_generation_id",
        0,
    )

    try:
        previous_id = int(previous_id)
    except Exception:
        previous_id = 0

    st.session_state["pipeline_generation_id"] = (
        previous_id + 1
    )


# ============================================================================
# BLUEPRINT DISPLAY
# ============================================================================

def _render_blueprint(
    bp: Dict[str, Any]
) -> None:
    """Render a complete generated blueprint."""

    st.success(
        "✅ Production Blueprint generated."
    )

    # ------------------------------------------------------------------
    # Summary
    # ------------------------------------------------------------------

    st.subheader(
        "📋 Production Summary"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Content Type",
        bp.get(
            "content_type",
            "-",
        ),
    )

    c2.metric(
        "Audience",
        bp.get(
            "audience",
            "-",
        ),
    )

    c3.metric(
        "Duration",
        bp.get(
            "duration",
            "-",
        ),
    )

    c4.metric(
        "Scenes",
        len(
            bp.get(
                "scenes",
                [],
            )
        ),
    )

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------

    st.subheader(
        "📊 Production Statistics"
    )

    s1, s2, s3 = st.columns(3)

    research_used = bp.get(
        "research_used",
        [],
    )

    visual_prompts = bp.get(
        "visual_prompts",
        [],
    )

    video_prompts = bp.get(
        "video_prompts",
        [],
    )

    # Character stories are fictional.
    # They intentionally do not require factual research claims.
    if bp.get("story_mode"):

        s1.metric(
            "Research Claims",
            0,
        )

        st.caption(
            "Character Story mode: this story is generated from the "
            "character/theme configuration, so factual research claims "
            "are not required."
        )

    else:

        s1.metric(
            "Research Claims",
            len(research_used),
        )

    s2.metric(
        "Visual Prompts",
        len(visual_prompts),
    )

    s3.metric(
        "Video Prompts",
        len(video_prompts),
    )

    # ------------------------------------------------------------------
    # Character Bible
    # ------------------------------------------------------------------

    if bp.get("story_mode"):

        storytelling = bp.get(
            "storytelling",
            {},
        )

        st.markdown(
            "### 🎭 Character Bible"
        )

        character_bible = storytelling.get(
            "character_bible",
            "",
        )

        if character_bible:

            st.code(
                str(character_bible),
                language="text",
            )

        else:

            for character in storytelling.get(
                "characters",
                [],
            ):

                st.markdown(
                    f"**{character.get('name', '')}** — "
                    f"{character.get('role', '')}"
                )

                st.caption(
                    f"Appearance: "
                    f"{character.get('appearance', '')} · "
                    f"Clothing: "
                    f"{character.get('clothing', '')} · "
                    f"Personality: "
                    f"{character.get('personality', '')}"
                )

    # ------------------------------------------------------------------
    # Hook
    # ------------------------------------------------------------------

    st.markdown(
        "### 🎣 Hook"
    )

    st.info(
        bp.get(
            "hook",
            "",
        )
    )

    # ------------------------------------------------------------------
    # Story
    # ------------------------------------------------------------------

    st.markdown(
        "### 🎬 Story Overview"
    )

    st.write(
        bp.get(
            "story",
            "",
        )
    )

    # ------------------------------------------------------------------
    # Scenes
    # ------------------------------------------------------------------

    st.markdown(
        "### 🎞️ Production Blueprint"
    )

    scenes = bp.get(
        "scenes",
        [],
    )

    for scene in scenes:

        scene_number = scene.get(
            "scene_number",
            "?",
        )

        purpose = scene.get(
            "purpose",
            "Scene",
        )

        with st.expander(
            f"Scene {scene_number} — {purpose}",
            expanded=(
                scene_number == 1
            ),
        ):

            st.markdown(
                f"**Story Beat:** "
                f"{scene.get('story_beat', '')}"
            )

            st.markdown(
                f"**Information:** "
                f"{scene.get('information', '')}"
            )

            st.markdown(
                f"**Character:** "
                f"{scene.get('character', '')}"
            )

            st.markdown(
                f"**Character Action:** "
                f"{scene.get('character_action', '')}"
            )

            st.markdown(
                f"**Visual Direction:** "
                f"{scene.get('visual', '')}"
            )

            st.caption(
                f"Transition: "
                f"{scene.get('transition', '')} · "
                f"Role: "
                f"{scene.get('role', '-')}"
            )

            if scene.get(
                "visual_prompt"
            ):

                with st.expander(
                    "🖼️ Visual Prompt",
                    expanded=False,
                ):

                    st.code(
                        str(
                            scene[
                                "visual_prompt"
                            ]
                        ),
                        language="text",
                    )

            if scene.get(
                "video_prompt"
            ):

                with st.expander(
                    "🎥 Video Prompt",
                    expanded=False,
                ):

                    st.code(
                        str(
                            scene[
                                "video_prompt"
                            ]
                        ),
                        language="text",
                    )

    # ------------------------------------------------------------------
    # Ending
    # ------------------------------------------------------------------

    st.markdown(
        "### 🏁 Conclusion"
    )

    st.info(
        bp.get(
            "ending",
            "",
        )
    )

    # ------------------------------------------------------------------
    # Research claims
    # ------------------------------------------------------------------

    if not bp.get("story_mode"):

        with st.expander(
            "🔎 Research Used"
        ):

            for i, claim in enumerate(
                research_used,
                start=1,
            ):

                st.markdown(
                    f"{i}. {claim}"
                )


# ============================================================================
# MAIN PAGE
# ============================================================================

def show_story_planner() -> None:
    """Router entry point for the Story Planner page."""

    st.title(
        "🧭 Story Planner"
    )
    generation_mode = st.radio(
        "Production Mode",
        [
            "Original AI Video",
            "STEM Educational Animation",
        ],
        horizontal=True,
        key="story_production_mode",
    )

    st.session_state["active_production_mode"] = generation_mode

    if generation_mode == "STEM Educational Animation":

        from views.educational_story_planner import (
            render_educational_story_planner,
        )

        render_educational_story_planner()

        return

    # ------------------------------------------------------------------
    # Load current research
    # ------------------------------------------------------------------

    research = (
        st.session_state.get(
            "research_report"
        )
        or get_research()
        or st.session_state.get(
            "research",
            "",
        )
    )

    if not research or not str(
        research
    ).strip():

        st.warning(
            "No research found. Please run the "
            "**Research** step first, then come back here."
        )

        return

    # ------------------------------------------------------------------
    # Research preview
    # ------------------------------------------------------------------

    with st.expander(
        "📄 Loaded Research",
        expanded=False,
    ):

        st.text(
            str(research)[:4000]
        )

    # ------------------------------------------------------------------
    # Build current configuration
    # ------------------------------------------------------------------

    config = _production_config(
        str(research)
    )

    topic = config[
        "topic"
    ]

    if not topic:

        st.warning(
            "No current topic is available. Please select or enter the "
            "topic again in the previous step before generating the blueprint."
        )

        return

    st.info(
        f"Current topic: **{topic}**"
    )

    # ------------------------------------------------------------------
    # Debug / input visibility
    # ------------------------------------------------------------------

    with st.expander(
        "🔧 Current Planner Inputs",
        expanded=False,
    ):

        st.write(
            {
                "Topic": config[
                    "topic"
                ],

                "Content Type": config[
                    "content_type"
                ],

                "Target Audience": config[
                    "audience"
                ],

                "Video Length": config[
                    "duration"
                ],

                "Primary Goal": config[
                    "goal"
                ],

                "Video Tone": config[
                    "tone"
                ],

                "Narration Style": config[
                    "voice_style"
                ],

                "Visual Style": config[
                    "visual_style"
                ],

                "Background Music": config[
                    "music_style"
                ],

                "Camera Style": config[
                    "camera_style"
                ],

                "Main Character": config[
                    "storytelling"
                ].get(
                    "main_character",
                    "",
                ),

                "Story Theme": config[
                    "storytelling"
                ].get(
                    "theme",
                    "",
                ),

                "Characters": config[
                    "storytelling"
                ].get(
                    "characters",
                    [],
                ),
            }
        )

    # =========================================================================
    # GENERATE
    # =========================================================================

    if st.button(
        "🚀 Generate Production Blueprint",
        type="primary",
        key="generate_story_blueprint",
    ):

        try:

            # --------------------------------------------------------------
            # Generate
            # --------------------------------------------------------------

            blueprint = generate_story_plan(
                config
            )

            if not isinstance(
                blueprint,
                dict,
            ):

                raise ValueError(
                    "Story Planner returned an invalid blueprint."
                )

            if not blueprint.get(
                "topic"
            ):

                raise ValueError(
                    "Generated blueprint has no topic."
                )

            scenes = blueprint.get(
                "scenes",
                [],
            )

            if len(scenes) != 6:

                raise ValueError(
                    "Expected exactly 6 scenes, "
                    f"but received {len(scenes)}."
                )

            # --------------------------------------------------------------
            # Make generated topic authoritative
            # --------------------------------------------------------------

            generated_topic = str(
                blueprint[
                    "topic"
                ]
            ).strip()

            st.session_state[
                "topic"
            ] = generated_topic

            st.session_state[
                "research_topic"
            ] = generated_topic

            st.session_state[
                "video_topic"
            ] = generated_topic

            # --------------------------------------------------------------
            # CRITICAL FIX
            #
            # Clear ALL downstream state from previous project/topic.
            # --------------------------------------------------------------

            _clear_downstream_state()

            # --------------------------------------------------------------
            # Save new blueprint
            # --------------------------------------------------------------

            save_story_plan(
                blueprint
            )

            st.session_state[
                "story_plan"
            ] = blueprint

            st.session_state[
                "story_plan_data"
            ] = blueprint

            # --------------------------------------------------------------
            # Status
            # --------------------------------------------------------------

            st.success(
                f"Generated for: "
                f"**{blueprint.get('audience', '-')}** · "
                f"**{blueprint.get('content_type', '-')}** · "
                f"**{blueprint.get('duration', '-')}**"
            )

            st.success(
                f"Fresh project state created for: "
                f"**{generated_topic}**"
            )

            _render_blueprint(
                blueprint
            )

        except Exception as exc:

            st.error(
                f"Story Planner failed: {exc}"
            )

            st.exception(
                exc
            )

    # =========================================================================
    # EXISTING BLUEPRINT
    # =========================================================================

    else:

        existing = get_story_plan()

        if existing:

            st.caption(
                "Showing the last generated blueprint. "
                "Generate again after changing the topic or story settings."
            )

            _render_blueprint(
                existing
            )


# ============================================================================
# ROUTER COMPATIBILITY
# ============================================================================

def show() -> None:
    show_story_planner()


if __name__ == "__main__":
    show_story_planner()
