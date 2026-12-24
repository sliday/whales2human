"""Does the tempo of 1+1+3 go with activity rather than direction? See plan-tempo.md. Then, after the score: at the surface against hanging below it.

  activity.py INPUTS         INPUTS holds retagged.csv and S06/, as for checks.py
"""
import csv,glob,os,sys; os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
import numpy as np; from collections import defaultdict,Counter; from scipy.io import loadmat; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from score import read,OPEN,HELD
I=sys.argv[1]; NAME={**OPEN,**HELD}
def movement(tag):
    m=loadmat(glob.glob(f"{I}/S06/sw??_{tag[2:]}prh*.mat")[0],variable_names=["p","Aw","fs"]); fs=float(m["fs"].ravel()[0]); p=np.nan_to_num(m["p"].ravel()); A=np.nan_to_num(m["Aw"]); n=int(len(p)/fs); i=np.minimum((np.arange(n+1)*fs).astype(int),len(p)-1); w=np.diff(i)
    g=np.add.reduceat(A,i[:-1],axis=0)/w[:,None]; u=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); turn=np.r_[0,np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1)))]; j=np.r_[0,np.linalg.norm(np.diff(A,axis=0),axis=1)]*fs
    return tag,np.add.reduceat(p,i[:-1])/w,turn,np.sqrt(np.add.reduceat(j**2,i[:-1])/w)
def moments():
    """tag, second, ln duration, own, speed, depth, ln turning, ln jerk"""
    codas,_,on=read(I); tags=[t for t in codas if t!="sw133b"]; out=[]
    with ProcessPoolExecutor(8) as p: M={m[0]:m[1:] for m in p.map(movement,tags)}
    for t in tags:
        p,turn,jerk=M[t]
        for s,d,n,k,own in codas[t]:
            q=int(s)
            if k=="1+1+3" and n==5 and on[t][0]+40<s<on[t][1]-20 and q+15<len(p): out.append((t,s,np.log(d),own,(p[q+15]-p[q-15])/30,p[q],np.log(turn[q-30:q].mean()+.3),np.log(jerk[q-30:q].mean()+.02)))
    return out
def pieces(C,level=True,who=None,least=2):
    """one tag a day; rows: encounter, tag, piece, ln duration, turning, jerk, ln depth, codas"""
    C=[c for c in C if (not level or abs(c[4])<.2) and (who is None or c[3]==who)]; n=Counter(c[0] for c in C); best={}
    for t in n: best[t[2:5]]=max(best.get(t[2:5],(0,"")),(n[t],t))
    g=defaultdict(list); [g[c[0],int(c[1]//300)].append(c) for c in C if best[c[0][2:5]][1]==c[0]]
    return [(NAME[t[2:5]],t,k,*np.mean([[c[2],c[6],c[7],np.log(max(c[5],0)+1)] for c in v],0),len(v)) for (t,k),v in sorted(g.items()) if len(v)>=least]
def groups(P,least=5):
    d=defaultdict(list); [d[p[1]].append(p[3:7]) for p in P]; return {t:np.array(v,float) for t,v in d.items() if len(v)>=least}
def partial(y,x,z):
    Z=np.column_stack([np.ones(len(z)),z]); r=lambda a:a-Z@np.linalg.lstsq(Z,a,rcond=None)[0]; a,b=r(y),r(x); return (a@b)/np.sqrt((a@a)*(b@b)+1e-12)
def score(G,col=1,depth=True): return np.average([partial(v[:,0],v[:,col],v[:,3] if depth else np.zeros(len(v))) for v in G.values()],weights=[len(v)-3 for v in G.values()])
def turned(G,r):
    o={}
    for t,v in G.items(): w=v.copy(); w[:,0]=np.roll(v[:,0],r.integers(len(v))); o[t]=w
    return o
def test(G,n=4999,seed=1,**k): r=np.random.default_rng(seed); s=score(G,**k); z=np.array([score(turned(G,r),**k) for _ in range(n)]); return s,(1+np.sum(z<=s+1e-12))/(n+1),np.quantile(z,(.025,.5,.975))
if __name__=="__main__":
    C=moments(); G=groups(pieces(C)); s,p,q=test(G); print(f"MAIN: correlation of duration with turning, depth out: {s:+.2f}, rotations {q[1]:+.2f} ({q[0]:+.2f} to {q[2]:+.2f}), one-sided p {p:.4f}"); print("READING:","AS PREDICTED" if p<=.05 else "AGAINST" if p>=.95 else "NOT SHOWN")
    print("by tag:",{t:f"{partial(v[:,0],v[:,1],v[:,3]):+.2f} ({len(v)})" for t,v in G.items()})
    print("\nreported, no verdict")
    for name,k in (("jerk, depth out",dict(col=2)),("turning, depth left in",dict(depth=False)),("jerk, depth left in",dict(col=2,depth=False))): s,p,q=test(G,1999,2,**k); print(f"  {name}: {s:+.2f}, p {p:.3f}")
    for who,name in ((True,"own codas"),(False,"codas of others")):
        g=groups(pieces(C,who=who)); 
        if g: s,p,q=test(g,1999,3); print(f"  {name}: {s:+.2f}, p {p:.3f}, {sum(map(len,g.values()))} pieces from {len(g)} tags")
    print("  leave one out:",{t:f"{score({k:v for k,v in G.items() if k!=t}):+.2f}" for t in G})
    d=np.array([[c[3],c[6]] for t in G for c in [(0,0,0,v[0],0,0,v[3]) for v in G[t]]]); print("  depth against duration, level pieces:",{t:f"{np.corrcoef(v[:,0],v[:,3])[0,1]:+.2f}" for t,v in G.items()})
    # does direction stay when activity is held? all moments, pieces by direction
    way=lambda v:0 if v>.4 else 1 if v<-.4 else 2 if abs(v)<.2 else 3; g=defaultdict(list); [g[c[0],int(c[1]//300),way(c[4])].append(c) for c in C if way(c[4])<3]
    R=[(t,w,*np.mean([[c[2],c[6],c[7],np.log(max(c[5],0)+1)] for c in v],0)) for (t,k,w),v in g.items() if len(v)>=2]; t=np.array([r[0] for r in R]); w=np.array([r[1] for r in R]); X=np.array([r[2:] for r in R]); T=np.column_stack([t==q for q in np.unique(t)]).astype(float)
    for name,extra in (("direction alone",[]),("with turning",[X[:,1]]),("with turning, jerk and depth",[X[:,1],X[:,2],X[:,3]])): A=np.column_stack([w==1,w==2,*extra,T]).astype(float); b=np.linalg.lstsq(A,X[:,0],rcond=None)[0]; print(f"  {name}: rising {np.exp(b[0])-1:+.0%}, level {np.exp(b[1])-1:+.0%} against sinking"+(f"; turning twice as fast {np.exp(b[2]*np.log(2))-1:+.0%}" if extra else ""))
    print("  mean turning, degrees a second:",{n:round(float(np.exp(X[w==k,1]).mean()-.3),1) for k,n in enumerate(("sinking","rising","level"))},"pieces",np.bincount(w))
    C=[c for c in C if abs(c[4])<.2]; print("\nAfter the score: level at the surface (under 4 m) against hanging at 8 to 25 m, five-minute pieces of two codas or more, all tags")
    for who,name in ((None,"all codas"),(True,"own"),(False,"others")):
        g=defaultdict(list)
        for c in C:
            z=0 if c[5]<4 else 1 if 8<=c[5]<=25 else None
            if z is not None and who in(None,c[3]): g[NAME[c[0][2:5]],c[0],z,int(c[1]//300)].append(c[2])
        e=sorted({k[0] for k in g}); D=[]; print(name)
        for q in e:
            v=[[np.mean(x) for k,x in g.items() if k[0]==q and k[2]==z and len(x)>=2] for z in (0,1)]
            if v[0] and v[1]: D.append(np.mean(v[1])-np.mean(v[0]))
            print(f"  {q:8s} surface "+(f"{np.exp(np.mean(v[0])):.2f} s ({len(v[0])})" if v[0] else "-")+"   hanging "+(f"{np.exp(np.mean(v[1])):.2f} s ({len(v[1])})" if v[1] else "-"))
        print(f"  hanging longer in {sum(x>0 for x in D)} of {len(D)} encounters, mean {np.exp(np.mean(D))-1:+.0%}")
