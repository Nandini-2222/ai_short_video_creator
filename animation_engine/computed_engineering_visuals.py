"""Computed CNN mechanism animation for the existing educational renderer."""
from stem_engine.engineering_profiles import lookup
from stem_engine.matrix_computation import sliding_window


def supports(package, scene):
    entry = lookup(package['topic'])
    return bool(entry and entry['profile']['title'] == 'Convolutional Neural Networks'
                and package.get('level', 'beginner') in ('beginner', 'intermediate')
                and scene.get('role') == 'mechanism')


def demonstration():
    return sliding_window([[1,2,3],[3,4,5],[5,6,7]], [[1,1],[1,1]])


def render_computed_engineering(scene):
    if not supports(scene.package, scene.scene_data) or scene.target_duration < 6:
        return False
    from manim import (VGroup, Square, Text, SurroundingRectangle, FadeIn,
                       Transform, DOWN, RIGHT, BLUE_B, YELLOW, TEAL, WHITE, config)
    data = demonstration()
    def grid(values):
        rows = VGroup()
        for row in values:
            cells = VGroup()
            for value in row:
                square = Square(side_length=.58, color=BLUE_B)
                label = Text(str(value), font_size=23, color=WHITE).move_to(square)
                cells.add(VGroup(square, label))
            rows.add(cells.arrange(RIGHT, buff=.035))
        return rows.arrange(DOWN, buff=.035)
    def caption(s):
        return Text(s, font_size=23)
    inp = grid(data['input'])
    kernel = grid(data['kernel'])
    out = grid([['?']*2 for _ in range(2)])
    equation = caption('Multiply and sum')
    group = VGroup(caption('Input grid'), inp, caption('Filter: stride 1, no padding'), kernel,
                   caption('Feature map'), out, equation).arrange(DOWN, buff=.17)
    scene.create_header('Sliding CNN filter')
    scene.fit_content_to_safe_area(group)
    scene.play(FadeIn(group), run_time=.4)
    fps = config.frame_rate
    frames = int((scene.target_duration-scene.renderer.time)*fps)-2
    slot = frames//len(data['steps'])
    marker = None
    for step in data['steps']:
        r,c = step['input_position']; i,j = step['output_position']
        region = VGroup(*[inp[a][b] for a in range(r,r+2) for b in range(c,c+2)])
        box = SurroundingRectangle(region, color=YELLOW, buff=.035)
        cell = out[i][j]
        value = Text(str(int(step['result'])), font_size=23, color=TEAL).scale_to_fit_height(cell[1].height).move_to(cell)
        terms = [str(int(v)) for row in step['products'] for v in row]
        eq = caption(' + '.join(terms)+' = '+str(int(step['result'])))
        if eq.width > group.width: eq.scale_to_fit_width(group.width)
        eq.move_to(equation)
        motion = max(1, min(12, slot//4))
        scene.play(FadeIn(box) if marker is None else Transform(marker,box), run_time=motion/fps)
        if marker is None: marker=box
        scene.play(Transform(cell[1],value), Transform(equation,eq), run_time=motion/fps)
        scene.wait((slot-2*motion)/fps)
    return True


# Phase 8D.2: preserve the existing CNN renderer.
_cnn_supports = supports
_cnn_render = render_computed_engineering
NEURAL_TITLES = ('Forward Propagation', 'Backpropagation', 'Recurrent Neural Networks', 'Transformer Architecture')

def neural_title(package, scene):
    entry = lookup(package['topic'])
    title = entry['profile']['title'] if entry else None
    if title in NEURAL_TITLES and package.get('level','beginner') in ('beginner','intermediate') and scene.get('role') == 'mechanism':
        return title
    return None

def supports(package, scene):
    return bool(_cnn_supports(package, scene) or neural_title(package, scene))

def neural_steps(title):
    from stem_engine.neural_computation import forward, backward, recurrent, attention
    def fmt(values):
        return ', '.join(f'{v:.3f}' for v in values)
    x=[[1.,2.]]; w=[[[.2,.3],[.4,.5]],[[.6],[.7]]]; b=[[.1,.2],[.3]]; a=['tanh','sigmoid']
    if title == 'Forward Propagation':
        d=forward(x,w,b,a)
        return [('Input',fmt(x[0])),('Hidden: tanh',fmt(d['layers'][0]['output'][0])),('Output: sigmoid',fmt(d['output'][0]))]
    if title == 'Backpropagation':
        d=backward(x,w,b,a,[[.4]])
        return [('MSE loss',f"{d['loss']:.4f}"),('Output layer delta',fmt(d['gradients'][1]['delta'][0])),('Hidden layer delta',fmt(d['gradients'][0]['delta'][0]))]
    if title == 'Recurrent Neural Networks':
        d=recurrent([[1],[0],[1]],[[1]],[[.5]],[0],[0])
        return [(f"Time {i+1}: input {s['input'][0]:g}", 'h = '+fmt(s['hidden'])) for i,s in enumerate(d['steps'])]
    if title == 'Transformer Architecture':
        d=attention([[1,0]],[[1,0],[0,1]],[[2],[4]])
        return [('Scaled QK scores',fmt(d['scores'][0])),('Softmax weights',fmt(d['probabilities'][0])),('Weighted values',fmt(d['output'][0]))]
    raise ValueError(title)

def render_computed_engineering(scene):
    title=neural_title(scene.package,scene.scene_data)
    if not title:
        return _cnn_render(scene) if _cnn_supports(scene.package,scene.scene_data) else False
    if scene.target_duration < 6: return False
    from manim import VGroup, Text, RoundedRectangle, Arrow, Dot, FadeIn, MoveAlongPath, Line, DOWN, UP, BLUE_B, TEAL, YELLOW, config
    steps=neural_steps(title)
    cards=VGroup()
    for label,value in steps:
        rect=RoundedRectangle(width=3.4,height=1.05,corner_radius=.12,color=BLUE_B)
        heading=Text(label,font_size=25)
        number=Text(value,font_size=28,color=TEAL)
        content=VGroup(heading,number).arrange(DOWN,buff=.1)
        if content.width>3.1: content.scale_to_fit_width(3.1)
        content.move_to(rect)
        cards.add(VGroup(rect,heading,number))
    cards.arrange(DOWN,buff=.65)
    arrows=VGroup(*[Arrow(cards[i].get_bottom(),cards[i+1].get_top(),buff=.08,color=BLUE_B) for i in range(len(cards)-1)])
    group=VGroup(cards,arrows)
    scene.create_header('Scaled dot-product attention' if title=='Transformer Architecture' else title)
    scene.fit_content_to_safe_area(group)
    fps=config.frame_rate
    frames=int((scene.target_duration-scene.renderer.time)*fps)-3
    slot=(frames-int(.4*fps))//len(cards)
    if slot<4: return False
    scene.play(FadeIn(VGroup(*[VGroup(c[0],c[1]) for c in cards],arrows)),run_time=.4)
    motion=max(1,min(int(.5*fps),slot//3))
    for i,card in enumerate(cards):
        if i:
            path=Line(cards[i-1].get_bottom(),card.get_top())
            dot=Dot(path.get_start(),color=YELLOW,radius=.08)
            scene.add(dot)
            scene.play(MoveAlongPath(dot,path),run_time=motion/fps)
            scene.remove(dot)
        scene.play(FadeIn(card[2]),run_time=motion/fps)
        scene.wait((slot-motion*(2 if i else 1))/fps)
    return True

# Phase 8D.3: graphical computational mechanisms.
_previous_supports = supports
_previous_render = render_computed_engineering
GRAPH_TITLES = ('Logistic Regression','K Nearest Neighbors','Support Vector Machine','Decision Tree','Binary Search','Series and Parallel Circuits')

def graph_title(package, scene):
    entry = lookup(package['topic'])
    title = entry['profile']['title'] if entry else None
    return title if title in GRAPH_TITLES and package.get('level','beginner') in ('beginner','intermediate') and scene.get('role')=='mechanism' else None

def supports(package, scene):
    return bool(graph_title(package,scene) or _previous_supports(package,scene))

def graph_data(title):
    from stem_engine.engineering_computation import logistic, knn, svm, best_split, search, circuit
    if title == GRAPH_TITLES[0]: return [logistic([x],[1]) for x in (-3,0,3)]
    if title == GRAPH_TITLES[1]: return knn([[-2,1],[-1,0],[-1,-1],[2,1],[2,-1]],[0,0,0,1,1],[0,0],3)
    if title == GRAPH_TITLES[2]: return svm([2,1],[1,0])
    if title == GRAPH_TITLES[3]: return best_split([1,2,3,4],[0,0,1,1])
    if title == GRAPH_TITLES[4]: return search([1,3,5,7,9,11,13],11,True)
    if title == GRAPH_TITLES[5]: return [circuit([3,3],6,m) for m in ('series','parallel')]
    raise ValueError(title)

def render_computed_engineering(scene):
    title=graph_title(scene.package,scene.scene_data)
    if not title: return _previous_render(scene)
    if scene.target_duration<6: return False
    from manim import (VGroup, Text, Axes, Dot, Line, DashedLine, Square, Rectangle, Arrow, FadeIn, FadeOut, Create, MoveAlongPath, SurroundingRectangle, DOWN, UP, RIGHT, LEFT, BLUE_B, TEAL, YELLOW, RED, WHITE, config)
    import numpy as np
    d=graph_data(title); stages=[]
    def txt(s): return Text(s,font_size=25)
    def stage(label,body,detail):
        g=VGroup(txt(label),body,txt(detail)).arrange(DOWN,buff=.28)
        stages.append(g)
    if title==GRAPH_TITLES[0]:
        for x,r in zip((-3,0,3),d):
            ax=Axes(x_range=[-4,4,2],y_range=[0,1.1,.5],x_length=3.8,y_length=2.6,tips=False)
            curve=ax.plot(lambda z:1/(1+np.exp(-z)),x_range=[-4,4],color=TEAL)
            threshold=DashedLine(ax.c2p(-4,.5),ax.c2p(4,.5),color=YELLOW)
            dot=Dot(ax.c2p(x,r['probability']),color=YELLOW)
            stage('Sigmoid and threshold 0.5',VGroup(ax,curve,threshold,dot),f"z={x}; p={r['probability']:.3f}; class={r['prediction']}")
    elif title==GRAPH_TITLES[1]:
        pts=[[-2,1],[-1,0],[-1,-1],[2,1],[2,-1]]
        for n in range(1,4):
            ax=Axes(x_range=[-3,3,1],y_range=[-2,2,1],x_length=4,y_length=3,tips=False)
            dots=VGroup(*[Dot(ax.c2p(*p),color=BLUE_B if i<3 else RED) for i,p in enumerate(pts)])
            links=VGroup(*[Line(ax.c2p(0,0),ax.c2p(*pts[i]),color=YELLOW) for i in d['neighbors'][:n]])
            i=d['neighbors'][n-1]
            stage(f'Nearest neighbors: {n} of 3',VGroup(ax,links,dots,Dot(ax.c2p(0,0),color=YELLOW)),f"Distance {d['distances'][i]:.2f}" if n<3 else f"Vote: class {d['prediction']}")
    elif title==GRAPH_TITLES[2]:
        for n in range(3):
            ax=Axes(x_range=[-3,3,1],y_range=[-2,2,1],x_length=4,y_length=3,tips=False)
            body=VGroup(ax,Line(ax.c2p(0,-2),ax.c2p(0,2),color=WHITE))
            if n>=1: body.add(*[DashedLine(ax.c2p(x,-2),ax.c2p(x,2),color=YELLOW) for x in (-1,1)])
            if n>=2: body.add(Dot(ax.c2p(2,1),color=TEAL),Line(ax.c2p(0,1),ax.c2p(2,1),color=TEAL))
            stage('Illustrative fixed SVM boundary',body,['Boundary: x = 0',f"Margin width = {d['canonical_margin_width']:g}",f"Signed distance = {d['signed_distance']:g}"][n])
    elif title==GRAPH_TITLES[3]:
        for s in d['steps']:
            top=txt(f"x <= {s['threshold']:g}")
            children=VGroup(txt('Left: '+','.join(str(i+1) for i in s['left'])),txt('Right: '+','.join(str(i+1) for i in s['right']))).arrange(RIGHT,buff=.45)
            children.next_to(top,DOWN,buff=.8)
            body=VGroup(top,children,*[Arrow(top.get_bottom(),c.get_top(),buff=.1) for c in children])
            stage('Candidate split' if s!=d['best'] else 'Best split',body,f"Gini gain = {s['gain']:.3f}")
    elif title==GRAPH_TITLES[4]:
        for s in d['steps']:
            cells=VGroup(*[VGroup(Square(side_length=.48,color=YELLOW if i==s['index'] else BLUE_B if s['low']<=i<=s['high'] else WHITE,stroke_opacity=1 if s['low']<=i<=s['high'] else .25),txt(str(v))) for i,v in enumerate([1,3,5,7,9,11,13])])
            for c in cells: c[1].move_to(c[0])
            cells.arrange(RIGHT,buff=.035)
            stage('Find 11',cells,f"Midpoint: {s['value']}" if s['value']!=11 else f"Found at index {d['index']}")
    else:
        for mode,r in zip(('Series','Parallel'),d):
            def wire(a,b): return Line(np.array([*a,0]),np.array([*b,0]),color=BLUE_B)
            def resistor(x,y):
                box=Rectangle(width=.8,height=.38,color=YELLOW).move_to([x,y,0]); return VGroup(box,txt('3 ohm').scale(.65).move_to(box))
            if mode=='Series':
                body=VGroup(wire((-1.8,1),(-.9,1)),resistor(-.5,1),wire((-.1,1),(.1,1)),resistor(.5,1),wire((.9,1),(1.8,1)),wire((1.8,1),(1.8,-1)),wire((1.8,-1),(.5,-1)),wire((-.5,-1),(-1.8,-1)),wire((-1.8,-1),(-1.8,1)))
            else:
                body=VGroup(*[wire((-1.8,y),(-.4,y)) for y in (1,0)],*[resistor(0,y) for y in (1,0)],*[wire((.4,y),(1.8,y)) for y in (1,0)],wire((-1.8,1),(-1.8,-1)),wire((1.8,1),(1.8,-1)),wire((-1.8,-1),(-.5,-1)),wire((.5,-1),(1.8,-1)))
            body.add(txt('6 V source').scale(.65).move_to([0,-1,0]))
            stage(mode+' circuit',body,f"R={r['equivalent_resistance']:g} ohm; total I={r['total_current']:g} A")
    scene.create_header(title)
    for g in stages: scene.fit_content_to_safe_area(g)
    fps=config.frame_rate; slot=(int((scene.target_duration-scene.renderer.time)*fps)-3)//len(stages)
    motion=max(1,min(int(.35*fps),slot//4))
    for i,g in enumerate(stages):
        if i: scene.play(FadeOut(stages[i-1]),run_time=motion/fps)
        scene.play(FadeIn(g),run_time=motion/fps)
        scene.wait((slot-motion*(2 if i else 1))/fps)
    return True

# Phase 8E.1C
_e1_supports=supports
_e1_render=render_computed_engineering
E1_TITLES=('Principal Component Analysis','Activation Functions','Pooling','Long Short Term Memory','Confusion Matrix','Bubble Sort','Stack','Queue','Breadth First Search','Depth First Search','Logic Gates')
def e1_title(package,scene):
    entry=lookup(package['topic']); title=entry['profile']['title'] if entry else None
    return title if title in E1_TITLES and package.get('level','beginner') in ('beginner','intermediate') and scene.get('role')=='mechanism' else None

def supports(package,scene):
    return bool(e1_title(package,scene) or _e1_supports(package,scene))

def e1_data(title):
    from stem_engine.advanced_computation import pca,lstm,structure_trace,traverse,truth_table
    from stem_engine.engineering_computation import metrics,sort_trace
    from stem_engine.matrix_computation import pool
    from stem_engine.neural_computation import activate
    import numpy as np
    i=E1_TITLES.index(title)
    if i==0: return pca([[1,1],[2,3],[3,2],[4,4]])
    if i==1: return {k:np.asarray(activate(np.array([-2.,0.,2.]),k)).tolist() for k in ('sigmoid','relu','tanh')}
    if i==2: return [pool([[1,2],[3,4]],mode=m) for m in ('max','average')]
    if i==3: return lstm([[1],[0],[1]],{k:[[.5],[.5]] for k in ('forget','input','candidate','output')},{k:[0] for k in ('forget','input','candidate','output')},[0],[0])
    if i==4: return metrics([1,1,0,0],[1,0,1,0])
    if i==5: return sort_trace([3,1,2])
    if i in (6,7):
        a,b=('push','pop') if i==6 else ('enqueue','dequeue')
        return structure_trace([(a,10),(a,20),(a,30),(b,)],'stack' if i==6 else 'queue')
    if i in (8,9): return traverse({'A':['B','C'],'B':['D'],'C':[],'D':[]},'A','bfs' if i==8 else 'dfs')
    return {k:truth_table(k) for k in ('AND','OR','XOR')}

def render_computed_engineering(scene):
    title=e1_title(scene.package,scene.scene_data)
    if not title: return _e1_render(scene)
    if scene.target_duration<6: return False
    from manim import VGroup,Text,Square,Rectangle,Dot,Line,Arrow,Axes,FadeIn,FadeOut,DOWN,UP,RIGHT,LEFT,BLUE_B,TEAL,YELLOW,WHITE,config
    import numpy as np
    d=e1_data(title); i=E1_TITLES.index(title); stages=[]
    def txt(s): return Text(str(s),font_size=24)
    def stage(label,body,detail):
        stages.append(VGroup(txt(label),body,txt(detail)).arrange(DOWN,buff=.25))
    def cells(values,vertical=False):
        g=VGroup(*[VGroup(Square(side_length=.65,color=BLUE_B),txt(v)) for v in values])
        return g.arrange(UP if vertical else RIGHT,buff=.08) if len(g) else VGroup(txt('Empty'))
    if i==0:
        ax=Axes(x_range=[-2,2,1],y_range=[-2,2,1],x_length=3.6,y_length=3.6,tips=False)
        v=np.array(d['basis'])[:,0]; pts=np.array(d['centered']); projections=np.array(d['projected'])[:,0,None]*v
        dots=VGroup(*[Dot(ax.c2p(*p),color=BLUE_B) for p in pts]); axis=Line(ax.c2p(*(-2*v)),ax.c2p(*(2*v)),color=YELLOW)
        stage('Centered observations',VGroup(ax.copy(),dots.copy()),'Mean removed from each feature')
        stage('First principal axis',VGroup(ax.copy(),dots.copy(),axis.copy()),f"Variance ratio: {d['explained_ratio'][0]:.2f}")
        stage('Orthogonal projections',VGroup(ax,dots,axis,*[Line(ax.c2p(*p),ax.c2p(*q),color=TEAL) for p,q in zip(pts,projections) if np.linalg.norm(p-q)>1e-8],*[Dot(ax.c2p(*q),color=TEAL) for q in projections]),'One coordinate per observation')
    elif i==1:
        funcs={'sigmoid':lambda x:1/(1+np.exp(-x)),'relu':lambda x:max(0,x),'tanh':np.tanh}
        for k,values in d.items():
            ax=Axes(x_range=[-3,3,1],y_range=[-1,3,1],x_length=3.7,y_length=3,tips=False)
            stage(k,VGroup(ax,ax.plot(funcs[k],x_range=[-3,3],color=TEAL),*[Dot(ax.c2p(x,y),color=YELLOW) for x,y in zip((-2,0,2),values)]), 'Outputs: '+', '.join(f'{x:.2f}' for x in values))
    elif i==2:
        for mode,r in zip(('Max','Average'),d):
            grid=VGroup(cells([1,2]),cells([3,4])).arrange(DOWN,buff=.08)
            stage(mode+' pooling',VGroup(grid,Arrow(UP*.3,DOWN*.3),cells([r['output'][0][0]])).arrange(DOWN), '2 x 2 window becomes one value')
    elif i==3:
        for j,s in enumerate(d['steps'],1):
            g=VGroup(*[VGroup(txt(k),Rectangle(width=max(.05,abs(v[0])*2),height=.22,color=TEAL,fill_opacity=.7)).arrange(RIGHT) for k,v in s['gates'].items()]).arrange(DOWN,aligned_edge=RIGHT)
            stage(f'Time step {j}',g,f"Cell {s['cell'][0]:.3f} | Hidden {s['hidden'][0]:.3f}")
    elif i==4:
        for k in ('accuracy','precision','recall','f1'):
            grid=VGroup(cells(['TP '+str(d['tp']),'FN '+str(d['fn'])]),cells(['FP '+str(d['fp']),'TN '+str(d['tn'])])).arrange(DOWN)
            grid.scale(.8); stage('Actual rows / predicted columns',grid,f'{k}: {d[k]:.2f}')
    elif i==5:
        stage('Initial array',cells([3,1,2]),'Compare adjacent values')
        for s in d['steps']: stage('Swap adjacent elements',cells(s['values']),f"Indices {s['indices']}")
    elif i in (6,7):
        for s in d['steps']: stage(' '.join(map(str,s['operation'])),cells(s['after'],i==6),'Removed: '+str(s['removed']) if s['removed'] is not None else 'Insert element')
    elif i in (8,9):
        positions={'A':UP*1.3,'B':LEFT+UP*.1,'C':RIGHT+UP*.1,'D':LEFT+DOWN*1.1}
        for s in d['steps']:
            body=VGroup(*[Line(positions[a],positions[b]) for a,b in [('A','B'),('A','C'),('B','D')]])
            for k,pos in positions.items(): body.add(Dot(pos,radius=.22,color=TEAL if k in s['visited'] else BLUE_B),txt(k).move_to(pos))
            stage('Visit '+s['vertex'],body,'Order: '+ ' '.join(s['visited']))
    else:
        for k,rows in d.items():
            body=VGroup(*[VGroup(txt(' '.join(map(str,r['inputs']))),Arrow(LEFT*.3,RIGHT*.3),txt(r['output'])).arrange(RIGHT) for r in rows]).arrange(DOWN)
            stage(k+' truth table',body,'Inputs to output')
    scene.create_header(title)
    for g in stages: scene.fit_content_to_safe_area(g)
    fps=config.frame_rate; slot=(int((scene.target_duration-scene.renderer.time)*fps)-3)//len(stages); motion=max(1,min(int(.25*fps),slot//4))
    for j,g in enumerate(stages):
        if j: scene.play(FadeOut(stages[j-1]),run_time=motion/fps)
        scene.play(FadeIn(g),run_time=motion/fps)
        scene.wait((slot-motion*(2 if j else 1))/fps)
    return True

# PHASE8E2
_e2_supports=supports
_e2_render=render_computed_engineering
E2_TITLES=('Capacitor Charging','Capacitor Discharging','Torque','Levers','Pulleys','Mechanical Power')
def e2_title(package,scene):
    entry=lookup(package['topic']); title=entry['profile']['title'] if entry else None
    return title if title in E2_TITLES and package.get('level','beginner') in ('beginner','intermediate') and scene.get('role')=='mechanism' else None

def supports(package,scene):
    return bool(e2_title(package,scene) or _e2_supports(package,scene))

def render_computed_engineering(scene):
    title=e2_title(scene.package,scene.scene_data)
    if not title: return _e2_render(scene)
    if scene.target_duration<6: return False
    from manim import VGroup,Text,Axes,Dot,Line,Arrow,Rectangle,Triangle,Circle,FadeIn,Create,MoveAlongPath,DOWN,UP,RIGHT,LEFT,BLUE_B,YELLOW,TEAL,config
    from stem_engine.physical_computation import rc,torque,lever,pulley,power
    def txt(s): return Text(s,font_size=24)
    i=E2_TITLES.index(title)
    if i<2:
        ax=Axes(x_range=[0,5,1],y_range=[0,10,2],x_length=3.8,y_length=3.4,tips=False,axis_config={'include_numbers':False})
        curve=ax.plot(lambda t:rc(10,1,1,t,i==0),x_range=[0,5],color=TEAL)
        dot=Dot(curve.get_start(),color=YELLOW)
        body=VGroup(ax,curve,dot)
        group=VGroup(txt('Voltage (V) vs time (RC units)'),body,txt(f'At 1 RC: {rc(10,1,1,1,i==0):.2f} V')).arrange(DOWN,buff=.3)
        scene.create_header(title); scene.fit_content_to_safe_area(group)
        scene.play(FadeIn(ax),FadeIn(group[0]),FadeIn(group[2]),run_time=.5)
        scene.play(Create(curve),MoveAlongPath(dot,curve),run_time=max(.5,scene.target_duration-scene.renderer.time-.2)); return True
    if i in (2,3):
        beam=Line(LEFT*1.8,RIGHT*.9,color=BLUE_B,stroke_width=8)
        pivot=Triangle(color=TEAL).scale(.28).next_to(beam.point_from_proportion(2/3),DOWN,buff=0)
        effort=Arrow(LEFT*1.8+UP,LEFT*1.8,buff=0,color=YELLOW)
        load=Arrow(RIGHT*.9+UP,RIGHT*.9,buff=0,color=TEAL)
        body=VGroup(beam,pivot,effort,txt('10 N').next_to(effort,UP),txt('2 m').next_to(beam,DOWN).shift(LEFT*.6))
        if i==3: body.add(load,txt('20 N').next_to(load,UP),txt('1 m').next_to(load,DOWN))
        detail='Torque = 20 N m' if i==2 else 'Opposing moments: 20 N m each'
        moving=effort
    elif i==4:
        wheel=Circle(radius=.5,color=BLUE_B); block=Rectangle(width=1,height=.6,color=TEAL).next_to(wheel,DOWN,buff=.15)
        rope=VGroup(Line(wheel.get_left(),wheel.get_left()+UP*1.5),Line(wheel.get_right(),wheel.get_right()+UP*1.5))
        body=VGroup(wheel,block,rope,txt('100 N load').next_to(block,DOWN)); detail='Ideal effort = 50 N'; moving=VGroup(wheel,block,body[-1])
    else:
        block=Rectangle(width=.7,height=.6,color=BLUE_B).shift(LEFT*1.5); arrow=Arrow(LEFT*1.1,RIGHT*1.5,color=YELLOW); body=VGroup(block,arrow,txt('10 N along motion').next_to(arrow,UP)); detail='4 m in 2 s: 40 J, 20 W'; moving=block
    group=VGroup(body,txt(detail)).arrange(DOWN,buff=.4)
    scene.create_header(title); scene.fit_content_to_safe_area(group)
    scene.play(FadeIn(group),run_time=.5)
    if i==5: scene.play(moving.animate.shift(RIGHT*body.width*.55),run_time=2)
    elif i==4: scene.play(moving.animate.shift(UP*.25),run_time=1)
    else: scene.play(effort.animate.set_color(TEAL),run_time=1)
    remaining=scene.target_duration-scene.renderer.time-.1
    if remaining>0: scene.wait(remaining)
    return True

# PHASE8E3
_e3_supports=supports
_e3_render=render_computed_engineering
E3_TITLES=('Wave Propagation','Conservation of Energy','Refraction','Matrix Multiplication','Vector Addition','Derivatives')
def e3_title(package,scene):
    entry=lookup(package['topic']); title=entry['profile']['title'] if entry else None
    return title if title in E3_TITLES and package.get('level','beginner') in ('beginner','intermediate') and scene.get('role')=='mechanism' else None
def supports(package,scene):
    return bool(e3_title(package,scene) or _e3_supports(package,scene))
def render_computed_engineering(scene):
    title=e3_title(scene.package,scene.scene_data)
    if not title: return _e3_render(scene)
    if scene.target_duration<6: return False
    from manim import VGroup,Text,Axes,Dot,Line,Arrow,Rectangle,FadeIn,FadeOut,Create,Transform,DOWN,UP,RIGHT,LEFT,BLUE_B,YELLOW,TEAL,config
    from stem_engine.science_computation import wave,energy,refraction,resultant,secant
    from stem_engine.matrix_computation import multiply
    import math
    def txt(s): return Text(s,font_size=24)
    def state(i):
        if title=='Wave Propagation':
            ax=Axes(x_range=[0,4,1],y_range=[-1.5,1.5,1],x_length=4,y_length=2.8,tips=False)
            t=i/24
            return VGroup(ax,ax.plot(lambda x:wave(x,t),x_range=[0,4],color=TEAL),txt(f'Time = {t:.2f} s | speed = 6 m/s').next_to(ax,DOWN))
        if title=='Conservation of Energy':
            h=10-i*2; pe,ke=energy(h)
            track=Line(UP*1.5,DOWN*1.5); ball=Dot(track.point_from_proportion(i/5),color=YELLOW)
            bars=VGroup(*[Rectangle(width=.6,height=max(.02,v/98.1*2),color=c,fill_opacity=.8) for v,c in [(pe,BLUE_B),(ke,TEAL)]]).arrange(RIGHT,buff=.5,aligned_edge=DOWN)
            return VGroup(VGroup(track,ball),bars,txt(f'PE {pe:.1f} J | KE {ke:.1f} J'),txt('Total = 98.1 J')).arrange(DOWN,buff=.25)
        if title=='Refraction':
            a=6*i; b=refraction(a); ar,br=map(math.radians,(a,b))
            boundary=Line(LEFT*2,RIGHT*2); normal=Line(UP*1.5,DOWN*1.5,color=BLUE_B)
            ray=Arrow(LEFT*math.sin(ar)*1.5+UP*math.cos(ar)*1.5,[0,0,0],buff=0,color=YELLOW)
            out=Arrow([0,0,0],RIGHT*math.sin(br)*1.5+DOWN*math.cos(br)*1.5,buff=0,color=TEAL)
            return VGroup(VGroup(boundary,normal,ray,out),txt(f'Air {a}° → glass {b:.1f}°'),txt('Angles measured from normal')).arrange(DOWN,buff=.3)
        if title=='Matrix Multiplication':
            d=multiply([[1,2],[3,4]],[[3,1],[4,2]])
            steps=d['steps']; step=steps[min(i,len(steps)-1)]; pos=step['position']; result=step['result']
            return VGroup(txt('A = [1  2; 3  4]'),txt('B = [3  1; 4  2]'),txt(f'Row {pos[0]+1} × column {pos[1]+1}'),txt(' + '.join(str(round(v,2)) for v in step['products'])+f' = {result:g}')).arrange(DOWN,buff=.4)
        if title=='Vector Addition':
            a=RIGHT*1.5; b=UP*2; origin=LEFT*1+DOWN
            second=origin+b+(a*(i/5)); end=origin+a+b
            return VGroup(VGroup(Arrow(origin,origin+a,buff=0,color=BLUE_B),Arrow(second-b,second,buff=0,color=YELLOW),Arrow(origin,end,buff=0,color=TEAL)),txt('A = (3, 0), B = (0, 4)'),txt('Resultant magnitude = 5')).arrange(DOWN,buff=.3)
        h=[1,.7,.4,.2,.1,.02][i]; ax=Axes(x_range=[0,2.2,.5],y_range=[0,5,1],x_length=3.8,y_length=3.8,tips=False)
        curve=ax.plot(lambda x:x*x,x_range=[0,2.2],color=TEAL); p=ax.c2p(1,1); q=ax.c2p(1+h,(1+h)**2)
        return VGroup(VGroup(ax,curve,Line(p,q,color=YELLOW),Dot(p),Dot(q)),txt(f'h = {h:g} | slope = {secant(h):.2f}')).arrange(DOWN,buff=.3)
    scene.create_header(title)
    current=state(0); scene.fit_content_to_safe_area(current); scene.play(FadeIn(current),run_time=.4)
    slot=max(.1,(scene.target_duration-scene.renderer.time-.2)/6)
    for i in range(1,6):
        nxt=state(i); scene.fit_content_to_safe_area(nxt)
        scene.play(FadeOut(current),FadeIn(nxt),run_time=slot*.3); current=nxt; scene.wait(slot*.7)
    remaining=scene.target_duration-scene.renderer.time-.1
    if remaining>0: scene.wait(remaining)
    return True

# PHASE8E3B
_e3b_supports=supports
_e3b_render=render_computed_engineering
E3B_TITLES=('Atomic Structure', 'Chemical Reactions', 'Probability', 'Photosynthesis', 'Cell Structure')
def e3b_title(package,scene):
    entry=lookup(package['topic']); title=entry['profile']['title'] if entry else None
    return title if title in E3B_TITLES and package.get('level','beginner') in ('beginner','intermediate') and scene.get('role')=='mechanism' else None
def supports(package,scene):
    return bool(e3b_title(package,scene) or _e3b_supports(package,scene))
def render_computed_engineering(scene):
    title=e3b_title(scene.package,scene.scene_data)
    if not title: return _e3b_render(scene)
    if scene.target_duration<6: return False
    from manim import VGroup,Text,Circle,Ellipse,Dot,Line,Arrow,Square,FadeIn,FadeOut,Transform,DOWN,UP,LEFT,RIGHT,BLUE_B,YELLOW,TEAL,RED,WHITE
    from stem_engine.life_science_computation import atom,atom_counts,probability
    import numpy as np
    def txt(s): return Text(s,font_size=24)
    def state(i):
        if title=='Atomic Structure':
            d=atom(6,6); rings=VGroup(Circle(radius=.8),Circle(radius=1.5)); nucleus=VGroup(Circle(radius=.38,color=RED,fill_opacity=.5),Text('6p 6n',font_size=15))
            dots=VGroup(*[Dot(rings[j].point_from_proportion(k/count),color=YELLOW) for j,count in enumerate(d['shells']) for k in range(count)])
            return VGroup(VGroup(rings,nucleus,*list(dots)[:i+1]),txt('Carbon-12: shell occupancy'),txt('Not electron trajectories')).arrange(DOWN,buff=.3)
        if title=='Probability':
            cells=VGroup(*[VGroup(Square(side_length=.8,color=TEAL if k%2==0 and k<=i+1 else WHITE,fill_opacity=.35 if k%2==0 and k<=i+1 else 0),txt(str(k))) for k in range(1,7)]).arrange_in_grid(rows=2,cols=3,buff=.2)
            return VGroup(cells,txt(f'Even outcomes found: {(i+1)//2} of 6'),txt(f'P(even) = {probability(3,6):.2f}' if i==5 else 'Identify even outcomes')).arrange(DOWN,buff=.35)
        if title=='Chemical Reactions':
            def molecule(labels):
                return VGroup(*[VGroup(Circle(radius=.27,color=RED if a=='O' else BLUE_B,fill_opacity=.5),Text(a,font_size=18)) for a in labels]).arrange(RIGHT,buff=.04)
            before=VGroup(molecule('HH'),molecule('HH'),molecule('OO')).arrange(DOWN,buff=.25)
            after=VGroup(molecule('HOH'),molecule('HOH')).arrange(DOWN,buff=.25)
            return VGroup(txt('Reactants' if i<3 else 'Products'),before if i<3 else after,txt('4 H atoms | 2 O atoms'),txt('Overall equation, not reaction pathway')).arrange(DOWN,buff=.3)
        if title=='Photosynthesis':
            leaf=Ellipse(width=2.5,height=1.5,color=TEAL,fill_opacity=.35)
            labels=['Light energy','Water','Carbon dioxide','Light reactions','Calvin cycle','Carbohydrate + oxygen']
            return VGroup(txt(labels[i]),Arrow(UP*.6,DOWN*.6,color=YELLOW),VGroup(leaf,txt('Chloroplast')),txt('Oxygen released from water'),txt('Net process: light → chemical energy')).arrange(DOWN,buff=.25)
        cell=Ellipse(width=3.8,height=3,color=TEAL); nucleus=Circle(radius=.55,color=BLUE_B,fill_opacity=.4).shift(LEFT*.55+UP*.3); mito=Ellipse(width=.8,height=.35,color=YELLOW,fill_opacity=.5).shift(RIGHT*.8+DOWN*.5); rib=VGroup(*[Dot([x,y,0],radius=.055,color=WHITE) for x,y in [(.5,.6),(.8,.7),(1,.4),(-.8,-.6)]])
        parts=[cell,nucleus,mito,rib]; labels=['Cell membrane','Nucleus: DNA','Mitochondria: ATP','Ribosomes: proteins','Cooperating organelles','Simplified animal cell']
        return VGroup(VGroup(*parts[:min(i+1,4)]),txt(labels[i])).arrange(DOWN,buff=.35)
    scene.create_header(title)
    current=state(0); scene.fit_content_to_safe_area(current); scene.play(FadeIn(current),run_time=.4)
    slot=max(.1,(scene.target_duration-scene.renderer.time-.2)/6)
    for i in range(1,6):
        nxt=state(i); scene.fit_content_to_safe_area(nxt); scene.play(FadeOut(current),FadeIn(nxt),run_time=slot*.3); current=nxt; scene.wait(slot*.7)
    remaining=scene.target_duration-scene.renderer.time-.1
    if remaining>0: scene.wait(remaining)
    return True

# Phase 8F.2: connected neural computation diagrams.
_f2_render = render_computed_engineering

def render_computed_engineering(scene):
    title=neural_title(scene.package,scene.scene_data)
    if title not in NEURAL_TITLES or scene.target_duration<8:
        return _f2_render(scene)
    from manim import VGroup, Text, Circle, Line, Dot, FadeIn, MoveAlongPath, Arrow, DOWN, UP, LEFT, RIGHT, BLUE_B, TEAL, YELLOW, config
    steps=neural_steps(title)
    reverse=title=='Backpropagation'
    if title in ('Forward Propagation','Backpropagation'):
        counts=[2,2,1]
        labels=['Input','Hidden','Output']
    elif title=='Recurrent Neural Networks':
        counts=[1,1,1]; labels=['Time 1','Time 2','Time 3']
    else:
        counts=[1,2,1]; labels=['Query','Keys / values','Attention output']
    layers=[]; group=VGroup(); edges=VGroup(); links=[]
    for i,count in enumerate(counts):
        nodes=VGroup(*[Circle(radius=.24,color=TEAL,fill_opacity=.2).move_to(RIGHT*(j-(count-1)/2)*1.35+UP*(2-i*1.8)) for j in range(count)])
        label=Text(labels[i],font_size=24).next_to(nodes,LEFT,buff=.25)
        layers.append(nodes); group.add(nodes,label)
    for i in range(2):
        paths=[]
        for a in layers[i]:
            for b in layers[i+1]:
                edge=Line(a.get_center(),b.get_center(),color=BLUE_B,stroke_width=2)
                edges.add(edge); paths.append(edge)
        links.append(paths)
    group.add_to_back(edges)
    captions=VGroup(*[VGroup(Text(k,font_size=24),Text(v,font_size=27,color=TEAL)).arrange(DOWN,buff=.08) for k,v in steps]).arrange(DOWN,buff=.22).next_to(group,DOWN,buff=.45)
    whole=VGroup(group,captions)
    scene.create_header('Scaled dot-product attention' if title=='Transformer Architecture' else title)
    scene.fit_content_to_safe_area(whole)
    scene.play(FadeIn(group),run_time=.4)
    for i in range(3):
        if i:
            paths=links[2-i if reverse else i-1]
            dots=VGroup(*[Dot(e.get_end() if reverse else e.get_start(),radius=.07,color=YELLOW) for e in paths])
            scene.add(dots)
            scene.play(*[MoveAlongPath(d,Line(e.get_end(),e.get_start()) if reverse else e) for d,e in zip(dots,paths)],run_time=.8)
            scene.remove(dots)
        scene.play(FadeIn(captions[i]),run_time=.4)
        scene.wait(max(.1,(scene.target_duration-4.0)/3))
    return True

# Phase 8F.2B: improved computed mechanisms.
_f2b_render = render_computed_engineering

def render_computed_engineering(scene):
    entry=lookup(scene.package['topic'])
    title=entry['profile']['title'] if entry else None
    if scene.scene_data.get('role')!='mechanism' or scene.package.get('level','beginner') not in ('beginner','intermediate') or scene.target_duration<8:
        return _f2b_render(scene)
    if title not in ('Convolutional Neural Networks','Decision Tree','Series and Parallel Circuits'):
        return _f2b_render(scene)
    from manim import VGroup,Text,Square,Rectangle,Line,Arrow,Dot,FadeIn,FadeOut,Transform,MoveAlongPath,SurroundingRectangle,DOWN,RIGHT,BLUE_B,YELLOW,TEAL,WHITE
    import numpy as np
    def txt(s): return Text(str(s),font_size=26)
    scene.create_header(title)
    if title=='Convolutional Neural Networks':
        d=demonstration()
        def grid(values):
            return VGroup(*[VGroup(*[VGroup(Square(side_length=.75,color=BLUE_B),txt(f'{v:g}' if isinstance(v,(int,float)) else v)).arrange(DOWN,buff=0) for v in row]).arrange(RIGHT,buff=.04) for row in values]).arrange(DOWN,buff=.04)
        a=grid(d['input']); k=grid(d['kernel']); o=grid([['?','?'],['?','?']])
        for g in (a,k,o):
            for row in g:
                for cell in row: cell[1].move_to(cell[0])
        eq=txt('Multiply and sum'); group=VGroup(txt('Input'),a,txt('Kernel'),k,txt('Feature map'),o,eq).arrange(DOWN,buff=.18)
        scene.fit_content_to_safe_area(group); scene.play(FadeIn(group),run_time=.4)
        marker=None; slot=(scene.target_duration-scene.renderer.time-.3)/4
        for step in d['steps']:
            r,c=step['input_position']; i,j=step['output_position']; region=VGroup(*[a[x][y] for x in range(r,r+2) for y in range(c,c+2)])
            box=SurroundingRectangle(region,color=YELLOW,buff=.025)
            terms=[f'{d["input"][r+x][c+y]:g}×{d["kernel"][x][y]:g}' for x in range(2) for y in range(2)]
            e=txt(' + '.join(terms)+f' = {step["result"]:g}'); e.scale_to_fit_width(min(e.width,group.width)); e.move_to(eq)
            v=txt(f'{step["result"]:g}').set_color(TEAL).move_to(o[i][j][0]); v.scale_to_fit_height(o[i][j][1].height)
            scene.play(FadeIn(box) if marker is None else Transform(marker,box),run_time=.35)
            if marker is None: marker=box
            scene.play(Transform(eq,e),Transform(o[i][j][1],v),run_time=.35); scene.wait(slot-.7)
    elif title=='Decision Tree':
        d=graph_data(title); stages=list(d['steps'])+[d['best']]; slot=(scene.target_duration-scene.renderer.time-.3)/len(stages); prev=None
        for n,s in enumerate(stages):
            top=txt(f'x ≤ {s["threshold"]:g}'); children=VGroup(txt('Left: '+','.join(str(i+1) for i in s['left'])),txt('Right: '+','.join(str(i+1) for i in s['right']))).arrange(RIGHT,buff=.5).next_to(top,DOWN,buff=.8)
            body=VGroup(top,children,*[Arrow(top.get_bottom(),c.get_top(),buff=.1) for c in children]); g=VGroup(txt('Selected best split' if n==len(stages)-1 else 'Candidate split'),body,txt(f'Gini gain = {s["gain"]:.3f}')).arrange(DOWN,buff=.3)
            if n==len(stages)-1: g[0].set_color(TEAL)
            scene.fit_content_to_safe_area(g); scene.play(FadeIn(g),*([FadeOut(prev)] if prev is not None else []),run_time=.4); scene.wait(slot-.4); prev=g
    else:
        prev=None; slot=(scene.target_duration-scene.renderer.time-.3)/2
        for mode,r in zip(('Series','Parallel'),graph_data(title)):
            ys=[1] if mode=='Series' else [1,0]; body=VGroup(); paths=[]
            for y in ys:
                path=Line([-1.8,y,0],[1.8,y,0],color=BLUE_B); body.add(path); paths.append(path)
                for x in ([-.6,.6] if mode=='Series' else [0]):
                    box=Rectangle(width=.85,height=.42,color=YELLOW,fill_opacity=1,fill_color='#17202a').move_to([x,y,0]); body.add(box,txt('3 ohm').scale(.65).move_to(box))
            body.add(Line([-1.8,1,0],[-1.8,-1,0]),Line([1.8,1,0],[1.8,-1,0]),Line([-1.8,-1,0],[-.35,-1,0]),Line([.35,-1,0],[1.8,-1,0]),txt('6 V').move_to([0,-1,0]))
            g=VGroup(txt(mode+' circuit'),body,txt(f'R = {r["equivalent_resistance"]:g} ohm; I = {r["total_current"]:g} A')).arrange(DOWN,buff=.35); scene.fit_content_to_safe_area(g)
            scene.play(FadeIn(g),*([FadeOut(prev)] if prev is not None else []),run_time=.4)
            dots=[Dot(path.get_start(),color=TEAL,radius=.07) for path in paths]; scene.add(*dots); scene.play(*[MoveAlongPath(dot,path) for dot,path in zip(dots,paths)],run_time=slot-.8); scene.remove(*dots); scene.wait(.4); prev=g
    return True


# PHASE8F3E_ADVANCED_ROUTING
from copy import deepcopy as _advanced_copy

_ADVANCED_COMPUTED_TITLES = {
    "Convolutional Neural Networks",
    "Backpropagation",
    "Transformer Architecture",
    "Principal Component Analysis",
    "Series and Parallel Circuits",
    "Photosynthesis",
    "Matrix Multiplication",
}

_advanced_previous_supports = supports
_advanced_previous_render = render_computed_engineering

def _advanced_visual_package(package, scene):
    from stem_engine.engineering_profiles import lookup

    if package.get("level") != "advanced":
        return package

    if scene.get("role") != "mechanism":
        return package

    entry = lookup(package.get("topic", ""))

    if not entry:
        return package

    title = entry["profile"]["title"]

    if title not in _ADVANCED_COMPUTED_TITLES:
        return package

    adapted = _advanced_copy(package)
    adapted["level"] = "intermediate"
    return adapted

def supports(package, scene):
    adapted = _advanced_visual_package(package, scene)
    return _advanced_previous_supports(adapted, scene)

def render_computed_engineering(scene):
    from unittest.mock import patch

    # Adapt only renderer eligibility, not educational content.
    for name, value in vars(scene).items():
        if not isinstance(value, dict):
            continue

        if value.get("level") != "advanced":
            continue

        if "topic" not in value or "scenes" not in value:
            continue

        adapted = _advanced_visual_package(
            value, {"role": "mechanism"}
        )

        if adapted is not value:
            with patch.object(scene, name, adapted):
                return _advanced_previous_render(scene)

    return _advanced_previous_render(scene)


# PHASE8F5A_CONCEPT_FLOW
_previous_flow_supports = supports
_previous_flow_render = render_computed_engineering

def concept_flow(package, scene):
    if scene.get("role") not in ("introduction", "summary"):
        return None

    entry = lookup(package.get("topic", ""))

    if not entry:
        return None

    title = entry["profile"]["title"]

    flows = {
        "Convolutional Neural Networks": [
            "Input image", "Convolution filter",
            "Feature map", "Feature recognition"
        ],
        "Backpropagation": [
            "Prediction", "Calculate loss",
            "Compute gradients", "Update weights"
        ],
        "Forward Propagation": [
            "Input values", "Weighted sums",
            "Activation", "Prediction"
        ],
        "Transformer Architecture": [
            "Input tokens", "Token representations",
            "Attention", "Contextual representations"
        ],
        "Principal Component Analysis": [
            "Original data", "Center data",
            "Principal directions", "Reduced representation"
        ],
        "Matrix Multiplication": [
            "Input matrices", "Row and column",
            "Dot products", "Output matrix"
        ],
        "Photosynthesis": [
            "Light and water", "Light reactions",
            "ATP and NADPH", "Carbon fixation"
        ],
        "Series and Parallel Circuits": [
            "Voltage source", "Circuit connections",
            "Equivalent resistance", "Current distribution"
        ],
        "Binary Search": [
            "Sorted data", "Middle element",
            "Reduce search range", "Search result"
        ],
        "Decision Tree": [
            "Training data", "Candidate splits",
            "Select best split", "Decision"
        ]
    }

    steps = flows.get(title)

    if not steps:
        return None

    return title, steps


def supports(package, scene):
    return (
        concept_flow(package, scene) is not None
        or _previous_flow_supports(package, scene)
    )


def render_computed_engineering(scene):
    flow = concept_flow(scene.package, scene.scene_data)

    if flow is None or scene.target_duration < 6:
        return _previous_flow_render(scene)

    from manim import (
        VGroup, Text, RoundedRectangle, Arrow,
        Dot, FadeIn, Create, MoveAlongPath,
        DOWN, BLUE_B, TEAL, YELLOW, WHITE
    )

    title, steps = flow

    scene.create_header(title)

    cards = VGroup()

    for index, step in enumerate(steps):
        frame = RoundedRectangle(
            width=4.5,
            height=0.85,
            corner_radius=0.15,
            color=BLUE_B,
            fill_color="#14283D",
            fill_opacity=0.9
        )

        label = Text(
            step, font_size=26, color=WHITE
        )

        if label.width > 4.1:
            label.scale_to_fit_width(4.1)

        label.move_to(frame)

        cards.add(VGroup(frame, label))

    cards.arrange(DOWN, buff=0.65)

    arrows = VGroup(*[
        Arrow(
            cards[i].get_bottom(),
            cards[i+1].get_top(),
            buff=0.08,
            color=TEAL
        )
        for i in range(len(cards)-1)
    ])

    group = VGroup(cards, arrows)
    scene.fit_content_to_safe_area(group)

    remaining = scene.target_duration - scene.renderer.time
    slot = max(0.5, (remaining - 0.4) / len(cards))

    for index, card in enumerate(cards):
        animations = [FadeIn(card)]

        if index:
            animations.append(Create(arrows[index-1]))

        scene.play(*animations, run_time=0.4)

        if index:
            arrow = arrows[index-1]
            dot = Dot(
                arrow.get_start(),
                radius=0.07,
                color=YELLOW
            )

            scene.add(dot)

            scene.play(
                MoveAlongPath(dot, arrow),
                run_time=0.5
            )

            scene.remove(dot)

        scene.play(
            card[0].animate.set_stroke(TEAL, width=3),
            run_time=0.25
        )

        elapsed = 1.15 if index else 0.65

        if slot > elapsed:
            scene.wait(slot - elapsed)

    return True


# PHASE8F5B_COMPUTED_EXAMPLES

_previous_example_supports = supports
_previous_example_render = render_computed_engineering


def numerical_example(package, scene):

    if scene.get("role") not in (
        "model", "scientific_model",
        "mathematical_model", "worked_example", "example", 'model_explanation'
    ):
        return None

    entry = lookup(package.get("topic", ""))

    if not entry:
        return None

    title = entry["profile"]["title"]

    if title == "Matrix Multiplication":

        from stem_engine.matrix_computation import multiply

        a = [[1, 2], [3, 4]]
        b = [[2, 0], [1, 2]]

        result = multiply(a, b)
        output = result["output"]

        return title, [
            ("Row 1 x Column 1", "1 x 2 + 2 x 1", format(output[0][0], 'g')),
            ("Row 1 x Column 2", "1 x 0 + 2 x 2", format(output[0][1], 'g')),
            ("Row 2 x Column 1", "3 x 2 + 4 x 1", format(output[1][0], 'g')),
            ("Row 2 x Column 2", "3 x 0 + 4 x 2", format(output[1][1], 'g'))
        ]

    if title == "Series and Parallel Circuits":

        voltage = 6
        r1, r2 = 3, 3

        series = r1 + r2
        parallel = 1 / (1/r1 + 1/r2)

        return title, [
            ("Series resistance", "3 + 3", f"{series:g} ohms"),
            ("Series current", "6 / 6", f"{voltage/series:g} A"),
            ("Parallel resistance", "1 / (1/3 + 1/3)", f"{parallel:g} ohms"),
            ("Parallel current", "6 / 1.5", f"{voltage/parallel:g} A")
        ]

    if title == "Convolutional Neural Networks":

        from stem_engine.matrix_computation import sliding_window

        values = [[1, 2, 3], [3, 4, 5], [5, 6, 7]]
        kernel = [[1, 1], [1, 1]]

        result = sliding_window(values, kernel)
        output = result["output"]

        return title, [
            ("Filter position 1", "1 + 2 + 3 + 4", format(output[0][0], 'g')),
            ("Filter position 2", "2 + 3 + 4 + 5", format(output[0][1], 'g')),
            ("Filter position 3", "3 + 4 + 5 + 6", format(output[1][0], 'g')),
            ("Filter position 4", "4 + 5 + 6 + 7", format(output[1][1], 'g'))
        ]

    return None


def supports(package, scene):

    return (
        numerical_example(package, scene) is not None
        or _previous_example_supports(package, scene)
    )


def render_computed_engineering(scene):

    example = numerical_example(
        scene.package, scene.scene_data
    )

    if example is None or scene.target_duration < 8:
        return _previous_example_render(scene)

    from manim import (
        VGroup, Text, RoundedRectangle,
        FadeIn, Write, DOWN, WHITE,
        BLUE_B, TEAL, YELLOW
    )

    title, steps = example

    scene.create_header(title)

    cards = VGroup()

    for label, expression, result in steps:

        heading = Text(
            label, font_size=24, color=BLUE_B
        )

        formula = Text(
            expression, font_size=29, color=WHITE
        )

        answer = Text(
            "= " + result, font_size=30, color=YELLOW
        )

        content = VGroup(
            heading, formula, answer
        ).arrange(DOWN, buff=0.12)

        if content.width > 4.4:
            content.scale_to_fit_width(4.4)

        frame = RoundedRectangle(
            width=4.8,
            height=content.height + 0.35,
            corner_radius=0.12,
            color=BLUE_B,
            fill_color="#14283D",
            fill_opacity=0.9
        )

        content.move_to(frame)

        cards.add(VGroup(frame, content))

    cards.arrange(DOWN, buff=0.22)

    scene.fit_content_to_safe_area(cards)

    remaining = (
        scene.target_duration - scene.renderer.time
    )

    slot = max(1.2, (remaining - 0.3) / len(cards))

    for card in cards:

        frame, content = card
        heading, formula, answer = content

        scene.play(
            FadeIn(frame), FadeIn(heading),
            run_time=0.25
        )

        scene.play(Write(formula), run_time=0.4)
        scene.play(FadeIn(answer), run_time=0.3)

        scene.play(
            frame.animate.set_stroke(TEAL, width=3),
            run_time=0.2
        )

        if slot > 1.15:
            scene.wait(slot - 1.15)

    return True



# SIMPLE_NEURAL_ROUTING_V1

import re

_original_neural_title = neural_title
_original_computed_renderer = render_computed_engineering
_original_computed_supports = supports


def neural_title(package, scene):

    original = _original_neural_title(package, scene)

    if original:
        return original

    if package.get("requested_dimension") == "3d":
        return None

    if scene.get("role") in (
        "introduction", "intro", "summary", "recap"
    ):
        return None

    if len(scene.get("narration_segments") or []) > 1:
        return None

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return None

    topic = str(package.get("topic", "")).lower()

    narration = str(
        scene.get("narration", "")
    ).lower()

    if re.search(
        r"\b(?:not|never|unless)\b", narration
    ):
        return None

    if re.search(
        r"\bback\s*propagation\b", topic
    ):

        if (
            "gradient" in narration
            and any(
                word in narration
                for word in (
                    "backward", "backpropagation",
                    "chain rule", "derivative"
                )
            )
        ):
            return "Backpropagation"

        if (
            "forward" in narration
            and any(
                word in narration
                for word in (
                    "input", "output",
                    "prediction", "layer"
                )
            )
        ):
            return "Forward Propagation"

    if "forward propagation" in topic:

        if (
            "input" in narration
            and "output" in narration
        ):
            return "Forward Propagation"

    return None


def supports(package, scene):

    return bool(
        neural_title(package, scene)
        or _original_computed_supports(
            package, scene
        )
    )


def render_computed_engineering(scene):

    title = neural_title(
        scene.package,
        scene.scene_data
    )

    if (
        title in (
            "Backpropagation",
            "Forward Propagation"
        )
        and scene.target_duration >= 8
    ):

        from manim import Text, DOWN

        note = Text(
            "Illustrative neural network",
            font_size=17
        ).to_edge(DOWN, buff=0.18)

        scene.add(note)

        result = _f2b_render(scene)

        if result:

            print(
                "[NEURAL_ANIMATION_RENDERED]",
                scene.scene_data.get("scene_number"),
                title
            )

            return True

        scene.remove(note)

    return _original_computed_renderer(scene)



# SEMANTIC_NEURAL_ROUTING_V2

_previous_semantic_neural_title = neural_title
_previous_semantic_renderer = render_computed_engineering


def neural_title(package, scene):

    original = _previous_semantic_neural_title(
        package, scene
    )

    if original:
        return original

    if package.get("requested_dimension") == "3d":
        return None

    if scene.get("role") in (
        "introduction", "intro", "summary", "recap"
    ):
        return None

    if len(scene.get("narration_segments") or []) > 1:
        return None

    from stem_engine.educational_reliability import (
        scientific_protected
    )

    if scientific_protected(scene):
        return None

    topic = str(package.get("topic", "")).lower()

    narration = str(
        scene.get("narration", "")
    ).lower()

    if not re.search(
        r"\b(?:back\s*propagation|"
        r"forward propagation|"
        r"neural networks?)\b",
        topic
    ):
        return None

    if re.search(
        r"\b(?:not|never|unless)\b",
        narration
    ):
        return None

    backward_terms = (
        "backward",
        "backpropagation",
        "chain rule"
    )

    derivative_terms = (
        "gradient",
        "derivative",
        "chain rule",
        "prediction error",
        "final error"
    )

    if (
        any(t in narration for t in backward_terms)
        and any(t in narration for t in derivative_terms)
    ):
        return "Backpropagation"

    if (
        "input" in narration
        and any(t in narration for t in (
            "output", "prediction"
        ))
        and any(t in narration for t in (
            "layer", "neuron", "network"
        ))
    ):
        return "Forward Propagation"

    return None


def render_computed_engineering(scene):

    title = neural_title(
        scene.package,
        scene.scene_data
    )

    if (
        title in (
            "Backpropagation",
            "Forward Propagation"
        )
        and 6 <= scene.target_duration < 8
    ):

        from animation_engine.generalized_production import (
            TimedScene
        )

        class ShortNeuralScene(TimedScene):

            def __init__(self, original):

                super().__init__(
                    original,
                    (original.target_duration - 0.3) / 8
                )

                self.target_duration = 8

        result = _f2b_render(
            ShortNeuralScene(scene)
        )

        if result:

            print(
                "[NEURAL_ANIMATION_RENDERED]",
                scene.scene_data.get("scene_number"),
                title
            )

            return True

    return _previous_semantic_renderer(scene)



# SHARED_ALGORITHM_RENDERING_A15

_previous_a15_supports = supports
_previous_a15_render = render_computed_engineering


def supports(package, scene):

    if _previous_a15_supports(package, scene):
        return True

    from stem_engine.algorithm_trace_engine import (
        select_algorithm
    )

    duration = float(
        scene.get("duration_seconds")
        or scene.get("target_duration")
        or scene.get("target_duration_seconds")
        or 0
    )

    return bool(
        duration >= 8
        and select_algorithm(package, scene)
    )


def render_computed_engineering(scene):

    if _previous_a15_supports(
        scene.package,
        scene.scene_data
    ):

        return _previous_a15_render(scene)

    from animation_engine.algorithm_trace_renderer import (
        render_algorithm_trace
    )

    if render_algorithm_trace(scene):
        return True

    return _previous_a15_render(scene)

