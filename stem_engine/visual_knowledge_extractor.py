
import re

from collections import defaultdict

from functools import lru_cache


@lru_cache(maxsize=1)
def language_model():

    import spacy

    return spacy.load(
        "en_core_web_sm",
        disable=["ner"]
    )


def normalize(value):

    return " ".join(
        re.findall(
            r"\w+",
            value.casefold()
        )
    )


def clean_fragments(claims):

    fragments = []
    seen = set()

    for claim in claims:

        if not isinstance(claim, str):
            continue

        claim = re.sub(
            r"\\?\[\d+(?:,\s*\d+)*\]",
            "",
            claim
        )

        claim = claim.replace("**", "")

        parts = re.split(
            r"\s+-\s+|(?<=[.!?])\s+",
            claim
        )

        for part in parts:

            part = part.strip(" >-")

            if not 5 <= len(part.split()) <= 65:
                continue

            if re.search(
                r"^(?:in a cycle diagram|"
                r"know about|let.s|"
                r"here.s|key term:)",
                part,
                re.I
            ):
                continue

            signature = normalize(part)

            if signature in seen:
                continue

            seen.add(signature)
            fragments.append(part)

    return fragments


def extract_named_processes(claims):

    model = language_model()

    evidence = defaultdict(list)

    for claim in clean_fragments(claims):

        document = model(claim)

        candidates = set()

        for token in document:

            if (
                token.pos_ in ("NOUN", "PROPN")
                and re.search(
                    r"(?:ification|ization|isation|"
                    r"ation|synthesis|lysis)$",
                    token.text,
                    re.I
                )
            ):

                candidates.add(
                    token.text.casefold()
                )

        for candidate in candidates:

            explicit_definition = re.search(
                r"\b"
                + re.escape(candidate)
                + r"\b\s*(?:"
                r":|"
                r"is the process|"
                r"is a process|"
                r"can turn|"
                r"converts?|"
                r"occurs|"
                r"immediately after"
                r")",
                claim,
                re.I
            )

            named_transformation = (
                re.search(
                    r"\b(?:convert|converts|converted|"
                    r"transform|transforming|"
                    r"absorb|absorbs|"
                    r"uptake|oxidize|"
                    r"releasing|break down)\b",
                    claim,
                    re.I
                )
                and re.search(
                    r"\b"
                    + re.escape(candidate)
                    + r"\b",
                    claim,
                    re.I
                )
            )

            if (
                explicit_definition
                or named_transformation
            ):

                evidence[candidate].append(claim)

    result = []

    for label, supporting_claims in evidence.items():

        result.append({
            "label": label,
            "supporting_claims":
                list(dict.fromkeys(supporting_claims))[:3],
            "ordering_verified": False
        })

    return result


def extract_mechanism_relations(claims):

    model = language_model()

    relations = []
    seen = set()

    supported_verbs = {
        "push", "send", "move", "drive",
        "force", "transfer", "convert",
        "connect", "flow", "carry",
        "absorb", "release", "produce",
        "reduce", "oxidize"
    }

    def phrase(token):

        words = [
            item.text
            for item in token.subtree
            if item.dep_ not in ("det", "punct")
        ]

        return " ".join(words).strip()

    for claim in clean_fragments(claims):

        if re.search(
            r"\b(?:may|might|could|"
            r"not|never|unless|if)\b",
            claim,
            re.I
        ):
            continue

        document = model(claim)

        for verb in document:

            if verb.lemma_ not in supported_verbs:
                continue

            subjects = [
                child for child in verb.children
                if child.dep_ == "nsubj"
            ]

            objects = [
                child for child in verb.children
                if child.dep_ in ("dobj", "obj")
            ]

            if len(subjects) != 1 or len(objects) != 1:
                continue

            subject = phrase(subjects[0])
            target = phrase(objects[0])

            if not subject or not target:
                continue

            if max(
                len(subject.split()),
                len(target.split())
            ) > 8:
                continue

            if subjects[0].pos_ == "PRON":
                continue

            if objects[0].pos_ == "PRON":
                continue

            signature = (
                normalize(subject),
                verb.lemma_,
                normalize(target)
            )

            if signature in seen:
                continue

            seen.add(signature)

            relations.append({
                "subject": subject,
                "action": verb.lemma_,
                "object": target,
                "supporting_claim": claim,
                "factual_accuracy_verified": False
            })

    return relations[:20]


def extract_dated_events(claims):

    events = []
    seen = set()

    pattern = re.compile(
        r"\b(?:1[0-9]{3}|20[0-9]{2})\b"
    )

    for claim in clean_fragments(claims):

        dates = pattern.findall(claim)

        if len(dates) != 1:
            continue

        if re.search(
            r"\b(?:possibly|perhaps|"
            r"uncertain|first ever)\b",
            claim,
            re.I
        ):
            continue

        year = int(dates[0])

        signature = (
            year,
            normalize(claim)
        )

        if signature in seen:
            continue

        seen.add(signature)

        events.append({
            "year": year,
            "description": claim,
            "supporting_claim": claim,
            "requires_review": True
        })

    return sorted(
        events,
        key=lambda item: item["year"]
    )


def extract_visual_knowledge(knowledge):

    kind = knowledge.get(
        "visual_knowledge_kind",
        knowledge.get("kind")
    )

    claims = knowledge.get(
        "relevant_claims", []
    )

    result = {
        "kind": kind,
        "operations": [],
        "named_processes": [],
        "relations": [],
        "dated_events": [],
        "visual_candidates_available": False,
        "sequence_verified": False,
        "cycle_closure_verified": False,
        "factual_accuracy_verified": False,
        "requires_review": True,
        "additional_ai_calls": 0
    }

    if kind == "algorithm":

        result["operations"] = knowledge.get(
            "operation_evidence", []
        )

    elif kind == "cyclic_process":

        result["named_processes"] = (
            extract_named_processes(claims)
        )

        result["relations"] = (
            extract_mechanism_relations(claims)
        )

    elif kind == "mechanism":

        result["relations"] = (
            extract_mechanism_relations(claims)
        )

    elif kind == "timeline":

        result["dated_events"] = (
            extract_dated_events(
                knowledge.get(
                    "timeline_evidence", []
                )
            )
        )

    result["visual_candidates_available"] = any(
        result[field]
        for field in (
            "operations",
            "named_processes",
            "relations",
            "dated_events"
        )
    )

    return result



# PHASE22B2_OPERATION_EXTRACTION

_p22_previous_visual_extract = extract_visual_knowledge

_p22_previous_named_processes = extract_named_processes


def extract_named_processes(claims):

    original = _p22_previous_named_processes(claims)

    result = [
        item for item in original
        if item["label"].casefold() not in {
            "equation", "definition", "information",
            "explanation", "classification",
            "illustration", "description"
        }
    ]

    existing = {
        normalize(item["label"])
        for item in result
    }

    for claim in claims:

        match = re.search(
            r"\b(?:steps|stages|processes)\b"
            r"[^.;:]{0,100}?"
            r"(?:\bare\b|\binclude\b|:)"
            r"\s*([^.;]+)",
            claim,
            re.I
        )

        if not match:
            continue

        labels = re.split(
            r",\s*(?:and\s+)?|\s+and\s+",
            match.group(1)
        )

        labels = [
            label.strip().rstrip(".")
            for label in labels
        ]

        if not 3 <= len(labels) <= 8:
            continue

        if not all(
            re.fullmatch(
                r"[A-Za-z][A-Za-z -]{1,45}",
                label
            )
            and len(label.split()) <= 4
            for label in labels
        ):
            continue

        for label in labels:

            key = normalize(label)

            if key in existing:
                continue

            evidence = [
                value for value in claims
                if re.search(
                    r"\b" + re.escape(label) + r"\b",
                    value,
                    re.I
                )
                and value != claim
            ]

            if not evidence:
                continue

            result.append({
                "label": label,
                "supporting_claims": evidence[:3],
                "ordering_verified": False
            })

            existing.add(key)

    return result


def extract_operation_evidence(claims):

    model = language_model()

    supported = {
        "compare", "shift", "insert", "remove",
        "place", "swap", "select", "merge",
        "divide", "split", "search", "update",
        "predict", "calculate", "adjust",
        "compute", "iterate", "sort"
    }

    operations = {}

    for claim in clean_fragments(claims):

        if re.search(
            r"\b(?:not|never|might|could|may)\b",
            claim,
            re.I
        ):
            continue

        document = model(claim)

        for token in document:

            if token.pos_ != "VERB":
                continue

            if token.lemma_ not in supported:
                continue

            objects = [
                child for child in token.children
                if child.dep_ in ("dobj", "obj")
            ]

            for obj in objects:

                if obj.pos_ == "PRON":
                    continue

                words = [
                    child.text
                    for child in obj.subtree
                    if child.dep_ not in ("det", "punct")
                ]

                target = " ".join(words)

                if not 1 <= len(target.split()) <= 6:
                    continue

                label = token.lemma_ + " " + target

                key = normalize(label)

                if key not in operations:

                    operations[key] = {
                        "label": label,
                        "evidence": claim,
                        "source_claim": claim,
                        "ordering_verified": False
                    }

    return list(operations.values())[:8]


def extract_visual_knowledge(knowledge):

    result = _p22_previous_visual_extract(knowledge)

    claims = knowledge.get("relevant_claims", [])

    if result["kind"] == "algorithm":

        if not result["operations"]:

            result["operations"] = (
                extract_operation_evidence(claims)
            )

    result["visual_candidates_available"] = any(
        result.get(field)
        for field in (
            "operations",
            "named_processes",
            "relations",
            "dated_events"
        )
    )

    return result
