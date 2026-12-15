"""Conservative production candidates, reviewed before execution."""
from copy import deepcopy
from stem_engine.scientific_mechanism_selector import prepare_mechanism

def production_candidates(package):
    from stem_engine.profile_first import match_profile
    topic = package['topic']
    if match_profile(topic, package.get('level', 'beginner')):
        return {}
    candidates = []
    for scene in package['scenes']:
        route = scene.get('scientific_route') or {}
        if route.get('route_type') != 'generalized_2d':
            continue
        if scene.get('action_narration_ready') or scene.get('segment_timings') or len(scene.get('narration_segments') or []) > 1:
            continue
        raw_duration = scene.get('duration_seconds')

        if raw_duration is None:
            raw_duration = scene.get('estimated_duration')

        if raw_duration is None:
            continue

        duration = float(raw_duration)
        if not 8 <= duration <= 60:
            continue
        copy = deepcopy(scene)
        copy.pop('scientific_route', None)
        copy['title'] = copy.get('scene_title', copy.get('title', ''))
        candidate = prepare_mechanism(topic, copy)
        if candidate.get('status') != 'mechanism_prepared':
            continue
        # Prefer an actual demonstration over a foundation scene.
        priority = {'visual_demonstration': 0, 'worked_example': 1, 'mechanism': 2}.get(scene.get('role'), 3)
        candidates.append((priority, scene['scene_number'], candidate))
    result = {}
    used = set()
    for _, number, candidate in sorted(candidates, key=lambda x: x[:2]):
        kind = candidate['mechanism_type']
        if kind not in used:
            result[str(number)] = candidate
            used.add(kind)
    return result
