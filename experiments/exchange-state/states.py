"""What the tagged whales were doing, in 10 s windows, from depth and posture alone. No sound, no compass.

  states.py INPUTS --choose     forecast of a left-out encounter for 2 to 10 states (two minutes on twelve cores)
  states.py INPUTS --variants   the whole score again with 5 to 10 states
  states.py --windows FILE      situations.csv written out by window, the input of recount/recount.py
situations.csv is the table that was scored. The first version of this program broke ties between two labels in a window at random, so it cannot be rebuilt to the last window. --variants
shows that the score does not depend on it.
Deep dives (descent, bottom, ascent) come from ../behaviour-labels (@yesetsissenov, #1632). INPUTS/S06 holds the movement files.
"""
import os; os.environ.update(OPENBLAS_NUM_THREADS="1",OMP_NUM_THREADS="1")
import csv,glob,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from scipy.io import loadmat
from pathlib import Path
HERE=Path(__file__).resolve().parent; LABELS=HERE.parent/"behaviour-labels"; S06=str(Path(sys.argv[1])/"S06")+"/" if len(sys.argv)>1 else ""; W=10
ENC={"061":"061","090":"090+091","091":"090+091","133":"133+134","134":"133+134","078":"078","106":"106","103":"103","115":"115"}
TAGS=["sw15_061b","sw15_078a","sw15_078b","sw15_078c","sw15_090a","sw15_090b","sw15_091a","sw15_091b","sw16_103a","sw14_106a","sw14_106b","sw16_115b","sw16_133a","sw16_133b","sw16_134a"]
LAST=0; DEEP={"descent","bottom","ascent"}; NAMES=["depth","rise or sink","up or down speed, size","head up","posture change","jerk"]
B=defaultdict(list)
for r in csv.DictReader(open(LABELS/"bouts.csv")): B[r["tag"]].append((int(r["start_s"]),int(r["end_s"]),r["phase"],r["behaviour"]))
def movement(tag):
    m=loadmat(glob.glob(S06+tag+"prh*.mat")[0],variable_names=["p","A","Aw","pitch","fs"]); fs=float(m["fs"].ravel()[0]); p=m["p"].ravel(); A=m["Aw"]; n=int(len(p)/fs)
    i=np.minimum((np.arange(n+1)*fs).astype(int),len(p)-1); mean=lambda x: np.add.reduceat(x,i[:-1],axis=0)/np.diff(i).reshape(-1,*[1]*(x.ndim-1))
    ok=np.isfinite(A).all(1)&np.isfinite(p); p=np.where(np.isfinite(p),p,0); A=np.where(ok[:,None],A,0)
    j=np.r_[0,np.linalg.norm(np.diff(A,axis=0),axis=1)]*fs; g=mean(A); u=g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6); turn=np.r_[0,np.degrees(np.arccos(np.clip((u[1:]*u[:-1]).sum(1),-1,1)))]
    return dict(p=mean(p),jerk=np.sqrt(mean(j**2)),turn=turn,head=mean(np.sin(np.nan_to_num(m["pitch"].ravel()))),ok=mean(ok.astype(float))>.9,n=n)
def windows(tag):
    d=movement(tag); lab=np.full(d["n"],"",object); beh=lab.copy()
    for a,b,ph,be in B[tag]: lab[a:b]=ph; beh[a:b]=be
    k=d["n"]//W; r=lambda x:x[:k*W].reshape(k,W); P=r(d["p"]); v=np.gradient(d["p"]); 
    F=np.column_stack([np.log1p(np.maximum(P.mean(1),0)),np.clip(r(v).mean(1),-2.5,2.5),np.log(np.abs(r(v)).mean(1)+.02),r(d["head"]).mean(1),np.log(r(d["turn"]).mean(1)+.3),np.log(r(d["jerk"]).mean(1)+.02)])
    pick=lambda q:max(sorted(set(q),key=list(q).index,reverse=bool(LAST)),key=list(q).count); first=np.array([pick(q) for q in r(lab)]); b=np.array([pick(q) for q in r(beh)]); use=(first!="")&~np.isin(first,list(DEEP))&r(d["ok"]).all(1)
    return F,first,b,use,P.mean(1)
def runs(F,use):
    e=np.flatnonzero(np.diff(np.r_[0,use.astype(int),0])); return [(a,b) for a,b in zip(e[::2],e[1::2]) if b-a>=3]
def pad(X):
    T=max(map(len,X)); O=np.zeros((len(X),T,X[0].shape[1])); M=np.zeros((len(X),T),bool)
    for i,x in enumerate(X): O[i,:len(x)]=x; M[i,:len(x)]=True
    return O,M
def emit(O,M,mu,C):
    out=np.empty(O.shape[:2]+(len(mu),))
    for k in range(len(mu)):
        L=np.linalg.cholesky(C[k]); z=np.linalg.solve(L,(O-mu[k]).reshape(-1,O.shape[2]).T); out[...,k]=(-.5*(z**2).sum(0)-np.log(np.diag(L)).sum()-O.shape[2]/2*np.log(2*np.pi)).reshape(O.shape[:2])
    return np.where(M[...,None],out,0)
def fb(E,M,pi,A,back=True):
    N,T,K=E.shape; m=E.max(2); e=np.exp(E-m[...,None]); a=np.empty((N,T,K)); c=np.ones((N,T)); a[:,0]=pi*e[:,0]; c[:,0]=a[:,0].sum(1); a[:,0]/=c[:,0,None]
    for t in range(1,T):
        q=(a[:,t-1]@A)*e[:,t]; s=q.sum(1); c[:,t]=np.where(M[:,t],s,1); a[:,t]=np.where(M[:,t,None],q/s[:,None],a[:,t-1])
    ll=(np.log(c)+np.where(M,m,0)).sum(1)
    if not back: return ll
    b=np.ones((N,T,K)); X=np.zeros((K,K))
    for t in range(T-2,-1,-1):
        q=e[:,t+1]*b[:,t+1]/c[:,t+1,None]; b[:,t]=np.where(M[:,t+1,None],q@A.T,1); X+=np.einsum("ni,nj->ij",a[:,t]*M[:,t+1,None],q)*A
    return ll,a*b*M[...,None],X
def fit(X,K,seed,iters=60):
    r=np.random.default_rng(seed); O,M=pad(X); Z=O[M]; D=Z.shape[1]; c=Z[r.choice(len(Z),K,replace=False)]
    for _ in range(15):
        l=((Z[:,None]-c)**2).sum(2).argmin(1); c=np.array([Z[l==k].mean(0) if (l==k).sum()>5 else Z[r.integers(len(Z))] for k in range(K)])
    l=((Z[:,None]-c)**2).sum(2).argmin(1); mu=c; C=np.array([np.cov(Z[l==k].T)+.05*np.eye(D) if (l==k).sum()>20 else np.eye(D) for k in range(K)]); A=np.full((K,K),.05/max(K-1,1))+np.eye(K)*(.95-.05/max(K-1,1)); pi=np.ones(K)/K; old=-1e18
    for _ in range(iters):
        ll,g,x=fb(emit(O,M,mu,C),M,pi,A); w=g[M]; n=w.sum(0)+1e-9; mu=(w.T@Z)/n[:,None]; C=np.array([((Z-mu[k]).T*w[:,k])@(Z-mu[k])/n[k]+.01*np.eye(D) for k in range(K)]); A=(x+.5)/(x+.5).sum(1,keepdims=True); pi=(g[:,0].sum(0)+.5); pi/=pi.sum()
        if ll.sum()-old<.02*len(X): break
        old=ll.sum()
    return ll.sum(),(mu,C,A,pi)
def best(X,K,seeds=2): return max((fit(X,K,s) for s in range(seeds)),key=lambda q:q[0])[1]
def decode(X,th):
    O,M=pad(X); _,g,_=fb(emit(O,M,th[0],th[1]),M,th[3],th[2]); return [g[i,:len(x)].argmax(1) for i,x in enumerate(X)]
def everything():
    D={}
    with ProcessPoolExecutor(8) as p:
        for t,r in zip(TAGS,p.map(windows,TAGS)): D[t]=r
    return D
def loo(job):
    K,out,X,E=job; tr=[x for x,e in zip(X,E) if e!=out]; te=[x for x,e in zip(X,E) if e==out]; th=best(tr,K); O,M=pad(te); return K,out,fb(emit(O,M,th[0],th[1]),M,th[3],th[2],False).sum()/sum(map(len,te)),th
HELD=["sw15_085a","sw15_097a","sw15_100a","sw15_100b","sw14_119a","sw14_119b","sw14_114a","sw14_114b"]
def meaning(th,mu,sd):
    """Names from the state's own means: vertical speed beyond 0.12 m/s sinks or rises, a body within 37 degrees of upright and still rests, all else stays."""
    m=th[0]*sd+mu; return ["sinking_shallow" if q[1]>.12 else "rising_shallow" if q[1]<-.12 else "rest" if abs(q[3])>.8 else "stay" for q in m]
def situations(d,mu,sd,th):
    L=np.array(["deep_"+x if x in DEEP else "none" for x in d[1]],object); rr=runs(d[0],d[3]); names=meaning(th,mu,sd)
    if rr:
        for (a,b),s in zip(rr,decode([(d[0][a:b]-mu)/sd for a,b in rr],th)): L[a:b]=[names[k] for k in s]
    return L
def prepared(last):
    global LAST; LAST=last; D=everything(); al=np.concatenate([d[0][d[3]] for d in D.values()]); mu,sd=al.mean(0),al.std(0); X,E=[],[]
    for t,d in D.items():
        for a,b in runs(d[0],d[3]): X.append((d[0][a:b]-mu)/sd); E.append(ENC[t[5:8]])
    return D,mu,sd,X,E
def variant(job):
    """The whole score again with K states. A window with two labels for 5 s each takes the first or the last."""
    K,last=job; import score
    global LAST; LAST=last; D={t:windows(t) for t in TAGS+HELD if t!="sw16_133b"}; use=[t for t in TAGS if t in D]+["sw16_133b"]; D2=dict(D); D2["sw16_133b"]=windows("sw16_133b")
    al=np.concatenate([D2[t][0][D2[t][3]] for t in use]); mu,sd=al.mean(0),al.std(0); th=best([(D2[t][0][a:b]-mu)/sd for t in use for a,b in runs(D2[t][0],D2[t][3])],K,4)
    L={t:situations(d,mu,sd,th) for t,d in D.items()}; w={"sw"+t[5:]:[score.CLASS.get(x,-1) for x in v] for t,v in L.items()}; _,old,_=score.read(sys.argv[1])
    same=np.mean([a==b for t in w for a,b in zip(w[t],old[t])]); e,t,y,X=score.arrays(score.table(sys.argv[1],score.OPEN,True,w)); e2,t2,y2,X2=score.arrays(score.table(sys.argv[1],score.HELD,True,w)); Z=score.scaled(X,e); V=score.scaled(X2,e2)@score.rule(Z,y).T
    a=score.against(lambda q:score.ranked(score.left_out(Z,q,e),q,e),y,t,1,999); b=score.against(lambda q:score.ranked(V,q,e2),y2,t2,3,999); return f"{K:2d} states, {'last ' if last else 'first'} label on a tie: {same:.1%} of windows in the same class as situations.csv | open {a[0]:.0%} (p {a[4]:.3f}, n {len(y)}) | held out {b[0]:.0%} (p {b[4]:.3f}, down {(y2==0).sum()}, up {(y2==1).sum()}, shallow {(y2==2).sum()})"
def main():
    if sys.argv[1]=="--windows":
        with open(sys.argv[2],"w") as f:
            f.write("tag,window_start_s,situation\n")
            for r in csv.DictReader(open(HERE/"situations.csv")): f.writelines(f"sw{r['tag'][5:]},{s},{r['situation']}\n" for s in range(int(r["start_s"]),int(r["end_s"]),W))
        return
    G=range(2,11)
    if "--choose" in sys.argv:
        for last in (0,1):
            D,mu,sd,X,E=prepared(last); enc=sorted(set(E))
            with ProcessPoolExecutor(12) as p: R=list(p.map(loo,[(K,o,X,E) for K in G for o in enc]))
            L=np.array([[next(r[2] for r in R if r[0]==K and r[1]==o) for o in enc] for K in G]); top=L.mean(1).argmax(); se=(L-L[top]).std(1,ddof=1)/len(enc)**.5
            print("last" if last else "first","label on a tie:",", ".join(f"{K} {l.mean()-L[top].mean():+.2f}±{s:.2f}" for K,l,s in zip(G,L,se)),"| smallest within one error",next(K for K,l,s in zip(G,L,se) if l.mean()>=L[top].mean()-s),flush=True)
    else:
        with ProcessPoolExecutor(12) as p:
            for q in p.map(variant,[(K,last) for K in range(5,11) for last in (0,1)]): print(q,flush=True)
if __name__=="__main__": main()
