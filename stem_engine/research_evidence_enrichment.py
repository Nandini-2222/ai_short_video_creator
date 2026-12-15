
import re

from stem_engine.research_evidence_quality import (
    assess_research,
    distinct_claims,
    explanatory_claim
)

from stem_engine.knowledge_grounding import (
    extract_evidence
)


MAX_FOLLOWUP_REQUESTS = 4


def section(report, heading):

    match = re.search(
        r"(?ims)^##\s+"
        + re.escape(heading)
        + r"\s*\n(.*?)(?=^##\s|\Z)",
        report
    )

    return match.group(1).strip() if match else ""


def append_section(report, heading, additions):

    if not additions:
        return report

    match = re.search(
        r"(?ims)^##\s+"
        + re.escape(heading)
        + r"\s*\n(.*?)(?=^##\s|\Z)",
        report
    )

    extra = "\n".join(additions)

    if not match:

        return (
            report.rstrip()
            + "\n\n## "
            + heading
            + "\n"
            + extra
            + "\n"
        )

    existing = match.group(1).strip()

    replacement = (
        existing + "\n" + extra + "\n\n"
    )

    return (
        report[:match.start(1)]
        + replacement
        + report[match.end(1):]
    )


def merge_evidence(
    original,
    additional,
    label,
    labels
):

    base = extract_evidence(original)
    extra = extract_evidence(additional)

    existing = base.get("claims", [])
    candidates = extra.get("claims", [])

    if label:

        candidates = [
            claim for claim in candidates
            if explanatory_claim(
                claim, label, labels
            )
        ]

    combined, rejected = distinct_claims(
        existing + candidates
    )

    accepted = [
        claim for claim in combined
        if claim not in existing
    ][:3]

    if not accepted:
        return original, []

    # Preserve the original research report.
    # Add evidence to its existing fact section.

    existing_facts = section(
        original, "Key Facts"
    )

    numbers = re.findall(
        r"(?m)^\s*(\d+)[.)]",
        existing_facts
    )

    start = max(
        [int(n) for n in numbers],
        default=0
    ) + 1

    additions = [
        f"{start + i}. {claim}"
        for i, claim in enumerate(accepted)
    ]

    merged = append_section(
        original,
        "Key Facts",
        additions
    )

    # Preserve available source information.
    # Do not fabricate citations.

    extra_sources = section(
        additional, "Sources"
    )

    if extra_sources:

        old_sources = section(
            merged, "Sources"
        )

        new_lines = [
            line.strip()
            for line in extra_sources.splitlines()
            if line.strip()
            and line.strip() not in old_sources
        ]

        merged = append_section(
            merged,
            "Sources",
            new_lines
        )

    return merged, accepted


def enrich_research(
    topic,
    report,
    requester,
    max_requests=MAX_FOLLOWUP_REQUESTS
):

    if not isinstance(report, str):
        raise TypeError(
            "Research report must be text."
        )

    budget = max(
        0,
        min(
            MAX_FOLLOWUP_REQUESTS,
            int(max_requests)
        )
    )

    initial = assess_research(
        topic, report
    )

    current = initial
    merged = report
    attempts = []
    requested = set()

    for _ in range(budget):

        if current["evidence_sufficient"]:
            break

        missing = current[
            "missing_explanations"
        ]

        pending = [
            label for label in missing
            if label not in requested
        ]

        if pending:

            label = pending[0]

            query = (
                f"{topic} {label} "
                "definition function mechanism"
            )

        elif not current["required_labels"]:

            label = ""

            query = (
                f"{topic} principles "
                "mechanism examples limitations"
            )

        else:
            break

        if label in requested:
            break

        requested.add(label)

        attempt = {
            "label": label,
            "query": query,
            "accepted_claims": []
        }

        try:

            additional = requester(query)

            if not isinstance(additional, str):
                raise TypeError(
                    "Follow-up report must be text."
                )

            merged, accepted = merge_evidence(
                merged,
                additional,
                label,
                current["required_labels"]
            )

            attempt["accepted_claims"] = accepted

            attempt["status"] = (
                "evidence_added"
                if accepted
                else "no_new_qualifying_evidence"
            )

        except Exception as error:

            attempt["status"] = "failed"
            attempt["error"] = str(error)

        attempts.append(attempt)

        current = assess_research(
            topic, merged
        )

    return {
        "report": merged,
        "initial_assessment": initial,
        "final_assessment": current,
        "attempts": attempts,
        "followup_requests": len(attempts),
        "request_budget": budget,
        "remaining_missing_explanations":
            current["missing_explanations"],
        "evidence_sufficient":
            current["evidence_sufficient"],
        "factual_accuracy_verified": False,
        "requires_review": True
    }
