"""Grounded supporting visuals; never changes scientific action routes."""
import re


def select_visual(scene, package):
    if (scene.get("scientific_route") or {}).get("scientific_animation"):
        return None
    grounding = package.get("scientific_grounding") or {}
    if not grounding.get("supported"):
        return None
    role = scene.get("role")
    kinds = {"introduction": "concept", "core_components": "inventory",
             "model_explanation": "relationship", "worked_example": "example",
             "summary": "recap"}
    if role not in kinds:
        return None
    lines = scene.get("display_content") or []
    lines = list(dict.fromkeys(x.strip() for x in lines if isinstance(x, str) and x.strip()))
    if not lines:
        return None
    return {"kind": kinds[role], "lines": lines, "title": scene.get("scene_title") or role.replace("_", " ").title()}


def format_equation(text):
    # Display-only substitutions; no evaluation or inferred mathematics.
    # BATCH7D12B: conservative display-only notation conversion.
    text = re.sub(r"\bpi\b", "π", text)
    text = re.sub(r"\bsqrt\s*\(([^()]+)\)", r"√(\1)", text)
    text = re.sub(r"(?<=\d)\s*\*\s*(?=π)", "", text)
    text = text.replace("*", " × ") if "**" not in text else text
    text = re.sub(r"^T\s*=\s*2π\s*×\s*√\(L/g\)$", "T ≈ 2π√(L/g)", text)
    return re.sub(r"\^([23])(?!\d)", lambda m: {"2":"²", "3":"³"}[m[1]], text)


def render_grounded_support(scene):
    plan = select_visual(scene.scene_data, scene.package)
    if not plan or scene.target_duration < 3:
        return False
    from manim import VGroup, Circle, Text, RoundedRectangle, FadeIn, Indicate, DOWN, RIGHT, BLUE_B, TEAL, YELLOW, WHITE, config
    from stem_engine.visual_quality_engine import plan_display_cards
    from .computed_examples import render_calculation
    if render_calculation(scene, plan):
        return True
    if render_connected_support(scene, plan):
        return True
    if plan["kind"] in {"inventory", "relationship", "example"}:
        return render_structured_support(scene, plan)
    scene.create_header(plan["title"])
    remaining = scene.target_duration - scene.renderer.time
    pacing = plan_display_cards(plan["lines"], remaining, role=scene.scene_data.get("role", ""))
    lines = pacing["selected_lines"] or plan["lines"][:1]
    rows = VGroup()
    for i, line in enumerate(lines):
        label = scene.make_text(format_equation(line) if plan["kind"] == "relationship" else line, font_size=27, max_width=3.05, wrap_width=26)
        marker = Circle(radius=.15, color=TEAL if plan["kind"] == "recap" else BLUE_B, fill_opacity=.6)
        row = VGroup(marker, label).arrange(RIGHT, buff=.18)
        rows.add(row)
    rows.arrange(DOWN, buff=.42, aligned_edge=__import__("manim").LEFT)
    scene.fit_content_to_safe_area(rows)
    fps = config.frame_rate
    frames = max(0, int((scene.target_duration - scene.renderer.time)*fps + 1e-6)-1)
    if frames < len(rows)*4:
        scene.add(rows)
        return True
    for i, row in enumerate(rows):
        slot = frames // len(rows) + (i < frames % len(rows))
        reveal = max(1, min(int(.45*fps), slot//4))
        emphasis = max(1, min(int(.45*fps), slot//4))
        scene.play(FadeIn(row, shift=RIGHT*.12), run_time=reveal/fps)
        scene.play(Indicate(row[0], color=YELLOW, scale_factor=1.15), run_time=emphasis/fps)
        if slot-reveal-emphasis > 0:
            scene.wait((slot-reveal-emphasis)/fps)
    return True


def render_structured_support(scene, plan):
    """Independent component tiles or sequential grounded equation/result panels."""
    from manim import (VGroup, RoundedRectangle, Text, FadeIn, Create,
                       Indicate, DOWN, UP, BLUE_B, TEAL, YELLOW, WHITE, config)
    from stem_engine.visual_quality_engine import plan_display_cards
    scene.create_header(plan["title"])
    remaining = scene.target_duration - scene.renderer.time
    lines = plan_display_cards(plan["lines"], remaining, role=scene.scene_data.get("role", ""))["selected_lines"]
    lines = lines or plan["lines"][:1]
    tiles = VGroup()
    for i, line in enumerate(lines):
        color = BLUE_B if plan["kind"] == "inventory" else YELLOW if plan["kind"] == "relationship" else TEAL
        label = scene.make_text(format_equation(line), font_size=29, max_width=3.2, wrap_width=30)
        frame = RoundedRectangle(width=3.65, height=max(.85, label.height+.48), corner_radius=.14,
                                 stroke_color=color, fill_color="#1e293b", fill_opacity=1)
        label.move_to(frame)
        tiles.add(VGroup(frame, label))
    if plan["kind"] == "inventory" and len(tiles) >= 3:
        tiles.arrange_in_grid(cols=2, buff=.25)
    else:
        tiles.arrange(DOWN, buff=.28)
    scene.fit_content_to_safe_area(tiles)
    fps = config.frame_rate
    frames = max(0, int((scene.target_duration-scene.renderer.time)*fps+1e-6)-1)
    if frames < 8*len(tiles):
        scene.add(tiles)
        return True
    for i, tile in enumerate(tiles):
        slot = frames//len(tiles) + (i < frames%len(tiles))
        reveal = min(int(.5*fps), slot//4)
        pulse = min(int(.5*fps), slot//4)
        scene.play(Create(tile[0]), FadeIn(tile[1], shift=UP*.08), run_time=reveal/fps)
        scene.play(Indicate(tile[1], color=YELLOW, scale_factor=1.02), run_time=pulse/fps)
        if slot > reveal+pulse:
            scene.wait((slot-reveal-pulse)/fps)
    return True



def render_connected_support(scene, plan):
    if plan["kind"] != "inventory" or scene.target_duration < 7:
        return False
    grounding = scene.package.get("scientific_grounding") or {}
    model = grounding.get("model")
    if model == "pendulum":
        return render_pendulum_components(scene, plan)
    if model != "neural_network":
        return False
    from manim import VGroup, Circle, Line, FadeIn, Create, DOWN, UP, RIGHT, BLUE_B, TEAL, YELLOW, config
    scene.create_header(plan["title"])
    layers = []
    labels = VGroup()
    for x, count, name, color in zip((-1.3, 0, 1.3), (2,3,1), ("Input", "Hidden", "Output"), (BLUE_B,TEAL,YELLOW)):
        nodes = VGroup(*[Circle(radius=.17, color=color, fill_opacity=.65) for _ in range(count)])
        nodes.arrange(DOWN,buff=.48).move_to(RIGHT*x)
        layers.append(nodes)
        labels.add(scene.make_text(name,font_size=22,max_width=1.1,wrap_width=12).move_to(RIGHT*x+UP*1.45))
    edges=VGroup(*[Line(a.get_center(),b.get_center(),stroke_width=2,stroke_opacity=.6) for left,right in zip(layers,layers[1:]) for a in left for b in right])
    nodes=VGroup(*layers)
    note=scene.make_text("Weights connect layers; biases shift weighted sums.",font_size=24,max_width=3.4,wrap_width=30).move_to(DOWN*1.65)
    diagram=VGroup(edges,nodes,labels,note)
    scene.fit_content_to_safe_area(diagram)
    fps=config.frame_rate
    frames=max(0,int((scene.target_duration-scene.renderer.time)*fps)-1)
    if frames<12:
        scene.add(diagram)
        return True
    slot=min(int(fps*.7),frames//4)
    scene.play(Create(edges),run_time=slot/fps)
    scene.play(FadeIn(nodes),FadeIn(labels),run_time=slot/fps)
    scene.play(FadeIn(note),run_time=slot/fps)
    scene.wait((frames-3*slot)/fps)
    return True


# BATCH7D12D: supporting diagram only; scientific action renderer untouched.
def render_pendulum_components(scene, plan):
    from manim import VGroup, Circle, Line, Arrow, FadeIn, Create, DOWN, UP, RIGHT, LEFT, BLUE_B, TEAL, YELLOW, config
    scene.create_header(plan["title"])
    pivot = Circle(radius=.09, color=YELLOW, fill_opacity=1).move_to(UP*1.35)
    support = Line(LEFT*.65+UP*1.45, RIGHT*.65+UP*1.45, color=YELLOW)
    bob = Circle(radius=.23, color=TEAL, fill_opacity=.8).move_to(RIGHT*.65+DOWN*.75)
    string = Line(pivot.get_center(), bob.get_center(), color=BLUE_B, stroke_width=4)
    gravity = Arrow(bob.get_bottom()+DOWN*.08, bob.get_bottom()+DOWN*.85, buff=0, color=YELLOW)
    labels = VGroup(
        scene.make_text("Fixed pivot",font_size=22,max_width=1.4,wrap_width=14).next_to(pivot,LEFT,buff=.18),
        scene.make_text("String",font_size=22,max_width=1.2,wrap_width=12).next_to(string,RIGHT,buff=.12),
        scene.make_text("Bob",font_size=22,max_width=1.0,wrap_width=10).next_to(bob,LEFT,buff=.15),
        scene.make_text("Gravity",font_size=22,max_width=1.2,wrap_width=12).next_to(gravity,LEFT,buff=.12))
    diagram=VGroup(support,pivot,string,bob,gravity,labels)
    scene.fit_content_to_safe_area(diagram)
    fps=config.frame_rate
    frames=max(0,int((scene.target_duration-scene.renderer.time)*fps)-1)
    if frames<12:
        scene.add(diagram)
        return True
    slot=min(int(.65*fps),frames//5)
    scene.play(Create(support),FadeIn(pivot),FadeIn(labels[0]),run_time=slot/fps)
    scene.play(Create(string),FadeIn(labels[1]),run_time=slot/fps)
    scene.play(FadeIn(bob),FadeIn(labels[2]),run_time=slot/fps)
    scene.play(Create(gravity),FadeIn(labels[3]),run_time=slot/fps)
    scene.wait((frames-4*slot)/fps)
    return True
