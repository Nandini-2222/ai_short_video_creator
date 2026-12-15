
import re
import math


# -----------------------------------------
# 1. Planning configuration
# -----------------------------------------

SCOPE_BASE_SCENES = {
    "overview": 8,
    "specific_concept": 6,
    "comparison": 8,
    "practical_application": 7,
}

LEVEL_ADJUSTMENT = {
    "beginner": 0,
    "intermediate": 2,
    "advanced": 4,
}

LEVEL_SECONDS = {
    "beginner": 12,
    "intermediate": 16,
    "advanced": 20,
}

COMPLEXITY_KEYWORDS = {
    "mechanism",
    "process",
    "algorithm",
    "architecture",
    "calculate",
    "calculation",
    "equation",
    "formula",
    "interaction",
    "simulation",
    "compare",
    "comparison",
    "replication",
    "optimization",
    "synthesis",
    "transformation",
    "derive",
    "derivation",
    "relationship",
    "enzymes",
    "implementation",
    "mathematical",
    "structure",
    "working",
    "flow",
    "function",
}

ROLE_WEIGHTS = {
    "introduction": 0.7,
    "foundation": 1.0,
    "core_components": 1.1,
    "objective_explanation": 1.3,
    "mechanism": 1.6,
    "comparison": 1.4,
    "model_explanation": 1.4,
    "worked_example": 1.5,
    "application": 1.2,
    "visual_demonstration": 1.5,
    "deeper_explanation": 1.4,
    "summary": 0.8,
}


# -----------------------------------------
# 2. Complexity estimation
# -----------------------------------------

def estimate_topic_complexity(topic_data):

    objectives = topic_data["learning_objectives"]

    combined_text = " ".join(
        [topic_data["topic"]] + objectives
    ).lower()

    tokens = set(re.findall(r"\b\w+\b", combined_text))

    matched_keywords = sorted(
        tokens.intersection(COMPLEXITY_KEYWORDS)
    )

    keyword_score = len(matched_keywords)

    objective_score = max(0, len(objectives) - 3)

    scope_score = {
        "overview": 2,
        "specific_concept": 0,
        "comparison": 2,
        "practical_application": 1,
    }[topic_data["scope"]]

    level_score = LEVEL_ADJUSTMENT[topic_data["level"]]

    total_score = (
        keyword_score
        + objective_score
        + scope_score
        + level_score
    )

    if total_score <= 2:
        complexity = "low"
    elif total_score <= 5:
        complexity = "medium"
    else:
        complexity = "high"

    return {
        "score": total_score,
        "complexity": complexity,
        "matched_keywords": matched_keywords,
        "keyword_score": keyword_score,
        "objective_score": objective_score,
        "scope_score": scope_score,
        "level_score": level_score,
        "method": "deterministic_heuristic_scoring",
    }


# -----------------------------------------
# 3. Automatic scene count
# -----------------------------------------

def calculate_scene_count(topic_data, complexity):

    base_count = SCOPE_BASE_SCENES[
        topic_data["scope"]
    ]

    level_adjustment = LEVEL_ADJUSTMENT[
        topic_data["level"]
    ]

    complexity_adjustment = {
        "low": 0,
        "medium": 1,
        "high": 2,
    }[complexity["complexity"]]

    objective_adjustment = max(
        0,
        len(topic_data["learning_objectives"]) - 3
    )

    scene_count = (
        base_count
        + level_adjustment
        + complexity_adjustment
        + objective_adjustment
    )

    return min(18, max(6, scene_count))


# -----------------------------------------
# 4. Automatic video duration
# -----------------------------------------

def calculate_video_duration(
    topic_data,
    scene_count,
    complexity
):

    seconds_per_scene = LEVEL_SECONDS[
        topic_data["level"]
    ]

    multiplier = {
        "low": 1.0,
        "medium": 1.15,
        "high": 1.3,
    }[complexity["complexity"]]

    duration = (
        scene_count
        * seconds_per_scene
        * multiplier
    )

    # Round upwards to nearest 15 seconds.
    duration = math.ceil(duration / 15) * 15

    return max(60, duration)


# -----------------------------------------
# 5. Objective-based scene roles
# -----------------------------------------

def detect_objective_role(objective):

    text = objective.lower()

    # Importance and applications are not mechanism explanations.
    if any(term in text for term in (
        "importance", "significance", "use case", "benefits",
        "applications", "real-world"
    )):
        return "application"

    role_keywords = [
        (
            "worked_example",
            ["solve", "calculate", "compute", "derive"]
        ),
        (
            "comparison",
            ["compare", "difference", "distinguish"]
        ),
        (
            "mechanism",
            ["process", "mechanism", "how", "replication"]
        ),
        (
            "application",
            ["application", "real-world", "everyday"]
        ),
        (
            "model_explanation",
            ["formula", "equation", "mathematical"]
        ),
        (
            "core_components",
            ["components", "structure", "parts"]
        ),
        (
            "foundation",
            ["define", "definition", "basic principles"]
        ),
    ]

    for role, keywords in role_keywords:
        if any(keyword in text for keyword in keywords):
            return role

    return "objective_explanation"


def create_scene(role, title, purpose, objectives=None):

    return {
        "role": role,
        "scene_title": title,
        "purpose": purpose,
        "learning_objectives": objectives or [],
        "duration_weight": ROLE_WEIGHTS[role],
        "visual_selection_status": "pending",
        "animation_instruction": None,
        "narration": "",
    }


# -----------------------------------------
# 6. Build adaptive scene structure
# -----------------------------------------

def build_adaptive_scenes(topic_data, scene_count):

    topic = topic_data["topic"]
    objectives = topic_data["learning_objectives"]
    scope = topic_data["scope"]

    # PROFILE_FIRST_V2
    if topic_data.get("classification_method") == "deterministic_profile_v2" and scene_count == 6:
        from .profile_first import match_profile, ROLES, LABELS
        profile, _, _ = match_profile(topic, topic_data["level"])
        scenes = [create_scene(role, f"{profile['title']} - {label}",
                             objectives[i-1] if 1 <= i <= 4 else label,
                             [objectives[i-1]] if 1 <= i <= 4 else [])
                for i, (role, label) in enumerate(zip(ROLES, LABELS))]
        for index, scene in enumerate(scenes, start=1):
            scene['scene_number'] = index
        return scenes

    scenes = [
        create_scene(
            "introduction",
            f"Introduction to {topic}",
            f"Introduce {topic} and its importance."
        )
    ]

    # Reserve one scene for the summary.
    available_slots = scene_count - 2

    # Ensure every learning objective is covered.
    groups = [[] for _ in range(
        min(available_slots, len(objectives))
    )]

    for index, objective in enumerate(objectives):
        groups[index % len(groups)].append(objective)

    for index, group in enumerate(groups, start=1):

        role = detect_objective_role(group[0])

        scenes.append(
            create_scene(
                role,
                f"Learning Objective {index}",
                " ".join(group),
                group
            )
        )

    # Add scope-specific explanation scenes.
    if scope == "overview":
        additional_roles = [
            (
                "core_components",
                "Main Concepts and Components",
                f"Explain the main branches or components of {topic}."
            ),
            (
                "mechanism",
                "How It Works",
                f"Explain the main working principles of {topic}."
            ),
        ]

    elif scope == "comparison":
        additional_roles = [
            (
                "comparison",
                "Key Differences",
                f"Explain the important differences in {topic}."
            ),
            (
                "comparison",
                "Similarities and Relationships",
                f"Explain the shared characteristics in {topic}."
            ),
        ]

    elif scope == "practical_application":
        additional_roles = [
            (
                "mechanism",
                "Implementation Steps",
                f"Explain the practical implementation of {topic}."
            ),
            (
                "application",
                "Practical Use Case",
                f"Demonstrate a practical use case of {topic}."
            ),
        ]

    else:
        additional_roles = [
            (
                "mechanism",
                "Working Mechanism",
                f"Explain the underlying mechanism of {topic}."
            ),
            (
                "visual_demonstration",
                "Visual Demonstration",
                f"Demonstrate the concept of {topic} visually."
            ),
        ]

    additional_roles.extend([
        (
            "worked_example",
            "Worked Example",
            f"Demonstrate a meaningful example of {topic}."
        ),
        (
            "application",
            "Real-World Applications",
            f"Explain practical applications of {topic}."
        ),
        (
            "model_explanation",
            "Conceptual Model",
            f"Explain important relationships within {topic}."
        ),
    ])

    # Prefer new teaching roles over repeating existing objectives.
    used_roles = {scene["role"] for scene in scenes}
    additional_roles.sort(key=lambda item: item[0] in used_roles)

    for role, title, purpose in additional_roles:

        if len(scenes) >= scene_count - 1:
            break

        if role in used_roles:
            continue
        scenes.append(
            create_scene(role, title, purpose)
        )
        used_roles.add(role)

    # Allocate remaining scenes to deeper explanations.
    extra_index = 0

    while len(scenes) < scene_count - 1:

        objective = objectives[
            extra_index % len(objectives)
        ]

        scenes.append(
            create_scene(
                "deeper_explanation",
                f"Extended Explanation {extra_index + 1}",
                f"Provide further visual explanation: {objective}",
                [objective]
            )
        )

        extra_index += 1

    scenes.append(
        create_scene(
            "summary",
            "Summary and Key Takeaways",
            f"Summarize the main learning outcomes of {topic}."
        )
    )

    for index, scene in enumerate(scenes, start=1):
        scene["scene_number"] = index

    return scenes


# -----------------------------------------
# 7. Weighted duration allocation
# -----------------------------------------

def allocate_scene_durations(scenes, total_duration):

    minimum_seconds = 5
    minimum_total = len(scenes) * minimum_seconds

    if total_duration < minimum_total:
        raise ValueError(
            f"Duration must be at least {minimum_total} "
            f"seconds for {len(scenes)} scenes."
        )

    remaining_seconds = total_duration - minimum_total

    total_weight = sum(
        scene["duration_weight"] for scene in scenes
    )

    raw_allocations = [
        remaining_seconds
        * scene["duration_weight"]
        / total_weight
        for scene in scenes
    ]

    allocations = [
        math.floor(value)
        for value in raw_allocations
    ]

    leftover = remaining_seconds - sum(allocations)

    # Largest remainder allocation.
    ranked_indices = sorted(
        range(len(scenes)),
        key=lambda i: raw_allocations[i] - allocations[i],
        reverse=True
    )

    for index in ranked_indices[:leftover]:
        allocations[index] += 1

    current_time = 0

    for index, scene in enumerate(scenes):

        duration = minimum_seconds + allocations[index]

        scene["estimated_duration"] = duration
        scene["start_time"] = current_time

        current_time += duration

        scene["end_time"] = current_time

        # Narration budget at 150 words per minute.
        scene["target_word_count"] = int(
            duration * 150 / 60
        )

    return scenes


# -----------------------------------------
# 8. Validate the generated plan
# -----------------------------------------

def validate_adaptive_plan(plan):

    scenes = plan["scenes"]

    if len(scenes) != plan["scene_count"]:
        raise ValueError("Scene count mismatch.")

    expected_numbers = list(
        range(1, len(scenes) + 1)
    )

    actual_numbers = [
        scene["scene_number"] for scene in scenes
    ]

    if actual_numbers != expected_numbers:
        raise ValueError("Invalid scene numbering.")

    if scenes[0]["role"] != "introduction":
        raise ValueError("Introduction is missing.")

    if scenes[-1]["role"] != "summary":
        raise ValueError("Summary is missing.")

    if sum(
        scene["estimated_duration"] for scene in scenes
    ) != plan["target_duration"]:
        raise ValueError("Duration mismatch.")

    covered_objectives = {
        objective
        for scene in scenes
        for objective in scene["learning_objectives"]
    }

    required_objectives = set(
        plan["learning_objectives"]
    )

    if not required_objectives.issubset(covered_objectives):
        raise ValueError("Some objectives are missing.")

    previous_end = 0

    for scene in scenes:

        if scene["estimated_duration"] < 5:
            raise ValueError("Scene duration is too short.")

        if scene["start_time"] != previous_end:
            raise ValueError("Invalid scene timeline.")

        if (
            scene["end_time"] - scene["start_time"]
            != scene["estimated_duration"]
        ):
            raise ValueError("Invalid scene duration.")

        previous_end = scene["end_time"]

    return True


# -----------------------------------------
# 9. Main adaptive planning function
# -----------------------------------------

def create_adaptive_scene_plan(
    topic_data,
    target_duration="auto",
    scene_count="auto",
    research_report=None
):

    if topic_data.get("status") != "adaptive_topic_ready":
        raise ValueError(
            "A valid adaptive topic classification is required."
        )

    if topic_data.get("scope") not in SCOPE_BASE_SCENES:
        raise ValueError("Unsupported topic scope.")

    if topic_data.get("level") not in LEVEL_ADJUSTMENT:
        raise ValueError("Unsupported difficulty level.")

    objectives = topic_data.get("learning_objectives")

    if (
        not isinstance(objectives, list)
        or not objectives
        or not all(
            isinstance(obj, str) and obj.strip()
            for obj in objectives
        )
    ):
        raise ValueError("Valid learning objectives are required.")

    complexity = estimate_topic_complexity(topic_data)

    recommended_scene_count = calculate_scene_count(
        topic_data,
        complexity
    )

    if scene_count == "auto":
        final_scene_count = recommended_scene_count
    else:
        if type(scene_count) is not int:
            raise ValueError("Scene count must be an integer.")

        if not 6 <= scene_count <= 18:
            raise ValueError("Scene count must be between 6 and 18.")

        final_scene_count = scene_count

    if target_duration == "auto":

        final_duration = calculate_video_duration(
            topic_data,
            final_scene_count,
            complexity
        )

    else:

        if type(target_duration) is not int:
            raise ValueError("Duration must be an integer.")

        if not 30 <= target_duration <= 600:
            raise ValueError(
                "Custom duration must be between 30 and 600 seconds."
            )

        final_duration = target_duration

        if scene_count == "auto":
            final_scene_count = min(
                final_scene_count,
                final_duration // 5
            )

    scenes = build_adaptive_scenes(
        topic_data,
        final_scene_count
    )

    scenes = allocate_scene_durations(
        scenes,
        final_duration
    )

    plan = {
        "schema_version": "1.0",
        "status": "adaptive_scene_plan_ready",
        "topic": topic_data["topic"],
        "subject": topic_data["subject"],
        "scope": topic_data["scope"],
        "level": topic_data["level"],
        "learning_objectives": objectives,
        "complexity_analysis": complexity,
        "scene_count": final_scene_count,
        "recommended_scene_count": recommended_scene_count,
        "target_duration": final_duration,
        "duration_mode": (
            "automatic" if target_duration == "auto"
            else "manual"
        ),
        "scene_count_mode": (
            "automatic" if scene_count == "auto"
            else "manual"
        ),
        "aspect_ratio": "9:16",
        "scenes": scenes,
        "research_report": research_report,
        "research_grounding_verified": False,
        "generation_method": "deterministic_adaptive_planning",
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False,
        "rendering_completed": False,
    }

    validate_adaptive_plan(plan)

    print("[ADAPTIVE PLANNER] Topic:", plan["topic"])
    print("[ADAPTIVE PLANNER] Subject:", plan["subject"])
    print("[ADAPTIVE PLANNER] Complexity:", complexity["complexity"])
    print("[ADAPTIVE PLANNER] Scenes:", final_scene_count)
    print("[ADAPTIVE PLANNER] Duration:", final_duration, "seconds")
    print("[ADAPTIVE PLANNER] Validation successful.")

    return plan


# PHASE14C_RESEARCH_AWARE_PLANNER

from copy import deepcopy


def extract_research_stages(topic_data, research_report):

    from .knowledge_grounding import extract_evidence

    topic = topic_data["topic"].lower()

    if not re.search(
        r"\b(?:stages|phases|steps|process|workflow)\b",
        topic
    ):
        return []

    evidence = extract_evidence(research_report)

    if evidence.get("status") != "web_extracted_unverified":
        return []

    topic_words = set(re.findall(r"[a-z]+", topic))

    topic_words -= {
        "explain", "describe", "what", "are", "the",
        "of", "in", "how", "does", "stages", "phases",
        "steps", "process", "workflow", "a", "an"
    }

    if not topic_words:
        return []

    for claim in evidence.get("claims", []):

        match = re.fullmatch(
            r"(?:the\s+)?"
            r"(?:main\s+)?"
            r"(?:stages|phases|steps)\s+of\s+"
            r"(.+?)\s+(?:are|include|comprise)\s+"
            r"(.+?)\.",
            claim.strip(),
            re.I
        )

        if not match:
            continue

        subject_words = set(
            re.findall(r"[a-z]+", match.group(1).lower())
        )

        if not topic_words.issubset(subject_words):
            continue

        raw = re.sub(
            r",?\s+and\s+",
            ", ",
            match.group(2),
            flags=re.I
        )

        stages = [
            item.strip()
            for item in raw.split(",")
            if item.strip()
        ]

        if not 3 <= len(stages) <= 8:
            continue

        if len({s.casefold() for s in stages}) != len(stages):
            continue

        if not all(
            2 <= len(s) <= 45
            and 1 <= len(s.split()) <= 6
            and re.fullmatch(r"[A-Za-z][A-Za-z -]*", s)
            for s in stages
        ):
            continue

        return stages

    return []


_original_create_adaptive_scene_plan = create_adaptive_scene_plan


def create_adaptive_scene_plan(
    topic_data,
    target_duration="auto",
    scene_count="auto",
    research_report=None
):

    plan = _original_create_adaptive_scene_plan(
        topic_data,
        target_duration,
        scene_count,
        research_report
    )

    # Preserve registered scientific profiles.
    from .profile_first import match_profile

    if match_profile(
        topic_data["topic"],
        topic_data["level"]
    ):
        return plan

    # Initially restrict this enhancement to beginner
    # six-scene process-oriented videos.
    if (
        plan["scene_count"] != 6
        or plan["level"] != "beginner"
        or plan["scope"] not in {
            "overview", "specific_concept"
        }
    ):
        return plan

    stages = extract_research_stages(
        topic_data,
        research_report
    )

    if len(stages) < 4:
        return plan

    topic = re.sub(
        r"^(?:explain|describe)\s+",
        "",
        topic_data["topic"],
        flags=re.I
    ).strip()

    # Split consecutive stages into three teaching groups.
    quotient, remainder = divmod(len(stages), 3)

    groups = []
    offset = 0

    for index in range(3):

        size = quotient + int(index < remainder)

        groups.append(stages[offset:offset + size])

        offset += size

    objectives = [
        "Explain the purpose of " + topic + "."
    ]

    objectives.extend(
        "Explain " + ", ".join(group) + "."
        for group in groups
    )

    scenes = [
        create_scene(
            "introduction",
            "Introduction",
            "Introduce the topic and its purpose. "
            "Do not explain individual stages yet."
        ),
        create_scene(
            "foundation",
            "Purpose and Main Concepts",
            "Explain the purpose, input and output of "
            + topic
            + ". Do not repeat the individual stages.",
            [objectives[0]]
        )
    ]

    for index, group in enumerate(groups):

        title = " and ".join(
            item[0].upper() + item[1:]
            for item in group
        )

        purpose = (
            "Teach only these consecutive stages: "
            + ", ".join(group)
            + ". Explain what each stage does. "
            "Use the actual stage names. "
            "Do not repeat stages assigned to other scenes."
        )

        if len(group) >= 2:

            purpose += (
                " Use one complete factual sentence per stage. "
                "Begin with First, and end with Finally,. "
                "Use Next, or Then, for intermediate stages."
            )

        scenes.append(
            create_scene(
                "mechanism",
                title,
                purpose,
                [objectives[index + 1]]
            )
        )

    scenes.append(
        create_scene(
            "summary",
            "Complete Process Recap",
            "Summarize the overall purpose and result. "
            "Do not repeat earlier sentences verbatim."
        )
    )

    for index, scene in enumerate(scenes, start=1):
        scene["scene_number"] = index

    updated = deepcopy(plan)

    updated["scenes"] = allocate_scene_durations(
        scenes,
        plan["target_duration"]
    )

    updated["original_learning_objectives"] = (
        deepcopy(plan["learning_objectives"])
    )

    updated["learning_objectives"] = objectives

    updated["generation_method"] = (
        "research_aware_deterministic_planning"
    )

    updated["research_stage_planning"] = {
        "stages": stages,
        "groups": groups,
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False,
        "requires_review": True
    }

    validate_adaptive_plan(updated)

    print("[RESEARCH PLANNER] Stages:", stages)
    print("[RESEARCH PLANNER] Groups:", groups)
    print("[RESEARCH PLANNER] Validation passed.")

    return updated




# PHASE15E2A_EVIDENCE_PLANNING

_previous_research_extractor = extract_research_stages


def normalize_educational_topic(topic):

    topic = re.sub(
        r"^(?:explain|describe|introduce|define)\s+",
        "",
        topic.strip(),
        flags=re.I
    )

    topic = re.sub(
        r"^(?:the\s+)?(?:stages|phases|steps)\s+of\s+",
        "",
        topic,
        flags=re.I
    )

    return re.sub(
        r"^the\s+", "", topic, flags=re.I
    ).strip(" .?")


def evidence_topic_words(text):

    ignored = {
        "the", "a", "an", "of", "in", "to",
        "explain", "describe", "stages", "steps",
        "phases", "process", "workflow", "main",
        "core", "and", "how", "what"
    }

    return set(
        re.findall(r"[a-z]+", text.lower())
    ) - ignored


def parse_evidence_stage_list(value):

    value = re.sub(
        r",?\s+and\s+", ", ", value,
        flags=re.I
    )

    stages = [
        part.strip()
        for part in value.split(",")
        if part.strip()
    ]

    if not 3 <= len(stages) <= 8:
        return []

    if len(set(s.casefold() for s in stages)) != len(stages):
        return []

    for stage in stages:

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z -]{1,39}",
            stage
        ):
            return []

        if len(stage.split()) > 6:
            return []

        if re.search(
            r"\b(?:is|are|was|were|which|because|"
            r"should|must|can|may|will|include)\b",
            stage,
            re.I
        ):
            return []

    return stages


def extract_research_stages(topic_data, research_report):

    existing = _previous_research_extractor(
        topic_data, research_report
    )

    if existing:
        return existing

    from .knowledge_grounding import extract_evidence

    topic = topic_data["topic"]

    if not re.search(
        r"\b(?:stages|steps|phases|process|workflow)\b",
        topic,
        re.I
    ):
        return []

    evidence = extract_evidence(research_report)

    if evidence.get("status") != "web_extracted_unverified":
        return []

    topic_words = evidence_topic_words(topic)

    if not topic_words:
        return []

    patterns = [
        r"(.+?)\b(?:through|involves|consists of|comprises)"
        r"\s+(?:(?:\w+)\s+){0,4}"
        r"(?:stages|steps|phases)\s*:\s*(.+?)\.?$",

        r"(.+?)\b(?:stages|steps|phases)"
        r"\s*(?:are|include|comprise|:)"
        r"\s*(.+?)\.?$"
    ]

    for claim in evidence.get("claims", []):

        if not isinstance(claim, str):
            continue

        for pattern in patterns:

            match = re.fullmatch(
                pattern,
                claim.strip(),
                re.I
            )

            if not match:
                continue

            subject = evidence_topic_words(
                match.group(1)
            )

            if not topic_words.issubset(subject):
                continue

            stages = parse_evidence_stage_list(
                match.group(2)
            )

            if stages:
                return stages

    return []


def meaningful_planned_title(scene, topic):

    role = scene.get("role")
    subject = normalize_educational_topic(topic)

    if not subject:
        return scene["scene_title"]

    subject = subject[0].upper() + subject[1:]

    if role == "introduction":
        return subject[:72]

    if role == "summary":
        return ("Recap of " + subject)[:72]

    title = scene["scene_title"].strip()

    generic = re.fullmatch(
        r"(?:Learning Objective|Extended Explanation)"
        r"\s+\d+",
        title,
        re.I
    )

    if not generic:
        return title

    objectives = scene.get("learning_objectives") or []

    if objectives:

        candidate = re.sub(
            r"^(?:explain|identify|understand|define|"
            r"describe|discuss|demonstrate|compare)"
            r"\s+",
            "",
            objectives[0],
            flags=re.I
        ).strip(" .")

        candidate = re.split(
            r"\s+and explain\b|\s+and describe\b",
            candidate,
            maxsplit=1,
            flags=re.I
        )[0]

        words = candidate.split()

        if len(candidate) > 72:

            selected = []

            for word in words:

                trial = " ".join(selected + [word])

                if len(trial) > 65:
                    break

                selected.append(word)

            candidate = " ".join(selected)

        candidate = re.sub(
            r"\b(?:the|a|an|of|to|in|and|or|with|for)$",
            "",
            candidate,
            flags=re.I
        ).strip()

        if candidate:
            return candidate[0].upper() + candidate[1:]

    return (
        subject[:45]
        + " - "
        + role.replace("_", " ").title()
    )[:72]


_previous_evidence_plan = create_adaptive_scene_plan


def create_adaptive_scene_plan(
    topic_data,
    target_duration="auto",
    scene_count="auto",
    research_report=None
):

    plan = _previous_evidence_plan(
        topic_data,
        target_duration,
        scene_count,
        research_report
    )

    from .profile_first import match_profile

    if match_profile(
        topic_data["topic"],
        topic_data["level"]
    ):
        return plan

    updated = deepcopy(plan)

    used = set()

    for scene in updated["scenes"]:

        title = meaningful_planned_title(
            scene,
            updated["topic"]
        )

        if title.casefold() in used:

            suffix = f" - Part {scene['scene_number']}"

            title = title[:72-len(suffix)] + suffix

        used.add(title.casefold())

        scene["scene_title"] = title

    updated["evidence_planning_version"] = "15E2A"

    updated["factual_accuracy_verified"] = False

    validate_adaptive_plan(updated)

    return updated



# PHASE15E3B_CONCEPT_COVERAGE

def extract_objective_concepts(objectives, claims, topic):

    from .educational_reliability import normalize

    evidence = normalize(" ".join(claims))
    topic_text = normalize(
        normalize_educational_topic(topic)
    )

    concepts = []

    patterns = [
        r"\b(?:concept|concepts|role|function|purpose)"
        r"\s+of\s+(?:an?\s+|the\s+)?(.+?)"
        r"(?=\s+(?:in|during|for|within)\s+|[.]|$)"
    ]

    for objective in objectives:

        for pattern in patterns:

            for match in re.finditer(
                pattern, objective, re.I
            ):

                value = match.group(1).strip()

                parts = re.split(
                    r"\s+and\s+|,\s*",
                    value,
                    flags=re.I
                )

                for part in parts:

                    label = part.strip(" .")

                    label = re.sub(
                        r"^(?:an?|the)\s+",
                        "",
                        label,
                        flags=re.I
                    )

                    if not 1 <= len(label.split()) <= 6:
                        continue

                    if not 4 <= len(label) <= 60:
                        continue

                    normalized = normalize(label)

                    if normalized in topic_text:
                        continue

                    if normalized in {
                        "process", "stage", "stages",
                        "step", "steps", "concept",
                        "concepts", "function", "purpose"
                    }:
                        continue

                    if not re.search(
                        r"(?<!\w)"
                        + re.escape(normalized)
                        + r"(?!\w)",
                        evidence
                    ):
                        continue

                    if normalized not in [
                        normalize(c) for c in concepts
                    ]:
                        concepts.append(label)

    return concepts


_previous_concept_plan = create_adaptive_scene_plan


def create_adaptive_scene_plan(
    topic_data,
    target_duration="auto",
    scene_count="auto",
    research_report=None
):

    from .profile_first import match_profile
    from .knowledge_grounding import extract_evidence

    plan = _previous_concept_plan(
        topic_data,
        target_duration,
        scene_count,
        research_report
    )

    if match_profile(
        topic_data["topic"],
        topic_data["level"]
    ):
        return plan

    # Preserve existing explicit process planning.

    if plan.get("research_stage_planning"):
        return plan

    evidence = extract_evidence(research_report)

    if evidence.get("status") != "web_extracted_unverified":
        return plan

    claims = [
        claim for claim in evidence.get("claims", [])
        if isinstance(claim, str)
    ]

    updated = deepcopy(plan)

    assignments = []
    used = set()

    for scene in updated["scenes"]:

        concepts = extract_objective_concepts(
            scene.get("learning_objectives", []),
            claims,
            updated["topic"]
        )

        if concepts:

            title = " and ".join(concepts)

            if len(title) <= 72:

                title = title[0].upper() + title[1:]

                scene["scene_title"] = title

                # Store concepts in the existing purpose
                # field so they survive package construction.

                scene["purpose"] = (
                    scene["purpose"].rstrip(".")
                    + ". Required concepts: "
                    + "; ".join(concepts)
                    + "."
                )

                assignments.append({
                    "scene_number": scene["scene_number"],
                    "concepts": concepts
                })

        title = scene["scene_title"]

        if title.casefold() in used:

            suffix = (
                " - Part "
                + str(scene["scene_number"])
            )

            title = title[:72-len(suffix)] + suffix

            scene["scene_title"] = title

        used.add(title.casefold())

    if assignments:

        updated["research_concept_planning"] = {
            "assignments": assignments,
            "ordered_process_claimed": False,
            "additional_ai_calls": 0,
            "factual_accuracy_verified": False,
            "requires_review": True
        }

    validate_adaptive_plan(updated)

    return updated



# PHASE17R1_GENERALIZED_EVIDENCE
_previous_r1_extract = extract_research_stages

def extract_research_stages(topic_data, research_report):
    from .knowledge_grounding import extract_evidence
    topic = topic_data['topic']
    if re.search(r'\b(?:compare|versus|vs|differences|parallel|cycle|cyclic)\b', topic, re.I):
        return []
    evidence = extract_evidence(research_report)
    if evidence.get('status') != 'web_extracted_unverified':
        return []
    words = evidence_topic_words(topic) - {'conventional','drinking','basic','advanced','working','principle','algorithm','method','overview'}
    if not words: return []
    candidates = []
    for claim in evidence['claims']:
        match = re.search(r'\b(?:stages|steps|phases)\s*(?:are|include|comprise|:)\s*(.+?)\.?$', claim, re.I)
        if not match: continue
        prefix = claim[:match.start()]
        if re.search(r'\b(?:not|unlike|alternative|optional|parallel|may|can|either)\b', prefix, re.I): continue
        overlap = words & evidence_topic_words(prefix)
        if len(overlap) < max(1, math.ceil(len(words)*0.75)): continue
        labels = parse_evidence_stage_list(match.group(1).rstrip('.'))
        if labels: candidates.append(labels)
    old = _previous_r1_extract(topic_data,research_report)
    if old: candidates.append(old)
    if not candidates: return []
    unique = {tuple(x.casefold() for x in c) for c in candidates}
    if len(unique) != 1: return []  # conflicting sequences need review
    return candidates[0]

_previous_r1_plan = create_adaptive_scene_plan

def create_adaptive_scene_plan(topic_data,target_duration='auto',scene_count='auto',research_report=None):
    from .profile_first import match_profile
    plan = _previous_r1_plan(topic_data,target_duration,scene_count,research_report)
    if match_profile(topic_data['topic'],topic_data['level']): return plan
    stages = extract_research_stages(topic_data,research_report)
    if not stages or plan['scope']=='comparison':
        plan['generalized_planning_report']={'route':'existing_concept_planner','ordered_evidence_available':False,'requires_review':True}
        return plan
    count=plan['scene_count']; slots=min(count-3,len(stages)); q,r=divmod(len(stages),slots)
    groups=[]; offset=0
    for i in range(slots):
        size=q+(i<r); groups.append(stages[offset:offset+size]); offset+=size
    subject=normalize_educational_topic(plan['topic'])
    foundation='Explain the purpose, input and output of '+subject+'.'
    objectives=[foundation]; scenes=[create_scene('introduction',subject[:72].capitalize(),'Introduce the topic without explaining individual stages.'),create_scene('foundation','Purpose and Main Concepts',foundation,[foundation])]
    for group in groups:
        objective='Explain '+', '.join(group)+'.'; objectives.append(objective)
        scenes.append(create_scene('mechanism',' and '.join(group).capitalize()[:72],'Teach only these consecutive stages: '+', '.join(group)+'. Explain what each stage does. Do not repeat stages assigned to other scenes.',[objective]))
    extras=[('application','Applications','Explain a research-supported application without repeating stage descriptions.'),('deeper_explanation','Conditions and Limitations','Explain evidence-supported conditions and limitations without inventing details.'),('worked_example','Illustrative Example','Explain a supported example; do not invent numerical values.')]
    if count-1-len(scenes)>len(extras):
        plan['generalized_planning_report']={'route':'existing_planner','reason':'Too many scenes for extracted evidence','requires_review':True}; return plan
    for role,title,purpose in extras[:count-1-len(scenes)]:
        objectives.append(purpose); scenes.append(create_scene(role,title,purpose,[purpose]))
    scenes.append(create_scene('summary','Complete Process Recap','Summarize the purpose and all assigned stages.'))
    for i,s in enumerate(scenes,1): s['scene_number']=i
    plan.update(scenes=allocate_scene_durations(scenes,plan['target_duration']),learning_objectives=objectives,generation_method='generalized_evidence_planning',research_stage_planning={'stages':stages,'groups':groups,'additional_ai_calls':0,'factual_accuracy_verified':False,'requires_review':True})
    plan.pop('research_concept_planning',None)
    validate_adaptive_plan(plan)
    assert [x for g in groups for x in g]==stages
    return plan


# PHASE17R2_KNOWLEDGE_METADATA
_r2_plan=create_adaptive_scene_plan
def create_adaptive_scene_plan(topic_data,target_duration='auto',scene_count='auto',research_report=None):
    from .structured_knowledge import extract_knowledge
    from .profile_first import match_profile
    plan=_r2_plan(topic_data,target_duration,scene_count,research_report)
    if not match_profile(topic_data['topic'],topic_data['level']):
        plan['structured_knowledge']=extract_knowledge(topic_data['topic'],research_report)
    return plan

# PHASE17R34_CATEGORY_PLANNING
_r34_plan=create_adaptive_scene_plan
_R34_ROLES={
 'cyclic_process': [('foundation','Cycle and its purpose'),('mechanism','Cycle stages'),('model_explanation','Return and repetition'),('application','Conditions and applications')],
 'algorithm':[('foundation','Inputs and objective'),('mechanism','Algorithm operations'),('worked_example','Example walkthrough'),('application','Output and limitations')],
 'mathematical':[('foundation','Variables and definitions'),('model_explanation','Mathematical relationship'),('worked_example','Worked example'),('application','Conditions and interpretation')],
 'comparison':[('foundation','Concepts being compared'),('comparison','Shared characteristics'),('comparison','Key differences'),('application','Applications and trade-offs')],
 'timeline':[('foundation','Historical context'),('objective_explanation','Earlier developments'),('objective_explanation','Later developments'),('application','Consequences and significance')],
 'architecture':[('foundation','System purpose'),('core_components','Main components'),('mechanism','Connections and data flow'),('application','System behaviour and limitations')],
 'general_concept':[('foundation','Definition and context'),('core_components','Main concepts'),('objective_explanation','Principles and relationships'),('application','Applications and limitations')],
 'linear_process':[('foundation','Purpose and inputs'),('mechanism','Main stages'),('objective_explanation','Stage relationships'),('application','Outputs and limitations')]
}
def create_adaptive_scene_plan(topic_data,target_duration='auto',scene_count='auto',research_report=None):
    from .profile_first import match_profile
    plan=_r34_plan(topic_data,target_duration,scene_count,research_report)
    if match_profile(topic_data['topic'],topic_data['level']) or plan.get('research_stage_planning'): return plan
    knowledge=plan.get('structured_knowledge') or {}
    kind=knowledge.get('kind','general_concept')
    # Preserve existing concept assignments and non-six-scene configurations.
    if plan['scene_count']!=6: return plan
    if plan.get('research_concept_planning') and kind not in (
        'architecture', 'cyclic_process', 'comparison'
    ): return plan
    subject=normalize_educational_topic(plan['topic'])
    roles=_R34_ROLES.get(kind,_R34_ROLES['general_concept'])
    objectives=[]; scenes=[create_scene('introduction',subject[:72], 'Introduce '+subject+'.')]
    for role,label in roles:
        objective='Explain '+label.lower()+' of '+subject+'.'
        objectives.append(objective)
        purpose=objective+' Use relevant research evidence; do not invent unsupported facts, values, dates or steps.'
        scenes.append(create_scene(role,label,purpose,[objective]))
    scenes.append(create_scene('summary','Recap of '+subject[:63],'Summarize the supported main ideas without repeating sentences.'))
    for i,scene in enumerate(scenes,1): scene['scene_number']=i
    plan['original_learning_objectives']=deepcopy(plan['learning_objectives'])
    plan['learning_objectives']=objectives
    plan['scenes']=allocate_scene_durations(scenes,plan['target_duration'])
    plan['knowledge_category_planning']={'kind':kind,'requires_review':True,'factual_accuracy_verified':False,'additional_ai_calls':0}
    plan['generation_method']='knowledge_category_planning'
    validate_adaptive_plan(plan)
    return plan


# PHASE17R7_RELIABILITY

_r7_previous_extract=extract_research_stages
def extract_research_stages(topic_data,research_report):
    from .knowledge_grounding import extract_evidence
    topic=topic_data['topic']; evidence=extract_evidence(research_report)
    if re.search(r'\b(?:compare|versus|vs|differences|parallel|cycle|cyclic)\b',topic,re.I) or evidence.get('status')!='web_extracted_unverified': return []
    words=evidence_topic_words(topic)-{'conventional','drinking','basic','advanced','working','principle','algorithm','method','overview'}
    if not words: return []
    candidates=[]
    for claim in evidence['claims']:
        m=re.fullmatch(r'(.+?)\b(?:through|involves|consists of|comprises)\s+(?:(?:\w+)\s+){0,4}(?:stages|steps|phases)\s*:\s*(.+?)\.?',claim.strip(),re.I)
        if not m: m=re.fullmatch(r'(.+?)\b(?:stages|steps|phases)\s*(?:are|include|comprise|:)\s*(.+?)\.?',claim.strip(),re.I)
        if not m or re.search(r'\b(?:not|unlike|alternative|optional|parallel|may|can|either)\b',m.group(1),re.I): continue
        if len(words & evidence_topic_words(m.group(1)))<max(1,math.ceil(.75*len(words))): continue
        labels=parse_evidence_stage_list(m.group(2).rstrip('.'))
        if labels: candidates.append(labels)
    if not candidates: return _r7_previous_extract(topic_data,research_report)
    return candidates[0] if len({tuple(x.casefold() for x in c) for c in candidates})==1 else []



# PHASE20B2_CATEGORY_METADATA

_b2_previous_plan = create_adaptive_scene_plan

def create_adaptive_scene_plan(
    topic_data,
    target_duration="auto",
    scene_count="auto",
    research_report=None
):
    plan = _b2_previous_plan(
        topic_data,
        target_duration,
        scene_count,
        research_report
    )

    if plan.get("generation_method") != "knowledge_category_planning":
        return plan

    category = plan.get("knowledge_category_planning") or {}

    if not category:
        return plan

    removed = []

    for key in (
        "research_concept_planning",
        "research_stage_planning"
    ):
        if key in plan:
            plan.pop(key)
            removed.append(key)

    plan["category_metadata_cleanup"] = {
        "removed_stale_metadata": removed,
        "additional_ai_calls": 0
    }

    validate_adaptive_plan(plan)

    return plan



# PHASE21A6_VISUAL_AWARE_PLANNING

from .visual_aware_planning import (
    build_visual_aware_plan
)

_p21a6_previous_plan = create_adaptive_scene_plan


def create_adaptive_scene_plan(
    topic_data,
    target_duration="auto",
    scene_count="auto",
    research_report=None
):

    plan = _p21a6_previous_plan(
        topic_data,
        target_duration=target_duration,
        scene_count=scene_count,
        research_report=research_report
    )

    knowledge = plan.get("structured_knowledge")

    if not isinstance(knowledge, dict):
        return plan

    if any(
        scene.get("scientific_context", {}).get(
            "supported", False
        )
        for scene in plan.get("scenes", [])
        if isinstance(
            scene.get("scientific_context"), dict
        )
    ):
        return plan

    return build_visual_aware_plan(
        plan,
        knowledge
    )



# SIMPLE_RESEARCH_BASED_PLANNING

from functools import lru_cache as _simple_plan_cache
from copy import deepcopy as _simple_plan_copy


@_simple_plan_cache(maxsize=1)
def _simple_plan_nlp():

    import spacy

    return spacy.load(
        "en_core_web_sm",
        disable=["ner"]
    )


def _simple_plan_normalize(text):

    import re

    return " ".join(
        re.findall(r"\w+", text.lower())
    )


def _simple_research_concepts(topic, report):

    import re

    from .knowledge_grounding import extract_evidence

    claims = extract_evidence(report)["claims"]

    nlp = _simple_plan_nlp()

    topic_words = set(
        _simple_plan_normalize(topic).split()
    )

    candidates = {}

    for claim in claims:

        if not isinstance(claim, str):
            continue

        if re.search(
            r"\b(?:click here|subscribe|"
            r"privacy policy|lesson plan|"
            r"here.s the gist|professor|"
            r"parents should|teach kids)\b",
            claim,
            re.I
        ):
            continue

        doc = nlp(claim)

        for chunk in doc.noun_chunks:

            tokens = [
                token for token in chunk
                if token.pos_ not in (
                    "DET", "PRON", "PUNCT"
                )
            ]

            if not tokens:
                continue

            if chunk.root.pos_ not in (
                "NOUN", "PROPN"
            ):
                continue

            if chunk.root.lemma_.lower() in {
                "thing", "way", "part", "type",
                "concept", "example", "function",
                "amount", "level", "use", "device"
            }:
                continue

            label = " ".join(
                token.text for token in tokens
            ).strip()

            normalized = _simple_plan_normalize(
                label
            )

            words = normalized.split()

            if not 1 <= len(words) <= 5:
                continue

            if len(label) < 4 or len(label) > 55:
                continue

            if set(words) <= topic_words:
                continue

            if any(
                token.pos_ in ("PRON", "NUM")
                for token in tokens
            ):
                continue

            if normalized not in candidates:

                candidates[normalized] = {
                    "label": label,
                    "root": chunk.root.lemma_.lower(),
                    "evidence": [],
                    "score": 0
                }

            item = candidates[normalized]

            if claim not in item["evidence"]:
                item["evidence"].append(claim)

            item["score"] += 3

            if chunk.root.dep_ in (
                "nsubj", "dobj", "pobj"
            ):
                item["score"] += 2

    return sorted(
        candidates.values(),
        key=lambda item: item["score"],
        reverse=True
    )


_simple_previous_plan = create_adaptive_scene_plan


def create_adaptive_scene_plan(
    topic_data,
    target_duration="auto",
    scene_count="auto",
    research_report=None
):

    from .profile_first import match_profile

    plan = _simple_previous_plan(
        topic_data,
        target_duration=target_duration,
        scene_count=scene_count,
        research_report=research_report
    )

    topic = topic_data.get(
        "topic", plan.get("topic", "")
    )

    level = topic_data.get(
        "level", plan.get("level", "beginner")
    )

    if not topic or not research_report:
        return plan

    if match_profile(topic, level):
        return plan

    if topic_data.get(
        "requested_dimension"
    ) == "3d":
        return plan

    scenes = plan.get("scenes", [])

    if len(scenes) != 6:
        return plan

    # Preserve previously structured planning.

    for key in (
        "research_stage_planning",
        "research_concept_planning"
    ):

        existing = plan.get(key)

        if existing:
            return plan

    generic_titles = {
        "definition and context",
        "main concepts",
        "principles and relationships",
        "applications and limitations"
    }

    core = scenes[1:-1]

    if not all(
        _simple_plan_normalize(
            scene.get("scene_title", "")
        ) in generic_titles
        for scene in core
    ):
        return plan

    concepts = _simple_research_concepts(
        topic,
        research_report
    )

    selected = []
    used_roots = set()
    used_evidence = set()

    for concept in concepts:

        root = concept["root"]

        if root in used_roots:
            continue

        fresh = [
            claim
            for claim in concept["evidence"]
            if claim not in used_evidence
        ]

        if not fresh:
            continue

        selected.append({
            "label": concept["label"],
            "evidence": fresh[:1]
        })

        used_roots.add(root)
        used_evidence.update(fresh[:1])

        if len(selected) == 4:
            break

    if len(selected) != 4:

        print(
            "[RESEARCH PLAN] Insufficient distinct "
            "concepts. Existing plan preserved."
        )

        return plan

    result = _simple_plan_copy(plan)

    assignments = {}

    for scene, concept in zip(
        result["scenes"][1:-1],
        selected
    ):

        label = concept["label"]

        title = label[0].upper() + label[1:]

        scene["scene_title"] = title

        scene["purpose"] = (
            "Explain " + label
            + " and its specific role in " + topic
            + "."
        )

        scene["learning_objectives"] = [
            "Explain the role of " + label
        ]

        assignments[str(scene["scene_number"])] = {
            "label": label,
            "evidence": concept["evidence"]
        }

        print(
            "[RESEARCH PLAN] Scene",
            scene["scene_number"],
            "|",
            title
        )

    result["original_learning_objectives"] = (
        _simple_plan_copy(plan["learning_objectives"])
    )

    result["learning_objectives"] = [
        objective
        for scene in result["scenes"]
        for objective in scene["learning_objectives"]
    ]

    for scene in result["scenes"]:

        assignment = assignments.get(
            str(scene["scene_number"])
        )

        if assignment:
            scene["research_teaching_assignment"] = (
                _simple_plan_copy(assignment)
            )

    result["simple_research_planning"] = {
        "applied": True,
        "assignments": assignments,
        "additional_ai_calls": 0,
        "factual_accuracy_verified": False
    }

    validate_adaptive_plan(result)

    print(
        "[RESEARCH PLAN] Topic-specific objectives validated.",
        flush=True
    )

    return result


# INTEGRATED_RESEARCH_PLANNING_V2



# TECHNICAL_CONCEPT_SELECTION_V3

_previous_technical_concepts = _simple_research_concepts


def _simple_research_concepts(topic, report):

    import re

    from .knowledge_grounding import extract_evidence

    nlp = _simple_plan_nlp()

    candidates = _previous_technical_concepts(
        topic, report
    )

    ignored = {
        "guide", "article", "website", "page",
        "information", "introduction", "overview",
        "topic", "subject", "lesson", "tutorial",
        "reader", "author", "professor", "gist",
        "heart", "thing", "way", "part", "type",
        "concept", "example", "function",
        "amount", "level", "use", "device",
        "purpose", "work", "system", "process"
    }

    topic_terms = {
        token.lemma_.lower()
        for token in nlp(topic)
        if not token.is_stop
        and not token.is_punct
    }

    filtered = {}

    def accept(item):

        label = item["label"]

        label = re.sub(
            r"\s+(['?]s)\b",
            r"\1",
            label
        ).strip()

        doc = nlp(label)

        terms = {
            token.lemma_.lower()
            for token in doc
            if not token.is_stop
            and not token.is_punct
        }

        root = item["root"].lower()

        if not terms:
            return

        if root in ignored:
            return

        if terms <= topic_terms:
            return

        if terms <= ignored:
            return

        evidence = []

        for claim in item["evidence"]:

            if re.search(
                r"professor|here.s the gist|"
                r"without sounding|subscribe|"
                r"privacy policy|store mechanical work up",
                claim,
                re.I
            ):
                continue

            evidence.append(claim)

        if not evidence:
            return

        score = item["score"]

        if len(terms) >= 2:
            score += 4

        if re.search(
            r"\b(?:law|theorem|equation|"
            r"principle|algorithm)\b",
            label,
            re.I
        ):
            score += 5

        if len(terms) == 1:
            score -= 2

        key = _simple_plan_normalize(label)

        updated = {
            "label": label,
            "root": root,
            "evidence": evidence,
            "score": score
        }

        if key not in filtered:

            filtered[key] = updated

        elif score > filtered[key]["score"]:

            filtered[key] = updated

    for item in candidates:
        accept(item)

    # Extract explicit component lists from research.

    claims = extract_evidence(report).get(
        "claims", []
    )

    for claim in claims:

        if not isinstance(claim, str):
            continue

        match = re.search(
            r"\b(?:components|parts|elements)\b"
            r".{0,100}?"
            r"\b(?:including|include|are|"
            r"consist of|comprise)\s+"
            r"(.+?)[.]?$",
            claim,
            re.I
        )

        if not match:
            continue

        raw = re.sub(
            r"\s+and\s+",
            ", ",
            match.group(1)
        )

        labels = [
            item.strip(" ,.")
            for item in raw.split(",")
            if item.strip(" ,.")
        ]

        if not 2 <= len(labels) <= 8:
            continue

        if not all(
            1 <= len(label.split()) <= 5
            and len(label) <= 45
            for label in labels
        ):
            continue

        # Convert the source's introductory wording
        # into a concise component statement.

        subject = normalize_educational_topic(
            topic
        )

        subject = re.sub(
            r"^how\s+|\s+works$",
            "",
            subject,
            flags=re.I
        ).strip()

        evidence = (
            "The listed components of "
            + subject
            + " are "
            + ", ".join(labels)
            + "."
        )

        filtered["main technical components"] = {
            "label": "Main technical components",
            "root": "technical_components",
            "evidence": [evidence],
            "score": 100
        }

    return sorted(
        filtered.values(),
        key=lambda item: item["score"],
        reverse=True
    )

