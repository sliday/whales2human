import sys; sys.path.insert(0,sys.argv[1])
from recount import *
X=prep(read_xlsx(sys.argv[1]+'/konrad.xlsx'))
def go(tag,draws=20000,full=False,**kw):
    d,allf=build(X,**kw); J=joints(d,**kw); K=keep_pairs(J)
    r=run(K,draws=draws); e=run(K,'earlier',draws=draws)
    show(tag+' | other',r); show(tag+' | earlier',e)
    return d,allf,J,K,r,e
d,allf,J,K,r,e=go('main',draws=100000)
print('fluke dives before leaving out',allf,'after',len(d),'whales',len({v['w'] for v in d}))
print('joint before step5',len(J),'pairs',len({frozenset((j['first'],j['second'])) for j in J}),'days',len({j['day'] for j in J}),'clusters',len({(j['day'],j['c']) for j in J}))
print('joint after',len(K),'pairs',r['npairs'],'days',r['ndays'],'clusters',len({(j['day'],j['c']) for j in K}),'slow check',slow_score(K),slow_score(K,'earlier'))
n=Counter();f=Counter()
for j in J: n[j['first']]+=1;n[j['second']]+=1;f[j['first']]+=1
for w,k in n.most_common():
    if k>=12:
        p=min(1,2*sum(math.comb(k,i) for i in range(max(f[w],k-f[w]),k+1))/2**k)
        ds=len({j['day'] for j in J if w in(j['first'],j['second'])})
        print(f'  whale {w}: {f[w]}/{k} = {100*f[w]/k:.1f}%  days {ds}  partners {len({frozenset((j["first"],j["second"])) for j in J if w in(j["first"],j["second"])})} two-sided binomial p {p:.3f}')
print('dt quantiles',np.percentile([j['dt'] for j in K],[0,10,25,50,75,90,100]))
print('sizes',Counter(j['size'] for j in K)); print('years',sorted(Counter(j['year'] for j in K).items()))
print('days/pair',Counter(Counter(p for p,_ in {(frozenset((j['first'],j['second'])),j['day']) for j in K}).values()))
print('draws where all are reversed: score same as real; tied forecasts:',)
P,D,W,N,_,_=arrays(K); F=((P[:,None]==P[None])&~np.eye(len(P),dtype=bool))@W; print(' tied joint dives',N[F==0].sum(),'of',N.sum())
print('fluke parts used',Counter(v['part'] for v in d).most_common())
print('UNID in J',sum('UNID' in(j['first'],j['second']) for j in J),'XX in K',sum(j['first'].startswith('XX') or j['second'].startswith('XX') for j in K))
if __name__=='__main__':
    go('part only F/FF',part='F'); go('male any M*',male='any'); go('UNID out',unid=False); go('part F, UNID out, M*',part='F',unid=False,male='any')
