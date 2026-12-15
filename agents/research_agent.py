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
MAX_FACTS = 12
MAX_FACTS_PER_SOURCE = 6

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
    "brainly.in",
    "brainly.com",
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
    return clean_text(url).split("#", 1)[0].rstrip("/")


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
    from stem_engine.topic_normalization import concept_query
    topic_word_set = topic_words(concept_query(topic))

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
    sentence = re.sub(r"^(?:>\s*|\*\*|`)+", "", sentence).strip()
    sentence = re.sub(r"^(?:(?:\d{1,3}[.)]|[-•])\s+)+", "", sentence)
    sentence = re.sub(r"(?i)«\s*prev|next\s*»", "", sentence)
    sentence = re.sub(r"(?i)this page has been archived and is no longer updated", "", sentence)
    sentence = re.sub(r"(?i)^#\s*the basic idea\s+", "", sentence)
    # Remove known navigation boilerplate, not scientific content.
    sentence = re.sub(r"(?i)^#.*?part of a series on machine learning and data mining\s+", "", sentence)

    sentence = re.sub(r"^\d{1,2}\s+(?=[A-Z][a-z]+\s)", "", sentence)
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
    # BATCH7D12B: reject context-dependent and extraction debris.
    if re.match(r"(?i)^(?:those|these|such|the treatment|as a result|this means|it follows)\b", sentence):
        return False
    if re.search(r"(?i)\banswer\s*:|\bcollege credit topic\b|[—–]{3,}", sentence):
        return False
    # Reject heading-like prefixes and context-dependent fragments.
    if re.match(r"(?i)^(?:next|then|after that),?\s", sentence):
        return False
    if re.match(r"(?i)^(?:next,|then,|after that,|applications of|example of|examples of|this course|this article|these can be|those can be)\b", sentence):
        return False
    if sentence.startswith("#") or "encyclopedia of" in lower and "chapter" in lower:
        return False
    # Ambiguous strand-direction claims require review, not automatic rewriting.
    if "leading strand" in lower and "lagging strand" in lower and re.search(r"[35]\s*['’′]", sentence):
        return False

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

    # Prefer institutional and educational publishers, not arbitrary .org sites.
    if domain.endswith((".ac.uk", ".ac.in", ".edu.in", ".gov.in")) or any(domain == d or domain.endswith("." + d) for d in ("openstax.org", "khanacademy.org", "britannica.com", "nasa.gov", "ieee.org", "acm.org")):
        score += 20
    if domain.endswith(".wikipedia.org") or domain == "wikipedia.org":
        score -= 8
    # Very short content is usually poor.
    if len(content) < 200:
        score -= 15

    return score


# ============================================================
# CLAIM SCORING
# ============================================================

def _explicit_stage_claim(sentence, topic):
    from stem_engine.adaptive_scene_planner import extract_research_stages
    report = "## Summary\n" + sentence + "\n## Sources\nhttps://example.invalid\n## Research Status\nWeb research completed"
    return len(extract_research_stages({"topic": topic}, report)) >= 4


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

    if _explicit_stage_claim(sentence, topic):
        score += 100
    score += match * 12
    score += title_match * 5
    score += min(12, max(0, source_score(source, topic) / 10))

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
        score += 2

    # Numbers often indicate useful factual information.
    if re.search(r"\d", sentence):
        score += 1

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

    if re.search(r"\b(?:stages|steps|phases|process|workflow)\b", topic, re.I):
        queries.insert(0, f"{topic} main stages in order official educational source")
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
            _stats()["web_search_attempts"] += 1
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

        if len(all_sources) >= 3:
            ranked = sorted(all_sources, key=lambda x: x.get("_score", 0), reverse=True)[:MAX_SOURCES]
            selected = select_facts(topic, build_fact_pool(topic, ranked))
            if len(selected) >= 3:
                if not re.search(r"\b(?:stages|steps|phases|process|workflow)\b", topic, re.I) or any(_explicit_stage_claim(f, topic) for f in selected) or _stats()["web_search_attempts"] >= 2:
                    break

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
    from difflib import SequenceMatcher
    def norm(x):
        return re.findall(r"\w+", x.casefold())
    aa, bb = norm(a), norm(b)
    if not aa or not bb:
        return False
    # Preserve potentially distinct numerical or negated claims.
    if re.findall(r"\d+(?:\.\d+)?", a) != re.findall(r"\d+(?:\.\d+)?", b):
        return False
    if aa == bb:
        return True
    neg = {"not", "no", "never", "without", "only"}
    if set(aa) & neg != set(bb) & neg:
        return False
    x, y = topic_words(a), topic_words(b)
    return (SequenceMatcher(None, aa, bb).ratio() >= .86 or
            bool(x and y and len(x & y)/len(x | y) >= .72))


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

def fallback_research(topic, sources, facts):
    subject = re.sub(r"(?i)^(?:explain|describe|introduce|what is|what are|introduction to)\s+", "", clean_text(topic)).rstrip("?.!") or topic
    from stem_engine.topic_normalization import concept_query
    subject = concept_query(topic) or subject
    facts = [clean_sentence(f) for f in facts if is_good_sentence(f)][:MAX_FACTS]
    # Summary uses one evidence sentence; remaining facts are not repeated.
    summary = facts[0] if facts else "Insufficient usable evidence was extracted."
    lines = ["# Research Brief", "", "## Topic", topic, "", "## Summary", summary, "", "## Key Facts"]
    for i, fact in enumerate(facts[1:], 1):
        lines.append(f"{i}. {fact}")
    if len(facts) <= 1:
        lines.append("No additional distinct claims were extracted.")
    if re.search(r"(?i)\b(latest|recent|today|current|breaking|20\d{2})\b", topic):
        lines += ["", "## Latest", "Publication dates and current developments require separate verification."]
    angles = research_angles(subject)
    lines += ["", "## Why It Matters", f"Understanding {subject} helps learners connect its main concepts, relationships and practical examples.", "", "## VIDEO ANGLES", f"1. A visual introduction to {subject}", *angles, "", "## SOURCES"]
    for i, source in enumerate(sources[:MAX_SOURCES], 1):
        lines.append(f"{i}. {clean_text(source.get('title', 'Untitled source'))} | Domain: {get_domain(source.get('url', ''))} | URL: {normalize_url(source.get('url', ''))}")
    lines += ["", "## Research Status", "Web research completed. Extracted claims require verification against the original sources. The report was assembled deterministically without local AI synthesis. Video angles are planning suggestions, not independently verified web claims."]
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
    report = str(data.get("response") or "").strip()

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

from services.research_cache import load_report, store_report

from threading import local
_research_local = local()

def _stats():
    if not hasattr(_research_local, "stats"):
        _research_local.stats = {"web_search_attempts": 0}
    return _research_local.stats

def research_topic(topic, force_refresh=False):
    start = time.perf_counter()
    topic = clean_text(topic)
    _stats().clear()
    _stats().update(web_search_attempts=0, local_ai_attempts=0, cache_hit=False, source="none")
    try:
        if not topic:
            raise ValueError("No research topic was provided.")
        if not force_refresh:
            cached = load_report(topic)
            if cached is not None:
                _stats().update(cache_hit=True, source="cached_web")
                return cached
        sources = collect_sources(topic)
        facts = select_facts(topic, build_fact_pool(topic, sources)) if sources else []
        if len(facts) >= 3:
            report = fallback_research(topic, sources, facts).replace(
                "Local AI synthesis was unavailable or did not pass validation, so the reliable fallback was used.",
                "The report was assembled deterministically without local AI synthesis."
            )
            _stats()["source"] = "live_web"
            store_report(topic, report)
            return report
        _stats()["local_ai_attempts"] += 1
        report = _direct_ollama_fallback(topic)
        _stats()["source"] = "local_only"
        return report + "\n\n## Research Status\nLocal model only; insufficient usable live web evidence. Claims are not independently verified."
    finally:
        _stats()["elapsed_seconds"] = round(time.perf_counter() - start, 3)
        print("[RESEARCH METRICS]", _stats(), flush=True)

def get_research_metrics():
    return dict(_stats())


# ============================================================
# COMPATIBILITY FUNCTION
# ============================================================

def get_research(topic):
    return research_topic(topic)


def research_angles(topic):
    from stem_engine.profile_first import match_profile, sentences
    matched = match_profile(topic, "intermediate")
    if matched:
        profile = matched[0]
        return ["2. Identify: " + ", ".join(sentences(profile["components"])),
                "3. Visualize: " + sentences(profile["mechanism"])[0],
                "4. Explain: " + "; ".join(sentences(profile["model"])),
                "5. Demonstrate: " + "; ".join(sentences(profile["example"]))]
    return ["2. Main concepts and terminology", "3. Working process or relationships", "4. Evidence and limitations", "5. A relevant example"]

# BATCH6B_RESEARCH_QUALITY_V1

# PHASE17R1_GENERALIZED_EVIDENCE
_r1_source_score=source_score
def source_score(source,topic):
    score=_r1_source_score(source,topic)
    title=str(source.get('title','')).lower(); url=str(source.get('url','')).lower()
    if any(x in title or x in url for x in ('ielts writing','ielts-writing','we asked chatgpt','we-asked-chatgpt','user-written')): return -1000
    return score
_r1_queries=build_search_queries
def build_search_queries(topic):
    queries=_r1_queries(topic)
    return list(dict.fromkeys([topic+' authoritative educational explanation',*queries]))



# PHASE20A9_RESEARCH_ENRICHMENT

from functools import wraps as _a9_wraps
from copy import deepcopy as _a9_copy

from stem_engine.research_evidence_enrichment import (
    enrich_research as _a9_enrich
)

_a9_original_research = research_topic
_a9_last_enrichment = {}


def get_research_enrichment_metrics():

    return _a9_copy(_a9_last_enrichment)


@_a9_wraps(_a9_original_research)
def research_topic(topic, *args, **kwargs):

    global _a9_last_enrichment

    _a9_last_enrichment = {}

    report = _a9_original_research(
        topic, *args, **kwargs
    )

    if not isinstance(report, str):
        return report

    def followup(query):

        # Call the original function directly.
        # Avoid recursive enrichment.

        return _a9_original_research(
            query,
            force_refresh=True
        )

    try:

        result = _a9_enrich(
            topic,
            report,
            followup,
            max_requests=4
        )

        _a9_last_enrichment = {
            key: value
            for key, value in result.items()
            if key != "report"
        }

        print(
            "[RESEARCH ENRICHMENT]",
            "Follow-up requests:",
            result["followup_requests"],
            "| Remaining gaps:",
            result[
                "remaining_missing_explanations"
            ]
        )

        return result["report"]

    except Exception as error:

        _a9_last_enrichment = {
            "status": "enrichment_failed",
            "error": str(error),
            "requires_review": True
        }

        print(
            "[RESEARCH ENRICHMENT WARNING]",
            error
        )

        # Preserve the original research on failure.
        return report

