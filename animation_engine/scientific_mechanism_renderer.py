import json, os, math
from pathlib import Path
from manim import *


def load_results():
    return json.loads(Path(os.environ['STEM_MECHANISM_RESULTS']).read_text(encoding='utf-8'))


def heading(scene, title, subtitle):
    t=Text(title,font_size=42,color=BLUE_B)
    t.scale_to_fit_width(min(t.width,config.frame_width*.9)).to_edge(UP,buff=.65)
    s=Text(subtitle,font_size=24,color=GREY_B)
    s.scale_to_fit_width(min(s.width,config.frame_width*.9)).next_to(t,DOWN,buff=.25)
    scene.add(t,s)


def fit_region(obj, width, height, center):
    obj.scale(min(width / max(obj.width, .001), height / max(obj.height, .001)))
    return obj.move_to(center)


def result_for(key):
    payload = load_results()
    if isinstance(payload, dict) and payload.get('status') == 'computed':
        return payload['result']
    return payload[key]



def sampled_readout(factory, tracker, sample_count, updates=50):
    """Update text at bounded intervals without rebuilding every frame."""

    obj = factory()
    last = [-1]

    def update(mob):

        progress = max(
            0.0,
            min(
                1.0,
                tracker.get_value() / max(1, sample_count - 1)
            )
        )

        index = int(progress * updates)

        if index != last[0]:
            mob.become(factory())
            last[0] = index

    obj.add_updater(update)

    return obj


class NarrationTimedScene(Scene):

    def configure_timing(self):
        import os
        import math

        duration = float(
            os.environ.get(
                "STEM_MECHANISM_DURATION", "12"
            )
        )

        if not math.isfinite(duration) or not 5 <= duration <= 60:
            raise ValueError("Invalid narration duration")

        self.target_duration = duration
        self.timing_scale = duration / 12.0

        print(
            "[MECHANISM TIMING]",
            "Target:", duration,
            "Scale:", self.timing_scale,
            flush=True
        )

    def play(self, *args, **kwargs):

        if not hasattr(self, "timing_scale"):
            self.configure_timing()

        kwargs["run_time"] = (
            float(kwargs.get("run_time", 1.0))
            * self.timing_scale
        )

        return super().play(*args, **kwargs)

    def wait(self, duration=1, *args, **kwargs):

        if not hasattr(self, "timing_scale"):
            self.configure_timing()

        return super().play(
            Wait(
                run_time=float(duration)
                * self.timing_scale
            ),
            *args,
            **kwargs
        )


class WeightedGraphDemo(NarrationTimedScene):
    def construct(self):
        self.configure_timing()
        data = result_for('graph')
        names = data['nodes']
        edges = data['edges']
        source = data['source']
        if len(names) > 8 or len(edges) > 16:
            raise ValueError('Graph exceeds readable diagram budget')
        if any(not isinstance(n, str) or len(n)>12 for n in names):
            raise ValueError('Unsupported node label')
        if any(a==b for a,b,_ in edges) or len({frozenset((a,b)) for a,b,_ in edges}) != len(edges):
            raise ValueError('Self loops or parallel/reverse edges need another layout')
        w,h = config.frame_width,config.frame_height
        heading(self,'Shortest Path','Illustrative directed weighted graph')
        radius = min(w*.30,h*.19)
        positions = {n: radius*(math.cos(PI/2-i*TAU/len(names))*RIGHT+math.sin(PI/2-i*TAU/len(names))*UP) for i,n in enumerate(names)}
        size = min(w*.065,radius*math.sin(PI/len(names))*.32)
        circles = {n: Circle(radius=size,color=BLUE_B,fill_opacity=.2).move_to(p) for n,p in positions.items()}
        labels = {n: fit_region(Text(n,font_size=30),size*1.5,size,positions[n]) for n in names}
        arrows = {}
        for a,b,weight in edges:
            arrow = Arrow(positions[a],positions[b],buff=size,stroke_width=3,max_tip_length_to_length_ratio=.14)
            label = Text(format(weight,'g'),font_size=23,color=YELLOW).move_to(arrow.get_center()+UP*size*.4)
            label.add_background_rectangle(color=BLACK,opacity=.95,buff=.04)
            arrows[a,b]=arrow
            self.add(arrow,label)
        self.add(*circles.values(),*labels.values())
        status=Text('Start at '+source,font_size=30).move_to(DOWN*h*.28)
        def table(distances):
            lines=[Text(n+': '+('inf' if distances[n] is None else format(distances[n],'g')),font_size=28) for n in names]
            group=VGroup(*lines).arrange_in_grid(cols=2,buff=.25)
            return fit_region(group,w*.82,h*.13,DOWN*h*.40)
        values=table({n:0 if n==source else None for n in names})
        self.add(status,values)
        self.wait(.5)
        for event in data['timeline']:
            if event['event']=='visit':
                n=event['node']; msg='Visit '+n; anim=circles[n].animate.set_color(GREEN)
            else:
                a,b=event['source'],event['target']; msg='Update '+b+' via '+a; anim=arrows[a,b].animate.set_color(YELLOW)
            target=fit_region(Text(msg,font_size=30),w*.8,h*.05,status.get_center())
            self.play(anim,Transform(status,target),Transform(values,table(event['distances'])),run_time=9/max(1,len(data['timeline'])))
            if event['event']=='relax': arrows[a,b].set_color(WHITE)
        target=fit_region(Text('Final shortest distances',font_size=30,color=GREEN),w*.8,h*.05,status.get_center())
        self.play(Transform(status,target),*[arrows[a,b].animate.set_color(GREEN) for b,a in data['previous'].items()],run_time=.5)
        self.wait(2)


class ReversibleExchangeDemo(NarrationTimedScene):
    def construct(self):
        self.configure_timing()
        data=result_for('exchange')['timeline']
        xmax=data[-1]['time']
        ymax=max(max(row['a'],row['b']) for row in data) or 1
        w,h=config.frame_width,config.frame_height
        heading(self,'Dynamic Equilibrium','Closed first-order A reversible B model')
        axes=Axes(x_range=[0,xmax,xmax/5],y_range=[0,ymax,ymax/5],x_length=w*.72,y_length=h*.30,axis_config={'include_numbers':False,'font_size':22}).move_to(UP*h*.02)

        tick_labels = VGroup()

        for i in range(6):
            value=xmax*i/5

            tick_labels.add(
                Text(format(value,".3g"), font_size=22)
                .next_to(
                    axes.c2p(value, 0),
                    DOWN,
                    buff=.12
                )
            )

            if value != 0:

                tick_labels.add(
                    Text(format(ymax*i/5,".3g"), font_size=22)
                    .next_to(
                        axes.c2p(0, ymax*i/5),
                        LEFT,
                        buff=.12
                    )
                )

        self.add(tick_labels)

        self.add(axes,Text('Time (s)',font_size=26).next_to(axes,DOWN))
        legend=VGroup(Text('A: reactant',font_size=26,color=BLUE_B),Text('B: product',font_size=26,color=GREEN_B)).arrange(RIGHT,buff=.65).next_to(axes,UP,buff=.12)
        self.add(legend)
        tracker=ValueTracker(0)
        def row():
            return data[min(len(data)-1,int(tracker.get_value()))]
        for key,color in [('a',BLUE_B),('b',GREEN_B)]:
            points = [axes.c2p(r['time'], r[key]) for r in data]
            def curve(key=key,color=color,points=points):
                i=min(len(data)-1,int(tracker.get_value()))
                pts=points[:i+1]
                if len(pts)==1: return Dot(pts[0],radius=.07,color=color)
                return VMobject(color=color,stroke_width=5).set_points_as_corners(pts)
            self.add(always_redraw(curve))
        readout=sampled_readout(lambda: VGroup(Text(f"A = {row()['a']:.2f}   B = {row()['b']:.2f}",font_size=32),Text(f"Forward rate: {row()['forward_rate']:.2f}",font_size=28,color=BLUE_B),Text(f"Reverse rate: {row()['reverse_rate']:.2f}",font_size=28,color=GREEN_B)).arrange(DOWN,buff=.25).move_to(DOWN*h*.30), tracker, len(data))
        self.add(readout)
        self.play(tracker.animate.set_value(len(data)-1),run_time=10,rate_func=linear)
        self.add(Text('Final simulated rates',font_size=30,color=YELLOW).move_to(DOWN*h*.44))
        self.wait(2)




class RotatingFieldDemo(NarrationTimedScene):

    def construct(self):

        self.configure_timing()
        data = result_for('field')['timeline']

        w = config.frame_width
        h = config.frame_height

        def fit_width(obj, fraction=.86):
            if obj.width > w*fraction:
                obj.scale_to_fit_width(w*fraction)
            return obj

        title = fit_width(
            Text(
                "Rotating Magnetic Field",
                font_size=46,
                color=BLUE_B
            )
        ).move_to(UP*h*.40)

        subtitle = fit_width(
            Text(
                "Ideal balanced winding | slowed cycle",
                font_size=30
            )
        ).next_to(title, DOWN, buff=h*.025)

        self.add(title, subtitle)

        center = UP*h*.065
        radius = min(w*.35, h*.20)

        ring = Circle(
            radius=radius,
            color=GREY_B,
            stroke_width=4
        ).move_to(center)

        self.add(ring)

        colors = [BLUE_B, GREEN_B, ORANGE]

        for j, color in enumerate(colors):

            phi = j*TAU/3

            v = (
                math.cos(phi)*RIGHT
                + math.sin(phi)*UP
            )

            self.add(
                Line(
                    center-radius*.88*v,
                    center+radius*.88*v,
                    color=color,
                    stroke_opacity=.45
                ),
                Text(
                    'ABC'[j],
                    font_size=36,
                    color=color
                ).move_to(center+radius*1.16*v)
            )

        tracker = ValueTracker(0)

        def row():

            i = min(
                len(data)-2,
                int(tracker.get_value())
            )

            f = tracker.get_value()-i

            a, b = data[i], data[i+1]

            values = {
                k: a[k]+f*(b[k]-a[k])
                for k in [
                    'field_x',
                    'field_y',
                    'angle_degrees'
                ]
            }

            currents = [
                x+f*(y-x)
                for x,y in zip(
                    a['phase_currents'],
                    b['phase_currents']
                )
            ]

            return values, currents

        magnitude = max(
            math.hypot(r['field_x'], r['field_y'])
            for r in data
        )

        def vector():

            r, _ = row()

            endpoint = center + (
                radius*.85/magnitude
            ) * (
                r['field_x']*RIGHT
                + r['field_y']*UP
            )

            return Arrow(
                center,
                endpoint,
                buff=0,
                color=YELLOW,
                stroke_width=8
            )

        self.add(always_redraw(vector))

        field_label = Text(
            "Resultant field",
            font_size=36,
            color=YELLOW
        ).move_to(DOWN*h*.20)

        self.add(field_label)

        def readout():

            values, currents = row()

            group = VGroup(
                *[
                    Text(
                        f"Phase {'ABC'[j]}: {v:+.2f}",
                        font_size=34,
                        color=colors[j]
                    )
                    for j,v in enumerate(currents)
                ],
                Text(
                    f"Angle: {values['angle_degrees']:.0f} deg",
                    font_size=34
                )
            ).arrange(DOWN, buff=h*.018)

            fit_width(group)

            if group.height > h*.23:
                group.scale_to_fit_height(h*.23)

            return group.move_to(DOWN*h*.35)

        self.add(sampled_readout(readout, tracker, len(data)))

        self.play(
            tracker.animate.set_value(len(data)-1),
            run_time=10,
            rate_func=linear
        )

        self.wait(2)
