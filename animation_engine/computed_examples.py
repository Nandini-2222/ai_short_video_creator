"""Deterministic worked calculations from registered demonstration parameters."""
import math

def calculation(model):
    # BATCH7D12D: registered ideal pendulum example
    if model == "pendulum":
        length, gravity = 2.0, 9.81
        omega = math.sqrt(gravity / length)
        return ["L = 2 m; g = 9.81 m/s²", "T ≈ 2π√(2/9.81)", f"ω ≈ {omega:.2f} rad/s", f"Period ≈ {2*math.pi/omega:.2f} s"]
    if model == "kmeans":
        groups = [[(0,0),(0,1),(1,0),(1,1)], [(8,8),(8,9),(9,8),(9,9)]]
        centers = [tuple(sum(p[j] for p in group)/len(group) for j in (0,1)) for group in groups]
        return ["Cluster 1: four points", "Mean x = mean y = (0+0+1+1)/4", f"Centroid 1 = {centers[0]}", f"Centroid 2 = {centers[1]}"]
    if model == "free_fall":
        h,g=10,9.81
        t=math.sqrt(2*h/g)
        return ["h = 10 m; g = 9.81 m/s²", "t = √(2 × 10 / 9.81)", f"Impact time = {t:.2f} s", f"Impact speed = {g*t:.2f} m/s"]
    if model == "gradient_descent":
        x,y,r=1.4,1.1,.15
        loss=x*x+y*y
        a,b=x-r*2*x,y-r*2*y
        return [f"Initial loss = {loss:.2f}", "Update factor = 1 − 2 × 0.15 = 0.7", f"First update: ({a:.2f}, {b:.2f})", f"Loss after 12 updates = {loss*(1-2*r)**24:.6f}"]
    if model == "electrical_circuit":
        return ["Voltage = 6 V", "Resistance = 3 Ω", "I = V / R = 6 / 3", f"Closed-switch current = {6/3:g} A"]
    if model == "gear_transmission":
        return ["Driver: 12 teeth, 60 RPM", "Driven: 24 teeth", "Driven RPM = 60 × 12 / 24", f"Driven speed = {60*12/24:g} RPM"]
    return None

def render_calculation(scene, plan):
    if plan["kind"] != "example":
        return False
    grounding=scene.package.get("scientific_grounding") or {}
    lines=calculation(grounding.get("model"))
    if grounding.get("model") == "kmeans" and scene.package.get("level") == "advanced":
        groups = [[(0,0),(0,1),(1,0),(1,1)], [(8,8),(8,9),(9,8),(9,9)]]
        initial = [(0,0),(8,8)]
        means = [tuple(sum(p[j] for p in group)/len(group) for j in (0,1)) for group in groups]
        def cost(centers):
            return sum(sum((p[j]-c[j])**2 for j in (0,1)) for group,c in zip(groups,centers) for p in group)
        lines = [f"Initial squared error = {cost(initial):g}", f"Centroid 1 = {means[0]}", f"Centroid 2 = {means[1]}", f"Updated squared error = {cost(means):g}"]
    if not lines or scene.target_duration < 9:
        return False
    # Only use calculations for the registered example, not arbitrary user values.
    profile=grounding.get("profile") or {}
    if not profile.get("example"):
        return False
    from manim import VGroup, DOWN, FadeIn, config
    scene.create_header(plan["title"])
    rows=VGroup(*[scene.make_text(line,font_size=28,max_width=3.5,wrap_width=30) for line in lines])
    rows.arrange(DOWN,buff=.42)
    scene.fit_content_to_safe_area(rows)
    fps=config.frame_rate
    frames=max(0,int((scene.target_duration-scene.renderer.time)*fps)-1)
    if frames < 8*len(rows):
        scene.add(rows)
        return True
    for i,row in enumerate(rows):
        slot=frames//len(rows)+(i<frames%len(rows))
        reveal=min(int(.45*fps),slot//3)
        scene.play(FadeIn(row),run_time=reveal/fps)
        scene.wait((slot-reveal)/fps)
    return True
