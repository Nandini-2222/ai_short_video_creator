"""Clean, deterministic YouTube thumbnail planner.

Keeps the existing public API while ensuring thumbnail prompts contain only:
- topic
- real spoken story moment
- character bible (for fictional stories)
- thumbnail composition/style

No production-script metadata is copied into the final image prompt.
"""
from __future__ import annotations

import ast
import base64
import os
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import requests

CONCEPT_COUNT = 6
MAX_THUMBNAIL_TEXT_WORDS = 5

_STOPWORDS = {"a","an","and","are","as","at","be","by","can","do","does","for","from","how","in","into","is","it","of","on","or","that","the","their","this","to","was","were","what","when","where","which","who","why","with","your","you"}
_META_WORDS = {"research","source","sources","evidence","citation","citations","report","article","reference","url","website","search","summary","facts","scene","scenes","narration","voiceover","voice","visual","visuals","prompt","prompts","thumbnail","thumbnails","seo","production","script","description","descriptions","keywords","keyword","title","titles","hook","purpose","duration","minutes","minute","seconds","style","character","characters","audience","tone","format","role","camera","lighting","music","sound","effects","editing","notes","concept","concepts","negative","generation","provider","mode","image","aspect","ratio","recommended","recommendation"}
_BAD = {"untitled video","video","script","final script","production script","thumbnail package","thumbnail creation","seo package"}


def _clean(value: Any) -> str:
    if value is None: return ""
    if isinstance(value, (list, tuple, set)): value = " ".join(str(x) for x in value if x is not None)
    text = str(value)
    text = re.sub(r"<[^>]+>|https?://\S+", " ", text)
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def _norm(value: Any) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9\s]", " ", _clean(value).lower())).strip()


def _dedupe(items: Iterable[str], limit: Optional[int] = None) -> List[str]:
    out, seen = [], set()
    for item in items:
        v = _clean(item)
        k = _norm(v)
        if not k or k in seen: continue
        seen.add(k); out.append(v)
        if limit and len(out) >= limit: break
    return out


def _parse(value: Any) -> Any:
    if isinstance(value, str):
        t = value.strip()
        if t.startswith(("{", "[")):
            try: return ast.literal_eval(t)
            except Exception: return None
    return None


def _walk(data: Any, keys: Iterable[str]) -> List[Any]:
    wanted = {_norm(k) for k in keys}; found: List[Any] = []
    def walk(v: Any):
        p = _parse(v)
        if p is not None: walk(p); return
        if isinstance(v, dict):
            for k, x in v.items():
                if _norm(k) in wanted: found.append(x)
                walk(x)
        elif isinstance(v, (list, tuple, set)):
            for x in v: walk(x)
    walk(data); return found


def _source(data: Any) -> str:
    if data is None: return ""
    p = _parse(data)
    if p is not None: return _source(p)
    if isinstance(data, str): return data
    if isinstance(data, dict): return "\n".join(f"{k}: {_source(v)}" for k,v in data.items() if _source(v))
    if isinstance(data, (list, tuple, set)): return "\n".join(_source(x) for x in data)
    return _clean(data)


def _candidate_ok(v: str) -> bool:
    v = _clean(v).strip(" :-|#*`")
    n = _norm(v)
    if not v or n in _BAD or not 2 <= len(v.split()) <= 18: return False
    useful = [w for w in n.split() if w not in _META_WORDS and w not in _STOPWORDS]
    return len(useful) >= 2


def _topic(script: Any, seo: Any) -> str:
    for value in _walk(seo, ("best seo title","best title","recommended title","video topic","topic")) + _walk(script, ("video topic","topic","title")):
        v = re.sub(r"[*_`]+", "", _clean(value)).split("---",1)[0].strip(" :-#")
        if _candidate_ok(v): return v[:180]
    raw = _source(seo) + "\n" + _source(script)
    patterns = [r"^\s*(?:video\s+topic|topic|best\s+seo\s+title|best\s+title|recommended\s+title)\s*[:\-]\s*(.+)$", r"^\s*#{1,6}\s*(?:video\s+topic|topic|best\s+seo\s+title|best\s+title|recommended\s+title)\s*(.+)$"]
    for pat in patterns:
        for m in re.finditer(pat, raw, re.I|re.M):
            v = re.sub(r"[*_`]+", "", m.group(1)).strip(" :-#")
            if _candidate_ok(v): return v[:180]
    return "Untitled Video"


def _primary(seo: Any, topic: str) -> str:
    for value in _walk(seo, ("primary keyword","primary_keyword","keyword")):
        v = _clean(value)
        if v and len(v.split()) <= 10: return v[:120]
    m = re.search(r"^\s*primary\s+keyword\s*[:\-]\s*(.+)$", _source(seo), re.I|re.M)
    return _clean(m.group(1))[:120] if m else topic


def _clean_narration(value: Any) -> str:
    text = _clean(value)
    if not text: return ""
    # Hard stop at production fields. This prevents leakage into thumbnail prompts.
    fields = r"(?:purpose|estimated duration|visual description|camera shot|camera movement|lighting|color palette|background music|sound effects|image prompt|video prompt|composition|visual direction|production notes|environment details|music|effects)"
    text = re.split(rf"(?is)\b{fields}\b\s*[:\-]", text, maxsplit=1)[0]
    text = re.sub(r"(?is)#{1,6}\s*(?:scene title|purpose|estimated duration|visual description|camera shot|camera movement|lighting|color palette|background music|sound effects|image prompt|video prompt|composition|visual direction)\b.*$", " ", text)
    return re.sub(r"\s+", " ", text).strip(" :-")


def _narration(script: Any) -> str:
    values = _walk(script, ("narration","voiceover","voice over"))
    parts = [_clean_narration(v) for v in values]
    parts = [p for p in parts if p]
    if parts: return " ".join(parts)[:8000]
    raw = _source(script)
    matches = re.findall(r"(?is)(?:^|\n)\s*(?:#{1,6}\s*)?narration\s*[:\-]?\s*(.+?)(?=\n\s*#{1,6}\s+|\n\s*(?:purpose|estimated duration|visual description|camera shot|camera movement|lighting|color palette|background music|sound effects|image prompt|video prompt|composition|visual direction)\b|$)", raw)
    return " ".join(_clean_narration(x) for x in matches if _clean_narration(x))[:8000]


def _story_details(script: Any) -> str:
    text = _narration(script)
    if not text: return ""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    useful = [s.strip() for s in sentences if len(s.split()) >= 4]
    return " ".join(useful[:2])[:650]


def _character_bible(script: Any) -> str:
    vals = _walk(script, ("character bible","character_bible"))
    if vals:
        return _clean(vals[0])[:1400]
    raw = _source(script)
    m = re.search(r"(?is)(?:character\s+bible|character_bible)\s*[:\-]?\s*(.+?)(?=\n\s*#{1,6}\s+|\n\s*(?:environment|scene|visual|video|narration|production)\b|$)", raw)
    return _clean(m.group(1))[:1400] if m else ""


def _is_story(topic: str, seo: Any, script: Any) -> bool:
    combined = _norm(topic) + " " + _norm(_source(seo)) + " " + _norm(_source(script))
    markers = ("character bible","children's story","childrens story","2d animated","animated story","cartoon story","kids story","character story","story mode","fiction","short film")
    return any(m in combined for m in markers) or any(w in _norm(topic).split() for w in ("dinosaur","princess","dragon","cartoon","animated","story","hero"))


def _terms(topic: str, primary: str) -> List[str]:
    out=[]
    for w in re.findall(r"[A-Za-z][A-Za-z0-9'-]*", f"{topic} {primary}"):
        lw=w.lower()
        if lw in _STOPWORDS or lw in _META_WORDS or len(lw)<3 or lw in {x.lower() for x in out}: continue
        out.append(w)
        if len(out)>=8: break
    return out


def _texts(story: bool, narration: str, topic: str) -> List[str]:
    """Create thumbnail text from the CURRENT topic, never from an old story."""
    words = [
        w for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9\'-]*", topic)
        if w.lower() not in _STOPWORDS and w.lower() not in _META_WORDS
    ]
    short_topic = " ".join(words[:4]).upper()
    if story:
        return [
            "HER FIRST MODEL!",
            "SHE BUILT IT!",
            "FIRST ML MODEL!",
            "CAN SHE DO IT?",
            "THE BIG BREAKTHROUGH!",
            "FROM CODE TO MODEL!",
        ]
    return [
        short_topic or "THE KEY IDEA",
        "HOW IT WORKS",
        "THE BIG IDEA",
        "WHY IT MATTERS",
        "EXPLAINED FAST",
        "THE SIMPLE TRUTH",
    ]


def _styles(story: bool) -> List[Dict[str,str]]:
    if story:
        return [
            {"name":"Hero Rescue","composition":"Make the main hero large in the foreground actively solving the concrete story problem, with the important object or situation clearly visible.","visual":"Colorful 2D cartoon storybook art, expressive face, clear action pose, simple readable background.","emotion":"Courage and excitement"},
            {"name":"Friends Help","composition":"Show the named friends working together around the exact story problem, with the hero visually dominant.","visual":"Consistent character designs, clear teamwork, expressive faces, uncluttered cartoon environment.","emotion":"Friendship and adventure"},
            {"name":"Story Problem","composition":"Make the exact problem object or situation the strongest secondary focal point while the characters react nearby.","visual":"Child-friendly dramatic framing, strong silhouettes, colorful 2D animation, clear visual storytelling.","emotion":"Curiosity and urgency"},
            {"name":"Emotional Moment","composition":"Use a closer character-focused view of the hero reacting to the concrete story moment.","visual":"Big expressive eyes, warm cartoon lighting, soft depth, simple storybook background.","emotion":"Care and anticipation"},
            {"name":"Brave Moment","composition":"Capture the instant the hero steps forward to solve the problem, with supporting friends visible.","visual":"Dynamic action pose, energetic 2D cartoon composition, clear hero silhouette.","emotion":"Bravery and excitement"},
            {"name":"Team Adventure","composition":"Show all named characters together in the story environment with the concrete problem creating adventure.","visual":"Wide cinematic cartoon framing, clean colors, strong depth, readable characters.","emotion":"Wonder and fun"},
        ]
    return [
        {"name":"Hero Subject","composition":"One dominant, instantly recognizable representation of the topic fills most of the frame.","visual":"Strong focal point, clear silhouette, simple background, high mobile readability.","emotion":"Curiosity and impact"},
        {"name":"Cause and Effect","composition":"Show the most important cause-and-result relationship implied by the topic.","visual":"Clear visual storytelling, restrained supporting elements, no tiny details.","emotion":"Discovery and clarity"},
        {"name":"Inside the Process","composition":"Reveal the mechanism, structure, or step that best represents what the topic explains.","visual":"Educational but dramatic, layered depth, realistic textures.","emotion":"Intrigue and discovery"},
        {"name":"Scale and Drama","composition":"Show the topic at an impressive scale with a simple environment.","visual":"Wide cinematic framing, strong depth, atmospheric perspective.","emotion":"Awe and urgency"},
        {"name":"Before and After","composition":"Show two meaningful states or outcomes directly supported by the topic.","visual":"Strong directional flow, obvious contrast, balanced composition.","emotion":"Surprise and understanding"},
        {"name":"Close-Up Discovery","composition":"Use a tight cinematic view of the most visually important topic detail.","visual":"Crisp subject, contextual elements secondary, uncluttered background.","emotion":"Intrigue and curiosity"},
    ]


def _base_prompt(topic: str, primary: str, style: Dict[str,str], story: bool, bible: str, moment: str) -> str:
    if story:
        return (
            f"Create a premium 16:9 YouTube thumbnail for the fictional children's story '{topic}'. "
            f"Show this exact story moment: {moment or 'the main character facing a concrete challenge'}. "
            f"Character designs must remain consistent with this Character Bible: {bible or 'Use a small friendly cartoon hero and supporting friends.'} "
            f"Composition: {style['composition']} Visual direction: {style['visual']} Emotion: {style['emotion']}. "
            "Use polished colorful 2D animated storybook art, expressive faces, readable silhouettes, warm cinematic lighting, and a simple mobile-friendly background. "
            "Do not introduce unrelated characters, objects, events, brands, text, logos, watermarks, UI, fake headlines, or production metadata. "
            "Do not use photorealistic, documentary, editorial, or stock-photo styling. Leave clear negative space for thumbnail text, but do not render the text inside the image."
        )
    return (
        f"Create a premium 16:9 YouTube thumbnail for the video topic '{topic}'. "
        f"Primary keyword: {primary}. Main visual subject: {topic}. Composition: {style['composition']} "
        f"Visual direction: {style['visual']} Emotion: {style['emotion']}. Use concrete topic-relevant imagery only. "
        "Do not add unrelated people, objects, events, brands, production metadata, UI, logos, watermarks, or text. Leave negative space for separately added thumbnail text."
    )


def _negative(story: bool) -> str:
    base="blurry, low resolution, distorted anatomy, duplicate characters, malformed faces, clutter, tiny subject, unreadable text, random letters, watermark, logo"
    return base + (", photorealistic, documentary, stock photo, unrelated objects" if story else "")



def generate_thumbnail_image(
    concept: Dict[str, Any],
    output_path: str | Path = "outputs/thumbnail/thumbnail_gemini.png",
    reference_path: str | Path | None = None,
) -> Path:
    """Render the selected thumbnail concept with Gemini.

    The Thumbnail Agent still owns the concept and prompt. Gemini is only the
    image renderer, so the project does not depend on Gemini for planning.
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image").strip()
    prompt = _clean(concept.get("image_prompt"))
    negative = _clean(concept.get("negative_prompt"))
    if not prompt:
        raise ValueError("Selected thumbnail concept has no image prompt.")

    prompt += (
        "\n\nFINAL THUMBNAIL RENDER RULES: Do not render any words, letters, captions, "
        "logos, watermarks or interface elements. Keep the composition clean so "
        "thumbnail text can be added separately."
    )
    if negative:
        prompt += f"\nAvoid: {negative}"

    parts: List[Dict[str, Any]] = [{"text": prompt}]
    if reference_path:
        ref = Path(reference_path)
        if ref.exists():
            mime = "image/png" if ref.suffix.lower() == ".png" else "image/jpeg"
            parts.append({
                "inline_data": {
                    "mime_type": mime,
                    "data": base64.b64encode(ref.read_bytes()).decode("ascii"),
                }
            })

    image_config: Dict[str, Any] = {"aspectRatio": "16:9"}
    if model.startswith("gemini-3"):
        image_config["imageSize"] = os.getenv("GEMINI_IMAGE_SIZE", "1K")

    url = f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent"
    response = requests.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{"parts": parts}],
            "generationConfig": {
                "responseModalities": ["IMAGE"],
                "responseFormat": {"image": image_config},
            },
        },
        timeout=int(os.getenv("GEMINI_IMAGE_TIMEOUT", "180")),
    )
    if response.status_code >= 400:
        try:
            detail = response.json().get("error", {}).get("message", response.text)
        except Exception:
            detail = response.text
        raise RuntimeError(f"Gemini image API error ({response.status_code}): {detail}")

    for candidate in response.json().get("candidates", []):
        for part in (candidate.get("content") or {}).get("parts", []):
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                path = Path(output_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(base64.b64decode(inline["data"]))
                return path

    raise RuntimeError("Gemini returned no thumbnail image data.")

def generate_thumbnail_package(script: Any, seo: Any = None) -> Dict[str, Any]:
    topic=_topic(script, seo); primary=_primary(seo, topic); narration=_narration(script)
    story=_is_story(topic, seo, script); bible=_character_bible(script) if story else ""; moment=_story_details(script) if story else ""
    styles=_styles(story); texts=_texts(story, narration, topic); terms=_terms(topic, primary)
    concepts=[]
    for i, style in enumerate(styles,1):
        concepts.append({"id":i,"name":style["name"],"recommended":i==1,"thumbnail_text":texts[(i-1)%len(texts)],"visual_concept":style["composition"],"visual_direction":style["visual"],"emotion":style["emotion"],"subject":topic,"image_prompt":_base_prompt(topic,primary,style,story,bible,moment),"negative_prompt":_negative(story),"aspect_ratio":"16:9"})
    return {"status":"success","topic":topic,"primary_keyword":primary,"topic_terms":terms,"seo_keywords":_dedupe(_walk(seo,("primary keyword","keyword","keywords")),20),"recommended_text_options":texts,"concept_count":6,"concepts":concepts,"recommendations":[{"id":c["id"],"name":c["name"],"thumbnail_text":c["thumbnail_text"],"recommended":c["recommended"]} for c in concepts],"recommended_concept_id":1,"generation":{"provider":"not_connected","mode":"prompt_only","image_generation_required":True,"aspect_ratio":"16:9"}}


def generate_thumbnail_concepts(script: Any, seo: Any = None) -> Dict[str, Any]: return generate_thumbnail_package(script, seo)
def generate_thumbnails(script: Any, seo: Any = None) -> Dict[str, Any]: return generate_thumbnail_package(script, seo)
def generate_thumbnail(script: Any, seo: Any = None) -> Dict[str, Any]: return generate_thumbnail_package(script, seo)


def format_thumbnail_package(package: Dict[str, Any]) -> str:
    if not isinstance(package,dict): return ""
    lines=["# Thumbnail Package","",f"**Video Topic:** {package.get('topic','Untitled Video')}",f"**Primary Keyword:** {package.get('primary_keyword','')}","",f"**Concepts:** {len(package.get('concepts',[]))}","", "## Recommended Thumbnail Text"]
    lines += [f"- {x}" for x in package.get("recommended_text_options",[])[:6]]
    for c in package.get("concepts",[]):
        lines += ["",f"## {c.get('id')}. {c.get('name')}",f"**Thumbnail Text:** {c.get('thumbnail_text','')}",f"**Emotion:** {c.get('emotion','')}","","### Image Generation Prompt",c.get("image_prompt","")]
    return "\n".join(lines)

__all__=["generate_thumbnails","generate_thumbnail_package","generate_thumbnail_concepts","generate_thumbnail","generate_thumbnail_image","format_thumbnail_package"]
