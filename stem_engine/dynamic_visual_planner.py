
"""Deterministic evidence-based visual planning."""

import re

DATE_PATTERN = re.compile(
    r"\b(?:"
    r"\d{1,2}(?:st|nd|rd|th)\s+century(?:\s+(?:BC|BCE|AD|CE))?"
    r"|(?:AD|CE)\s+\d{1,4}"
    r"|\d{1,4}\s+(?:BC|BCE|AD|CE)"
    r"|(?:1[0-9]{3}|20[0-9]{2})"
    r")\b",
    re.IGNORECASE,
)


def date_order(label):
    text = label.lower()
    number = int(re.search(r"\d+", text).group())
    ancient = bool(re.search(r"\b(?:bc|bce)\b", text))

    if "century" in text:
        number = (number - 1) * 100 + 50

    return -number if ancient else number


def protected_scene(scene):
    route = scene.get("scientific_route") or {}
    context = scene.get("scientific_context") or {}

    return bool(
        route.get("scientific_animation")
        or route.get("selected_dimension") == "3d"
        or context.get("supported")
        or scene.get("action_narration_ready")
        or scene.get("segment_timings")
        or len(scene.get("narration_segments") or []) > 1
        or scene.get("visual_strategy") != "text"
    )


def extract_timeline(narration):
    events = []

    sentences = re.split(
        r"(?<=[.!?])\s+",
        narration.strip()
    )

    for sentence in sentences:
        matches = list(DATE_PATTERN.finditer(sentence))

        # Avoid ambiguous ranges or multiple dates.
        if len(matches) != 1:
            continue

        if re.search(
            r"\b(?:may|might|possibly|uncertain)\b",
            sentence,
            re.I
        ):
            continue

        if not 5 <= len(sentence.split()) <= 35:
            continue

        label = matches[0].group()

        events.append({
            "date": label,
            "order": date_order(label),
            "description": sentence,
            "source": "existing_narration"
        })

    unique = {}

    for event in events:
        unique.setdefault(
            event["order"],
            event
        )

    return sorted(
        unique.values(),
        key=lambda event: event["order"]
    )


def plan_dynamic_visual(scene, package):
    if protected_scene(scene):
        return None

    subject = str(package.get("subject", "")).lower()
    topic = str(package.get("topic", "")).lower()

    historical = (
        subject == "history"
        or bool(re.search(
            r"\b(?:history|historical|timeline)\b",
            topic
        ))
    )

    if not historical:
        return None

    narration = scene.get("narration") or ""
    events = extract_timeline(narration)

    if not 1 <= len(events) <= 4:
        return None

    # Preserve narration order for synchronization.
    positions = [
        narration.find(event["description"])
        for event in events
    ]

    if positions != sorted(positions):
        return None

    return {
        "kind": "timeline",
        "title": scene.get("scene_title") or "Timeline",
        "events": events,
        "provenance": "deterministic_narration_extraction",
        "factual_accuracy_verified": False,
        "requires_review": True,
        "additional_ai_calls": 0
    }


# PHASE19D1_STRUCTURED_VISUALS

_previous_dynamic_planner = plan_dynamic_visual

def _visual_sentences(narration):
    return [
        sentence.strip()
        for sentence in re.split(
            r"(?<=[.!?])\s+", narration
        )
        if sentence.strip()
    ]


def _valid_visual_label(label):

    return bool(
        1 <= len(label.split()) <= 6
        and len(label) <= 48
        and re.fullmatch(
            r"[A-Za-z][A-Za-z0-9 /_-]*",
            label
        )
        and not re.search(
            r"\b(?:it|they|this|that|these|those)\b",
            label,
            re.I
        )
    )


def _visual_edges(narration):

    edges = []

    pattern = re.compile(
        r"^(.+?)\s+"
        r"(connects to|sends data to|"
        r"flows into|flows to|"
        r"leads to|returns to|"
        r"passes into|transfers data to)"
        r"\s+(.+?)[.!]?$",
        re.I
    )

    for sentence in _visual_sentences(narration):

        if re.search(
            r"\b(?:not|never|may|might|could|"
            r"unless|if|sometimes)\b",
            sentence,
            re.I
        ):
            continue

        match = pattern.fullmatch(sentence)

        if not match:
            continue

        start, relation, end = match.groups()

        start = re.sub(
            r"^the\s+", "", start, flags=re.I
        ).strip()

        end = re.sub(
            r"^the\s+", "", end, flags=re.I
        ).strip()

        if not (
            _valid_visual_label(start)
            and _valid_visual_label(end)
        ):
            continue

        if start.lower() == end.lower():
            continue

        edges.append({
            "source": start,
            "target": end,
            "relationship": relation,
            "description": sentence
        })

    return edges


def _closed_visual_cycle(edges):

    if not 3 <= len(edges) <= 5:
        return False

    starts = [
        edge["source"].lower()
        for edge in edges
    ]

    ends = [
        edge["target"].lower()
        for edge in edges
    ]

    return (
        len(set(starts)) == len(starts)
        and ends[:-1] == starts[1:]
        and ends[-1] == starts[0]
    )


def _comparison_visual(narration):

    pattern = re.compile(
        r"^(.+?)\s+(uses|requires|provides|"
        r"stores|processes|supports|produces)"
        r"\s+(.+?),?\s+"
        r"(?:whereas|while)\s+"
        r"(.+?)\s+(uses|requires|provides|"
        r"stores|processes|supports|produces)"
        r"\s+(.+?)[.!]?$",
        re.I
    )

    comparisons = []

    for sentence in _visual_sentences(narration):

        if re.search(
            r"\b(?:not|never|may|might|"
            r"could|unless|if)\b",
            sentence,
            re.I
        ):
            continue

        match = pattern.fullmatch(sentence)

        if not match:
            continue

        a, verb_a, value_a, b, verb_b, value_b = (
            match.groups()
        )

        if not (
            _valid_visual_label(a)
            and _valid_visual_label(b)
        ):
            continue

        if a.lower() == b.lower():
            continue

        if verb_a.lower() != verb_b.lower():
            continue

        if max(len(value_a), len(value_b)) > 90:
            continue

        comparisons.append({
            "left_label": a,
            "right_label": b,
            "relationship": verb_a,
            "left_value": value_a,
            "right_value": value_b,
            "description": sentence
        })

    return comparisons


def plan_dynamic_visual(scene, package):

    existing = _previous_dynamic_planner(
        scene, package
    )

    if existing:
        return existing

    if protected_scene(scene):
        return None

    if package.get("requested_dimension") == "3d":
        return None

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return None

    topic = str(package.get("topic", "")).lower()

    narration = scene.get("narration") or ""

    base = {
        "title": scene.get("scene_title") or "Concept",
        "provenance": "deterministic_narration_extraction",
        "factual_accuracy_verified": False,
        "requires_review": True,
        "additional_ai_calls": 0
    }

    if re.search(
        r"\b(?:cycle|cyclic|feedback loop)\b",
        topic
    ):

        edges = _visual_edges(narration)

        if _closed_visual_cycle(edges):
            return {
                **base,
                "kind": "cycle",
                "edges": edges
            }

        return None

    if re.search(
        r"\b(?:compare|comparison|versus|vs|"
        r"difference|differences)\b",
        topic
    ):

        comparisons = _comparison_visual(narration)

        if 1 <= len(comparisons) <= 3:

            pairs = {
                (
                    row["left_label"].lower(),
                    row["right_label"].lower()
                )
                for row in comparisons
            }

            if len(pairs) == 1:
                return {
                    **base,
                    "kind": "comparison",
                    "comparisons": comparisons
                }

        return None

    if re.search(
        r"\b(?:architecture|network|"
        r"system design|data flow)\b",
        topic
    ):

        edges = _visual_edges(narration)

        nodes = list(dict.fromkeys(
            value
            for edge in edges
            for value in (
                edge["source"],
                edge["target"]
            )
        ))

        if (
            2 <= len(edges) <= 5
            and 3 <= len(nodes) <= 6
        ):

            return {
                **base,
                "kind": "architecture",
                "nodes": nodes,
                "edges": edges
            }

    return None


# PHASE19E_VISUAL_AWARE
_19e_plan=plan_dynamic_visual

def plan_dynamic_visual(scene,package):
    from .educational_reliability import scientific_protected
    if scientific_protected(scene) or package.get('requested_dimension')=='3d': return None
    result=_19e_plan(scene,package)
    if not result or result.get('kind')!='timeline': return result
    from .knowledge_grounding import extract_evidence
    claims=extract_evidence(package.get('research_report'))['claims']
    # Date matching is an evidence consistency check, not fact verification.
    for event in result['events']:
        date=event['date']
        words=set(re.findall(r'[a-z]{4,}',event['description'].lower()))-{'with','from','that','this','were','have','been','century','during','first'}
        matches=[c for c in claims if any(m.group().casefold()==date.casefold() for m in DATE_PATTERN.finditer(c)) and len(words & set(re.findall(r'[a-z]{4,}',c.lower())))>=2]
        if not matches: return None
        if re.search(r'\b(?:first ever|first printed book|first in the world)\b',event['description'],re.I): return None
    result['date_evidence_consistency_checked']=True
    return result



# PHASE20A7_RELATIONSHIP_RECOVERY

import re as _a7_re

from copy import deepcopy as _a7_copy

from stem_engine.educational_reliability import (
    scientific_protected as _a7_scientific
)

_a7_previous_plan = plan_dynamic_visual


def _a7_canonicalize(plan):

    if not isinstance(plan, dict):
        return plan

    if plan.get("kind") not in (
        "architecture", "cycle"
    ):
        return plan

    result = _a7_copy(plan)

    names = {}

    def canonical(value):

        value = " ".join(str(value).split())

        key = value.casefold()

        if key not in names:
            names[key] = value

        return names[key]

    for node in result.get("nodes", []):
        canonical(node)

    edges = []
    seen = set()

    for edge in result.get("edges", []):

        item = _a7_copy(edge)

        item["source"] = canonical(item["source"])
        item["target"] = canonical(item["target"])

        key = (
            item["source"].casefold(),
            item["target"].casefold(),
            item.get("relationship", "").casefold()
        )

        if key[0] == key[1]:
            continue

        if key not in seen:

            seen.add(key)
            edges.append(item)

    result["nodes"] = list(names.values())
    result["edges"] = edges

    return result


def _a7_indirect_relationships(scene, package):

    if _a7_scientific(scene):
        return []

    if protected_scene(scene):
        return []

    if package.get("requested_dimension") == "3d":
        return []

    if scene.get("role") not in (
        "mechanism",
        "visual_demonstration",
        "objective_explanation",
        "model_explanation"
    ):
        return []

    knowledge = package.get(
        "structured_knowledge", {}
    )

    structure = knowledge.get(
        "structured_visual_knowledge", {}
    )

    if structure.get("kind") != "architecture":
        return []

    labels = structure.get("labels", [])

    if not 3 <= len(labels) <= 6:
        return []

    if not all(
        isinstance(label, str) and label.strip()
        for label in labels
    ):
        return []

    names = {
        label.casefold(): label
        for label in labels
    }

    if len(names) != len(labels):
        return []

    label_pattern = "|".join(
        _a7_re.escape(label)
        for label in sorted(
            labels, key=len, reverse=True
        )
    )

    pattern = (
        r"\b(" + label_pattern + r")"
        r"\s+communicates with\s+"
        r"(?:the\s+)?(" + label_pattern + r")"
        r"\s+(?:through|via)\s+"
        r"(?:the\s+)?(" + label_pattern + r")"
        r"\b"
    )

    narration = scene.get("narration", "")

    sentences = _a7_re.split(
        r"(?<=[.!?])\s+", narration
    )

    recovered = []

    for sentence in sentences:

        if _a7_re.search(
            r"\b(?:not|never|without|if|unless|"
            r"may|might|could|possibly|cannot|"
            r"would|hypothetically|whether)\b",
            sentence,
            _a7_re.I
        ):
            continue

        for match in _a7_re.finditer(
            pattern, sentence, _a7_re.I
        ):

            source, target, middle = [
                names[value.casefold()]
                for value in match.groups()
            ]

            if len({
                source.casefold(),
                target.casefold(),
                middle.casefold()
            }) != 3:
                continue

            recovered.append({
                "source_statement": match.group(0),
                "normalized_narration": (
                    f"{source} connects to {middle}. "
                    f"{middle} connects to {target}."
                )
            })

    return recovered


def plan_dynamic_visual(scene, package):

    existing = _a7_previous_plan(scene, package)

    if existing:
        return _a7_canonicalize(existing)

    candidates = _a7_indirect_relationships(
        scene, package
    )

    # Ambiguous multiple relationships are not
    # automatically merged.
    if len(candidates) != 1:
        return None

    item = candidates[0]

    temporary = _a7_copy(scene)

    temporary["narration"] = (
        item["normalized_narration"]
    )

    plan = _a7_previous_plan(
        temporary, package
    )

    if not plan:
        return None

    if plan.get("kind") != "architecture":
        return None

    plan = _a7_canonicalize(plan)

    if len(plan.get("nodes", [])) != 3:
        return None

    if len(plan.get("edges", [])) != 2:
        return None

    plan.update({
        "provenance":
            "deterministic_indirect_relationship_extraction",
        "source_statement":
            item["source_statement"],
        "original_narration_preserved": True,
        "factual_accuracy_verified": False,
        "requires_review": True,
        "additional_ai_calls": 0
    })

    return plan

