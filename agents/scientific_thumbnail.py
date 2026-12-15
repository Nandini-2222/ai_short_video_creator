"""Deterministic illustrative diagrams for selected registered profiles."""
from PIL import Image, ImageDraw
import math

SUPPORTED = {"Simple Pendulum", "K-Means Clustering", "Artificial Neural Network", "Free Fall"}

def draw_scientific(concept, output):
    model=concept.get("scientific_profile")
    if model not in SUPPORTED: return False
    ratio=concept.get("aspect_ratio")
    w,h={"9:16":(576,750),"16:9":(1024,420)}[ratio]
    im=Image.new("RGB",(w,h),(12,23,42)); d=ImageDraw.Draw(im)
    cyan=(56,189,248); gold=(250,190,60); pale=(100,130,160)
    cx=w//2; scale=min(w,h); r=int(scale*.035)
    def dot(x,y,c,rad=r): d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=c)
    if model=="Simple Pendulum":
        px,py=cx,int(h*.13); length=int(min(w*.65,h*.65))
        d.line((px-r*3,py,px+r*3,py),fill=pale,width=8)
        pts=[(px+length*math.sin(math.radians(a)),py+length*math.cos(math.radians(a))) for a in range(-40,41)]
        d.line(pts,fill=cyan,width=4)
        for a in (-40,0,40):
            x=px+length*math.sin(math.radians(a)); y=py+length*math.cos(math.radians(a))
            d.line((px,py,x,y),fill=gold if a==40 else pale,width=5 if a==40 else 2); dot(x,y,gold if a==40 else pale)
        dot(px,py,cyan,r//2)
    elif model=="K-Means Clustering":
        for x,c in ((w*.27,cyan),(w*.73,gold)):
            y=h*.5; spread=scale*.16
            for dx,dy in ((-.8,-.6),(.6,-.8),(-.5,.8),(.8,.5)):
                dot(x+dx*spread,y+dy*spread,c,r//2)
            d.line((x-r,y,x+r,y),fill=c,width=5); d.line((x,y-r,x,y+r),fill=c,width=5)
    elif model=="Artificial Neural Network":
        layers=[[(w*f,h*(j+1)/(n+1)) for j in range(n)] for f,n in ((.18,2),(.5,3),(.82,1))]
        for a,b in zip(layers,layers[1:]):
            for x in a:
                for y in b: d.line((*x,*y),fill=pale,width=3)
        for i,layer in enumerate(layers):
            for x,y in layer: dot(x,y,gold if i==2 else cyan)
    else:
        for i,t in enumerate((0,.33,.66,1)):
            dot(cx,h*.12+h*.66*t*t,gold if i==3 else pale)
        d.line((w*.15,h*.88,w*.85,h*.88),fill=cyan,width=5)
    im.save(output,format="PNG"); return True


# PHASE8F5C_ENGINEERING_THUMBNAILS

_original_scientific_draw = draw_scientific

SUPPORTED = SUPPORTED | {
    "Convolutional Neural Networks",
    "Matrix Multiplication",
    "Series and Parallel Circuits"
}


def draw_scientific(concept, output):

    model = concept.get("scientific_profile")

    if model not in {
        "Convolutional Neural Networks",
        "Matrix Multiplication",
        "Series and Parallel Circuits"
    }:
        return _original_scientific_draw(concept, output)

    from PIL import ImageFont
    import os

    w, h = {
        "9:16": (576, 750),
        "16:9": (1024, 420)
    }[concept["aspect_ratio"]]

    im = Image.new("RGB", (w, h), "#0C172A")
    d = ImageDraw.Draw(im)

    cyan = "#38BDF8"
    gold = "#FABE3C"
    teal = "#2DD4BF"
    white = "#F1F5F9"
    pale = "#64748B"

    def font(size):
        for name in [
            str(Path(os.environ.get(
                "WINDIR", "C:/Windows"
            )) / "Fonts" / "arialbd.ttf"),
            "DejaVuSans-Bold.ttf"
        ]:
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
        raise RuntimeError("No scalable font available")

    from pathlib import Path

    def text(x, y, value, size=24, color=white):
        d.text(
            (x, y), str(value),
            font=font(size),
            fill=color,
            anchor="mm"
        )

    def arrow(x1, y1, x2, y2):
        d.line((x1, y1, x2, y2), fill=teal, width=5)
        angle = math.atan2(y2-y1, x2-x1)
        points = [(x2, y2)]
        for offset in (-0.5, 0.5):
            points.append((
                x2-17*math.cos(angle+offset),
                y2-17*math.sin(angle+offset)
            ))
        d.polygon(points, fill=teal)

    def matrix(values, cx, cy, cell, color, label):

        rows = len(values)
        cols = len(values[0])

        x = cx - cols*cell/2
        y = cy - rows*cell/2

        for i, row in enumerate(values):
            for j, value in enumerate(row):

                left = x+j*cell
                top = y+i*cell

                d.rounded_rectangle(
                    (
                        left+2, top+2,
                        left+cell-2, top+cell-2
                    ),
                    radius=7,
                    fill="#18334C",
                    outline=color,
                    width=3
                )

                text(
                    left+cell/2,
                    top+cell/2,
                    format(float(value), "g"),
                    max(17, int(cell*.40))
                )

        text(
            cx, y-25, label,
            max(19, int(cell*.35)), color
        )

    if model == "Convolutional Neural Networks":

        from stem_engine.matrix_computation import sliding_window

        values = [[1,2,3],[3,4,5],[5,6,7]]
        kernel = [[1,1],[1,1]]

        result = sliding_window(values, kernel)["output"]

        if w < h:

            matrix(values, w*.30, h*.25, 62, cyan, "INPUT")
            matrix(kernel, w*.78, h*.25, 58, gold, "FILTER")

            arrow(w*.30, h*.40, w*.46, h*.53)
            arrow(w*.78, h*.36, w*.54, h*.53)

            matrix(result, w*.50, h*.72, 90, teal, "FEATURE MAP")

        else:

            matrix(values, w*.18, h*.50, 70, cyan, "INPUT")
            matrix(kernel, w*.50, h*.50, 70, gold, "FILTER")
            matrix(result, w*.83, h*.50, 70, teal, "FEATURE MAP")

            arrow(w*.30, h*.50, w*.40, h*.50)
            arrow(w*.60, h*.50, w*.72, h*.50)

        text(w*.50, h*.94, "SLIDING FILTER", 25, cyan)

    elif model == "Matrix Multiplication":

        from stem_engine.matrix_computation import multiply

        a = [[1,2],[3,4]]
        b = [[2,0],[1,2]]
        result = multiply(a,b)["output"]

        if w < h:

            matrix(a, w*.25, h*.24, 75, cyan, "MATRIX A")
            matrix(b, w*.75, h*.24, 75, gold, "MATRIX B")

            text(w*.50, h*.24, "x", 38, white)

            arrow(w*.50, h*.39, w*.50, h*.52)

            matrix(result, w*.50, h*.72, 100, teal, "RESULT")

        else:

            matrix(a, w*.18, h*.50, 80, cyan, "MATRIX A")
            matrix(b, w*.50, h*.50, 80, gold, "MATRIX B")
            matrix(result, w*.83, h*.50, 80, teal, "RESULT")

            text(w*.34, h*.50, "x", 40)
            text(w*.66, h*.50, "=", 40)

        text(w*.50, h*.94, "ROW x COLUMN", 25, cyan)

    else:

        def resistor(x1, y, x2):

            lead = (x2-x1)*.20
            d.line((x1,y,x1+lead,y), fill=cyan, width=4)
            d.line((x2-lead,y,x2,y), fill=cyan, width=4)

            points = [(x1+lead,y)]

            for i in range(1,9):
                x = x1+lead+(x2-x1-2*lead)*i/9
                points.append((x,y+(-1)**i*11))

            points.append((x2-lead,y))
            d.line(points, fill=gold, width=4)

        def circuit(cx, cy, width, height, parallel):

            left, right = cx-width/2, cx+width/2
            top, bottom = cy-height/2, cy+height/2

            d.line(
                (left,top,left,bottom),
                fill=cyan,width=4
            )
            d.line(
                (right,top,right,bottom),
                fill=cyan,width=4
            )

            if parallel:
                resistor(left,top,right)
                resistor(left,cy,right)
                text(cx,top-22,"3 ohms",18,gold)
                text(cx,cy-22,"3 ohms",18,gold)
            else:
                resistor(left,top,cx)
                resistor(cx,top,right)
                text((left+cx)/2,top-22,"3 ohms",18,gold)
                text((right+cx)/2,top-22,"3 ohms",18,gold)

            d.line(
                (left,bottom,cx-8,bottom),
                fill=cyan,width=4
            )
            d.line(
                (cx+8,bottom,right,bottom),
                fill=cyan,width=4
            )

            d.line(
                (cx-8,bottom-20,cx-8,bottom+20),
                fill=white,width=5
            )
            d.line(
                (cx+8,bottom-12,cx+8,bottom+12),
                fill=white,width=5
            )

            text(cx,bottom+35,"6 V",20)

        if w < h:

            text(w*.50,h*.07,"SERIES",30,cyan)
            circuit(w*.50,h*.25,w*.72,h*.20,False)
            text(w*.50,h*.44,"R = 6 ohms | I = 1 A",22,teal)

            text(w*.50,h*.53,"PARALLEL",30,cyan)
            circuit(w*.50,h*.73,w*.72,h*.23,True)
            text(w*.50,h*.94,"R = 1.5 ohms | I = 4 A",22,teal)

        else:

            for cx, parallel in [(w*.25,False),(w*.75,True)]:

                text(
                    cx,h*.08,
                    "PARALLEL" if parallel else "SERIES",
                    30,cyan
                )

                circuit(cx,h*.47,w*.37,h*.43,parallel)

                text(
                    cx,h*.91,
                    "R = 1.5 ohms | I = 4 A" if parallel
                    else "R = 6 ohms | I = 1 A",
                    22,teal
                )

    im.save(output, format="PNG")
    return True
