"""Deterministic headline composition; preserve the complete illustration."""
from pathlib import Path
import os
from PIL import Image, ImageDraw, ImageFont, ImageOps

SIZES={"9:16":(576,1024),"16:9":(1024,576)}

def compose(source, output, headline, ratio):
    w,h=SIZES[ratio]
    headline=" ".join(str(headline).split()).upper()
    if not headline or len(headline)>160: raise ValueError("Invalid headline")
    fonts=[str(Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"/"arialbd.ttf"),"DejaVuSans-Bold.ttf"]
    def font(size):
        for name in fonts:
            try: return ImageFont.truetype(name,size)
            except OSError: pass
        raise RuntimeError("No scalable headline font found")
    canvas=Image.new("RGB",(w,h),(12,23,42)); d=ImageDraw.Draw(canvas)
    band=int(h*.26); margin=int(w*.06)
    for size in range(int(min(w,h)*.105),11,-1):
        f=font(size); lines=[]; line=""
        for word in headline.split():
            candidate=(line+" "+word).strip()
            if line and d.textlength(candidate,font=f)>w-2*margin:
                lines.append(line); line=word
            else: line=candidate
        if line: lines.append(line)
        text="\n".join(lines); spacing=max(3,size//6)
        box=d.multiline_textbbox((0,0),text,font=f,spacing=spacing,align="center")
        if box[2]-box[0]<=w-2*margin and box[3]-box[1]<=band-28: break
    else: raise ValueError("Headline cannot fit")
    with Image.open(source) as im:
        art=ImageOps.contain(im.convert("RGB"),(w,h-band-8))
        canvas.paste(art,((w-art.width)//2,band+8+(h-band-8-art.height)//2))
    d.rectangle((margin,band-5,w-margin,band-2),fill=(56,189,248))
    d.multiline_text(((w-(box[2]-box[0]))/2-box[0],(band-(box[3]-box[1]))/2-box[1]),text,font=f,fill="white",spacing=spacing,align="center")
    canvas.save(output,format="PNG")
    return Path(output)
