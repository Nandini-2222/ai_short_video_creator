import os
import re
from datetime import datetime, timezone

from dotenv import load_dotenv
from tavily import TavilyClient


# ==========================================================
# LOAD ENVIRONMENT
# ==========================================================

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError(
        "TAVILY_API_KEY is not configured. "
        "Check your .env file."
    )

client = TavilyClient(api_key=TAVILY_API_KEY)


# ==========================================================
# SETTINGS
# ==========================================================

MAX_RESULTS = 20

# Keep reasonably recent stories.
MAX_AGE_DAYS = 14

# Content limits.
MIN_CONTENT_LENGTH = 80
MAX_CONTENT_LENGTH = 800


# ==========================================================
# TEXT CLEANING
# ==========================================================

def clean_text(text):
    if text is None:
        return ""

    text = str(text)

    text = text.replace("\n", " ")
    text = text.replace("\r", " ")
    text = text.replace("\t", " ")

    text = re.sub(r"\s+", " ", text)

    return text.strip()


# ==========================================================
# DATE PARSING
# ==========================================================

def parse_published_date(value):
    if not value:
        return None

    value = clean_text(value)

    if not value:
        return None

    try:
        value = value.replace("Z", "+00:00")

        parsed = datetime.fromisoformat(value)

        if parsed.tzinfo is None:
            parsed = parsed.replace(
                tzinfo=timezone.utc
            )

        return parsed.astimezone(timezone.utc)

    except Exception:
        return None


# ==========================================================
# RECENCY CHECK
# ==========================================================

def is_recent(
    published_date,
    max_age_days=MAX_AGE_DAYS
):
    """
    If Tavily provides a valid publication date,
    reject stories older than MAX_AGE_DAYS.

    If no usable date exists, keep the result and
    let the content/event filters decide.
    """

    parsed_date = parse_published_date(
        published_date
    )

    if parsed_date is None:
        return True

    now = datetime.now(timezone.utc)

    age_days = (
        now - parsed_date
    ).total_seconds() / 86400

    # Reject future-dated content.
    if age_days < 0:
        return False

    return age_days <= max_age_days


# ==========================================================
# BAD TITLE FILTER
# ==========================================================

def is_bad_title(title):
    """
    Remove pages that are clearly not individual stories.

    IMPORTANT:
    Do not reject every page containing words like
    "technology", "AI", "news", etc.
    """

    title = clean_text(title).lower()

    if not title:
        return True

    if len(title) < 18:
        return True

    # ------------------------------------------------------
    # Exact generic pages
    # ------------------------------------------------------

    exact_titles = {
        "technology",
        "technology news",
        "tech news",
        "latest technology news",
        "latest tech news",
        "latest news",
        "science",
        "science news",
        "business",
        "business news",
        "finance",
        "finance news",
        "gaming",
        "gaming news",
        "entertainment",
        "entertainment news",
        "google news",
        "bloomberg tech",
        "wired",
        "instagram",
        "facebook",
        "youtube",
        "linkedin",
        "technology news and information",
    }

    if title in exact_titles:
        return True

    # ------------------------------------------------------
    # Clearly generic pages
    # ------------------------------------------------------

    bad_patterns = [
        "privacy policy",
        "cookie policy",
        "cookie notice",
        "terms of service",
        "terms and conditions",
        "accessibility statement",

        "investor relations",
        "annual report",
        "quarterly report",
        "financial report",

        "company overview",
        "company profile",
        "company information",

        "meet our team",
        "contact us",
        "about us",
        "careers",

        "press releases",
        "press release distribution",
        "news releases",

        "top 10 websites",
        "top 15 websites",
        "top 20 websites",
        "top 100 websites",

        "complete guide",
        "how to find",
        "how to create",
        "how to build",

        "weekly roundup",
        "weekly round-up",
        "news roundup",
        "news round-up",

        "podcast",
        "podcasts",

        "youtube channel",

        "technology trends",
        "tech trends",
        "emerging technologies",
        "future of technology",
        "future of tech",

        "trend report",
        "trend reports",
        "technology report",
        "tech report",
        "global tech report",

        "technology outlook",
        "tech outlook",

        "digital trends",
    ]

    for pattern in bad_patterns:
        if pattern in title:
            return True

    # ------------------------------------------------------
    # Navigation/category page patterns
    # ------------------------------------------------------

    if title.endswith(" | technology"):
        return True

    if title.endswith(" | tech"):
        return True

    if title.endswith(" - technology news"):
        return True

    if title.endswith(" - tech news"):
        return True

    return False


# ==========================================================
# BAD CONTENT FILTER
# ==========================================================

def is_bad_content(content):
    """
    Reject obvious navigation/corporate boilerplate.
    """

    content = clean_text(content).lower()

    if len(content) < MIN_CONTENT_LENGTH:
        return True

    blocked_phrases = [
        "welcome to our website",
        "welcome to the channel",
        "subscribe to see the latest videos",

        "meet our team",
        "our mission",
        "our products",
        "our services",

        "investor relations",
        "all rights reserved",

        "privacy policy",
        "cookie policy",
        "terms of service",

        "sign in",
        "log in",
    ]

    matches = 0

    for phrase in blocked_phrases:
        if phrase in content:
            matches += 1

    return matches >= 2


# ==========================================================
# EVENT SIGNAL
# ==========================================================

def has_event_signal(
    title,
    content
):
    """
    Check whether the result describes a concrete
    event/development.

    This is intentionally permissive.
    Qwen will perform the final semantic filtering.
    """

    text = clean_text(
        f"{title} {content}"
    ).lower()

    event_terms = [
        # Announcements
        "announced",
        "announces",
        "announcement",
        "revealed",
        "reveals",
        "unveiled",
        "confirmed",
        "introduced",

        # Launch/release
        "launch",
        "launches",
        "launched",
        "release",
        "released",
        "debut",
        "rolls out",
        "rolled out",
        "available",

        # Business
        "acquire",
        "acquires",
        "acquired",
        "acquisition",
        "merger",
        "merges",
        "partnership",
        "partners",
        "funding",
        "investment",
        "invests",
        "valuation",
        "deal",

        # Technology
        "breakthrough",
        "discovery",
        "discovered",
        "developed",
        "development",
        "update",
        "updated",
        "upgrade",
        "upgraded",

        # AI
        "artificial intelligence",
        "ai model",
        "ai system",
        "generative ai",
        "agentic ai",
        "language model",

        # Hardware
        "chip",
        "gpu",
        "processor",
        "semiconductor",
        "robot",
        "robotics",
        "smartphone",

        # Cybersecurity
        "hack",
        "hacked",
        "cyberattack",
        "cyber attack",
        "data breach",
        "security breach",
        "security incident",

        # Gaming
        "game",
        "gaming",
        "trailer",
        "remake",
        "sequel",
        "gameplay",

        # Entertainment
        "movie",
        "film",
        "series",
        "actor",
        "actress",

        # Science / space
        "mission",
        "rocket",
        "satellite",
        "spacecraft",
        "scientists",
        "researchers",
        "research",
        "discovery",
        "discovered",

        # Government / regulation
        "government",
        "regulator",
        "regulators",
        "regulation",
        "law",
        "bill",
        "policy",
    ]

    for term in event_terms:
        if term in text:
            return True

    return False


# ==========================================================
# GENERIC / EVERGREEN CONTENT FILTER
# ==========================================================

def is_generic_story(
    title,
    content
):
    """
    Reject content that looks like an evergreen article,
    report, directory, educational page, or company page.
    """

    text = clean_text(
        f"{title} {content}"
    ).lower()

    generic_patterns = [
        "comprehensive guide",
        "complete guide",
        "step-by-step",
        "how to",
        "what is",
        "everything you need to know",

        "top 10",
        "top 15",
        "top 20",
        "top 25",
        "top 50",
        "top 100",

        "annual report",
        "trend report",
        "technology outlook",
        "market outlook",
        "industry outlook",

        "digital news report",
        "ai index report",

        "our products",
        "our services",
        "our solutions",

        "subscribe to",
        "welcome to",

        "related articles",
    ]

    for pattern in generic_patterns:
        if pattern in text:
            return True

    return False


# ==========================================================
# CATEGORY RELEVANCE
# ==========================================================

def is_irrelevant_topic(
    title,
    content,
    category
):
    """
    Remove obviously unrelated subjects.

    This deliberately avoids over-filtering.
    """

    title = clean_text(title)
    content = clean_text(content)

    text = (
        f"{title} {content}"
    ).lower()

    category_lower = clean_text(
        category
    ).lower()

    # ------------------------------------------------------
    # Strongly unrelated subjects
    # ------------------------------------------------------

    if category_lower == "technology":
        unrelated_groups = [
            [
                "drug patent",
                "pharmaceutical patent",
                "patent litigation",
                "clinical trial",
                "drug approval",
                "drug development",
                "pharmaceutical company",
            ],
            [
                "real estate investing",
                "property investing",
                "mortgage rates",
            ],
            [
                "email marketing",
                "landing page",
                "seo strategy",
                "advertising campaign",
            ],
        ]

        for group in unrelated_groups:
            matches = sum(
                1
                for term in group
                if term in text
            )

            if matches >= 2:
                return True

    # ------------------------------------------------------
    # Category-specific keyword checks
    # ------------------------------------------------------

    keyword_map = {
        "ai": [
            "artificial intelligence",
            "ai",
            "machine learning",
            "generative ai",
            "ai model",
            "ai agent",
            "robotics",
        ],

        "technology": [
            "technology",
            "tech",
            "software",
            "hardware",
            "semiconductor",
            "chip",
            "gpu",
            "processor",
            "robot",
            "robotics",
            "cybersecurity",
            "cloud",
            "computer",
            "smartphone",
            "internet",
            "data center",
            "artificial intelligence",
            "ai",
        ],

        "programming": [
            "programming",
            "developer",
            "software",
            "python",
            "javascript",
            "github",
            "open source",
            "coding",
        ],

        "education": [
            "education",
            "school",
            "university",
            "student",
            "teacher",
            "learning",
        ],

        "business": [
            "business",
            "company",
            "startup",
            "acquisition",
            "merger",
            "funding",
            "investment",
            "market",
        ],

        "finance": [
            "finance",
            "stock",
            "market",
            "investment",
            "bank",
            "economy",
            "ipo",
            "earnings",
        ],

        "gaming": [
            "game",
            "gaming",
            "playstation",
            "xbox",
            "nintendo",
            "steam",
            "rockstar",
            "esports",
        ],

        "science": [
            "science",
            "scientist",
            "research",
            "discovery",
            "study",
            "experiment",
        ],

        "movies": [
            "movie",
            "film",
            "hollywood",
            "actor",
            "actress",
            "director",
            "box office",
        ],
    }

    if category_lower in keyword_map:

        keywords = keyword_map[
            category_lower
        ]

        matches = sum(
            1
            for keyword in keywords
            if keyword in text
        )

        # If there is absolutely no category relevance,
        # reject it.
        if matches == 0:
            return True

    return False


# ==========================================================
# QUERY BUILDER
# ==========================================================

def build_queries(
    category,
    region
):
    """
    Use multiple targeted searches instead of one broad query.

    This gives Tavily more actual events and fewer generic
    technology pages.
    """

    if category == "All":

        return [
            f"""
latest breaking news and major developments today
in {region} involving technology, AI, science,
business, gaming, entertainment or space.

Only find specific recent events.

Prioritize:
company announcements,
product launches,
new AI models,
major software releases,
cybersecurity incidents,
major acquisitions,
funding announcements,
important discoveries,
gaming announcements,
movie announcements,
space launches,
major government technology decisions.

Do NOT return:
technology homepages,
news category pages,
trend reports,
annual reports,
guides,
listicles,
podcasts,
YouTube channels,
social media pages,
company profile pages,
investor relations pages,
evergreen articles.
""",

            f"""
breaking technology and AI news today
in {region}.

Find individual news stories about events that
actually happened recently.

Look for:
new products,
AI model releases,
company announcements,
major updates,
cyber attacks,
acquisitions,
funding,
chip announcements,
robotics developments,
major technology deals.

Avoid generic technology pages and old articles.
""",

            f"""
latest major science, gaming, entertainment and
space news today in {region}.

Only return specific recent announcements,
launches, discoveries, releases or major events.

Avoid guides, reports, listicles, homepages,
roundups and evergreen content.
""",
        ]

    return [
        f"""
latest breaking {category} news today in {region}.

Find specific recent events and developments.

Prioritize:
announcements,
launches,
releases,
major updates,
acquisitions,
funding,
partnerships,
breakthroughs,
discoveries,
security incidents,
major public-interest events.

Return individual stories, not category pages.

Avoid:
reports,
guides,
listicles,
trend articles,
homepages,
roundups,
podcasts,
YouTube channels,
social media pages,
company profiles,
investor relations pages,
evergreen content.
""",

        f"""
latest important {category} developments
in {region} from the last several days.

Find real events that could become strong
YouTube news topics.

Focus on specific things that happened,
not general explanations or predictions.

Avoid generic news pages and old articles.
""",
    ]


# ==========================================================
# SEARCH ONE QUERY
# ==========================================================

def search_tavily(query):
    try:

        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=MAX_RESULTS,
            include_answer=False,
            include_raw_content=False,
            include_images=False,
        )

        if not isinstance(response, dict):
            return []

        results = response.get(
            "results",
            []
        )

        if not isinstance(results, list):
            return []

        return results

    except Exception as e:

        print(
            f"[TAVILY] Search failed: {e}"
        )

        return []


# ==========================================================
# MAIN FETCH FUNCTION
# ==========================================================

def fetch_trending_topics(
    category="All",
    region="Global"
):
    """
    Retrieve high-quality current web candidates.

    Tavily:
        retrieves current web information

    Python:
        filters, validates and deduplicates

    Qwen:
        performs final semantic ranking
    """

    queries = build_queries(
        category,
        region
    )

    all_results = []

    seen_urls = set()
    seen_titles = set()

    # ======================================================
    # RUN MULTIPLE SEARCHES
    # ======================================================

    for query_index, query in enumerate(
        queries,
        start=1
    ):

        print(
            f"[TAVILY] Running search "
            f"{query_index}/{len(queries)}..."
        )

        results = search_tavily(
            query
        )

        print(
            f"[TAVILY] Search {query_index} "
            f"returned {len(results)} results"
        )

        for item in results:

            if not isinstance(
                item,
                dict
            ):
                continue

            title = clean_text(
                item.get(
                    "title",
                    ""
                )
            )

            content = clean_text(
                item.get(
                    "content",
                    ""
                )
            )

            url = clean_text(
                item.get(
                    "url",
                    ""
                )
            )

            published_date = clean_text(
                item.get(
                    "published_date",
                    ""
                )
            )

            # ------------------------------------------------
            # Basic validation
            # ------------------------------------------------

            if not title:
                continue

            if not content:
                continue

            if len(content) < MIN_CONTENT_LENGTH:
                continue

            # ------------------------------------------------
            # Title filter
            # ------------------------------------------------

            if is_bad_title(title):

                print(
                    f"[TAVILY] Rejected title: {title}"
                )

                continue

            # ------------------------------------------------
            # Content filter
            # ------------------------------------------------

            if is_bad_content(content):

                print(
                    f"[TAVILY] Rejected content: {title}"
                )

                continue

            # ------------------------------------------------
            # Recency
            # ------------------------------------------------

            if not is_recent(
                published_date
            ):

                print(
                    f"[TAVILY] Rejected old result: "
                    f"{title}"
                )

                continue

            # ------------------------------------------------
            # Generic article filter
            # ------------------------------------------------

            if is_generic_story(
                title,
                content
            ):

                print(
                    f"[TAVILY] Rejected generic: "
                    f"{title}"
                )

                continue

            # ------------------------------------------------
            # Event filter
            # ------------------------------------------------

            if not has_event_signal(
                title,
                content
            ):

                print(
                    f"[TAVILY] Rejected non-event: "
                    f"{title}"
                )

                continue

            # ------------------------------------------------
            # Category relevance
            # ------------------------------------------------

            if is_irrelevant_topic(
                title,
                content,
                category
            ):

                print(
                    f"[TAVILY] Rejected irrelevant: "
                    f"{title}"
                )

                continue

            # ------------------------------------------------
            # URL duplicate
            # ------------------------------------------------

            if url:

                normalized_url = (
                    url.lower()
                    .rstrip("/")
                )

                if normalized_url in seen_urls:
                    continue

                seen_urls.add(
                    normalized_url
                )

            # ------------------------------------------------
            # Title duplicate
            # ------------------------------------------------

            normalized_title = re.sub(
                r"[^a-z0-9]+",
                " ",
                title.lower()
            ).strip()

            if normalized_title in seen_titles:
                continue

            seen_titles.add(
                normalized_title
            )

            # ------------------------------------------------
            # Compact content
            # ------------------------------------------------

            compact_content = content[
                :MAX_CONTENT_LENGTH
            ]

            if len(content) > MAX_CONTENT_LENGTH:

                compact_content = (
                    compact_content.rstrip()
                    + "..."
                )

            # ------------------------------------------------
            # Save candidate
            # ------------------------------------------------

            all_results.append(
                {
                    "title": title,
                    "content": compact_content,
                    "url": url,
                    "published_date": published_date,
                }
            )

    # ======================================================
    # LIMIT FINAL RESULTS
    # ======================================================

    filtered_results = all_results[
        :MAX_RESULTS
    ]

    # ======================================================
    # LOGGING
    # ======================================================

    print(
        f"[TAVILY] Combined usable results: "
        f"{len(all_results)}"
    )

    print(
        f"[TAVILY] Sending to Trending Agent: "
        f"{len(filtered_results)} candidates"
    )

    # ======================================================
    # RETURN
    # ======================================================

    return {
        "results": filtered_results
    }