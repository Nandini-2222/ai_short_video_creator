"""Conservative production adapter for illustrative scientific animations."""
import re
from stem_engine.generalized_model_router import build_visual_data

TERMS = {
    'transformer': ('turn', 'voltage'),
    'hydraulics': ('pressure', 'force'),
    'kinematics': ('joint', 'position'),
    'beam': ('load', 'reaction'),
    'bernoulli': ('pressure', 'velocity'),
    'induction': ('flux', 'induc'),
    'osmosis': ('water', 'membrane'),
}
# Nominal durations of the tested prototype sequences, including final hold.
TOTAL = {'transformer':7.9,'hydraulics':7.9,'kinematics':7.3,
         'beam':8.7,'bernoulli':9.18,'induction':6.5,'osmosis':6.9}

def eligible(package, scene, duration):
    data=build_visual_data(package.get('topic',''))
    if not data or duration < 8 or scene.get('role') != 'mechanism': return None
    if package.get('requested_dimension') == '3d': return None
    config=scene.get('animation_instruction',{}).get('config',{})
    if config.get('segment_timings') or len(scene.get('narration_segments') or []) > 1: return None
    narration=scene.get('narration','').lower()
    # Do not substitute a fixed numerical demonstration for spoken numerical data.
    if re.search(r'\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|hundred|thousand|half|double|twice|triple)\b', narration): return None
    if not all(t in narration for t in TERMS[data['model']]): return None
    return data

class TimedScene:
    def __init__(self, scene, scale): self.scene=scene; self.scale=scale
    def __getattr__(self,key): return getattr(self.scene,key)
    def play(self,*args,**kwargs):
        kwargs['run_time']=max(1/30,kwargs.get('run_time',1)*self.scale)
        return self.scene.play(*args,**kwargs)
    def wait(self,duration=1,**kwargs):
        return self.scene.wait(max(1/30,duration*self.scale),**kwargs)

def render_production_model(scene):
    data=eligible(scene.package,scene.scene_data,scene.target_duration)
    if not data: return False
    from manim import Text, DOWN
    from animation_engine.generalized_scientific_visuals import render_generalized_model
    note=Text('Illustrative idealized model',font_size=18).to_edge(DOWN,buff=.22)
    scene.add(note)
    # Reserve time for frame rounding and the outer renderer's final hold.
    scale=min(1.5,(scene.target_duration-scene.renderer.time-.65)/TOTAL[data['model']])
    result=render_generalized_model(TimedScene(scene,scale),scene.package['topic'])
    print('[GENERALIZED PRODUCTION]',data['model'], '| illustrative | scene-level timing')
    return result



# FLEXIBLE_SCIENTIFIC_ROUTING_V1

_previous_eligible = eligible

MODEL_CONCEPTS = {
    "hydraulics": (
        "pascal", "confined fluid",
        "fluid pressure", "hydraulic pressure"
    ),
    "transformer": (
        "electromagnetic induction",
        "primary coil", "secondary coil"
    ),
    "kinematics": (
        "joint movement", "joint position",
        "joint rotation"
    ),
    "beam": (
        "support reaction", "beam load",
        "load distribution"
    ),
    "bernoulli": (
        "bernoulli", "fluid velocity",
        "pressure difference"
    ),
    "induction": (
        "magnetic flux", "induced voltage",
        "electromagnetic induction"
    ),
    "osmosis": (
        "semipermeable membrane",
        "semi-permeable membrane",
        "water movement"
    )
}


def flexible_candidate(package, scene, duration):

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return None

    if scene.get("role") in (
        "introduction", "intro", "summary",
        "recap", "conclusion"
    ):
        return None

    if scene.get("visual_strategy") != "text":
        return None

    route = scene.get("scientific_route") or {}

    if (
        package.get("requested_dimension") == "3d"
        or route.get("selected_dimension") == "3d"
    ):
        return None

    if duration < 8:
        return None

    if len(scene.get("narration_segments") or []) > 1:
        return None

    settings = (
        scene.get("animation_instruction") or {}
    ).get("config", {})

    if settings.get("segment_timings"):
        return None

    data = build_visual_data(
        package.get("topic", "")
    )

    if not data:
        return None

    model = data.get("model")

    if model not in MODEL_CONCEPTS:
        return None

    narration = scene.get("narration", "").lower()

    title = scene.get("scene_title", "").lower()

    if re.search(
        r"\d|\b(?:half|double|twice|triple|"
        r"hundred|thousand|not|never|unless)\b",
        narration
    ):
        return None

    matches = [
        concept
        for concept in MODEL_CONCEPTS[model]
        if concept in narration
    ]

    if not matches:
        return None

    # Require actual explanatory context.
    if model == "hydraulics":

        if not (
            "pressure" in narration
            and "fluid" in narration
        ):
            return None

    else:

        if not all(
            term in narration
            for term in TERMS[model]
        ):
            return None

    score = len(matches)

    score += 3 * sum(
        concept in title
        for concept in matches
    )

    return data, score


def eligible(package, scene, duration):

    existing = _previous_eligible(
        package, scene, duration
    )

    if existing:
        return existing

    candidate = flexible_candidate(
        package, scene, duration
    )

    if not candidate:
        return None

    data, score = candidate

    # Preserve existing model selections.
    for other in package.get("scenes", []):

        other_duration = float(
            other.get("duration_seconds") or 0
        )

        if _previous_eligible(
            package, other, other_duration
        ):
            return None

    ranked = []

    for other in package.get("scenes", []):

        other_duration = float(
            other.get("duration_seconds") or 0
        )

        result = flexible_candidate(
            package, other, other_duration
        )

        if result:

            ranked.append((
                result[1],
                int(other["scene_number"])
            ))

    if ranked:

        best = sorted(
            ranked,
            key=lambda item: (-item[0], item[1])
        )[0][1]

        if int(scene["scene_number"]) != best:
            return None

    return data

