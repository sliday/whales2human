import sys; sys.path.insert(0,sys.argv[1])
from recount import *
import io,contextlib
X=prep(read_xlsx(sys.argv[1]+'/konrad.xlsx'))
D0,_=build(X); J0=joints(D0); K0=keep_pairs(J0)
def two(tag,J,draws=20000,refilter=True):
    K=keep_pairs(J) if refilter else J
    if len(K)<10: print(tag,'too few',len(K)); return
    show(tag+' |oth',run(K,draws=draws)); 
    show(tag+' |ear',run(K,'earlier',draws=draws))
print('== thresholds')
for kw in (dict(lo=1),dict(lo=5),dict(lo=10),dict(lo=20),dict(lo=30),dict(lo=60),dict(hi=20),dict(hi=60),dict(hi=600),dict(gap=60),dict(gap=300),dict(gap=600)):
    d,_=build(X,**kw); two(str(kw),joints(d,**kw))
print('== cluster size'); two('two whales only',[j for j in J0 if j['size']==2]); two('three or more',[j for j in J0 if j['size']>2])
# adjacent only / one per cluster / one per pair per day
seen=set();L=[]
for j in sorted(J0,key=lambda j:j['t']):
    k=(frozenset((j['first'],j['second'])),j['day'])
    if k not in seen: seen.add(k); L.append(j)
two('first joint dive of pair per day',L)
rng=np.random.default_rng(3); sc=[]; ps=[]
for _ in range(50):
    g={}
    for i in rng.permutation(len(K0)): g.setdefault((K0[i]['day'],K0[i]['c']),K0[i])
    r=run(keep_pairs(list(g.values())),draws=2000); sc.append(r['score']); ps.append(r['p'])
print('one random pair per cluster: score median %.1f, p median %.4f, p 90%% %.4f'%(100*np.median(sc),np.median(ps),np.quantile(ps,.9)))
print('== same dive twice')
g=defaultdict(list)
for v in D0: g[v['w'],v['day']].append(v['t'])
gaps=[b-a for L in g.values() for a,b in zip(sorted(L),sorted(L)[1:])]
print('gaps between dives of one whale on a day, minutes: hist',np.histogram(np.array(gaps)/60,[2,5,10,15,20,30,40,50,60,90,1000]))
g=defaultdict(list)
for j in K0: g[frozenset((j['first'],j['second'])),j['day']].append((j['t'],j['c'],j['first'],j['dt']))
print('pair repeats on a day',sum(len(v)-1 for v in g.values()),'within 20 min:',[v for v in g.values() if any(b[0]-a[0]<1200 for a,b in zip(sorted(v),sorted(v)[1:]))])
print('orgs per day',Counter(tuple(sorted(s)) for s in (lambda q:[q[d] for d in q])({d:{v['org'] for v in D0 if v['day']==d} for d in {v['day'] for v in D0}})))
print('== leave one whale out')
ws=sorted({w for j in K0 for w in(j['first'],j['second'])}); z=[]
for w in ws:
    K=keep_pairs([j for j in J0 if w not in(j['first'],j['second'])]); r=run(K,draws=5000); z.append((r['p'],r['score'],w,r['tot']))
for a in sorted(z,reverse=True)[:6]: print('  without %s score %.1f p %.4f n %d'%(a[2],100*a[1],a[0],a[3]))
for S in (['5562','5732'],['5562','5732','5726']): 
    two('without '+'+'.join(S),[j for j in J0 if not {j['first'],j['second']}&set(S)],draws=50000)
print('== units: connected groups of pairs')
par={w:w for w in ws}
def fd(a):
    while par[a]!=a:a=par[a]
    return a
for j in K0: par[fd(j['first'])]=fd(j['second'])
grp=defaultdict(set)
for w in ws: grp[fd(w)].add(w)
for G in sorted(grp.values(),key=len,reverse=True):
    n=sum(j['first'] in G for j in K0)
    if n>=20:
        two('group %s.. (%d whales) only'%(sorted(G)[0],len(G)),[j for j in J0 if j['first'] in G and j['second'] in G]); two('   without it',[j for j in J0 if not(j['first'] in G or j['second'] in G)])
    else: print('  small group',sorted(G),n)
print('== years')
for y in sorted({j['year'] for j in K0}): show('without %s'%y,run(keep_pairs([j for j in J0 if j['year']!=y]),draws=5000))
