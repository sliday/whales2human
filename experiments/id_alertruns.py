"""Count disjoint #1480 alerts at fixed file and global review budgets."""
from collections import Counter
import csv
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import log_softmax

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
c = runpy.run_path(str(here/'id_clutter.py'))
h = c['pinned'](here/'id_bootstrap.py','7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9')
d = c['pinned'](here/'id_detector.py','a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59')


# #1472 predict restricted to TLS, returning the winning score too.
def predict(train, test):
    x = np.array([r["x"] for r in train])
    z = np.array([r["x"] for r in test])
    y = np.eye(3)[[r["y"] for r in train]]
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1
    x, z = (x-center)/sd, (z-center)/sd
    cols = h["FEATURES"]["TLS"]
    fit = np.c_[np.ones(len(x)), x[:, cols]]
    query = np.c_[np.ones(len(z)), z[:, cols]]

    def objective(theta):
        w = theta.reshape(-1, 3)
        logp = log_softmax(fit @ w, axis=1)
        loss = -(y*logp).sum() + .5*(w[1:]**2).sum()
        grad = fit.T @ (np.exp(logp)-y)
        grad[1:] += w[1:]
        return loss, grad.ravel()

    result = minimize(objective, np.zeros(3*fit.shape[1]), jac=True,
                      method="L-BFGS-B", options={"maxiter": 1000, "ftol": 1e-12})
    if not result.success:
        raise RuntimeError(result.message)
    p = np.exp(log_softmax(query @ result.x.reshape(-1, 3), axis=1))
    return np.where(p.max(axis=1) >= .8, p.argmax(axis=1), 0), p.max(axis=1)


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


train, _, audio, cuts, _ = h["load"](root, False)
ref, blocks, other, signals, lost = h["load"](root, True)
assert not (audio & other or cuts & signals or lost)
runs = {g:episodes(ref,g) for g in (3,1,2,10**6)}
assert [len(set(v.values())) for v in runs.values()]==[177,263,183,176]
files, raw, original, lengths = d["proposals"](root, h, cuts)
arms, groups = c["selections"](files, raw, blocks, d)
peaks = arms['learned']
query = c["assemble"](files, peaks, h, cuts)
pred,score = predict(train,query)
assert np.array_equal(pred,h['predict'](train,query)[:,2])
order = sorted(map(int,np.flatnonzero(pred)),key=lambda i:(-score[i],query[i]['name'],query[i]['k']))
assert (sum(map(len,peaks.values())),len(query),len(order))==(7922,4084,426)
selected = select(order)
aligned, reasons, paired = d["audit"](files, peaks, query, ref)
hits = {i:j for j,i in paired.items() if pred[i]==ref[j]['y']}
assert len(hits)==131


def save(stem,rows):
    with (here/f'id-alertruns-{stem}.csv').open('w') as f:
        out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def key(r):
    return dict(group=min(blocks[r['name']]),file=r['name'],start=int(r['k']))


save('targets',[dict(**key(ref[j]),index=j,rows='+'.join(map(str,ref[j]['rows'])),
                     **{f'gap{g}':ids[j] for g,ids in runs.items()}) for j in runs[3]])
save('alerts',[dict(**key(query[i]),pattern=('','ABAB','ABBA')[pred[i]],score=score[i],
                    target=hits.get(i,''),**{m:int(i in arr) for m,arr in selected.items()}) for i in order])

print('gap subset rule targets alerts hits nonmatches recovered gained_vs_file lost_vs_file')
for gap,ids in runs.items():
    for g in [None]+groups:
        for keep in ([True] if g is None else [True,False]):
            subset = 'all' if g is None else ('only_' if keep else 'omit_')+g
            def ok(r):
                return g is None or (min(blocks[r['name']])==g)==keep
            choices = select([i for i in order if ok(query[i])])
            targets = {v for j,v in ids.items() if ok(ref[j])}
            def recovered(arr):
                return {ids[hits[i]] for i in arr if i in hits}
            control = recovered(choices['file_rank'])
            for m,arr in choices.items():
                n = sum(i in hits for i in arr)
                got = recovered(arr)
                print(gap,subset,m,len(targets),len(arr),n,len(arr)-n,len(got),len(got-control),len(control-got))
