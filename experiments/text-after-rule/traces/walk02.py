# start from the reader's program of plan 2 and walk to the published number
import sys, types
import numpy as np
src=open(sys.argv[1]+"/calc.py").read(); data=sys.argv[2]
def load(edits):
    s=src
    for a,b in edits: assert a in s,a; s=s.replace(a,b)
    sys.argv=["calc.py",data]; m=types.ModuleType("m"); m.__file__=sys.argv0; exec(s.split("if __name__ ==")[0],m.__dict__); return m
sys.argv0=sys.argv[1]+"/calc.py"
GAP=("near = ((g1 > s - 20) & (g0 < s + W + 20)).any()","near = ((g0 >= s - 20) & (g0 < s + W + 20)).any()")
ORD=("butter(4, 0.08","butter(2, 0.08")
def go(name,edits,halves=False,place="place",r40=True,trust=None):
    m=load(edits); raw={t:m.windows(t) for t in m.TAGS}
    tags=[t for t in m.TAGS if raw[t][1]['kept']>=(40 if r40 else 20)]
    sel={t:s for t in tags if (s:=m.select(raw[t][0],20,halves)) is not None}
    r=m.analyse(sel,place=place)
    print(f"{name:40s} tags {r['tags']} dates {r['dates']} windows {r['windows']} trust {r['trust']:.3f} raw {r['raw']:+.4f} slope {r['slope']:+.4f} ({r['lo']:+.3f} to {r['hi']:+.3f})",flush=True)
go("reader",[])
go("gap by its first click",[GAP])
go(" + speed limits for the halves",[GAP],halves=True)
go(" + place in the bottom part",[GAP],halves=True,place="placeb")
go(" + order 2",[GAP,ORD],halves=True,place="placeb")
go(" + tags from 20",[GAP,ORD],halves=True,place="placeb",r40=False)
