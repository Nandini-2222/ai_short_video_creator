
"""Conservative evidence structures. Classification hints are not verified facts."""
import re

def extract_knowledge(topic, report):
    from .knowledge_grounding import extract_evidence
    from .adaptive_scene_planner import extract_research_stages, evidence_topic_words
    evidence=extract_evidence(report)
    claims=evidence['claims']; words=evidence_topic_words(topic)
    relevant=[c for c in claims if len(words & evidence_topic_words(c)) >= min(2,len(words))] if words else []
    stages=extract_research_stages({'topic':topic},report)
    text=topic.casefold()
    if re.search(r'\b(compare|versus|vs|comparison|difference)\b',text): kind='comparison'; stages=[]
    elif re.search(r'\b(cycle|cyclic|feedback|loop)\b',text): kind='cyclic_process'; stages=[]
    elif re.search(r'\b(algorithm|sorting|search algorithm)\b',text): kind='algorithm'
    elif re.search(r'\b(history|historical|timeline|revolution)\b',text): kind='timeline'; stages=[]
    elif re.search(r'\b(formula|equation|calculate|theorem|law)\b',text): kind='mathematical'; stages=[]
    elif re.search(r'\b(architecture|components|system design)\b',text): kind='architecture'; stages=[]
    elif stages: kind='linear_process'
    else: kind='general_concept'
    formulas=[]; events=[]; components=[]
    for claim in relevant:
        if kind=='mathematical' and re.search(r'\b[A-Za-z][A-Za-z0-9_]*\s*=\s*[^.;]+',claim): formulas.append(claim)
        if kind=='timeline' and re.search(r'\b(?:1[0-9]{3}|20[0-9]{2})\b',claim): events.append(claim)
        if kind=='architecture' and re.search(r'\b(?:components|modules|layers)\b',claim,re.I): components.append(claim)
    return {'kind':kind,'ordered_stages':stages,'formula_evidence':formulas,'timeline_evidence':events,'component_evidence':components,'relevant_claims':relevant,'sources':evidence['sources'],'evidence_status':evidence['status'],'requires_review':True,'factual_accuracy_verified':False,'additional_ai_calls':0}



# PHASE20A3_STRUCTURED_EXTRACTION

import re as _a3_re

_a3_previous_extract = extract_knowledge


def _a3_normalize(value):

    return " ".join(
        _a3_re.findall(
            r"[a-z0-9]+",
            str(value).lower()
        )
    )


def _a3_noise(claim):

    patterns = [
        r"^this lesson is adapted",
        r"^parents can use",
        r"^here,? we will look",
        r"^learn the key differences",
        r"^last updated",
        r"^click here",
        r"^subscribe",
        r"^read more"
    ]

    return any(
        _a3_re.search(
            pattern,
            claim,
            _a3_re.I
        )
        for pattern in patterns
    )


def _a3_claims(report, existing):

    claims = list(
        existing.get("relevant_claims", [])
    )

    if isinstance(report, str):

        match = _a3_re.search(
            r"(?ms)^## Summary\s*\n(.*?)(?=^## |\Z)",
            report
        )

        if match:

            claims.insert(
                0,
                match.group(1).strip()
            )

        match = _a3_re.search(
            r"(?ms)^## Key Facts\s*\n(.*?)(?=^## |\Z)",
            report
        )

        if match:

            for line in match.group(1).splitlines():

                fact = _a3_re.sub(
                    r"^\s*\d+[.)]\s*",
                    "",
                    line
                ).strip()

                if fact:
                    claims.append(fact)

    unique = []
    seen = set()

    for claim in claims:

        claim = str(claim).strip()

        normalized = _a3_normalize(claim)

        if (
            not normalized
            or normalized in seen
            or _a3_noise(claim)
        ):
            continue

        unique.append(claim)
        seen.add(normalized)

    return unique


def _a3_parse_labels(value):

    value = value.strip().rstrip(".")

    parts = _a3_re.split(
        r",\s*(?:and\s+)?|\s+and\s+",
        value,
        flags=_a3_re.I
    )

    labels = []

    for part in parts:

        label = _a3_re.sub(
            r"^(?:the|a|an)\s+",
            "",
            part.strip(),
            flags=_a3_re.I
        )

        if not _a3_re.fullmatch(
            r"[A-Za-z][A-Za-z0-9 /-]{1,47}",
            label
        ):
            return []

        if not 1 <= len(label.split()) <= 6:
            return []

        if _a3_re.search(
            r"\b(?:it|they|this|these|those|"
            r"may|might|should|which|where)\b",
            label,
            _a3_re.I
        ):
            return []

        labels.append(label)

    normalized = [
        _a3_normalize(label)
        for label in labels
    ]

    if len(set(normalized)) != len(labels):
        return []

    if not 3 <= len(labels) <= 6:
        return []

    return labels


def _a3_cycle_structure(topic, claims):

    candidates = []

    for claim in claims:

        if _a3_re.search(
            r"\b(?:not|optional|alternative|"
            r"parallel|might|may|either)\b",
            claim,
            _a3_re.I
        ):
            continue

        match = _a3_re.search(
            r"\b(?:stages|steps|phases)"
            r"[^.;:]{0,90}?"
            r"(?:\bare\b|\binclude\b|"
            r"\bcomprise\b|:)\s*"
            r"([^.;]+)",
            claim,
            _a3_re.I
        )

        if not match:
            continue

        labels = _a3_parse_labels(
            match.group(1)
        )

        if labels:

            candidates.append({
                "labels": labels,
                "evidence": claim
            })

    if not candidates:
        return None

    signatures = {
        tuple(
            _a3_normalize(label)
            for label in item["labels"]
        )
        for item in candidates
    }

    if len(signatures) != 1:
        return None

    selected = candidates[0]

    closure = next(
        (
            claim for claim in claims
            if _a3_re.search(
                r"\b(?:back again|back to|"
                r"returns to|repeats|"
                r"continuous movement|"
                r"continuous cycle)\b",
                claim,
                _a3_re.I
            )
            and not _a3_re.search(
                r"\b(?:not|never|might|may)\b",
                claim,
                _a3_re.I
            )
        ),
        None
    )

    return {
        "kind": "cyclic_process",
        "labels": selected["labels"],
        "stage_evidence": selected["evidence"],
        "repetition_evidence": closure,
        "explicit_edge_evidence": [],
        "ordering_basis": "source_list_order",
        "closure_verified": False,
        "requires_review": True,
        "factual_accuracy_verified": False
    }


def _a3_architecture_structure(topic, claims):

    candidates = []

    for claim in claims:

        if _a3_re.search(
            r"\b(?:not|optional|alternative|"
            r"might|may|either)\b",
            claim,
            _a3_re.I
        ):
            continue

        match = _a3_re.search(
            r"\b(?:splits|divides|separates)"
            r"\s+[^.;]{1,65}?\s+into\s+"
            r"(.+?)"
            r"(?=\s+(?:that|which|where)\b|[.;]|$)",
            claim,
            _a3_re.I
        )

        if not match:

            match = _a3_re.search(
                r"\b(?:components|tiers|layers|"
                r"modules|subsystems)\s+"
                r"(?:are|include|comprise)\s+"
                r"([^.;]+)",
                claim,
                _a3_re.I
            )

        if not match:
            continue

        labels = _a3_parse_labels(
            match.group(1)
        )

        if labels:

            candidates.append({
                "labels": labels,
                "evidence": claim
            })

    if not candidates:
        return None

    signatures = {
        tuple(sorted(
            _a3_normalize(label)
            for label in item["labels"]
        ))
        for item in candidates
    }

    if len(signatures) != 1:
        return None

    selected = candidates[0]

    components = []

    for label in selected["labels"]:

        normalized = _a3_normalize(label)

        supporting = [
            claim for claim in claims
            if normalized in _a3_normalize(claim)
        ]

        components.append({
            "label": label,
            "supporting_claims": supporting[:4]
        })

    return {
        "kind": "architecture",
        "labels": selected["labels"],
        "components": components,
        "component_list_evidence":
            selected["evidence"],
        "explicit_edge_evidence": [],
        "ordering_basis": "source_list_order",
        "requires_review": True,
        "factual_accuracy_verified": False
    }


def extract_knowledge(topic, report):

    result = _a3_previous_extract(
        topic, report
    )

    kind = result.get("kind")

    if kind not in (
        "architecture",
        "cyclic_process"
    ):
        return result

    claims = _a3_claims(
        report, result
    )

    if kind == "cyclic_process":

        structure = _a3_cycle_structure(
            topic, claims
        )

        if structure:

            result["cyclic_stages"] = (
                structure["labels"]
            )

            result["structured_visual_knowledge"] = (
                structure
            )

    elif kind == "architecture":

        structure = _a3_architecture_structure(
            topic, claims
        )

        if structure:

            result["architecture_components"] = (
                structure["labels"]
            )

            result["structured_visual_knowledge"] = (
                structure
            )

            result["component_evidence"] = list(
                dict.fromkeys(
                    [
                        structure["component_list_evidence"]
                    ] + result.get(
                        "component_evidence", []
                    )
                )
            )

    result["relevant_claims"] = claims
    result["additional_ai_calls"] = 0
    result["factual_accuracy_verified"] = False
    result["requires_review"] = True

    return result




# PHASE21A3_EVIDENCE_CLASSIFICATION

from .knowledge_grounding import extract_evidence

_p21_previous_extract = extract_knowledge


_P21_NOISE = re.compile(
    r"^title:|^by:|^ans\s*:|"
    r"^create an account|"
    r"^here(?:'s| are| is)|"
    r"^let.s break|"
    r"^a brief treatment|"
    r"\bunit\s+\d+\s*:|"
    r"\bshow less\b|"
    r"\bhome\s*>|"
    r"\bsubscribe\b|"
    r"\bclick here\b|"
    r"\barr_\b",
    re.I
)


def clean_structural_claims(claims):

    result = []
    seen = set()

    for claim in claims:

        if not isinstance(claim, str):
            continue

        claim = claim.strip()

        if _P21_NOISE.search(claim):
            continue

        if len(claim.split()) < 6:
            continue

        if re.search(r"[:?-]\s*\d+[.]?$", claim):
            continue

        key = _a3_normalize(claim)

        if not key or key in seen:
            continue

        seen.add(key)
        result.append(claim)

    return result


def classify_evidence_structure(topic, claims, original_kind):

    if original_kind != "general_concept":
        return original_kind

    text = " ".join(claims)

    algorithm_patterns = [
        r"\b(?:sorting|searching|optimization)\s+"
        r"(?:algorithm|technique|method)\b",

        r"\bdivide and conquer\b",

        r"\brecursively sort\b",

        r"\b(?:algorithm)\b"
    ]

    mechanism_patterns = [
        r"\b(?:operating|working) principle\b",

        r"\b(?:pump|motor|actuator)\b.{0,100}"
        r"\b(?:pushes|drives|forces|moves)\b",

        r"\b(?:electrical|chemical|mechanical)"
        r"\s+energy\b.{0,80}"
        r"\b(?:converts|converted|conversion)\b",

        r"\b(?:electric current|fluid pressure)\b"
        r".{0,100}\b(?:drive|drives|forces|moves)\b"
    ]

    algorithm_hits = sum(
        bool(re.search(pattern, text, re.I))
        for pattern in algorithm_patterns
    )

    mechanism_hits = sum(
        bool(re.search(pattern, text, re.I))
        for pattern in mechanism_patterns
    )

    if algorithm_hits >= 2:
        return "algorithm"

    if mechanism_hits >= 1:
        return "mechanism"

    return original_kind


def extract_operation_headings(claims):

    operations = {}

    for claim in claims:

        match = re.match(
            r"^([A-Za-z][A-Za-z -]{1,35}):\s*(.+)$",
            claim
        )

        if not match:
            continue

        label, explanation = match.groups()

        if len(label.split()) > 4:
            continue

        if len(explanation.split()) < 5:
            continue

        key = label.casefold()

        if key not in operations:

            operations[key] = {
                "label": label,
                "evidence": explanation,
                "source_claim": claim
            }

    if not 2 <= len(operations) <= 8:
        return []

    return list(operations.values())


def extract_knowledge(topic, report):

    result = _p21_previous_extract(topic, report)

    evidence = extract_evidence(report)

    claims = clean_structural_claims(
        evidence.get("claims", [])
    )

    original_kind = result.get(
        "kind", "general_concept"
    )

    inferred_kind = classify_evidence_structure(
        topic,
        claims,
        original_kind
    )

    # Preserve the existing planner's supported categories.
    # Mechanism is initially a visual classification hint.

    if inferred_kind == "algorithm":

        result["kind"] = "algorithm"

        operations = extract_operation_headings(claims)

        if operations:

            result["operation_evidence"] = operations

    if inferred_kind == "timeline":

        result["timeline_evidence"] = [
            claim for claim in claims
            if re.search(
                r"\b(?:1[0-9]{3}|20[0-9]{2})\b|"
                r"\b\d{1,2}(?:st|nd|rd|th)\s+century\b",
                claim,
                re.I
            )
        ]

    blockers = []

    if (
        inferred_kind == "cyclic_process"
        and not result.get("cyclic_stages")
    ):

        blockers.append(
            "Missing explicitly identified cycle stages"
        )

    if (
        inferred_kind == "algorithm"
        and not result.get("operation_evidence")
        and not result.get("ordered_stages")
    ):

        blockers.append(
            "Missing distinct algorithm operation evidence"
        )

    if (
        inferred_kind == "timeline"
        and len(result.get("timeline_evidence", [])) < 2
    ):

        blockers.append(
            "Insufficient chronological event evidence"
        )

    if len(claims) < 4:

        blockers.append(
            "Insufficient usable research claims"
        )

    result["relevant_claims"] = claims

    result["visual_knowledge_kind"] = inferred_kind

    result["structural_evidence_report"] = {
        "original_kind": original_kind,
        "inferred_kind": inferred_kind,
        "usable_claim_count": len(claims),
        "removed_claim_count": (
            len(evidence.get("claims", [])) - len(claims)
        ),
        "blockers": blockers,
        "structure_ready": not blockers,
        "factual_accuracy_verified": False,
        "requires_review": True,
        "additional_ai_calls": 0
    }

    return result




# PHASE22B2_EVIDENCE_CLASSIFICATION

_p22_previous_extract = extract_knowledge


def extract_knowledge(topic, report):

    result = _p22_previous_extract(topic, report)

    claims = result.get("relevant_claims", [])

    text = " ".join(claims)

    kind = result.get("kind")

    if kind == "general_concept":

        algorithm_evidence = re.search(
            r"\b(?:sorting|searching)\s+algorithm\b|"
            r"\b\w+\s+sort\s+algorithm\b|"
            r"\b(?:algorithm|array)\b.{0,100}"
            r"\b(?:iterates|shifts|compares|places)\b",
            text,
            re.I
        )

        if algorithm_evidence:

            result["kind"] = "algorithm"

            result["visual_knowledge_kind"] = "algorithm"

    result["classification_revision"] = "phase22b2"

    result["factual_accuracy_verified"] = False

    return result
