import streamlit as st


# ==========================================================
# SESSION STATE DEFAULTS
# ==========================================================

DEFAULTS = {
    # Current project input
    "topic": "",

    # Research output
    "research": "",

    # Story Planner output
    "story_plan": "",
    "story_blueprint": "",

    # Script Generator output
    "script": "",
    "generated_script": "",

    # Downstream outputs
    "seo": "",
    "thumbnail": "",
    "video": "",

    # Voice
    "voice": None,
    "voice_package": None,

    # Project
    "project_id": None,

    # Trending
    "selected_trending_topic": "",

    # Workflow
    "current_step": "Dashboard",
}


# ==========================================================
# INITIALIZE SESSION
# ==========================================================

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==========================================================
# GENERIC HELPERS
# ==========================================================

def save(key, value):
    st.session_state[key] = value


def load(key):
    return st.session_state.get(key)


# ==========================================================
# TOPIC
# ==========================================================

def save_topic(topic):
    topic = "" if topic is None else str(topic).strip()

    save("topic", topic)

    # Keep trending topic synchronized
    save("selected_trending_topic", topic)


def get_topic():
    return load("topic")


# ==========================================================
# RESEARCH
# ==========================================================

def save_research(research):
    save("research", research)


def get_research():
    return load("research")


# ==========================================================
# STORY PLAN
# ==========================================================

def save_story_plan(story_plan):
    """
    Save the NEW Story Planner result.

    This deliberately updates both keys because different
    parts of the application may use either name.
    """

    if story_plan is None:
        story_plan = ""

    save("story_plan", story_plan)
    save("story_blueprint", story_plan)


def get_story_plan():
    """
    Return the current Story Planner result.

    story_plan is the primary key.
    story_blueprint is a compatibility fallback.
    """

    story_plan = load("story_plan")

    if story_plan not in (None, "", [], {}):
        return story_plan

    return load("story_blueprint")


def get_story_blueprint():
    return get_story_plan()


# ==========================================================
# SCRIPT
# ==========================================================

def save_script(script):
    """
    Save the NEW generated script.

    Both script and generated_script are synchronized so
    Script Generator, Voice Creator, SEO and Video Creator
    cannot accidentally read different script versions.
    """

    if script is None:
        script = ""

    save("script", script)
    save("generated_script", script)


def get_script():
    """
    Return the current generated script.
    """

    script = load("generated_script")

    if script not in (None, "", [], {}):
        return script

    return load("script")


def get_generated_script():
    return get_script()


# ==========================================================
# SEO
# ==========================================================

def save_seo(seo):
    save("seo", seo)


def get_seo():
    return load("seo")


# ==========================================================
# THUMBNAIL
# ==========================================================

def save_thumbnail(thumbnail):
    save("thumbnail", thumbnail)


def get_thumbnail():
    return load("thumbnail")


# ==========================================================
# VIDEO
# ==========================================================

def save_video(video):
    save("video", video)


def get_video():
    return load("video")


# ==========================================================
# VOICE
# ==========================================================

def save_voice(voice):
    save("voice", voice)


def get_voice():
    return load("voice")


def save_voice_package(package):
    save("voice_package", package)


def get_voice_package():
    return load("voice_package")


# ==========================================================
# PROJECT ID
# ==========================================================

def save_project_id(project_id):
    save("project_id", project_id)


def get_project_id():
    return load("project_id")


# ==========================================================
# TRENDING TOPIC
# ==========================================================

def save_selected_trending_topic(topic):
    save("selected_trending_topic", topic)


def get_selected_trending_topic():
    return load("selected_trending_topic")


# ==========================================================
# CURRENT STEP
# ==========================================================

def set_current_step(step):
    save("current_step", step)


def get_current_step():
    return load("current_step")


# ==========================================================
# CLEAR DOWNSTREAM OUTPUTS
# ==========================================================

def clear_downstream():
    """
    Called whenever a NEW story/script is generated.

    Prevents old SEO, thumbnail, voice and video results
    from appearing with a new topic.
    """

    st.session_state["script"] = ""
    st.session_state["generated_script"] = ""

    st.session_state["seo"] = ""
    st.session_state["thumbnail"] = ""
    st.session_state["video"] = ""

    st.session_state["voice"] = None
    st.session_state["voice_package"] = None


# ==========================================================
# CLEAR SCRIPT + DOWNSTREAM
# ==========================================================

def clear_script_outputs():
    clear_downstream()


# ==========================================================
# RESET STORY WORKFLOW
# ==========================================================

def reset_story_workflow():
    """
    Clear everything from Story Planner onward.

    Useful when starting a completely new character story.
    """

    st.session_state["story_plan"] = ""
    st.session_state["story_blueprint"] = ""

    clear_downstream()


# ==========================================================
# RESET COMPLETE SESSION
# ==========================================================

def reset_session():
    """
    Reset the complete AI Creator Studio workflow.
    """

    for key, value in DEFAULTS.items():
        st.session_state[key] = value


# ==========================================================
# DEBUG HELPERS
# ==========================================================

def debug_session():
    """
    Print the important workflow values.
    """

    print("\n========== AI CREATOR SESSION DEBUG ==========")

    print("TOPIC:")
    print(st.session_state.get("topic"))

    print("\nSTORY PLAN:")
    print(st.session_state.get("story_plan"))

    print("\nSTORY BLUEPRINT:")
    print(st.session_state.get("story_blueprint"))

    print("\nSCRIPT:")
    script = st.session_state.get("script")
    print(script[:1000] if isinstance(script, str) else script)

    print("\nGENERATED SCRIPT:")
    generated = st.session_state.get("generated_script")
    print(
        generated[:1000]
        if isinstance(generated, str)
        else generated
    )

    print("\n==============================================\n")