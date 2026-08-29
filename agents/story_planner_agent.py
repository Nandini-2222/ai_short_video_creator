from utils.gemini_client import generate


def generate_story_plan(config: dict):
    """
    Adaptive Story Planner.

    Generates a production blueprint for different YouTube
    content types while preserving the existing
    AI Creator Studio architecture.

    Supported content types:

    Documentary
    News
    Educational
    Explainer
    Commentary
    Review
    Storytelling
    """

    # ==========================================================
    # BASIC PROJECT SETTINGS
    # ==========================================================

    research = config.get(
        "research",
        ""
    )

    audience = config.get(
        "audience",
        "General Audience"
    )

    content_type = config.get(
        "content_type",
        "Documentary"
    )

    tone = config.get(
        "tone",
        "Professional"
    )

    duration = config.get(
        "duration",
        "10 Minutes"
    )

    story_length = config.get(
        "story_length",
        "5 Minutes"
    )

    goal = config.get(
        "goal",
        "Inform"
    )

    voice_style = config.get(
        "voice_style",
        "Professional"
    )

    visual_style = config.get(
        "visual_style",
        "Cinematic"
    )

    music_style = config.get(
        "music_style",
        "Cinematic"
    )

    camera_style = ", ".join(
        config.get(
            "camera_style",
            ["Talking Head"]
        )
    )

    # ==========================================================
    # ADVANCED SETTINGS
    # ==========================================================

    advanced = config.get(
        "advanced",
        {}
    )

    excitement = advanced.get(
        "excitement_level",
        8
    )

    emotional_depth = advanced.get(
        "emotional_level",
        7
    )

    suspense = advanced.get(
        "suspense_level",
        5
    )

    comedy = advanced.get(
        "comedy_level",
        3
    )

    visual_richness = advanced.get(
        "visual_richness",
        8
    )

    cinematic_scale = advanced.get(
        "cinematic_scale",
        8
    )

    # ==========================================================
    # STORY SETTINGS
    # ==========================================================

    story = config.get(
        "storytelling",
        {}
    )

    main_character = story.get(
        "main_character",
        ""
    )

    personality = ", ".join(
        story.get(
            "personality",
            []
        )
    )

    character_goal = story.get(
        "goal",
        ""
    )

    character_fear = story.get(
        "fear",
        ""
    )

    story_theme = story.get(
        "theme",
        ""
    )

    world_type = story.get(
        "world_type",
        ""
    )

    conflict_type = story.get(
        "conflict",
        ""
    )

    ending = story.get(
        "ending",
        ""
    )

    animation_style = story.get(
        "animation_style",
        ""
    )

    image_style = story.get(
        "image_style",
        ""
    )

    # ==========================================================
    # DURATION GUIDANCE
    # ==========================================================

    duration_rules = {
        "30 Seconds": {
            "scenes": "3–4",
            "narration": "65–75 words"
        },
        "60 Seconds": {
            "scenes": "4–6",
            "narration": "130–150 words"
        },
        "90 Seconds": {
            "scenes": "5–7",
            "narration": "195–225 words"
        },
        "3 Minutes": {
            "scenes": "6–9",
            "narration": "390–450 words"
        },
        "5 Minutes": {
            "scenes": "8–12",
            "narration": "650–750 words"
        }
    }

    duration_info = duration_rules.get(
        duration,
        {
            "scenes": "6–10",
            "narration": "Flexible"
        }
    )

    # ==========================================================
    # CONTENT TYPE TEMPLATES
    # ==========================================================

    templates = {

        "Documentary": """
Create a factual documentary production blueprint.

Focus on:

• Context
• Timeline
• Verified facts
• Evidence
• Important statistics
• Conflicting information
• Analysis
• Industry impact
• Future developments
• Open questions

Do NOT create fictional characters.

Do NOT invent dialogue.

Do NOT create fictional events.

Do NOT turn analysis into fact.

Use real-world documentary structure.
""",

        "News": """
Create a professional news production blueprint.

Focus on:

• What happened
• When it happened
• Who is involved
• Verified information
• Important numbers
• Public or industry impact
• What is confirmed
• What remains uncertain
• What happens next

Clearly distinguish confirmed information
from claims, reports, and rumors.

Do not create fictional characters.
""",

        "Educational": """
Create an educational production blueprint.

Focus on:

• Learning objective
• Core concept
• Background
• Step-by-step explanation
• Examples
• Comparisons
• Visual demonstrations
• Common misconceptions
• Key takeaways

Prioritize clarity and factual accuracy.
""",

        "Explainer": """
Create a YouTube explainer blueprint.

Structure the topic around:

• Problem
• Context
• Explanation
• Evidence
• Examples
• Implications
• Key takeaways

Use simple explanations and strong visual opportunities.
""",

        "Commentary": """
Create an analytical commentary blueprint.

Separate:

• Verified facts
• Evidence
• Analysis
• Arguments
• Counterarguments
• Opinion
• Conclusion

Never present opinion as fact.

Clearly identify interpretation and uncertainty.
""",

        "Review": """
Create a structured review blueprint.

Focus on:

• Overview
• Important features
• Evidence
• Strengths
• Weaknesses
• Comparison
• Limitations
• Final assessment

Do not invent features or performance claims.
""",

        "Storytelling": f"""
Create a cinematic storytelling blueprint.

Main Character:
{main_character}

Personality:
{personality}

Goal:
{character_goal}

Fear:
{character_fear}

World:
{world_type}

Conflict:
{conflict_type}

Theme:
{story_theme}

Ending:
{ending}

Animation Style:
{animation_style}

Image Style:
{image_style}

Use these storytelling settings only because
the selected Content Type is Storytelling.
"""
    }

    template = templates.get(
        content_type,
        templates["Documentary"]
    )

    # ==========================================================
    # VISUAL RULES
    # ==========================================================

    if content_type in [
        "Documentary",
        "News",
        "Educational",
        "Explainer",
        "Commentary",
        "Review"
    ]:

        visual_rules = """
REAL-WORLD VISUAL MODE

Use visuals appropriate for real-world content.

Preferred:

• Photorealistic visuals
• Documentary footage
• Editorial photography
• Archival footage
• Real locations
• B-roll
• Charts
• Infographics
• Maps
• Data visualizations
• Screenshots
• Product footage
• Professional motion graphics

Do NOT automatically use:

• Pixar
• Disney
• DreamWorks
• Anime
• Ghibli
• Fantasy CGI
• Cartoon characters

unless the user explicitly requests such
visual treatment for this specific content.
"""

    else:

        visual_rules = f"""
STORYTELLING VISUAL MODE

Follow the Storytelling configuration.

Animation Style:
{animation_style}

Image Style:
{image_style}

Maintain consistency for:

• Character appearance
• Clothing
• Age
• Hairstyle
• Environment
• Props
• Lighting
• Color palette
• Visual style
"""

    # ==========================================================
    # MASTER PROMPT
    # ==========================================================

    prompt = f"""
You are an expert YouTube Content Strategist,
Creative Director,
Documentary Producer,
Educational Content Planner,
Visual Director,
and Production Planner.

Your task is to create a professional
Production Blueprint.

You are NOT the final Script Generator.

Do NOT write the final script.

Do NOT write full narration.

Do NOT create subtitles.

Do NOT invent facts.

==================================================
RESEARCH REPORT
==================================================

{research}

==================================================
PROJECT SETTINGS
==================================================

Content Type:
{content_type}

Target Audience:
{audience}

Primary Goal:
{goal}

Tone:
{tone}

Video Duration:
{duration}

Story Length:
{story_length}

Narration Style:
{voice_style}

Visual Style:
{visual_style}

Camera Style:
{camera_style}

Music Style:
{music_style}

==================================================
ADVANCED SETTINGS
==================================================

Excitement:
{excitement}/10

Emotional Depth:
{emotional_depth}/10

Suspense:
{suspense}/10

Comedy:
{comedy}/10

Visual Richness:
{visual_richness}/10

Cinematic Scale:
{cinematic_scale}/10

==================================================
DURATION TARGET
==================================================

Requested Duration:
{duration}

Recommended Scene Count:
{duration_info["scenes"]}

Target Final Narration:
{duration_info["narration"]}

The Story Planner creates a detailed blueprint.

The Script Generator will later create the
final narration within the target duration.

==================================================
CONTENT TYPE
==================================================

{template}

==================================================
VISUAL RULES
==================================================

{visual_rules}

==================================================
FACT INTEGRITY RULES
==================================================

This section is extremely important.

The Research Report is the primary factual source.

Never invent:

• Statistics
• Dates
• Financial figures
• People
• Events
• Quotes
• Companies
• Product specifications
• Scientific claims
• Future results

Do NOT silently correct or replace research.

If the Research Report contains conflicting information,
preserve the conflict.

Do NOT choose a number simply because it sounds more likely.

==================================================
EXACT NUMBER PRESERVATION
==================================================

This rule is mandatory.

Preserve every important number exactly as it
appears in the Research Report.

Do NOT:

• Round numbers
• Approximate numbers
• Shorten numbers
• Expand numbers
• Replace exact numbers with approximate numbers
• Change units
• Change dates
• Change decimal precision
• Change percentages
• Change currencies

Example:

If the Research Report says:

141,006

the Production Blueprint MUST say:

141,006

NOT:

141,000
141K
about 141,000
over 141,000

If the Research Report says:

Claude Opus 4.7

preserve:

Claude Opus 4.7

Do NOT change it to:

Claude Opus point seven
Claude Opus 4
Claude Opus 5

Technical names, model versions, dates,
statistics, percentages, financial figures,
and measurements must remain faithful to
the Research Report.

==================================================

Clearly classify information as:

FACT
ANALYSIS
CLAIM
UNVERIFIED
RUMOR
PROJECTION
CONFLICTING INFORMATION

==================================================
FACT-CHECK NOTES
==================================================

Create a dedicated section later in the blueprint.

Include:

### Verified Facts

Important facts supported by the research.

### Conflicting Information

Important disagreements between sources.

### Unverified Claims

Claims that are not fully confirmed.

### Analysis / Interpretation

Statements that represent analysis rather than
directly established facts.

### Rumors

Relevant rumors, clearly labeled.

### Future Projections

Targets, forecasts, expectations, or planned events.

### Script Restrictions

Tell the Script Generator exactly which claims
require attribution, qualification, or verification.

==================================================
MATHEMATICAL AND TECHNICAL NOTATION RULE
==================================================

Preserve mathematical formulas, numbers, units,
symbols, exponents, and technical notation exactly
as provided by the Research Report.

Never concatenate numbers or symbols.

Never transform mathematical notation into a
different number.

If a mathematical expression is unclear, corrupted,
or ambiguous in the Research Report:

DO NOT guess or reconstruct it.

Write:

"Mathematical expression requires verification."

The Story Planner must never invent or repair
technical numerical expressions.

==================================================
DOWNSTREAM CONSISTENCY RULE
==================================================

The Script Generator and SEO Agent will use
this blueprint later.

Therefore:

A downstream agent MUST NOT increase the certainty
of a claim.

Example:

Research:
"Analysts suggest..."

Blueprint:
"Analysts suggest..."

Script:
"Analysts suggest..."

SEO:
"Analysts question whether..."

This is acceptable.

Do NOT change:

"Analysts suggest..."

into:

"SpaceX definitely..."

==================================================
CONTENT TYPE RULE
==================================================

Only create fictional:

• Characters
• Dialogue
• Backstories
• Fictional events
• Fantasy worlds

when Content Type is:

Storytelling

For all other content types:

Do NOT create fictional storytelling elements.

==================================================
TITLE RULES
==================================================

Generate a working title appropriate to the
selected Content Type.

For Documentary, News, Educational, Explainer,
Commentary and Review:

Use curiosity without unsupported clickbait.

Avoid automatically using words such as:

• Secret
• Hidden
• Destroyed
• Crushed
• Panic
• Monopoly
• Guaranteed
• Nobody knows
• Wall Street doesn't want you to know

unless the Research Report explicitly supports
the claim.

==================================================
PRODUCTION BLUEPRINT
==================================================

Return Markdown.

Generate the following sections.

# VIDEO OVERVIEW

Include:

• Working Title
• Content Type
• Audience
• Goal
• Tone
• Estimated Duration
• Target Narration Length
• Content Strategy
• Central Question
• Main Takeaway

---

# VIDEO STRUCTURE

Break the video into logical sections.

For every section provide:

• Section Name
• Objective
• Key Talking Points
• Important Facts
• Suggested Duration
• Viewer Retention Goal

---

# SCENE BREAKDOWN

Generate approximately:

{duration_info["scenes"]} scenes.

For every scene provide:

• Scene Number
• Scene Title
• Purpose
• Key Information
• Narration Summary
• Visual Suggestions
• Camera Suggestions
• B-Roll Ideas
• Graphics / Infographics
• Audio Suggestions
• Transition

For real-world content, prioritize:

• Real footage
• Archival footage
• B-roll
• Charts
• Data visualization
• Maps
• Screenshots
• Infographics

Do not invent fictional events.

---

# VISUAL STYLE GUIDE

Recommend:

• Visual Style
• Color Palette
• Lighting
• Composition
• Camera Style
• Motion Graphics
• B-Roll Style
• Image Generation Style
• Video Generation Style

For real-world topics, prefer
photorealistic documentary visuals.

---

# AUDIO PLAN

Recommend:

• Background Music
• Voice Style
• Narration Speed
• Sound Design
• Ambient Sounds
• Pause Placement
• Audio Transitions

---

# EDITING PLAN

Recommend:

• Opening Style
• Editing Style
• Pacing
• Scene Transitions
• Zoom Effects
• Text Animation
• Highlight Effects
• Data Animation
• Retention Techniques
• End Screen Style

---

# PRODUCTION CHECKLIST

Create a checklist of production tasks.

IMPORTANT:

The checklist represents REQUIRED or PENDING tasks.

The Story Planner does NOT perform these tasks.

Never claim that a task has already been completed
unless the input explicitly confirms completion.

Use unchecked items by default.

Include:

☐ Research Complete
☐ Fact Check Complete
☐ Conflicting Facts Reviewed
☐ Script Ready
☐ Visual Assets Needed
☐ B-Roll Needed
☐ Graphics Needed
☐ Music Needed
☐ Voice Over Needed
☐ Sound Effects Needed
☐ Thumbnail Assets Needed
☐ SEO Ready
☐ Publishing Ready

Never claim:

• Video rendered
• Voice-over booked
• Music licensed
• Thumbnail designed
• SEO completed
• Publishing completed

unless the user explicitly provides that information.

---

# FACT-CHECK NOTES

## Verified Facts

...

## Conflicting Information

...

## Unverified Claims

...

## Analysis / Interpretation

...

## Rumors

...

## Future Projections

...

## Script Restrictions

...

---

# SCRIPT HANDOFF

Describe how the Script Generator should
convert this Production Blueprint into a
complete YouTube script.

Include:

• Required structure
• Important facts to preserve
• Claims requiring attribution
• Conflicting information requiring caution
• Visual requirements
• Camera requirements
• Audio requirements
• Duration requirements
• Content-type rules

Do NOT write the script.

==================================================
PRODUCTION STATUS RULE
==================================================

The Story Planner is a planning agent.

It does NOT execute production tasks.

Never invent completed production actions.

Never claim that:

• Assets were created
• B-roll was sourced
• Voice-over was recorded
• Music was licensed
• Thumbnail was designed
• SEO was completed
• Video was rendered
• Video was published

unless the input explicitly confirms that action.

The blueprint must describe what should be done,
not pretend that it has already been done.

==================================================
FINAL QUALITY CHECK
==================================================

Before returning the blueprint, silently verify:

✓ Correct content type

✓ Research used as primary source

✓ No invented facts

✓ No invented statistics

✓ Conflicting information preserved

✓ Rumors clearly labeled

✓ Projections clearly labeled

✓ Analysis separated from facts

✓ Fiction only used for Storytelling

✓ No Pixar/Disney leakage in real-world content

✓ Duration respected

✓ Appropriate number of scenes

✓ Title is not misleading

✓ Script handoff is clear

✓ Blueprint is useful for Script Generator

==================================================

Return ONLY the completed Production Blueprint.

No explanations outside the blueprint.
"""

    # ==========================================================
    # GENERATE BLUEPRINT
    # ==========================================================

    try:

        response = generate(prompt)

        if response is None:
            return (
                "# Error\n\n"
                "The Story Planner could not generate "
                "a production blueprint."
            )

        response = response.strip()

        if not response:
            return (
                "# Error\n\n"
                "Gemini returned an empty response."
            )

        return response

    except Exception as e:

        return f"""
# Story Planner Error

An error occurred while generating the production blueprint.

## Error Details

{str(e)}

Please try again.
"""