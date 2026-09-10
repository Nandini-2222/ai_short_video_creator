import time
from urllib.parse import urlparse

from tavily import TavilyClient

from utils.config import TAVILY_API_KEY


# ==========================================================
# SETTINGS
# ==========================================================

MAX_RESULTS = 8

SEARCH_DEPTH = "advanced"

# Maximum characters retained from each source.
MAX_CONTENT_CHARS = 1800


# ==========================================================
# SOURCE QUALITY
# ==========================================================

# Domains that are generally useful for research.
HIGH_QUALITY_DOMAINS = {
    # Official / primary sources
    "openai.com",
    "blog.google",
    "google.com",
    "deepmind.google",
    "microsoft.com",
    "blogs.microsoft.com",
    "apple.com",
    "nvidia.com",
    "meta.com",
    "about.fb.com",
    "amazon.com",
    "aws.amazon.com",
    "github.com",
    "rockstargames.com",

    # Government / education
    "gov",
    "edu",

    # Major news / research organizations
    "reuters.com",
    "apnews.com",
    "bbc.com",
    "bbc.co.uk",
    "nytimes.com",
    "washingtonpost.com",
    "theguardian.com",
    "cnn.com",
    "cnbc.com",
    "bloomberg.com",
    "npr.org",
    "scientificamerican.com",
    "technologyreview.com",
    "wired.com",
    "arstechnica.com",

    # Academic / research
    "nature.com",
    "science.org",
    "sciencedirect.com",
    "springer.com",
    "ieee.org",
    "acm.org",
    "arxiv.org",
}


# Social platforms should not dominate research.
LOW_QUALITY_DOMAINS = {
    "facebook.com",
    "instagram.com",
    "threads.com",
    "linkedin.com",
    "x.com",
    "twitter.com",
    "youtube.com",
    "youtu.be",
    "tiktok.com",
    "reddit.com",
    "pinterest.com",
}


# Generic content farms / weak sources.
BLOCKED_DOMAINS = {
    "quora.com",
    "medium.com",
}


# ==========================================================
# TAVILY CLIENT
# ==========================================================

if not TAVILY_API_KEY:

    raise ValueError(
        "TAVILY_API_KEY is not configured."
    )


tavily = TavilyClient(
    api_key=TAVILY_API_KEY
)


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
# GET DOMAIN
# ==========================================================

def get_domain(url):

    try:

        parsed = urlparse(
            str(url)
        )

        domain = (
            parsed.netloc
            .lower()
            .replace("www.", "")
        )

        return domain

    except Exception:

        return ""


# ==========================================================
# DOMAIN MATCHING
# ==========================================================

def domain_matches(
    domain,
    known_domain,
):

    if not domain:
        return False

    if known_domain in {
        "gov",
        "edu",
    }:

        return (
            domain.endswith(
                f".{known_domain}"
            )
            or domain == known_domain
        )

    return (
        domain == known_domain
        or domain.endswith(
            "." + known_domain
        )
    )


# ==========================================================
# SOURCE QUALITY SCORE
# ==========================================================

def source_quality_score(
    url,
    tavily_score=0,
):

    domain = get_domain(
        url
    )

    if not domain:

        return -100

    # ------------------------------------------------------
    # BLOCKED
    # ------------------------------------------------------

    for blocked in BLOCKED_DOMAINS:

        if domain_matches(
            domain,
            blocked,
        ):

            return -100

    # ------------------------------------------------------
    # SOCIAL MEDIA
    # ------------------------------------------------------

    for social in LOW_QUALITY_DOMAINS:

        if domain_matches(
            domain,
            social,
        ):

            return -50

    # ------------------------------------------------------
    # HIGH QUALITY
    # ------------------------------------------------------

    quality_bonus = 0

    for trusted in HIGH_QUALITY_DOMAINS:

        if domain_matches(
            domain,
            trusted,
        ):

            quality_bonus = 30

            break

    # Tavily relevance score.
    try:

        tavily_score = float(
            tavily_score or 0
        )

    except Exception:

        tavily_score = 0

    return (
        tavily_score * 100
        + quality_bonus
    )


# ==========================================================
# RESEARCH SEARCH
# ==========================================================

def search_research(
    query,
    max_results=MAX_RESULTS,
):

    """
    Perform a focused Tavily search for the
    Research Agent.

    Sources are cleaned, scored and sorted so
    stronger sources are presented to the AI first.
    """

    if not query or not str(query).strip():

        raise ValueError(
            "Research query cannot be empty."
        )

    query = str(
        query
    ).strip()

    start_time = time.time()

    print(
        f"[TAVILY RESEARCH] Searching: {query}"
    )

    try:

        response = tavily.search(

            query=query,

            search_depth=SEARCH_DEPTH,

            max_results=max_results,

            include_answer=True,

            include_raw_content=False,
            include_images=False,
        )

    except Exception as e:

        print(
            "[TAVILY RESEARCH] "
            f"Search failed: {e}"
        )

        raise

    elapsed = (
        time.time()
        - start_time
    )

    print(
        "[TAVILY RESEARCH] "
        f"Completed in {elapsed:.2f} seconds"
    )

    answer = clean_text(
        response.get(
            "answer",
            "",
        )
    )

    sources = []

    rejected_social = 0
    rejected_blocked = 0

    # ======================================================
    # PROCESS RESULTS
    # ======================================================

    for item in response.get(
        "results",
        [],
    ):

        title = clean_text(
            item.get(
                "title",
                "",
            )
        )

        url = clean_text(
            item.get(
                "url",
                "",
            )
        )

        content = clean_text(
            item.get("content")
            or item.get("raw_content")
            or item.get("snippet")
            or item.get("description")
            or ""
        )

        tavily_score = item.get(
            "score",
            0,
        )

        if not title or not url:

            continue

        if not content:
            content = title

        domain = get_domain(
            url
        )

        # --------------------------------------------------
        # BLOCKED DOMAIN
        # --------------------------------------------------

        is_blocked = any(
            domain_matches(
                domain,
                blocked,
            )
            for blocked
            in BLOCKED_DOMAINS
        )

        if is_blocked:

            rejected_blocked += 1

            print(
                "[TAVILY RESEARCH] "
                f"Rejected blocked source: {domain}"
            )

            continue

        # --------------------------------------------------
        # SOCIAL SOURCE
        # --------------------------------------------------

        is_social = any(
            domain_matches(
                domain,
                social,
            )
            for social
            in LOW_QUALITY_DOMAINS
        )

        if is_social:

            rejected_social += 1

            print(
                "[TAVILY RESEARCH] "
                f"Rejected social source: {domain}"
            )

            continue

        quality_score = source_quality_score(
            url,
            tavily_score,
        )

        # Keep a valid search result even when Tavily did not return
        # page text. This prevents a good search result from disappearing
        # merely because the page extractor returned an empty snippet.
        sources.append(
            {
                "title": title,
                "url": url,
                "content": content[:MAX_CONTENT_CHARS],
                "score": tavily_score,
                "quality_score": quality_score,
                "domain": domain,
            }
        )

    # ======================================================
    # SORT BY SOURCE QUALITY
    # ======================================================

    sources.sort(
        key=lambda x: (
            x.get(
                "quality_score",
                0,
            ),
            x.get(
                "score",
                0,
            ),
        ),
        reverse=True,
    )

    # ======================================================
    # LIMIT RESULTS
    # ======================================================

    sources = sources[
        :max_results
    ]

    print(
        "[TAVILY RESEARCH] "
        f"Sources received: {len(sources)}"
    )

    print(
        "[TAVILY RESEARCH] "
        f"Rejected social sources: "
        f"{rejected_social}"
    )

    print(
        "[TAVILY RESEARCH] "
        f"Rejected blocked sources: "
        f"{rejected_blocked}"
    )

    # Show selected domains.
    if sources:

        print(
            "[TAVILY RESEARCH] "
            "Selected sources:"
        )

        for source in sources:

            print(
                "  - "
                f"{source['domain']}"
            )

    return {
        "query": query,
        "answer": answer,
        "sources": sources,
    }


# ==========================================================
# FORMAT RESEARCH SOURCES
# ==========================================================

def format_research_sources(
    research_data,
    max_content_chars=MAX_CONTENT_CHARS,
):

    """
    Convert Tavily results into compact text
    for the local Qwen model.
    """

    if not research_data:

        return ""

    answer = clean_text(
        research_data.get(
            "answer",
            "",
        )
    )

    sources = research_data.get(
        "sources",
        [],
    )

    blocks = []

    # ======================================================
    # TAVILY SUMMARY
    # ======================================================

    if answer:

        blocks.append(
            "TAVILY SEARCH SUMMARY:\n"
            + answer
        )

    # ======================================================
    # SOURCES
    # ======================================================

    for index, source in enumerate(
        sources,
        start=1,
    ):

        title = source.get(
            "title",
            "",
        )

        url = source.get(
            "url",
            "",
        )

        domain = source.get(
            "domain",
            "",
        )

        content = source.get(
            "content",
            "",
        )

        content = clean_text(
            content
        )

        content = content[
            :max_content_chars
        ]

        blocks.append(
            f"SOURCE {index}\n"
            f"Domain: {domain}\n"
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Content: {content}"
        )

    return "\n\n---\n\n".join(
        blocks
    )