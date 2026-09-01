import time

from services.tavily_service import (
    search_research,
    format_research_sources,
)

from utils.ai_client import generate_research


# ==========================================================
# SETTINGS
# ==========================================================

MAX_SOURCES = 6

MAX_SOURCE_CONTENT = 700

MAX_AI_CANDIDATE_CHARS = 4500


# ==========================================================
# CLEAN TEXT
# ==========================================================

def clean_text(value):

    if not value:
        return ""

    return " ".join(
        str(value).split()
    ).strip()


# ==========================================================
# BUILD SEARCH QUERIES
# ==========================================================

def build_queries(topic):

    topic = clean_text(topic)

    return [
        topic,
        f"{topic} latest news",
        f"{topic} official announcement",
        f"{topic} facts",
    ]


# ==========================================================
# COLLECT WEB RESEARCH
# ==========================================================

def collect_research(topic):

    all_sources = []

    seen_urls = set()

    best_answer = ""

    queries = build_queries(
        topic
    )

    # ======================================================
    # RUN MULTIPLE SEARCHES
    # ======================================================

    for index, query in enumerate(
        queries,
        start=1,
    ):

        print(
            f"[RESEARCH] Tavily search "
            f"{index}/{len(queries)}"
        )

        try:

            result = search_research(
                query=query,
                max_results=6,
            )

        except Exception as e:

            print(
                f"[RESEARCH] Search failed: {e}"
            )

            continue

        # --------------------------------------------------
        # SAVE BEST TAVILY ANSWER
        # --------------------------------------------------

        if not best_answer:

            best_answer = clean_text(
                result.get(
                    "answer",
                    "",
                )
            )

        # --------------------------------------------------
        # COLLECT UNIQUE SOURCES
        # --------------------------------------------------

        for source in result.get(
            "sources",
            [],
        ):

            url = clean_text(
                source.get(
                    "url",
                    "",
                )
            )

            if not url:

                continue

            # Normalize URL for duplicate detection.
            normalized_url = (
                url
                .strip()
                .rstrip("/")
            )

            if normalized_url in seen_urls:

                continue

            seen_urls.add(
                normalized_url
            )

            # Keep source information.
            all_sources.append(
                source
            )

    # ======================================================
    # SORT BY SOURCE QUALITY
    # ======================================================

    all_sources.sort(
        key=lambda x: (
            float(
                x.get(
                    "quality_score",
                    0,
                ) or 0
            ),
            float(
                x.get(
                    "score",
                    0,
                ) or 0
            ),
        ),
        reverse=True,
    )

    # ======================================================
    # LIMIT SOURCES
    # ======================================================

    all_sources = all_sources[
        :MAX_SOURCES
    ]

    print(
        f"[RESEARCH] Unique sources: "
        f"{len(all_sources)}"
    )

    return {
        "answer": best_answer,
        "sources": all_sources,
    }


# ==========================================================
# BUILD COMPACT SOURCE DATA
# ==========================================================

def build_source_text(
    research_data
):

    sources = research_data.get(
        "sources",
        [],
    )

    blocks = []

    # ======================================================
    # SOURCE BLOCKS
    # ======================================================

    for index, source in enumerate(
        sources,
        start=1,
    ):

        title = clean_text(
            source.get(
                "title",
                "",
            )
        )

        url = clean_text(
            source.get(
                "url",
                "",
            )
        )

        domain = clean_text(
            source.get(
                "domain",
                "",
            )
        )

        content = clean_text(
            source.get(
                "content",
                "",
            )
        )

        content = content[
            :MAX_SOURCE_CONTENT
        ]

        quality_score = source.get(
            "quality_score",
            0,
        )

        blocks.append(
            f"SOURCE {index}\n"
            f"Domain: {domain}\n"
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Source Quality: {quality_score}\n"
            f"Content: {content}"
        )

    text = "\n\n".join(
        blocks
    )

    return text[
        :MAX_AI_CANDIDATE_CHARS
    ]


# ==========================================================
# BUILD AI PROMPT
# ==========================================================

def build_prompt(
    topic,
    research_data,
):

    source_text = build_source_text(
        research_data
    )

    answer = clean_text(
        research_data.get(
            "answer",
            "",
        )
    )

    prompt = f"""
You are a careful research assistant
for a YouTube creator.

RESEARCH TOPIC:
{topic}

Your job is to create a factual research
brief from the supplied web sources.

IMPORTANT SOURCE RULES:

- Use ONLY information supported by the supplied sources.
- Do NOT invent facts.
- Do NOT invent statistics.
- Do NOT invent dates.
- Do NOT invent quotes.
- Do NOT assume something is true because it sounds plausible.
- Do NOT turn rumors into facts.
- Do NOT turn estimates into confirmed numbers.
- If a claim is uncertain, explicitly say it is uncertain.
- If a source reports a rumor, label it as a rumor.
- If a source provides an estimate, label it as an estimate.
- Prefer official or primary sources when they are supplied.
- Prefer recent information when sources conflict.
- Do not use social-media posts as factual evidence.
- Do not write a video script.
- Do not exaggerate.
- Do not make unsupported predictions.

SOURCE ATTRIBUTION:

When an important fact comes from a specific source,
mention the source naturally.

Example:

"According to Rockstar Games, ..."

or:

"The New York Times reported that ..."

If the supplied sources do not establish a fact,
do not present it as a fact.

RETURN EXACTLY THESE SECTIONS:

### SUMMARY

Write 3-4 factual sentences summarizing
the topic and the most important developments.

### KEY FACTS

Provide exactly 5 numbered facts.

Each fact must be supported by the supplied sources.

If a fact is an estimate, rumor, or speculation,
label it clearly.

### LATEST

Write 3-4 sentences describing the latest
developments supported by the supplied sources.

Use dates when the sources provide them.

### WHY IT MATTERS

Write 3-4 sentences explaining why this topic
matters to viewers.

Separate factual information from analysis.

### VIDEO ANGLES

Provide exactly 5 useful YouTube video angles.

These should be based on the research.

Do not invent events or claims.

### SOURCES

List the strongest supplied sources.

For each source provide:

1. Title
   URL: URL

Use the supplied URLs exactly.

Do not create new URLs.

TAVILY SEARCH SUMMARY:

{answer}

WEB SOURCES:

{source_text}
"""

    return prompt


# ==========================================================
# DETERMINISTIC FALLBACK
# ==========================================================

def fallback_research(
    topic,
    research_data,
):

    sources = research_data.get(
        "sources",
        [],
    )

    answer = clean_text(
        research_data.get(
            "answer",
            "",
        )
    )

    lines = []

    # ======================================================
    # TITLE
    # ======================================================

    lines.append(
        "# Research Brief"
    )

    lines.append(
        f"\n## Topic\n{topic}"
    )

    # ======================================================
    # SUMMARY
    # ======================================================

    lines.append(
        "\n## Summary"
    )

    if answer:

        lines.append(
            answer
        )

    else:

        lines.append(
            "Recent web sources were found for "
            "this topic. The source information below "
            "can be used for further analysis."
        )

    # ======================================================
    # KEY SOURCES
    # ======================================================

    lines.append(
        "\n## Key Sources"
    )

    for index, source in enumerate(
        sources[:MAX_SOURCES],
        start=1,
    ):

        title = clean_text(
            source.get(
                "title",
                "",
            )
        )

        url = clean_text(
            source.get(
                "url",
                "",
            )
        )

        domain = clean_text(
            source.get(
                "domain",
                "",
            )
        )

        content = clean_text(
            source.get(
                "content",
                "",
            )
        )

        lines.append(
            f"\n{index}. {title}\n"
            f"Domain: {domain}\n"
            f"URL: {url}\n"
            f"Details: {content[:500]}"
        )

    # ======================================================
    # STATUS
    # ======================================================

    lines.append(
        "\n## Research Status\n"
        "Web research completed successfully. "
        "AI synthesis was unavailable, so the "
        "source-backed information is shown directly."
    )

    return "\n".join(
        lines
    )


# ==========================================================
# MAIN RESEARCH FUNCTION
# ==========================================================

def research_topic(
    topic
):

    start_time = time.time()

    topic = clean_text(
        topic
    )

    # ======================================================
    # VALIDATE TOPIC
    # ======================================================

    if not topic:

        return (
            "# Research Error\n\n"
            "No research topic was provided."
        )

    print(
        "\n"
        "[RESEARCH] Starting research..."
    )

    print(
        f"[RESEARCH] Topic: {topic}"
    )

    # ======================================================
    # WEB RESEARCH
    # ======================================================

    try:

        research_data = collect_research(
            topic
        )

    except Exception as e:

        print(
            f"[RESEARCH] Tavily failed: {e}"
        )

        return (
            "# Research Error\n\n"
            f"Web research failed: {e}"
        )

    # ======================================================
    # CHECK SOURCES
    # ======================================================

    sources = research_data.get(
        "sources",
        [],
    )

    if not sources:

        return (
            "# Research Error\n\n"
            "No usable sources were found."
        )

    print(
        f"[RESEARCH] Using "
        f"{len(sources)} web sources."
    )

    # ======================================================
    # BUILD AI PROMPT
    # ======================================================

    prompt = build_prompt(
        topic,
        research_data,
    )

    print(
        f"[RESEARCH] Prompt size: "
        f"{len(prompt):,} characters"
    )

    # ======================================================
    # GENERATE RESEARCH
    # ======================================================

    ai_start = time.time()

    try:

        print(
            "[RESEARCH] Sending source-grounded "
            "research to Qwen 3B..."
        )

        report = generate_research(
            prompt
        )

        elapsed = (
            time.time()
            - ai_start
        )

        print(
            f"[RESEARCH] Qwen generation took "
            f"{elapsed:.2f} seconds"
        )

    except Exception as e:

        elapsed = (
            time.time()
            - ai_start
        )

        print(
            f"[RESEARCH] Qwen failed after "
            f"{elapsed:.2f} seconds"
        )

        print(
            f"[RESEARCH] Error: {e}"
        )

        print(
            "[RESEARCH] Using deterministic "
            "research fallback."
        )

        return fallback_research(
            topic,
            research_data,
        )

    # ======================================================
    # VALIDATE AI RESPONSE
    # ======================================================

    if not report or not report.strip():

        print(
            "[RESEARCH] Empty Qwen response."
        )

        return fallback_research(
            topic,
            research_data,
        )

    report = report.strip()

    # ======================================================
    # TOTAL TIME
    # ======================================================

    total_time = (
        time.time()
        - start_time
    )

    print(
        f"[RESEARCH] Total research time: "
        f"{total_time:.2f} seconds"
    )

    return report


# ==========================================================
# COMPATIBILITY ALIAS
# ==========================================================

def get_research(
    topic
):

    return research_topic(
        topic
    )