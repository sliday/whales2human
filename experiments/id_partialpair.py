"""Partial naming with exact expected outcomes under matched proposal counts."""
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import median,mean

here = Path(__file__).resolve().parent
base = here/'id-pooledlag-features.csv'
assert sha256(base.read_bytes()).hexdigest()=='3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
with base.open() as f:
    rows = {int(r['clip']):r for r in csv.DictReader(f)}
with (here/'id-partialpair-input.csv').open() as f:
    inputs = {int(r['clip']):r for r in csv.DictReader(f)}
assert set(rows)==set(inputs)
component = {i:r['component'] for i,r in inputs.items()}
pairs = [(i,int(r['partner'])) for i,r in inputs.items() if r['partner'] and i<int(r['partner'])]
assert len(pairs)==24 and len({i for p in pairs for i in p})==48
assert all(len({rows[i]['day'] for i in rows if component[i]==c})==1 for c in set(component.values()))
methods = ['independent','veto','distance','margin','conflict']


def reference(d,panel):
    pool = defaultdict(lambda:defaultdict(list))
    for i,r in rows.items():
        if (r['day']<d if panel=='earlier' else r['day']!=d):
            key = component[i] if panel=='component' else i
            pool[r['label']][key].append(float(r['x39']))
    return {k:median(median(v) for v in group.values()) for k,group in pool.items()}


def propose(lags,refs):
    result = []
    for lag,other in (lags,lags[::-1]):
        (best,name),(second,_) = sorted((abs(lag-u),k) for k,u in refs.items())[:2]
        rival = abs(other-refs[name])
        proposed = name if best<second and best<=4.41 else ''
        result.append(dict(lag=lag,distance=best,gap=second-best,opposite=rival,
                           proposal=proposed,veto=int(bool(proposed) and best<rival)))
    return result


def quota(items,method):
    proposals = [j for j,r in enumerate(items) if r['proposal']]
    if method=='conflict':
        proposals = [j for j in proposals if items[j]['proposal']!=items[j^1]['proposal']
                     or items[j]['veto']]
    n = sum(r['veto'] for r in items)
    assert n<=len(proposals)
    def score(j):
        r = items[j]
        return (-r['gap'],r['distance']) if method=='margin' else (r['distance'],)
    if not n:
        return [Fraction(0)]*len(items),Fraction(0)
    cut = sorted(map(score,proposals))[n-1]
    ties = sum(score(j)==cut for j in proposals)
    k = n-sum(score(j)<cut for j in proposals)
    prob = [Fraction(0) if j not in proposals else
            Fraction(k,ties) if score(j)==cut else Fraction(int(score(j)<cut))
            for j in range(len(items))]
    assert sum(prob)==n
    return prob,Fraction(k*(k-1),ties*(ties-1)) if ties>1 else Fraction(0)


def decisions(panel,d,refs,tests):
    items = []
    for pair in tests:
        items.extend(propose([int(inputs[i]['lag']) for i in pair],refs))
    controls = {key:quota(items,key) for key in methods[2:]}
    for j,(a,b) in enumerate(tests):
        first,second = items[2*j:2*j+2]
        known = [rows[i]['label'] in refs for i in (a,b)]
        right = [r['proposal']==rows[i]['label'] for i,r in zip((a,b),(first,second))]
        for method in methods:
            if method in controls:
                prob,both = controls[method]
                u,v = prob[2*j:2*j+2]
                joint = both if 0<u<1 and 0<v<1 else u*v
            else:
                u,v = [int(bool(r['proposal'])) if method=='independent' else r['veto']
                       for r in (first,second)]
                joint = u*v
            neither = 1-u-v+joint
            assert min(neither,u-joint,v-joint,joint)>=0
            exact = [neither,u-joint,v-joint,joint][int(known[0])+2*int(known[1])]
            if any(k and not h for k,h in zip(known,right)):
                exact = 0
            hits = u*right[0]+v*right[1]
            false = u*(not known[0])+v*(not known[1])
            wrong = u+v-false-hits
            yield dict(panel=panel,date=d,roster='+'.join(sorted(refs)),a=a,b=b,
                       label_a=rows[a]['label'],label_b=rows[b]['label'],known=sum(known),
                       proposal_a=first['proposal'],proposal_b=second['proposal'],
                       method=method,p_a=u,p_b=v,p_both=joint,hit=hits,wrong=wrong,
                       false=false,exact=exact)


def run(panel):
    daily = defaultdict(list)
    used = set()
    for a,b in pairs:
        if panel=='component' and component[a] in used:
            continue
        used.add(component[a])
        daily[rows[a]['day']].append((a,b))
    for d,tests in sorted(daily.items()):
        bank = reference(d,panel)
        if panel=='earlier' and len(bank)<2:
            print('unsupported',d,len(tests))
            continue
        if panel!='earlier':
            assert len(bank)==5
        rosters = [sorted(bank)] if panel=='earlier' else combinations(sorted(bank),3)
        for roster in rosters:
            yield from decisions(panel,d,{k:bank[k] for k in roster},tests)


def summarize(panel,group):
    for known in (0,1,2):
        sub = [r for r in group if r['known']==known]
        if not sub:
            continue
        dates = sorted({r['date'] for r in sub})
        print(panel,'known',known,'pairs',len({r['a'] for r in sub}),'dates',len(dates))
        daily = {}
        for method in methods:
            take = [r for r in sub if r['method']==method]
            rates = [mean(r['exact'] for r in take if r['date']==d) for d in dates]
            daily[method] = rates
            h,w,f,e = [sum(r[key] for r in take) for key in ('hit','wrong','false','exact')]
            print(method,len(take),*(f'{float(v):.5f}' for v in
                  (h,w,known*len(take)-h-w,f,(2-known)*len(take)-f,e,mean(rates))))
        if known==1 and len(dates)>1:
            for j,d in enumerate(dates):
                gains = [u-v for u,v in zip(daily['veto'],daily['distance'])]
                print(d,*(round(float(daily[k][j]),5) for k in methods),'omit gain',
                      round(float(mean(gains[:j]+gains[j+1:])),5))


print('anchor count and repeated',*(sum(int(inputs[i][k]) for pair in pairs for i in pair)
                                    for k in ('anchors','repeated')))
print('method tests known_hit known_wrong known_withheld absent_issued absent_withheld exact equal_day_rate')
data = []
for panel in ('all','component','earlier'):
    group = list(run(panel))
    summarize(panel,group)
    data.extend(group)
with (here/'id-partialpair-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
    out.writeheader()
    for r in data:
        out.writerow({k:float(v) if isinstance(v,Fraction) else v for k,v in r.items()})
