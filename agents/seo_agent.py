from __future__ import annotations

import re
from typing import Any, Dict, List


# ============================================================================
# BASIC HELPERS
# ============================================================================

def _clean(value: object) -> str:
    return " ".join(str(value or "").split()).strip()


def _dedupe(items: List[str], limit: int = 0) -> List[str]:
    out: List[str] = []
    seen = set()

    for item in items:
        value = _clean(item)

        if not value:
            continue

        key = value.lower()

        if key in seen:
            continue

        seen.add(key)
        out.append(value)

        if limit and len(out) >= limit:
            break

    return out


def _norm(value: object) -> str:
    return _clean(value).lower()


# ============================================================================
# TOPIC / SCRIPT EXTRACTION
# ============================================================================

def _is_bad_topic(value: str) -> bool:
    low = _norm(value)

    if not low:
        return True

    if re.fullmatch(r"scene\s+\d+", low):
        return True

    bad = (
        "story material",
        "introduce ",
        "visual prompt",
        "video prompt",
        "production script",
        "production blueprint",
        "narration",
        "the discovery",
        "this gives",
        "from there",
        "the process continues",
    )

    return low.startswith(bad)


def _narration(script: str) -> str:
    """
    Extract narration from the production script.

    Supports the format produced by Script Agent:

        ### Narration
        text

        ### Dialogue
        ...

    If narration headings are unavailable, the whole script is used as a
    conservative fallback.
    """

    lines = str(script or "").splitlines()

    blocks: List[str] = []
    current: List[str] = []
    active = False

    for line in lines:
        value = line.strip()

        if re.match(r"^###\s+Narration\s*$", value, re.I):
            if current:
                blocks.append(_clean(" ".join(current)))
                current = []

            active = True
            continue

        if active and re.match(r"^#{2,3}\s+", value):
            if current:
                blocks.append(_clean(" ".join(current)))
                current = []

            active = False
            continue

        if active and value:
            current.append(value)

    if current:
        blocks.append(_clean(" ".join(current)))

    if blocks:
        return _clean(" ".join(blocks))

    return _clean(script)


def _scene_blocks(script: str) -> List[Dict[str, str]]:
    """
    Extract six production scenes.

    Each returned scene contains:
        number
        title
        narration
        body
    """

    scenes: List[Dict[str, str]] = []

    pattern = (
        r"(?ims)"
        r"^##\s*Scene\s+(\d+)\s*$"
        r"([\s\S]*?)"
        r"(?=^##\s*Scene\s+\d+\s*$|\Z)"
    )

    for match in re.finditer(pattern, str(script or "")):

        body = match.group(2)

        title_match = re.search(
            r"(?ims)"
            r"^###\s*Scene Title\s*$"
            r"\s*(.*?)"
            r"(?=^###\s|\Z)",
            body,
        )

        narration_match = re.search(
            r"(?ims)"
            r"^###\s*Narration\s*$"
            r"\s*(.*?)"
            r"(?=^###\s|\Z)",
            body,
        )

        title = (
            _clean(title_match.group(1))
            if title_match
            else f"Scene {match.group(1)}"
        )

        narration = (
            _clean(narration_match.group(1))
            if narration_match
            else ""
        )

        scenes.append(
            {
                "number": match.group(1),
                "title": title,
                "narration": narration,
                "body": _clean(body),
            }
        )

    return scenes


def _display_topic(value: str) -> str:
    small_words = {
        "for",
        "and",
        "the",
        "a",
        "an",
        "of",
        "to",
        "in",
        "on",
    }

    result: List[str] = []

    for index, word in enumerate(_clean(value).split()):

        if word.startswith("#"):
            result.append(word)

        elif index and word.lower() in small_words:
            result.append(word.lower())

        else:
            result.append(
                word[:1].upper() + word[1:].lower()
            )

    return " ".join(result).strip(
        " .,:;|-\"'“”‘’"
    )


def _extract_topic(script: str) -> str:
    """
    Recover the actual video topic.

    Priority:
        1. Explicit Topic
        2. Explicit Title
        3. Question-style topic
        4. Visual/video/image prompt
        5. Story Planner scene information
    """

    script = str(script or "")

    # ------------------------------------------------------------------
    # 1. Explicit topic heading
    # ------------------------------------------------------------------

    patterns = [
        r"(?ims)"
        r"^\s*#+\s*(?:video\s+)?topic\s*$"
        r"\s*(.+?)"
        r"(?=^\s*#+\s|\Z)",

        r"(?im)"
        r"^\s*(?:video\s+)?topic\s*[:\-]\s*(.+?)\s*$",

        r"(?im)"
        r"^\s*(?:video\s+)?title\s*[:\-]\s*(.+?)\s*$",

        r"(?i)"
        r"\bproduction\s+(?:script|blueprint)"
        r"\s+(?:for|about)\s+"
        r"['\"]?([^\n\"']+?)['\"]?\s*$",
    ]

    for pattern in patterns:

        for match in re.finditer(pattern, script):

            value = _clean(match.group(1)).strip(
                " .,:;|-\"'“”‘’"
            )

            if (
                not _is_bad_topic(value)
                and len(value.split()) >= 2
            ):
                return _display_topic(value)

    # ------------------------------------------------------------------
    # 2. Question-style topics
    # ------------------------------------------------------------------

    question_patterns = [
        r"\b("
        r"(?:why|how|what|when|where|who)"
        r"\s+"
        r"(?:do|does|did|is|are|was|were|can|could|will|would|has|have|had)?"
        r"\s*[A-Za-z0-9]"
        r"[^.!?\n]{2,100}"
        r"\?)",

        r"\b("
        r"(?:why|how|what|when|where|who)"
        r"\s+[A-Za-z0-9]"
        r"[^.!?\n]{2,100}"
        r"\?)",
    ]

    for pattern in question_patterns:

        for match in re.finditer(
            pattern,
            script,
            re.I,
        ):

            value = _clean(match.group(1)).strip(
                " .,:;|-\"'“”‘’"
            )

            if (
                not _is_bad_topic(value)
                and 2 <= len(value.split()) <= 14
            ):
                return _display_topic(value)

    # ------------------------------------------------------------------
    # 3. Visual / video / image prompt
    # ------------------------------------------------------------------

    quoted_prompt_patterns = [
        r"(?is)"
        r"\b(?:visual|video|image)\s+prompt"
        r".*?\b(?:for|about)\s+"
        r"['\"]([^'\"]+)['\"]",

        r"(?is)"
        r"\b(?:visual|video|image)\s+prompt"
        r".*?\b(?:for|about)\s+"
        r"[\'\"]([^\'\"]+)[\'\"]",
    ]

    for pattern in quoted_prompt_patterns:

        for match in re.finditer(pattern, script):

            value = _clean(match.group(1)).strip(
                " .,:;|-\"'“”‘’"
            )

            if (
                not _is_bad_topic(value)
                and 2 <= len(value.split()) <= 14
            ):
                return _display_topic(value)

    # ------------------------------------------------------------------
    # 4. Unquoted visual prompt
    # ------------------------------------------------------------------

    match = re.search(
        r"(?is)"
        r"\b(?:visual|video|image)\s+prompt"
        r"\s+for\s+"
        r"([A-Za-z][^\n.]{2,90}?)"
        r"(?=\.\s*CHARACTER\s+BIBLE"
        r"|\s+CHARACTER\s+BIBLE)",
        script,
    )

    if match:

        value = _clean(match.group(1)).strip(
            " .,:;|-\"'“”‘’"
        )

        if (
            not _is_bad_topic(value)
            and 2 <= len(value.split()) <= 14
        ):
            return _display_topic(value)

    # ------------------------------------------------------------------
    # 5. Common production wording
    # ------------------------------------------------------------------

    sentence_patterns = [
        r"(?i)"
        r"\b(?:show|explore|learn about|discover|understand)"
        r"\s+([A-Za-z][^.!?\n]{2,90})",

        r"(?i)"
        r"^\s*(?:this video|the video)"
        r"\s+(?:is about|covers|explains)"
        r"\s+([A-Za-z][^.!?\n]{2,90})",
    ]

    for pattern in sentence_patterns:

        for match in re.finditer(pattern, script):

            value = _clean(match.group(1)).strip(
                " .,:;|-\"'“”‘’"
            )

            value = re.split(
                r"(?i)"
                r"\b(?:and|while|with|because|through|"
                r"in this video|in simple terms)\b",
                value,
                maxsplit=1,
            )[0].strip()

            if (
                not _is_bad_topic(value)
                and 2 <= len(value.split()) <= 12
            ):
                return _display_topic(value)

    # ------------------------------------------------------------------
    # 6. Scene title
    # ------------------------------------------------------------------

    for scene in _scene_blocks(script):

        title = _clean(scene.get("title"))

        if (
            title
            and not _is_bad_topic(title)
            and len(title.split()) >= 2
            and not re.search(
                r"\b(?:hook|conclusion|key facts|"
                r"introduction|ending)\b",
                title,
                re.I,
            )
        ):
            return _display_topic(title)

    return "Untitled YouTube Video"


# ============================================================================
# TOPIC PROCESSING
# ============================================================================

def _keyword_clean(value: str) -> str:
    value = re.sub(
        r"[^A-Za-z0-9\s'\-]",
        " ",
        value,
    )

    return _clean(value)


def _topic_subject(topic: str) -> str:
    value = _keyword_clean(topic).strip()

    patterns = [
        r"^why do (.+)$",
        r"^why does (.+)$",
        r"^why is (.+)$",
        r"^why are (.+)$",
        r"^how do (.+)$",
        r"^how does (.+)$",
        r"^how (.+)$",
        r"^what is (.+)$",
        r"^what are (.+)$",
        r"^what (.+)$",
        r"^when did (.+)$",
        r"^where is (.+)$",
        r"^who is (.+)$",
    ]

    for pattern in patterns:

        match = re.match(
            pattern,
            value,
            re.I,
        )

        if match:
            return _clean(
                match.group(1)
            ).rstrip("?")

    return value


# ============================================================================
# STORY DETECTION
# ============================================================================

def _is_story(
    topic: str,
    script: str = "",
) -> bool:

    low = _norm(topic)

    story_words = (
        "story",
        "cartoon",
        "kids",
        "children",
        "character",
        "adventure",
        "animated",
        "short film",
        "builds",
        "build",
        "girl",
        "boy",
        "cat",
        "dog",
        "dinosaur",
        "princess",
        "dragon",
    )

    if any(
        word in low
        for word in story_words
    ):
        return True

    text = _norm(script)

    markers = (
        "character bible",
        "children's story",
        "kids story",
        "animated children's",
        "2d animated",
        "cartoon scene",
        "story mode",
        "keep every named character visually identical",
    )

    return any(
        marker in text
        for marker in markers
    )


# ============================================================================
# CONTENT TERMS
# ============================================================================

_STOPWORDS = {
    "the",
    "a",
    "an",
    "and",
    "or",
    "for",
    "to",
    "of",
    "in",
    "on",
    "with",
    "is",
    "are",
    "was",
    "were",
    "this",
    "that",
    "they",
    "their",
    "them",
    "her",
    "his",
    "she",
    "he",
    "it",
    "as",
    "by",
    "from",
    "into",
    "over",
    "under",
    "about",
    "then",
    "when",
    "while",
    "after",
    "before",
    "very",
    "just",
    "has",
    "have",
    "had",
    "can",
    "could",
    "will",
    "would",
    "begins",
    "begin",
    "starts",
    "start",
    "story",
    "scene",
}


def _terms(
    topic: str,
    narration: str,
) -> List[str]:

    combined = (
        f"{topic} {narration}"
    )

    words = re.findall(
        r"[A-Za-z][A-Za-z0-9'-]*",
        combined,
    )

    result: List[str] = []
    seen = set()

    for word in words:

        value = word.lower()

        if len(value) < 3:
            continue

        if value in _STOPWORDS:
            continue

        if value in seen:
            continue

        seen.add(value)
        result.append(word)

        if len(result) >= 12:
            break

    return result


def _story_subject_terms(
    topic: str,
    narration: str,
) -> List[str]:

    """
    Extract useful story nouns/actions from the topic and narration.

    This is intentionally lightweight and deterministic.
    No external dependency is required.
    """

    combined = _norm(
        f"{topic} {narration}"
    )

    priority_groups = [
        (
            "building",
            (
                "build",
                "builds",
                "building",
                "construct",
                "make",
                "makes",
                "create",
                "creates",
            ),
        ),
        (
            "weather",
            (
                "weather",
                "rain",
                "rainy",
                "sun",
                "sunny",
                "wind",
                "windy",
                "cloud",
                "cloudy",
                "storm",
                "temperature",
                "forecast",
            ),
        ),
        (
            "treehouse",
            (
                "treehouse",
                "tree house",
                "platform",
            ),
        ),
        (
            "cat",
            (
                "cat",
                "kitten",
            ),
        ),
        (
            "dog",
            (
                "dog",
                "puppy",
            ),
        ),
        (
            "dinosaur",
            (
                "dinosaur",
                "dino",
            ),
        ),
        (
            "science",
            (
                "experiment",
                "science",
                "sensor",
                "measure",
                "measurement",
                "test",
                "testing",
            ),
        ),
        (
            "rescue",
            (
                "rescue",
                "save",
                "saved",
                "help",
                "helps",
            ),
        ),
        (
            "discovery",
            (
                "discover",
                "discovers",
                "discovery",
                "find",
                "finds",
                "found",
            ),
        ),
    ]

    result: List[str] = []

    for label, words in priority_groups:

        if any(
            word in combined
            for word in words
        ):
            result.append(label)

    # Add actual topic terms after the semantic categories.
    for term in _terms(
        topic,
        narration,
    ):

        low = term.lower()

        if low not in {
            x.lower()
            for x in result
        }:
            result.append(term)

        if len(result) >= 10:
            break

    return result[:10]


# ============================================================================
# KEYWORDS
# ============================================================================

def _primary(topic: str) -> str:
    return _keyword_clean(topic).lower().rstrip(".")


def _secondary(
    topic: str,
    narration: str,
    story: bool | None = None,
) -> List[str]:

    core = _clean(topic)
    subject = _topic_subject(core)

    is_story = (
        _is_story(core, narration)
        if story is None
        else story
    )

    if is_story:

        terms = _story_subject_terms(
            core,
            narration,
        )

        items = [
            core,
            f"{core} for kids",
            f"{core} children's story",
            f"{core} animated story",
            f"{core} cartoon story",
            f"{core} kids video",
            f"{core} short story",
        ]

        for term in terms[:3]:
            items.append(
                f"{term} kids story"
            )

        items.extend(
            [
                "kids story",
                "animated kids story",
            ]
        )

        return _dedupe(
            items,
            10,
        )

    low = core.lower()

    if low.startswith("why "):

        if "dinosaur" in subject.lower():

            items = [
                core,
                "why dinosaurs went extinct",
                "why dinosaurs became extinct",
                "dinosaur extinction explained",
                "what caused dinosaur extinction",
                "dinosaur extinction causes",
                "asteroid impact dinosaur extinction",
                "Chicxulub asteroid dinosaurs",
            ]

        else:

            items = [
                core,
                f"why {subject}",
                f"{subject} explained",
                f"what causes {subject}",
                f"key causes of {subject}",
                f"{subject} reasons",
                f"understanding {subject}",
            ]

    elif low.startswith("how "):

        items = [
            core,
            f"how {subject} works",
            f"{core} explained",
            f"{core} in simple terms",
            f"{core} for beginners",
            f"{core} step by step",
        ]

    elif low.startswith("what "):

        items = [
            core,
            f"{core} explained",
            f"what is {subject}",
            f"{subject} in simple terms",
            f"understanding {subject}",
        ]

    else:

        items = [
            core,
            f"{core} explained",
            f"{core} in simple terms",
            f"understanding {core}",
        ]

    return _dedupe(
        items,
        10,
    )


def _long_tail(
    topic: str,
    story: bool | None = None,
) -> List[str]:

    core = _clean(topic)
    subject = _topic_subject(core)

    is_story = (
        _is_story(core)
        if story is None
        else story
    )

    if is_story:

        items = [
            core,
            f"{core} children's story",
            f"{core} animated story",
            f"{core} cartoon story",
            f"{core} for children",
            f"{core} short story",
            f"{core} adventure",
            f"kids story about {subject}",
            "animated story for kids",
            "fun story for kids",
        ]

    elif core.lower().startswith(
        "why "
    ) and "dinosaur" in subject.lower():

        items = [
            core,
            "why dinosaurs went extinct",
            "why dinosaurs became extinct",
            "what caused dinosaur extinction",
            "dinosaur extinction explained",
            "asteroid impact dinosaur extinction",
            "Chicxulub asteroid dinosaurs",
            "dinosaur extinction event explained",
            "why dinosaurs went extinct for kids",
            "dinosaur extinction in simple terms",
        ]

    elif core.lower().startswith(
        "how "
    ):

        items = [
            core,
            f"{core} explained",
            f"{core} in simple terms",
            f"{core} for beginners",
            f"{core} step by step",
            f"how {subject} works",
            f"how {subject} happens",
            f"simple explanation of {subject}",
        ]

    else:

        items = [
            core,
            f"{core} explained",
            f"{core} in simple terms",
            f"understanding {core}",
            f"{core} for beginners",
            f"simple explanation of {core}",
        ]

    return _dedupe(
        items,
        10,
    )


# ============================================================================
# HASHTAGS / TAGS
# ============================================================================

def _hashtags(
    topic: str,
    story: bool | None = None,
) -> List[str]:

    core = re.sub(
        r"[^A-Za-z0-9 ]",
        "",
        topic,
    ).strip()

    base = re.sub(
        r"\s+",
        "",
        core,
    )

    if not base:
        return []

    is_story = (
        _is_story(topic)
        if story is None
        else story
    )

    if is_story:

        return _dedupe(
            [
                f"#{base}",
                f"#{base}Kids",
                f"#{base}Story",
            ],
            3,
        )

    return _dedupe(
        [
            f"#{base}",
            f"#{base}Explained",
            f"#{base}Education",
        ],
        3,
    )


def _tags(
    topic: str,
    narration: str,
    story: bool | None = None,
) -> List[str]:

    return _dedupe(
        _secondary(
            topic,
            narration,
            story,
        )
        + _long_tail(
            topic,
            story,
        )[:8],
        20,
    )


# ============================================================================
# STORY CONTENT ANALYSIS
# ============================================================================

def _extract_named_characters(
    script: str,
) -> List[str]:

    names: List[str] = []

    patterns = [
        r"(?im)"
        r"^\s*[-•]?\s*([A-Z][a-z]{2,20})"
        r"\s*[—-]\s*(?:main character|"
        r"best friend|friend|hero|"
        r"clever friend|supporting character)",

        r"(?im)"
        r"^\s*(?:character\s+\d+)\s*$"
        r"\s*name\s*[:\-]\s*([A-Z][A-Za-z]{2,20})",
    ]

    for pattern in patterns:

        for match in re.finditer(
            pattern,
            str(script or ""),
        ):

            name = _clean(
                match.group(1)
            )

            if (
                name
                and name.lower()
                not in {
                    x.lower()
                    for x in names
                }
            ):
                names.append(name)

    return names[:3]


def _story_action_phrase(
    topic: str,
    narration: str,
) -> str:

    combined = _norm(
        f"{topic} {narration}"
    )

    # --------------------------------------------------------------
    # Specific semantic patterns.
    # --------------------------------------------------------------

    if (
        "treehouse" in combined
        and "cat" in combined
    ):
        return "A TINY TREEHOUSE FOR HER CAT!"

    if (
        "weather station" in combined
        or (
            "weather" in combined
            and (
                "station" in combined
                or "sensor" in combined
                or "measure" in combined
            )
        )
    ):
        return "SHE BUILT A WEATHER STATION!"

    if (
        "dinosaur" in combined
        and any(
            word in combined
            for word in (
                "brave",
                "rescue",
                "help",
                "save",
            )
        )
    ):
        return "THE LITTLE DINOSAUR'S BIG ADVENTURE!"

    # --------------------------------------------------------------
    # Generic but content-derived actions.
    # --------------------------------------------------------------

    if any(
        word in combined
        for word in (
            "build",
            "builds",
            "building",
            "construct",
            "create",
            "creates",
            "make",
            "makes",
        )
    ):

        terms = _story_subject_terms(
            topic,
            narration,
        )

        object_terms = [
            x
            for x in terms
            if x
            not in {
                "building",
                "build",
                "science",
                "discovery",
            }
        ]

        if object_terms:

            return (
                "SHE BUILT "
                + " ".join(
                    object_terms[:3]
                ).upper()
                + "!"
            )

        return "LOOK WHAT SHE BUILT!"

    if any(
        word in combined
        for word in (
            "rescue",
            "rescues",
            "save",
            "saved",
            "help",
            "helps",
        )
    ):
        return "A BRAVE RESCUE!"

    if any(
        word in combined
        for word in (
            "discover",
            "discovers",
            "discovery",
            "find",
            "finds",
            "found",
        )
    ):
        return "LOOK WHAT THEY DISCOVERED!"

    if any(
        word in combined
        for word in (
            "test",
            "testing",
            "experiment",
            "measure",
            "measuring",
        )
    ):
        return "THE BIG EXPERIMENT!"

    return ""


# ============================================================================
# THUMBNAIL TEXT
# ============================================================================

def _thumbnail(
    topic: str,
    narration: str = "",
    story: bool | None = None,
) -> List[str]:

    is_story = (
        _is_story(topic, narration)
        if story is None
        else story
    )

    if not is_story:

        subject = _topic_subject(topic)

        return _dedupe(
            [
                topic.upper(),
                f"{subject.upper()} EXPLAINED",
                f"THE REAL REASON",
                f"WHAT CAUSES IT?",
                f"THE KEY FACT",
                f"WHAT REALLY HAPPENED?",
                f"EXPLAINED SIMPLY",
                f"THE BIG IDEA",
                f"WHY DOES IT HAPPEN?",
                "IN 60 SECONDS",
            ],
            10,
        )

    combined = _norm(
        f"{topic} {narration}"
    )

    terms = _story_subject_terms(
        topic,
        narration,
    )

    action = _story_action_phrase(
        topic,
        narration,
    )

    items: List[str] = []

    # --------------------------------------------------------------
    # 1. Strongest story-specific hook.
    # --------------------------------------------------------------

    if action:
        items.append(action)

    # --------------------------------------------------------------
    # 2. Semantic combinations.
    # --------------------------------------------------------------

    if (
        "treehouse" in combined
        and "cat" in combined
    ):

        items.extend(
            [
                "A TINY TREEHOUSE!",
                "HER CAT'S NEW HOME!",
                "SHE BUILT IT FOR HER CAT!",
                "LOOK WHAT SHE BUILT!",
                "THE CAT LOVES IT!",
                "A HOME FOR HER CAT!",
                "CAT'S DREAM HOUSE!",
                "CAN SHE BUILD IT?",
                "THE PERFECT CAT HOUSE!",
            ]
        )

    elif (
        "weather station" in combined
        or (
            "weather" in combined
            and (
                "station" in combined
                or "sensor" in combined
                or "measure" in combined
            )
        )
    ):

        items.extend(
            [
                "SHE BUILT A WEATHER STATION!",
                "HER TINY WEATHER LAB!",
                "CAN SHE PREDICT THE WEATHER?",
                "SHE'S MEASURING THE WEATHER!",
                "HER WEATHER EXPERIMENT!",
                "A TINY WEATHER STATION!",
                "WHAT WILL SHE DISCOVER?",
                "SHE TESTED THE WEATHER!",
                "HER BIG WEATHER IDEA!",
            ]
        )

    else:

        # ----------------------------------------------------------
        # Content-driven generic patterns.
        # These are based on detected story actions/objects,
        # NOT reusable filler such as "MEET THE HERO".
        # ----------------------------------------------------------

        useful = [
            term
            for term in terms
            if len(term) >= 3
        ]

        if useful:

            first = useful[0].upper()

            items.extend(
                [
                    f"THE BIG {first}!",
                    f"LOOK WHAT THEY FOUND!",
                    f"THEIR BIG IDEA!",
                    f"CAN THEY DO IT?",
                    f"WHAT HAPPENS NEXT?",
                    f"THE ADVENTURE BEGINS!",
                    f"THEY DID IT!",
                    f"THE BIG MOMENT!",
                    f"A SURPRISING DISCOVERY!",
                ]
            )

        else:

            items.extend(
                [
                    topic.upper(),
                    "THE BIG ADVENTURE!",
                    "CAN THEY DO IT?",
                    "WHAT HAPPENS NEXT?",
                    "THE BIG MOMENT!",
                    "THEY DID IT!",
                    "A SURPRISING DISCOVERY!",
                    "THE ADVENTURE BEGINS!",
                    "A BRAVE MOMENT!",
                ]
            )

    # --------------------------------------------------------------
    # 3. Always put the actual topic into the candidate pool.
    # --------------------------------------------------------------

    items.insert(
        0,
        topic.upper(),
    )

    return _dedupe(
        items,
        10,
    )


# ============================================================================
# DESCRIPTION
# ============================================================================

def _description(
    topic: str,
    narration: str,
    story: bool | None = None,
) -> str:

    sentences: List[str] = []

    for sentence in re.split(
        r"(?<=[.!?])\s+",
        narration,
    ):

        value = _clean(sentence)

        if not value:
            continue

        value = re.sub(
            r"^story material to incorporate:\s*",
            "",
            value,
            flags=re.I,
        )

        if _is_bad_topic(value):
            continue

        if len(value.split()) > 35:
            continue

        sentences.append(value)

    summary = " ".join(
        sentences[:3]
    )

    is_story = (
        _is_story(topic, narration)
        if story is None
        else story
    )

    if is_story:

        return _clean(
            f"""
            Join this fun, child-friendly story:
            {topic}.

            {summary}

            Watch the adventure unfold and discover
            how the characters solve the challenge together.
            Subscribe for more fun stories for kids and families.
            """
        )

    return _clean(
        f"""
        Learn about {topic} in this short, clear explanation.

        {summary}

        If you found this useful, subscribe for more
        clear and accessible explainers.
        """
    )


# ============================================================================
# ALTERNATIVE TITLES
# ============================================================================

def _alternatives(
    topic: str,
    narration: str = "",
    story: bool | None = None,
) -> List[str]:

    core = _clean(topic)

    is_story = (
        _is_story(core, narration)
        if story is None
        else story
    )

    subject = _topic_subject(core)
    low = core.lower()

    if is_story:

        combined = _norm(
            f"{core} {narration}"
        )

        # ----------------------------------------------------------
        # Treehouse + cat
        # ----------------------------------------------------------

        if (
            "treehouse" in combined
            and "cat" in combined
        ):

            items = [
                core,
                "A Girl Builds a Mini Treehouse for Her Cat",
                "She Built a Tiny Treehouse for Her Cat",
                "This Girl Built the Cutest Treehouse for Her Cat",
                "A Tiny Treehouse for Her Cat",
                "Her Cat Gets a Brand-New Treehouse",
                "Watch Her Build a Treehouse for Her Cat",
                "The Cat's Tiny Treehouse Adventure",
                "Building a Dream Home for Her Cat",
                "The Tiny Treehouse Her Cat Loved",
            ]

        # ----------------------------------------------------------
        # Weather station
        # ----------------------------------------------------------

        elif (
            "weather station" in combined
            or (
                "weather" in combined
                and (
                    "station" in combined
                    or "sensor" in combined
                    or "measure" in combined
                )
            )
        ):

            items = [
                core,
                "A Girl Builds a Tiny Weather Station",
                "She Built Her Own Tiny Weather Station",
                "A Girl's Tiny Weather Science Project",
                "Building a Mini Weather Station",
                "She Starts Measuring the Weather",
                "Can Her Tiny Weather Station Work?",
                "Her Amazing Little Weather Experiment",
                "A Tiny Weather Station Adventure",
                "What Will She Discover About the Weather?",
            ]

        # ----------------------------------------------------------
        # General story.
        # ----------------------------------------------------------

        else:

            terms = _story_subject_terms(
                core,
                narration,
            )

            subject_phrase = (
                " ".join(
                    terms[:3]
                )
                if terms
                else subject
            )

            items = [
                core,
                f"{core} | Kids Story",
                f"{core} | Animated Story",
                f"{core}: A Children's Adventure",
                f"Watch {core}",
                f"{core}: A Fun Story for Kids",
                f"The Adventure Behind {subject_phrase}",
                f"{subject_phrase}: A Kids Story",
                f"{core} Short Story",
                f"{core} Kids Edition",
            ]

    elif low.startswith("why "):

        if "dinosaur" in subject.lower():

            items = [
                core,
                "Why Dinosaurs Went Extinct",
                "Why Dinosaurs Became Extinct",
                "What Caused Dinosaur Extinction?",
                "Dinosaur Extinction Explained",
                "The Real Reason Dinosaurs Went Extinct",
                "How the Dinosaur Extinction Happened",
                "Dinosaur Extinction: What We Know",
                "The Asteroid That Changed Earth",
                "Dinosaur Extinction Explained Simply",
            ]

        else:

            items = [
                core,
                f"Why {subject} Happens",
                f"Why {subject} Explained",
                f"What Causes {subject}?",
                f"The Real Reason Behind {subject}",
                f"Understanding {subject}",
                f"{subject}: What We Know",
                f"Why {subject} Matters",
                f"{subject} Explained Simply",
                f"The Story Behind {subject}",
            ]

    elif low.startswith("how "):

        items = [
            core,
            f"How {subject} Works",
            f"{core} Explained",
            f"Understanding {subject}",
            f"{core}: A Simple Explanation",
            f"{core} Step by Step",
            f"{subject} Explained Simply",
            f"The Science Behind {subject}",
            f"How {subject} Happens",
            f"A Simple Guide to {subject}",
        ]

    else:

        items = [
            core,
            f"{core} Explained",
            f"Understanding {core}",
            f"{core}: A Simple Guide",
            f"{core}: What You Need to Know",
            f"{core} for Beginners",
            f"A Simple Explanation of {core}",
            f"The Story Behind {core}",
            f"{core} Made Simple",
            f"What You Should Know About {core}",
        ]

    return _dedupe(
        items,
        10,
    )


# ============================================================================
# AUDIENCE
# ============================================================================

def _audience(
    topic: str,
    story: bool | None = None,
) -> List[str]:

    is_story = (
        _is_story(topic)
        if story is None
        else story
    )

    if is_story:

        return [
            "**Primary audience:** Kids, parents, and family viewers.",
            "**Interests:** Children's stories, cartoons, characters, creativity, and fun adventures.",
            f"**Viewer motivation:** Enjoy a simple, engaging story about {topic.lower()}.",
            "**Viewer type:** Young viewers and families looking for entertaining, child-friendly content.",
        ]

    return [
        "**Primary audience:** General viewers interested in the topic.",
        f"**Interests:** {_topic_subject(topic)} and related educational information.",
        f"**Viewer motivation:** Understand {topic.lower()} clearly.",
        "**Viewer type:** Curious viewers looking for an accessible, informative explanation.",
    ]


# ============================================================================
# CHAPTERS
# ============================================================================

def _chapters(
    scenes: List[Dict[str, str]],
) -> List[str]:

    lines = [
        "00:00 Introduction"
    ]

    for index, scene in enumerate(
        scenes[:6],
        1,
    ):

        title = _clean(
            scene.get("title")
        )

        if not title:
            title = f"Part {index}"

        if re.fullmatch(
            r"scene\s+\d+",
            title,
            re.I,
        ):
            title = f"Part {index}"

        lines.append(
            f"00:XX {title}"
        )

    lines.append(
        "*00:XX timestamps are suggested placeholders until final editing.*"
    )

    return lines


# ============================================================================
# MAIN SEO GENERATOR
# ============================================================================

def generate_seo(
    script: Any,
    *, topic_override=None, duration=None, audience=None,
) -> str:

    script = str(
        script or ""
    ).strip()

    if not script:

        return (
            "# SEO Generation Error\n\n"
            "No production script was provided."
        )

    # --------------------------------------------------------------
    # Extract production information.
    # --------------------------------------------------------------

    narration = _narration(
        script
    )

    scenes = _scene_blocks(
        script
    )

    topic = _clean(topic_override) if topic_override else _extract_topic(script)
    if topic_override:
        topic = re.sub(r"^(?:explain|describe|introduce)\s+", "", topic, flags=re.I)
        narration = _clean(" ".join(line for line in script.splitlines() if not line.lstrip().startswith("#")))

    story = False if topic_override else _is_story(topic, script)

    primary = _primary(
        topic
    )

    secondary = _secondary(
        topic,
        narration,
        story,
    )

    long_tail = _long_tail(
        topic,
        story,
    )

    hashtags = _hashtags(
        topic,
        story,
    )

    tags = _tags(
        topic,
        narration,
        story,
    )

    alternatives = _alternatives(
        topic,
        narration,
        story,
    )

    thumbnails = _thumbnail(
        topic,
        narration,
        story,
    )

    description = _description(topic, narration, story)
    if topic_override:
        thumbnails = [x.replace("60 SECONDS", f"{duration} SECONDS") for x in thumbnails] if duration else [x for x in thumbnails if x != "IN 60 SECONDS"]
        alternatives = [x.replace("for Beginners", "Visual Guide") for x in alternatives]

    # --------------------------------------------------------------
    # Search intent.
    # --------------------------------------------------------------

    if story:

        intent = (
            "Entertainment / Children's Story"
        )

        intent_text = (
            "Viewers are looking for a fun, "
            f"family-friendly story based on {topic.lower()}."
        )

    elif topic.lower().startswith(
        "how "
    ):

        intent = (
            "Informational / How-to"
        )

        intent_text = (
            "Viewers want to understand "
            f"the process described by {topic.lower()}."
        )

    else:

        intent = (
            "Informational / Educational"
        )

        intent_text = (
            "Viewers want a clear explanation "
            f"of {topic.lower()}."
        )

    # --------------------------------------------------------------
    # Build final markdown package.
    # --------------------------------------------------------------

    lines: List[str] = []

    lines.extend(
        [
            "# 🎯 Best SEO Title",
            "",
            f"{topic} Explained Visually" if topic_override else topic,
            "",
            "---",
            "",
            "# 🔥 10 Alternative Titles",
            "",
        ]
    )

    lines.extend(
        f"{index}. {value}"
        for index, value in enumerate(
            alternatives,
            1,
        )
    )

    lines.extend(
        [
            "",
            "---",
            "",
            "# 🖼 Thumbnail Text Ideas",
            "",
        ]
    )

    lines.extend(
        f"{index}. {value}"
        for index, value in enumerate(
            thumbnails,
            1,
        )
    )

    lines.extend(
        [
            "",
            "---",
            "",
            "# 📝 Description",
            "",
            description,
            "",
            "---",
            "",
            "# 🔑 Primary Keyword",
            "",
            primary,
            "",
            "---",
            "",
            "# 📈 Secondary Keywords",
            "",
        ]
    )

    lines.extend(
        f"{index}. {value}"
        for index, value in enumerate(
            secondary,
            1,
        )
    )

    lines.extend(
        [
            "",
            "---",
            "",
            "# 🚀 Long Tail Keywords",
            "",
        ]
    )

    lines.extend(
        f"{index}. {value}"
        for index, value in enumerate(
            long_tail,
            1,
        )
    )

    lines.extend(
        [
            "",
            "---",
            "",
            "# 🔥 Trending Hashtags",
            "",
            " ".join(hashtags),
            "",
            "---",
            "",
            "# 🏷 YouTube Tags",
            "",
            ", ".join(tags),
            "",
            "---",
            "",
            "# 🎯 Search Intent",
            "",
            f"**{intent}**",
            "",
            intent_text,
            "",
            "---",
            "",
            "# 👥 Target Audience",
            "",
        ]
    )

    lines.extend(
        [f"**Primary audience:** {audience}", f"**Learning goal:** Understand {topic}."] if topic_override and audience else _audience(topic, story)
    )

    # --------------------------------------------------------------
    # Social content.
    # --------------------------------------------------------------

    if story:

        pinned_comment = (
            f"Which character or moment did you like most "
            f"in {topic}? Tell us below!"
        )

        community_post = (
            f"We just shared a new story: {topic}.\n\n"
            "What was your favorite part?"
        )

        shorts_caption = (
            f"A fun story for kids: {topic}. "
            "Watch the adventure and see what happens next! "
            f"{' '.join(hashtags)}"
        )

        instagram_caption = (
            f"A new child-friendly adventure is here: {topic}.\n\n"
            "What was your favorite moment?"
        )

        twitter_post = (
            f"A new kids story: {topic}. "
            "What was your favorite moment?"
        )

        linkedin_post = (
            f"This video presents {topic} as a child-friendly "
            "story designed for family viewing."
        )

        facebook_caption = (
            f"A fun story for kids: {topic}. "
            "Watch with the family and tell us your favorite moment!"
        )

    else:

        pinned_comment = (
            f"What is the most interesting thing you learned "
            f"about {topic.lower()}? Share your thoughts below."
        )

        community_post = (
            f"We just explored {topic.lower()}.\n\n"
            f"What part of {primary} do you find most "
            "interesting or surprising?"
        )

        shorts_caption = (
            f"{topic} explained in a simple way. "
            f"Discover the key idea behind {primary}. "
            f"{' '.join(hashtags)}"
        )

        instagram_caption = (
            f"{topic} is a fascinating topic. "
            f"This video breaks down {primary} and the key ideas behind it.\n\n"
            "What stood out to you most?"
        )

        twitter_post = (
            f"{topic} explained clearly — focusing on "
            f"{primary} and the key ideas viewers should understand."
        )

        linkedin_post = (
            f"This video breaks down {topic.lower()} "
            f"and the key ideas behind {primary}."
        )

        facebook_caption = (
            f"Curious about {topic.lower()}? "
            f"This video explains {primary} in a clear, accessible way."
        )

    lines.extend(
        [
            "",
            "---",
            "",
            "# 📌 Pinned Comment",
            "",
            pinned_comment,
            "",
            "---",
            "",
            "# 📢 Community Post",
            "",
            community_post,
            "",
            "---",
            "",
            "# 📱 Shorts Caption",
            "",
            shorts_caption,
            "",
            "---",
            "",
            "# 📷 Instagram Caption",
            "",
            instagram_caption,
            "",
            "---",
            "",
            "# 🐦 Twitter/X Post",
            "",
            twitter_post,
            "",
            "---",
            "",
            "# 💼 LinkedIn Post",
            "",
            linkedin_post,
            "",
            "---",
            "",
            "# 👍 Facebook Caption",
            "",
            facebook_caption,
            "",
            "---",
            "",
            "# ⏱ YouTube Chapters",
            "",
        ]
    )

    lines.extend(
        _chapters(
            scenes
        )
    )

    # --------------------------------------------------------------
    # End screen.
    # --------------------------------------------------------------

    lines.extend(
        [
            "",
            "---",
            "",
            "# 🎬 End Screen Strategy",
            "",
            f"- Best for Viewer: Select the most relevant existing "
            f"video related to {topic.lower()}.",
            "- Subscribe: Add the channel subscribe element.",
            "- Related video: Select another closely related video from the channel.",
            "",
            "---",
            "",
            "# 🃏 Cards Strategy",
            "",
            "**Suggested placement: 00:XX**",
            "",
            f"Add a related "
            f"{'kids story' if story else 'explainer'} "
            f"about {topic.lower()} when one exists on the channel.",
            "",
            "**Suggested placement: 00:XX**",
            "",
            f"Add another relevant video connected to {primary}.",
            "",
            "---",
            "",
            "# 🕒 Upload Timing Recommendation",
            "",
            "Use YouTube Analytics to identify when this channel's audience is most active.",
            "",
            "Channel-specific analytics should override generic timing advice.",
            "",
            "---",
            "",
            "# ✅ Upload Checklist",
            "",
            "☐ Title",
            "☐ Description",
            "☐ Thumbnail",
            "☐ Keywords",
            "☐ Tags",
            "☐ Chapters",
            "☐ Captions",
            "☐ End Screen",
            "☐ Cards",
            "☐ Playlist",
            "☐ Pinned Comment",
            "☐ Fact Check",
            "",
            "---",
            "",
            "# 📊 SEO Quality Assessment",
            "",
            "### CTR Potential",
            "",
            "**High** — thumbnail text and title ideas are derived from the current topic and story content.",
            "",
            "### Search Potential",
            "",
            "**High** — the primary keyword directly reflects the current topic.",
            "",
            "### Keyword Relevance",
            "",
            "**High** — keywords and tags are phrase-level and tied to the current topic.",
            "",
            "### Topic Interest",
            "",
            "**Medium** — actual viewer interest depends on the subject, audience, and current demand.",
            "",
            "### SEO Readiness",
            "",
            "**High** — the package is generated from the current production script.",
            "",
            "### Viral Potential",
            "",
            "**Medium** — virality cannot be reliably predicted from the script alone.",
            "",
            "### Overall Recommendation",
            "",
            "Ready for thumbnail creation after a final human review and fact-check for factual topics.",
        ]
    )

    return "\n".join(
        lines
    )


# ============================================================================
# OPTIONAL COMPATIBILITY ALIASES
# ============================================================================

def generate_seo_package(
    script: Any,
) -> str:
    """
    Compatibility alias.

    Some older project code may call generate_seo_package().
    """
    return generate_seo(
        script
    )


__all__ = [
    "generate_seo",
    "generate_seo_package",
]