"""Deterministic metadata derived from validated educational scenes."""
import re

def clean(x): return " ".join(str(x or "").split())
def unique(xs): return list(dict.fromkeys(x for x in xs if x))
def metadata(content):
    topic=re.sub(r"^(?:explain|describe|introduce|what is|what are)\s+", "", clean(content["topic"]), flags=re.I).rstrip("?")
    scenes=content["scenes"]
    if not scenes: raise ValueError("No validated scenes")
    terms=[]
    for s in scenes:
        for line in s.get("display_content",[]):
            if not isinstance(line,str): continue
            line=clean(line)
            if re.fullmatch(r"[A-Za-z][A-Za-z -]{2,55}",line) and 1<=len(line.split())<=6:
                line=re.sub(r"^(?:two|three|four|eight|one)\s+", "",line,flags=re.I).lower()
                if line != topic.lower() and line not in ("working mechanism","core components","scientific model","key takeaways"): terms.append(line)
    text=" ".join(clean(s.get("narration")) for s in scenes).lower()
    vocabulary=("forward propagation","sigmoid activation","activation function","weighted sum","weights and biases","hidden neurons","cluster centroids","nearest centroid","unsupervised learning","gravitational acceleration","air resistance","initial velocity","covalent bonds","bent geometry","bond angle","complementary base pairing","semi-conservative replication","gradient descent","learning rate","loss function")
    terms=unique([t for t in vocabulary if t in text]+terms)[:10]
    return topic,terms,scenes

def seo(content,audience=None):
    topic,terms,scenes=metadata(content)
    primary=topic.lower(); duration=content.get("target_duration"); subject=clean(content.get("subject"))
    # BATCH6F_METADATA_V1
    terms=[t for t in terms if t.casefold() not in primary and t not in ("introduction", "worked example", "summary", "components", "mechanism")]
    terms=[t for t in terms if not re.search(r"\b(is|are|update|assign|contains|form)\b", t)]
    titles=unique([f"{topic} Explained Visually",f"{topic}: A Worked Example",f"Understanding {topic}",f"How {topic} Works",f"{topic}: From Concept to Example",f"A Visual Guide to {topic}"]+[f"{topic}: {t.title()} Explained" for t in terms if len(t.split()) >= 2] + [f"{topic}: Key Principles", f"{topic}: Scientific Model", f"{topic}: Common Questions", f"{topic}: Visual Lesson"]+[f"{topic} | {subject}"])[:10]
    longtail=unique([f"{t} in {primary}" for t in terms[:5]]+[f"{primary} worked example"])
    tags=unique([primary]+terms+longtail); tags=[t for t in tags if len(t)<=100]
    hashtags=unique(["#"+re.sub(r"[^A-Za-z0-9]","",t.title()) for t in [topic,subject,"STEM Education"] if t])
    intro=re.split(r"(?<=[.!?])\s+",clean(scenes[0].get("narration")))[0]
    description=f"{intro} This visual lesson covers {', '.join(terms[:4]) or primary}, with a worked example. Designed for {audience or content.get('level','general')+' learners'}."
    sections={"Best SEO Title":titles[0],"10 Alternative Titles":titles,"Thumbnail Text Ideas":[t.upper() for t in [topic]+terms[:5]],"Description":description,"Primary Keyword":primary,"Secondary Keywords":terms,"Long Tail Keywords":longtail,"Relevant Hashtags":" ".join(hashtags),"YouTube Tags":", ".join(tags),"Search Intent":"Educational / informational", "Target Audience":f"{audience or 'Learners'} | {content.get('level','unspecified')}","Pinned Comment":f"Which part of {primary} would you like to explore further?","Community Post":f"Explore {primary} with a worked example.","Shorts Caption":f"{topic} explained visually. {' '.join(hashtags)}","Instagram Caption":f"A visual guide to {primary}: {', '.join(terms[:3])}.","Twitter/X Post":f"Explore {primary} through a visual demonstration.","LinkedIn Post":description,"Facebook Caption":f"Learn about {primary} through a worked example.","Scene Outline":[clean(s.get('scene_title')) for s in scenes],"Publishing Notes":"Final timestamps require assembled video. Use Shorts-compatible publishing options. Search volume, CTR and trends have not been measured.","Upload Checklist":"Check title, description, captions, thumbnail and scientific accuracy.","SEO Quality Assessment":f"{len(terms)} distinct content-derived terms; {len(titles)} title options. No predicted ranking or CTR."}
    return "\n\n".join("# "+k+"\n\n"+("\n".join(f"{i}. {v}" for i,v in enumerate(val,1)) if isinstance(val,list) else val) for k,val in sections.items())

def thumbnails(content,ratio="9:16"):
    if ratio not in ("9:16","16:9"): raise ValueError("Unsupported ratio")
    topic,terms,scenes=metadata(content); concepts=[]
    for i,s in enumerate(scenes,1):
        title=clean(s.get("scene_title")) or f"Scene {i}"
        lines=[clean(x) for x in s.get("display_content",[]) if isinstance(x,str)]
        evidence="; ".join(lines)[:400] or clean(s.get("narration"))[:400]
        label=title.split(" - ")[-1]; overlay=(topic if i==1 else (lines[0] if lines and len(lines[0].split())<=6 and len(lines[0])<=45 else label)).upper()
        overlay=" ".join(overlay.split()[:6])
        direction=f"Illustrate {label.lower()} for {topic}. Reference: {evidence.rstrip(chr(46))}."
        if "k-means" in topic.lower():
            direction += " Show two clearly separated compact point groups, each with a distinct color and a central centroid marker."
        concepts.append(dict(id=i,name=label,recommended=i==1,thumbnail_text=overlay,visual_concept=direction,visual_direction=direction,emotion="Curiosity",subject=topic,story_moment="",image_prompt=f"{ratio} educational illustration. {direction} Use one large central scientific subject, clean dark navy background, cyan and warm gold accents, strong contrast. No lettering, numbers, aspect ratio labels or typography anywhere. The headline is added separately. Preserve scientific relationships; do not invent values or labels.",negative_prompt="Incorrect scientific relationships, extra components, clutter, text, logos, watermarks",aspect_ratio=ratio))
    return dict(status="success",topic=topic,primary_keyword=topic.lower(),topic_terms=terms,seo_keywords=[topic.lower()]+terms,recommended_text_options=unique([c['thumbnail_text'] for c in concepts]),concept_count=len(concepts),concepts=concepts,recommendations=[{k:c[k] for k in ('id','name','thumbnail_text','recommended')} for c in concepts],recommended_concept_id=1,generation=dict(provider="not_connected",mode="prompt_only",image_generation_required=True,aspect_ratio=ratio))

# BATCH7D12C_SEMANTIC_V1
from stem_engine.topic_normalization import concept_query

_BASE_METADATA = metadata
_BASE_THUMBNAILS = thumbnails

_PHRASES = (
    "simple harmonic motion", "restoring force", "restoring torque",
    "time period", "angular displacement", "angular frequency",
    "small-angle approximation", "equilibrium position", "pendulum length",
    "oscillatory motion", "gravitational acceleration", "damping",
    "sum of squared distances", "squared euclidean distance", "cluster centroids",
    "feature scaling", "centroid initialization", "activation function",
    "weighted sum", "learning rate", "loss function", "initial velocity",
    "bond angle", "base pairing", "gear ratio", "electric current"
)

def metadata(content):
    topic, terms, scenes = _BASE_METADATA(content)
    normalized = concept_query(content['topic'])
    if normalized and normalized.casefold() != topic.casefold():
        topic = normalized.title()
    evidence = ' '.join(clean(s.get('narration')) + ' ' + ' '.join(map(str,s.get('display_content',[]))) for s in scenes).lower().replace('small angle','small-angle')
    phrases = [t for t in ("equation of motion", "period calculation", "time period formula") + _PHRASES if re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)', evidence)]
    terms = [t for t in terms if not re.search(r'\b(repeats|depends|ignores|shown|is|are|contains|update|assign)\b',t) and t not in ('bob','gravity','fixed pivot','pendulum string')]
    return topic, unique([t for t in phrases+terms if t not in topic.lower()])[:10], scenes

def visual_direction_for(evidence):
    text=evidence.lower()
    if re.search(r'\bpendulum\b',text):
        return 'Show one fixed pivot and one taut string with a bob, with faint alternate positions along a circular swing arc centered on the pivot; keep string length constant. Use arrows to suggest oscillation.'
    if re.search(r'\b(cluster|centroid|clustering)\b',text):
        return 'Show distinct groups of data points and centroid markers; use arrows to indicate reassignment or centroid movement.'
    if re.search(r'\b(neuron|neurons|neural network)\b',text):
        return 'Show connected input, hidden and output layers with directional connections.'
    if re.search(r'\b(molecule|molecular|bond|bonds)\b',text):
        return 'Show the molecular structure with clearly separated atoms and bonds, preserving the geometry described in the source.'
    if re.search(r'\b(motion|velocity|acceleration|trajectory|oscillation)\b',text):
        return 'Show the moving object with faint successive positions and a directional path consistent with the described motion.'
    if re.search(r'\b(gradient|loss function|regression)\b',text):
        return 'Show a clear graph of the described relationship with highlighted changes and directional arrows.'
    return 'Show the central concept and its explicitly described relationships; use a clear visual hierarchy rather than decorative objects.'

def thumbnails(content,ratio='9:16'):
    package=_BASE_THUMBNAILS(content,ratio)
    topic,terms,scenes=metadata(content)
    labels=['EXPLAINED','KEY COMPONENTS','HOW IT WORKS','THE MODEL','WORKED EXAMPLE','KEY TAKEAWAYS']
    for i,c in enumerate(package['concepts']):
        headline=topic.upper() if i==0 else topic.upper()+' - '+labels[min(i,5)]
        if len(headline)>48: headline=topic.upper()
        c['thumbnail_text']=headline
        from stem_engine.profile_first import match_profile
        matched = match_profile(content['topic'], 'intermediate')
        if matched:
            c['scientific_profile'] = matched[0]['title']
        direction=visual_direction_for(topic+' '+c['visual_direction'])
        c['visual_direction']+=' '+direction
        c['visual_concept']=c['visual_direction']
        c['image_prompt']+=' '+direction+' Make the main subject occupy most of the illustration.'
    package.update(topic=topic,primary_keyword=topic.lower(),topic_terms=terms,seo_keywords=[topic.lower()]+terms)
    package['recommended_text_options']=unique([c['thumbnail_text'] for c in package['concepts']])
    package['recommendations']=[{k:c[k] for k in ('id','name','thumbnail_text','recommended')} for c in package['concepts']]
    return package
