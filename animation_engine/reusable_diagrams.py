from manim import *
import re


def diagram_kind(package, scene):
    from stem_engine.educational_reliability import scientific_protected
    if scientific_protected(scene) or package.get('requested_dimension') == '3d' or len(scene.get('narration_segments') or []) > 1:
        return None
    if scene.get('role') in ('introduction','intro','summary','recap'):
        return None
    t = re.sub(r'[^a-z0-9]+',' ',str(package.get('topic','')).lower())
    n = str(scene.get('narration','')).lower()
    if re.search(r'\b(?:not|never|unless)\b',n):
        return None
    if 'transformer' in t and 'electrical' in t and 'flux' in n and ('winding' in n or 'coil' in n) and 'alternating' in n:
        return 'magnetic_coupling'
    if 'electrolysis' in t and 'water' in t and all(x in n for x in ('hydrogen','oxygen','cathode','anode')):
        return 'electrode_products'
    if 'client server' in t and all(x in n for x in ('client','server','request')) and ('respond' in n or 'response' in n):
        return 'request_response'
    if 'matrix multiplication' in t and all(x in n for x in ('row','column','sum')):
        return 'row_column_product'
    return None


def render_reusable_diagram(s):
    kind=diagram_kind(s.package,s.scene_data)
    if not kind or s.target_duration < 8:
        return False
    tick=min(0.65,(s.target_duration-1)/24)
    def txt(value,size=23,color=WHITE):
        return Text(str(value),font_size=size,color=color)
    def show(*objects):
        s.play(*[FadeIn(o) for o in objects],run_time=tick)
    def move(dot,path):
        s.play(MoveAlongPath(dot,path),run_time=2*tick)
    title=txt({'magnetic_coupling':'Magnetic coupling','electrode_products':'Water electrolysis','request_response':'Client and server','row_column_product':'Matrix multiplication'}[kind],30).to_edge(UP,buff=.5)
    note=txt('Illustrative model',18,GREY_B).to_edge(DOWN,buff=.55)
    show(title,note)
    if kind=='request_response':
        monitor=VGroup(Rectangle(width=1.15,height=.8,color=BLUE),Line(DOWN*.4,DOWN*.65,color=BLUE),Line(DOWN*.65+LEFT*.35,DOWN*.65+RIGHT*.35,color=BLUE)).move_to(LEFT*1.35+UP*.4)
        server=VGroup(*[VGroup(Rectangle(width=1.1,height=.32,color=GREEN),Dot(RIGHT*.38,radius=.045,color=GREEN)).shift(DOWN*i*.38) for i in range(3)]).move_to(RIGHT*1.35+UP*.4)
        labels=VGroup(txt('Client').next_to(monitor,DOWN),txt('Server').next_to(server,DOWN))
        show(monitor,server,labels)
        a=Arrow(LEFT*.65+UP*.6,RIGHT*.65+UP*.6,buff=0,color=BLUE)
        b=Arrow(RIGHT*.65+UP*.05,LEFT*.65+UP*.05,buff=0,color=GREEN)
        show(a,txt('Request',18).next_to(a,UP,buff=.12))
        d=Dot(a.get_start(),color=YELLOW); show(d); move(d,Line(a.get_start(),a.get_end())); s.remove(d)
        p=txt('Processing',22).move_to(DOWN*1.6); show(p); s.play(Indicate(server),run_time=tick)
        show(b,txt('Response',18).next_to(b,DOWN,buff=.12)); d=Dot(b.get_start(),color=GREEN); show(d); move(d,Line(b.get_start(),b.get_end()))
    elif kind=='magnetic_coupling':
        core=Rectangle(width=2.6,height=2.2,color=GREY_B,stroke_width=15)
        coils=VGroup(*[Ellipse(width=.65,height=.23,color=c).move_to([x,y,0]) for x,c in [(-1.3,ORANGE),(1.3,BLUE)] for y in [-.7,-.35,0,.35,.7]])
        labels=VGroup(txt('Primary',20).move_to([-1.25,-1.6,0]),txt('Secondary',20).move_to([1.25,-1.6,0]),txt('Magnetic core',20).move_to([0,1.6,0]))
        show(core,coils,labels)
        flux=txt('Changing magnetic flux',23,GREEN).move_to(DOWN*2.3); show(flux)
        for direction in [1,-1,1]:
            pts=[[-.95,.85,0],[.95,.85,0],[.95,-.85,0],[-.95,-.85,0]]
            if direction<0: pts.reverse()
            arrows=VGroup(*[Arrow(pts[i],pts[(i+1)%4],buff=.08,color=GREEN,stroke_width=3) for i in range(4)])
            show(arrows); s.play(Indicate(coils),run_time=tick); s.remove(arrows)
        show(txt('Induced AC voltage',23,BLUE).move_to(DOWN*2.85))
    elif kind=='electrode_products':
        vessel=VMobject(color=GREY_B).set_points_as_corners([[-1.65,1,0],[-1.65,-1.6,0],[1.65,-1.6,0],[1.65,1,0]])
        water=Rectangle(width=3.2,height=1.9,stroke_width=0,fill_color=BLUE,fill_opacity=.22).move_to(DOWN*.6)
        electrodes=VGroup(*[Rectangle(width=.18,height=1.55,fill_color=GREY_B,fill_opacity=1).move_to([x,-.25,0]) for x in [-.85,.85]])
        supply=txt('DC supply',23).move_to(UP*2)
        wires=VGroup(*[VMobject(color=c).set_points_as_corners([[x,.52,0],[x,1.55,0],[x*.4,1.55,0]]) for x,c in [(-.85,BLUE),(.85,RED)]])
        labels=VGroup(txt('Cathode (−)',19).move_to([-1,-2,0]),txt('Anode (+)',19).move_to([1,-2,0]),txt('Hydrogen',20,BLUE).move_to([-1,1.1,0]),txt('Oxygen',20,RED).move_to([1,1.1,0]))
        show(vessel,water,electrodes,supply,wires,labels)
        for _ in range(2):
            bubbles=VGroup(*[Circle(radius=.09,color=c).move_to([x+dx,-.6,0]) for x,dx,c in [(-.85,-.13,BLUE),(-.85,.13,BLUE),(.85,.12,RED)]])
            show(bubbles); s.play(bubbles.animate.shift(UP*1.25),run_time=2*tick); s.remove(bubbles)
        show(txt('2H₂O → 2H₂ + O₂',27).move_to(DOWN*2.65))
    else:
        A=[[1,2],[3,4]]; B=[[2,1],[1,3]]
        C=[[sum(A[i][k]*B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
        def grid(values,x,y,hidden=False):
            cells=[]; nums=[]
            for i in range(2):
                for j in range(2):
                    cell=Square(side_length=.65,color=BLUE).move_to([x+(j-.5)*.65,y+(.5-i)*.65,0]); cells.append(cell)
                    nums.append(txt(values[i][j],26).move_to(cell))
            show(*cells)
            if not hidden: show(*nums)
            return cells,nums
        a,_=grid(A,-1.1,1.15); b,_=grid(B,1.1,1.15); show(txt('×',30).move_to(UP*1.15))
        c,nums=grid(C,0,-1.35,True)
        for i in range(2):
            for j in range(2):
                selected=[a[i*2+k] for k in range(2)]+[b[k*2+j] for k in range(2)]
                eq=txt(f'{A[i][0]}×{B[0][j]} + {A[i][1]}×{B[1][j]} = {C[i][j]}',24).move_to(DOWN*.1)
                s.play(*[o.animate.set_stroke(YELLOW,4) for o in selected],FadeIn(eq),run_time=tick)
                show(nums[i*2+j]); s.play(*[o.animate.set_stroke(BLUE,2) for o in selected],FadeOut(eq),run_time=tick)
    print('[REUSABLE_DIAGRAM_RENDERED]',s.scene_data.get('scene_number'),kind)
    return True


# GENERALIZED_DIAGRAM_ROUTING_V2

_previous_diagram_kind = diagram_kind


def diagram_kind(package, scene):

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return None

    if package.get("requested_dimension") == "3d":
        return None

    if len(scene.get("narration_segments") or []) > 1:
        return None

    if scene.get("role") in (
        "introduction", "intro", "summary", "recap"
    ):
        return None

    original = _previous_diagram_kind(package, scene)

    if original:
        return original

    topic = re.sub(
        r"[^a-z0-9]+", " ",
        str(package.get("topic", "")).lower()
    )

    narration = str(
        scene.get("narration", "")
    ).lower()

    if re.search(
        r"\b(?:not|never|unless|without)\b",
        narration
    ):
        return None

    # Magnetic induction and coupled windings.

    if (
        any(x in topic for x in (
            "transformer",
            "mutual induction",
            "magnetic coupling"
        ))
        and "flux" in narration
        and "primary" in narration
        and "secondary" in narration
        and any(x in narration for x in (
            "alternating", "changing", "varying"
        ))
        and any(x in narration for x in (
            "winding", "coil"
        ))
    ):
        return "magnetic_coupling"

    # Water splitting using electrical energy.

    if (
        any(x in topic for x in (
            "water splitting",
            "water electrolysis",
            "electrolysis of water",
            "electrolytic decomposition of water"
        ))
        and all(x in narration for x in (
            "hydrogen", "oxygen",
            "cathode", "anode"
        ))
    ):
        return "electrode_products"

    # Client-server communication across applications.

    if (
        any(x in topic for x in (
            "client server",
            "http",
            "web server",
            "web architecture",
            "rest api",
            "web communication"
        ))
        and all(x in narration for x in (
            "client", "server", "request"
        ))
        and any(x in narration for x in (
            "response", "respond", "returns"
        ))
    ):
        return "request_response"

    # Matrix row-column computation.

    if (
        any(x in topic for x in (
            "matrix multiplication",
            "matrix product",
            "multiplying matrices",
            "matrix dot product"
        ))
        and all(x in narration for x in (
            "row", "column"
        ))
        and any(x in narration for x in (
            "sum", "dot product"
        ))
        and any(x in narration for x in (
            "multiply", "multiplication",
            "multiplied", "product"
        ))
    ):
        return "row_column_product"

    return None

