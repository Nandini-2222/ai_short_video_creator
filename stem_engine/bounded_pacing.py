"""Bounded silence holds for unprotected educational scenes."""
from copy import deepcopy
from pathlib import Path
from uuid import uuid4
import math
import wave
from .duration_controller import analyze_duration
from .adaptive_scene_package import validate_adaptive_scene_package
from .segment_voice_integration import combine_audio_files
from .adaptive_voice_integration import measure_audio_duration


def plan_holds(package, tolerance=0.05):
    analysis=analyze_duration(package,tolerance=tolerance)
    target=analysis['target_duration']; actual=analysis['actual_duration']
    lower=target*(1-tolerance); upper=target*(1+tolerance)
    available=max(0,min(4.0,upper-actual-0.05))
    eligible=[s for s in package['scenes'] if not s.get('action_narration_ready') and not (s.get('scientific_route') or {}).get('scientific_animation') and len(s.get('narration_segments',[]))==1 and 'whole_scene' in s['narration_segments'][0].get('visual_reference',{}).values()]
    # Only whole-scene holds; never extend an action timeline.
    eligible=[s for s in eligible if not s.get('action_timeline')]
    holds={}
    for s in eligible:
        minimum=7.0 if s['role']=='introduction' else 5.0
        amount=min(2.0,available,max(0,minimum-s['duration_seconds']))
        if amount>=0.05:
            holds[s['scene_number']]=amount; available-=amount
    deficit=lower+0.10-actual-sum(holds.values())
    if actual<lower and deficit>0:
        for s in reversed(eligible):
            n=s['scene_number']; amount=min(2.0-holds.get(n,0),available,deficit)
            if amount>0:
                holds[n]=holds.get(n,0)+amount; available-=amount; deficit-=amount
            if deficit<=1e-8: break
    if actual<lower and actual+sum(holds.values())<lower: return {}
    return holds


def append_silence(src,dst,seconds):
    with wave.open(str(src),'rb') as r:
        params=r.getparams(); data=r.readframes(r.getnframes())
    if params.comptype!='NONE': raise ValueError('PCM WAV required')
    frames=math.ceil(seconds*params.framerate)
    sample=b'\x80' if params.sampwidth==1 else b'\x00'*params.sampwidth
    with wave.open(str(dst),'wb') as w:
        w.setparams(params); w.writeframes(data+sample*params.nchannels*frames)
    return frames/params.framerate


def apply_bounded_pacing(package, output_dir, tolerance=0.05):
    holds=plan_holds(package,tolerance)
    if not holds: return package,{}
    result=deepcopy(package)
    folder=Path(output_dir)/('p'+uuid4().hex[:8]); folder.mkdir(parents=True)
    vp=result['voice_package']; cursor=0.0; applied={}
    for scene,entry in zip(result['scenes'],vp['scenes']):
        n=scene['scene_number']; duration=scene['duration_seconds']
        if n in holds:
            seg=scene['narration_segments'][0]
            path=folder/f's{n:02d}.wav'
            applied[n]=append_silence(seg['audio_path'],path,holds[n])
            duration=measure_audio_duration(path)
            seg.update(audio_path=str(path),duration_seconds=duration,start_time=0.0,end_time=duration)
            scene.update(audio_path=str(path),duration_seconds=duration)
            scene['animation_instruction']['duration_seconds']=duration
            entry.update(path=str(path),duration_seconds=duration)
        for seg in scene['narration_segments']:
            seg['video_start_time']=cursor+seg['start_time']; seg['video_end_time']=cursor+seg['end_time']
        scene.update(actual_start_time=cursor,actual_end_time=cursor+duration)
        cursor+=duration
    combined=combine_audio_files([e['path'] for e in vp['scenes']],folder/'full.wav')
    total=measure_audio_duration(combined)
    vp.update(combined_audio=str(combined),total_duration_seconds=total)
    result.update(combined_audio=str(combined),actual_duration=total,duration_difference=total-result['target_duration'])
    result['voice_report']['total_duration_seconds']=total
    validate_adaptive_scene_package(result)
    analysis=analyze_duration(result,tolerance=tolerance)
    if not analysis['within_tolerance']: return package,{}
    result['bounded_pacing_report']={'holds_seconds':applied,'total_added_seconds':sum(applied.values()),'narration_changed':False,'scientific_actions_changed':False}
    return result,result['bounded_pacing_report']
