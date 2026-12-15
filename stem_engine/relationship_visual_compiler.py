
from functools import lru_cache
import re


@lru_cache(maxsize=1)
def language_model():

    import spacy

    return spacy.load(
        "en_core_web_sm",
        disable=["ner"]
    )


ACTIONS = {
    "send", "receive", "transfer", "push",
    "pull", "absorb", "release", "produce",
    "generate", "convert", "drive", "move",
    "transport", "carry", "supply", "connect",
    "transmit", "compress", "expand", "lift",
    "heat", "cool", "rotate", "process",
    "store", "deliver", "pump", "emit",
    "reflect", "attract", "repel"
}


def clean_phrase(token, chunks):

    phrase = chunks.get(token.i, token.text)

    phrase = re.sub(
        r"^(the|a|an)\s+",
        "",
        phrase.strip(),
        flags=re.I
    )

    if (
        not phrase
        or len(phrase) > 55
        or len(phrase.split()) > 7
        or re.search(
            r"\b(it|they|this|that|these|those|them|which)\b",
            phrase,
            re.I
        )
    ):
        return None

    return phrase


def compile_relationships(package, scene):

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return []

    if package.get("requested_dimension") == "3d":
        return []

    if scene.get("visual_strategy") != "text":
        return []

    if scene.get("role") in (
        "introduction", "intro", "summary", "recap"
    ):
        return []

    if len(scene.get("narration_segments") or []) > 1:
        return []

    narration = str(scene.get("narration", ""))

    if not narration.strip():
        return []

    doc = language_model()(narration)

    chunks = {
        chunk.root.i: chunk.text
        for chunk in doc.noun_chunks
    }

    relationships = []
    seen = set()

    for sentence in doc.sents:

        if re.search(
            r"\b(not|never|unless|if|might|could|without)\b",
            sentence.text,
            re.I
        ):
            continue

        for verb in sentence:

            if (
                verb.pos_ != "VERB"
                or verb.lemma_ not in ACTIONS
            ):
                continue

            subjects = [
                child for child in verb.children
                if child.dep_ == "nsubj"
            ]

            objects = [
                child for child in verb.children
                if child.dep_ in ("dobj", "obj")
            ]

            if not subjects or not objects:
                continue

            subject = clean_phrase(
                subjects[0], chunks
            )

            obj = clean_phrase(
                objects[0], chunks
            )

            if not subject or not obj:
                continue

            destination = None
            preposition = None

            for child in verb.children:

                if (
                    child.dep_ == "prep"
                    and child.lower_ in (
                        "to", "into", "through", "from"
                    )
                ):

                    targets = [
                        t for t in child.children
                        if t.dep_ == "pobj"
                    ]

                    if targets:

                        destination = clean_phrase(
                            targets[0], chunks
                        )

                        preposition = child.lower_

                        if destination:
                            break

            key = (
                subject.lower(),
                verb.lemma_,
                obj.lower(),
                destination,
                preposition
            )

            if key in seen:
                continue

            seen.add(key)

            relationships.append({
                "subject": subject,
                "action": verb.text,
                "action_lemma": verb.lemma_,
                "object": obj,
                "destination": destination,
                "preposition": preposition,
                "evidence": sentence.text,
                "factual_accuracy_verified": False
            })

            if len(relationships) >= 2:
                return relationships

    return relationships
