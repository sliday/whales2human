"""Geometry controls for fixed fourtrains pools, standard library."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean
import csv
import sys
import wave

here = Path(__file__).resolve().parent
audio,base = map(Path,sys.argv[1:])
def read(name, digest):
    path = base/f'id-fourtrains-{name}.csv'
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))

def write(name,rows):
    with (here/f'id-trainplacebo-{name}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

dec = {r['clip']:r for r in read('decisions','8e15f45873712bb87a5e23491f2788574066ea4f2cb6fcb8ae71f435c9dc9557')}
ref = read('compatible','a358c0352f84920796acd8eff0673e6e0e5a7ecefcf6faab0395f56f1d1c13c6')
pools = defaultdict(list)
for r in read('sets','5d81df2bad4e10d5c3521a68f1714d39e067e7ce2fef11a047172d300c7b6ae8'):
    pools[r['clip']].append(r)
assert len(ref)==len({r['component'] for r in ref})==20
methods = ['shape','level','edges','first','span']
scores,results,comparisons = [],[],[]
for row in ref:
    i = row['clip']
    with wave.open(str(audio/f'{i}.wav'),'rb') as f:
        assert (f.getframerate(),f.getnchannels())==(44100,1)
        n = f.getnframes()
    items = []
    for r in pools[i]:
        points = list(map(int,r['samples'].split('|')))
        assert len(points)==4 and points==sorted(set(points)) and points[-1]<n
        x,y = points[0]-22050,points[-1]+22050-n
        items.append(dict(clip=i,samples=r['samples'],frames=n,shape=float(r['shape']),
                          level=float(r['level']),edges=-abs(x)-abs(y),first=-abs(x),
                          span=-abs(y-x),match=int(dec[i]['line'] in r['lines'].split('|'))))
    scores.extend(items)
    assert len(items)==int(row['sets']) and sum(r['match'] for r in items)==int(row['targets'])
    out = dict(clip=i,day=row['day'],sets=len(items),targets=row['targets'])
    for k in methods:
        best = max(r[k] for r in items)
        winners = [r['match'] for r in items if best-r[k]<=1e-12]
        out[k] = mean(winners)
        out[k+'_ties'] = len(winners)
        if k in ('shape','level'):
            assert int(len(winners)==1 and winners[0])==int(row[k+'_compatible'])
    results.append(out)
    for a in items:
        for b in items:
            if a['match']<=b['match']:
                continue
            p,q = (z['samples'].split('|') for z in [a,b])
            t = dict(clip=i,shared=len(set(p)&set(q)),same=int(p[::3]==q[::3]))
            for k in methods:
                t[k] = .5 if abs(a[k]-b[k])<=1e-12 else int(a[k]>b[k])
            comparisons.append(t)
write('sets',scores)
write('clips',results)
print(*methods)
def summary(tag,rows):
    print(tag,len(rows),*[round(sum(r[k] for r in rows),4) for k in methods])
summary('all',results)
for k in methods:
    print(k,'unique correct, guaranteed, possible, ties',
          sum(r[k]==1 and r[k+'_ties']==1 for r in results),
          sum(r[k]==1 for r in results),sum(r[k]>0 for r in results),
          sum(r[k+'_ties']>1 for r in results))
for day in sorted({r['day'] for r in results}):
    summary(day,[r for r in results if r['day']==day])
    summary('omit '+day,[r for r in results if r['day']!=day])
for r in results:
    if len({r[k] for k in methods})>1:
        summary(r['clip'],[r])
def compare(tag,rows):
    ids = sorted({r['clip'] for r in rows})
    if not ids:
        print(tag,'none')
        return
    print(tag,len(rows),len(ids),*[round(mean(mean(r[k] for r in rows if r['clip']==i) for i in ids),5)
                                 for k in methods])
compare('pairs',comparisons)
for n in range(4):
    compare(n,[r for r in comparisons if r['shared']==n])
compare('same ends',[r for r in comparisons if r['same']])

# Post hoc edge-tier tie breaking.
ties = []
for r in results:
    pool = [s for s in scores if s['clip']==r['clip']]
    tier = [s for s in pool if s['edges']==max(p['edges'] for p in pool)]
    record = dict(clip=r['clip'],day=r['day'],tier=len(tier))
    for k in ('shape','level'):
        best = max(s[k] for s in tier)
        record[k] = mean(s['match'] for s in tier if best-s[k]<=1e-12)
    a,b = [set(max(pool,key=lambda s:s[k])['samples'].split('|')) for k in ('shape','level')]
    record['common'] = len(a&b)
    ties.append(record)
    if r['level']==0:
        print(record)
print('edge tier totals',*[sum(r[k] for r in ties) for k in ('shape','level')])
write('ties',ties)
