import numpy as np

def vector(x):
    a=np.asarray(x,dtype=float)
    if a.ndim!=1 or not a.size or not np.isfinite(a).all(): raise ValueError("Finite nonempty vector required")
    return a

def linear_score(x,w,b=0):
    x,w=vector(x),vector(w)
    if x.shape!=w.shape or not np.isfinite(b): raise ValueError("Invalid dimensions or bias")
    p=x*w
    return {"products":p.tolist(),"bias":float(b),"score":float(p.sum()+b)}

def logistic(x,w,b=0,threshold=.5):
    if not 0<=threshold<=1: raise ValueError("Invalid threshold")
    r=linear_score(x,w,b); z=r["score"]
    p=float(np.exp(-np.logaddexp(0,-z)))
    return dict(r,probability=p,prediction=int(p>=threshold))

def svm(x,w,b=0):
    r=linear_score(x,w,b); n=float(np.linalg.norm(vector(w)))
    if n==0: raise ValueError("Zero normal vector")
    return dict(r,prediction=1 if r["score"]>=0 else -1,signed_distance=r["score"]/n,canonical_margin_width=2/n)

def knn(points,labels,query,k=3):
    a=np.asarray(points,dtype=float); q=vector(query); labels=list(labels)
    if a.ndim!=2 or a.shape!=(len(labels),len(q)) or not np.isfinite(a).all() or type(k)!=int or not 1<=k<=len(labels): raise ValueError("Invalid KNN input")
    d=np.linalg.norm(a-q,axis=1); order=np.argsort(d,kind="stable")[:k]; votes={}
    for i in order: votes[labels[i]]=votes.get(labels[i],0)+1
    return {"distances":d.tolist(),"neighbors":order.tolist(),"votes":votes,"prediction":max(votes,key=votes.get)}

def metrics(actual,predicted):
    a,p=list(actual),list(predicted)
    if not a or len(a)!=len(p) or any(v not in (0,1) for v in a+p): raise ValueError("Binary labels required")
    tp=sum(x==y==1 for x,y in zip(a,p)); tn=sum(x==y==0 for x,y in zip(a,p)); fp=sum(x==0 and y==1 for x,y in zip(a,p)); fn=len(a)-tp-tn-fp
    div=lambda x,y:x/y if y else 0.0
    return dict(tp=tp,tn=tn,fp=fp,fn=fn,accuracy=(tp+tn)/len(a),precision=div(tp,tp+fp),recall=div(tp,tp+fn),f1=div(2*tp,2*tp+fp+fn))

def impurity(labels,mode="gini"):
    labels=list(labels)
    if not labels or mode not in ("gini","entropy"): raise ValueError("Invalid impurity input")
    _,c=np.unique(labels,return_counts=True); p=c/c.sum()
    return float(1-(p*p).sum() if mode=="gini" else -(p*np.log2(p)).sum())

def best_split(values,labels,mode="gini"):
    x=vector(values); y=np.asarray(labels)
    if y.ndim!=1 or len(x)!=len(y): raise ValueError("Invalid labels")
    u=np.unique(x); base=impurity(y,mode); steps=[]
    for a,b in zip(u[:-1],u[1:]):
        t=float(a/2+b/2); left=x<=t; n=int(left.sum()); m=len(x)-n
        if not n or not m: continue
        gain=base-(n*impurity(y[left],mode)+m*impurity(y[~left],mode))/len(x)
        steps.append(dict(threshold=t,gain=gain,left=np.flatnonzero(left).tolist(),right=np.flatnonzero(~left).tolist()))
    return dict(parent_impurity=base,steps=steps,best=max(steps,key=lambda s:s["gain"]) if steps else None)

def search(values,target,binary=False):
    a=list(values); steps=[]
    if binary and any(x>y for x,y in zip(a,a[1:])): raise ValueError("Sorted input required")
    lo,hi=0,len(a)-1
    while lo<=hi:
        i=(lo+hi)//2 if binary else lo
        steps.append(dict(low=lo,high=hi,index=i,value=a[i]))
        if a[i]==target: return dict(index=i,steps=steps)
        if binary and a[i]>target: hi=i-1
        else: lo=i+1
    return dict(index=-1,steps=steps)

def sort_trace(values,mode="bubble"):
    a=list(values); steps=[]
    if mode not in ("bubble","insertion"): raise ValueError("Invalid sort mode")
    def swap(i,j):
        a[i],a[j]=a[j],a[i]; steps.append(dict(indices=[i,j],values=a.copy()))
    if mode=="bubble":
        for end in range(len(a)-1,0,-1):
            for j in range(end):
                if a[j]>a[j+1]: swap(j,j+1)
    else:
        for i in range(1,len(a)):
            j=i
            while j and a[j-1]>a[j]: swap(j-1,j); j-=1
    return dict(output=a,steps=steps)

def circuit(resistances,voltage,mode="series"):
    r=vector(resistances); v=float(voltage)
    if np.any(r<=0) or not np.isfinite(v) or mode not in ("series","parallel"): raise ValueError("Invalid ideal resistor circuit")
    eq=float(r.sum() if mode=="series" else 1/(1/r).sum()); current=v/eq
    return dict(equivalent_resistance=eq,total_current=current,branch_currents=[current]*len(r) if mode=="series" else (v/r).tolist(),resistor_voltages=(current*r).tolist() if mode=="series" else [v]*len(r))
