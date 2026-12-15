from collections import Counter

def atom(z,n):
    if not isinstance(z,int) or not isinstance(n,int) or not 1<=z<=10 or n<0: raise ValueError('model supports neutral atoms Z=1 to 10')
    return dict(protons=z,neutrons=n,electrons=z,shells=[min(z,2),max(0,z-2)])
def atom_counts(molecules):
    result=Counter()
    for coefficient,formula in molecules:
        for element,count in formula.items(): result[element]+=coefficient*count
    return dict(result)
def probability(favorable,total):
    if not 0<=favorable<=total or total<=0: raise ValueError('invalid counts')
    return favorable/total
