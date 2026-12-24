"""Conditional re-pairing of linked S07 calls."""
import csv
from collections import Counter, defaultdict
from datetime import datetime, date, timedelta
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
s = root/'S01/DominicaCodas.csv'
assert sha256(s.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'
def write(label,records):
    with (here/f'id-pairshuffle-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

rows = []
copies = Counter()
with s.open(encoding='utf-8-sig') as file:
    for r in csv.DictReader(file):
        d = datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date()
        n = int(r['nClicks'])
        g = tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,n)) if 3<=n<=10 else ()
        copies[d,g]+=1
        rows.append((d,n,r['CodaType'].upper(),r['Unit'],r['IDN'],round(float(r['Duration']),4),g))
from math import dist
from statistics import mean


def center(x):
    return tuple(map(mean,zip(*x)))
from itertools import product, permutations

source = Path(sys.argv[2])
def read(file,digest):
    p = source/file
    assert sha256(p.read_bytes()).hexdigest()==digest
    with p.open() as stream:
        return list(csv.DictReader(stream))


panel = read('id-pairday-historical.csv','f2452e1bfe797a64fa2641e3b67558358a25201fd80a406a6b6e28a72771ea88')
seq = read('id-sequence.csv','82c24412b21b703165a3fe1356a1d6406d6875f61bae0a7418b53996556316ce')
loc = {r['clip']:int(r['line']) for r in read('s07-join-audit/clip-rows.csv',
    '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
values = {}
history = defaultdict(lambda:defaultdict(list))
for i,(d,n,t,u,w,length,g) in enumerate(rows,2):
    if (u,t,n)==('F','1+1+3',5) and len(w)==4 and w.isdigit() and int(w)>0:
        if length>0 and min(g)>0 and copies[d,g]==1:
            values[i]=(tuple(x/sum(g) for x in g),(length,))
            history[w][d].append(i)


def credit(margin):
    return .5 if abs(margin)<=1e-12 else int(margin>0)


def margins(d,a,b,j):
    def template(w):
        return center([center([values[i][j] for i in v]) for t,v in history[w].items() if t<d])
    p,q = template(a),template(b)
    return ({i:dist(values[i][j],q)**2-dist(values[i][j],p)**2 for i in history[a][d]},
            {i:dist(values[i][j],p)**2-dist(values[i][j],q)**2 for i in history[b][d]})


events = []
used = set()
for r in panel:
    d = date.fromisoformat(r['day'])
    group = sorted((s for s in seq if s['part']==r['block']),key=lambda s:int(s['start']))
    linked = [(loc[s['clip']],s['label']) for s in group if loc[s['clip']] in values]
    assert [w for i,w in linked]==[r['a'],r['b']]
    assert all(i in history[w][d] and i not in used for i,w in linked)
    used.update(i for i,w in linked)
    (x,a),(y,b) = sorted(linked,key=lambda item:item[1])
    for j,key in enumerate(['shape','duration']):
        left,right = margins(d,a,b,j)
        assert credit(left[x]+right[y])==float(r[key])
        assert (credit(left[x])+credit(right[y]))/2==float(r[key+'_single'])
    events.append(dict(day=d,a=a,b=b,block=r['block'],first=r['a'],clear=int(r['clear']),x=x,y=y))
assert len(used)==24
write('linked',events)
summaries,details,histograms,other = [],[],[],[]
for view in ['all','clear','ordered']:
    groups = defaultdict(list)
    for r in events:
        if view=='clear' and not r['clear']:
            continue
        groups[r['day'],r['a'],r['b'],r['first'] if view=='ordered' else ''].append(r)
    for j,key in enumerate(['shape','duration']):
        total = Counter({0:1})
        expected = observed = movable = variable = 0
        for (d,a,b,first),sub in groups.items():
            left,right = margins(d,a,b,j)
            targets = [r['y'] for r in sub]
            n = len(sub)
            scores = [[credit(left[r['x']]+right[y]) for y in targets] for r in sub]
            outcomes = Counter(sum(row[i] for row,i in zip(scores,perm)) for perm in permutations(range(n)))
            orig = sum(row[i] for i,row in enumerate(scores))
            avg = sum(mean(row) for row in scores)
            varied = sum(len(set(row))>1 for row in scores)
            for i,r in enumerate(sub):
                details.append(dict(view=view,model=key,day=d,a=a,b=b,first=first,block=r['block'],
                                    possible=n,real=scores[i][i],mean=mean(scores[i]),varies=int(len(set(scores[i]))>1),
                                    minimum=min(scores[i]),maximum=max(scores[i]),permutations=outcomes.total(),
                                    min_total=min(outcomes),max_total=max(outcomes)))
            if view=='all':
                xs,ys = set(left)-used,set(right)-used
                combos = [credit(left[x]+right[y]) for x,y in product(xs,ys)]
                other.append(dict(model=key,day=d,a=a,b=b,actual=n,observed=orig,shuffle=avg,
                                  remaining_a=len(xs),remaining_b=len(ys),pairs=len(combos),
                                  correct=sum(combos) if combos else '',rate=mean(combos) if combos else ''))
            updated = Counter()
            for u,nu in total.items():
                for v,nv in outcomes.items():
                    updated[u+v]+=nu*nv
            total = updated
            observed+=orig
            expected+=avg
            movable+=n if n>1 else 0
            variable+=varied
        assert abs(sum(k*v for k,v in total.items())/total.total()-expected)<1e-10
        summaries.append(dict(view=view,model=key,strata=len(groups),events=sum(map(len,groups.values())),
                              movable=movable,variable=variable,observed=observed,expected=expected,
                              minimum=min(total),maximum=max(total),permutations=total.total(),
                              at_least=sum(v for k,v in total.items() if k>=observed)))
        histograms.extend(dict(view=view,model=key,score=k,count=v) for k,v in sorted(total.items()))
write('summary',summaries)
write('distribution',histograms)
write('events',details)
write('other',other)
