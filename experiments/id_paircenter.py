"""Directed difference versus absolute costs on strictly earlier S01 galleries."""
import csv
from collections import Counter,defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations, product
from math import dist, prod
from pathlib import Path
import random
import runpy
from statistics import mean
import sys
import tempfile

here = Path(__file__).resolve().parent
script = Path(sys.argv.pop())
assert sha256(script.read_bytes()).hexdigest()=='09cfc7b848aa2e9dc7bcf11162e93b3e82a8cd634254188713abee643aea706b'
with tempfile.TemporaryDirectory() as tmp:
    for name in (script.name,'id-sequence.csv','s07-join-audit/clip-rows.csv',
                 'lead-runs/chain.py','lead-runs/runs.py','lead-runs/more.sha256'):
        file = Path(tmp)/name
        file.parent.mkdir(exist_ok=True)
        file.write_bytes((script.parent/name).read_bytes())
    original = runpy.run_path(str(Path(tmp)/script.name))
g = original['g']
center = original['center']
omit = {date(2005,2,n) for n in (2,3,7,17)}
assert omit=={t[1] for t in original['trials']}


def write(label,rows):
    with (here/f'id-paircenter-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def predict(x,y,templates):
    absolute,delta = {},{}
    for a,b in permutations(templates,2):
        p,q = templates[a],templates[b]
        absolute[a,b] = dist(x,p)**2+dist(y,q)**2
        delta[a,b] = sum(((i-j)-(k-l))**2 for i,j,k,l in zip(x,y,p,q))
        shift = sum((i+j-k-l)**2 for i,j,k,l in zip(x,y,p,q))
        assert abs(delta[a,b]+shift-2*absolute[a,b])<1e-12
    def best(costs):
        v = min(costs.values())
        return tuple(sorted(pair for pair,cost in costs.items() if cost<=v+1e-12))
    return best(absolute),best(delta)


def metrics(truth,answers):
    return dict(both=answers[truth],
                wrong=sum(p*((i!=truth[0])+(j!=truth[1])) for (i,j),p in answers.items()),
                outside=sum(p*((i not in truth)+(j not in truth)) for (i,j),p in answers.items()))


def evaluate(left,right,templates):
    distributions = [Counter(),Counter()]
    N = len(left)*len(right)
    for x,y in product(left,right):
        result = predict(x,y,templates)
        assert result==tuple(tuple(sorted((j,i) for i,j in v)) for v in predict(y,x,templates))
        for f,v in zip(distributions,result):
            for pair in v:
                f[pair]+=Fraction(1,N*len(v))
    assert all(f.total()==1 for f in distributions)
    return distributions


def rates(truth,answers):
    result = {label+'_'+k:float(v) for label,f in zip(('raw','center'),answers)
              for k,v in metrics(truth,f).items()}
    result['gain'] = result['center_both']-result['raw_both']
    return result


diagnostic = []
for block,d,a,b,x,y,keep in original['trials']:
    gallery = {w:center([center([z[0] for z in v]) for t,v in dates.items() if t<d])
               for w,dates in original['history'].items() if min(dates)<d}
    answers = evaluate([x[0]],[y[0]],gallery)
    diagnostic.append(dict(day=d,block=block,clear=int(len(keep)==4),**rates((a,b),answers)))
assert sum(r['raw_both'] for r in diagnostic)==0 and sum(r['raw_wrong'] for r in diagnostic)==16
write('diagnostic',diagnostic)

batches = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
for d,n,t,u,w,length,v in g['rows']:
    if d in omit or w=='9999' or not v or min(v)<=0 or length<=0 or g['copies'][d,v]!=1:
        continue
    rec = g['catalog'][t,n,u].get(w,{})
    if d in rec.get('early',{}) or d in rec.get('late',{}):
        batches[d][t,n,u][w].append(tuple(x/sum(v) for x in v))
history = defaultdict(lambda:defaultdict(list))
support,cells = [],[]
pred = defaultdict(list)
for d,batch in sorted(batches.items()):
    for key,group in sorted(batch.items()):
        t,n,u = key
        templates = {w:center(v) for w,v in history[key].items()}
        known = sorted(group.keys()&templates.keys())
        status = 'small_gallery' if len(templates)<3 else 'few_returns' if len(known)<2 else 'supported'
        support.append(dict(day=d,unit=u,kind=t,n=n,candidates=len(templates),names=len(group),
                            returning=len(known),calls=sum(map(len,group.values())),status=status))
        if status=='supported':
            for a,b in combinations(known,2):
                answers = evaluate(group[a],group[b],templates)
                pred[d].append((key,a,b,answers))
                z = rates((a,b),answers)
                cells.append(dict(day=d,unit=u,kind=t,n=n,a=a,b=b,left=len(group[a]),right=len(group[b]),
                                  candidates=len(templates),draws=len(group[a])*len(group[b]),**z))
        for w,v in group.items():
            history[key][w].append(center(v))
write('support',support)
write('cells',cells)


def summarize(split,label,rows):
    days = sorted({r['day'] for r in rows})
    used = {(r['day'],r['unit'],r['kind'],r['n'],r[col]):r[count]
            for r in rows for col,count in [('a','left'),('b','right')]}
    return dict(split=split,label=label,days=len(days),cells=len(rows),
                pairs=len({(r['a'],r['b']) for r in rows}),calls=sum(used.values()),
                draws=sum(r['draws'] for r in rows),
                **{k:mean(mean(v[k] for v in rows if v['day']==d) for d in days) for k in z})


summary = [summarize('all','all',cells)]
for f in ('day','unit','kind'):
    for val in sorted({r[f] for r in cells}):
        summary.append(summarize(f,val,[r for r in cells if r[f]==val]))
        if f=='day':
            summary.append(summarize('omit',val,[r for r in cells if r[f]!=val]))
write('summary',summary)
byday,perms = [],[]
for d,items in pred.items():
    signatures = defaultdict(set)
    for key,a,b,answers in items:
        for i in (a,b):
            signatures[i].add(key)
    blocks = defaultdict(list)
    for w,sig in sorted(signatures.items()):
        blocks[tuple(sorted(sig))].append(w)
    names = list(blocks.values())
    values = []
    for assignment in product(*(permutations(v) for v in names)):
        mapping = {i:j for ref,p in zip(names,assignment) for i,j in zip(ref,p)}
        a,b = [mean(answers[idx][mapping[x],mapping[y]] for _,x,y,answers in items)
               for idx in (0,1)]
        values.append((a,b,b-a))
    byday.append(values)
    for j,k in enumerate(('raw_both','center_both','gain')):
        assert abs(float(values[0][j])-mean(v[k] for v in cells if v['day']==d))<1e-12
        perms.append(dict(day=d,metric=k,count=len(values),distinct=len(set(v[j] for v in values)),
                          observed=float(values[0][j]),expected=float(mean(v[j] for v in values)),
                          tail=sum(v[j]>=values[0][j] for v in values)))
write('permutations',perms)
N = prod(map(len,byday))
rng = random.Random(2510)
draws = product(*byday) if N<=10**6 else ([rng.choice(v) for v in byday] for _ in range(19999))
obs = [sum(v[0][j] for v in byday) for j in range(3)]
tail = [0]*3
for count,draw in enumerate(draws,1):
    for j in range(3):
        tail[j]+=sum(v[j] for v in draw)>=obs[j]
print('day permutations',N,'evaluated',count)
for j,k in enumerate(('raw_both','center_both','gain')):
    print(k,'observed',float(obs[j]/len(byday)),'expected',float(mean(mean(v[j] for v in values)
          for values in byday)),'inclusive tail',tail[j],count)
print('funnel',sorted(Counter(r['status'] for r in support).items()))
for clear in (0,1):
    sub = [v for v in diagnostic if not clear or v['clear']]
    print('diagnostic',len(sub),{k:sum(v[k] for v in sub) for k in z})
