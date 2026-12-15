import numpy as np
from stem_engine.matrix_computation import matrix, multiply, softmax


def activate(z, kind):
    if kind == "sigmoid":
        return np.exp(-np.logaddexp(0, -z))
    if kind == "relu":
        return np.maximum(z, 0)
    if kind == "tanh":
        return np.tanh(z)
    if kind == "linear":
        return z.copy()
    raise ValueError("Unsupported activation")


def derivative(z, a, kind):
    if kind == "sigmoid": return a * (1-a)
    if kind == "relu": return (z > 0).astype(float)
    if kind == "tanh": return 1-a*a
    if kind == "linear": return np.ones_like(z)
    raise ValueError("Unsupported activation")


def forward(inputs, weights, biases, activations):
    a = matrix(inputs)
    if not len(weights) or not len(weights)==len(biases)==len(activations):
        raise ValueError("Layer configuration mismatch")
    layers = []
    for w,b,kind in zip(weights,biases,activations):
        w = matrix(w)
        b = matrix([b])
        if b.shape != (1,w.shape[1]): raise ValueError("Bias shape mismatch")
        z = matrix(multiply(a,w)["output"]) + b
        out = activate(z,kind)
        layers.append(dict(input=a.tolist(), weights=w.tolist(), bias=b.tolist(), z=z.tolist(), output=out.tolist(), activation=kind))
        a = out
    return dict(output=a.tolist(), layers=layers)


def backward(inputs, weights, biases, activations, targets):
    trace = forward(inputs,weights,biases,activations)
    y = matrix(targets)
    a = matrix(trace["output"])
    if y.shape != a.shape: raise ValueError("Target shape mismatch")
    loss = float(np.mean((a-y)**2))
    g = 2*(a-y)/a.size
    gradients = []
    for layer in reversed(trace["layers"]):
        z,a,x,w = (matrix(layer[k]) for k in ("z","output","input","weights"))
        delta = g*derivative(z,a,layer["activation"])
        gradients.append(dict(weight_gradient=(x.T@delta).tolist(), bias_gradient=delta.sum(axis=0).tolist(), delta=delta.tolist()))
        g = delta@w.T
    return dict(loss=loss, forward=trace, gradients=list(reversed(gradients)))


def recurrent(inputs, wx, wh, bias, initial):
    x,wx,wh,h = map(matrix,(inputs,wx,wh,[initial]))
    b = matrix([bias])
    n = h.shape[1]
    if wx.shape != (x.shape[1],n) or wh.shape != (n,n) or b.shape != (1,n): raise ValueError("RNN shape mismatch")
    steps=[]
    for row in x:
        z=row[None,:]@wx+h@wh+b
        new=np.tanh(z)
        steps.append(dict(input=row.tolist(), previous=h.tolist()[0], z=z.tolist()[0], hidden=new.tolist()[0]))
        h=new
    return dict(steps=steps, output=h.tolist()[0])


def attention(query,key,value):
    q,k,v=map(matrix,(query,key,value))
    if q.shape[1]!=k.shape[1] or k.shape[0]!=v.shape[0]: raise ValueError("Attention shape mismatch")
    scores=matrix(multiply(q,k.T)["output"])/np.sqrt(q.shape[1])
    probabilities=softmax(scores)
    return dict(scores=scores.tolist(), probabilities=probabilities, output=multiply(probabilities,v)["output"])
