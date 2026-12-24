"""Unique filtered peak caps for #2199 and #2201 alert orders."""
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


def run(rows,disjoint,k,method):
    budget = 4*k
    quota = Counter(r['unit'] for r in disjoint[:k]) if method=='local' else None
    spent = Counter()
    seen = set()
    paid = 0
    for r in disjoint if method=='disjoint' else rows:
        f = r['unit']
        cost = len(r['peaks']-seen)
        if quota is not None and spent[f]+cost>4*quota[f]:
            continue
        if cost and len(seen)+cost<=budget:
            seen.update(r['peaks'])
            paid += 1
            spent[f] += cost
    reviewed = [r for r in rows if r['peaks']<=seen]
    result = measures(reviewed)
    assert result['spend']==len(seen)<=budget
    if method=='disjoint':
        assert len(seen)==budget
    return dict(method=method,k=k,cap=budget,**result,free=len(reviewed)-paid)


def results(panel):
    full,total = load(panel)
    print(panel,len(full),'alerts',total,'episodes')
    verify(full,filter_disjoint(full))
    groups = sorted({r['group'] for r in full+read(panel+'-targets')})
    # Explicitly include blocks with no alerts and no positive windows.
    if panel=='runtransfer':
        groups = list(map(str,range(6)))
    assert len(groups)==(14 if panel=='alertruns' else 6)
    for omit in ['all']+groups:
        rows = [r for r in full if r['group']!=omit]
        disjoint = filter_disjoint(rows)
        D = len(disjoint)
        for method in ('disjoint','local','global'):
            curve = [run(rows,disjoint,k,method) for k in (range(1,D+1) if omit=='all' else [D])]
            print(omit,*curve[-1].values())
            if omit=='all':
                print('curve_means',method,
                      *(f'{mean(r[c] for r in curve):.5f}' for c in ('spend','alerts','hits','episodes','free')))
            for r in curve:
                yield dict(panel=panel,omit=omit,**r)


print('omit method k cap spend alerts hits episodes free')
data = [r for panel in ('alertruns','runtransfer') for r in results(panel)]
with (here/'id-reviewtime-curves.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(data)
