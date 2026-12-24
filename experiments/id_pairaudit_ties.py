"""Simulate review order only. All event counts use exact integer units."""
from collections import defaultdict, Counter
import csv
from fractions import Fraction
from hashlib import sha256
from math import lcm
from pathlib import Path
from random import Random
import sys

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


choices = read(here/'id-pairaudit-queues.csv','36baeeca456a6a30e0270be883e8c3a83b73b222c21eb71b1a59ef197acc1c6a')
summary = read(here/'id-pairaudit-summary.csv','0d42164f87f8109c53e1904c00da5b0711848bbfbce9e13f411d7a1c9e0a105b')
outcomes = read(root/'id-labelswap-decisions.csv','2411b9a25e1e06e58288b7eab4d86591b120ca957ae79924610e00878e187de6')
folds = defaultdict(dict)
for r in choices:
    folds[r['date'],r['omit']][int(r['swap'])] = Fraction(r['share'])
pairs = sorted(set().union(*folds.values()))
assert len(pairs)==37 and len(folds)==15
unit = lcm(*(len(g)**2 for g in folds.values()))
effects = defaultdict(lambda:[0,0,0])
base_error = 0
for r in outcomes:
    fold = r['date'],r['omit']
    step = unit//len(folds[fold])
    v = effects[fold,int(r['swap'])]
    a,b,y = r['base'],r['refit'],r['label']
    v[0] += step*int(bool(b and b!=y and b!=a))
    v[1] += step*int(a==y and a!=b)
    bad = int(bool(b and b!=y))
    v[2] += step*(int(bool(a and a!=y))-bad)
    base_error += step*bad
assert len(effects)==302

# Precompute each tie group. The last coordinate is restoration's
# signed change from the total error count before review.
parts = []
expected = {m:[0,0,base_error] for m in ['uniform','structural']}
for fold,items in sorted(folds.items()):
    n = len(items)
    k = (n+3)//4
    cutoff = sorted(items.values(),reverse=True)[k-1]
    fixed = [i for i in items if items[i]>cutoff]
    tie = [i for i in items if items[i]==cutoff]
    take = k-len(fixed)
    gains = {i:effects[fold,i] for i in items}
    for i,w in gains.items():
        p = Fraction(take,len(tie)) if i in tie else int(i in fixed)
        for j in range(3):
            expected['structural'][j] += p*w[j]
            expected['uniform'][j] += Fraction(k,n)*w[j]
    parts.append((list(items),k,fixed,tie,take,gains))

for method,v in expected.items():
    old = next(r for r in summary if r['scope']=='all' and r['method']==method)
    previous = float(old['caught_bad']),float(old['caught_lost']),float(old['false'])+float(old['wrong'])
    assert all(abs(float(a/unit)-b)<2e-9 for a,b in zip(v,previous))
    print('exact',method,*(f'{float(a/unit):.7f}' for a in v))
assert all(v.denominator==1 for v in expected['uniform'])
reference = tuple(int(v) for v in expected['uniform'])


def review(order):
    rank = {p:j for j,p in enumerate(order)}
    s,u = [0,0,base_error],[0,0,base_error]
    for items,k,fixed,tie,take,gains in parts:
        wanted = fixed+sorted(tie,key=rank.get)[:take]
        random = sorted(items,key=rank.get)[:k]
        assert len(wanted)==len(random)==k
        for target,chosen in ((s,wanted),(u,random)):
            for i in chosen:
                a,b,e = gains[i]
                target[0] += a
                target[1] += b
                target[2] += e
    return tuple(s),tuple(u)


def difference(a,b):
    return tuple(x-y for x,y in zip(a,b))


def report(name,values,compare=False):
    print(name,'mean p05 p50 p95')
    for key,nums in zip(('caught_bad','caught_lost','final_errors'),zip(*values)):
        x = sorted(nums)
        print(key,*(f'{v/unit:.7f}' for v in [sum(x)/len(x),x[999],x[9999],x[18999]]))
    if compare:
        counts = Counter()
        for a,b,e in values:
            for k,value in [('bad',a),('lost',b),('errors',-e)]:
                counts[k] += int(value>0)
                counts[k+'_ties'] += int(value==0)
            counts['both'] += int(a>0 and b>0)
            counts['both_with_tie'] += int(a>=0 and b>=0 and (a==0 or b==0))
            counts['all_three'] += int(a>0 and b>0 and e<0)
        for k,v in counts.items():
            print(k,v,f'{100*v/len(values):.3f}%')


rng = Random(2209)
samples = []
for _ in range(20000):
    order = pairs.copy()
    rng.shuffle(order)
    samples.append(review(order))
for j,m in enumerate(('structural','uniform')):
    runs = [r[j] for r in samples]
    report(m,runs)
    diff = [(sum(v)/len(v)-float(a))/unit for v,a in zip(zip(*runs),expected[m])]
    print('mean_minus_exact',*(f'{x:+.7f}' for x in diff))
report('structural_minus_exact_uniform',[difference(a,reference) for a,b in samples],True)
report('structural_minus_realized_uniform',[difference(a,b) for a,b in samples],True)

# Post hoc explanation only: the four two-option folds share the same tie.
two = [set(v) for v in folds.values() if len(v)==2]
assert two==[{197,200}]*4
rng = Random(2209)
split = Counter()
for a,_ in samples:
    order = pairs.copy()
    rng.shuffle(order)
    split[order.index(197)<order.index(200),a[0]>reference[0],a[2]<reference[2]] += 1
print('post hoc 197 before 200, beats uniform expectation for new names, fewer final errors, count')
for k,v in sorted(split.items()):
    print(*k,v)
