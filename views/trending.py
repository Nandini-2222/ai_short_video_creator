import streamlit as st

from agents.trending_agent import get_trending_topics
from database.session import save_topic


def show_trending():

    st.title("🔥 AI Trending Discovery")

    st.caption(
        "Discover today's hottest content ideas powered by Live Web Search + AI"
    )

    # ---------------------------------
    # Filters
    # ---------------------------------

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
                "Movies"
            ]
        )

    with col2:

        region = st.selectbox(
            "🌍 Region",
            [
                "Global",
                "India",
                "USA",
                "UK"
            ]
        )

    search = st.text_input(
        "🔍 Search Trending Topics"
    )

    # ---------------------------------
    # Refresh Button
    # ---------------------------------

    if st.button(
        "🔄 Refresh Live Trends",
        use_container_width=True
    ):

        with st.spinner("Fetching latest trends from the internet..."):

            st.session_state["trending_topics"] = get_trending_topics(
                category,
                region
            )

    # ---------------------------------
    # Show Topics
    # ---------------------------------

    topics = st.session_state.get("trending_topics", [])

    if not topics:
        st.info("Click **Refresh Live Trends** to load today's trending topics.")
        return

    # ---------------------------------
    # Statistics
    # ---------------------------------

    col1, col2 = st.columns(2)

    col1.metric(
        "🔥 Trending Topics",
        len(topics)
    )

    col2.metric(
        "📂 Selected Category",
        category
    )

    st.divider()

    # ---------------------------------
    # Topic Cards
    # ---------------------------------

    for i, topic in enumerate(topics):

        if search:

            if search.lower() not in topic["title"].lower():
                continue

        with st.container(border=True):

            st.subheader(f"🔥 {topic['title']}")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Trend Score",
                topic["score"]
            )

            c2.write(f"📂 **Category**\n\n{topic['category']}")

            c3.write(f"🎥 **Best Format**\n\n{topic['type']}")

            st.write("### 📰 Why it's Trending")

            st.info(topic["reason"])

            col4, col5 = st.columns(2)

            col4.write(
                f"**Difficulty:** {topic['difficulty']}"
            )

            col5.write(
                f"**Audience:** {topic['audience']}"
            )

            if st.button(
                "🚀 Research This Topic",
                key=f"research_{i}",
                use_container_width=True
            ):

                save_topic(topic["title"])

                st.success(
                    f"✅ '{topic['title']}' selected successfully!"
                )

                st.info(
                    "Now open the **Research** page. The topic is already filled in automatically."
                )