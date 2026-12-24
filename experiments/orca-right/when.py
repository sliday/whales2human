"""After the score: when do the whales of 2009 to 2014 lie on a side? Usage: when.py DIR foraging_data.csv

Dives of the table are found in the record by their greatest depth, in order. kindet marks a catch by its movement, sc slow clicks,
bzsounds a buzz. Then the length of single spells on each side.
"""
import collections, csv, glob, itertools, sys

import numpy as np

S = sys.argv[1] + '/'
rows=collections.defaultdict(list)
for x in csv.DictReader(open(sys.argv[2])): rows[x['deployment'][2:]].append(x)
D=[]; ask=got=0
for f in sorted(glob.glob(S+'oo*.npz')):
    t=f.split('/oo')[1][:7]; m=np.load(f); z=m['p'].astype(float); r=np.degrees(m['roll'].astype(float)); q=np.degrees(m['pitch'].astype(float))
    d=np.diff(np.r_[0,(z>.5).astype(int),0]); a,b=np.flatnonzero(d==1),np.flatnonzero(d==-1); top=np.array([z[i:j].max() for i,j in zip(a,b)]); last=-1
    for x in rows[t]:
        g=float(x['maxdep'])
        if g<30: continue
        ask+=1; k=[i for i in range(last+1,len(a)) if abs(top[i]-g)<.3+.004*g]
        if not k: continue
        k=min(k,key=lambda i:abs((b[i]-a[i])/5-float(x['durwho']))); last=k; got+=1
        i=slice(a[k],b[k]); deep=z[i]>30; side=deep&(np.abs(r[i])>45)&(np.abs(r[i])<135); v=lambda c: x[c] not in('0','NA','')
        D.append((t,g,deep.sum()/5,side.sum()/5,(side&(r[i]<0)).sum()/5,v('kindet'),v('sc'),v('bzsounds'),(b[k]-a[k])/5))
print('deep dives of the table',ask,'found',got)
T=np.array([d[0] for d in D]); X=np.array([d[1:] for d in D],float)
for name,c in (('catch by movement (kindet)',4),('slow clicks (sc)',5),('buzz (bzsounds)',6)):
    for v in (1,0):
        k=X[:,c]==v; print(f"{name}={v}: {k.sum()} dives on {len(set(T[k]))} tags; depth {np.median(X[k,0]):.0f} m; on a side {100*X[k,2].sum()/X[k,1].sum():.0f}% of the time below 30 m; of that on the right {100*X[k,3].sum()/X[k,2].sum():.0f}%")
    # within tag: share of time on side, catch dives against others
    e=[]; h=[]
    for t in set(T):
        k=T==t; y=X[k]; a1,a0=y[y[:,c]==1],y[y[:,c]==0]
        if a1[:,1].sum()>60 and a0[:,1].sum()>60: e.append(a1[:,2].sum()/a1[:,1].sum()-a0[:,2].sum()/a0[:,1].sum())
        if a1[:,2].sum()>20 and a0[:,2].sum()>20: h.append(a1[:,3].sum()/a1[:,2].sum()-a0[:,3].sum()/a0[:,2].sum())
    fl=lambda u: np.mean([abs((np.array(s)*u).sum())>=abs(sum(u))-1e-12 for s in itertools.product((1,-1),repeat=len(u))]) if len(u)<16 else np.nan
    print(f"   within tags: on a side {100*np.mean(e):+.0f} points in such dives ({len(e)} tags, p {fl(np.array(e)):.3f}); right {100*np.mean(h):+.0f} points ({len(h)}, p {fl(np.array(h)):.3f})")
R, L = [], []
for f in sorted(glob.glob(S+'oo*.npz')):
    m=np.load(f); z=m['p'].astype(float); r=np.degrees(m['roll'].astype(float)); 
    for s,o in((-1,R),(1,L)):
        k=(z>30)&(s*r>45)&(s*r<135); d=np.diff(np.r_[0,k.astype(int),0]); o+=[(b-a)/5 for a,b in zip(np.flatnonzero(d==1),np.flatnonzero(d==-1))]
for w,o in(('right',R),('left',L)):
    o=np.array(o); o=o[o>=1]; print(w,'spells of 1 s and more',len(o),'median %.1f s, 90%% %.1f, longest %.0f; time in spells of 10 s+ %.0f%%'%(np.median(o),np.quantile(o,.9),o.max(),100*o[o>=10].sum()/o.sum()), 'total %.0f s'%o.sum(),'in 10 s+ %.0f s'%o[o>=10].sum(),'under 5 s %.0f s'%o[o<5].sum())
