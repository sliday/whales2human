"""Four pauses versus four changes of heading and depth."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import loadmat
from social import audit, pose

def profile(m, start):
    h, z = [], []
    def point(lo):
        i, j = np.floor(np.array([lo, lo+1])*m['fs']).astype(int)
        return np.angle(np.exp(1j*m['head'][i:j]).mean()), np.median(m['p'][i:j])
    for k in range(4):
        t = start + k*6.25
        a, b = point(t), point(t+5.25)
        h.append(abs(np.angle(np.exp(1j*(a[0]-b[0])))))
        z.append(abs(a[1]-b[1]))
    return np.array([h,z])

def rows(path):
    d, _ = audit(path)
    d = d[(d.nClicks==5) & d.future.notna()]
    records = {}
    for tag, sub in d.groupby('Tag'):
        file, = path.glob('sw??_'+tag[2:]+'prh*.mat')
        m = loadmat(file, squeeze_me=True, variable_names=['head','pitch','p','fs'])
        r = []
        for x in sub.sort_values('TsTo',kind='stable').itertuples():
            if not np.isfinite(pose(m,x.TsTo,-25,-20)):
                continue
            motion = np.stack([profile(m,x.TsTo-25),profile(m,x.TsTo)])
            if np.isfinite(motion).all():
                r.append((x.TsTo,[x.ICI1,x.ICI2,x.ICI3,x.ICI4],motion))
        if r:
            records[tag] = r
    return records

def unit(x):
    y = x - x.mean(axis=-1,keepdims=True)
    s = np.linalg.norm(y,axis=-1,keepdims=True)
    return y / np.where(s==0,1,s)

def score(data, spacing):
    rng = np.random.default_rng(2001)
    groups, counts = {}, {}
    for tag, rows in sorted(data.items()):
        selected = []
        for row in rows:
            if not selected or row[0]-selected[-1][0]>=spacing:
                selected.append(row)
        counts[tag] = len(selected)
        if len(selected)<2:
            continue
        gaps = unit(np.array([x[1] for x in selected]))
        motion = unit(np.stack([x[2] for x in selected])).mean(axis=2)
        def pairings(g):
            return np.einsum('ic,ijc->j',g,motion)/len(g)
        # One value for each possible circular offset. Keep successive gaps together.
        pre = np.array([pairings(np.roll(gaps,k,axis=0)) for k in range(len(gaps))])
        draws = rng.integers(len(gaps),size=4999)
        all_scores = np.vstack([pre[0],pairings(gaps[:,::-1]),pre[draws]])
        groups.setdefault(tag[:-1],[]).append(all_scores)
    dates = {d:np.mean(v,axis=0) for d,v in groups.items()}
    daily_n = {d:sum(n for tag,n in counts.items() if tag[:-1]==d and n>=2) for d in dates}
    v = np.mean(list(dates.values()),axis=0)
    mx = v[2:].max(axis=1)
    biggest = max(daily_n,key=daily_n.get)
    reduced = np.mean([x for k,x in dates.items() if k!=biggest],axis=0)
    return dict(order=['past','future'], selected_by_tag=counts, scored=sum(daily_n.values()),
                daily_n=daily_n, daily={d:x[0].tolist() for d,x in dates.items()},
                means=v[0].tolist(), reversed=v[1].tolist(), null=v[2:].mean(axis=0).tolist(),
                excess=(v[0]-v[2:].mean(axis=0)).tolist(),
                p=[(1+int(np.sum(mx>=x-1e-12)))/5000 for x in v[0]],
                omit=biggest, reduced_excess=(reduced[0]-reduced[2:].mean(axis=0)).tolist())

if __name__=='__main__':
    data=rows(Path(sys.argv[1]))
    print(json.dumps(dict(spaced=score(data,50),all=score(data,0)),indent=2,allow_nan=False))
