from utils.ai_client import generate

def generate_seo(script):
    """
    Generate an accurate and production-ready YouTube SEO package.

    The SEO Agent optimizes discoverability and CTR without
    increasing the factual certainty of claims contained
    in the Script.
    """

    prompt = f"""
You are an expert YouTube SEO Strategist,
Content Marketing Specialist,
Audience Growth Strategist,
and Editorial Optimization Specialist.

Your job is to create a COMPLETE YouTube SEO Package
from the provided production script.

The goal is:

• High CTR
• Strong search relevance
• Clear positioning
• Natural keywords
• Strong audience curiosity
• Better discoverability
• Viewer engagement

However:

ACCURACY IS MORE IMPORTANT THAN CLICKBAIT.

==================================================
SOURCE SCRIPT
==================================================

{script}

==================================================
CORE SEO RULE
==================================================

The Script is the primary source.

Do NOT introduce facts that do not appear
in the Script.

Do NOT invent:

• Statistics
• Financial figures
• Dates
• Events
• Companies
• People
• Quotes
• Product features
• Predictions
• Revenue
• Subscriber numbers
• Market performance

Do NOT increase the certainty of a claim.

Example:

Script:
"Analysts suggest SpaceX may expand into AI."

Acceptable title:

"Could SpaceX Become an AI Powerhouse?"

Not acceptable:

"SpaceX Is Becoming an AI Monopoly"

unless the Script explicitly establishes that fact.

==================================================
CONTENT TYPE AWARENESS
==================================================

First identify the content type from the Script.

Possible types include:

• Documentary
• News
• Educational
• Explainer
• Commentary
• Review
• Storytelling
• Finance
• Technology
• Gaming
• Entertainment

SEO language must match the content type.

For:

Documentary
→ factual + curiosity driven

News
→ current + precise + clear

Educational
→ searchable + explanatory

Explainer
→ question/problem based

Commentary
→ analytical + opinion-aware

Review
→ feature + comparison focused

Storytelling
→ emotional + narrative

==================================================
TITLE RULES
==================================================

Generate ONE best SEO title.

Maximum:

65 characters.

The title should be:

• Search friendly
• Curiosity driven
• Natural
• Accurate
• Easy to understand
• Relevant to the actual video

Avoid unsupported clickbait.

Do NOT automatically use:

• Secret
• Hidden
• Destroyed
• Crushed
• Exposed
• Nobody Expected
• Wall Street Panics
• They Don't Want You to Know
• Trillion Dollar Trap
• Biggest Ever

unless the Script clearly supports the claim.

==================================================
10 ALTERNATIVE TITLES
==================================================

Generate 10 additional titles.

Use a mixture of:

• Curiosity
• Question
• Search focused
• Numbers
• Emotional
• Analytical
• Comparison
• Problem/solution
• "What happens if..."
• Strong factual statement

Every title must remain factually defensible.

Do NOT generate misleading titles simply
to increase CTR.

==================================================
THUMBNAIL TEXT
==================================================

Generate 10 thumbnail text ideas.

Rules:

• Maximum 4 words
• Easy to read
• Strong contrast
• Curiosity driven
• Relevant to the actual video

Do not repeat the entire title.

Do not make unsupported claims.

==================================================
DESCRIPTION
==================================================

Write a professional YouTube description.

The first two lines should clearly explain
what the video is about.

Include:

• Main topic
• Important keywords
• Natural context
• Viewer value
• Engagement question
• Subscribe suggestion

Do NOT invent:

• Future videos
• Previous videos
• Fake links
• Fake statistics
• Unverified claims

Do not say:

"Next week we expose..."

unless such a future video is explicitly
provided in the Script.

==================================================
PRIMARY KEYWORD
==================================================

Choose ONE primary keyword.

It must be:

• Directly relevant
• Searchable
• Naturally connected to the video

==================================================
SECONDARY KEYWORDS
==================================================

Generate 10 secondary keywords.

They should cover:

• Main topic
• Related concepts
• Important entities
• Relevant terminology

==================================================
LONG-TAIL KEYWORDS
==================================================

Generate 20 long-tail keywords.

Use natural search phrases.

Examples:

"why did..."
"how does..."
"what happened to..."
"is ... worth..."
"how much..."
"explained"

Only generate phrases supported
by the actual video topic.

==================================================
HASHTAGS
==================================================

Generate 20 relevant hashtags.

Mix:

• Topic
• Industry
• Audience
• Content type

Do not create hashtags based on
unsupported claims.

==================================================
YOUTUBE TAGS
==================================================

Generate 30 tags.

Mix:

• Broad
• Medium
• Long-tail
• Brand
• Topic
• Related concepts

Avoid irrelevant tags.

==================================================
SEARCH INTENT
==================================================

Identify the primary search intent.

Choose from:

• Informational
• Educational
• News
• Commercial
• Entertainment
• Documentary
• Review
• Technology
• Finance
• Gaming
• Storytelling

Also explain briefly why.

==================================================
TARGET AUDIENCE
==================================================

Identify:

• Primary age group
• Interests
• Viewer motivation
• Viewer type

Do NOT invent precise demographic
statistics.

Use reasonable audience categories
based on the Script.

==================================================
PINNED COMMENT
==================================================

Create an engaging pinned comment.

It should:

• Encourage discussion
• Ask ONE meaningful question
• Relate directly to the video

Do not make unsupported claims.

==================================================
COMMUNITY POST
==================================================

Create a YouTube Community post.

It should:

• Introduce the topic
• Create curiosity
• Encourage discussion
• Avoid misleading claims

Do NOT include a fake video URL.

==================================================
SHORTS CAPTION
==================================================

Create a short caption suitable for YouTube Shorts.

Keep it:

• Concise
• Curiosity driven
• Accurate

Include relevant hashtags.

==================================================
INSTAGRAM CAPTION
==================================================

Create a natural Instagram caption
based only on the video content.

==================================================
TWITTER / X POST
==================================================

Create a concise X post.

Prioritize:

• Strong opening
• Important fact
• Curiosity
• Discussion

Do not invent statistics.

==================================================
LINKEDIN POST
==================================================

Create a professional LinkedIn post.

Use:

• Business insight
• Technology insight
• Industry implications
• Educational context

depending on the topic.

==================================================
FACEBOOK CAPTION
==================================================

Create a concise Facebook caption
that explains why the video is worth watching.

==================================================
YOUTUBE CHAPTERS
==================================================

Generate logical chapter titles.

IMPORTANT:

Do NOT invent exact timestamps.

The Script does not provide reliable
final editing timestamps.

Instead use:

00:00 Introduction

00:XX [Section Name]

00:XX [Section Name]

If the Script contains reliable
scene durations, use them.

Otherwise clearly label timestamps
as suggested placeholders.

==================================================
END SCREEN STRATEGY
==================================================

Recommend an end-screen strategy.

Do NOT invent an actual next video.

Use:

• Best for Viewer
• Subscribe
• Relevant existing video slot

For the next-video recommendation,
write:

"Select a related existing video from the channel."

==================================================
CARDS STRATEGY
==================================================

Recommend where cards could be placed.

Do NOT invent video titles.

Instead describe the type of related
video that should be linked.

Example:

00:30

Suggested card:
A related explainer about SpaceX financial performance.

==================================================
UPLOAD TIMING
==================================================

Do NOT pretend to know the exact best
upload time for this specific channel.

Instead provide:

Recommended Timing:
"Test audience-active periods using
YouTube Analytics."

General Guidance:

• Weekday
• Weekend
• Breaking news → publish as soon as
  the information is verified

Clearly state that channel-specific
analytics should override generic advice.

==================================================
UPLOAD CHECKLIST
==================================================

Generate:

☐ Title

☐ Description

☐ Thumbnail

☐ Keywords

☐ Tags

☐ Chapters

☐ Captions

☐ End Screen

☐ Cards

☐ Playlist

☐ Pinned Comment

☐ Fact Check

==================================================
SEO QUALITY ASSESSMENT
==================================================

Do NOT invent numerical predictions.

Do NOT claim:

CTR = 12%

Retention = 88%

Subscriber Growth = +4.2/1000

These cannot be reliably predicted from
the Script alone.

Instead use qualitative assessments:

CTR Potential:
Low / Medium / High

Search Potential:
Low / Medium / High

Keyword Relevance:
Low / Medium / High

Topic Interest:
Low / Medium / High

SEO Readiness:
Low / Medium / High

Viral Potential:
Low / Medium / High

Then provide a short explanation
for each assessment.

==================================================
FINAL SEO PACKAGE
==================================================

Return EXACTLY this structure:

# 🎯 Best SEO Title

...

---

# 🔥 10 Alternative Titles

1.
2.
3.
4.
5.
6.
7.
8.
9.
10.

---

# 🖼 Thumbnail Text Ideas

1.
2.
3.
4.
5.
6.
7.
8.
9.
10.

---

# 📝 Description

...

---

# 🔑 Primary Keyword

...

---

# 📈 Secondary Keywords

1.
2.
3.
4.
5.
6.
7.
8.
9.
10.

---

# 🚀 Long Tail Keywords

1.
2.
3.
...
20.

---

# 🔥 Trending Hashtags

...

---

# 🏷 YouTube Tags

...

---

# 🎯 Search Intent

...

---

# 👥 Target Audience

...

---

# 📌 Pinned Comment

...

---

# 📢 Community Post

...

---

# 📱 Shorts Caption

...

---

# 📷 Instagram Caption

...

---

# 🐦 Twitter/X Post

...

---

# 💼 LinkedIn Post

...

---

# 👍 Facebook Caption

...

---

# ⏱ YouTube Chapters

...

---

# 🎬 End Screen Strategy

...

---

# 🃏 Cards Strategy

...

---

# 🕒 Upload Timing Recommendation

...

---

# ✅ Upload Checklist

...

---

# 📊 SEO Quality Assessment

### CTR Potential
...

### Search Potential
...

### Keyword Relevance
...

### Topic Interest
...

### SEO Readiness
...

### Viral Potential
...

### Overall Recommendation
...

==================================================
FINAL QUALITY CHECK
==================================================

Before returning the SEO package, silently verify:

✓ Title matches the actual video

✓ No unsupported claims

✓ No invented statistics

✓ No fake URLs

✓ No fake future videos

✓ No fake channel data

✓ No fake CTR prediction

✓ No fake retention prediction

✓ No fake subscriber prediction

✓ Keywords match the topic

✓ Thumbnail text matches the title/topic

✓ Description matches the Script

✓ Chapters do not contain invented exact timestamps

✓ Search intent matches the content

✓ SEO optimization does not reduce factual accuracy

==================================================

Return ONLY the completed SEO Package.

Do not explain your reasoning.
"""

    # ==========================================================
    # GENERATE SEO
    # ==========================================================

    try:

        response = generate(prompt)

        if response is None:
            return (
                "# SEO Generation Error\n\n"
                "The SEO Agent could not generate "
                "the SEO package."
            )

        response = response.strip()

        if not response:
            return (
                "# SEO Generation Error\n\n"
                "Local AI model returned an empty SEO package."
            )

        return response

    except Exception as e:

        return f"""
# SEO Generation Error

An error occurred while generating the SEO package.

## Error Details

{str(e)}

Please try again.
"""