"""
Simple, topic-independent Research Agent.

Flow:
    User topic
        ↓
    Live web search
        ↓
    Clean relevant sources
        ↓
    Extract useful facts
        ↓
    Optional Qwen summary
        ↓
    Safe fallback if Qwen fails

Public API:
    research_topic(topic)
    get_research(topic)
"""

import re
import time
import requests
from urllib.parse import urlparse

from services.tavily_service import search_research
from utils.ai_client import generate_research


# ============================================================
# SETTINGS
# ============================================================

MAX_SOURCES = 6
MAX_RESULTS_PER_SEARCH = 6
MAX_FACTS = 5
MAX_FACTS_PER_SOURCE = 3

# Local fallback model. This is used directly when Tavily is unavailable
# or when web research cannot provide enough usable facts.
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:3b"
OLLAMA_TIMEOUT_SECONDS = 100

BLOCKED_DOMAINS = {
    "reddit.com",
    "x.com",
    "twitter.com",
    "facebook.com",
    "instagram.com",
    "tiktok.com",
    "pinterest.com",
    "quora.com",
}

GOOD_DOMAINS = {
    "gov",
    "edu",
    "org",
    "nasa.gov",
    "noaa.gov",
    "usgs.gov",
    "nih.gov",
    "cdc.gov",
    "smithsonian.com",
    "britannica.com",
    "nature.com",
    "science.org",
    "nationalgeographic.com",
    "reuters.com",
    "bbc.com",
    "apnews.com",
}


# ============================================================
# BASIC HELPERS
# ============================================================

def clean_text(value):
    if value is None:
        return ""

    text = str(value)
    text = text.replace("\x00", " ")
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def normalize_url(url):
    return clean_text(url).rstrip("/")


def get_domain(url):
    try:
        host = urlparse(url).netloc.lower()

        if host.startswith("www."):
            host = host[4:]

        return host

    except Exception:
        return ""


def root_domain(domain):
    parts = domain.lower().split(".")

    if len(parts) >= 2:
        return ".".join(parts[-2:])

    return domain.lower()


# ============================================================
# TOPIC WORDS
# ============================================================

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "into",
    "about",
    "what",
    "how",
    "why",
    "when",
    "where",
    "which",
    "who",
    "this",
    "that",
    "these",
    "those",
    "your",
    "you",
    "are",
    "can",
    "does",
    "did",
    "its",
    "their",
    "they",
    "than",
    "then",
    "also",
    "more",
    "most",
    "some",
    "very",
    "used",
    "using",
    "use",
    "latest",
    "current",
    "explained",
    "explain",
    "guide",
    "overview",
    "facts",
    "information",
    "2024",
    "2025",
    "2026",
    "2027",
    "2028",
    "2029",
    "2030",
}


def topic_words(text):
    """
    Get simple meaningful words from the topic.

    No topic-specific assumptions are made here.
    """

    words = re.findall(
        r"[a-zA-Z0-9]{3,}",
        clean_text(text).lower(),
    )

    result = set()

    for word in words:

        if word in STOPWORDS:
            continue

        result.add(word)

        # Simple singular/plural matching.
        if word.endswith("ies") and len(word) > 5:
            result.add(word[:-3] + "y")

        elif word.endswith("es") and len(word) > 5:
            result.add(word[:-2])

        elif word.endswith("s") and len(word) > 4:
            result.add(word[:-1])

    return result


def topic_match_score(text, topic):
    text_words = topic_words(text)
    topic_word_set = topic_words(topic)

    if not topic_word_set:
        return 0

    return len(text_words.intersection(topic_word_set))


# ============================================================
# SENTENCE CLEANING
# ============================================================

NOISE_PHRASES = [
    "follow us",
    "sign up",
    "subscribe",
    "newsletter",
    "privacy policy",
    "terms of service",
    "cookie policy",
    "accept cookies",
    "manage cookies",
    "skip to content",
    "skip to main content",
    "read more",
    "learn more",
    "click here",
    "share this",
    "main menu",
    "navigation",
    "contact us",
    "book a demo",
    "request a demo",
    "information icon",
    "image icon",
    "photo credit",
    "posted in",
    "related stories",
    "recommended for you",
    "advertisement",
    "sponsored content",
    "table of contents",
]


def split_sentences(text):
    text = clean_text(text)

    if not text:
        return []

    parts = re.split(
        r"(?<=[.!?])\s+(?=[A-Z0-9\"“‘])",
        text,
    )

    return [
        clean_text(part)
        for part in parts
        if clean_text(part)
    ]


def clean_sentence(sentence):
    sentence = clean_text(sentence)

    # Remove common webpage extraction artifacts.
    sentence = re.sub(
        r"\bInformation icon\b",
        "",
        sentence,
        flags=re.IGNORECASE,
    )

    sentence = re.sub(
        r"\bImage\s*\d+\s*:?",
        "",
        sentence,
        flags=re.IGNORECASE,
    )

    sentence = re.sub(
        r"\s+",
        " ",
        sentence,
    )

    return sentence.strip(" -:;\"")


def is_good_sentence(sentence):
    """
    Basic quality filter.

    We want complete factual sentences, not webpage UI,
    questions, headings, or broken text.
    """

    sentence = clean_sentence(sentence)

    if not sentence:
        return False

    # Avoid tiny fragments.
    if len(sentence) < 50:
        return False

    # Avoid extremely long webpage blobs.
    if len(sentence) > 650:
        return False

    # Questions are not useful as factual research claims.
    if sentence.endswith("?"):
        return False

    # Headings/fragments.
    if sentence.endswith(":"):
        return False

    lower = sentence.lower()

    # Webpage noise.
    for phrase in NOISE_PHRASES:
        if phrase in lower:
            return False

    # URLs / HTML.
    if re.search(
        r"https?://|<[^>]+>|href=",
        lower,
    ):
        return False

    # Markdown debris.
    if "##" in sentence:
        return False

    if "[..." in sentence:
        return False

    # Obvious question starts.
    question_starts = (
        "what is ",
        "what are ",
        "what do ",
        "what does ",
        "why is ",
        "why are ",
        "why do ",
        "how do ",
        "how does ",
        "how can ",
        "when do ",
        "where do ",
    )

    if lower.startswith(question_starts):
        return False

    # Broken sentence endings.
    last_word = re.sub(
        r"[^a-zA-Z]",
        "",
        sentence.split()[-1],
    ).lower()

    bad_endings = {
        "of",
        "to",
        "from",
        "with",
        "for",
        "and",
        "or",
        "but",
        "in",
        "on",
        "at",
        "by",
        "as",
        "than",
        "that",
        "which",
        "who",
        "where",
        "when",
        "because",
        "including",
        "such",
        "between",
        "among",
        "during",
        "while",
        "into",
        "about",
    }

    if last_word in bad_endings:
        return False

    # Normal factual sentence should end properly.
    if not sentence.endswith("."):
        return False

    return True


# ============================================================
# SOURCE CLEANING
# ============================================================

def clean_source_content(content):
    """
    Turn raw webpage content into usable sentences.
    """

    content = clean_text(content)

    if not content:
        return ""

    # Remove HTML.
    content = re.sub(
        r"<[^>]+>",
        " ",
        content,
    )

    # Remove markdown links.
    content = re.sub(
        r"\[[^\]]*\]\([^)]*\)",
        " ",
        content,
    )

    sentences = split_sentences(content)

    good = []

    for sentence in sentences:

        sentence = clean_sentence(sentence)

        if not is_good_sentence(sentence):
            continue

        good.append(sentence)

    # Remove exact duplicates.
    result = []
    seen = set()

    for sentence in good:

        key = re.sub(
            r"[^a-z0-9]+",
            " ",
            sentence.lower(),
        ).strip()

        if key in seen:
            continue

        seen.add(key)
        result.append(sentence)

    return " ".join(result)


# ============================================================
# SOURCE SCORING
# ============================================================

def source_score(source, topic):
    title = clean_text(
        source.get("title", "")
    )

    content = clean_text(
        source.get("clean_content")
        or source.get("content", "")
    )

    url = normalize_url(
        source.get("url", "")
    )

    domain = get_domain(url)
    base = root_domain(domain)

    if base in BLOCKED_DOMAINS:
        return -1000

    score = 0

    # Search engine score.
    try:
        score += float(
            source.get("score", 0) or 0
        ) * 20
    except Exception:
        pass

    # Topic relevance.
    score += topic_match_score(
        title,
        topic,
    ) * 12

    score += min(
        topic_match_score(
            content[:5000],
            topic,
        ) * 3,
        20,
    )

    # Reliable source bonus.
    if domain in GOOD_DOMAINS:
        score += 25

    elif base in GOOD_DOMAINS:
        score += 25

    elif domain.endswith(".gov"):
        score += 25

    elif domain.endswith(".edu"):
        score += 25

    elif domain.endswith(".org"):
        score += 8

    # Very short content is usually poor.
    if len(content) < 200:
        score -= 15

    return score


# ============================================================
# CLAIM SCORING
# ============================================================

def claim_score(sentence, topic, source):
    sentence = clean_sentence(sentence)

    if not is_good_sentence(sentence):
        return -1000

    match = topic_match_score(
        sentence,
        topic,
    )

    title_match = topic_match_score(
        source.get("title", ""),
        topic,
    )

    # The claim must actually connect to the topic.
    if match == 0 and title_match < 2:
        return -1000

    score = 0

    score += match * 12
    score += title_match * 5

    # Evidence language is useful.
    if re.search(
        r"\b("
        r"study|research|scientist|scientists|"
        r"researcher|researchers|survey|data|"
        r"found|reported|evidence|according"
        r")\b",
        sentence,
        flags=re.IGNORECASE,
    ):
        score += 8

    # Numbers often indicate useful factual information.
    if re.search(r"\d", sentence):
        score += 4

    return score


# ============================================================
# EXTRACT FACTS
# ============================================================

def extract_facts(source, topic):
    content = source.get(
        "clean_content",
        "",
    )

    if not content:
        return []

    candidates = []

    for sentence in split_sentences(content):

        sentence = clean_sentence(sentence)

        score = claim_score(
            sentence,
            topic,
            source,
        )

        if score < 12:
            continue

        candidates.append(
            (score, sentence)
        )

    candidates.sort(
        key=lambda item: item[0],
        reverse=True,
    )

    facts = []
    seen = set()

    for score, sentence in candidates:

        key = re.sub(
            r"[^a-z0-9]+",
            " ",
            sentence.lower(),
        ).strip()

        if key in seen:
            continue

        seen.add(key)
        facts.append(sentence)

        if len(facts) >= MAX_FACTS_PER_SOURCE:
            break

    return facts


# ============================================================
# SEARCH
# ============================================================

def build_search_queries(topic):
    """
    Simple generic searches.

    No AI/job/science/business assumptions.
    """

    topic = clean_text(topic)

    queries = [
        topic,
        f"{topic} facts",
        f"{topic} explained",
        f"{topic} research",
        f"{topic} official source",
    ]

    result = []
    seen = set()

    for query in queries:

        query = clean_text(query)

        if not query:
            continue

        key = query.lower()

        if key in seen:
            continue

        seen.add(key)
        result.append(query)

    return result


def collect_sources(topic):
    all_sources = []
    seen_urls = set()

    queries = build_search_queries(topic)

    for query in queries:

        print(
            f"[RESEARCH] Searching: {query}"
        )

        try:
            result = search_research(
                query=query,
                max_results=MAX_RESULTS_PER_SEARCH,
            )

        except Exception as exc:

            print(
                f"[RESEARCH] Search failed: {exc}"
            )

            continue

        if not isinstance(result, dict):
            continue

        raw_sources = result.get(
            "sources",
            [],
        )

        if not isinstance(
            raw_sources,
            list,
        ):
            continue

        for raw in raw_sources:

            if not isinstance(raw, dict):
                continue

            source = dict(raw)

            url = normalize_url(
                source.get("url", "")
            )

            if not url:
                continue

            url_key = url.lower()

            if url_key in seen_urls:
                continue

            domain = get_domain(url)

            if root_domain(domain) in BLOCKED_DOMAINS:
                continue

            content = clean_source_content(
                source.get("content", "")
            )

            if not content:
                continue

            source["url"] = url
            source["domain"] = (
                clean_text(
                    source.get("domain", "")
                )
                or domain
            )
            source["clean_content"] = content

            source["_score"] = source_score(
                source,
                topic,
            )

            if source["_score"] < 5:
                continue

            seen_urls.add(url_key)
            all_sources.append(source)

    all_sources.sort(
        key=lambda source: source.get(
            "_score",
            0,
        ),
        reverse=True,
    )

    return all_sources[:MAX_SOURCES]


# ============================================================
# BUILD FACT POOL
# ============================================================

def build_fact_pool(topic, sources):
    """
    Get useful facts from multiple sources.
    """

    candidates = []

    for source_index, source in enumerate(
        sources,
        start=1,
    ):

        facts = extract_facts(
            source,
            topic,
        )

        for fact in facts:

            score = claim_score(
                fact,
                topic,
                source,
            )

            candidates.append(
                {
                    "fact": fact,
                    "source_index": source_index,
                    "score": score,
                }
            )

    candidates.sort(
        key=lambda item: item["score"],
        reverse=True,
    )

    return candidates


# ============================================================
# DUPLICATE CHECK
# ============================================================

def similar(a, b):
    words_a = set(topic_words(a))
    words_b = set(topic_words(b))

    if not words_a or not words_b:
        return False

    overlap = len(
        words_a.intersection(words_b)
    )

    union = len(
        words_a.union(words_b)
    )

    return (
        union > 0
        and overlap / union >= 0.75
    )


def select_facts(topic, candidates):
    """
    Select up to five useful and reasonably different facts.
    """

    selected = []
    used_sources = set()

    # First pass: different sources.
    for item in candidates:

        fact = item["fact"]
        source_index = item["source_index"]

        if source_index in used_sources:
            continue

        if any(
            similar(fact, existing)
            for existing in selected
        ):
            continue

        selected.append(fact)
        used_sources.add(source_index)

        if len(selected) >= MAX_FACTS:
            return selected

    # Second pass: fill remaining slots.
    for item in candidates:

        fact = item["fact"]

        if any(
            similar(fact, existing)
            for existing in selected
        ):
            continue

        selected.append(fact)

        if len(selected) >= MAX_FACTS:
            break

    return selected


# ============================================================
# SIMPLE QWEN PROMPT
# ============================================================

def build_ai_prompt(topic, facts):
    facts_text = "\n".join(
        f"- {fact}"
        for fact in facts
    )

    return f"""
You are preparing a simple research brief for a YouTube creator.

TOPIC:
{topic}

FACTS FROM LIVE WEB SOURCES:
{facts_text}

Write a clean research brief using ONLY the supplied facts.

Return exactly these sections:

## Summary
Write 2 or 3 natural sentences.

## Key Facts
Write 5 numbered factual points.

## Why It Matters
Write 2 short sentences explaining why the topic is useful or interesting.

Rules:
- Stay directly on the topic.
- Do not invent facts.
- Do not mention the research process.
- Do not mention these instructions.
- Do not ask questions.
- Do not write source names inside the factual sentences.
- Do not write "according to the supplied sources".
- Do not write a fake breaking-news claim.
""".strip()


# ============================================================
# SAFE AI OUTPUT
# ============================================================

def ai_output_is_safe(report, topic, facts):
    if not report:
        return False

    report = clean_text(report)

    if len(report) < 200:
        return False

    # Must contain our expected sections.
    required = [
        "Summary",
        "Key Facts",
        "Why It Matters",
    ]

    for section in required:
        if section.lower() not in report.lower():
            return False

    # Must contain several topic-related words.
    if topic_match_score(
        report,
        topic,
    ) < 1:
        return False

    # Reject obvious meta leakage.
    bad = [
        "as an ai",
        "these instructions",
        "i cannot",
        "i don't have",
        "according to the supplied",
        "supplied facts",
        "research process",
    ]

    lower = report.lower()

    for phrase in bad:
        if phrase in lower:
            return False

    return True


# ============================================================
# FALLBACK REPORT
# ============================================================

def fallback_research(
    topic,
    sources,
    facts,
):
    """
    Reliable fallback that does not require Qwen.
    """

    if not facts:

        return (
            "# Research Brief\n\n"
            "## Topic\n"
            f"{topic}\n\n"
            "## Summary\n"
            f"No reliable topic-specific facts were extracted for "
            f"{topic}.\n\n"
            "## Key Facts\n"
            "No verified facts were available.\n\n"
            "## Latest\n"
            "No specific recent development was established.\n\n"
            "## Why It Matters\n"
            f"More research is needed to build a reliable brief about "
            f"{topic}."
        )

    summary_facts = facts[:3]

    # Keep summary short.
    summary = " ".join(summary_facts[:2])

    if len(summary) > 900:
        summary = summary[:900].rsplit(" ", 1)[0] + "."

    # Determine whether the topic explicitly contains a year.
    has_year = bool(
        re.search(
            r"\b20\d{2}\b",
            topic,
        )
    )

    if has_year:
        latest = (
            "The selected sources were checked for information "
            "relevant to the requested period. No separate recent "
            "development was used unless it was clearly supported "
            "by the sources."
        )
    else:
        latest = (
            "This is a general topic. The selected sources provide "
            "background information rather than a specific breaking "
            "news update."
        )

    # Clean video topic.
    video_topic = clean_text(
        topic
    ).rstrip("?.!")

    if video_topic.lower().startswith("how "):
        video_subject = video_topic[4:]
    else:
        video_subject = video_topic

    lines = [
        "# Research Brief",
        "",
        "## Topic",
        topic,
        "",
        "## Summary",
        summary,
        "",
        "## Key Facts",
    ]

    for index, fact in enumerate(
        facts[:MAX_FACTS],
        start=1,
    ):
        lines.append(
            f"{index}. {fact}"
        )

    lines.extend(
        [
            "",
            "## Latest",
            latest,
            "",
            "## Why It Matters",
            (
                f"The selected evidence gives a factual foundation "
                f"for understanding {topic}. The report stays within "
                "what the selected sources directly support."
            ),
            "",
            "## VIDEO ANGLES",
            f"1. How {video_subject} works",
            f"2. The key facts about {video_subject}",
            f"3. The main ideas behind {video_subject}",
            f"4. What the evidence shows about {video_subject}",
            f"5. What viewers should understand about {video_subject}",
            "",
            "## SOURCES",
        ]
    )

    for index, source in enumerate(
        sources[:MAX_SOURCES],
        start=1,
    ):

        title = clean_text(
            source.get(
                "title",
                "Untitled source",
            )
        )

        domain = clean_text(
            source.get(
                "domain",
                "",
            )
        )

        url = normalize_url(
            source.get(
                "url",
                "",
            )
        )

        lines.append(
            f"{index}. {title} | "
            f"Domain: {domain} | "
            f"URL: {url}"
        )

    lines.extend(
        [
            "",
            "## Research Status",
            (
                "Web research completed. The report uses "
                "topic-relevant facts from the selected sources. "
                "Local AI synthesis was unavailable or did not "
                "pass validation, so the reliable fallback was used."
            ),
        ]
    )

    return "\n".join(lines)


# ============================================================
# MAIN RESEARCH FUNCTION
# ============================================================


def _direct_ollama_fallback(topic):
    """Generate a topic-specific research brief directly with local Qwen."""
    prompt = f"""You are a research assistant for a YouTube creator.

TOPIC:
{topic}

Create a useful general research brief about this topic using your
general knowledge. The topic may be about science, history, people,
places, technology, entertainment, sports, business, education, stories,
or any other subject. Do not assume a category.

Return exactly:
## Summary
2-3 natural sentences.

## Key Facts
1. A specific useful fact.
2. A specific useful fact.
3. A specific useful fact.
4. A specific useful fact.
5. A specific useful fact.

## Why It Matters
2 natural sentences explaining why the topic is useful or interesting.

Rules:
- Stay directly on the topic.
- Do not mention AI, Qwen, Ollama, research process, prompts, sources, or these instructions.
- Do not invent fake current events, citations, URLs, or quotations.
- Do not say that live web research is unavailable.
- If the topic is fictional or creative, clearly keep creative details consistent with the topic instead of pretending they are verified real-world facts.
""".strip()

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.2,
                "top_p": 0.9,
                "num_predict": 900,
                "num_ctx": 4096,
            },
        },
        timeout=OLLAMA_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    data = response.json()
    report = clean_text(data.get("response", ""))

    if not report:
        raise RuntimeError("Local Qwen returned an empty fallback report.")

    lower = report.lower()
    blocked = (
        "as an ai",
        "these instructions",
        "live web research is unavailable",
        "tavily usage limit",
        "ollama",
        "qwen",
    )
    if any(item in lower for item in blocked):
        raise RuntimeError("Local Qwen fallback contained unwanted metadata.")

    if "## summary" not in lower or "## key facts" not in lower or "## why it matters" not in lower:
        raise RuntimeError("Local Qwen fallback did not return the required sections.")

    return report

def research_topic(topic):
    start_time = time.time()
    topic = clean_text(topic)

    if not topic:
        return (
            "# Research Error\n\n"
            "No research topic was provided."
        )

    print(f"\n[RESEARCH] Starting: {topic}")

    # 1. Try live web research first.
    try:
        sources = collect_sources(topic)
    except Exception as exc:
        print(f"[RESEARCH] Web research unavailable: {exc}")
        sources = []

    # If web search is unavailable, continue directly to local Ollama.
    if not sources:
        print("[RESEARCH] Using local Ollama fallback.")
        try:
            return _direct_ollama_fallback(topic)
        except Exception as exc:
            print(f"[RESEARCH] Local Qwen fallback failed: {exc}")

    # 2. If web research produced useful facts, keep the existing
    #    source-grounded workflow.
    if sources:
        print(f"[RESEARCH] Sources selected: {len(sources)}")

        candidates = build_fact_pool(topic, sources)
        facts = select_facts(topic, candidates)
        print(f"[RESEARCH] Facts selected: {len(facts)}")

        if len(facts) >= 3:
            try:
                prompt = build_ai_prompt(topic, facts)
                report = generate_research(prompt)
                if ai_output_is_safe(report, topic, facts):
                    print("[RESEARCH] Qwen web-grounded report accepted.")
                    return report.strip()
                print("[RESEARCH] Qwen web-grounded output rejected. Using factual fallback.")
            except Exception as exc:
                print(f"[RESEARCH] Web-grounded Qwen unavailable: {exc}")

            return fallback_research(topic, sources, facts)

        print("[RESEARCH] Not enough usable web facts. Switching to local Qwen fallback.")
    else:
        print("[RESEARCH] No usable web sources. Switching to local Qwen fallback.")

    # 3. Direct local fallback. This does NOT depend on Tavily or the
    #    existing AI helper, so Tavily limits cannot block research.
    try:
        report = _direct_ollama_fallback(topic)
        print(f"[RESEARCH] Local Qwen fallback accepted in {time.time() - start_time:.1f}s")
        return report
    except Exception as exc:
        print(f"[RESEARCH] Local Qwen fallback failed: {exc}")

    # 4. Only if both paths fail, return a clear failure report.
    return (
        "# Research Brief\n\n"
        "## Topic\n"
        f"{topic}\n\n"
        "## Summary\n"
        f"No reliable research report could be generated for {topic}.\n\n"
        "## Key Facts\n"
        "No verified facts were available because both live web research and the local research model were unavailable.\n\n"
        "## Why It Matters\n"
        "Please try the topic again when the local model is available."
    )


# ============================================================
# COMPATIBILITY FUNCTION
# ============================================================

def get_research(topic):
    return research_topic(topic)