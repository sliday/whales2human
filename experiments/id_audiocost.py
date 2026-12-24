"""Union duration of alert windows in integer analysis samples."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
pins = {
    'alertruns-alerts':'927a3a28b4ba72c417e53eab869f7e68a12445880a28e70dcffc08c60fd56ccd',
    'alertruns-targets':'9ad92f6db0fcf384de18e895e913b11b88a3b99e26edacc21f58fa2a690fe548',
    'runtransfer-alerts':'ae5415b5373dc143ebbff928bc12469021f19a3ffc94a5166cb1fe0c98ad5c11',
    'runtransfer-targets':'fb3609797027a1f9febe605c0eecb51c2e616e2368993b2fb951043c5d6333a5',
}


def read(k):
    path = root/f'id-{k}.csv'
    if sha256(path.read_bytes()).hexdigest()!=pins[k]:
        raise ValueError(path)
    with path.open() as f:
        return [r for r in csv.DictReader(f) if r.get('arm','forward')=='forward']


def load(panel):
    targets = {r['index']:r['gap3'] for r in read(panel+'-targets')}
    rows = read(panel+'-alerts')
    for r in rows:
        f = r.get('file') or int(r['segment'])
        r['unit'] = f
        r['peaks'] = {(f,int(r['start'])+k) for k in range(4)}
        r['episode'] = targets.get(r['target'])
        assert not r['target'] or r['episode'] is not None
    assert rows==sorted(rows,key=lambda r:(-float(r['score']),r['unit'],int(r['start'])))
    return rows,len(set(targets.values()))


def measures(chosen):
    seen = set().union(*(r['peaks'] for r in chosen))
    hits = [r['episode'] for r in chosen if r['episode'] is not None]
    return dict(spend=len(seen),alerts=len(chosen),hits=len(hits),episodes=len(set(hits)))


def filter_disjoint(rows):
    used = set()
    disjoint = []
    for r in rows:
        if not (used & r['peaks']):
            disjoint.append(r)
            used.update(r['peaks'])
    return disjoint


def verify(rows,disjoint):
    quota = Counter(r['unit'] for r in disjoint)
    local = []
    for r in rows:
        if quota[r['unit']]:
            local.append(r)
            quota[r['unit']] -= 1
    for name,pick in [('all',rows),('disjoint',disjoint),('file_rank',local),('global_rank',rows[:len(disjoint)])]:
        assert pick==[r for r in rows if r[name]=='1']
        print('alert_budget',name,measures(pick))


def intervals(panel,rows,pad):
    from collections import defaultdict
    table = here/'id-audiocost-intervals.csv'
    if sha256(table.read_bytes()).hexdigest()!='597c45d212493713c7393cec24d5fc92c64105b0847406ad3db914e339f8f353':
        raise ValueError(table)
    with table.open() as f:
        source = [r for r in csv.DictReader(f) if r['panel']==panel]
    cuts = defaultdict(set)
    mapping = {}
    for r,s in zip(rows,source,strict=True):
        f = r['unit']
        assert (str(f),r['start'])==(s['unit'],s['start'])
        t = [int(s[f'p{k}']) for k in range(1,5)]
        assert all(b-a>576 for a,b in zip(t,t[1:]))
        assert (int(s['left']),int(s['right']))==(t[0]-288,t[-1]+289)
        for k,pos in enumerate(t):
            assert mapping.setdefault((f,int(r['start'])+k),pos)==pos
        r['span'] = t[0]-pad,t[-1]+pad+1
        cuts[f].update(r['span'])
    # Atomic disjoint intervals between consecutive endpoints in each file.
    lengths = {}
    for f,edges in cuts.items():
        edges = sorted(edges)
        for u,v in zip(edges,edges[1:]):
            lengths[f,u] = v-u
    for r in rows:
        a,b = r['span']
        f = r['unit']
        r['atoms'] = {(f,u) for u in cuts[f] if a<=u<b}
        assert sum(lengths[k] for k in r['atoms'])==b-a
    return lengths


def duration(rows):
    return sum(lengths[k] for k in set().union(*(r['atoms'] for r in rows)))


def run(rows,disjoint,k,method):
    budget = Counter()
    for atom in set().union(*(r['atoms'] for r in disjoint[:k])):
        budget[atom[0]] += lengths[atom]
    cap = sum(budget.values())
    spent = Counter()
    seen = set()
    paid = 0
    used = 0
    for r in disjoint[:k] if method=='disjoint' else rows:
        f = r['unit']
        cost = sum(lengths[a] for a in r['atoms']-seen)
        if method=='local' and spent[f]+cost>budget[f]:
            continue
        if cost and used+cost<=cap:
            seen.update(r['atoms'])
            paid += 1
            spent[f] += cost
            used += cost
    reviewed = [r for r in rows if r['atoms']<=seen]
    result = measures(reviewed)
    assert duration(reviewed)==used<=cap
    assert method!='disjoint' or used==cap
    return dict(method=method,k=k,cap=cap,samples=used,peaks=result.pop('spend'),**result,
                free=len(reviewed)-paid)


def report(panel,pad,full):
    print(panel,'pad',pad,'samples')
    for m in ['all','disjoint','file_rank','global_rank']:
        arr = [r for r in full if r[m]=='1']
        print('alert_budget',m,duration(arr),f'{duration(arr)/96000:.6f}s',len(arr))
    groups = sorted({r['group'] for r in full+read(panel+'-targets')})
    if panel=='runtransfer':
        groups = list(map(str,range(6)))
    for omit in ['all']+groups:
        rows = [r for r in full if r['group']!=omit]
        disjoint = filter_disjoint(rows)
        D = len(disjoint)
        for method in ('disjoint','local','global'):
            curve = [run(rows,disjoint,k,method) for k in (range(1,D+1) if omit=='all' else [D])]
            print(omit,*curve[-1].values())
            if omit=='all':
                print('curve_means',method,
                      *(f'{mean(r[c] for r in curve):.5f}' for c in ('samples','alerts','hits','episodes','free')))
            for r in curve:
                yield dict(panel=panel,pad=pad,omit=omit,**r)


print('omit method k cap samples peaks alerts hits episodes free')
data = []
for panel in ('alertruns','runtransfer'):
    rows,total = load(panel)
    verify(rows,filter_disjoint(rows))
    for pad in (288,0):
        lengths = intervals(panel,rows,pad)
        data.extend(report(panel,pad,rows))
with (here/'id-audiocost-curves.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)
