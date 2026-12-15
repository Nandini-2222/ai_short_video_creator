"""Validated thumbnail rendering, with one bounded FLUX fallback."""
import os, re, tempfile
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps
import requests

SIZES={"9:16":(576,1024),"16:9":(1024,576)}

def normalize(data, output, ratio):
    with Image.open(BytesIO(data)) as im:
        im.load()
        if min(im.size)<128: raise ValueError("Image too small")
        im=ImageOps.exif_transpose(im).convert("RGB")
        # Preserve the complete scientific illustration, padding rather than cropping.
        im=ImageOps.pad(im,SIZES[ratio],color=(20,24,32))
        im.save(output,format="PNG")

def render_thumbnail(concept, output, gemini, reference_path=None):
    ratio=concept.get("aspect_ratio","16:9")
    if ratio not in SIZES: raise ValueError("Unsupported thumbnail aspect ratio")
    if not str(concept.get("image_prompt", "")).strip(): raise ValueError("Missing image prompt")
    output=Path(output); output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        raw=Path(folder)/"raw.png"; final=Path(folder)/"final.png"
        from agents.scientific_thumbnail import draw_scientific
        if not reference_path and concept.get("scientific_profile") and draw_scientific(concept,raw):
            from agents.thumbnail_composition import compose
            compose(raw,final,concept["thumbnail_text"],ratio)
            final.replace(output)
            return output,"Python scientific diagram"
        try:
            gemini(concept,raw,reference_path)
            normalize(raw.read_bytes(),final,ratio)
            provider="Gemini"
        except (RuntimeError, requests.RequestException, OSError, ValueError) as exc:
            if reference_path: raise RuntimeError("Gemini failed; reference-image fallback is not supported") from None
            match=re.search(r"API error \((\d+)\)",str(exc))
            if match and int(match.group(1)) not in (400,401,403,404,408,429,500,502,503,504): raise
            from agents.video_agent import _env_value, POLLINATIONS_IMAGE_URL, POLLINATIONS_IMAGE_MODEL, POLLINATIONS_IMAGE_TIMEOUT
            key=_env_value("POLLINATIONS_API_KEY")
            if not key: raise RuntimeError("Gemini failed and Pollinations API key is missing") from None
            from urllib.parse import quote
            w,h=SIZES[ratio]
            prompt=str(concept["image_prompt"])+". No text, logos or watermarks. Avoid: "+str(concept.get("negative_prompt",""))
            try:
                response=requests.get(POLLINATIONS_IMAGE_URL+"/"+quote(prompt,safe=""),params={"model":_env_value("POLLINATIONS_IMAGE_MODEL",POLLINATIONS_IMAGE_MODEL),"width":w,"height":h},headers={"Authorization":"Bearer "+key,"Accept":"image/*"},timeout=POLLINATIONS_IMAGE_TIMEOUT)
                if not response.ok: raise RuntimeError(f"Pollinations HTTP {response.status_code}")
                if not response.headers.get("content-type","").lower().startswith("image/"): raise ValueError("Non-image response")
                normalize(response.content,final,ratio)
            except Exception as fallback:
                raise RuntimeError("Gemini failed; Pollinations fallback failed: "+type(fallback).__name__+(f" (HTTP {response.status_code})" if "response" in locals() else "")) from None
            provider="Pollinations "+_env_value("POLLINATIONS_IMAGE_MODEL",POLLINATIONS_IMAGE_MODEL)
        # BATCH6F_COMPOSITION_V1
        if concept.get("thumbnail_text"):
            from agents.thumbnail_composition import compose
            composed=Path(folder)/"composed.png"
            compose(final,composed,concept["thumbnail_text"],ratio)
            composed.replace(final)
        final.replace(output)
    return output,provider
