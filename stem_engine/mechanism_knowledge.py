
import re

from functools import lru_cache


@lru_cache(maxsize=1)
def language_model():

    import spacy

    return spacy.load(
        "en_core_web_sm",
        disable=["ner"]
    )


RELATION_TYPES = {

    "flow": {
        "flow", "move", "travel", "enter",
        "exit", "circulate", "pass", "leave"
    },

    "transfer": {
        "transfer", "absorb", "release",
        "transmit", "conduct", "exchange"
    },

    "transformation": {
        "convert", "transform", "compress",
        "expand", "decompose", "combine",
        "split", "separate"
    },

    "interaction": {
        "connect", "surround", "contain",
        "drive", "push", "pull", "rotate",
        "filter", "block", "support"
    },

    "property_change": {
        "heat", "cool", "increase",
        "decrease", "rise", "fall"
    }
}


def normalize(value):

    return " ".join(
        re.findall(r"[a-z0-9]+", value.lower())
    )


def clean_evidence(value):

    value = re.sub(
        r"\[\d+\]", "", str(value)
    )

    return re.sub(
        r"\s+", " ", value
    ).strip()


def evidence_sentences(claims):

    seen = set()

    for claim in claims:

        if not isinstance(claim, str):
            continue

        claim = clean_evidence(claim)

        if re.match(
            r"^(diagram|animation|image|video|"
            r"figure|click|read more)\s*[: ]",
            claim,
            re.I
        ):
            continue

        parts = re.split(
            r"\s+-\s+|(?<=[.!?])\s+",
            claim
        )

        for part in parts:

            part = part.strip(" -")

            if not 5 <= len(part.split()) <= 45:
                continue

            if part.endswith(":"):
                continue

            if not part.endswith((".", "!", "?")):
                part += "."

            key = normalize(part)

            if key not in seen:

                seen.add(key)

                yield part


def phrase(token):

    words = [
        item.text
        for item in sorted(
            token.subtree,
            key=lambda item: item.i
        )
        if not item.is_punct
    ]

    value = " ".join(words)

    value = re.sub(
        r"^(?:a|an|the)\s+",
        "",
        value,
        flags=re.I
    )

    if not 1 <= len(value.split()) <= 10:
        return None

    if re.match(
        r"^(it|they|them|this|that|"
        r"these|those|which|one)\b",
        value,
        re.I
    ):
        return None

    return value


def extract_mechanisms(claims):

    model = language_model()

    relationships = []

    seen = set()

    for sentence in evidence_sentences(claims):

        doc = model(sentence)

        if any(
            token.dep_ == "neg"
            or token.lower_ in {
                "if", "unless", "might",
                "could", "would", "may"
            }
            for token in doc
        ):
            continue

        for verb in doc:

            if verb.pos_ != "VERB":
                continue

            kind = next(
                (
                    name
                    for name, verbs
                    in RELATION_TYPES.items()
                    if verb.lemma_ in verbs
                ),
                None
            )

            if kind is None:
                continue

            subject = next(
                (
                    phrase(child)
                    for child in verb.children
                    if child.dep_ == "nsubj"
                ),
                None
            )

            if not subject:
                continue

            direct_object = next(
                (
                    phrase(child)
                    for child in verb.children
                    if child.dep_ in {
                        "dobj", "obj"
                    }
                ),
                None
            )

            locations = {}

            for child in verb.children:

                if child.dep_ != "prep":
                    continue

                for obj in child.children:

                    if obj.dep_ != "pobj":
                        continue

                    value = phrase(obj)

                    if value:

                        locations[
                            child.lower_
                        ] = value

            if not direct_object and not locations:
                continue

            signature = (
                kind,
                normalize(subject),
                verb.lemma_,
                normalize(direct_object or ""),
                tuple(sorted(locations.items()))
            )

            if signature in seen:
                continue

            seen.add(signature)

            relationships.append({

                "kind": kind,

                "subject": subject,

                "action": verb.lemma_,

                "object": direct_object,

                "locations": locations,

                "supporting_evidence": sentence,

                "provenance":
                    "deterministic_dependency_extraction",

                "requires_review": True,

                "factual_accuracy_verified": False
            })

    return {

        "relationships": relationships,

        "relationship_count": len(relationships),

        "mechanism_detected":
            len(relationships) >= 2,

        "additional_ai_calls": 0,

        "sequence_verified": False,

        "factual_accuracy_verified": False
    }


# PHASE21C4_RELATION_CLASSIFICATION

RELATION_TYPES["flow"].update({
    "transport", "carry"
})

_original_extract_mechanisms = extract_mechanisms


def extract_mechanisms(claims):

    report = _original_extract_mechanisms(claims)

    for relation in report["relationships"]:

        subject = normalize(relation["subject"])

        obj = normalize(
            relation.get("object") or ""
        )

        if relation["kind"] == "flow":

            if re.search(
                r"\b(heat|energy|thermal energy)\b",
                subject
            ):

                relation["kind"] = "transfer"

                relation["visual_semantics"] = (
                    "energy_transfer"
                )

            elif re.search(
                r"\b(current|electricity)\b",
                subject
            ):

                relation["visual_semantics"] = (
                    "electrical_flow"
                )

            else:

                relation["visual_semantics"] = (
                    "material_or_entity_flow"
                )

        elif relation["kind"] == "transfer":

            relation["visual_semantics"] = (
                "quantity_transfer"
            )

            if re.search(
                r"\b(force|torque|pressure)\b",
                obj
            ):

                relation["visual_semantics"] = (
                    "mechanical_transfer"
                )

        else:

            relation["visual_semantics"] = (
                relation["kind"]
            )

    return report



# PHASE22B2_COMPONENT_DESCRIPTIONS

_p22_previous_mechanisms = extract_mechanisms


def normalize_component_descriptions(claims):

    result = []

    for claim in claims:

        if not isinstance(claim, str):
            continue

        parts = re.split(r"\s+-\s+", claim)

        for part in parts:

            part = part.strip()

            match = re.fullmatch(
                r"([A-Za-z][A-Za-z /-]{1,50}):"
                r"\s*(.+)",
                part
            )

            if match:

                label, description = match.groups()

                first = description.split()[0]

                if (
                    first.casefold() in {
                        "absorb", "release", "regulate",
                        "transfer", "move", "carry",
                        "circulate", "convert",
                        "absorbs", "releases",
                        "regulates", "transfers",
                        "moves", "carries",
                        "circulates", "converts"
                    }
                ):

                    result.append(
                        label + " " +
                        description[0].lower() +
                        description[1:]
                    )

                    continue

            result.append(part)

    return result


def extract_mechanisms(claims):

    prepared = normalize_component_descriptions(
        claims
    )

    result = _p22_previous_mechanisms(prepared)

    invalid_subjects = {
        "release", "absorb", "regulate",
        "transfer", "convert", "move",
        "circulate"
    }

    relationships = [
        item for item in result["relationships"]
        if normalize(item["subject"])
        not in invalid_subjects
    ]

    result["relationships"] = relationships

    result["relationship_count"] = len(
        relationships
    )

    result["mechanism_detected"] = (
        len(relationships) >= 2
    )

    return result
