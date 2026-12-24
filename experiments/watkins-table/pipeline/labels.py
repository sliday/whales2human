"""Read the eye labels: {panel: [(clicks, centre s, 'y'|'u', end)]}."""
import re
def read(p):
    o={}
    for l in open(p):
        m=re.match(r'(\d+):\s*(.*)',l)
        if m: o[int(m[1])]=[(int(a),float(b),c,bool(e)) for a,b,c,e in re.findall(r'(\d+)@([\d.]+)([yu])(e?)',m[2])]
    return o
