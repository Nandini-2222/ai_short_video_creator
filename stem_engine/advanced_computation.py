"""Reusable numerical and discrete STEM computation traces."""
import numpy as np
from collections import deque


def pca(values, components=1):
    x=np.asarray(values,dtype=float)
    if x.ndim!=2 or min(x.shape)<1 or len(x)<2 or not np.isfinite(x).all():
        raise ValueError("Expected finite samples by features matrix")
    if not isinstance(components,int) or not 1<=components<=x.shape[1]:
        raise ValueError("Invalid component count")
    mean=x.mean(axis=0); centered=x-mean
    cov=centered.T@centered/(len(x)-1)
    eig,vec=np.linalg.eigh(cov); order=np.argsort(eig)[::-1]
    eig=np.maximum(eig[order],0); vec=vec[:,order]
    for j in range(vec.shape[1]):
        if vec[np.argmax(abs(vec[:,j])),j]<0: vec[:,j]*=-1
    basis=vec[:,:components]; projected=centered@basis
    return dict(mean=mean.tolist(),centered=centered.tolist(),covariance=cov.tolist(),eigenvalues=eig.tolist(),basis=basis.tolist(),projected=projected.tolist(),explained_ratio=(eig/eig.sum()).tolist() if eig.sum()>0 else [0.0]*len(eig))


def lstm(inputs, weights, biases, hidden, cell):
    h=np.asarray(hidden,dtype=float); c=np.asarray(cell,dtype=float)
    x=np.asarray(inputs,dtype=float)
    if h.ndim!=1 or c.shape!=h.shape or not h.size or x.ndim!=2 or not x.size or not all(np.isfinite(a).all() for a in (h,c,x)):
        raise ValueError("Invalid LSTM state or inputs")
    gates={}
    for k in ("forget","input","candidate","output"):
        w=np.asarray(weights[k],dtype=float); b=np.asarray(biases[k],dtype=float)
        if w.shape!=(x.shape[1]+h.size,h.size) or b.shape!=h.shape or not np.isfinite(w).all() or not np.isfinite(b).all(): raise ValueError("Invalid gate parameters")
        gates[k]=(w,b)
    steps=[]
    for row in x:
        joined=np.concatenate([row,h]); z={k:joined@w+b for k,(w,b) in gates.items()}
        a={k:np.tanh(v) if k=="candidate" else np.exp(-np.logaddexp(0,-v)) for k,v in z.items()}
        c=a["forget"]*c+a["input"]*a["candidate"]; h=a["output"]*np.tanh(c)
        steps.append(dict(input=row.tolist(),gates={k:v.tolist() for k,v in a.items()},cell=c.tolist(),hidden=h.tolist()))
    return dict(steps=steps,hidden=h.tolist(),cell=c.tolist())


def structure_trace(operations, mode="stack"):
    if mode not in ("stack","queue"): raise ValueError("Invalid structure")
    data=deque(); steps=[]
    add,remove=("push","pop") if mode=="stack" else ("enqueue","dequeue")
    for op in operations:
        before=list(data); removed=None
        if len(op)==2 and op[0]==add: data.append(op[1])
        elif len(op)==1 and op[0]==remove:
            if not data: raise ValueError("Underflow")
            removed=data.pop() if mode=="stack" else data.popleft()
        else: raise ValueError("Invalid operation")
        steps.append(dict(operation=list(op),before=before,after=list(data),removed=removed))
    return dict(steps=steps,final=list(data))


def traverse(graph,start,mode="bfs"):
    if mode not in ("bfs","dfs") or start not in graph: raise ValueError("Invalid traversal")
    if any(v not in graph for neighbors in graph.values() for v in neighbors): raise ValueError("Unknown vertex")
    pending=deque([start]); seen=set(); order=[]; steps=[]
    while pending:
        u=pending.popleft() if mode=="bfs" else pending.pop()
        if u in seen: continue
        seen.add(u); order.append(u)
        neighbors=[v for v in graph[u] if v not in seen]
        if mode=="dfs": neighbors.reverse()
        pending.extend(neighbors)
        steps.append(dict(vertex=u,visited=order.copy(),frontier=list(pending)))
    return dict(order=order,steps=steps)


def truth_table(gate):
    from itertools import product
    gate=gate.upper()
    funcs={"AND":lambda a,b:a&b,"OR":lambda a,b:a|b,"XOR":lambda a,b:a^b,"NAND":lambda a,b:1-(a&b),"NOR":lambda a,b:1-(a|b),"XNOR":lambda a,b:1-(a^b),"NOT":lambda a:1-a}
    if gate not in funcs: raise ValueError("Unknown gate")
    return [dict(inputs=list(bits),output=funcs[gate](*bits)) for bits in product((0,1),repeat=1 if gate=="NOT" else 2)]
