import math

def wave(x,t,wavelength=2,frequency=3):
    return math.sin(2*math.pi*(x/wavelength-frequency*t))
def energy(height,mass=1,start=10,g=9.81):
    if not 0<=height<=start: raise ValueError('height outside model')
    return mass*g*height,mass*g*(start-height)
def refraction(angle,n1=1,n2=1.5):
    return math.degrees(math.asin(n1/n2*math.sin(math.radians(angle))))
def resultant(a,b):
    return tuple(x+y for x,y in zip(a,b))
def secant(h):
    if h==0: raise ValueError('zero interval')
    return 2+h
