"""Disjoint #2199 review of #1508 S07 predictions at equal budgets."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys
import numpy as np

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
w = runpy.run_path(str(here/'id_window.py'))
s = w['pinned'](here/'id_transfer_suppression.py','d56a5d68b21ca335137f5231ec23531ade3b2532f62b65f8bb4ab4774770cc2b')
a,m = s['a'],s['m']
h = w['pinned'](here/'id_bootstrap.py','7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9')
d = w['pinned'](here/'id_detector.py','a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59')
c = w['pinned'](here/'id_clutter.py','1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7')
m['verify'](root)
rows = m['load_rows'](root/m['S19A_NAME'])
m['clusters'](rows)
parts = a['segments'](root,rows)
allmarks = sorted((t,r['line'],k) for r in rows for k,t in enumerate(r['t']))
_,_,data,_,_,train,protected = w['prepare'](root,h,d,c)
assert len(train)==2062


def targets():
    seen,ref = {},[]
    for n,seg in enumerate(parts):
        marks = [(round((t-seg['s']/120000)*96000),i,j) for t,i,j in allmarks
                 if seg['s']<=t*120000<seg['end']]
        seg['times'] = np.array([b for b,_,_ in marks],dtype=int)
        for r in a['windows'](seg['x'],seg['times'],n,h,protected,seen):
            k = r['k']
            ids = [i for _,i,_ in marks[k:k+4]]
            pattern = h['label'](ids)
            if pattern:
                ref.append(dict(name=n,k=k,rows=ids,y=pattern))
    return ref,seen


def episodes(ref,gap):
    last,ids = {},{}
    for j,r in enumerate(ref):
        if not r['y']:
            continue
        key = r['name'],frozenset(r['rows'])
        if key not in last or r['k']-last[key][0]>gap:
            start = j
        else:
            start = last[key][1]
        last[key] = r['k'],start
        ids[j] = start
    return ids


def select(order):
    used = set()
    keep = []
    for i in order:
        indices = {(query[i]['name'],query[i]['k']+offset) for offset in range(4)}
        if not used.intersection(indices):
            used.update(indices)
            keep.append(i)
    quotas = Counter(query[i]['name'] for i in keep)
    winners = []
    for i in order:
        f = query[i]['name']
        if quotas[f]:
            winners.append(i)
            quotas[f] -= 1
    assert not any(quotas.values())
    return dict(all=order,disjoint=keep,file_rank=winners,global_rank=order[:len(keep)])


ref,seen = targets()
runs = {g:episodes(ref,g) for g in (3,1,2,10**6)}
assert len(ref)==116 and [len(set(v.values())) for v in runs.values()]==[45,80,47,45]
index = {(r['name'],r['k']):j for j,r in enumerate(ref)}
score_event,cutoff = w['event_fit'](data, sorted(data))
queries = {k:[] for k in s['ARMS']}
for n,seg in enumerate(parts):
    x = seg['x']
    times = d['detect'](x)
    z = score_event(c['describe'](x,times,d['SOS'])[0]) if len(times) else np.array([])
    for arm,peaks in zip(s['ARMS'],s['thin'](times[z>=cutoff])):
        links = s['align'](peaks,seg['times'])
        for r in a['windows'](x,peaks,n,h,protected,seen):
            seq = [links.get(i,-1) for i in range(r['k'],r['k']+4)]
            if seq==list(range(seq[0],seq[0]+4)):
                r['aligned'] = index.get((n,seq[0]))
            queries[arm].append(r)


def save(stem,rows):
    with (here/f'id-runtransfer-{stem}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def key(r):
    return dict(group=parts[r['name']]['cluster'],segment=r['name'],start=int(r['k']))


def expectation(order,kept,ids,local):
    from math import comb
    def pool(i):
        return query[i]['name'] if local else None
    size = Counter(pool(i) for i in order)
    quota = Counter(pool(i) for i in kept)
    counts = Counter((pool(i),ids[hits[i]]) for i in order if i in hits)
    return sum(1-comb(size[p]-k,quota[p])/comb(size[p],quota[p]) for (p,e),k in counts.items())


save('targets',[dict(**key(ref[j]),index=j,rows='+'.join(map(str,ref[j]['rows'])),
                     **{f'gap{g}':ids[j] for g,ids in runs.items()}) for j in runs[3]])
alerts = []
expected = {'forward':(890,62,235,56),'original':(1523,10,321,9),'reverse':(890,10,212,9)}
for arm in expected:
    query = queries[arm]
    prob = w['softmax'](np.stack([r['x'][:15] for r in train]),
                        np.array([r['y'] for r in train]),np.stack([r['x'][:15] for r in query]))
    pred = w['decisions'](prob,True)
    score = prob.max(axis=1)
    order = sorted(map(int,np.flatnonzero(pred)),key=lambda i:(-score[i],query[i]['name'],query[i]['k']))
    selected = select(order)
    paired = {i:r['aligned'] for i,r in enumerate(query) if r.get('aligned') is not None}
    hits = {i:j for i,j in paired.items() if pred[i]==ref[j]['y']}
    assert (len(query),len(paired),len(order),len(hits))==expected[arm]
    print(arm,'windows reachable alerts hits',*expected[arm])
    for m in ('file_rank','global_rank'):
        diff = set(selected[m])^set(selected['disjoint'])
        print(arm,m,'segments with different choices',len({query[i]['name'] for i in diff}),
              'replacements',len(diff)//2)
    alerts.extend(dict(arm=arm,**key(query[i]),pattern=('','ABAB','ABBA')[pred[i]],score=score[i],
                       target=hits.get(i,''),**{m:int(i in arr) for m,arr in selected.items()}) for i in order)
    print('arm gap subset rule targets alerts hits nonmatches recovered gained_vs_file lost_vs_file random_segment random_global')
    for gap,ids in runs.items():
        for g in [None]+list(range(6)):
            for keep in ([True] if g is None else [True,False]):
                subset = 'all' if g is None else ('only_' if keep else 'omit_')+str(g)
                def ok(r):
                    return g is None or (parts[r['name']]['cluster']==g)==keep
                choices = select([i for i in order if ok(query[i])])
                available = {v for j,v in ids.items() if ok(ref[j])}
                def recovered(arr):
                    return {ids[hits[i]] for i in arr if i in hits}
                control = recovered(choices['file_rank'])
                rand = [expectation(choices['all'],choices['disjoint'],ids,flag) for flag in (True,False)]
                for method,arr in choices.items():
                    n = sum(i in hits for i in arr)
                    got = recovered(arr)
                    print(arm,gap,subset,method,len(available),len(arr),n,len(arr)-n,len(got),
                          len(got-control),len(control-got),*(f'{v:.5f}' for v in rand))
save('alerts',alerts)
