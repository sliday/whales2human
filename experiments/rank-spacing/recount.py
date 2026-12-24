"""Recount of the main number from plan.md alone, by another agent (Claude Code), without reading score.py or check.py.

    python3 -I experiments/rank-spacing/recount.py
"""
import csv,numpy as np; from collections import defaultdict; from pathlib import Path
R=str(Path(__file__).resolve().parents[1]/"adeon")+"/"; H=dict(ble=868.,sav=790.,wil=460.,chb=401.,jax=317.,hat=291.,vac=212.); clip=lambda v:np.clip(v,-2.5,2.5)
def load(w,p,season):
    A=defaultdict(dict)
    for r in csv.DictReader(open(R+p)): A[r["recording"]][frozenset((int(r["whale_a"]),int(r["whale_b"])))]=float(r["degrees_apart"])
    T=defaultdict(lambda:defaultdict(dict)); M={}
    for r in csv.DictReader(open(R+w)):
        s,e,b,g,z=(float(r[k]) for k in ("speed","error","bearing","range","depth")); D=H[r["station_day"][:3]]; h=np.sqrt(max(g*g-(D-z)**2,0)); T[r["recording"]][int(r["whale"])][int(r["window"])]=(s,e,b,h,h*np.cos(b),h*np.sin(b)); M[r["recording"]]=(r["station_day"],int(r["windows"]))
    out=[]
    for rec,W in T.items():
        if len(W)<2: continue
        day,n=M[rec]; q=lambda b:np.array([-np.sin(b),np.cos(b)])
        for k in range(2,n-1,2):
            L,rh=2.16*np.eye(2),np.zeros(2); use=0
            for w in W.values():
                t=[w[i] for i in range(max(0,k-8),k) if i in w]
                if len(t)>=2:
                    use+=1; m=sum(np.outer(q(x[2]),q(x[2]))/(x[1]**2+.49) for x in t); v=sum(q(x[2])*x[0]/(x[1]**2+.49) for x in t); L=L+m/len(t); rh=rh+v/len(t)
            U=np.linalg.solve(L,rh)
            for B,w in W.items():
                p4=[w[i] for i in range(max(0,k-4),k) if i in w]; p8=[w[i] for i in range(max(0,k-8),k) if i in w]; f=[w[i] for i in (k,k+1) if i in w]
                if len(p4)<2 or len(f)<2: continue
                hB=np.median([x[3] for x in p4])
                if not 250<hB<=2800: continue
                pB=np.median([x[4] for x in p4]),np.median([x[5] for x in p4]); c=[]
                for a,wa in W.items():
                    if a==B or A[rec].get(frozenset((a,B)),0)<5: continue
                    pa=[wa[i] for i in range(max(0,k-4),k) if i in wa]
                    if len(pa)<2 or not 250<np.median([x[3] for x in pa])<=3500: continue
                    d=np.median([x[4] for x in pa])-pB[0],np.median([x[5] for x in pa])-pB[1]; r=np.hypot(*d)
                    if r>=10: c.append((r,a,d[0]/r,d[1]/r))
                if not c: continue
                r,a,nx,ny=min(c); b=p4[-1][2]; qb=q(b); err=np.sqrt(sum(x[1]**2 for x in f))/2
                out.append((season,day,rec,B,k,clip(np.mean([x[0] for x in f])),1/(err**2+.49),p4[-1][0],np.mean([x[0] for x in p8]),U@qb,r,qb@np.array([nx,ny])))
    return out
Q=load("heading-windows.csv","heading-pairs.csv","ADEON4")+load("season-windows.csv","season-pairs.csv","ADEON2"); s,day,rec=(np.array([q[i] for q in Q]) for i in (0,1,2)); y,w,v1,v8,g,d,al=(np.array([q[i] for q in Q],float) for i in range(5,12)); X=np.column_stack([np.ones(len(y)),v1,v8,g]); e=np.zeros(len(y))
e2=e.copy()  # e: one baseline fitted to both seasons together. e2: a baseline for each season, added after the review
for q in np.unique(day):
    for o,t in ((e,day!=q),(e2,(day!=q)&(s==s[day==q][0]))): Z=X[t]*w[t,None]; o[day==q]=y[day==q]-X[day==q]@np.linalg.solve(Z.T@X[t],Z.T@y[t])
def slope(m,e=e,seed=1,n=10000):
    u,i=np.unique(day[m],return_inverse=True); N=np.bincount(i,(w*e*al)[m]); D=np.bincount(i,(w*al**2)[m]); r=np.random.default_rng(seed); k=r.integers(len(u),size=(n,len(u))); b=N[k].sum(1)/D[k].sum(1); f=(r.choice((-1,1),(n,len(u)))*N).sum(1)/D.sum(); o=N.sum()/D.sum(); return o,np.quantile(b,(.025,.975)),(1+np.sum(abs(f)>=abs(o)-1e-12))/(n+1),len(u),int(m.sum()),(int((N>0).sum()),int((N<0).sum()))
near=d<900; print(len(y),"forecasts,",len(set(rec)),"recordings,",len(set(day)),"days; near",near.sum())
for c,x in (("one baseline for both seasons",e),("a baseline for each season",e2)):
  print(c)
  for n,m in (("near, both seasons",near),("  ADEON4",near&(s=="ADEON4")),("  ADEON2",near&(s=="ADEON2")),("wide",(d>=900)&(d<2200))): o=slope(m,x); print(f"{n:20s} {o[0]:+.4f} CI {o[1][0]:+.4f} to {o[1][1]:+.4f}, p {o[2]:.4f}, {o[3]} days, n {o[4]}, days +/- {o[5]}")
