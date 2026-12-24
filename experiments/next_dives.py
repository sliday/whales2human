"""T-2004. UTC milliseconds. Run with the S160W Rdata path."""
import hashlib
import sys
from bisect import bisect_right
from collections import Counter, namedtuple
from math import isfinite
from pathlib import Path

import numpy as np
import pandas as pd
import rdata

M = 60000
PAIRS = [('241a','241b'), ('244a','245a'), ('255b','255c'), ('259a','259b')]
DOUBLES = [('248a','248b'), ('250a','250b')]
Row = namedtuple('Row', 'z n cue base')


def load(path):
    digest = Path(__file__).with_name('pressure-time.sha256').read_text().split()[0]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError('S160W digest mismatch')
    data = rdata.read_rda(path)
    table = data['mtab'].assign(base=data['fitBool_baseline'])
    tags = {}
    for name in sum(PAIRS + DOUBLES, ()):
        sub = table[table.ind == 'sw19_' + name]
        fields = ['datetime','depth_first','fluken','BUZZ_pres','base']
        rows = sorted((round(t*1000), Row(*v)) for t,*v in
                      sub[fields].to_numpy(float, na_value=np.nan))
        tags[name] = dict(rows)
        assert rows and len(tags[name]) == len(rows)
    return tags


def deep(r):
    return r and isfinite(r.z) and r.z >= 20


def valid(r):
    return r and isfinite(r.z) and isfinite(r.n) and r.n >= 0


def retrace(tag, t, baseline=True):
    a,b,c = (tag.get(t+i*M) for i in range(3))
    if not (valid(a) and valid(b) and c and isfinite(c.z)):
        return
    if baseline and not (a.base == b.base == 1):
        return
    x,y = b.z-a.z, c.z-b.z
    return min(abs(x), abs(y)) if x*y < 0 and min(a.n,b.n) > 0 else 0.


def agreement(a,b):
    times = list(b)
    scores = []
    for t in a:
        i = bisect_right(times,t)
        u = min(times[max(0,i-1):i+1], key=lambda s: abs(s-t))
        if abs(u-t) <= M/2 and deep(a[t]) and deep(b[u]):
            pair = retrace(a,t,False), retrace(b,u,False)
            if None not in pair:
                scores.append(pair)
    x,y = np.array(scores).T
    diff = abs(x-y)
    print(len(a), len(x), 'both/either', sum((x*y)>0), sum((x+y)>0),
          'abs mean median max', diff.mean(), np.median(diff), diff.max())


def decision(a,b,start,t):
    history = [a.get(start-M), a.get(start)] + [b.get(t-i*M) for i in range(4,0,-1)]
    if not deep(b[t]) or not all(valid(r) and deep(r) and r.base == 1
                                 and r.cue in (0,1) for r in history):
        return 'history'
    if history[-1].cue or history[-2].cue:
        return 'recent'
    pre = retrace(b,t-4*M)
    return int(a[start].cue), pre, (pre+retrace(b,t-2*M))/2


def collect(tags,shift):
    rows = []
    for first,second in PAIRS:
        for sender,receiver in [(first,second),(second,first)]:
            a,b = tags[sender],tags[receiver]
            times = list(a)
            counts = Counter()
            for t in b:
                if not deep(b.get(t-M)):
                    dive = t
                i = bisect_right(times,t-shift-M-30000)-1
                if i < 0 or t-shift-times[i]-M >= 90000:
                    counts['clock'] += 1
                    continue
                start = times[i]
                result = decision(a,b,start,t)
                if isinstance(result,str):
                    counts[result] += 1
                    continue
                # Remove all later rows and hide B's unfinished minute.
                past_a = {u:a[u] for u in (start-M,start)}
                past_b = {t-j*M:b[t-j*M] for j in range(1,5)}
                past_b[t] = Row(b[t].z,None,None,None)
                assert result == decision(past_a,past_b,start,t)
                cue,pre,p = result
                target = retrace(b,t)
                if target is None:
                    counts[f'lost{cue}'] += 1
                    continue
                counts[f'kept{cue}'] += 1
                rows.append((first,sender,receiver,dive,t,start,cue,pre,p,target))
            print(shift,receiver,len(b),dict(counts))
    d = pd.DataFrame(rows,columns='pair A B dive t start cue pre p target'.split())
    d['rot'] = d.groupby(['B','dive']).cue.transform(lambda v: np.roll(v,1))
    d['base'] = (d.target-d.p)**2
    d['always'] = d.base-(d.target-d.p-2)**2
    d['gain'] = d.always*d.cue
    d['rotate'] = d.always*d.rot
    d['miss'] = d.gain < 0
    return d


def scores(d):
    by_dive = d.groupby(['pair','B','dive'])[['base','gain','always','rotate']].mean()
    return by_dive.groupby(['pair','B']).mean().groupby('pair').mean()


def check_loss(tags,d):
    w = d.loc[d.gain.idxmin()]
    z = [tags[w.B][w.t+i*M].z for i in range(-4,3)]
    n = [tags[w.B][w.t+i*M].n for i in range(-4,2)]
    def overlap(i):
        if min(n[i:i+2]) == 0:
            return 0
        l,m,r = z[i:i+3]
        return max(0,m-max(l,r),min(l,r)-m)
    p = (overlap(0)+overlap(2))/2
    y = overlap(4)
    assert tags[w.A][w.start].cue == 1 and np.isclose((p-y)**2-(p+2-y)**2,w.gain)
    print('worst',w.to_dict(), 'R',overlap(0),overlap(2),y)


if __name__ == '__main__':
    tags = load(Path(sys.argv[1]))
    for a,b in DOUBLES:
        print(a,b)
        agreement(tags[a],tags[b])
    for shift in (0,-M,M):
        d = collect(tags,shift)
        print('issues dives cues misses', len(d), d.groupby(['B','dive']).ngroups,
              d.cue.sum(), d.miss.sum())
        s = scores(d)
        print(s, s.mean(), sep='\n')
        print(d.groupby(['B','cue']).agg(n=('t','size'),dives=('dive','nunique'),
                                         misses=('miss','sum'),positive=('target',lambda x: sum(x>0))))
        print(d.groupby('cue').pre.mean())
        now = d.set_index(['B','t']).cue
        if shift:
            common = now.index.intersection(ref.index)
            print('added lost changed',len(now)-len(common),len(ref)-len(common),
                  sum(now.loc[common]!=ref.loc[common]))
            continue
        ref = now
        # Post hoc upper bound for a single increment under the frozen weights.
        q = scores(d.assign(gain=d.cue)).gain.mean()
        residual = scores(d.assign(gain=d.cue*(d.target-d.p))).gain.mean()
        print('cue weight, best constant, maximum gain', q, residual/q, residual**2/q)
        print('drop pair',(s.gain.sum()-s.gain)/(len(s)-1))
        sizes = d.groupby(['dive','B']).size()
        t,b = sizes.idxmax()
        print('drop busiest',t,b,sizes.max(),scores(d[(d.dive!=t)|(d.B!=b)]).mean())
        check_loss(tags,d)
        if '--misses' in sys.argv:
            print(d[d.miss].to_string(index=False))
