"""Fixed-cardinality peak selection on the #2175 mono panel."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import sosfiltfilt


here = Path(__file__).resolve().parent
folder = Path(sys.argv[5])
script = folder/'id_sevensearch.py'
if sha256(script.read_bytes()).hexdigest()!='f259755fe108d67ae517f23076d03ca7c5cbfa0ecf72f0ea0287ea140214761a':
    raise ValueError('Unexpected #2175 SHA-256')
main = runpy.run_path(str(script))
read = main['base']['read']
rules = ('past','bounded','future','all','greedy')
budgets = (7,10,14,21,35)


def shortlist(ranked,spacing):
    selected = []
    for p in ranked:
        if all(abs(p-q)>spacing for q in selected):
            selected.append(p)
            if len(selected)==35:
                break
    return np.array(selected,dtype=int)


def bound(pool,t):
    # Earliest feasible position dominates later choices for the next mark.
    prev = -np.inf
    for target in t:
        choices = pool[(abs(pool-target)<=88)&(pool>prev+441)]
        if not len(choices):
            return False
        prev = choices.min()
    return True


def optimal(x,w,enumerated=None):
    """Cost for k picks among i candidates, with prefix maximum over possible last picks."""
    n = len(x)
    before = np.searchsorted(x,x-441,side='left')
    best = np.full((8,n+1),-np.inf)
    best[0] = 0.
    for k in range(1,8):
        best[k,1:] = np.maximum.accumulate(w+best[k-1,before])
    selected = []
    if np.isfinite(best[-1,-1]):
        j = n
        for k in range(7,0,-1):
            while best[k,j]==best[k,j-1]:
                j -= 1
            selected.append(j-1)
            j = before[j-1]
    result = np.array(selected[::-1],dtype=int)
    if enumerated is not None:
        # Ties exclude the latest possible pick, recursively.
        exact = max(enumerated,key=lambda seq:(sum(w[i] for i in seq),
                                               tuple(-i for i in seq[::-1])),default=())
        assert tuple(result)==exact
    return x[result]


def cases():
    anchors = read(Path(sys.argv[3]),'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    crops = defaultdict(dict)
    for a in anchors:
        crops[a['component']][int(a['clip'])] = int(a['offset'])
    labels = {r['component']:np.fromstring(r['clips'],sep=' ',dtype=int)
              for r in read(Path(sys.argv[4])/'id-riskmono-support.csv',main['pins']['id-riskmono-support.csv'])}
    rng = np.random.default_rng(2163)
    records,coverage = [],[]
    for r in read(folder/'id-sevensearch-decisions.csv','4d344437a4266fc49615a2490910276c45b1901cd850eef27abc6b83ee388861'):
        key = r['component']
        lo,hi = int(r['first'])-882,int(r['last'])+882
        audio = main['pcm'](crops[key],lo,hi)
        ranked = main['candidates'](audio)
        height = np.maximum(abs(sosfiltfilt(main['sos'],audio.astype(float)))/32768,1e-12)
        pools = {'greedy':shortlist(ranked,441),'alternatives':shortlist(ranked,88),'raw':ranked[:35]}
        raw = np.sort(ranked)
        x = np.sort(pools['alternatives'][:14])
        choices = [seq for seq in combinations(range(len(x)),7)
                   if all(x[b]-x[a]>441 for a,b in zip(seq,seq[1:]))]
        h = height[x]
        side = np.arange(89,442)
        before = height[x[:,None]-side].max(1)
        after = height[x[:,None]+side].max(1)
        groups = dict(past=optimal(x,np.log(h)+np.log(h/np.maximum(h,before)),choices),
                      bounded=optimal(x,np.log(h),choices),
                      future=optimal(x,np.log(h)+np.log(h/np.maximum(h,after)),choices),
                      all=optimal(raw,np.log(height[raw])),greedy=np.sort(pools['greedy'][:7]))
        assert main['stringify'](groups['greedy']+lo)==r['picked']
        t = np.fromstring(r['reference'],sep=' ',dtype=int)-lo
        order = rng.permutation(7)
        meta = dict(component=key,day=r['day'],rows=int(r['rows']))
        oracle = dict(**meta,choices=len(choices))
        for name,p in pools.items():
            for n in budgets:
                oracle[name+str(n)] = int(bound(p[:n],t))
                if n<=14:
                    exhaustive = any(all(b-a>441 for a,b in zip(seq,seq[1:]))
                                     and all(abs(a-b)<=88 for a,b in zip(seq,t))
                                     for seq in combinations(sorted(p[:n]),7))
                    assert exhaustive==oracle[name+str(n)]
        coverage.append(oracle)
        for method,selected in groups.items():
            assert len(selected) in (0,7) and np.all(np.diff(selected)>441)
            linked = (abs(selected[:,None]-t)<=88).any(0)
            s = main['classify'](audio,selected,labels[key],order,linked.all())
            row = dict(**meta,method=method,picked=main['stringify'](selected+lo),
                       matches=int(linked.sum()),quiet='',loud='',**s)
            if row['rows']==2:
                cuts = audio[t[:,None]+np.arange(-88,353)].astype(float)
                rms = np.sqrt(((cuts-cuts.mean(1,keepdims=True))**2).mean(1))
                q,l = sorted((np.median(rms[labels[key]==j]),linked[labels[key]==j].mean())
                             for j in set(labels[key]))
                assert q[0]<l[0]
                row.update(quiet=q[1],loud=l[1])
            records.append(row)
    return records,coverage


def report(label,data):
    for method in rules:
        rows = [r for r in data if r['method']==method]
        doubles = [r for r in rows if r['rows']==2]
        rates = [round(np.mean([r[key] for r in doubles]),6) if doubles else None
                 for key in ('quiet','loud')]
        counts = []
        for panel in ('S04','Remote'):
            calls = [r for r in rows if r[panel+'_issue']]
            hits = sum(r['credit'] for r in calls)
            counts.extend([len(calls),hits,len(calls)-hits,sum(r['rows']==1 for r in calls)])
        print(label,method,len(rows),sum(bool(r['picked']) for r in rows),
              sum(r['matches'] for r in rows),sum(r['matches']==7 for r in rows),
              len(doubles),sum(r['matches']==7 for r in doubles),*rates,*counts)


if __name__=='__main__':
    data,coverage = cases()
    for name,rows in [('decisions',data),('coverage',coverage)]:
        with (here/f'id-peakset-{name}.csv').open('w') as f:
            out = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
    for part in [coverage,[r for r in coverage if r['rows']==2]]:
        for method in ('greedy','alternatives','raw'):
            print('ceilings',len(part),method,*[sum(r[method+str(n)] for r in part) for n in budgets])
    print('subset method n feasible marks full doubles full_doubles quiet loud issued correct errors single_calls (S04 then Remote)')
    report('all',data)
    for day in sorted({r['day'] for r in data}):
        report(day,[r for r in data if r['day']==day])
        report('omit'+day,[r for r in data if r['day']!=day])
