"""T-1237. Archive input conventions follow T-1221. Scores use exact slopes."""
import csv
import sys
from collections import Counter, defaultdict, namedtuple
from datetime import datetime
from fractions import Fraction
from math import lcm, sqrt
from random import Random
from pathlib import Path
from hashlib import sha256
from statistics import mean

PINS = {
    'S02':'96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
    'S782M':'67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71',
}


def load(path, source, screen):
    if sha256(path.read_bytes()).hexdigest()!=PINS[source]:
        raise ValueError('Unexpected version of '+source)
    counts, previous = Counter(), defaultdict(list)
    with path.open(encoding='utf-8-sig') as f:
        for line,r in enumerate(csv.DictReader(f),2):
            try:
                d = datetime.strptime(r['date'],'%Y-%m-%d' if source=='S02' else '%m/%d/%Y').date()
                if str(d.year)!=r['year']:
                    raise ValueError()
            except ValueError:
                counts['date'] += 1
                continue
            n = int(r['nclicks'])
            t = r['coda_type' if source=='S02' else 'codatype']
            if n not in (4,5,6) or {t,r['loc'],r.get('clan_name','ok')} & {'','NA','#N/A'} or 'NOISE' in t:
                counts['metadata'] += 1
                continue
            g = tuple(round(float(r['ICI'+str(i)])*1e9) for i in range(1,n))
            if min(g)<=0:
                counts['gap'] += 1
                continue
            seen = previous[n,d]
            if screen and any(all(abs(x-y)<2000000 for x,y in zip(g,z)) for z in seen):
                counts['copy'] += 1
                continue
            seen.append(g)
            counts['kept'] += 1
            yield d,n,t,g,line
    print('rows',source,screen,dict(counts))


SHIFT = 5_000_000  # ns
Choice = namedtuple('Choice','line truth guess safe margin survival radius2')


def classifier(groups):
    # Scale each exact mean to common integer coordinates. The squared
    # norm of the input cancels when comparing two candidate labels.
    scale = lcm(*map(len,groups.values()))
    models = {}
    for t,examples in groups.items():
        p = [sum(g)*(scale//len(examples)) for g in zip(*examples)]
        models[t] = sum(v*v for v in p), [-2*scale*v for v in p]

    def apply(g,t,line):
        scores = sorted((base+sum(x*w for x,w in zip(g,weight)),label)
                        for label,(base,weight) in models.items())
        low,guess = scores[0]
        margin = scores[1][0]-low
        if not margin:
            return None
        # At internal click i the shifted gaps are i-1 and i. For
        # each rival record the maximum adverse change in separation.
        failures = set()
        radii = []
        for cost,rival in scores[1:]:
            a,b = models[rival][1],models[guess][1]
            # Exact squared distance to this bisector, in ns squared.
            # The common scaling in the gap and the gradient cancels.
            radii.append(Fraction((cost-low)**2,sum((u-v)**2 for u,v in zip(a,b))))
            for i in range(1,len(g)):
                slope = a[i-1]-a[i]-b[i-1]+b[i]
                if cost-low <= SHIFT*abs(slope):
                    failures.add((i,1 if slope<0 else -1))
        survival = 1-len(failures)/(2*(len(g)-1))
        return Choice(line,t,guess,not failures,margin,survival,min(radii))

    return apply


def compare(group,boundary=False):
    k = sum(p.safe for p in group)
    if not k:
        return (0,0,0.,0.,0.)
    def rank(p):
        return p.radius2 if boundary else p.margin
    cut = sorted(map(rank,group),reverse=True)[k-1]
    above = sum(rank(p)>cut for p in group)
    tie = (k-above)/sum(rank(p)==cut for p in group)
    def weight(p):
        return tie if rank(p)==cut else float(rank(p)>cut)
    correct = [p for p in group if p.truth==p.guess]
    return (k,sum(p.safe for p in correct),sum(map(weight,correct)),
            k*len(correct)/len(group),sum(1-weight(p) for p in group if p.safe))


def fmt(v):
    return ' '.join(f'{x:.9f}' for x in v)


def intervals(source,values):
    rng = Random(1237)
    names = ['margin','random','type-margin','type-random','boundary','type-boundary']
    samples = [[] for _ in names]
    for _ in range(10000):
        sample = [values[rng.randrange(len(values))] for _ in values]
        for j,col in enumerate(zip(*sample)):
            samples[j].append(sum(col)/len(col))
    for label,col in zip(names,samples):
        col.sort()
        print('interval',source,label,fmt((col[249],col[9749])))


def run(path,s,year,screen):
    rows = list(load(path,s,screen))
    rows_by_line = {i:n for d,n,t,g,i in rows}
    training = defaultdict(lambda:defaultdict(list))
    dates = defaultdict(set)
    held = []
    for d,n,t,g,i in rows:
        if d.year<=year:
            training[n][t].append(g)
            dates[n,t].add(d)
        else:
            held.append((d,n,t,g,i))
    for y in sorted({d.year for d,*_ in rows}):
        print('dates',s,'train' if y<=year else 'test',
              *sorted({d for d,*_ in rows if d.year==y}))
    calls = defaultdict(list)
    excluded = Counter()
    for n in (4,5,6):
        groups = {t:v for t,v in training[n].items() if len(v)>=5 and len(dates[n,t])>=2}
        tests = [r for r in held if r[1]==n]
        if len(groups)<3:
            excluded['length'] += len(tests)
            continue
        predict = classifier(groups)
        for d,_,t,g,line in tests:
            if t not in groups:
                excluded['type'] += 1
            elif min(g)<=SHIFT:
                excluded['short'] += 1
            else:
                outcome = predict(g,t,line)
                if outcome is None:
                    excluded['tie'] += 1
                else:
                    calls[d].append(outcome)
        print('library',s,n,len(groups),sum(map(len,groups.values())))
    print('exclusions',s,dict(excluded))
    daily = {}
    extra = {}
    paired = []
    examples = set()
    pool = [p for v in calls.values() for p in v]
    for d,v in sorted(calls.items()):
        by_label,by_n = defaultdict(list),defaultdict(list)
        for p in v:
            # The first character of a supplied code need not be its count.
            n = rows_by_line[p.line]
            by_label[n,p.truth].append(p)
            by_n[n].append(p)
            kind = (p.safe,p.guess==p.truth)
            if kind not in examples:
                examples.add(kind)
                print('example',s,d,*p[:4],p.survival,'boundary_ms',sqrt(p.radius2)/1e6)
        k,h,m,r,off = map(sum,zip(*(compare(w) for w in by_n.values())))
        j,l,a,b,_ = map(sum,zip(*(compare(w) for w in by_label.values())))
        _,_,bd,_,changed = map(sum,zip(*(compare(w,True) for w in by_n.values())))
        _,_,by_type,_,_ = map(sum,zip(*(compare(w,True) for w in by_label.values())))
        for n,group in by_n.items():
            budget = sum(p.safe for p in group)
            if not budget:
                continue
            cut = sorted((p.margin for p in group),reverse=True)[budget-1]
            for p in group:
                if p.margin==cut or p.safe==(p.margin>cut):
                    continue
                key = ('swap',p.safe,p.guess==p.truth)
                if key not in examples:
                    print('swap',s,d,n,*p[:4],p.survival)
                    examples.add(key)
        assert k==j and h==l
        print('day',s,screen,d,len(v),k,h,fmt((m,r,a,b,off,sum(p.survival for p in v))))
        print('boundary',s,screen,d,fmt((bd,by_type,changed)))
        if k:
            daily[d] = (h/k,m/k,r/k,a/k,b/k,off)
            extra[d] = (bd/k,by_type/k,changed,off/k,changed/k)
            paired.append([(h-v)/k for v in (m,r,a,b,bd,by_type)])
    safe = sum(p.safe for p in pool)
    one = sum(p.survival for p in pool)
    assert len(pool)+sum(excluded.values())==len(held)
    print('counts',s,screen,len(rows)-len(held),len(held),len(pool),safe,
          len(calls),len(daily),sum(p.safe and p.truth==p.guess for p in pool),
          fmt((sum(x[-1] for x in daily.values()),one,(one-safe)/one)))
    def scores(days):
        return [mean(col) for col in zip(*days)][:5]
    overall = scores(daily.values())
    print('summary',s,screen,fmt(overall))
    bd,matched,total,gap_cap,boundary_cap = zip(*extra.values())
    print('limit',s,screen,fmt((mean(bd),mean(matched),sum(total),mean(gap_cap),mean(boundary_cap))))
    if screen:
        intervals(s,paired)
    gain = []
    for y in sorted({d.year for d in daily}):
        result = scores(v for d,v in daily.items() if d.year!=y)
        delta = [result[0]-a for a in result[1:]]
        gain.append(delta)
        print('omit',s,y,fmt(delta))
    print('range',s,screen,fmt(map(min,zip(*gain))),fmt(map(max,zip(*gain))))


if __name__=='__main__':
    pacific,med = map(Path,sys.argv[1:])
    for path,s,cut in [(pacific,'S02',1999),(med,'S782M',2009)]:
        for drop in (True,False):
            run(path,s,cut,drop)
