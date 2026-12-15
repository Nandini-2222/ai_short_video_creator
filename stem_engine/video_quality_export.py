"""Export-only resolution conversion; original production remains unchanged."""
from pathlib import Path
import subprocess, json, hashlib, os, uuid
QUALITIES = {"Draft (480 × 854)": (480,854), "Standard (720 × 1280)": (720,1280), "Full HD (1080 × 1920, upscaled)": (1080,1920)}
def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(path)]))
def export_video(source, quality):
    source = Path(source).resolve(strict=True)
    w,h = QUALITIES[quality]
    original = probe(source)
    video = next(s for s in original["streams"] if s["codec_type"]=="video")
    if (video["width"],video["height"]) == (w,h):
        return source
    stat = source.stat()
    token = hashlib.sha256(f"{source}|{stat.st_size}|{stat.st_mtime_ns}|{w}|{h}".encode()).hexdigest()[:12]
    folder = source.parent / "quality_exports"
    folder.mkdir(exist_ok=True)
    target = folder / f"video_{w}x{h}_{token}.mp4"
    def validate(path):
        data = probe(path)
        v = next(s for s in data["streams"] if s["codec_type"]=="video")
        if (v["width"],v["height"]) != (w,h) or not any(s["codec_type"]=="audio" for s in data["streams"]):
            raise ValueError("Export stream validation failed")
        if abs(float(data["format"]["duration"])-float(original["format"]["duration"])) > .15:
            raise ValueError("Export duration changed")
        if v.get("nb_frames") != video.get("nb_frames"):
            raise ValueError("Export frame count changed")
    if target.exists():
        validate(target)
        return target
    temp = folder / (uuid.uuid4().hex + ".mp4")
    try:
        subprocess.run(["ffmpeg","-v","error","-y","-i",str(source),"-map","0:v:0","-map","0:a:0","-vf",f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1","-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",str(temp)],check=True,timeout=900)
        validate(temp)
        os.replace(temp,target)
    finally:
        temp.unlink(missing_ok=True)
    return target
