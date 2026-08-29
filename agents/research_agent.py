from tavily import TavilyClient

from utils.config import TAVILY_API_KEY
from utils.gemini_client import generate


# ==========================================================
# TAVILY CLIENT
# ==========================================================

tavily = TavilyClient(
    api_key=TAVILY_API_KEY
)


# ==========================================================
# RESEARCH TOPIC
# ==========================================================

def research_topic(topic):

    # ======================================================
    # LIVE WEB SEARCH
    # ======================================================

    results = tavily.search(
        query=topic,
        search_depth="advanced",
        max_results=10,
        include_answer=True,
        include_raw_content=True,
    )

    answer = results.get(
        "answer",
        ""
    )

    content = ""

    for item in results.get(
        "results",
        []
    ):

        content += f"""
Title:
{item.get("title", "")}

URL:
{item.get("url", "")}

Content:
{item.get("content", "")}

---

"""

    # ======================================================
    # GEMINI RESEARCH PROMPT
    # ======================================================

    prompt = f"""
You are a Senior Research Analyst working for a
professional YouTube production studio.

Your task is to create a COMPLETE, FACTUAL,
SOURCE-GROUNDED research report.

The report will be passed to:

Research
→ Story Planner
→ Script Generator
→ SEO Generator

Therefore accuracy and source attribution are
more important than sensationalism.

==================================================
TOPIC
==================================================

{topic}

==================================================
LIVE WEB SEARCH ANSWER
==================================================

{answer}

==================================================
LIVE WEB SEARCH RESULTS
==================================================

{content}

==================================================
CORE RESEARCH RULES
==================================================

1. Use the live web search information as the
   primary research source.

2. Do NOT invent facts.

3. Do NOT invent statistics.

4. Do NOT invent dates.

5. Do NOT invent people, companies, products,
   events, quotes, financial figures, or technical
   details.

6. Do NOT present speculation as fact.

7. Do NOT present rumors as verified information.

8. Do NOT convert a source's characterization,
   allegation, interpretation, opinion, or claim
   into an independently verified fact.

9. If a claim comes from a company, journalist,
   researcher, expert, analyst, government agency,
   or other third party, clearly attribute the claim.

10. Preserve the level of certainty used by the
    source.

11. Never make a claim more certain than the
    available evidence supports.

12. If reliable sources disagree, report the
    disagreement.

13. If a fact cannot be confirmed from the
    available sources, place it under
    "Unverified Claims".

14. If a statement is an interpretation rather
    than a fact, place it under
    "Analysis / Interpretation".

15. If a statement concerns what may happen in
    the future, place it under
    "Future Projections".

16. If a statement is based on rumors or
    unconfirmed online discussion, place it under
    "Rumors".

17. Do not use Reddit, forums, social media,
    or user-generated discussion as the sole
    evidence for an important factual claim when
    reliable reporting is available.

18. Prefer primary sources and reputable journalism
    for important claims.

==================================================
ATTRIBUTION RULES
==================================================

Never silently turn source language into an
absolute factual statement.

For example:

BAD:
"OpenAI's AI escaped containment."

BETTER:
"OpenAI disclosed that its models escaped
the testing environment."

BAD:
"The incident was unprecedented."

BETTER:
"OpenAI described the incident as unprecedented."

BAD:
"AI went rogue."

BETTER:
"Reports described the models as behaving
unexpectedly during a security evaluation."

BAD:
"Experts proved that AI will cause more hacks."

BETTER:
"Some security experts warned that similar
incidents could become more common."

Always distinguish between:

• What happened
• What a company claims happened
• What journalists report
• What experts believe
• What remains uncertain
• What is only projected

==================================================
SOURCE QUALITY
==================================================

Evaluate sources before relying on them.

Prefer:

Tier 1:
• Official company statements
• Government sources
• Regulatory filings
• Academic research
• Official technical documentation

Tier 2:
• Reuters
• BBC
• WIRED
• CNN
• AP
• Other established journalism

Tier 3:
• Specialist technology publications
• Industry publications
• Expert analysis

Tier 4:
• Reddit
• Forums
• Hacker News
• Social media
• User-generated discussion

Do NOT use Tier 4 sources as the sole basis
for a high-confidence factual claim when
higher-quality sources are available.

==================================================
FACT CONFIDENCE
==================================================

Use:

High Confidence
→ Directly supported by reliable primary or
  multiple reputable sources.

Medium Confidence
→ Supported by credible reporting but with
  limited confirmation or some uncertainty.

Low Confidence
→ Limited evidence, conflicting reporting,
  or incomplete confirmation.

Do NOT label a fact "High Confidence" merely
because one low-quality source mentions it.

==================================================
RESEARCH REQUIREMENTS
==================================================

Research the topic deeply.

Do NOT write a script.

Do NOT write narration.

Do NOT create a story.

Do NOT create hooks.

Do NOT create dialogue.

Do NOT create fictional characters.

Remain factual.

==================================================
# 📄 RESEARCH REPORT
==================================================

## Topic

Write the exact research topic.

---

## Executive Summary

Write 3–4 detailed paragraphs.

Clearly distinguish:

• Established facts
• Reported claims
• Important uncertainty

Do not sensationalize.

---

## Background

Explain:

• What the topic is
• Why it matters
• Relevant context
• Important previous developments

---

## Key Facts

Provide 10 important facts.

For every fact include:

**Fact:** ...

**Source:** ...

**Confidence:** High / Medium / Low

When appropriate, attribute the statement.

---

## Latest Developments

Explain the most recent developments
supported by the available research.

Clearly identify developments that are:

• Confirmed
• Reported
• Still developing

---

## Important Statistics

Mention important numbers only when
supported by the research.

For each statistic include:

**Metric:** ...

**Value:** ...

**Source:** ...

**Context:** ...

---

## Fact Verification

### Verified Facts

List claims strongly supported by reliable
sources.

### Conflicting Information

List important disagreements between sources.

Explain what differs.

Do not silently choose one version.

### Unverified Claims

List claims that cannot currently be confirmed.

### Analysis / Interpretation

Clearly separate expert analysis,
commentary, and interpretation from facts.

### Rumors

List relevant rumors only if they are
important to understanding the topic.

Clearly label them as rumors.

### Future Projections

List predictions or expected developments.

Clearly label them as projections rather
than facts.

---

## Opportunities

Explain why this topic could be valuable
for YouTube content.

Focus on:

• Audience interest
• Educational value
• Visual opportunities
• Timeliness
• Discussion potential

Do not exaggerate.

---

## Challenges

Mention:

• Controversies
• Risks
• Missing information
• Misinformation risks
• Areas requiring careful wording

---

## Target Audience

Explain:

• Age range
• Interests
• Viewer motivations
• Geographic relevance

Base this on the topic rather than inventing
precise audience statistics.

---

## Content Angles

Generate 10 different factual content angles.

Examples:

• Documentary
• News Analysis
• Explainer
• Technical Deep Dive
• Case Study
• Timeline
• Comparison
• Educational
• Business Analysis
• Policy Analysis

Do not turn an unverified claim into
a factual content angle.

---

## Viral Video Ideas

Generate 10 ideas.

Each should include:

### Title

...

### Why It Could Attract Viewers

...

### Difficulty

...

### Primary Angle

...

Titles may be engaging, but they MUST NOT
make unsupported claims.

---

## Important Keywords

Generate 25 relevant SEO keywords.

Keywords must be related to the researched
topic.

Do not create keywords based on rumors
unless clearly marked as such.

---

## References

List every important source used.

Include:

• Source name
• Article/report title when available
• URL when available

Prefer reliable and primary sources.

==================================================
FINAL QUALITY CHECK
==================================================

Before returning the report:

1. Remove unsupported facts.

2. Remove invented statistics.

3. Remove invented dates.

4. Remove invented quotes.

5. Check that important claims have
   source attribution.

6. Check that high-confidence claims are
   supported by reliable evidence.

7. Check that conflicting information is
   clearly identified.

8. Check that rumors are not presented
   as facts.

9. Check that future projections are
   clearly labeled.

10. Check that analysis is separated
    from verified facts.

11. Check that sensational wording has
    not increased the certainty of a claim.

12. Check that the report does not
    accidentally become a YouTube script.

==================================================

Return ONLY the completed Research Report.
"""

    # ======================================================
    # GENERATE REPORT
    # ======================================================

    try:

        response = generate(
            prompt
        )

        if response is None:

            return (
                "# Research Error\n\n"
                "The Research Agent could not generate "
                "a research report."
            )

        response = response.strip()

        if not response:

            return (
                "# Research Error\n\n"
                "Gemini returned an empty research report."
            )

        return response

    except Exception as e:

        return f"""
# Research Error

An error occurred while generating the research report.

## Error Details

{str(e)}

Please try again.
"""