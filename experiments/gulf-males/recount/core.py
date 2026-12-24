import numpy as np,datetime as D
B=D.datetime(2010,1,1)
Z=np.load('raw.npz')
SITES=('DT','GC','MC')
ts=lambda i:(B+D.timedelta(seconds=float(i)*300)).strftime('%Y-%m-%d %H:%M')
yr=lambda i:(B+D.timedelta(seconds=float(i)*300)).year
def grid(s,thr=150.,rnd=False):
    a=Z[s]; i=(a[:,0]/300).astype(int); n=i.max()+4000
    e=a[:,2].copy()
    if rnd: e=np.round(e)
    g={}
    def put(x): 
        r=np.zeros(n,bool); r[i]=x; return r
    g['rec']=put(np.nan_to_num(e,nan=-1)>=thr)
    g['has']=put(np.ones(len(i),bool))
    g['clk']=put(np.nan_to_num(a[:,1])>0)
    for k,c in (('small',3),('mid',4),('large',5)): g[k]=put(a[:,c]==1)
    g['n']=n
    return g
def episodes(flag,join=144):
    x=np.where(flag)[0]
    if not len(x): return []
    cut=np.where(np.diff(x)>join)[0]
    return [(int(p[0]),int(p[-1]),len(p)) for p in np.split(x,cut+1)]
def cs(x): return np.concatenate([[0],np.cumsum(x)])
def table(G,join=144,win=288,gap=12,need=.95,group='small',src='large',endshift=1,lo=None):
    """rows: site, first,last,nflags, week, share before, share after"""
    R=[]
    for s in SITES:
        g=G[s]; rec=g['rec']; c=cs(rec); h=cs(g[group]&rec)
        for a,b,k in episodes(g[src],join):
            b0,b1=a-gap-win,a-gap          # slots b0..b1-1
            a0=b+endshift+gap; a1=a0+win
            if b0<0: 
                nb=c[max(b1,0)]-c[0]; hb=h[max(b1,0)]
            else: nb=c[b1]-c[b0]; hb=h[b1]-h[b0]
            na=c[a1]-c[a0]; ha=h[a1]-h[a0]
            R.append((s,a,b,k,a//2016,nb/win,na/win,hb/nb if nb else np.nan,ha/na if na else np.nan))
    d=np.array(R,dtype=[('s','U2'),('a',int),('b',int),('k',int),('w',int),('cb',float),('ca',float),('hb',float),('ha',float)])
    ok=(d['cb']>=need-1e-9)&(d['ca']>=need-1e-9)
    return d,ok
def weeks(d):
    key=np.array([SITES.index(s)*10000 for s in d['s']])+d['w']
    u,inv=np.unique(key,return_inverse=True)
    A=np.bincount(inv,d['ha'],len(u)); Bf=np.bincount(inv,d['hb'],len(u))
    return u,Bf,A
def test(d,N=99999,seed=1,nb=20000,strat=False):
    u,Bf,A=weeks(d); rng=np.random.default_rng(seed)
    df=A-Bf; obs=abs(df.sum()); cnt=0; m=N; nz=df[df!=0]
    while m>0:
        q=min(m,20000); S=rng.integers(0,2,(q,len(nz)))*2-1
        cnt+=(np.abs(S@nz)>=obs-1e-9).sum(); m-=q
    p=(1+cnt)/(N+1)
    if strat:
        st=u//10000; W=np.zeros((nb,len(u)))
        for v in np.unique(st):
            j=np.where(st==v)[0]; W[:,j]=rng.multinomial(len(j),np.ones(len(j))/len(j),nb)
    else: W=rng.multinomial(len(u),np.ones(len(u))/len(u),nb)
    with np.errstate(all='ignore'): r=(W@A)/(W@Bf)
    ci=np.nanpercentile(r,[2.5,97.5]) if Bf.sum()>0 else (np.nan,np.nan)
    return dict(n=len(d),wk=len(u),wk2=int(((A+Bf)>0).sum()),nz=len(nz),b=d['hb'].mean()*24,a=d['ha'].mean()*24,r=A.sum()/Bf.sum() if Bf.sum() else np.nan,ci=ci,p=p)
def show(name,t): print('%-46s n=%3d wk=%3d (any %3d, differ %3d) before %.3f after %.3f h/d ratio %.3f [%.3f, %.3f] p=%.5f'%(name,t['n'],t['wk'],t['wk2'],t['nz'],t['b'],t['a'],t['r'],t['ci'][0],t['ci'][1],t['p']))
