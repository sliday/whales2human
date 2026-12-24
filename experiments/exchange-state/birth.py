"""Tempo of 1+1+3 at the birth of 8 July 2023. See plan-tempo.md.

  birth.py BIRTH.csv         the Haifa annotation table of S05
"""
import csv,hashlib,os,sys,numpy as np; from collections import defaultdict
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from checks import humps
assert hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()=="a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7","another version of the table"
S={277:-3070,278:-1758,279:-320,280:485,281:818,282:1185,283:1618,285:2332,292:9800}; T=np.array([.335,.325,.175,.165]); R=defaultdict(list); end={}
for r in csv.DictReader(open(sys.argv[1])):
    k=int(r["Recording"][-3:]); g=[float(r[f"ICI{i}"] or 0) if r[f"ICI{i}"] not in("NaN","") else 0 for i in range(1,40)]; g=[x for x in g if x>0]; t=float(r["TfS"]); end[k]=max(end.get(k,0),t+sum(g))
    if len(g)==4 and np.max(abs(np.array(g)/sum(g)-T))<=.06: R[k].append((t,sum(g)))
d=np.array([x[1] for k in sorted(R) for x in R[k]]); G,c,w=humps(d); print(len(d),"codas 1+1+3; two humps against one",round(G,1),"centres",c.round(2),"weights",w.round(2)); print("PART 1:","YES" if G>10 and c.min()<1.05<c.max() else "NO")
print("by recording: codas, median duration, share under 1.05 s"); 
for k in sorted(R): q=np.array([x[1] for x in R[k]]); print(f"  {k}: starts {'%+5d s'%S[k] if k in S else '   ?   '} {len(q):4d} {np.median(q):.2f} {np.mean(q<1.05):4.0%}")
B=6255; rng=np.random.default_rng(1); said=defaultdict(int); D=[]
def one():
    s=dict(S); mid=[286,287,288,289,290,291]; a=S[285]+end[285]; free=S[292]-a-sum(end[k] for k in mid); g=rng.dirichlet(np.ones(7))*free
    for k,x in zip(mid,g): s[k]=a+x; a=s[k]+end[k]
    a=S[292]+end[292]
    for k in (293,294): s[k]=a+rng.uniform(0,300); a=s[k]+end[k]
    t=np.array([s[k]+x[0] for k in R for x in R[k]]); f=np.array([x[1]<1.05 for k in R for x in R[k]]); m=(t>=B-3600)&(t<B+1800); t,f=t[m],f[m]; b=((t-(B-3600))//60).astype(int); n=np.bincount(b,minlength=90); y=np.bincount(b,f,minlength=90); have=np.flatnonzero(n)
    diff=lambda y,n:(y[60:].sum()/max(n[60:].sum(),1)-y[:60].sum()/max(n[:60].sum(),1))
    o=diff(y,n); z=[]
    for _ in range(499): j=np.roll(have,rng.integers(1,len(have))); Y,N=np.zeros(90),np.zeros(90); Y[have]=y[j]; N[have]=n[j]; z.append(diff(Y,N))
    p=(1+np.sum(np.array(z)>=o-1e-12))/500; return o,p,n[60:].sum(),n[:60].sum()
for _ in range(300): o,p,a,b=one(); D.append((o,p,a,b)); said["AS PREDICTED" if p<=.05 else "AGAINST" if p>=.95 else "UNDECIDED"]+=1
D=np.array(D); print("PART 2: fast share after 13:30 minus before",{q:round(float(np.quantile(D[:,0],q)),2) for q in (.05,.5,.95)},"p",{q:round(float(np.quantile(D[:,1],q)),3) for q in (.05,.5,.95)},"codas after / before",np.median(D[:,2:],0)); print({k:f"{v/300:.0%}" for k,v in said.items()}); top=max(said,key=said.get); print("READING:",top if said[top]>=270 and top!="UNDECIDED" else "UNDECIDED")
