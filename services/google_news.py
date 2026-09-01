import re
import time
import urllib.parse
import xml.etree.ElementTree as ET

import requests


# ==========================================================
# SETTINGS
# ==========================================================

REQUEST_TIMEOUT = 20

# Number of Google News results requested per search.
RESULTS_PER_SEARCH = 20

# Maximum headlines returned to the Trending Agent.
MAX_HEADLINES = 30


# ==========================================================
# CATEGORY SEARCH TERMS
# ==========================================================

CATEGORY_QUERIES = {
    "AI": [
        "artificial intelligence",
        "OpenAI",
        "AI models",
        "AI agents",
    ],
    "Technology": [
        "technology",
        "artificial intelligence",
        "technology companies",
        "new technology",
    ],
    "Programming": [
        "programming",
        "software development",
        "developer tools",
        "GitHub",
    ],
    "Education": [
        "education",
        "online learning",
        "universities",
        "education technology",
    ],
    "Business": [
        "business",
        "startups",
        "companies",
        "corporate news",
    ],
    "Finance": [
        "finance",
        "stock market",
        "investing",
        "financial markets",
    ],
    "Gaming": [
        "video games",
        "GTA 6",
        "PlayStation",
        "Xbox",
        "Nintendo",
    ],
    "Science": [
        "science",
        "scientific discovery",
        "research breakthrough",
        "space science",
    ],
    "Movies": [
        "movies",
        "Hollywood",
        "film",
        "Netflix",
    ],
    "Entertainment": [
        "entertainment",
        "celebrity",
        "music",
        "movies",
        "television",
    ],
}


# ==========================================================
# REGION SETTINGS
# ==========================================================

REGION_SETTINGS = {
    "Global": {
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
    },
    "USA": {
        "hl": "en-US",
        "gl": "US",
        "ceid": "US:en",
    },
    "UK": {
        "hl": "en-GB",
        "gl": "GB",
        "ceid": "GB:en",
    },
    "India": {
        "hl": "en-IN",
        "gl": "IN",
        "ceid": "IN:en",
    },
}


# ==========================================================
# TEXT CLEANING
# ==========================================================

def clean_text(text):
    """Remove unnecessary whitespace and HTML-like noise."""

    if not text:
        return ""

    text = str(text)

    # Remove HTML tags.
    text = re.sub(r"<[^>]+>", " ", text)

    # Decode common whitespace.
    text = text.replace("\xa0", " ")

    # Normalize whitespace.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==========================================================
# HEADLINE VALIDATION
# ==========================================================

def is_valid_headline(title):
    """
    Reject obvious non-news pages.

    This is deliberately conservative.
    We want real stories, not generic category pages.
    """

    if not title:
        return False

    title = clean_text(title)

    if len(title) < 20:
        return False

    if len(title) > 220:
        return False

    lower = title.lower()

    blocked_phrases = [
        "technology news",
        "tech news",
        "latest technology news",
        "latest tech news",
        "technology |",
        "tech |",
        "news homepage",
        "home page",
        "homepage",
        "news archive",
        "archives",
        "newsletter",
        "subscribe",
        "contact us",
        "about us",
        "careers",
        "privacy policy",
        "terms of service",
        "terms and conditions",
        "cookie policy",
        "investor relations",
        "press releases",
        "press release",
        "newsroom",
        "official website",
        "top 10 emerging technologies",
        "technology trends",
        "tech trends",
        "annual report",
        "global report",
    ]

    for phrase in blocked_phrases:
        if phrase in lower:
            return False

    # Reject titles that are clearly just navigation/category labels.
    generic_words = {
        "technology",
        "business",
        "finance",
        "gaming",
        "science",
        "movies",
        "entertainment",
        "programming",
        "education",
        "latest news",
        "breaking news",
    }

    if lower in generic_words:
        return False

    return True


# ==========================================================
# DUPLICATE DETECTION
# ==========================================================

def normalize_title(title):
    """Create a simple normalized title for duplicate detection."""

    title = clean_text(title).lower()

    title = re.sub(
        r"[^a-z0-9\s]",
        " ",
        title,
    )

    title = re.sub(
        r"\s+",
        " ",
        title,
    )

    return title.strip()


# ==========================================================
# GOOGLE NEWS URL
# ==========================================================

def build_google_news_url(
    query,
    region="Global",
):
    """Build a Google News RSS search URL."""

    settings = REGION_SETTINGS.get(
        region,
        REGION_SETTINGS["Global"],
    )

    encoded_query = urllib.parse.quote_plus(
        query
    )

    return (
        "https://news.google.com/rss/search?"
        f"q={encoded_query}"
        f"&hl={settings['hl']}"
        f"&gl={settings['gl']}"
        f"&ceid={settings['ceid']}"
    )


# ==========================================================
# FETCH ONE RSS SEARCH
# ==========================================================

def fetch_rss_search(
    query,
    region="Global",
):
    """Fetch and parse one Google News RSS search."""

    url = build_google_news_url(
        query,
        region,
    )

    response = requests.get(
        url,
        timeout=REQUEST_TIMEOUT,
        headers={
            "User-Agent": (
                "Mozilla/5.0 "
                "YouTubeCreatorStudio/1.0"
            )
        },
    )

    response.raise_for_status()

    root = ET.fromstring(
        response.content
    )

    items = []

    for item in root.findall(
        ".//item"
    ):

        title = clean_text(
            item.findtext(
                "title",
                default="",
            )
        )

        link = clean_text(
            item.findtext(
                "link",
                default="",
            )
        )

        pub_date = clean_text(
            item.findtext(
                "pubDate",
                default="",
            )
        )

        description = clean_text(
            item.findtext(
                "description",
                default="",
            )
        )

        source_element = item.find(
            "source"
        )

        source = ""

        if source_element is not None:
            source = clean_text(
                source_element.text or ""
            )

        if not title:
            continue

        if not is_valid_headline(
            title
        ):
            continue

        items.append(
            {
                "title": title,
                "url": link,
                "published": pub_date,
                "source": source,
                "description": description,
            }
        )

    return items


# ==========================================================
# MAIN GOOGLE NEWS FUNCTION
# ==========================================================

def fetch_trending_news(
    category="All",
    region="Global",
):
    """
    Retrieve recent news headlines from Google News RSS.

    Returns a list of clean news candidates.
    """

    start_time = time.time()

    print(
        "[NEWS] Starting Google News retrieval..."
    )

    # ------------------------------------------------------
    # Build queries
    # ------------------------------------------------------

    if category == "All":

        queries = [
            "latest breaking news",
            "latest technology news",
            "latest AI news",
            "latest gaming news",
            "latest entertainment news",
        ]

    else:

        queries = CATEGORY_QUERIES.get(
            category,
            [category],
        )

    all_items = []

    # ------------------------------------------------------
    # Run searches
    # ------------------------------------------------------

    for index, query in enumerate(
        queries
    ):

        if len(all_items) >= MAX_HEADLINES:
            break

        try:

            print(
                f"[NEWS] Search "
                f"{index + 1}/{len(queries)}: "
                f"{query}"
            )

            items = fetch_rss_search(
                query=query,
                region=region,
            )

            print(
                f"[NEWS] Received "
                f"{len(items)} headlines"
            )

            all_items.extend(
                items[:RESULTS_PER_SEARCH]
            )

        except Exception as e:

            print(
                f"[NEWS] Search failed "
                f"for '{query}': {e}"
            )

    # ------------------------------------------------------
    # Remove duplicates
    # ------------------------------------------------------

    unique_items = []

    seen_titles = set()
    seen_urls = set()

    for item in all_items:

        title = item.get(
            "title",
            "",
        )

        url = item.get(
            "url",
            "",
        )

        normalized = normalize_title(
            title
        )

        if not normalized:
            continue

        if normalized in seen_titles:
            continue

        if url and url in seen_urls:
            continue

        seen_titles.add(
            normalized
        )

        if url:
            seen_urls.add(
                url
            )

        unique_items.append(
            item
        )

        if len(unique_items) >= MAX_HEADLINES:
            break

    elapsed = (
        time.time() - start_time
    )

    print(
        f"[NEWS] Unique headlines: "
        f"{len(unique_items)}"
    )

    print(
        f"[NEWS] Retrieval completed in "
        f"{elapsed:.2f} seconds"
    )

    return unique_items