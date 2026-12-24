"""Check of a comment by @abarsegov on #1895, written from the comment: does the duration of another whale's finished 1+1+3 improve a forecast of the
wearer's vertical speed in the next 30 s, beyond depth and recent movement?

  forecast.py INPUTS         as for checks.py
"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from activity import *
if __name__=="__main__":
    codas,_,on=read(I); tags=[t for t in codas if t!="sw133b"]
    with ProcessPoolExecutor(8) as p: M={m[0]:m[1] for m in p.map(movement,tags)}
    best={}
    for t in tags: n=sum(k=="1+1+3" and not own for _,_,_,k,own in codas[t]); best[t[2:5]]=max(best.get(t[2:5],(0,"")),(n,t))
    for gap in (60,0):
        Q=[]
        for _,t in best.values():
            p=M[t]; last=-1e9
            for s,d,n,k,own in sorted(codas[t]):
                e=int(np.ceil(s+d))
                if k!="1+1+3" or n!=5 or own or e-last<gap or s<on[t][0]+80 or e+30>=min(len(p),on[t][1]): continue
                v=lambda a,b:(p[b]-p[a])/(b-a); Q.append((NAME[t[2:5]],v(e,e+30),v(e-15,e),v(e-30,e-15),v(e-60,e-30),np.log(p[e]+1 if p[e]>0 else 1),np.log(d),v(e-30,e))); last=e
        n=Counter(q[0] for q in Q); Q=[q for q in Q if n[q[0]]>=5]; e=np.array([q[0] for q in Q]); A=np.array([q[1:] for q in Q],float); y=A[:,0]; B=np.column_stack([np.ones(len(A)),A[:,1:5]]); E={}
        for name,X in (("depth and recent movement",B),("the same and duration",np.column_stack([B,A[:,5]]))):
            h=np.zeros(len(y))
            for q in np.unique(e): m=e==q; w=1/np.array([np.sum(e[~m]==x) for x in e[~m]])**.5; b=np.linalg.lstsq(X[~m]*w[:,None],y[~m]*w,rcond=None)[0]; h[m]=X[m]@b
            E[name]=abs(y-h)
        E["last 15 s carried on"]=abs(y-A[:,1]); g=lambda v:np.mean([v[e==q].mean() for q in np.unique(e)]); a=g(E["depth and recent movement"])
        print(f"decisions at least {gap} s apart: {len(y)} from {len(np.unique(e))} encounters"); [print(f"   {k:28s} mean absolute error {g(v):.4f} m/s ({1-g(v)/a:+.1%})") for k,v in E.items()]
        print("   duration helps in",sum(E["the same and duration"][e==q].mean()<E["depth and recent movement"][e==q].mean() for q in np.unique(e)),"of",len(np.unique(e)),"encounters; correlation of duration with speed before / after, inside encounters:",*[round(float(np.mean([np.corrcoef(A[e==q,5],A[e==q,c])[0,1] for q in np.unique(e)])),2) for c in (6,0)])
