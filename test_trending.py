from agents.trending_agent import get_trending_topics


print("=" * 60)
print("TRENDING AGENT TEST")
print("=" * 60)

print("\nStarting trending topic discovery...\n")

try:

    topics = get_trending_topics(
        "Technology",
        "Global"
    )

    print("\n" + "=" * 60)
    print("RESULT")
    print("=" * 60)

    print(
        f"\nTopics returned: {len(topics)}\n"
    )

    for i, topic in enumerate(
        topics,
        start=1
    ):

        print(
            f"{i}. {topic.get('title', 'N/A')}"
        )

        print(
            f"   Score: {topic.get('score', 'N/A')}"
        )

        print(
            f"   Category: {topic.get('category', 'N/A')}"
        )

        print(
            f"   Evidence: "
            f"{topic.get('evidence_status', 'N/A')}"
        )

        print(
            f"   Reason: "
            f"{topic.get('reason', 'N/A')}"
        )

        print()

except Exception as e:

    print(
        "\nTRENDING AGENT ERROR:"
    )

    print(e)