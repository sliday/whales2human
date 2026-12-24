"""Independent recount for dive_phase_session.py, using explicit row loops.

python -I experiments/dive_phase_session_check.py mtab.Rd Supplementary_data.Rdata
"""
import hashlib
import math
import random
import sys
import warnings
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import rdata

PIN = ["966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
       "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"]
DATES = [("2005-07-18", ["sw05_199a", "sw05_199b", "sw05_199c"]),
         ("2017-07-01", ["sw17_182a", "sw17_182b"]),
         ("2017-07-05", ["sw17_186a", "sw17_186b"]),
         ("2019-08-29", ["sw19_241a", "sw19_241b"]),
         ("2019-09-02", ["sw19_244a", "sw19_245a"]),
         ("2019-09-12", ["sw19_254a", "sw19_255b", "sw19_255c"]),
         ("2019-09-16", ["sw19_259a", "sw19_259b"])]


def read(paths):
    data, episodes = {}, {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        old = rdata.conversion.convert(rdata.parser.parse_file(paths[0]))
        new = rdata.conversion.convert(rdata.parser.parse_file(paths[1]))
    for source, d in enumerate((old, new)):
        m = d["mtab"]
        if source == 0:
            ids = m["Tag_ID"].astype(str).to_numpy(); t=m["Start_UTC"].to_numpy(float)
            z=m["depth_first"].to_numpy(float); labels=m["Session"].astype(str).to_numpy()
            mask=labels=="Baseline"
        else:
            ids=m["ind"].astype(str).to_numpy(); t=m["datetime"].to_numpy(float)
            z=m["depth_first"].to_numpy(float); mask=np.asarray(d["fitBool_baseline"]).astype(bool)
            labels=np.where(mask,"Baseline","Outside")
        for name in set(ids):
            ix=sorted((i for i,x in enumerate(ids) if x==name),key=lambda i:t[i])
            rows=[(float(t[i]), None if math.isnan(float(z[i])) else float(z[i]), bool(mask[i])) for i in ix]
            data[name]=rows
            eid=-1; prev=None; prevlabel=None; ep={}
            for row,i in zip(rows,ix):
                label=labels[i]
                if row[2]:
                    if prev is None or abs(row[0]-prev-60)>0.5 or label!=prevlabel: eid+=1
                    ep[row[0]]=eid
                else: ep[row[0]]=-1
                prev=row[0]; prevlabel=label
            episodes[name]=ep
    return data,episodes


def dives(rows):
    found=[]; i=1
    while i<len(rows):
        if rows[i][1] is not None and rows[i][1]>=20 and rows[i-1][1] is not None and rows[i-1][1]<20:
            j=i
            while j+1<len(rows) and rows[j+1][1] is not None and rows[j+1][1]>=20: j+=1
            found.append((i,j-i+1)); i=j+1
        else: i+=1
    return found


def caller_state(a, aruns, u):
    ref=None
    for first,length in aruns:
        start=a[first][0]
        if start<=u+1e-6 and (length>=10 or start+60*length>u+1e-6): ref=(start,first)
    if ref is None: return None
    known=[f for f,n in aruns if n>=10 and a[f][0]+600<=u+1e-6]
    if len(known)<2: return None
    gaps=[(a[b][0]-a[x][0])/60 for x,b in zip(known,known[1:])][-3:]
    period=sorted(gaps)[len(gaps)//2] if len(gaps)%2 else sum(sorted(gaps)[len(gaps)//2-1:len(gaps)//2+1])/2
    lag=(u-ref[0])/60
    if lag>1.5*period+1e-6 or not (a[0][0]-1e-6<=u<a[-1][0]+60+1e-6): return None
    return lag,period,ref[1],known


def make_rows(data,eps):
    result=[]
    for di,(_,members) in enumerate(DATES):
        for b in members:
            br=data[b]; bd=[f for f,n in dives(br) if n>=10]
            cycles=[(br[y][0]-br[x][0])/60 for x,y in zip(bd,bd[1:])]
            for a in members:
                if a==b: continue
                ar=data[a]; aruns=dives(ar)
                for n,cycle in enumerate(cycles):
                    if n<2 or any(r[1] is None for r in br[bd[n-2]:bd[n+1]]): continue
                    u=br[bd[n]][0]; state=caller_state(ar,aruns,u)
                    if state is None: continue
                    lag,period,ref,known=state
                    if not (all(x[2] for x in br[bd[n]:bd[n+1]]) and ar[ref][2]): continue
                    own=sorted(cycles[max(0,n-3):n]); own=own[len(own)//2] if len(own)%2 else sum(own[len(own)//2-1:len(own)//2+1])/2
                    bidx=bd[max(0,n-3):n+2]
                    bids=[eps[b].get(br[q][0],-1) for q in bidx]
                    used=known[-min(4,len(known)):]
                    aidx=used+[ref]
                    aids=[eps[a].get(ar[q][0],-1) for q in aidx]
                    reason=[]
                    if not bids or bids[0]<0 or len(set(bids))!=1: reason.append("B")
                    if not aids or aids[0]<0 or len(set(aids))!=1: reason.append("A")
                    result.append(dict(date=di,a=a,b=b,u=u,y=cycle-own,p=2*math.pi*lag/period,
                                       key=(di,b,u),core=not reason,why="/".join(reason),ep=(a,aids[0] if aids else -1)))
    return result


def solve3(m,v):
    a=[list(r)+[x] for r,x in zip(m,v)]
    for c in range(3):
        q=max(range(c,3),key=lambda r:abs(a[r][c])); a[c],a[q]=a[q],a[c]
        for r in range(c+1,3):
            f=a[r][c]/a[c][c]
            for k in range(c,4): a[r][k]-=f*a[c][k]
    x=[0.0]*3
    for c in (2,1,0): x[c]=(a[c][3]-sum(a[c][j]*x[j] for j in range(c+1,3)))/a[c][c]
    return x


def evaluate(rows, phases=None):
    # Allocate a date's mass across cycles, then share each cycle among
    # its callers. Check the invariant before fitting any folds.
    cycles = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(rows):
        cycles[r['date']][(r['b'], r['u'])].append(i)
    weights = [0.0] * len(rows)
    for by_cycle in cycles.values():
        mass = 1 / (len(cycles) * len(by_cycle))
        for indices in by_cycle.values():
            for i in indices:
                weights[i] = mass / len(indices)
    p=[r['p'] for r in rows] if phases is None else list(phases)
    out={}
    for d in sorted(cycles):
        train=[i for i,r in enumerate(rows) if r['date']!=d]
        test=[i for i,r in enumerate(rows) if r['date']==d]
        if not math.isclose(sum(weights[i] for i in test), 1 / len(cycles)):
            raise ValueError("unequal total weight by date")
        fs=[(1,math.sin(p[i]),math.cos(p[i])) for i in train]
        gram=[[sum(weights[i]*f[a]*f[b] for i,f in zip(train,fs)) for b in range(3)] for a in range(3)]
        rhs=[sum(weights[i]*fs[j][a]*rows[i]['y'] for j,i in enumerate(train)) for a in range(3)]
        coef=solve3(gram,rhs)
        mean=sum(weights[i]*rows[i]['y'] for i in train)/sum(weights[i] for i in train)
        e0=sum(weights[i]*(rows[i]['y']-mean)**2 for i in test)
        e1=sum(weights[i]*(rows[i]['y']-sum(coef[j]*v for j,v in enumerate((1,math.sin(p[i]),math.cos(p[i])))))**2 for i in test)
        nc=len(set(rows[i]['key'] for i in test))
        out[d]=(e0,e1,1-e1/e0 if e0 else float('nan'),nc)
    good=[v[2] for v in out.values() if v[3]>=8 and math.isfinite(v[2])]
    return out, (sum(good)/len(good) if good else float('nan'))


def main():
    paths=[Path(x) for x in sys.argv[1:3]]
    for path,pin in zip(paths,PIN):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=pin: raise ValueError("source hash mismatch")
    data,eps=read(paths); rows=make_rows(data,eps); core=[r for r in rows if r['core']]
    print("independent original cases",len(rows),"distinct B cycles",len(set(r['key'] for r in rows)))
    print("independent episode-core",len(core),"distinct B cycles",len(set(r['key'] for r in core)),"boundary reasons",dict(Counter(r['why'] for r in rows if not r['core'])))
    out,obs=evaluate(core)
    print("date cases/cycles/skill/e0/e1")
    for d,v in out.items(): print(DATES[d][0],sum(r['date']==d for r in core),v[3],f"{v[2]:+.9f}",f"{v[0]:.9f}",f"{v[1]:.9f}")
    for d, v in out.items():
        if v[3] >= 8:
            _, deleted = evaluate([r for r in core if r['date'] != d])
            print("omitting", DATES[d][0], "skill", f"{deleted:+.9f}")
    rng=np.random.default_rng(20261223); groups=defaultdict(list)
    for i,r in enumerate(core): groups[(r['date'],r['a'],r['b'],r['ep'])].append(i)
    null=[]; base=np.array([r['p'] for r in core])
    for _ in range(199):
        q=base.copy()
        for key in sorted(groups):
            ix=groups[key]
            if len(ix)>1: q[ix]=np.roll([base[i] for i in ix],int(rng.integers(1,len(ix))))
        null.append(evaluate(core,q)[1])
    for draw, skill in enumerate(null, 1):
        print("rotation", draw, f"{skill:+.9f}")
    exceed=sum(x>=obs-1e-12 for x in null)
    tail=(1+exceed)/200
    print("independent rotations",len(null),"observed",f"{obs:+.9f}","at least observed",exceed,"add-one",f"{tail:.6f}","p95",f"{np.nanpercentile(null,95):+.9f}")

if __name__=='__main__': main()
