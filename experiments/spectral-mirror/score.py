"""python3 -I score.py OUT [--dev | --power]   OUT is written by measure.py. No flag: the frozen score on 2022-23. See plan.md."""
import pickle,re,sys
from collections import Counter,defaultdict
import numpy as np
def load(n): return pickle.load(open(f"{sys.argv[1]}/{n}.pkl","rb"))
def triples(R,maxw=15.,same=.05,diff=.10,snr=10):
    T=[]
    for rec,v in R.items():
        v=[c for c in v if c["rel"] and c["snr"]>=snr]; v.sort(key=lambda c:c["t"])
        for i,b1 in enumerate(v):
            nx=[c for c in v[i+1:] if abs(c["ipi"]-b1["ipi"])<diff]      # next coda that could be B
            if not nx or abs(nx[0]["ipi"]-b1["ipi"])>same: continue
            b2=nx[0]
            for a in v:
                if abs(a["ipi"]-b1["ipi"])>=diff and abs(a["ipi"]-b2["ipi"])>=diff and a["t"]>=b1["end"] and a["end"]<=b2["t"]:
                    w1,w2=a["t"]-b1["end"],b2["t"]-a["end"]
                    if w1<=maxw and w2<=maxw: T.append(dict(rec=rec,enc=re.sub(r"[a-z]$","",rec) if rec.startswith("CETI") else rec,b1=b1,a=a,b2=b2,w1=w1,w2=w2))
    m=Counter((t["rec"],t["b1"]["t"]) for t in T)
    for t in T: t["k"]=1/m[t["rec"],t["b1"]["t"]]
    return T
def parts(T,f):
    G=np.array([f(t["a"])-(f(t["b1"])+f(t["b2"]))/2 for t in T]); M=np.array([f(t["b2"])-f(t["b1"]) for t in T]); w=np.array([t["k"] for t in T])
    return (M*G).sum(1)*w,(G*G).sum(1)*w,np.array([(t["w1"]-t["w2"])/(t["w1"]+t["w2"]+1e-9) for t in T])
def est(num,den,asym,adj=True):
    """num = k*den + c*asym*den, weighted by 1/den"""
    if not adj: return num.sum()/den.sum()
    X=np.array([[den.sum(),(asym*den).sum()],[(asym*den).sum(),(asym**2*den).sum()]]); return np.linalg.solve(X,[num.sum(),(asym*num).sum()])[0]
def summary(T,f,adj=True,draws=4999,seed=1):
    num,den,asym=parts(T,f); enc=np.array([t["enc"] for t in T]); g=sorted(set(enc)); r=np.random.default_rng(seed); I=[np.flatnonzero(enc==e) for e in g]
    def boot():
        i=np.concatenate([I[q] for q in r.integers(len(g),size=len(g))]); 
        try: return est(num[i],den[i],asym[i],adj)
        except np.linalg.LinAlgError: return np.nan
    b=[boot() for _ in range(draws)]
    return est(num,den,asym,adj),np.nanpercentile(b,2.5),np.nanpercentile(b,97.5)
F=dict(spectrum=lambda c:c["s"],tilt=lambda c:np.array([c["s"][12:].mean()-c["s"][:12].mean()]),noise=lambda c:c["noise"])
def describe(T): 
    n=Counter(t["enc"] for t in T); return f"{len(T)} triples, {len(set((t['rec'],t['b1']['t']) for t in T))} pairs B1-B2, {len(n)} recordings, top {n.most_common(4)}"
def persistence(T,f):
    u=np.array([np.linalg.norm(f(t["b1"])-f(t["b2"])) for t in T]); v=np.array([np.linalg.norm(f(t["a"])-f(t["b2"])) for t in T]); return np.median(u),np.median(v),(u<v).mean()
def flipped(T,r,k=0.):
    """Every B1-B2 pair reversed by a coin, so the true direction is hidden; then B2 moved by k toward A."""
    flip={p:r.random()<.5 for p in sorted({(t["rec"],t["b1"]["t"]) for t in T})}; U=[]
    for t in T:
        b1,b2,w1,w2=(t["b2"],t["b1"],t["w2"],t["w1"]) if flip[t["rec"],t["b1"]["t"]] else (t["b1"],t["b2"],t["w1"],t["w2"])
        U.append(dict(t,b1=b1,b2=dict(b2,s=b2["s"]+k*(t["a"]["s"]-b1["s"])) if k else b2,w1=w1,w2=w2))
    return U
def reversal(T,f,draws=1999):
    r=np.random.default_rng(3); e=est(*parts(T,f)); return (1+sum(est(*parts(flipped(T,r),f))>=e for _ in range(draws)))/(draws+1)
def verdict(e,p):
    if e[1]>0 and p<.025: return "MOVES TOWARD THE OTHER WHALE"
    return "A SHIFT OF .2 EXCLUDED" if e[2]<.2 else "INCONCLUSIVE"
def show(label,T):
    print("\n"+label+":",describe(T)); u,v,q=persistence(T,F["spectrum"]); print(f"  distance B2 to own B1 {u:.1f} dB, A to B2 {v:.1f} dB, own nearer in {q:.2f}")
    for n,f in F.items():
        e=summary(T,f); p=reversal(T,f); print(f"  {n:9s} {e[0]:+.3f} [{e[1]:+.3f}, {e[2]:+.3f}] reversal p {p:.3f}"+("   "+verdict(e,p) if n=="spectrum" else ""))
if __name__=="__main__":
    if "--dev" in sys.argv: show("2018",triples(load("S04")))
    elif "--power" in sys.argv:
        T=triples(load("Remote")); r=np.random.default_rng(7)
        for k in (0,.1,.2,.3):
            n=Counter()
            for w in range(200):
                e=summary(flipped(T,r,k),F["spectrum"],draws=299,seed=w); n["lower>0"]+=e[1]>0; n["upper<.2"]+=e[2]<.2
            print("planted",k,{a:b/200 for a,b in n.items()})
    else: show("2022-23",triples(load("Remote")))
