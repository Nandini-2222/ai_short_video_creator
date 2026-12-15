
import re

from copy import deepcopy

from .educational_reliability import (
    scientific_protected
)

from .visual_knowledge_extractor import (
    normalize
)


def clean_label(value):

    value = value.strip(" ,.;:")

    value = re.sub(
        r"^(?:the|a|an)\s+",
        "",
        value,
        flags=re.I
    )

    if not 1 <= len(value.split()) <= 10:
        return None

    if len(value) > 80:
        return None

    if re.search(
        r"^(?:it|they|this|that|which|these|those)\b",
        value,
        re.I
    ):
        return None

    return value


def extract_transformations(narration):

    results = []

    patterns = [

        (
            "transformation",
            r"\b(?P<actor>[\w -]+?)\s+"
            r"convert(?:s)?\s+"
            r"(?P<input>[\w -]+?)\s+"
            r"(?:back\s+)?into\s+"
            r"(?P<output>[\w -]+)"
        ),

        (
            "transformation",
            r"\b(?P<input>[\w -]+?)\s+"
            r"is converted\s+"
            r"(?:back\s+)?into\s+"
            r"(?P<output>[\w -]+)"
        ),

        (
            "split",
            r"\bdivid(?:es|ing)\s+"
            r"(?P<input>[\w -]+?)\s+into\s+"
            r"(?P<output>[\w -]+)"
        ),

        (
            "combine",
            r"\bmerg(?:es|ing)\s+"
            r"(?P<input>[\w -]+?)\s+"
            r"(?:back\s+)?together\s+"
            r"(?:in|into)\s+"
            r"(?P<output>[\w -]+)"
        )
    ]

    for sentence in re.split(
        r"(?<=[.!?])\s+",
        narration
    ):

        if re.search(
            r"\b(?:not|never|unless|if|"
            r"might|could|may)\b",
            sentence,
            re.I
        ):
            continue

        for primitive, pattern in patterns:

            for match in re.finditer(
                pattern,
                sentence,
                re.I
            ):

                groups = match.groupdict()

                input_label = clean_label(
                    groups["input"]
                )

                output_label = clean_label(
                    groups["output"]
                )

                if not input_label or not output_label:
                    continue

                if normalize(input_label) == normalize(
                    output_label
                ):
                    continue

                results.append({
                    "primitive": primitive,
                    "input": input_label,
                    "output": output_label,
                    "actor": clean_label(
                        groups.get("actor") or ""
                    ),
                    "source_narration": sentence,
                    "matched_text": match.group(0),
                    "requires_review": True
                })

    return results[:4]


def assignment_coverage(scene, assignment):

    narration = normalize(
        scene.get("narration", "")
    )

    labels = assignment.get("labels", [])

    covered = []

    for label in labels:

        normalized = normalize(label)

        if normalized and re.search(
            r"\b" + re.escape(normalized) + r"\b",
            narration
        ):
            covered.append(label)

    return {
        "required": labels,
        "mentioned": covered,
        "missing": [
            label for label in labels
            if label not in covered
        ],
        "semantic_coverage_verified": False
    }


def compile_scene(scene, package):

    if scientific_protected(scene):
        return None

    route = scene.get("scientific_route") or {}

    if (
        route.get("selected_dimension") == "3d"
        or package.get("requested_dimension") == "3d"
    ):
        return None

    if scene.get("visual_strategy") != "text":
        return None

    planning = package.get(
        "visual_aware_planning"
    ) or {}

    assignment = planning.get(
        "assignments", {}
    ).get(
        str(scene["scene_number"])
    )

    if not assignment:
        return None

    narration = scene.get("narration", "")

    transformations = extract_transformations(
        narration
    )

    if not transformations:
        return None

    return {
        "scene_number": scene["scene_number"],
        "kind": "independent_transformations",
        "title": scene.get("scene_title"),
        "transformations": transformations,
        "assignment_coverage": assignment_coverage(
            scene,
            assignment
        ),
        "provenance":
            "deterministic_narration_compiler",
        "sequence_verified": False,
        "cycle_closure_verified": False,
        "factual_accuracy_verified": False,
        "render_verified": False,
        "requires_review": True,
        "additional_ai_calls": 0
    }


def compile_package(package):

    original = deepcopy(package)

    candidates = []

    for scene in package.get("scenes", []):

        candidate = compile_scene(
            scene, package
        )

        if candidate:
            candidates.append(candidate)

    if package != original:
        raise RuntimeError(
            "Compiler modified source package"
        )

    return {
        "topic": package.get("topic"),
        "scene_count": len(
            package.get("scenes", [])
        ),
        "compiled_candidates": candidates,
        "candidate_count": len(candidates),
        "source_preserved": True,
        "production_ready": False,
        "additional_ai_calls": 0
    }



# PHASE21A9_COMPILER_SAFEGUARDS

_p21a9_extract = extract_transformations


def extract_transformations(narration):

    candidates = _p21a9_extract(narration)

    accepted = []

    for item in candidates:

        if any(
            re.search(
                r"^(?:it|them|they|this|that|"
                r"something|anything|these|those)\b",
                item.get(field) or "",
                re.I
            )
            for field in ("input", "output")
        ):
            continue

        item = deepcopy(item)

        if item.get("actor"):

            item["actor"] = re.sub(
                r"^(?:where|when|while)\s+",
                "",
                item["actor"],
                flags=re.I
            )

        accepted.append(item)

    return accepted


_p21a9_compile = compile_scene


def compile_scene(scene, package):

    candidate = _p21a9_compile(
        scene, package
    )

    if not candidate:
        return None

    coverage = candidate["assignment_coverage"]

    if coverage["missing"]:
        return None

    return candidate



# PHASE21A14_EXTENDED_PRIMITIVES

_p21a14_extract = extract_transformations


def extract_transformations(narration):

    results = _p21a14_extract(narration)

    patterns = [

        (
            "combine",
            r"\bcombin(?:es|ing)\s+"
            r"(?P<input>[\w -]+?)\s+into\s+"
            r"(?P<output>[\w -]+)"
        ),

        (
            "transformation",
            r"\b(?P<actor>[\w -]+?)\s+"
            r"transform(?:s)?\s+"
            r"(?P<input>[\w -]+?)\s+into\s+"
            r"(?P<output>[\w -]+)"
        ),

        (
            "transformation",
            r"\b(?P<actor>[\w -]+?)\s+"
            r"break(?:s)?\s+down\s+"
            r"(?P<input>[\w -]+?)"
            r",\s*releasing\s+"
            r"(?P<output>[\w -]+)"
        )
    ]

    for sentence in re.split(
        r"(?<=[.!?])\s+",
        narration
    ):

        if re.search(
            r"\b(?:not|never|unless|if|"
            r"might|could|may|would)\b",
            sentence,
            re.I
        ):
            continue

        for primitive, pattern in patterns:

            for match in re.finditer(
                pattern, sentence, re.I
            ):

                groups = match.groupdict()

                input_label = clean_label(
                    groups["input"]
                )

                output_label = clean_label(
                    groups["output"]
                )

                if not input_label or not output_label:
                    continue

                if normalize(input_label) == normalize(
                    output_label
                ):
                    continue

                if primitive == "combine":

                    if not (
                        "sorted" in input_label.lower()
                        and "sorted array" in
                        output_label.lower()
                    ):
                        primitive_used = "transformation"

                    else:
                        primitive_used = "combine"

                else:
                    primitive_used = primitive

                results.append({
                    "primitive": primitive_used,
                    "input": input_label,
                    "output": output_label,
                    "actor": clean_label(
                        groups.get("actor") or ""
                    ),
                    "source_narration": sentence,
                    "matched_text": match.group(0),
                    "requires_review": True
                })

        sorting = re.search(
            r"\b(?:recursively\s+)?sorts?\s+"
            r"(?P<input>each half of the original array"
            r"|each subarray|each half"
            r"|the subarrays|the array)\b",
            sentence,
            re.I
        )

        if sorting and re.search(
            r"\b(?:array|subarray|sorting)\b",
            narration,
            re.I
        ):

            results.append({
                "primitive": "sort",
                "input": sorting.group("input"),
                "output": "Sorted elements",
                "actor": None,
                "source_narration": sentence,
                "matched_text": sorting.group(0),
                "requires_review": True
            })

    unique = []
    seen = set()

    for item in results:

        key = (
            item["primitive"],
            normalize(item["input"]),
            normalize(item["output"])
        )

        if key in seen:
            continue

        seen.add(key)
        unique.append(item)

    return unique[:4]
