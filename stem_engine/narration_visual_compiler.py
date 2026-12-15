
"""Topic-independent compilation of explicitly narrated processes."""

import re
from copy import deepcopy

from .automatic_composite_planner import check_protection
from .universal_batch import validate_visual_labels


SUPPORTED_ROLES = {
    "mechanism",
    "application",
    "worked_example",
    "visual_demonstration",
    "objective_explanation",
    "deeper_explanation",
}


def compile_narrated_process(scene, content):

    if check_protection(scene):
        return None

    if scene.get("role") not in SUPPORTED_ROLES:
        return None

    narration = content.get("narration", "").strip()

    if re.search(
        r"\b(?:if|unless|otherwise|either|repeat|loop|cycle|"
        r"parallel|simultaneously|not|never|until|may|might)\b"
        r"|[0-9=<>%]",
        narration,
        re.I
    ):
        return None

    sentences = re.split(r"(?<=\.)\s+", narration)

    if not 2 <= len(sentences) <= 4:
        return None

    stages = []

    for index, sentence in enumerate(sentences):

        if index == 0:
            marker = r"^First,\s+"

        elif index == len(sentences) - 1:
            marker = r"^(?:Finally|Lastly),\s+"

        else:
            marker = r"^(?:Next|Then),\s+"

        match = re.match(marker, sentence, re.I)

        if not match or not sentence.endswith("."):
            return None

        body = sentence[match.end():].strip()

        pattern = (
            r"^(?P<label>[A-Za-z][A-Za-z -]{1,39}?)"
            r"\s+(?P<verb>"
            r"checks|validates|converts|transforms|"
            r"selects|compares|creates|produces|"
            r"removes|separates|combines|transfers|"
            r"stores|retrieves|calculates|updates|"
            r"processes|identifies|generates|"
            r"filters|collects|receives|sends|"
            r"breaks|forms|builds|organizes|"
            r"reduces|increases|measures|"
            r"extracts|encodes|decodes|"
            r"executes|evaluates|constructs|"
            r"detects|absorbs|releases|"
            r"moves|flows|enters|leaves"
            r")\s+.+\.$"
        )

        parsed = re.fullmatch(pattern, body, re.I)

        if not parsed:
            return None

        label = parsed.group("label").strip()

        if label.lower().split()[0] in {
            "the", "a", "an", "it", "they",
            "this", "these", "those", "we"
        }:
            return None

        if re.fullmatch(
            r"(?:stage|step|node|item|part|component)",
            label,
            re.I
        ):
            return None

        if any(
            label.casefold() == stage["label"].casefold()
            for stage in stages
        ):
            return None

        if len(body) > 180:
            return None

        stages.append({
            "label": label[0].upper() + label[1:],
            "description": body[0].upper() + body[1:]
        })

    result = deepcopy(content)

    result["display_content"] = [
        stage["label"] for stage in stages
    ]

    result["component_content"] = {
        "title": content["title"],
        "stages": stages,
        "learning_takeaways": [
            stages[0]["description"],
            stages[-1]["description"]
        ]
    }

    if not validate_visual_labels(result, "process"):
        return None

    return result


def recover_complete_display(content):

    narration = content.get("narration", "").strip()

    sentences = re.split(r"(?<=[.!?])\s+", narration)

    candidates = []

    for sentence in sentences:

        sentence = sentence.strip()

        if not 8 <= len(sentence) <= 90:
            continue

        if not sentence.endswith("."):
            continue

        if re.search(r"[\{\}\[\]]", sentence):
            continue

        if re.match(
            r"^(?:Explain|Describe|Discuss|Understand|"
            r"Identify|The teacher|In this scene)\b",
            sentence,
            re.I
        ):
            continue

        if sentence not in candidates:
            candidates.append(sentence)

    if len(candidates) < 2:
        return None

    result = deepcopy(content)
    result["display_content"] = candidates[:4]

    return result


# PHASE13G_HYBRID_COMPILER

from functools import lru_cache

_original_process_compiler = compile_narrated_process


@lru_cache(maxsize=1)
def load_linguistic_model():

    import spacy

    return spacy.load(
        "en_core_web_sm",
        disable=["ner"]
    )


def valid_hybrid_label(label):

    if not isinstance(label, str):
        return False

    if not 2 <= len(label) <= 40:
        return False

    if not re.fullmatch(
        r"[A-Za-z][A-Za-z -]*",
        label
    ):
        return False

    if label.lower() in {
        "stage", "step", "process", "action",
        "it", "they", "this", "that"
    }:
        return False

    return True


def extract_stage_label(body, nlp):

    doc = nlp(body)

    # Prefer explicit named stages.
    # This also handles some dependency-parser errors.

    named = re.match(
        r"^(?:the\s+)?"
        r"([A-Za-z][A-Za-z -]{1,39}?)\s+"
        r"(?:breaks|groups|translates|checks|"
        r"validates|converts|produces|creates|"
        r"compares|selects|generates|removes|"
        r"transforms|separates|combines|"
        r"decides|builds|processes)\b",
        body,
        re.I
    )

    if named:

        label = named.group(1).strip()

        if valid_hybrid_label(label):
            return label

    # Passive voice: retain the actual action word
    # rather than inventing a new technical term.

    passive = re.search(
        r"\b(?:is|are|was|were)\s+"
        r"([A-Za-z]+(?:ed|en))\b",
        body,
        re.I
    )

    if passive:

        label = passive.group(1)

        if valid_hybrid_label(label):
            return label

    # Dependency-based active or imperative extraction.

    sentences = list(doc.sents)

    if len(sentences) != 1:
        return None

    root = sentences[0].root

    if root.pos_ != "VERB":
        return None

    # Prefer a meaningful subject phrase.

    for child in root.children:

        if child.dep_ == "nsubj":

            words = [
                token for token in child.subtree
                if token.dep_ != "det"
            ]

            if not words:
                continue

            label = doc[
                words[0].i:words[-1].i + 1
            ].text.strip()

            if (
                valid_hybrid_label(label)
                and label.lower() not in {
                    "signal", "query", "protein",
                    "water", "rna", "dna"
                }
            ):

                return label

    # Otherwise use a short, exact action phrase.

    end = root.i + 1

    for child in root.children:

        if (
            child.dep_ == "prt"
            and child.i == root.i + 1
        ):
            end = child.i + 1

    label = doc[root.i:end].text.strip()

    if valid_hybrid_label(label):
        return label

    return None


def compile_narrated_process(scene, content):

    # Preserve the existing successful compiler.

    original_result = _original_process_compiler(
        scene,
        content
    )

    if original_result is not None:
        return original_result

    if check_protection(scene):
        return None

    if scene.get("role") not in SUPPORTED_ROLES:
        return None

    narration = content.get("narration", "").strip()

    # Preserve conservative scientific safeguards.
    # Do not flatten branching or numerical processes.

    if re.search(
        r"\b(?:if|unless|otherwise|either|"
        r"repeat|loop|cycle|parallel|"
        r"simultaneously|not|never|until|"
        r"may|might)\b|[0-9=<>%]",
        narration,
        re.I
    ):
        return None

    sentences = re.split(
        r"(?<=\.)\s+",
        narration
    )

    if not 2 <= len(sentences) <= 4:
        return None

    try:

        nlp = load_linguistic_model()

    except (ImportError, OSError):

        # Safe fallback when spaCy is unavailable.

        return None

    stages = []

    for index, sentence in enumerate(sentences):

        if index == 0:

            marker = r"^First,\s+"

        elif index == len(sentences) - 1:

            marker = r"^(?:Finally|Lastly),\s+"

        else:

            marker = r"^(?:Next|Then),\s+"

        match = re.match(
            marker,
            sentence,
            re.I
        )

        if not match:
            return None

        body = sentence[match.end():].strip()

        if not body.endswith("."):
            return None

        if len(body) > 180:
            return None

        label = extract_stage_label(body, nlp)

        if not valid_hybrid_label(label):
            return None

        if any(
            stage["label"].casefold()
            == label.casefold()
            for stage in stages
        ):
            return None

        stages.append({
            "label": label[0].upper() + label[1:],
            "description": body[0].upper() + body[1:]
        })

    result = deepcopy(content)

    result["display_content"] = [
        stage["label"]
        for stage in stages
    ]

    result["component_content"] = {
        "title": content["title"],
        "stages": stages,
        "learning_takeaways": [
            stages[0]["description"],
            stages[-1]["description"]
        ]
    }

    # Existing strict narration alignment validation.

    if not validate_visual_labels(
        result,
        "process"
    ):
        return None

    return result



# PHASE15D2_DISPLAY_RECOVERY

from functools import lru_cache


@lru_cache(maxsize=1)
def _display_language_model():

    import spacy

    return spacy.load(
        "en_core_web_sm",
        disable=["ner"]
    )


_phase15_original_display_recovery = (
    recover_complete_display
)


def recover_complete_display(content):

    from copy import deepcopy
    from .educational_reliability import (
        display_problems
    )

    if not isinstance(content, dict):
        return None

    narration = content.get("narration", "")

    if not isinstance(narration, str):
        return None

    if not narration.strip():
        return None

    # Preserve existing valid display content.

    if not display_problems(content):
        return deepcopy(content)

    # First reuse the original sentence-based method.

    original = _phase15_original_display_recovery(
        deepcopy(content)
    )

    if (
        isinstance(original, dict)
        and not display_problems(original)
    ):
        return original

    # Fallback: extract complete noun phrases
    # directly from the existing narration.

    try:

        nlp = _display_language_model()

        doc = nlp(narration)

    except Exception:

        return None

    candidates = []
    seen = set()

    generic = {
        "thing", "things", "concept", "concepts",
        "topic", "topics", "information",
        "process", "stage", "stages",
        "step", "steps", "example", "examples"
    }

    for chunk in doc.noun_chunks:

        tokens = list(chunk)

        while tokens and (
            tokens[0].pos_ in {"DET", "PRON"}
            or tokens[0].is_space
        ):
            tokens.pop(0)

        if not tokens:
            continue

        if chunk.root.pos_ not in {
            "NOUN", "PROPN"
        }:
            continue

        if any(
            token.pos_ in {"PRON", "NUM"}
            for token in tokens
        ):
            continue

        if any(
            token.dep_ == "neg"
            for token in tokens
        ):
            continue

        label = doc[
            tokens[0].i : tokens[-1].i + 1
        ].text.strip()

        if not 2 <= len(tokens) <= 6:
            continue

        if not 5 <= len(label) <= 60:
            continue

        if chunk.root.lemma_.casefold() in generic:
            continue

        normalized = label.casefold()

        if normalized in seen:
            continue

        if not label[0].isalpha():
            continue

        # Preserve the actual phrase from narration.
        # Only capitalize its first character.

        label = label[0].upper() + label[1:]

        trial = {
            "narration": narration,
            "display_content": [label]
        }

        if display_problems(trial):
            continue

        seen.add(normalized)

        candidates.append({
            "label": label,
            "position": chunk.start,
            "word_count": len(tokens),
            "root": chunk.root.lemma_.casefold()
        })

    if len(candidates) < 2:
        return None

    # Remove redundant phrases sharing the same
    # noun root. Preserve narration order.

    selected = []
    roots = set()

    for candidate in candidates:

        if candidate["root"] in roots:
            continue

        roots.add(candidate["root"])

        selected.append(candidate["label"])

        if len(selected) == 4:
            break

    if len(selected) < 2:
        return None

    recovered = deepcopy(content)

    recovered["display_content"] = selected

    if display_problems(recovered):
        return None

    return recovered




# PHASE15G23_HYBRID_GRAMMAR

def _has_stage_predicate(model, clause, label):

    import re

    doc = model(clause)

    if any(
        token.idx < len(label)
        and token.dep_ in {
            "nsubj", "nsubjpass", "nsubj:pass"
        }
        and token.head.pos_ in {"VERB", "AUX"}
        for token in doc
    ):
        return True

    # The research assignment establishes that the
    # leading technical term represents a stage.
    # Test its predicate using a neutral subject.

    remainder = clause[len(label):].strip()

    if not remainder:
        return False

    if re.match(
        r"^(?:and|or|of|stage|stages|phase|phases|"
        r"process|,|;)\b",
        remainder,
        re.I
    ):
        return False

    probe = model("The stage " + remainder + ".")

    subjects = [
        token for token in probe
        if token.text.casefold() == "stage"
        and token.dep_ in {
            "nsubj", "nsubjpass", "nsubj:pass"
        }
        and token.head.pos_ in {"VERB", "AUX"}
    ]

    if not subjects:
        return False

    # Require a finite predicate, not merely a
    # technical term followed by a noun phrase.

    return any(
        "Fin" in token.head.morph.get("VerbForm")
        or any(
            child.pos_ == "AUX"
            and "Fin" in child.morph.get("VerbForm")
            for child in token.head.children
        )
        for token in subjects
    )


def compile_assigned_stage_process(scene, content):

    import re

    from copy import deepcopy

    from .educational_reliability import (
        assigned_stages,
        scientific_protected,
        normalize
    )

    from .automatic_composite_planner import (
        check_protection
    )

    from .universal_batch import validate_visual_labels

    if not isinstance(scene, dict):
        return None

    if not isinstance(content, dict):
        return None

    if scientific_protected(scene) or check_protection(scene):
        return None

    if scene.get("role") != "mechanism":
        return None

    stages = assigned_stages(scene)

    if not 2 <= len(stages) <= 4:
        return None

    if len(set(map(normalize, stages))) != len(stages):
        return None

    narration = content.get("narration", "")

    if not isinstance(narration, str):
        return None

    if re.search(
        r"\b(?:if|unless|otherwise|either|"
        r"parallel|simultaneously|repeat|"
        r"cycle|loop|never|until|not)\b",
        narration,
        re.I
    ):
        return None

    if re.search(r"\d|[=<>]", narration):
        return None

    model = _display_language_model()

    doc = model(narration)

    stage_pattern = "|".join(
        re.escape(stage)
        for stage in sorted(
            stages, key=len, reverse=True
        )
    )

    boundary_pattern = (
        r"(?:,\s*)?"
        r"\b(?:while|whereas|and|then)"
        r"\s+(?=(?:the\s+)?"
        r"(?:" + stage_pattern + r")\b)"
    )

    extracted = {}

    for sentence in doc.sents:

        text = sentence.text.strip()

        spans = []
        start = 0

        for boundary in re.finditer(
            boundary_pattern, text, re.I
        ):

            spans.append(
                (start, text[start:boundary.start()])
            )

            start = boundary.end()

        spans.append((start, text[start:]))

        for offset, raw_clause in spans:

            clause = raw_clause.strip(" ,;.")

            clause = re.sub(
                r"^(?:first|next|then|finally|lastly)"
                r"\s*,?\s+",
                "",
                clause,
                flags=re.I
            )

            clause = re.sub(
                r"^the\s+",
                "",
                clause,
                flags=re.I
            )

            for stage in stages:

                match = re.match(
                    re.escape(stage) + r"(?!\w)",
                    clause,
                    re.I
                )

                if not match:
                    continue

                remainder = clause[match.end():].strip()

                if not remainder:
                    continue

                if re.match(
                    r"^(?:and|or|stage|stages|phase|"
                    r"phases|process|of)\b",
                    remainder,
                    re.I
                ):
                    continue

                # Reject simple classification statements
                # produced by splitting an introductory list.

                if re.match(
                    r"^(?:is|are|was|were)\s+"
                    r"(?:(?:a|an|the)\s+)?"
                    r"(?:\w+\s+){0,4}"
                    r"(?:stage|stages|phase|phases|steps?)$",
                    remainder,
                    re.I
                ):
                    continue

                if not 5 <= len(clause.split()) <= 40:
                    continue

                if len(clause) > 180:
                    continue

                if not _has_stage_predicate(
                    model, clause, match.group()
                ):
                    continue

                if re.search(
                    r"\b(?:the|a|an|of|to|with|"
                    r"and|or|into|from|while)$",
                    clause,
                    re.I
                ):
                    continue

                description = (
                    clause[0].upper()
                    + clause[1:]
                    + "."
                )

                key = normalize(stage)

                if key not in extracted:

                    extracted[key] = {
                        "label": stage[0].upper() + stage[1:],
                        "description": description,
                        "position": sentence.start_char + offset
                    }

    if any(
        normalize(stage) not in extracted
        for stage in stages
    ):
        return None

    ordered = [
        extracted[normalize(stage)]
        for stage in stages
    ]

    positions = [
        item["position"] for item in ordered
    ]

    if positions != sorted(set(positions)):
        return None

    descriptions = [
        normalize(item["description"])
        for item in ordered
    ]

    if len(set(descriptions)) != len(descriptions):
        return None

    candidate = deepcopy(content)

    candidate["display_content"] = [
        item["label"] for item in ordered
    ]

    candidate["component_content"] = {
        "title": content["title"],
        "stages": [
            {
                "label": item["label"],
                "description": item["description"]
            }
            for item in ordered
        ],
        "learning_takeaways": [
            ordered[0]["description"],
            ordered[-1]["description"]
        ]
    }

    if not validate_visual_labels(
        candidate, "process"
    ):
        return None

    return candidate


_previous_hybrid_stage_compiler = compile_narrated_process


def compile_narrated_process(scene, content):

    from .educational_reliability import assigned_stages

    if assigned_stages(scene):

        return compile_assigned_stage_process(
            scene, content
        )

    return _previous_hybrid_stage_compiler(
        scene, content
    )

