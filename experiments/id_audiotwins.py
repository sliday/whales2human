"""Paired scalar bounds and strict chronological rejection on #1802 scores."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean
import csv

here = Path(__file__).resolve().parent
path = here/'id-sequence.csv'
assert sha256(path.read_bytes()).hexdigest()=='82c24412b21b703165a3fe1356a1d6406d6875f61bae0a7418b53996556316ce'
with path.open() as f:
    data = list(csv.DictReader(f))
refs = [r for r in data if r['date']=='2005-01-23']
names = sorted({r['label'] for r in refs})
tests = sorted((r for r in data if r['date']>'2005-01-23' and r['label'] in names),key=lambda r:r['date'])
assert len(refs)==78 and len(tests)==137
scores = ('rank','scaled','member','gap','cost')


def write(label,rows):
    with (here/f'id-audiotwins-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def decision(q,gallery):
    (best,w),(second,runner) = sorted((float(q[k]),k) for k in gallery)[:2]
    assert best<second
    negatives = [float(r[w]) for r in refs if r['label'] in gallery and r['label']!=w]
    rank = Fraction(1+sum(v<=best for v in negatives),1+len(negatives))
    n = 1+sum(r['label']==w for r in refs)
    member = Fraction(round(float(q['m'+w])*n),n)
    assert float(member)==float(q['m'+w])
    scaled = rank*len(gallery)
    return dict(winner=w,runner=runner,cost=best,gap=second-best,rank=rank,scaled=scaled,member=member,
                gate=int(scaled<=Fraction(1,10) and member>Fraction(1,10)))


def utility(d,k):
    return -d[k] if k in ('cost','rank','scaled') else d[k]


pairs,decisions,thresholds = [],[],[]
history = []
for day,rows in groupby(tests,key=lambda r:r['date']):
    limits = {k:max((utility(b,k) for b in history),default=None) for k in scores}
    thresholds.append(dict(day=day,past=len(history),**{k:(None if not history else
                      (-v if k in ('cost','rank','scaled') else v)) for k,v in limits.items()}))
    add = []
    for q in rows:
        y = q['label']
        a = decision(q,names)
        b = decision(q,[k for k in names if k!=y])
        correct = a['winner']==y
        assert b['winner']==(a['runner'] if correct else a['winner'])
        assert (b['cost']>a['cost'])==correct
        if not correct:
            assert b['cost']==a['cost'] and b['member']==a['member'] and b['gap']>=a['gap']
        add.append(b)
        meta = dict(day=day,name=y,clip=q['clip'],calibrated=int(bool(history)))
        comparisons = {k:int(utility(a,k)>utility(b,k))-int(utility(a,k)<utility(b,k)) for k in scores}
        pairs.append(dict(meta,correct=int(correct),**{'full_'+k:v for k,v in a.items()},
                          **{'masked_'+k:v for k,v in b.items()},**comparisons))
        rules = {'gate':(a['gate'],b['gate'])}
        for k,t in limits.items():
            rules[k] = tuple(int(t is not None and utility(d,k)>t) for d in (a,b))
            rules['gate_'+k] = tuple(v*d['gate'] for v,d in zip(rules[k],(a,b)))
        for rule,(u,v) in rules.items():
            decisions.append(dict(meta,rule=rule,hits=u*correct,wrong=u*(not correct),held=1-u,
                                  false_mask=v,held_mask=1-v,right_only=u*correct*(1-v)))
    history.extend(add)
assert sum(r['correct']*r['full_gate'] for r in pairs)==72
assert sum(r['masked_gate'] for r in pairs)==66
assert sum(r['correct']*r['full_gate']*r['masked_gate'] for r in pairs)==35
write('pairs',pairs)
write('thresholds',thresholds)
write('decisions',decisions)


def metrics(g,fields):
    result = {}
    for key in fields:
        result[key] = sum(r[key] for r in g)
        for unit in ('name','day'):
            groups = defaultdict(list)
            for r in g:
                groups[r[unit]].append(r[key])
            result[key+'_'+unit] = mean(mean(v) for v in groups.values())
    return result


def summarize(target,g,meta,fields):
    for by in ('all','name','day'):
        bins = defaultdict(list)
        for r in g:
            bins[r.get(by,'all')].append(r)
        for key,sub in bins.items():
            target.append(dict(meta,by=by,key=key,n=len(sub),names=len({r['name'] for r in sub}),
                          days=len({r['day'] for r in sub}),**metrics(sub,fields)))


bounds,summary = [],[]
for k in scores:
    for panel in ('all','correct','wrong','paired'):
        g = []
        for r in pairs:
            if panel=='correct' and not r['correct'] or panel=='wrong' and r['correct']:
                continue
            if panel=='paired' and not r['correct']*r['full_gate']*r['masked_gate']:
                continue
            g.append(dict(r,win=int(r[k]>0),tie=int(r[k]==0),loss=int(r[k]<0),
                          ceiling=int(r[k]>0 and r['correct'])))
        summarize(bounds,g,dict(panel=panel,score=k),('win','tie','loss','ceiling'))
for panel in ('all','calibrated'):
    for rule in rules:
        g = [r for r in decisions if r['rule']==rule and (panel=='all' or r['calibrated'])]
        summarize(summary,g,dict(panel=panel,rule=rule),('hits','wrong','held','false_mask','held_mask','right_only'))
write('bounds',bounds)
write('summary',summary)

# Post hoc mechanism audit. A minimum rank contains only list size.
sizes = Counter(r['label'] for r in refs)
floors = Counter()
for r in pairs:
    for side in ('full','masked'):
        if not r[side+'_gate']:
            continue
        roster = [k for k in names if side=='full' or k!=r['name']]
        n = sum(sizes[k] for k in roster if k!=r[side+'_winner'])
        assert r[side+'_rank']==Fraction(1,1+n)
        floors[side,n,r[side+'_rank'],r[side+'_scaled']]+=1
write('floors',[dict(side=s,negatives=n,rank=v,scaled=t,offers=c)
                for (s,n,v,t),c in sorted(floors.items())])
