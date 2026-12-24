"""Second finder, for long cuts (RULE2.md)."""
import json,sys,csv,numpy as np,soundfile as sf,pathlib
from multiprocessing import Pool
sys.path.insert(0,str(pathlib.Path(__file__).parent)); import finder as F, plant as P
def spectra(x,fs,t):
    n=int(fs*.01); hi=min(15000,.45*fs); e=np.geomspace(1200,hi,25); f=np.fft.rfftfreq(n*2,1/fs); O=[]
    for s in t:
        i=max(0,int((s-.003)*fs)); y=x[i:i+n]; y=np.r_[y,np.zeros(n-len(y))]; S=np.abs(np.fft.rfft(y*np.hanning(n),2*n))**2
        O.append([10*np.log10(S[(f>=a)&(f<b)].mean()+1e-14) if ((f>=a)&(f<b)).any() else 0 for a,b in zip(e,e[1:])])
    O=np.array(O); O-=O.mean(1,keepdims=True); O-=np.median(O,0); O-=O.mean(1,keepdims=True); return O/(np.linalg.norm(O,axis=1,keepdims=True)+1e-9)
def find(t,lv,Z,T):
    """all accepted runs with their likeness, best first, not overlapping"""
    C=[]
    for L in np.arange(lv.min(),lv.max(),3.):
        k=np.flatnonzero(lv>=L); u=t[k]; g=np.diff(u); n=len(k)
        for i in range(n-2):
            m=0
            for j in range(i+1,min(n,i+12)):
                m=max(m,g[j-1])
                if m>.4: break
                if j-i<2 or u[j]-u[i]<.12: continue
                a=g[i-1] if i else u[0]; b=g[j] if j<n-1 else T-u[-1]
                if a<2*m or b<2*m: continue
                q=k[i:j+1]
                if lv[q].std()>4: continue
                M=Z[q]@Z[q].T; C.append(((M.sum()-len(q))/(len(q)*(len(q)-1)),q))
    C.sort(key=lambda c:(-min(len(c[1]),5),-c[0])); return C
def choose(C,t,s):
    o=[]
    for r,q in C:
        if r>=s and all(t[q[-1]]<t[p[0]] or t[q[0]]>t[p[-1]] for _,p in o): o.append((r,q))
    return o
S=np.round(np.arange(0,1,.1),1)
def load(k,fs):
    x,_=sf.read(f'flac/{k}.flac'); x=x if x.ndim==1 else x[:,0]; return x-x.mean()
def ck(x,fs):
    b=F.bands(fs)[-1]; t,lv,_,T=F.clicks(x,fs,*b); return t,lv,spectra(x,fs,t),T
def one(a):
    k,fs,seed=a; rng=np.random.default_rng(seed); x=load(k,fs); t,lv,Z,T=ck(x,fs)
    if len(t)<5: return dict(id=k,dur=T,n=len(t),real=[0]*10,null=[0]*10,real4=[0]*10,null4=[0]*10,C=[],pl=[])
    C=find(t,lv,Z,T); cnt=lambda C,t,m:[sum(len(q)>=m for _,q in choose(C,t,s)) for s in S]
    nl=[];n4=[]
    for _ in range(6):
        g=np.diff(t); idx=np.arange(len(t)); gg=g.copy(); B=(t[:-1]//10).astype(int)
        for b in np.unique(B): w=np.flatnonzero(B==b); gg[w]=g[rng.permutation(w)]; idx[w]=rng.permutation(w)
        q=t[0]+np.r_[0,np.cumsum(gg)]; c=find(q,lv[idx],Z[idx],T); nl.append(cnt(c,q,3)); n4.append(cnt(c,q,4))
    pl=[]
    for m in range(4):   # planted, with level spread 2 dB and a fresh third of noise in every click
        g=np.array(PAT[rng.integers(len(PAT))]); db=(18,24)[m%2]; p=rng.uniform(2,T-3)+np.r_[0,np.cumsum(g)]; y=x.copy(); c0=P.click(fs,rng); bd=F.bands(fs)[-1]
        e=F.envelope(x,fs,*bd); md=np.median(e); pk=F.envelope(np.r_[np.zeros(fs//5),c0,np.zeros(fs//5)],fs,*bd).max()
        for s in p:
            c=c0+.33*rng.standard_normal(len(c0))*np.abs(c0); i=int(s*fs); y[i:i+len(c)]+=(10**((db+rng.normal(0,2))/20)*md/pk*c)[:len(y)-i]
        a_=ck(y,fs); cc=find(*a_); r=[]
        for s in S: r.append(any(len(q)>=3 and abs(len(q)-len(p))<=1 and a_[0][q[0]]>p[0]-.45 and a_[0][q[-1]]<p[-1]+.45 and np.mean([np.abs(p-u).min()<.01 for u in a_[0][q]])>.7 for _,q in choose(cc,a_[0],s)))
        pl.append([db,len(p),r])
    return dict(id=k,dur=T,n=len(t),real=cnt(C,t,3),real4=cnt(C,t,4),null=np.mean(nl,0).tolist(),null4=np.mean(n4,0).tolist(),pl=pl,C=[[round(float(r),3),np.round(t[q],3).tolist(),np.round(lv[q],1).tolist()] for r,q in choose(C,t,-1)] )
PAT=[]
for r in csv.DictReader(open('DominicaCodas.csv',encoding='utf-8-sig')):
    g=[float(r[f'ICI{i}']) for i in range(1,10)]; g=[v for v in g if v>0]
    if len(g)==int(r['nClicks'])-1>=2 and max(g)<=.4 and min(g)>.045: PAT.append(g)
if __name__=='__main__':
    fs={d['id']:d['fs'] for d in map(json.loads,open('scan.jsonl'))}; U=[r for r in csv.DictReader(open('uniq.csv')) if float(r['dur'])>=15 and int(r['clicks'])>=3]
    with Pool(int(sys.argv[1])) as p: R=list(p.imap_unordered(one,[(r['id'],fs[r['id']],i) for i,r in enumerate(U)]))
    json.dump(R,open('long.json','w')); print('cuts',len(R),'s',round(sum(r['dur'] for r in R)))
    for i,s in enumerate(S):
        f=lambda k:sum(r[k][i] for r in R); pl=lambda db:np.mean([p[2][i] for r in R for p in r['pl'] if p[0]==db])
        print('s',s,'real',f('real'),'null',round(f('null'),1),'| 4+ real',f('real4'),'null',round(f('null4'),1),'| planted found 18 dB',round(pl(18),2),'24 dB',round(pl(24),2))
