import streamlit as st

from agents.trending_agent import get_trending_topics
from database.session import save_topic


# ==========================================================
# HELPER: NORMALIZE TOPIC
# ==========================================================

def normalize_topic(topic):
    """
    Make the Trending UI compatible with both the old
    topic format and the new Google News + Qwen format.

    This prevents KeyError crashes when optional fields
    are missing.
    """

    if not isinstance(topic, dict):
        return {
            "title": "Untitled Topic",
            "score": 0,
            "category": "Technology",
            "type": "Video",
            "difficulty": "Medium",
            "audience": "General",
            "reason": "No reason available.",
            "evidence_status": "Unclear",
            "source": "",
            "published": "",
            "url": "",
            "description": "",
        }

    title = topic.get(
        "title",
        "Untitled Topic"
    )

    score = topic.get(
        "score",
        0
    )

    category = topic.get(
        "category",
        "Technology"
    )

    # ------------------------------------------------------
    # BEST FORMAT
    # ------------------------------------------------------

    topic_type = topic.get(
        "type"
    )

    if not topic_type:

        topic_type = "Explainer"

        title_lower = str(
            title
        ).lower()

        if any(
            word in title_lower
            for word in [
                "launch",
                "announces",
                "announced",
                "unveils",
                "reveals",
                "acquisition",
                "funding",
                "deal",
            ]
        ):
            topic_type = "News / Update"

        elif any(
            word in title_lower
            for word in [
                "how",
                "guide",
                "tutorial",
            ]
        ):
            topic_type = "How-To"

        elif any(
            word in title_lower
            for word in [
                "breakthrough",
                "discovery",
                "research",
                "technology",
            ]
        ):
            topic_type = "Explainer"

    # ------------------------------------------------------
    # DIFFICULTY
    # ------------------------------------------------------

    difficulty = topic.get(
        "difficulty",
        "Medium"
    )

    # ------------------------------------------------------
    # AUDIENCE
    # ------------------------------------------------------

    audience = topic.get(
        "audience",
        "Technology viewers"
    )

    # ------------------------------------------------------
    # REASON
    # ------------------------------------------------------

    reason = topic.get(
        "reason"
    )

    if not reason:

        reason = topic.get(
            "description"
        )

    if not reason:

        reason = (
            "Recent technology news "
            "with potential audience interest."
        )

    # ------------------------------------------------------
    # EVIDENCE
    # ------------------------------------------------------

    evidence_status = topic.get(
        "evidence_status"
    )

    if not evidence_status:

        evidence_status = topic.get(
            "evidence"
        )

    if not evidence_status:
        evidence_status = "Reported"

    # Normalize common values.
    if evidence_status == "N/A":
        evidence_status = "Reported"

    # ------------------------------------------------------
    # RETURN NORMALIZED TOPIC
    # ------------------------------------------------------

    normalized = dict(topic)

    normalized["title"] = title
    normalized["score"] = score
    normalized["category"] = category
    normalized["type"] = topic_type
    normalized["difficulty"] = difficulty
    normalized["audience"] = audience
    normalized["reason"] = reason
    normalized["evidence_status"] = evidence_status

    normalized["source"] = topic.get(
        "source",
        ""
    )

    normalized["published"] = topic.get(
        "published",
        ""
    )

    normalized["url"] = topic.get(
        "url",
        ""
    )

    normalized["description"] = topic.get(
        "description",
        ""
    )

    return normalized


# ==========================================================
# TRENDING PAGE
# ==========================================================

def show_trending():

    st.title(
        "🔥 AI Trending Discovery"
    )

    st.caption(
        "Discover today's hottest content ideas "
        "powered by Live Web Search + AI"
    )

    # ======================================================
    # FILTERS
    # ======================================================

    col1, col2 = st.columns(2)

    with col1:

        category = st.selectbox(
            "📂 Category",
            [
                "All",
                "AI",
                "Technology",
                "Programming",
                "Education",
                "Business",
                "Finance",
                "Gaming",
                "Science",
                "Movies",
            ],
        )

    with col2:

        region = st.selectbox(
            "🌍 Region",
            [
                "Global",
                "India",
                "USA",
                "UK",
            ],
        )

    # ======================================================
    # SEARCH
    # ======================================================

    search = st.text_input(
        "🔍 Search Trending Topics"
    )

    # ======================================================
    # REFRESH
    # ======================================================

    if st.button(
        "🔄 Refresh Live Trends",
        use_container_width=True,
    ):

        with st.spinner(
            "Fetching latest trends from the internet "
            "and analyzing them with Qwen..."
        ):

            try:

                topics = get_trending_topics(
                    category,
                    region,
                )

                # Normalize immediately.
                topics = [
                    normalize_topic(topic)
                    for topic in topics
                ]

                st.session_state[
                    "trending_topics"
                ] = topics

            except Exception as e:

                st.error(
                    f"Unable to load trending topics: {e}"
                )

                return

    # ======================================================
    # GET TOPICS
    # ======================================================

    topics = st.session_state.get(
        "trending_topics",
        [],
    )

    if not topics:

        st.info(
            "Click **Refresh Live Trends** to load "
            "today's trending topics."
        )

        return

    # Normalize topics already stored in session.
    topics = [
        normalize_topic(topic)
        for topic in topics
    ]

    # ======================================================
    # STATISTICS
    # ======================================================

    col1, col2 = st.columns(2)

    col1.metric(
        "🔥 Trending Topics",
        len(topics),
    )

    col2.metric(
        "📂 Selected Category",
        category,
    )

    st.divider()

    # ======================================================
    # TOPIC CARDS
    # ======================================================

    displayed_count = 0

    for i, topic in enumerate(topics):

        title = topic.get(
            "title",
            "Untitled Topic",
        )

        # --------------------------------------------------
        # SEARCH FILTER
        # --------------------------------------------------

        if search:

            search_text = search.lower()

            searchable_text = (
                f"{title} "
                f"{topic.get('description', '')} "
                f"{topic.get('source', '')}"
            ).lower()

            if search_text not in searchable_text:
                continue

        displayed_count += 1

        # --------------------------------------------------
        # TOPIC CONTAINER
        # --------------------------------------------------

        with st.container(border=True):

            # ==================================================
            # TITLE
            # ==================================================

            st.subheader(
                f"🔥 {title}"
            )

            # ==================================================
            # BASIC INFORMATION
            # ==================================================

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "AI Opportunity Score",
                topic.get(
                    "score",
                    0,
                ),
            )

            c2.write(
                "📂 **Category**\n\n"
                f"{topic.get('category', 'Technology')}"
            )

            c3.write(
                "🎥 **Best Format**\n\n"
                f"{topic.get('type', 'Explainer')}"
            )

            # ==================================================
            # WHY TRENDING
            # ==================================================

            st.write(
                "### 📰 Why It's Trending"
            )

            st.info(
                topic.get(
                    "reason",
                    "Recent technology news "
                    "with audience potential.",
                )
            )

            # ==================================================
            # EVIDENCE
            # ==================================================

            evidence_status = topic.get(
                "evidence_status",
                "Reported",
            )

            status_messages = {
                "Confirmed": "✅ Confirmed",
                "Reported": "📰 Reported",
                "Rumor": "⚠️ Rumor",
                "Speculation": "💭 Speculation",
                "Unclear": "❓ Unclear",
                "N/A": "📰 Reported",
            }

            display_status = status_messages.get(
                evidence_status,
                "📰 Reported",
            )

            st.write(
                f"**Evidence Status:** "
                f"{display_status}"
            )

            # ==================================================
            # SOURCE INFORMATION
            # ==================================================

            source = topic.get(
                "source",
                ""
            )

            published = topic.get(
                "published",
                ""
            )

            if source or published:

                source_text = "📰 **Source:** "

                if source:
                    source_text += source

                if published:
                    source_text += (
                        f"  \n📅 **Published:** {published}"
                    )

                st.caption(
                    source_text
                )

            # ==================================================
            # DESCRIPTION
            # ==================================================

            description = topic.get(
                "description",
                ""
            )

            if description:

                with st.expander(
                    "📄 News Details"
                ):

                    st.write(
                        description
                    )

            # ==================================================
            # DIFFICULTY + AUDIENCE
            # ==================================================

            col4, col5 = st.columns(2)

            col4.write(
                "**Difficulty:** "
                f"{topic.get('difficulty', 'Medium')}"
            )

            col5.write(
                "**Audience:** "
                f"{topic.get('audience', 'Technology viewers')}"
            )

            # ==================================================
            # OPEN SOURCE ARTICLE
            # ==================================================

            article_url = topic.get(
                "url",
                ""
            )

            if article_url:

                st.link_button(
                    "🔗 Open Source Article",
                    article_url,
                    use_container_width=True,
                )

            # ==================================================
            # RESEARCH BUTTON
            # ==================================================

            if st.button(
                "🚀 Research This Topic",
                key=f"research_{i}",
                use_container_width=True,
            ):

                try:

                    save_topic(
                        title
                    )

                except Exception as e:

                    st.warning(
                        f"Topic selected, but database save failed: {e}"
                    )

                # Store title.
                st.session_state[
                    "selected_topic"
                ] = title

                # Store complete topic.
                st.session_state[
                    "selected_trending_topic"
                ] = topic

                st.success(
                    f"✅ '{title}' "
                    "selected successfully!"
                )

                st.info(
                    "Now open the **Research** page. "
                    "The topic is already filled in automatically."
                )

    # ======================================================
    # SEARCH RESULT MESSAGE
    # ======================================================

    if search and displayed_count == 0:

        st.warning(
            f"No trending topics found matching "
            f"**{search}**."
        )