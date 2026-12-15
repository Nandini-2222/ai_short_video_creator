"""Render bounded visual plans without executing generated code."""
import numpy as np
from manim import (Scene, Circle, Rectangle, Dot, Triangle, Text, VGroup, config,
                   Line, Create, FadeIn, FadeOut, Rotate, Transform,
                   Indicate, always_redraw, BLUE, WHITE, YELLOW)
from stem_engine.universal_visual_schema import validate_visual_plan


def render_sequential_process(scene, plan):
    from manim import Arrow, MoveAlongPath, DOWN, GREEN

    count = len(plan["objects"])
    spacing = min(1.85, config.frame_height * .72 / count)
    width = min(5.5, config.frame_width * .82)
    height = min(.95, spacing * .55)

    groups = {}
    boxes = {}

    for index, obj in enumerate(plan["objects"]):
        ident = obj["id"]

        box = Rectangle(width=width, height=height)
        box.set_stroke(BLUE, width=3)
        box.set_fill(BLUE, opacity=.15)

        text = Text(
            obj["label"],
            font_size=32,
            color=WHITE
        )

        if text.width > width * .86:
            text.scale_to_fit_width(width * .86)

        if text.height > height * .65:
            text.scale_to_fit_height(height * .65)

        text.move_to(box.get_center())

        group = VGroup(box, text)
        group.move_to(
            np.array([
                0,
                ((count - 1) / 2 - index) * spacing,
                0
            ])
        )

        groups[ident] = group
        boxes[ident] = box

    scene.add(*groups.values())

    end = 0.0

    for action in plan["actions"]:
        gap = action["start"] - end

        if gap > 1e-6:
            scene.wait(gap)

        ident = action["id"]
        seconds = action["seconds"]

        if action["op"] == "highlight":

            scene.play(
                Indicate(groups[ident], color=YELLOW),
                run_time=seconds
            )

        elif action["op"] == "connect":

            target = action["target"]

            start = boxes[ident].get_bottom()
            finish = boxes[target].get_top()

            arrow = Arrow(
                start,
                finish,
                buff=.06,
                color=WHITE,
                stroke_width=3,
                max_tip_length_to_length_ratio=.25
            )

            marker = Dot(
                point=arrow.get_start(),
                radius=.065,
                color=GREEN
            )

            scene.play(
                Create(arrow),
                run_time=seconds * .30
            )

            scene.add(marker)

            scene.play(
                MoveAlongPath(marker, arrow),
                run_time=seconds * .55
            )

            scene.play(
                FadeOut(marker),
                run_time=seconds * .15
            )

        end = action["start"] + seconds

    remaining = plan["duration"] - end

    if remaining > 1e-6:
        scene.wait(remaining)


def is_sequential_process(plan):
    objects = plan["objects"]
    actions = plan["actions"]

    if not 2 <= len(objects) <= 5:
        return False

    ids = [obj["id"] for obj in objects]

    if ids != [
        f"stage_{i}" for i in range(len(objects))
    ]:
        return False

    if any(obj["shape"] != "rectangle" for obj in objects):
        return False

    expected = []

    for index, ident in enumerate(ids):
        if index:
            expected.append(
                ("connect", ids[index-1], ident)
            )

        expected.append(("highlight", ident, None))

    actual = [
        (a["op"], a["id"], a.get("target"))
        for a in actions
    ]

    return actual == expected


def render_visual_plan(scene, plan):
    validate_visual_plan(plan)
    if is_sequential_process(plan):
        return render_sequential_process(scene, plan)
    def point(p):
        return np.array([p[0]*config.frame_width*.32,p[1]*config.frame_height*.34,0.0])
    def label(value):
        t=Text(value or " ",font_size=42,color=WHITE)
        if t.width>config.frame_width*.28: t.scale_to_fit_width(config.frame_width*.28)
        return t
    objects={}; shapes={}; labels={}; edges=[]
    hidden={a['id'] for a in plan['actions'] if a['op']=='reveal'}
    visible=set()
    for obj in plan['objects']:
        i=obj['id']; shape={'circle':lambda:Circle(radius=1.0),'rectangle':lambda:Rectangle(width=2.2,height=1.3),'dot':lambda:Dot(radius=0.40),'triangle':lambda:Triangle().scale(1.2)}[obj['shape']]()
        shape.set_color(BLUE).set_fill(BLUE, opacity=.18).set_stroke(width=4)
        text=label(obj['label']).next_to(shape,np.array([0,-1,0]),buff=.22)
        group=VGroup(shape,text).shift(point(obj['position'])-shape.get_center())
        objects[i]=group; shapes[i]=shape; labels[i]=text
        if i not in hidden: scene.add(group); visible.add(i)
    end=0.0
    for a in plan['actions']:
        gap=a['start']-end
        if gap>1e-6: scene.wait(gap)
        i=a['id']; group=objects[i]; op=a['op']; seconds=a['seconds']
        if op not in ('reveal','hide') and i not in visible: raise ValueError('Action on hidden object')
        if op=='move': animation=group.animate.shift(point(a['to'])-shapes[i].get_center())
        elif op=='rotate': animation=Rotate(shapes[i],angle=np.deg2rad(a['degrees']))
        elif op=='highlight': animation=Indicate(shapes[i],color=YELLOW)
        elif op=='state': animation=Transform(labels[i],label(a['label']).next_to(shapes[i],np.array([0,-1,0]),buff=.22))
        elif op=='connect':
            j=a['target']
            if j not in visible: raise ValueError('Connection to hidden object')
            edge=always_redraw(lambda i=i,j=j: Line(shapes[i].get_boundary_point(shapes[j].get_center()-shapes[i].get_center()),shapes[j].get_boundary_point(shapes[i].get_center()-shapes[j].get_center()),color=WHITE,stroke_width=3).set_z_index(-1))
            edges.append((i,j,edge)); animation=FadeIn(edge)
        elif op=='reveal':
            if i in visible: raise ValueError('Duplicate reveal')
            visible.add(i); animation=FadeIn(group)
        elif op=='hide':
            if i not in visible: raise ValueError('Duplicate hide')
            visible.remove(i)
            for e in edges[:]:
                if i in e[:2]: scene.remove(e[2]); edges.remove(e)
            animation=FadeOut(group)
        scene.play(animation,run_time=seconds)
        end=a['start']+seconds
    if plan['duration']-end>1e-6: scene.wait(plan['duration']-end)

class UniversalVisualDemo(Scene):
    def construct(self):
        import json, os
        from pathlib import Path
        render_visual_plan(self,json.loads(Path(os.environ['STEM_VISUAL_PLAN']).read_text(encoding='utf-8')))
