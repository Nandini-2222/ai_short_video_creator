
import re
from difflib import SequenceMatcher
from itertools import combinations


TEACHING_PATTERN = re.compile(
    r"^(?:(?:first|next|then|finally|lastly|"
    r"subsequently|now)[,\s]+)*"
    r"(?:introduce|explain|describe|define|"
    r"discuss|demonstrate|analyze|analyse|"
    r"explore|understand|identify|summarize|"
    r"summarise|compare|outline|highlight)\b",
    re.I
)

META_PATTERN = re.compile(
    r"\b(?:the teacher|the instructor|"
    r"the narrator)\s+(?:also\s+)?"
    r"(?:begins|explains|describes|mentions|"
    r"emphasizes|emphasises|discusses|shows|"
    r"will|should)\b|"
    r"\bin a classroom setting\b|"
    r"\bin this scene,?\s+(?:we|you)\s+"
    r"(?:will|should|can)\b",
    re.I
)

INCOMPLETE_END = re.compile(
    r"\b(?:the|a|an|of|to|with|and|or|"
    r"into|from|such as|because|which|"
    r"for|by|making)\s*$",
    re.I
)


def scientific_protected(scene):

    route = scene.get("scientific_route") or {}
    context = scene.get("scientific_context") or {}

    return bool(
        context.get("supported")
        or route.get("scientific_animation")
        or scene.get("action_narration_ready")
        or len(scene.get("narration_segments") or []) > 1
        or scene.get("visual_motion_plan") is not None
        or route.get("route_type") not in (
            None, "generalized_2d"
        )
    )


def sentences(text):

    return [
        item.strip()
        for item in re.split(
            r"(?<=[.!?])\s+",
            text.strip()
        )
        if item.strip()
    ]


def normalize(text):

    return " ".join(
        re.findall(r"\w+", text.casefold())
    )


def assigned_stages(scene):

    if scientific_protected(scene):
        return []

    if scene.get("role") != "mechanism":
        return []

    match = re.search(
        r"Teach only these consecutive stages:"
        r"\s*(.+?)\.",
        scene.get("purpose", ""),
        re.I
    )

    if not match:
        return []

    labels = [
        item.strip()
        for item in match.group(1).split(",")
        if item.strip()
    ]

    return labels if 1 <= len(labels) <= 4 else []


def missing_assigned_stages(scene, narration):

    normalized = normalize(narration)

    return [
        label
        for label in assigned_stages(scene)
        if not re.search(
            r"(?<!\w)"
            + re.escape(normalize(label))
            + r"(?!\w)",
            normalized
        )
    ]


def display_problems(content):

    narration = content.get("narration", "")
    lines = content.get("display_content", [])

    problems = []

    if not isinstance(lines, list) or not lines:
        return ["Missing display content"]

    for raw in lines:

        if not isinstance(raw, str) or not raw.strip():
            problems.append("Empty display line")
            continue

        line = raw.strip()

        if len(line) > 90:
            problems.append("Display exceeds 90 characters")
            continue

        if re.search(r"[\{\}\[\]]", line):
            problems.append("Serialized display content")
            continue

        # PHASE15E2B_GENERATION_RELIABILITY
        if line.endswith(("-", "\u2013", "\u2014")):
            problems.append("Truncated display: " + line)
            continue

        if line.endswith((",", ";", ":", "'", '"')):
            problems.append("Unfinished display: " + line)
            continue

        if INCOMPLETE_END.search(line):
            problems.append("Incomplete phrase: " + line)
            continue

        # Detect genuine partial words without
        # rejecting ordinary singular/plural labels.

        if not re.search(
            r"(?<!\w)" + re.escape(line) + r"(?!\w)",
            narration,
            re.I
        ):

            matches = list(re.finditer(
                r"(?<!\w)"
                + re.escape(line)
                + r"(\w+)",
                narration,
                re.I
            ))

            if any(
                match.group(1).casefold()
                not in {"s", "es"}
                for match in matches
            ):
                problems.append(
                    "Truncated word: " + line
                )
                continue

            if re.search(
                r"\w+" + re.escape(line) + r"(?!\w)",
                narration,
                re.I
            ):
                problems.append(
                    "Partial starting word: " + line
                )

    # Detect a word split across adjacent lines.
    for first, second in zip(lines, lines[1:]):

        if not isinstance(first, str):
            continue

        if not isinstance(second, str):
            continue

        left = re.search(
            r"([A-Za-z]{3,})$",
            first.strip()
        )

        right = re.match(
            r"([a-z]{2,})\b",
            second.strip()
        )

        if left and right:

            joined = left.group(1) + right.group(1)

            if re.search(
                r"\b" + re.escape(joined) + r"\b",
                narration,
                re.I
            ):
                problems.append(
                    "Word split across display lines: "
                    + joined
                )

    return list(dict.fromkeys(problems))


def scene_issues(scene, content):

    issues = []

    narration = content.get("narration", "")

    def add(code, message):

        issues.append({
            "type": code,
            "severity": "error",
            "affected_scene": scene.get("scene_number"),
            "message": message
        })

    # Apply direct-narration checks to every role.
    for sentence in sentences(narration):

        if TEACHING_PATTERN.search(sentence):
            add(
                "direct_narration_required",
                "Narration contains a teaching instruction: "
                + sentence
            )
            break

    if META_PATTERN.search(narration):
        add(
            "meta_narration_detected",
            "Explain the concept directly, not the teacher."
        )

    # Preserve specialized scientific display formats.
    if scientific_protected(scene):
        return issues

    missing = missing_assigned_stages(
        scene, narration
    )

    if missing:
        add(
            "assigned_stage_coverage_missing",
            "Narration must explain assigned stages: "
            + ", ".join(missing)
        )

    problems = display_problems(content)

    if problems:
        add(
            "educational_display_incomplete",
            "; ".join(problems)
        )

    title = content.get(
        "title",
        scene.get("scene_title", "")
    ).strip()

    if re.fullmatch(
        r"(?:first|next|then|finally|lastly|"
        r"scene\s*\d+|learning objective\s*\d+)",
        title,
        re.I
    ):
        add(
            "educational_title_required",
            "Use a meaningful topic-specific title."
        )

    statements = [
        normalize(item)
        for item in sentences(narration)
        if len(item.split()) >= 7
    ]

    if any(
        SequenceMatcher(None, a, b).ratio() >= .95
        for a, b in combinations(statements, 2)
    ):
        add(
            "within_scene_repetition",
            "Narration repeats an explanation."
        )

    return issues


def validate_scene_reliability(scene, content):

    issues = scene_issues(scene, content)

    if issues:
        raise ValueError(
            "Content reliability: "
            + " | ".join(
                issue["message"] for issue in issues
            )
        )

    return True


def package_issues(package):

    result = []

    scenes = package.get("scenes", [])

    for scene in scenes:

        result.extend(scene_issues(scene, scene))

    for first, second in combinations(scenes, 2):

        if scientific_protected(first):
            continue

        if scientific_protected(second):
            continue

        # A summary is allowed to recap earlier facts.
        if second.get("role") == "summary":
            continue

        earlier = [
            normalize(item)
            for item in sentences(
                first.get("narration", "")
            )
            if len(item.split()) >= 8
        ]

        later = [
            normalize(item)
            for item in sentences(
                second.get("narration", "")
            )
            if len(item.split()) >= 8
        ]

        if any(
            SequenceMatcher(None, a, b).ratio() >= .95
            for a in earlier
            for b in later
        ):

            result.append({
                "type": "cross_scene_repetition",
                "severity": "error",
                "reference_scene": first["scene_number"],
                "affected_scene": second["scene_number"],
                "message":
                    "Explanation repeats an earlier scene."
            })

    return result



# PHASE15E3B_CONCEPT_COVERAGE

def assigned_concepts(scene):

    if scientific_protected(scene):
        return []

    match = re.search(
        r"Required concepts:\s*(.+?)\.",
        scene.get("purpose", ""),
        re.I
    )

    if not match:
        return []

    return [
        item.strip()
        for item in match.group(1).split(";")
        if item.strip()
    ]


def missing_assigned_concepts(scene, narration):

    normalized = normalize(narration)

    return [
        label
        for label in assigned_concepts(scene)
        if not re.search(
            r"(?<!\w)"
            + re.escape(normalize(label))
            + r"(?!\w)",
            normalized
        )
    ]


_previous_concept_scene_issues = scene_issues


def scene_issues(scene, content):

    issues = _previous_concept_scene_issues(
        scene, content
    )

    if scientific_protected(scene):
        return issues

    missing = missing_assigned_concepts(
        scene,
        content.get("narration", "")
    )

    if missing:

        issues.append({
            "type": "missing_assigned_concepts",
            "severity": "error",
            "affected_scene": scene.get("scene_number"),
            "message": (
                "Missing required concepts: "
                + ", ".join(missing)
            )
        })

    return issues




# PHASE15G3_FINAL_CONTENT_SAFETY

def display_formatting_artifacts(content):

    problems = []

    for index, line in enumerate(
        content.get("display_content") or []
    ):

        if not isinstance(line, str):
            continue

        if any(
            character in line
            for character in [
                "\\", "\n", "\r", "\t", "*", "`"
            ]
        ):

            problems.append(
                f"Display line {index + 1} "
                "contains formatting artifacts."
            )

    return problems


_previous_final_display_problems = display_problems


def display_problems(content):

    problems = list(
        _previous_final_display_problems(content)
    )

    problems.extend(
        display_formatting_artifacts(content)
    )

    return list(dict.fromkeys(problems))


_previous_final_scene_issues = scene_issues


def scene_issues(scene, content):

    issues = _previous_final_scene_issues(
        scene, content
    )

    if scientific_protected(scene):
        return issues

    artifacts = display_formatting_artifacts(content)

    if artifacts:

        issues.append({
            "type": "display_formatting_artifacts",
            "severity": "error",
            "affected_scene": scene.get("scene_number"),
            "message": "; ".join(artifacts)
        })

    return issues


def summary_coverage(package):

    required = []

    summaries = []

    for scene in package.get("scenes", []):

        if scientific_protected(scene):
            continue

        if scene.get("role") == "summary":

            summaries.append(scene)

            continue

        for label in (
            assigned_stages(scene)
            + assigned_concepts(scene)
        ):

            if normalize(label) not in [
                normalize(item) for item in required
            ]:

                required.append(label)

    if not required or not summaries:

        return {
            "applicable": False,
            "required": required,
            "covered": [],
            "missing": [],
            "coverage_ratio": None,
            "requires_review": False
        }

    narration = normalize(
        " ".join(
            scene.get("narration", "")
            for scene in summaries
        )
    )

    covered = []

    missing = []

    for label in required:

        if re.search(
            r"(?<!\w)"
            + re.escape(normalize(label))
            + r"(?!\w)",
            narration
        ):

            covered.append(label)

        else:

            missing.append(label)

    return {
        "applicable": True,
        "required": required,
        "covered": covered,
        "missing": missing,
        "coverage_ratio": (
            len(covered) / len(required)
        ),
        "requires_review": bool(missing),
        "summary_scene_numbers": [
            scene["scene_number"]
            for scene in summaries
        ]
    }



# PHASE17B42_LANGUAGE_VALIDATION
import unicodedata as _educational_unicode

def unexpected_narration_letters(text):
    return sorted({c for c in str(text) if c.isalpha() and not any(
        script in _educational_unicode.name(c, '')
        for script in ('LATIN', 'GREEK', 'MATHEMATICAL')
    )})

_previous_language_scene_issues = scene_issues

def scene_issues(scene, content):
    issues = list(_previous_language_scene_issues(scene, content))
    if not scientific_protected(scene):
        letters = unexpected_narration_letters(content.get('narration', ''))
        if letters:
            issues.append({'type': 'unexpected_narration_language',
                           'severity': 'error',
                           'affected_scene': scene.get('scene_number'),
                           'message': 'Use English narration; unexpected letters: ' + ''.join(letters)[:30]})
    return issues


# PHASE17R7_RELIABILITY

_previous_r7_display=display_problems
def display_problems(content):
    problems=list(_previous_r7_display(content))
    for line in content.get('display_content',[]):
        if not isinstance(line,str): continue
        line=line.strip()
        if re.search(r'(?:/|\b(?:and|or|with|of|to|a|an|the)\s+[a-z]{1,2})$',line) or (len(line)>=75 and not line.endswith(('.', '!', '?'))):
            problems.append('Potentially clipped display: '+line)
    return list(dict.fromkeys(problems))


# PHASE17R9_TARGETED_RELIABILITY


_r9_previous_scene_issues = scene_issues

def _r9_concrete_operation(sentence, scene):
    if scene.get("role") not in {
        "mechanism", "worked_example",
        "application", "visual_demonstration"
    }:
        return False

    return bool(re.match(
        r"^Compare\s+(?:"
        r"(?:the\s+)?target\s+with\s+(?:the\s+)?middle\s+element"
        r"|(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)"
        r"\s+first,\s+discard\b"
        r")",
        sentence.strip(),
        re.I
    ))

def scene_issues(scene, content):
    issues = _r9_previous_scene_issues(scene, content)

    flagged = [
        sentence for sentence in sentences(
            content.get("narration", "")
        )
        if TEACHING_PATTERN.search(sentence)
    ]

    if flagged and all(
        _r9_concrete_operation(sentence, scene)
        for sentence in flagged
    ):
        issues = [
            issue for issue in issues
            if issue.get("type") != "direct_narration_required"
        ]

    return issues


# PHASE19E_VISUAL_AWARE
_19e_display=display_problems

def display_problems(content):
    problems=list(_19e_display(content))
    narration=normalize(content.get('narration',''))
    for line in content.get('display_content') or []:
        if not isinstance(line,str): continue
        words=normalize(line).split()
        if len(words)>=5 and narration:
            # Only reject long labels with very little lexical support.
            overlap=len(set(words)&set(narration.split()))/len(set(words))
            if overlap<0.4: problems.append('Display unrelated to narration: '+line)
        if unexpected_narration_letters(line): problems.append('Unexpected display language: '+line)
    return list(dict.fromkeys(problems))


# PHASE21C2_DIRECT_NARRATION

DIRECT_EDUCATIONAL_PATTERN = re.compile(
    r"^(?:"
    r"let['?]s\s+(?:look at|discuss|explore|"
    r"examine|understand|learn about|talk about|"
    r"take a look at|see how)"
    r"|we(?:['?]ve| have)\s+(?:also\s+)?"
    r"(?:seen|looked at|discussed|learned about)"
    r"|(?:this|the)\s+(?:video|scene|animation)"
    r"\s+(?:will explain|will show|explains|shows)"
    r")\b",
    re.I
)

_production_scene_issues = scene_issues


def scene_issues(scene, content):

    issues = _production_scene_issues(
        scene, content
    )

    if scientific_protected(scene):
        return issues

    narration = content.get("narration", "")

    for sentence in sentences(narration):

        if DIRECT_EDUCATIONAL_PATTERN.search(sentence):

            issues.append({
                "type": "indirect_educational_narration",
                "severity": "error",
                "affected_scene": scene.get("scene_number"),
                "message": (
                    "Replace teaching introductions or "
                    "video commentary with direct factual "
                    "explanations: " + sentence
                )
            })

            break

    return issues
