import json
import re
import time

from services.google_news import fetch_trending_news
from utils.ai_client import generate_trending


# ==========================================================
# SETTINGS
# ==========================================================

MAX_NEWS_RESULTS = 30
MAX_CANDIDATES = 20

# Only send a small number to Qwen.
MAX_QWEN_CANDIDATES = 6

# Final number of topics.
MAX_FINAL_TOPICS = 5


# ==========================================================
# GENERIC TITLES
# ==========================================================

GENERIC_TITLES = {
    "technology",
    "technology news",
    "tech news",
    "latest news",
    "latest technology news",
    "latest tech news",
    "technology and science news",
    "technology news and information",
    "tech news and information",
    "news",
    "newsletter",
    "newsroom",
    "press releases",
    "press release",
    "announcements",
    "investor relations",
    "about us",
    "contact us",
}


# ==========================================================
# GENERIC TITLE PHRASES
# ==========================================================

GENERIC_PHRASES = [
    "technology: latest",
    "technology news and information",
    "tech news |",
    "technology | latest news",
    "latest technology news",
    "latest tech news",
    "tech news, trends, reviews",
    "the latest in technology",
    "technology and science news",
    "top 100 tech news outlets",
    "top websites for the latest technology",
    "news & press releases",
    "press releases |",
    "technology trends report",
    "tech trends report",
]


# ==========================================================
# EVENT WORDS
# ==========================================================

EVENT_WORDS = [
    "launch",
    "launches",
    "launched",

    "announce",
    "announces",
    "announced",
    "announcement",

    "unveil",
    "unveils",
    "unveiled",

    "reveal",
    "reveals",
    "revealed",

    "acquire",
    "acquires",
    "acquired",
    "acquisition",

    "breakthrough",
    "discovery",
    "discovers",
    "discovered",

    "report",
    "reports",
    "reported",

    "deal",
    "partnership",
    "partners",

    "approved",
    "approval",

    "funding",
    "funded",

    "investment",
    "invests",
    "invested",

    "raises",
    "raised",

    "secures",
    "secured",

    "opens",
    "opened",

    "closes",
    "closed",

    "blocks",
    "blocked",

    "bans",
    "banned",

    "wins",
    "won",

    "fails",
    "failed",

    "crisis",
    "shutdown",

    "hacked",
    "hack",

    "attack",
    "attacks",

    "investigation",
    "investigates",
]


# ==========================================================
# TECHNOLOGY TERMS
# ==========================================================

TECH_TERMS = [
    "ai",
    "artificial intelligence",
    "machine learning",
    "generative ai",
    "agentic ai",

    "robot",
    "robots",
    "robotics",

    "nvidia",
    "microsoft",
    "google",
    "apple",
    "openai",
    "meta",
    "amazon",
    "tesla",

    "chip",
    "chips",
    "semiconductor",

    "quantum",

    "cybersecurity",
    "cyber attack",
    "hacked",

    "space",
    "satellite",
    "mars",
    "moon",
    "rocket",

    "startup",

    "technology",
    "tech",

    "science",

    "energy",
    "battery",

    "electric vehicle",
    "ev",

    "drone",

    "data center",
    "cloud",
]


# ==========================================================
# CLEAN TEXT
# ==========================================================

def _clean_text(value):

    if value is None:
        return ""

    text = str(value)

    text = text.replace(
        "\n",
        " "
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ==========================================================
# NORMALIZE TITLE
# ==========================================================

def _normalize_title(title):

    return re.sub(
        r"\s+",
        " ",
        _clean_text(title).lower()
    ).strip()


# ==========================================================
# GENERIC TITLE CHECK
# ==========================================================

def _is_generic_title(title):

    normalized = _normalize_title(
        title
    )

    if normalized in GENERIC_TITLES:
        return True

    for phrase in GENERIC_PHRASES:

        if phrase in normalized:
            return True

    return False


# ==========================================================
# EVERGREEN CHECK
# ==========================================================

def _is_evergreen(title):

    normalized = _normalize_title(
        title
    )

    evergreen = [
        "how to",
        "tutorial",
        "step by step",
        "guide to",
        "what is",
        "what are",
        "best websites",
        "top websites",
        "annual report",
        "technology trends",
        "emerging technologies",
        "future trends",
        "technology outlook",
    ]

    for phrase in evergreen:

        if normalized.startswith(phrase):
            return True

    return False


# ==========================================================
# VALID NEWS ITEM
# ==========================================================

def _is_valid_news_item(item):

    if not isinstance(item, dict):
        return False

    title = _clean_text(
        item.get("title")
    )

    if not title:
        return False

    if len(title) < 25:

        print(
            f"[TRENDING] Rejected short title: {title}"
        )

        return False

    if _is_generic_title(title):

        print(
            f"[TRENDING] Rejected generic: {title}"
        )

        return False

    return True


# ==========================================================
# SCORE
# ==========================================================

def _score_candidate(item):

    title = _clean_text(
        item.get("title")
    )

    description = _clean_text(
        item.get("description")
    )

    text = (
        title + " " +
        description
    ).lower()

    score = 45

    # Event relevance
    event_hits = sum(
        1
        for word in EVENT_WORDS
        if word in text
    )

    score += min(
        event_hits * 5,
        25
    )

    # Technology relevance
    tech_hits = sum(
        1
        for word in TECH_TERMS
        if word in text
    )

    score += min(
        tech_hits * 3,
        18
    )

    # Description quality
    if len(description) >= 120:
        score += 7

    elif len(description) >= 60:
        score += 4

    # Evergreen penalty
    if _is_evergreen(title):
        score -= 25

    # Very long titles
    if len(title) > 180:
        score -= 5

    # Reasonable YouTube headline length
    words = len(
        title.split()
    )

    if 7 <= words <= 22:
        score += 5

    return max(
        0,
        min(
            score,
            100
        )
    )


# ==========================================================
# PREPARE CANDIDATES
# ==========================================================

def _prepare_candidates(news_results):

    candidates = []

    seen_titles = set()

    for item in news_results:

        if not _is_valid_news_item(item):
            continue

        title = _clean_text(
            item.get("title")
        )

        normalized = _normalize_title(
            title
        )

        if normalized in seen_titles:
            continue

        seen_titles.add(
            normalized
        )

        candidate = {
            "title": title,

            "url": _clean_text(
                item.get("url")
            ),

            "source": _clean_text(
                item.get("source")
            ),

            "description": _clean_text(
                item.get("description")
            ),

            "published": _clean_text(
                item.get("published")
            ),
        }

        candidate["base_score"] = (
            _score_candidate(
                candidate
            )
        )

        candidates.append(
            candidate
        )

    candidates.sort(
        key=lambda x: x["base_score"],
        reverse=True
    )

    return candidates[
        :MAX_CANDIDATES
    ]


# ==========================================================
# QWEN DATA
# ==========================================================

def _build_qwen_data(candidates):

    selected = candidates[
        :MAX_QWEN_CANDIDATES
    ]

    lines = []

    for index, item in enumerate(
        selected,
        start=1
    ):

        description = item[
            "description"
        ]

        if len(description) > 120:

            description = (
                description[:120]
                .rstrip()
                + "..."
            )

        lines.append(
            f"ID {index}\n"
            f"TITLE: {item['title']}\n"
            f"SOURCE: {item['source']}\n"
            f"DESCRIPTION: {description}"
        )

    return (
        selected,
        "\n\n".join(lines)
    )


# ==========================================================
# PROMPT
# ==========================================================

def _build_prompt(
    candidate_text,
    category,
    region
):

    return f"""
Rank these REAL Google News stories for a YouTube
technology trending list.

Category: {category}
Region: {region}

STRICT RULES:

- Use ONLY the supplied IDs.
- NEVER invent a story.
- NEVER invent a title.
- NEVER change the supplied title.
- Do not create fictional OpenAI, Google, Microsoft,
  Nvidia or other events.
- Prefer major recent events.
- Prefer AI, robotics, chips, cybersecurity,
  quantum, space, startups, major tech companies,
  scientific breakthroughs and important technology news.
- Reject generic pages.
- Reject tutorials.
- Reject evergreen reports.
- Return at most 5 items.
- Return ONLY JSON.

Use this exact format:

[
  {{
    "id": 1,
    "score": 90,
    "reason": "Short reason."
  }}
]

NEWS:

{candidate_text}
""".strip()


# ==========================================================
# EXTRACT JSON
# ==========================================================

def _extract_json(text):

    if not text:
        return []

    text = str(text).strip()

    text = re.sub(
        r"```json",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = text.replace(
        "```",
        ""
    ).strip()

    start = text.find("[")
    end = text.rfind("]")

    if start == -1 or end == -1:
        return []

    json_text = text[
        start:end + 1
    ]

    try:

        result = json.loads(
            json_text
        )

    except Exception:

        return []

    if not isinstance(
        result,
        list
    ):
        return []

    return result


# ==========================================================
# VALIDATE QWEN
# ==========================================================

def _validate_qwen_results(
    results,
    candidates,
    category
):

    topics = []

    used_ids = set()

    for result in results:

        if not isinstance(
            result,
            dict
        ):
            continue

        try:

            candidate_id = int(
                result.get("id")
            )

        except (
            TypeError,
            ValueError
        ):

            continue

        if candidate_id in used_ids:
            continue

        if not (
            1 <= candidate_id <= len(candidates)
        ):
            continue

        used_ids.add(
            candidate_id
        )

        candidate = candidates[
            candidate_id - 1
        ]

        try:

            ai_score = int(
                result.get(
                    "score",
                    candidate["base_score"]
                )
            )

        except (
            TypeError,
            ValueError
        ):

            ai_score = candidate[
                "base_score"
            ]

        ai_score = max(
            0,
            min(
                ai_score,
                100
            )
        )

        # Blend AI and deterministic score.
        final_score = int(
            ai_score * 0.70
            +
            candidate["base_score"] * 0.30
        )

        reason = _clean_text(
            result.get("reason")
        )

        if not reason:

            reason = (
                "Recent technology news "
                "with strong audience relevance."
            )

        topics.append(
            {
                # IMPORTANT:
                # Always use the REAL Google News title.
                "title": candidate["title"],

                "url": candidate["url"],

                "source": candidate["source"],

                "published": candidate[
                    "published"
                ],

                "description": candidate[
                    "description"
                ],

                "score": final_score,

                "category": category,

                "evidence": "Reported",

                "reason": reason,
            }
        )

    topics.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return topics[
        :MAX_FINAL_TOPICS
    ]


# ==========================================================
# FALLBACK
# ==========================================================

def _fallback_topics(
    candidates,
    category
):

    print(
        "[TRENDING] Using deterministic fallback."
    )

    topics = []

    for candidate in candidates:

        if candidate["base_score"] < 50:
            continue

        topics.append(
            {
                "title": candidate["title"],

                "url": candidate["url"],

                "source": candidate["source"],

                "published": candidate[
                    "published"
                ],

                "description": candidate[
                    "description"
                ],

                "score": candidate[
                    "base_score"
                ],

                "category": category,

                "evidence": "Reported",

                "reason": (
                    "Recent technology news "
                    "selected by deterministic "
                    "trending ranking."
                ),
            }
        )

        if len(topics) >= MAX_FINAL_TOPICS:
            break

    return topics


# ==========================================================
# MAIN
# ==========================================================

def get_trending_topics(
    category="Technology",
    region="Global"
):

    pipeline_start = time.time()

    print(
        "\n[TRENDING] Starting trending topic discovery..."
    )

    # ======================================================
    # GOOGLE NEWS
    # ======================================================

    news_start = time.time()

    try:

        news_results = fetch_trending_news(
            category,
            region
        )

    except Exception as e:

        print(
            f"[TRENDING] News retrieval failed: {e}"
        )

        return []

    news_elapsed = (
        time.time() - news_start
    )

    print(
        f"[TRENDING] News retrieval took "
        f"{news_elapsed:.2f} seconds"
    )

    if not isinstance(
        news_results,
        list
    ):

        print(
            "[TRENDING] Invalid news response."
        )

        return []

    print(
        f"[TRENDING] News results received: "
        f"{len(news_results)}"
    )

    # ======================================================
    # FILTER
    # ======================================================

    candidates = _prepare_candidates(
        news_results
    )

    print(
        f"[TRENDING] Usable candidates: "
        f"{len(candidates)}"
    )

    if not candidates:

        print(
            "[TRENDING] No usable candidates."
        )

        return []

    # ======================================================
    # PREPARE SMALL QWEN INPUT
    # ======================================================

    qwen_candidates, candidate_text = (
        _build_qwen_data(
            candidates
        )
    )

    print(
        f"[TRENDING] Sending "
        f"{len(qwen_candidates)} "
        f"strong candidates to Qwen."
    )

    print(
        f"[TRENDING] Candidate data size: "
        f"{len(candidate_text):,} characters"
    )

    # ======================================================
    # PROMPT
    # ======================================================

    prompt = _build_prompt(
        candidate_text,
        category,
        region
    )

    print(
        f"[TRENDING] Qwen prompt size: "
        f"{len(prompt):,} characters"
    )

    # ======================================================
    # QWEN
    # ======================================================

    ai_start = time.time()

    try:

        print(
            "[TRENDING] Sending candidates to "
            "Trending Qwen..."
        )

        raw_response = generate_trending(
            prompt,
            retries=1
        )

    except Exception as e:

        ai_elapsed = (
            time.time() - ai_start
        )

        print(
            f"[TRENDING] Qwen failed after "
            f"{ai_elapsed:.2f} seconds"
        )

        print(
            f"[TRENDING] Error: {e}"
        )

        final_topics = _fallback_topics(
            candidates,
            category
        )

        total_elapsed = (
            time.time() - pipeline_start
        )

        print(
            f"[TRENDING] Final topics: "
            f"{len(final_topics)}"
        )

        print(
            f"[TRENDING] Total pipeline time: "
            f"{total_elapsed:.2f} seconds"
        )

        return final_topics

    ai_elapsed = (
        time.time() - ai_start
    )

    print(
        f"[TRENDING] Qwen generation took "
        f"{ai_elapsed:.2f} seconds"
    )

    # ======================================================
    # PARSE
    # ======================================================

    results = _extract_json(
        raw_response
    )

    if not results:

        print(
            "[TRENDING] Qwen returned invalid JSON."
        )

        final_topics = _fallback_topics(
            candidates,
            category
        )

    else:

        print(
            f"[TRENDING] Qwen returned "
            f"{len(results)} selections."
        )

        final_topics = _validate_qwen_results(
            results,
            qwen_candidates,
            category
        )

        # If Qwen gives too few valid results,
        # use the deterministic candidates to fill.
        if len(final_topics) < 3:

            print(
                "[TRENDING] Qwen returned too few "
                "valid topics. Using fallback ranking."
            )

            final_topics = _fallback_topics(
                candidates,
                category
            )

    # ======================================================
    # FINAL
    # ======================================================

    final_topics.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    final_topics = final_topics[
        :MAX_FINAL_TOPICS
    ]

    total_elapsed = (
        time.time() - pipeline_start
    )

    print(
        f"[TRENDING] Final topics: "
        f"{len(final_topics)}"
    )

    print(
        f"[TRENDING] Total pipeline time: "
        f"{total_elapsed:.2f} seconds"
    )

    return final_topics