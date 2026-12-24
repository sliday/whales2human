import sys; sys.path.insert(0,'.')
from core import *
from math import log
G={s:grid(s) for s in SITES}
for s in SITES:
    g=G[s]; g['un']=g['clk']&~g['mid']&~g['large']
d,ok=table(G); x=d[ok]; Y=lambda x:np.array([yr(i) for i in x['a']])
def flip(k,b,a,N=99999,seed=4):
    u,i=np.unique(k,return_inverse=True); df=np.bincount(i,a.astype(float))-np.bincount(i,b.astype(float)); nz=df[df!=0]; r=np.random.default_rng(seed)
    S=r.integers(0,2,(N,len(nz)))*2-1; return (1+(np.abs(S@nz)>=abs(df.sum())-1e-9).sum())/(N+1),len(nz),int((df>0).sum()),int((df<0).sum())
key=lambda x:np.array([SITES.index(s)*10000 for s in x['s']])+x['w']
print('ANY small flag right beside the episode (all episodes with recording there; and the 168)')
for w,nm in ((3,'15min'),(6,'30min'),(12,'1h'),(36,'3h'),(72,'6h')):
    for sub,z in (('all ep',d),('168',x)):
        o=np.array([G[r['s']]['rec'][r['a']-w:r['a']].mean()>=.95 and G[r['s']]['rec'][r['b']+1:r['b']+1+w].mean()>=.95 if w>=20 else G[r['s']]['rec'][r['a']-w:r['a']].all() and G[r['s']]['rec'][r['b']+1:r['b']+1+w].all() for r in z])
        y=z[o]; b=np.array([G[r['s']]['small'][r['a']-w:r['a']].any() for r in y]); a=np.array([G[r['s']]['small'][r['b']+1:r['b']+1+w].any() for r in y])
        print(nm,sub,'n',len(y),'before',b.sum(),'after',a.sum(),'only before',(b&~a).sum(),'only after',(a&~b).sum(),'p %.4f weeks %d (+%d -%d)'%flip(key(y),b,a),'|',{s:(int(b[y['s']==s].sum()),int(a[y['s']==s].sum()),int((y['s']==s).sum()),round(flip(key(y)[y['s']==s],b[y['s']==s],a[y['s']==s],9999)[0],4)) for s in SITES})
# strongest week/year removal of the first-hours finding
print('removal: 0-6 h, 1-7 h, 0-3 h; own coverage')
for gp,wi,nm in ((0,72,'0-6'),(12,72,'1-7'),(0,36,'0-3')):
    e,o=table(G,gap=gp,win=wi); y=e[o]
    for lab,q in (('GC',y['s']=='GC'),('>=2014',Y(y)>=2014),('>=2014 no GC2016',(Y(y)>=2014)&~((y['s']=='GC')&(Y(y)==2016))),('GC w/o 2016',(y['s']=='GC')&(Y(y)!=2016)),('all',y['s']!='')):
        v=y[q]; u,b,a=weeks(v); i=np.argsort(-abs(a-b)); show(nm+' '+lab,test(v,nb=3000)); 
        if len(u)>4:
            show('     minus top 1 week',test(v[~np.isin(key(v),u[i[:1]])],nb=3000)); show('     minus top 3 weeks',test(v[~np.isin(key(v),u[i[:3]])],nb=3000))
    v=y[y['s']=='GC'].copy(); v['w']//=4; show(nm+' GC, blocks of 4 weeks',test(v,nb=3000))
# reach: visits cut from the after windows of moved worlds
print('what falls are seen: moved episodes (>=30 d), whole visits cut')
rng=np.random.default_rng(8)
def visits(f):
    i=np.where(f)[0]; c=np.where(np.diff(i)>24)[0]; return i[np.r_[0,c+1]],i[np.r_[c,len(i)-1]]
V={s:visits(G[s]['small']&G[s]['rec']) for s in SITES}
def world(k,f,real=False):
    R=[]
    for s in SITES:
        g=G[s]; q=x[x['s']==s]; h0=g['small']&g['rec']; c=cs(g['rec']); N=g['n']
        for r in q:
            b0,b1,a0,a1=r['a']-300+k,r['a']-12+k,r['b']+13+k,r['b']+301+k
            if b0<0 or a1>=N: continue
            nb=c[b1]-c[b0]; na=c[a1]-c[a0]
            if nb<274 or na<274: continue
            seg=h0[a0:a1].copy()
            if f>0 and seg.any():
                i=np.where(seg)[0]; cc=np.where(np.diff(i)>24)[0]
                for p,q2 in zip(i[np.r_[0,cc+1]],i[np.r_[cc,len(i)-1]]):
                    if rng.random()<f: seg[p:q2+1]=False
            R.append((SITES.index(s)*10000+r['w'],h0[b0:b1].sum()/nb,seg.sum()/na))
    return np.array(R)
def pv(t,N=999):
    u,i=np.unique(t[:,0],return_inverse=True); b=np.bincount(i,t[:,1]); a=np.bincount(i,t[:,2]); df=a-b; nz=df[df!=0]
    S=rng.integers(0,2,(N,len(nz)))*2-1; return (1+(np.abs(S@nz)>=abs(df.sum())-1e-9).sum())/(N+1),a.sum()/b.sum()
print(' on the real 168 episodes, taken as a world without effect (ratio 1.063):')
for f in (.107,.2,.3,.5):
    q=np.array([pv(world(0,f)) for _ in range(300)]); print('  cut %.0f%%: mean ratio %.2f, sd log %.3f, p<=.05 in %.0f%%'%(100*f,q[:,1].mean(),np.log(q[:,1]).std(),100*(q[:,0]<=.05).mean()))
print('sites weighted equally')
rr={s:x[x['s']==s] for s in SITES}; W=[]
for _ in range(5000):
    m=[]
    for s in SITES:
        u,b,a=weeks(rr[s]); w=rng.multinomial(len(u),np.ones(len(u))/len(u)); m.append(log(max((w@a),1e-9)/max((w@b),1e-9)))
    W.append(m)
W=np.array(W); pt=[log(r['ha'].sum()/r['hb'].sum()) for r in rr.values()]
print(' geometric mean of 3 ratios %.3f [%.3f %.3f]'%(np.exp(np.mean(pt)),*np.exp(np.percentile(W.mean(1),[2.5,97.5])))); dd=W[:,1]-W[:,2]; print(' GC/MC ratio of ratios %.2f [%.2f %.2f]'%(np.exp(pt[1]-pt[2]),*np.exp(np.percentile(dd,[2.5,97.5]))))
