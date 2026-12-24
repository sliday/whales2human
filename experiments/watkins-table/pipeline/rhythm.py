"""Rhythm class of RULE.md."""
import numpy as np
def rhythm(g):
    g=np.asarray(g)
    if g.max()<=1.5*g.min(): return f'{len(g)+1}R'
    s=[1]
    for v in g:
        if v>1.4*g.min(): s.append(1)
        else: s[-1]+=1
    return '+'.join(map(str,s))
