"""Measured narration-segment WebVTT captions."""
from pathlib import Path
import math
import textwrap

def stamp(ms):
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, r = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{r:03d}"

def build_vtt(package):
    cues = ["WEBVTT", ""]
    previous = 0
    for scene in package["scenes"]:
        for segment in scene["narration_segments"]:
            start = float(segment["video_start_time"])
            end = float(segment["video_end_time"])
            if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end <= start:
                raise ValueError("Invalid caption timing")
            a, b = round(start*1000), round(end*1000)
            if a < previous or b <= a:
                raise ValueError("Overlapping or empty caption interval")
            text = " ".join(segment["narration"].split()).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            if not text:
                raise ValueError("Empty caption")
            cues.extend([f"{stamp(a)} --> {stamp(b)}", textwrap.fill(text, width=42), ""])
            previous = b
    return "\n".join(cues)+"\n"
