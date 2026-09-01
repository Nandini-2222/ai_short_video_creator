import re

from utils.ai_client import generate

def _count_narration_words(script):
    """
    Count only spoken Narration text from the generated
    production script.

    Production instructions such as image prompts,
    camera directions, editing notes, etc. are ignored.
    """

    narration_blocks = re.findall(
        r"### Narration\s*\n(.*?)(?=\n### |\n## Scene |\Z)",
        script,
        flags=re.DOTALL | re.IGNORECASE
    )

    narration_text = " ".join(
        block.strip()
        for block in narration_blocks
    )

    if not narration_text:
        return 0

    return len(narration_text.split())


def generate_script(
    story_plan,
    length,
    tone,
    audience,
    content_style
):
    """
    Convert the Story Planner Production Blueprint
    into a complete YouTube production script.

    The function signature is intentionally preserved
    so the existing project architecture continues
    to work without changes.
    """

    # ==========================================================
    # DURATION SETTINGS
    # ==========================================================

    duration_rules = {

        "30 Seconds": {
            "words": "65–75",
            "scenes": "3–4"
        },

        "60 Seconds": {
            "words": "130–150",
            "scenes": "4–6"
        },

        "90 Seconds": {
            "words": "195–225",
            "scenes": "5–7"
        },

        "3 Minutes": {
            "words": "390–450",
            "scenes": "6–9"
        },

        "5 Minutes": {
            "words": "650–750",
            "scenes": "8–12"
        }
    }

    duration_info = duration_rules.get(
        length,
        {
            "words": "130–150",
            "scenes": "4–6"
        }
    )

    # ==========================================================
    # CONTENT TYPE RULES
    # ==========================================================

    content_rules = {

        "Documentary": """
DOCUMENTARY MODE

Create a factual, cinematic documentary script.

Priorities:

• Verified information
• Research-based narration
• Clear context
• Timeline and progression
• Evidence
• Statistics
• Analysis
• Balanced presentation

Do NOT:

• Invent characters
• Invent dialogue
• Invent fictional events
• Turn real people into fictional characters
• Use fantasy storytelling
• Use Pixar, Disney, Anime, Ghibli, or cartoon styles
  unless explicitly requested in the blueprint

Visual direction should prefer:

• Photorealistic documentary footage
• Archival footage
• Real-world locations
• News-style graphics
• Financial charts
• Maps
• Data visualizations
• Product footage
• B-roll
• Cinematic real-world photography
""",

        "News": """
NEWS MODE

Create a concise news-style script.

Priorities:

• What happened
• When it happened
• Who is involved
• Verified facts
• Relevant numbers
• Why it matters
• What happens next

Clearly attribute claims.

Do not present rumors or speculation as confirmed facts.

Visuals should use:

• News graphics
• Headlines
• Charts
• Maps
• Real-world footage
• Screenshots
• Relevant B-roll
""",

        "Educational": """
EDUCATIONAL MODE

Create a clear teaching script.

Priorities:

• Explain the concept
• Break complex information into simple ideas
• Use examples
• Use comparisons
• Build understanding progressively
• End with key takeaways

Visuals should use:

• Diagrams
• Infographics
• Charts
• Screen demonstrations
• Real-world examples
• Simple animations where useful
""",

        "Explainer": """
EXPLAINER MODE

Create a structured explanatory video.

Use:

Problem
→ Context
→ Explanation
→ Evidence
→ Example
→ Implication
→ Conclusion

Keep the explanation simple and engaging.

Use diagrams, charts, B-roll and visual demonstrations.
""",

        "Commentary": """
COMMENTARY MODE

Create an analytical commentary script.

Clearly separate:

• Facts
• Evidence
• Analysis
• Opinion

Never disguise personal interpretation as established fact.

Present reasonable counterpoints when relevant.
""",

        "Review": """
REVIEW MODE

Create a structured review.

Cover:

• What it is
• Important features
• Strengths
• Weaknesses
• Evidence
• Comparison
• Final assessment

Do not invent product features or performance claims.
""",

        "Storytelling": """
STORYTELLING MODE

Create a cinematic narrative script.

The Story Blueprint controls:

• Characters
• Character appearance
• World
• Conflict
• Story progression
• Emotional development
• Ending

Only use fictional characters and dialogue when they
are present or explicitly requested in the Story Blueprint.

Respect the selected visual style.
"""
    }

    selected_content_rules = content_rules.get(
        content_style,
        content_rules["Documentary"]
    )

    # ==========================================================
    # VISUAL MODE
    # ==========================================================

    if content_style in [
        "Documentary",
        "News",
        "Educational",
        "Explainer",
        "Commentary",
        "Review"
    ]:

        visual_mode = """
REAL-WORLD VISUAL MODE

Use realistic visual language.

Preferred styles:

• Photorealistic
• Cinematic documentary
• Editorial photography
• Real-world B-roll
• Archival style
• Professional broadcast graphics
• Data visualization
• Infographics

Do NOT automatically use:

• Pixar
• Disney
• DreamWorks
• Ghibli
• Anime
• Cartoon
• Fantasy CGI

unless the Story Blueprint explicitly requests such a style.
"""

    else:

        visual_mode = """
STORY VISUAL MODE

Follow the visual style specified by the
Story Blueprint.

Maintain complete consistency for:

• Character appearance
• Clothing
• Hairstyle
• Age
• Environment
• Props
• Lighting
• Color palette
• Art style
"""
    # ==========================================================
    # MASTER PROMPT
    # ==========================================================

    prompt = f"""
You are an expert YouTube Script Producer,
Documentary Writer,
Visual Director,
and Production Script Specialist.

Your job is to convert the Production Blueprint
below into a complete YouTube production script.

You are NOT the Story Planner.

You MUST follow the Production Blueprint.

==================================================
PRODUCTION BLUEPRINT
==================================================

{story_plan}

==================================================
PROJECT SETTINGS
==================================================

Content Type:
{content_style}

Target Audience:
{audience}

Tone:
{tone}

Requested Length:
{length}

Target Narration:
{duration_info["words"]} words

Recommended Scenes:
{duration_info["scenes"]}

==================================================
CONTENT TYPE INSTRUCTIONS
==================================================

{selected_content_rules}

==================================================
VISUAL MODE
==================================================

{visual_mode}

==================================================
FACT AND ACCURACY RULES
==================================================

These rules are extremely important.

1. Use ONLY information contained in the
   Production Blueprint.

2. Do NOT invent statistics.

3. Do NOT invent financial figures.

4. Do NOT invent dates.

5. Do NOT invent events.

6. Do NOT invent quotes.

7. Do NOT invent dialogue for real people.

8. Do NOT turn analysis into established fact.

9. Do NOT turn speculation into fact.

10. Do NOT turn rumors into confirmed events.

11. Preserve uncertainty from the Production Blueprint.

12. If the blueprint contains a Fact-Check Notes
    section, follow it exactly.

13. If two figures conflict, do not silently
    choose one.

14. If a claim is marked as unverified, attribute
    it or avoid presenting it as fact.

15. Preserve the meaning of statistics.

16. Never change the unit of a number.

17. Never change billion into trillion.

18. Never change million into billion.

19. Always preserve currency symbols.

20. Use readable financial formatting.

Correct:

$7.81 billion
$18.4 billion
$541 million
12 million subscribers
92%

Incorrect:

7.81billion
18.4billion
541M without context
$7.81 trillion


# NUMBER AND TECHNICAL NAME RULES

21. Preserve technical model names, product names,
    version numbers, dates, percentages, currencies,
    and statistics exactly as written in the
    Production Blueprint.

22. Do NOT convert technical version numbers
    into words.

23. Do NOT convert dates into spoken-word formats.

24. Do NOT convert statistics into different
    numerical formats.

Correct:

Claude Opus 4.7
Claude Mythos 5
141,006
July 23
July 27
July 31
92%

Incorrect:

Claude Opus point seven
Claude Mythos five
one hundred forty-one thousand six
July twenty-third
July twenty-seventh
July thirty-first
ninety-two percent

25. The Narration must preserve the exact written
    technical names and numerical forms from the
    Production Blueprint.

26. Do NOT change the meaning, precision, unit,
    or format of any important number.

27. If a number appears in the Production Blueprint,
    preserve that number rather than estimating,
    rounding, expanding, or replacing it.


# INTERPRETATION AND UNCERTAINTY RULES

28. Do NOT turn implications, recommendations,
    concerns, or future discussions into
    established conclusions.

29. If the Production Blueprint describes something
    as a debate, concern, possibility, recommendation,
    or future consideration, preserve that uncertainty.

30. Do NOT use stronger language such as:

"this proves"
"this demands"
"this will cause"
"this forces"
"this requires"

unless the Production Blueprint explicitly
supports that wording.

31. Prefer neutral wording such as:

"the incident adds to broader debates..."
"the incident raises questions..."
"experts have called for..."
"the issue has prompted discussion..."

32. Do NOT exaggerate the significance of an event.

33. Do NOT describe an AI system as conscious,
    sentient, malicious, intentional, or rogue
    unless the Production Blueprint explicitly
    establishes that fact.

34. If the Production Blueprint says an event
    resulted from a configuration error,
    testing failure, misunderstanding, or other
    operational issue, preserve that explanation.

35. Preserve attribution when presenting opinions,
    expert assessments, interpretations, or claims.

==================================================
DURATION RULES
==================================================

The requested video length is:

{length}

Target narration:

{duration_info["words"]} words.


==================================================
HARD NARRATION WORD LIMIT
==================================================

The narration word count is a HARD REQUIREMENT.

Requested Length:
{length}

Target Narration:
{duration_info["words"]} words.

ONLY spoken Narration sections count toward
the narration word limit.

Do NOT count:

• Scene titles
• Purpose
• Estimated Duration
• Voice Over Style
• Dialogue
• Character Actions
• Facial Expressions
• Body Language
• Environment Details
• Visual Description
• Camera Shot
• Camera Movement
• Lighting
• Color Palette
• Background Music
• Sound Effects
• Image Prompt
• Video Prompt
• Negative Prompt
• Transition
• Editing Notes
• Emotion

For a 60-second script:

The TOTAL spoken narration across ALL scenes
must be approximately 130–150 words.

For other durations:

30 Seconds → 65–75 words
60 Seconds → 130–150 words
90 Seconds → 195–225 words
3 Minutes → 390–450 words
5 Minutes → 650–750 words

Do NOT write 130–150 words PER SCENE.

The target applies to the TOTAL narration.

Before returning the final script, silently count
the words inside every Narration section.

If the total is above the target range,
rewrite and shorten the narration.

If the total is below the target range,
add useful information ONLY when supported
by the Production Blueprint.

Never sacrifice factual accuracy to reach
the word count.

==================================================
RETENTION RULES
==================================================

Create a strong opening.

The first scene should establish:

• The main subject
• The central question or tension
• Why the viewer should continue watching

Use natural retention techniques:

• Questions
• Reveals
• Contrasts
• Surprising facts
• Important consequences

Do NOT use fake suspense.

Do NOT claim something is a "secret"
unless the blueprint explicitly establishes it.

Do NOT use misleading clickbait language.

==================================================
SCRIPT STRUCTURE
==================================================

Use EXACTLY this structure:

# Final Production Script

## Scene 1

### Scene Title

### Purpose

### Estimated Duration

### Narration

### Voice Over Style

### Dialogue

### Character Actions

### Facial Expressions

### Body Language

### Environment Details

### Visual Description

### Camera Shot

### Camera Movement

### Lighting

### Color Palette

### Background Music

### Sound Effects

### Image Prompt

### Video Prompt

### Negative Prompt

### Transition

### Editing Notes

### Emotion

Then continue:

## Scene 2

## Scene 3

## Scene 4

etc.

==================================================
NARRATION
==================================================

Narration must sound natural when spoken aloud.

Use:

• Simple English
• Short sentences
• Natural pauses
• Strong clarity
• Appropriate pacing
• Audience-friendly language

Do NOT sound like a research paper.

Do NOT use unnecessary filler.

Do NOT repeat the same fact.

Do NOT write excessive exposition.

==================================================
VOICE OVER
==================================================

Describe:

• Voice type
• Speed
• Energy
• Emotion
• Pauses

For example:

Professional documentary narrator
Calm but authoritative
Moderate pacing
Slight emphasis on key statistics

Do NOT imitate a specific living person's voice.

==================================================
DIALOGUE
==================================================

For Documentary, News, Educational,
Explainer, Commentary and Review:

Use:

"None"

unless the Production Blueprint explicitly
contains approved dialogue or quotations.

Do NOT invent dialogue for real people.

For Storytelling:

Use dialogue only when supported by
the Story Blueprint.

==================================================
IMAGE PROMPT
==================================================

Generate ONE detailed image-generation prompt
for every scene.

The image prompt must match the content type.

For Documentary:

Use:

• Photorealistic documentary
• Real-world environment
• Editorial composition
• Cinematic lighting
• Realistic materials
• Appropriate camera lens
• Professional composition
• Accurate visual context

For News:

Use:

• Broadcast-news visual language
• Realistic locations
• News graphics
• Editorial imagery

For Educational:

Use:

• Clear diagrams
• Infographics
• Real-world examples
• Educational visualization

For Storytelling:

Use the exact character and world
information from the blueprint.

Do NOT add Pixar, Disney, Anime,
Ghibli or other animation styles unless
explicitly requested.

Every prompt should contain:

Subject
Environment
Composition
Camera
Lens
Lighting
Color Palette
Visual Style
Aspect Ratio

==================================================
VIDEO PROMPT
==================================================

Generate ONE cinematic video-generation prompt
for every scene.

Include only movement appropriate to the scene.

Include:

• Camera movement
• Subject movement
• Environmental movement
• Lighting changes
• Atmospheric motion
• Background activity
• Cinematic pacing

Do NOT automatically add:

• Magic
• Fire
• Smoke
• Fantasy particles
• Supernatural effects

unless appropriate to the content.

==================================================
NEGATIVE PROMPT
==================================================

Use a suitable negative prompt.

For real-world content include:

low quality,
blurry,
distorted,
deformed,
duplicate objects,
incorrect anatomy,
artifacts,
text,
watermark,
logo,
oversaturated,
unrealistic proportions,
fake-looking environment

For Storytelling, additionally include
any relevant unwanted visual characteristics.

==================================================
CAMERA
==================================================

Use professional camera language.

Possible shots:

Wide Shot
Extreme Wide Shot
Medium Shot
Close Up
Extreme Close Up
Over Shoulder
POV
Drone
Tracking
Push In
Pull Out
Pan
Tilt
Orbit

Choose only shots appropriate to the scene.

==================================================
LIGHTING
==================================================

Use appropriate lighting.

Examples:

Natural Daylight
Soft Key Light
Studio Lighting
Golden Hour
Blue Hour
Night Lighting
Neon
Volumetric Light
Soft Rim Light
High Contrast

Do not automatically use dramatic lighting
for every scene.

==================================================
AUDIO
==================================================

Recommend:

• Background Music
• Sound Effects
• Ambient Audio

Audio should match the content.

For Documentary:

• Cinematic documentary score
• Subtle impacts
• Environmental ambience
• Professional transitions

Do not overuse dramatic effects.

==================================================
EDITING
==================================================

Recommend appropriate:

• Cuts
• Match Cuts
• Crossfades
• Push-ins
• Motion Graphics
• Data Animations
• Text Highlights
• B-roll transitions
• Speed changes where appropriate

Do not use a flashy transition every few seconds.

==================================================
CTA
==================================================

Use the CTA from the Production Blueprint.

If no CTA exists:

Do NOT invent one.

Use:

"None"

==================================================
FINAL QUALITY CHECK
==================================================

Before returning the script, silently check:

✓ Correct content type
✓ Correct duration
✓ Correct narration word count
✓ No invented facts
✓ No invented statistics
✓ No invented quotes
✓ No unsupported claims
✓ No Pixar/Disney leakage in non-storytelling content
✓ No fictional characters in documentary content
✓ Consistent terminology
✓ Correct financial formatting
✓ Correct scene order
✓ Blueprint followed
✓ CTA preserved

==================================================

Return ONLY the completed script.

Do not explain your reasoning.

Do not add notes outside the script.
"""

    # ==========================================================
    # GENERATE SCRIPT
    # ==========================================================

    try:

        response = generate(prompt)

        if response is None:

            return (
                "# Script Generation Error\n\n"
                "The Script Generator could not generate "
                "the requested script."
            )

        response = response.strip()

        if not response:

            return (
                "# Script Generation Error\n\n"
                "Local AI model returned an empty script."
            )
                # ==========================================================
        # NARRATION WORD COUNT VALIDATION
        # ==========================================================

        narration_words = _count_narration_words(
            response
        )

        target_range = duration_info["words"]

        # Extract numeric range from values such as "130–150"
        numbers = re.findall(
            r"\d+",
            target_range
        )

        minimum_words = int(numbers[0])
        maximum_words = int(numbers[-1])

                # ==========================================================
        # AUTOMATIC NARRATION LENGTH CORRECTION
        # ==========================================================

        narration_words = _count_narration_words(
            response
        )

        # ----------------------------------------------------------
        # ATTEMPT 1
        # ----------------------------------------------------------

        if narration_words < minimum_words:

            words_needed = minimum_words - narration_words

            correction_prompt = f"""
The generated YouTube script is too short.

Current spoken narration:
{narration_words} words.

Required spoken narration:
{minimum_words}–{maximum_words} words.

You need to ADD approximately {words_needed + 10}
to {words_needed + 25} spoken words.

IMPORTANT:

Do NOT rewrite the entire script.

Do NOT change the scene order.

Do NOT change scene titles.

Do NOT change scene durations.

Do NOT change visual descriptions.

Do NOT change camera directions.

Do NOT change image prompts.

Do NOT change video prompts.

Do NOT change music.

Do NOT change sound effects.

Do NOT change editing instructions.

Do NOT change facts.

Do NOT change statistics.

Do NOT change dates.

Do NOT change technical names.

Do NOT change the ending.

Do NOT invent information.

ONLY expand the existing Narration sections.

Add useful context that already exists in the
Production Blueprint.

The final TOTAL spoken narration MUST be
between {minimum_words} and {maximum_words} words.

Aim for approximately 140 spoken words.

Return the complete production script.

SCRIPT:

{response}
"""

            corrected_response = generate(
                correction_prompt
            )

            if corrected_response:

                corrected_response = (
                    corrected_response.strip()
                )

                corrected_words = (
                    _count_narration_words(
                        corrected_response
                    )
                )

                if (
                    minimum_words
                    <= corrected_words
                    <= maximum_words
                ):

                    response = corrected_response
                    narration_words = corrected_words

        # ----------------------------------------------------------
        # ATTEMPT 2
        # ----------------------------------------------------------

        if narration_words < minimum_words:

            words_needed = minimum_words - narration_words

            correction_prompt_2 = f"""
FINAL LENGTH CORRECTION.

The script narration currently contains:
{narration_words} words.

It MUST contain:
{minimum_words}–{maximum_words} words.

Add approximately {words_needed + 5}–{words_needed + 15}
spoken words.

TARGET:
Approximately 140 total spoken words.

ONLY modify the Narration sections.

Keep every other part of the script EXACTLY the same.

Preserve:

• Every fact
• Every statistic
• Every date
• Every technical name
• Every scene
• Every visual
• Every camera direction
• Every audio instruction
• Every transition
• Every editing instruction
• The ending
• The CTA

Do NOT invent information.

Use additional factual context already present
in the Production Blueprint.

Return the COMPLETE production script.

SCRIPT:

{response}
"""

            corrected_response_2 = generate(
                correction_prompt_2
            )

            if corrected_response_2:

                corrected_response_2 = (
                    corrected_response_2.strip()
                )

                corrected_words_2 = (
                    _count_narration_words(
                        corrected_response_2
                    )
                )

                if (
                    minimum_words
                    <= corrected_words_2
                    <= maximum_words
                ):

                    response = corrected_response_2
                    narration_words = corrected_words_2

        # ----------------------------------------------------------
        # ATTEMPT 3 — FINAL EXPANSION
        # ----------------------------------------------------------

        if narration_words < minimum_words:

            words_needed = minimum_words - narration_words

            correction_prompt_3 = f"""
FINAL REQUIRED CORRECTION.

Current narration:
{narration_words} words.

Minimum required:
{minimum_words} words.

Maximum allowed:
{maximum_words} words.

Add at least {words_needed + 5} useful spoken words.

Aim for 140 total words.

IMPORTANT:

Only modify Narration.

Do not modify anything else.

Do not remove facts.

Do not invent facts.

Do not invent statistics.

Do not invent dates.

Do not invent quotes.

Do not change technical names.

Do not change scene structure.

Do not change visuals.

Do not change camera directions.

Do not change audio.

Do not change editing.

Do not change the ending.

Use only information already contained
in the Production Blueprint.

Return the complete production script.

SCRIPT:

{response}
"""

            corrected_response_3 = generate(
                correction_prompt_3
            )

            if corrected_response_3:

                corrected_response_3 = (
                    corrected_response_3.strip()
                )

                corrected_words_3 = (
                    _count_narration_words(
                        corrected_response_3
                    )
                )

                if (
                    minimum_words
                    <= corrected_words_3
                    <= maximum_words
                ):

                    response = corrected_response_3
                    narration_words = corrected_words_3

                # ==========================================================
        # FINAL WORD COUNT CHECK
        # ==========================================================

        final_narration_words = _count_narration_words(
            response
        )

        # ==========================================================
        # HARD VALIDATION
        # ==========================================================

        if final_narration_words < minimum_words:

            return (
                f"# Script Generation Error\n\n"
                f"The generated narration is too short.\n\n"
                f"Required: {minimum_words}–{maximum_words} words.\n"
                f"Generated: {final_narration_words} words.\n\n"
                f"Please regenerate the script."
            )

        if final_narration_words > maximum_words:

            return (
                f"# Script Generation Error\n\n"
                f"The generated narration is too long.\n\n"
                f"Required: {minimum_words}–{maximum_words} words.\n"
                f"Generated: {final_narration_words} words.\n\n"
                f"Please regenerate the script."
            )

        # ==========================================================
        # RETURN SCRIPT
        # ==========================================================

        return response

    except Exception as e:

        return f"""
# Script Generation Error

An error occurred while generating the script.

## Error Details

{str(e)}

Please try again.
"""
