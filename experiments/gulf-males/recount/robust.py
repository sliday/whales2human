import sys; sys.path.insert(0,'.')
from core import *
from math import log
G={s:grid(s) for s in SITES}
d,ok=table(G); x=d[ok]; rng=np.random.default_rng(11)
u,Bf,A=weeks(x); obs=A.sum()/Bf.sum()
print('obs',obs)
# 1 interval by inverting the turning test: H0 after = rho*before
def pinv(u,Bf,A,rho,N=9999,seed=3):
    r=np.random.default_rng(seed); a=A/rho; df=a-Bf; nz=df[df!=0]; tot=(a+Bf).sum()
    S=r.integers(0,2,(N,len(nz)))*2-1; return (1+(np.abs(S@nz)>=abs(df.sum())-1e-9).sum())/(N+1)
def invert(u,Bf,A):
    g=np.exp(np.arange(log(.1),log(12),.01)); p=np.array([pinv(u,Bf,A,q,1999) for q in g]); k=g[p>.05]; return k.min(),k.max()
print('turning-test interval, all: %.3f %.3f'%invert(u,Bf,A))
for s in SITES:
    q=u//10000==SITES.index(s); print('  ',s,'%.3f %.3f'%invert(u[q],Bf[q],A[q]))
# jackknife / t on log ratio
n=len(u); jk=np.array([log((A.sum()-A[i])/(Bf.sum()-Bf[i])) for i in range(n)]); se=np.sqrt((n-1)/n*((jk-jk.mean())**2).sum()); print('jackknife se log ratio %.3f -> %.3f %.3f'%(se,obs*np.exp(-1.98*se),obs*np.exp(1.98*se)))
# longer blocks
for k in (2,4,8):
    y=x.copy(); y['w']=y['w']//k; show('blocks of %d weeks'%k,test(y))
y=x.copy(); y['w']=np.array([yr(i) for i in y['a']]); show('blocks = site-year',test(y))
# homogeneity GC v MC+DT
# 2 moved record: shift the small record against the episodes
def shift_table(k):
    R=[]
    for s in SITES:
        g=G[s]; rec=g['rec']; c=cs(rec); h=cs(g['small']&rec); N=g['n']
        q=x[x['s']==s]
        b0=q['a']-300+k; b1=q['a']-12+k; a0=q['b']+13+k; a1=a0+288
        v=(b0>=0)&(a1<N)
        b0,b1,a0,a1=b0[v],b1[v],a0[v],a1[v]; nb=c[b1]-c[b0]; na=c[a1]-c[a0]; o=(nb>=274)&(na>=274)
        R.append(np.column_stack([np.full(o.sum(),SITES.index(s)*10000)+q['w'][v][o],(h[b1]-h[b0])[o]/nb[o],(h[a1]-h[a0])[o]/na[o]]))
    return np.vstack(R)
res=[]
for k in range(-500*288,501*288,288):
    if abs(k)<30*288: continue
    t=shift_table(k)
    if len(t)<100: continue
    uu,inv=np.unique(t[:,0],return_inverse=True); b=np.bincount(inv,t[:,1]); a=np.bincount(inv,t[:,2])
    df=a-b; nz=df[df!=0]; S=rng.integers(0,2,(999,len(nz)))*2-1; p=(1+(np.abs(S@nz)>=abs(df.sum())-1e-9).sum())/1000
    W=rng.multinomial(len(uu),np.ones(len(uu))/len(uu),1000); r=(W@a)/(W@b); lo,hi=np.percentile(r,[2.5,97.5])
    res.append((k/288,len(t),len(uu),len(nz),a.sum()/b.sum(),lo,hi,p,(a.sum()+b.sum())/len(t)*12))
res=np.array(res); lr=np.log(res[:,4])
print('moved by >=30 days, >=100 episodes left:',len(res),'ways; episodes median',np.median(res[:,1]),'weeks that differ median',np.median(res[:,3]),'h/d',np.median(res[:,8]))
print(' ratio 2.5/50/97.5 %%: %s ; sd log %.3f; interval covers 1 in %.3f; p<=.05 in %.3f; mean half-width log %.3f'%(np.percentile(res[:,4],[2.5,50,97.5]).round(3),lr.std(),((res[:,5]<=1)&(res[:,6]>=1)).mean(),(res[:,7]<=.05).mean(),np.mean(np.log(res[:,6]/res[:,5])/2)))
q=res[:,1]>=150; print(' with >=150 episodes',q.sum(),'sd log %.3f'%lr[q].std(),'cover',((res[q,5]<=1)&(res[q,6]>=1)).mean())
# 3 what a true fall does: thin the after windows of moved worlds; how often is ratio's interval above
for f in (.893,.8,.7):
    pass
# 4 correlation between before and after inside a week, real v moved
c=lambda a,b:np.corrcoef(a,b)[0,1]
print('real corr before/after by week %.2f'%c(Bf,A))
for s in SITES:
    q=u//10000==SITES.index(s); print('  ',s,'corr %.2f'%c(Bf[q],A[q]))
