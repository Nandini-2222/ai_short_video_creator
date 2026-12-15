import math

def rc(v,r,c,t,charging=True):
    if min(r,c)<=0 or t<0: raise ValueError('Invalid RC parameters')
    return v*(-math.expm1(-t/(r*c)) if charging else math.exp(-t/(r*c)))

def torque(force,arm,angle=90):
    return force*arm*math.sin(math.radians(angle))

def lever(load,load_arm,effort_arm):
    if effort_arm<=0: raise ValueError('Invalid effort arm')
    return load*load_arm/effort_arm

def pulley(load,segments):
    if not isinstance(segments,int) or segments<1: raise ValueError('Invalid segment count')
    return load/segments

def power(force,distance,time):
    if time<=0: raise ValueError('Invalid time')
    return force*distance/time
