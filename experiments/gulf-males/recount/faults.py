import sys; sys.path.insert(0,'.')
from core import *
from collections import defaultdict
G={s:grid(s) for s in SITES}
print('by site-year: rec days, h/d clicks, small, mid, large, no label share of click slots, S&L slots, median clicks in click slots, share 1-click, large episodes')
for s in SITES:
    a=Z[s]; Y=np.array([(B+D.timedelta(seconds=float(t))).year for t in a[:,0]]); ep=np.array([yr(e[0]) for e in episodes(G[s]['large'])])
    c=np.nan_to_num(a[:,1]);f,m,l=(a[:,k]==1 for k in(3,4,5)); r=np.nan_to_num(a[:,2])>=150
    for y in np.unique(Y):
        q=(Y==y)&r; k=q&(c>0); n=q.sum()
        print(s,y,'%5.0f d clk %.2f S %.2f M %.2f L %.3f | nolab %.2f of clicks, S&L %d S&M %d M&L %d, med clicks %d, one-click %.3f, 2+clicks nolab median clicks %.0f, L median clicks %.0f, S med %.0f, ep %d'%(n/288,k.sum()/n*24,(f&q).sum()/n*24,(m&q).sum()/n*24,(l&q).sum()/n*24,(k&~f&~m&~l).sum()/max(k.sum(),1),(f&l&q).sum(),(f&m&q).sum(),(m&l&q).sum(),np.median(c[k]) if k.any() else 0,(c[k]==1).mean(),np.median(c[k&~f&~m&~l]) if (k&~f&~m&~l).any() else 0,np.median(c[l&q]) if (l&q).any() else 0,np.median(c[f&q]) if (f&q).any() else 0,(ep==y).sum()))
print('repeated stretches of counts')
for s in SITES:
    a=Z[s]; c=np.nan_to_num(a[:,1]).astype(int); seen=defaultdict(list); K=8
    for i in range(len(c)-K):
        w=c[i:i+K]
        if (w>3).all(): seen[tuple(w)].append(i)
    r=[v for v in seen.values() if len(v)>1]; print(s,len(r),[(ts(a[v[0],0]/300),ts(a[v[1],0]/300)) for v in r[:5]])
allc=defaultdict(set)
for s in SITES:
    c=np.nan_to_num(Z[s][:,1]).astype(int)
    for i in range(len(c)-6):
        w=c[i:i+6]
        if (w>10).all(): allc[tuple(w)].add(s)
print('between sites',sum(len(v)>1 for v in allc.values()))
print('data blocks (gap>1 day)')
for s in SITES:
    a=Z[s]; t=(a[:,0]/300).astype(int); cut=np.where(np.diff(t)>288)[0]; st=np.r_[0,cut+1]; en=np.r_[cut,len(t)-1]
    for i,j in zip(st,en): print(s,ts(t[i]),ts(t[j]),j-i+1,'missing inside %.3f'%(1-(j-i+1)/(t[j]-t[i]+1)))
print('first 10 slots where data start earlier than the table')
for s,d0 in (('GC','2011-09-23 0'),('MC','2011-09-21'),('DT','2012-05-27'),('GC','2016-07-20')):
    a=Z[s]; T=[ts(v/300) for v in a[:,0]]; i=next(k for k,v in enumerate(T) if v>=d0); 
    print(s,[(T[k][5:],a[k,1:6].tolist()) for k in range(i,i+14)])
    print('   first real 300s slot run', next(T[k] for k in range(i,len(T)) if (np.nan_to_num(a[k:k+12,2])>=300).all()))
print('large flags in odd places: distance to edge of data block <25h', )
d,ok=table(G)
print('gap pattern: time between gaps (h), DT/GC/MC 2012')
for s in SITES:
    a=Z[s]; t=(a[:,0]/300).astype(int); g=np.where(np.diff(t)>1)[0]; q=np.diff(t[g])/12; print(s,'median h between gaps',np.median(q),'pct',np.percentile(q,[10,25,75,90]).round(1),'n',len(g))
