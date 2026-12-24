"""Chronological replay of a retrospective partial order on catalogue assignments."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys

here = Path(__file__).parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def save(key,rows):
    with (here/f'id-namefront-{key}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def key(r):
    return r['component'],r['second'],r['mode']


def query(r):
    return key(r)[:2]


def dominates(x,y):
    return all(a>=b for a,b in zip(x,y))


def frontier(history):
    errors = [features[key(r)] for r in history if r['false']=='1']
    return {key(r):features[key(r)] for r in history if r['exact']=='1'
            and not any(dominates(e,features[key(r)]) for e in errors)}


rows = read(Path(sys.argv[1]),'1bb95bc8f5856691c3fe8ee0a6621b3d9c204f58bbff03611fcb24f083acd8d5')
unique = read(Path(sys.argv[2]),'a9580c26fc6948ba7a947f6522f121d4690e9d747b68c3434e9a189fd6f3f2d9')
features = {key(r):(-float(r['cost']),float(r['gap']),-float(r['worst'])) for r in unique}
assert set(features)=={key(r) for r in rows if r['issued']=='1'}
lags = {query(r):tuple(sorted((int(r['query0']),int(r['query1'])))) for r in rows}
assert len(lags)==20
inputs = {key(r):(lags[query(r)],r['medians']) for r in rows}
triples = defaultdict(set)
for k,v in features.items():
    triples[k[:2]].add(v)
neighbors = {q:{u for u in lags if q!=u and (lags[q]==lags[u] or triples[q]&triples[u])}
             for q in lags}
full = frontier(rows)
assert len(full)==8
details = []
for r in rows:
    k,q = key(r),query(r)
    d = r['day']
    past = [s for s in rows if s['day']<d]
    retained = [s for s in past if query(s) not in neighbors[q]]
    old = {query(s) for s in past}
    old_winners = {key(s) for s in past if key(s) in features}
    old_vectors = {features[t] for t in old_winners}
    item = {a:r[a] for a in ('component','second','day','mode','exact','issued')}
    item.update(history=len(old),without_matches=len(retained)//4,oracle=int(k in full),
                new_query=int(not old.intersection(neighbors[q])),isolated=int(not neighbors[q]),
                isolated_lags=int(list(lags.values()).count(lags[q])==1),
                repeated_lags=int(lags[q] in {lags[t] for t in old}),
                repeated_input=int(inputs[k] in {inputs[key(s)] for s in past}),
                repeated_vector=int(k in features and features[k] in old_vectors),
                radius=int(k in features and -features[k][2]<=4.41))
    for label,train in [('forward',past),('purged',retained),
                        ('isolated_fit',[s for s in past if not neighbors[query(s)]])]:
        safe = frontier(train)
        assert not any(any(dominates(features[key(x)],v) for v in safe.values())
                       for x in train if x['false']=='1')
        item[label+'_support'] = len(safe)
        item[label] = int(k in features and any(dominates(features[k],v) for v in safe.values()))
    details.append(item)


def summary():
    subsets = [('all',details),('history',[r for r in details if r['history']]),
               ('new',[r for r in details if r['new_query']]),
               ('isolated',[r for r in details if r['isolated']]),
               ('lag_only',[r for r in details if r['isolated_lags']])]
    for d in sorted({r['day'] for r in details}):
        subsets.append((d,[r for r in details if r['day']==d]))
    for scope,sub in subsets:
        for mode in ['all','intact','first','second','single','both']:
            cases = [r for r in sub if mode=='all' or mode==r['mode'] or
                     (mode=='single' and r['mode'] in ['first','second'])]
            winners = [r for r in cases if key(r) in features]
            out = dict(scope=scope,mode=mode,n=len(cases),queries=len({query(r) for r in cases}),
                       unique=len(winners),triple_types=len({features[key(r)] for r in winners}),
                       input_types=len({inputs[key(r)] for r in winners}),
                       prior_triples=sum(r['repeated_vector'] for r in winners),
                       prior_inputs=sum(r['repeated_input'] for r in winners),
                       prior_lags=sum(r['repeated_lags'] for r in winners),
                       oracle=sum(r['oracle'] for r in cases))
            rules = ['forward','purged','radius','isolated_fit']
            for rule in rules:
                accepted = [r for r in cases if r[rule]]
                correct = sum(int(r['exact']) for r in accepted)
                out.update({rule+'_right':correct,rule+'_false':len(accepted)-correct,
                            rule+'_refused':len(cases)-len(accepted),
                            rule+'_oracle':sum(r['oracle'] for r in accepted)})
            if scope!='isolated':
                for k in list(out):
                    if k.startswith('isolated_fit_'):
                        out[k] = ''
            yield out


save('decisions',details)
save('summary',list(summary()))
