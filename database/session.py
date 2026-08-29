import streamlit as st


# ==========================================================
# SESSION STATE DEFAULTS
# ==========================================================

DEFAULTS = {
    "topic": "",
    "research": "",
    "story_plan": "",
    "script": "",
    "seo": "",
    "thumbnail": "",
    "video": "",
    "project_id": None,
    "selected_trending_topic": "",
    "current_step": "Dashboard",
}


# ==========================================================
# INITIALIZE SESSION
# ==========================================================

for key, value in DEFAULTS.items():
    st.session_state.setdefault(
        key,
        value
    )


# ==========================================================
# GENERIC HELPERS
# ==========================================================

def save(key, value):
    """
    Save a value into Streamlit session state.
    """

    st.session_state[key] = value


def load(key):
    """
    Load a value from Streamlit session state.
    """

    return st.session_state.get(key)


# ==========================================================
# TOPIC
# ==========================================================

def save_topic(topic):
    """
    Save the current project topic.

    Also keep selected_trending_topic synchronized
    when the topic comes from the Trending page.
    """

    save(
        "topic",
        topic
    )

    save(
        "selected_trending_topic",
        topic
    )


def get_topic():
    return load("topic")


# ==========================================================
# RESEARCH
# ==========================================================

def save_research(research):
    save(
        "research",
        research
    )


def get_research():
    return load("research")


# ==========================================================
# STORY PLAN
# ==========================================================

def save_story_plan(story_plan):
    save(
        "story_plan",
        story_plan
    )


def get_story_plan():
    return load("story_plan")


# ==========================================================
# SCRIPT
# ==========================================================

def save_script(script):
    save(
        "script",
        script
    )


def get_script():
    return load("script")


# ==========================================================
# SEO
# ==========================================================

def save_seo(seo):
    save(
        "seo",
        seo
    )


def get_seo():
    return load("seo")


# ==========================================================
# THUMBNAIL
# ==========================================================

def save_thumbnail(thumbnail):
    save(
        "thumbnail",
        thumbnail
    )


def get_thumbnail():
    return load("thumbnail")


# ==========================================================
# VIDEO
# ==========================================================

def save_video(video):
    save(
        "video",
        video
    )


def get_video():
    return load("video")


# ==========================================================
# PROJECT ID
# ==========================================================

def save_project_id(project_id):
    save(
        "project_id",
        project_id
    )


def get_project_id():
    return load("project_id")


# ==========================================================
# TRENDING TOPIC
# ==========================================================

def save_selected_trending_topic(topic):
    save(
        "selected_trending_topic",
        topic
    )


def get_selected_trending_topic():
    return load(
        "selected_trending_topic"
    )


# ==========================================================
# CURRENT STEP
# ==========================================================

def set_current_step(step):
    save(
        "current_step",
        step
    )


def get_current_step():
    return load(
        "current_step"
    )


# ==========================================================
# RESET SESSION
# ==========================================================

def reset_session():
    """
    Reset the complete AI Creator Studio workflow.
    """

    for key, value in DEFAULTS.items():

        st.session_state[key] = value