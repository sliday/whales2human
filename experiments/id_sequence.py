"""Reconstruct local clocks, then compare decisions on identical targets."""
import csv
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean

here = Path(__file__).resolve().parent
cache = here / 'id-sequence.csv'
names = ('5560', '5561', '5703', '5727')
first = '2005-01-23'


def export(root, parent):
    import soundfile as sf
    local = here / 'lead-runs'
    sys.path.insert(0, str(local))
    from chain import edges, components
    hashes = {}
    for path in local.glob('*.sha256'):
        for line in path.read_text().splitlines():
            digest, name = line.split()
            hashes[name] = digest
    clocks = {}
    for group in (range(1, 363), range(777, 817)):
        files = {}
        for i in group:
            name = f'S07/{i}.wav'
            assert sha256((root/name).read_bytes()).hexdigest() == hashes[name]
            files[i], fs = sf.read(root/name, dtype='int16', always_2d=True)
            assert fs == (44100 if i <= 362 else 96000)
        links = list(edges(files, fs))
        for part in components(files, links):
            for i, t in part.items():
                clocks[i] = min(part), t, t + len(files[i])
    def rows(kind, digest):
        path = parent / f'id-tailgate-{kind}.csv'
        assert sha256(path.read_bytes()).hexdigest() == digest
        with path.open() as f:
            return list(csv.DictReader(f))
    costs = rows('costs', 'c8a29c123a4579ec20f52b5fad3c0503a126366597c9a07d0c7494ac8397e68b')
    ranks = rows('member', '371e98c7806ef5ea3a8c25b9c0a0f0fe4c2148f59e5b593a1d0d99655da93b90')
    members = {(r['clip'], r['channel']): r for r in ranks}
    with cache.open('w') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['clip','channel','date','label','part','start','end',*names,
                      *['m'+k for k in names]])
        for r in costs:
            if r['panel'] != 'all' or r['method'] != 'profile':
                continue
            key = r['clip'], r['channel']
            m = members.get(key, {})
            out.writerow([*key, r['date'], r['label'], *clocks[int(key[0])],
                          *[r[k] for k in names], *[m.get(k,'') for k in names]])


if len(sys.argv) > 1:
    export(*map(Path, sys.argv[1:]))
with cache.open() as f:
    data = list(csv.DictReader(f))
refs = [r for r in data if r['date'] == first]
tests = [r for r in data if r['date'] != first]
assert len(refs) == 78 and len(tests) == 179
assert not {r['part'] for r in tests} & {r['part'] for r in refs}
assert all(len({x['date'] for x in data if x['part']==r['part']})==1 for r in tests)


@lru_cache(None)
def negatives(k, pool):
    return [float(r[k]) for r in refs if r['label'] in pool and r['label'] != k]


def winner(group, pool):
    (a, k), (b, _) = sorted((sum(float(r[n]) for r in group), n) for n in pool)[:2]
    return k if a < b else None


def selective(q, pool, best):
    if best is None or float(q['m'+best]) <= .10:
        return None
    neg = negatives(best, pool)
    if (1 + sum(x <= float(q[best]) for x in neg))/(1 + len(neg)) <= .10/len(pool):
        return best


def score(q, extra):
    y = q['label']
    def issue(pool):
        single = winner([q], pool)
        joint = winner([q,*extra], pool)
        call = selective(q, pool, single)
        return single, joint, call, call if joint == single else None
    a,b,c,d = issue(names)
    if y not in names:
        return [int(c is not None), int(d is not None)]
    _,_,e,f = issue(tuple(k for k in names if k != y))
    return list(map(int,[a==y,b==y,c==y,d==y,c not in (None,y),d not in (None,y),
                         e is not None,f is not None]))


def options(q, mode):
    others = [r for r in tests if r['channel']==q['channel'] and r['date']==q['date']
              and r is not q]
    if mode.startswith('oracle'):
        same = [r for r in others if r['label']==q['label'] and r['part']!=q['part']]
        n = int(mode[-1])-1
        return [g for g in combinations(same,n) if len({r['part'] for r in g})==n]
    earlier = [r for r in others if r['part']==q['part'] and int(r['start'])<int(q['start'])
               and int(r['end'])<int(q['end'])]
    if mode!='overlap':
        padding = (44100 if q['channel']=='0' else 96000) if mode=='strict' else 0
        earlier = [r for r in earlier if int(r['end']) < int(q['start'])+padding]
    if not earlier:
        return []
    last = max(int(r['start']) for r in earlier)
    result = [(r,) for r in earlier if int(r['start'])==last]
    return result if len(result)==1 else []


def sums(rows):
    return [sum(col) for col in zip(*rows)]


def fmt(values):
    return ' '.join(f'{v:.4f}' for v in values)


known = [q for q in tests if q['label'] in names]
baseline = sums([score(q,[]) for q in known])
assert baseline[2::2] == [72,11,66]
print('known single/pooled pairs: forced hits, selective hits, errors, masked errors')
print('absent single/pooled: false calls')
print('baseline',len(known),fmt(baseline))
for mode in ('strict','disjoint','overlap','oracle2','oracle3'):
    print(mode)
    groups = defaultdict(list)
    for q in tests:
        choices = options(q,mode)
        if not choices:
            continue
        scores = [mean(col) for col in zip(*(score(q,g) for g in choices))]
        key = 'known' if q['label'] in names else 'absent'+q['channel']
        if not mode.startswith('oracle'):
            r = choices[0][0]
            print('link',q['date'],q['part'],r['clip'],q['clip'],r['label'],q['label'],*map(int,scores))
        groups[key].append((q,scores))
    for key in ('known','absent0','absent1','absent2'):
        rows = groups[key]
        dates = sorted({q['date'] for q,_ in rows})
        print(key,len(rows),'components',len({q['part'] for q,_ in rows}),*([fmt(sums([s for _,s in rows]))] if rows else []))
        daily = []
        for day in dates:
            ss = [s for q,s in rows if q['date']==day]
            daily.append([mean(col) for col in zip(*ss)])
            print(day,len(ss),fmt(sums(ss)))
        if daily:
            print('date mean',fmt([mean(col) for col in zip(*daily)]))
        if key=='known' and len(daily)>1:
            print('omit gains',fmt([mean(s[1]-s[0] for j,s in enumerate(daily) if j!=i)
                                    for i in range(len(daily))]))
