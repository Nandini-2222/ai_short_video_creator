"""Conservative extraction of explicitly narrated linear sequences."""
import re
from copy import deepcopy


def recover_sequence(scene, content):
    if scene.get('role') not in {'mechanism','worked_example','visual_demonstration','objective_explanation','deeper_explanation'}:
        return None
    if (scene.get('scientific_context') or {}).get('supported') or (scene.get('scientific_route') or {}).get('scientific_animation'):
        return None
    text=content['narration'].strip()
    if re.search(r'\b(?:if|unless|otherwise|either|repeat|loop|cycle|parallel|simultaneously|not|never|until|may|might|can)\b|[0-9=<>%]',text,re.I):
        return None
    sentences=re.split(r'(?<=\.)\s+',text)
    if not 2 <= len(sentences) <= 4:
        return None
    stages=[]
    for i,sentence in enumerate(sentences):
        pattern = r'^First,\s+' if i==0 else (r'^(?:Finally|Lastly),\s+' if i==len(sentences)-1 else r'^(?:Next|Then),\s+')
        match=re.match(pattern,sentence,re.I)
        if not match or not sentence.endswith('.') or len(sentence)>180:
            return None
        body=sentence[match.end():].rstrip('.')
        if not 4 <= len(body.split()) or len(body)>60 or re.match(r'(?i)^(?:explain|define|describe|analyze|compare|it|they|this|these)\b',body):
            return None
        if not re.search(r'\b(?:is|are|moves|flows|enters|leaves|receives|sends|selects|updates|creates|produces|transfers|opens|closes|stores|reads|writes|passes|forms|changes|becomes)\b',body,re.I):
            return None
        if any(body.casefold()==x['label'].casefold() for x in stages):
            return None
        stages.append({'label':body,'description':sentence})
    result=deepcopy(content)
    result['component_content']={'title':content['title'],'stages':stages,'learning_takeaways':[stages[0]['description'],stages[-1]['description']]}
    return result



# PHASE12E2_NARRATION_RECOVERY

def recover_named_process(scene, content):

    import re
    from copy import deepcopy
    from .automatic_composite_planner import check_protection

    if check_protection(scene):
        return None

    if scene.get("role") not in {
        "mechanism",
        "worked_example",
        "visual_demonstration",
        "objective_explanation",
        "deeper_explanation"
    }:
        return None

    narration = content.get("narration", "").strip()

    if not narration:
        return None

    # Avoid converting conditional, cyclic or numerical
    # explanations into a misleading linear sequence.

    if re.search(
        r"\b(?:if|unless|otherwise|either|repeat|loop|cycle|"
        r"parallel|simultaneously|never|not|until|may|might)\b"
        r"|[0-9=<>%]",
        narration,
        re.I
    ):
        return None

    sentences = re.split(r"(?<=\.)\s+", narration)

    if not 2 <= len(sentences) <= 4:
        return None

    patterns = [
        (
            r"^(?:In [^,]+,\s*)?"
            r"(?:the\s+)?(?:first|second|third|fourth|final|last)"
            r"\s+(?:stage|step)\s+is\s+"
            r"(?P<label>[^,]+),\s*where\s+"
        ),
        (
            r"^(?P<label>[A-Za-z][A-Za-z -]{1,38}?)"
            r"\s+is\s+the\s+"
            r"(?:first|second|third|fourth|final|last)"
            r"\s+(?:stage|step)\s+where\s+"
        ),
        (
            r"^(?P<label>[A-Za-z][A-Za-z -]{1,38}?)"
            r"\s+follows,\s*where\s+"
        ),
        (
            r"^[^,.]{2,65}?\s+begins\s+with\s+"
            r"(?P<label>[^,]+),\s*where\s+"
        )
    ]

    stages = []

    for index, sentence in enumerate(sentences):

        sentence = sentence.strip()

        if not sentence.endswith("."):
            return None

        match = None

        for pattern in patterns:

            match = re.match(pattern, sentence, re.I)

            if match:
                break

        if match is None:
            return None

        # Explicit ordinal markers must agree with
        # the actual narration order.

        ordinal = re.search(
            r"\b(first|second|third|fourth|final|last)"
            r"\s+(?:stage|step)\b",
            match.group(0),
            re.I
        )

        if ordinal:

            word = ordinal.group(1).lower()

            expected = {
                "first": 0,
                "second": 1,
                "third": 2,
                "fourth": 3,
                "final": len(sentences) - 1,
                "last": len(sentences) - 1
            }[word]

            if index != expected:
                return None

        elif index == 0 and "begins with" not in match.group(0).lower():
            return None

        label = match.group("label").strip()

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z -]{1,39}",
            label
        ):
            return None

        if re.fullmatch(
            r"(?:stage|step|node|item|part|component)",
            label,
            re.I
        ):
            return None

        if any(
            label.casefold() == item["label"].casefold()
            for item in stages
        ):
            return None

        stages.append({
            "label": label[0].upper() + label[1:],
            "description": sentence
        })

    result = deepcopy(content)

    result["component_content"] = {
        "title": content["title"],
        "stages": stages,
        "learning_takeaways": [
            stages[0]["description"],
            stages[-1]["description"]
        ]
    }

    return result


def repair_process_display(content):

    from copy import deepcopy

    result = deepcopy(content)

    data = result.get("component_content") or {}

    stages = data.get("stages") or []

    if not 2 <= len(stages) <= 4:
        return result

    lines = []

    for stage in stages:

        label = stage.get("label", "").strip()

        if not label or len(label) > 90:
            return result

        lines.append(label)

    # Reuse validated stage labels rather than
    # inventing or truncating educational statements.

    result["display_content"] = lines

    return result


def contains_serialized_display(content):

    import re

    for line in content.get("display_content", []):

        if re.search(
            r"component_content|learning_takeaways|"
            r"^\s*(?:title|stages|nodes|connections)\s*:|"
            r"[\{\}\[\]]|['\"]label['\"]\s*:",
            line,
            re.I
        ):
            return True

    return False

