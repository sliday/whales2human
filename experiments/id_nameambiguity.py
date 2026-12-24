"""Retrospective dominance bound for two-label abstention."""
from pathlib import Path
from itertools import permutations
from hashlib import sha256
import sys
import csv

here = Path(__file__).parent
source = Path(sys.argv[1])
if sha256(source.read_bytes()).hexdigest()!='1bb95bc8f5856691c3fe8ee0a6621b3d9c204f58bbff03611fcb24f083acd8d5':
    raise ValueError(source)


def save(key,rows):
    with (here/f'id-nameambiguity-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def winners():
    with source.open() as f:
        for r in csv.DictReader(f):
            med = {k:float(v) for k,v in (s.split('/') for s in r['medians'].split())}
            q = [float(r['query0']),float(r['query1'])]
            ranks = []
            for names in permutations(med,2):
                errors = [abs(x-med[n]) for x,n in zip(q,names)]
                ranks.append((sum(errors),names,max(errors)))
            ranks.sort()
            cost,guess,worst = ranks[0]
            gap = ranks[1][0]-cost
            assert cost==float(r['cost']) and (gap>0)==bool(int(r['issued']))
            if not gap:
                continue
            assert ' '.join(guess)==r['guess']
            yield dict(day=r['day'],component=r['component'],second=r['second'],
                       mode=r['mode'],exact=int(r['exact']),guess=r['guess'],
                       cost=cost,gap=gap,worst=worst,
                       inputs=' '.join(map(str,sorted(q)))+' | '+r['medians'])


def dominates(x,y):
    return x['cost']<=y['cost'] and x['gap']>=y['gap'] and x['worst']<=y['worst']


def counts(rows,prefix):
    return {prefix+'_'+k:len({tuple(r[f] for f in fields) for r in rows})
            for k,fields in [('seconds',['component','second']),('components',['component']),
                             ('triples',['cost','gap','worst']),('inputs',['inputs'])]}


def inspect(rows):
    good = [r for r in rows if r['exact']]
    bad = [r for r in rows if r['mode']=='intact' and not r['exact']]
    for name,modes in [('single',['first','second']),('double',['both']),
                       ('combined',['first','second','both'])]:
        failures = [r for r in rows if r['mode'] in modes]
        safe = []
        nonlocal_safe = 0
        for g in good:
            blockers = [b for b in failures if dominates(b,g)]
            shared = [b for b in blockers if b['component']==g['component']]
            if not blockers:
                safe.append(g)
            nonlocal_safe += len(shared)==len(blockers)
            if scope=='all':
                details.append(dict(**g,constraint=name,forced=len(blockers),
                                    same_component=len(shared),
                                    same_second=sum(b['second']==g['second'] for b in shared),
                                    equal=sum(dominates(g,b) for b in blockers),
                                    **counts(blockers,'forced')))
        # The smallest upward-closed acceptance set containing every safe point.
        def accept(x):
            return any(dominates(x,g) for g in safe)
        assert not any(map(accept,failures))
        assert sum(map(accept,good))==len(safe)
        strict = [g for g in safe if not any(dominates(b,g) for b in bad)]
        yield dict(scope=scope,key=key,constraint=name,correct=len(good),errors=len(failures),
                   ceiling=len(safe),nonlocal_only=nonlocal_safe,
                   incidental=sum(map(accept,bad)),strict=len(strict),
                   **counts(good,'correct'),**counts(failures,'errors'),**counts(safe,'safe'))


rows = list(winners())
assert len(rows)==46 and sum(r['exact'] for r in rows)==10
details,summary = [],[]
subsets = [('all','',rows)]
for d in sorted({r['day'] for r in rows}):
    subsets.append(('day',d,[r for r in rows if r['day']==d]))
    subsets.append(('drop_day',d,[r for r in rows if r['day']!=d]))
for scope,key,sub in subsets:
    summary.extend(inspect(sub))
save('winners',rows)
save('forced',details)
save('summary',summary)
