import sys; sys.path.insert(0,'.')
from core import *
from math import comb
G={s:grid(s) for s in SITES}; d10=int((D.datetime(2016,7,20)-B).total_seconds()/300)
def K(s): g=G[s]; return np.where(g['large'],3,np.where(g['mid'],2,np.where(g['small'],1,0)))
def bn(k,n):
    k,n=int(k),int(n); return min(1,2*sum(comb(n,i) for i in range(max(k,n-k),n+1))/2**n) if n else 1
def order(s,lo,hi,off=0,gap=72):
    k=K(s); i=np.where((k==1)|(k==3))[0]; i=i[(i>=lo)&(i<hi)]; a,b=i[:-1],i[1:]; o=((b-a)<=gap)&(k[a]!=k[b]); a,b=a[o],b[o]
    same=((a-off)//288)==((b-off)//288); ls=k[a]==3
    return (ls&same).sum(),(~ls&same).sum(),(ls&~same).sum(),(~ls&~same).sum()
print('large->small and small->large, next label within 6 h (middle labels skipped)')
sets=[('GC10','GC',d10,10**9),('GC before','GC',0,d10),('MC','MC',0,10**9),('MC to 2013','MC',0,1461*288),('MC from 2014','MC',1461*288,10**9),('DT','DT',0,10**9)]
for nm,s,lo,hi in sets:
    v=order(s,lo,hi); print('  %-13s inside a UTC day L>S %3d S>L %3d (p %.3f) | across 00:00 L>S %d S>L %d'%(nm,v[0],v[1],bn(v[0],v[0]+v[1]),v[2],v[3]))
print('days holding both small and large: which comes first')
def first(s,lo,hi,off=0):
    k=K(s); r=[]
    for j in range((max(lo,0)-off)//288+1,(min(hi,len(k))-off)//288):
        v=k[j*288+off:(j+1)*288+off]; v=v[(v==1)|(v==3)]
        if len(v) and v.min()!=v.max(): r.append((v[0]==3,v[-1]==3))
    r=np.array(r,bool).reshape(-1,2); return len(r),(r[:,0]&~r[:,1]).sum(),(~r[:,0]&r[:,1]).sum(),(r[:,0]&r[:,1]).sum(),(~r[:,0]&~r[:,1]).sum()
for nm,s,lo,hi in sets:
    v=first(s,lo,hi); w=np.array([first(s,lo,hi,o) for o in range(12,288,12)]); print('  %-13s UTC day: n %d, L first S last %d, S first L last %d, L..L %d, S..S %d (p %.3f) | days begun at other hours, mean: n %.1f, L first %.1f, S first %.1f'%(nm,*v,bn(v[1],v[1]+v[2]),w[:,0].mean(),w[:,1].mean(),w[:,2].mean()))
print('GC10: excess in the first 0-6 h, split by whether both windows lie in the same UTC day as the episode edge')
d,o=table(G,gap=0,win=72); y=d[o]; y=y[(y['s']=='GC')&(y['a']>=d10)]
sb=(y['a']-72)//288==y['a']//288; sa=(y['b']+72)//288==y['b']//288
for nm,q in (('start: 6 h before in same day',sb),('start: 6 h before cross 00:00',~sb)): print('  ',nm,'n',q.sum(),'small before %.2f h/d'%(y['hb'][q].mean()*24))
for nm,q in (('end: 6 h after in same day',sa),('end: 6 h after cross 00:00',~sa)): print('  ',nm,'n',q.sum(),'small after %.2f h/d'%(y['ha'][q].mean()*24))
g=G['GC']; k=K('GC')
def part(cross):
    B0=[];A0=[]
    for r in y:
        i=np.arange(r['a']-72,r['a']); j=np.arange(r['b']+1,r['b']+73); qi=(i//288!=r['a']//288)==cross; qj=(j//288!=r['b']//288)==cross
        B0.append(((g['small']&g['rec'])[i[qi]].sum(),g['rec'][i[qi]].sum())); A0.append(((g['small']&g['rec'])[j[qj]].sum(),g['rec'][j[qj]].sum()))
    B0=np.array(B0);A0=np.array(A0); return B0.sum(0),A0.sum(0)
for c,nm in ((False,'slots on the same UTC day as the edge'),(True,'slots beyond 00:00')):
    b,a=part(c); print('   %s: before %d of %d = %.2f h/d, after %d of %d = %.2f h/d'%(nm,b[0],b[1],24*b[0]/b[1],a[0],a[1],24*a[0]/a[1]))
print('MC to 2013: L first minus S first, by hour the day begins'); print('  ',[int(first('MC',0,1461*288,o)[1]-first('MC',0,1461*288,o)[2]) for o in range(0,288,12)])
print('GC10 same'); print('  ',[int(first('GC',d10,10**9,o)[1]-first('GC',d10,10**9,o)[2]) for o in range(0,288,12)])
d,o=table(G); x=d[o]
for s in SITES:
    q=d['s']==s; print(s,'first large flag by hour, all',np.bincount(d['a'][q]%288//12,minlength=24).tolist(),'last',np.bincount(d['b'][q]%288//12,minlength=24).tolist())
q=(d['s']=='GC')&(d['a']>=d10); print('GC10 first',np.bincount(d['a'][q]%288//12,minlength=24).tolist(),'last',np.bincount(d['b'][q]%288//12,minlength=24).tolist())
f=x['a']%288; l=x['b']%288; z=x['s']=='MC'
for nm,w in (('MC all',z),('MC first flag 00-01',z&(f<12)),('MC last flag 23-24',z&(l>=276)),('MC neither',z&(f>=12)&(l<276)),('GC10 neither',(x['s']=='GC')&(x['a']>=d10)&(f>=12)&(l<276))): show(nm,test(x[w],N=19999,nb=4000))
