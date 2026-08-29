import json

from services.tavily_trending import fetch_trending_topics
from utils.gemini_client import generate


def get_trending_topics(category="All", region="Global"):

    search = fetch_trending_topics(category, region)

    prompt = f"""
You are an expert YouTube Content Strategist.

Below is live web search data.

{search}

==================================================
YOUR TASK
==================================================

Analyze the live search results.

Select the TOP 10 trending topics that have the highest potential
for YouTube videos.

For each topic include:

- title
- score (1-100)
- category
- reason
- difficulty
- type
- audience

==================================================
OUTPUT FORMAT
==================================================

Return ONLY valid JSON.

Example:

[
  {{
    "title": "ChatGPT 6 Released",
    "score": 97,
    "category": "AI",
    "reason": "OpenAI released a major new model today.",
    "difficulty": "Easy",
    "type": "YouTube Shorts",
    "audience": "Students"
  }}
]

Do NOT include markdown.

Do NOT include explanations.

Return ONLY JSON.
"""

    result = generate(prompt)

    try:

        result = result.replace("```json", "")
        result = result.replace("```", "")
        result = result.strip()

        topics = json.loads(result)

    except Exception as e:

        print("JSON Parse Error:", e)
        print(result)

        topics = []

    return topics