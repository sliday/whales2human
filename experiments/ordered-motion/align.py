"""Clock controls, close matches and alternate tag views after scoring."""
from collections import Counter,defaultdict
import csv
from decimal import Decimal as D
from math import log
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

base = run_path(str(Path(__file__).with_name('run.py')))
root = Path(sys.argv[1])
dev = base['dev']
samples = defaultdict(dict)
alternate = []
for info in base['read'](root):
    for dt in (0,-60,60):
        for r in base['build'](info,D(dt)):
            samples[dt][r.lines] = r
for info in base['read'](root,alternate=True):
    alternate.extend(base['build'](info,D(0)))
main = list(samples[0].values())
common = set.intersection(*(set(s) for s in samples.values()))
date_map = {r.group[0][:3]:r.day for r in main}
bucket = defaultdict(list)
disputed = set()
with (root/'roles.csv').open(encoding='utf-8-sig') as f:
    for i,r in enumerate(csv.DictReader(f),2):
        tag = r['Tag'][2:]
        n = int(r['nClicks'])
        if 3<=n<=41:
            gaps = [D(r[f'ICI{j}']) for j in range(1,n)]
            if min(gaps)>0:
                bucket[tag[:3],n].append((tag,i,int(r['Whale']),gaps))
for group in bucket.values():
    for a,i,x,g in group:
        if x>1 and any(b!=a and y==1 and max(abs(m-n) for m,n in zip(g,h))<D('.002')
                       for b,_,y,h in group):
            disputed.add(i)


def matched(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row.group].append(row)
    pairs = {}
    for items in groups.values():
        items.sort(key=lambda r:(r.issue,r.lines[-1]))
        for i,a in enumerate(items):
            if a.lines in pairs:
                continue
            for b in items[i+1:]:
                if b.lines in pairs or not 12<=b.issue-a.issue<=60:
                    continue
                if set(a.lines)&set(b.lines) or a.x[2]!=b.x[2]:
                    continue
                if abs(a.x[21]-b.x[21])>log(1.25) or np.sign(a.x[5])!=np.sign(b.x[5]):
                    continue
                pairs[a.lines],pairs[b.lines] = b,a
                break
    return pairs


def score(name,train,test,pairs=None):
    groups = defaultdict(list)
    for r in test:
        groups[r.day].append(r)
    by = defaultdict(list)
    totals = Counter()
    for d,items in sorted(groups.items()):
        use = [r for r in train if r.group[0] in dev and abs((r.day-d).days)>1]
        freq = Counter(r.day for r in use)
        w = np.array([1/freq[r.day] for r in use])
        X = np.array([r.x for r in use])
        y = np.array([r.y for r in use])
        z = np.array([r.x for r in items])
        pred = [base['fit'](X[:,:j],y,w,z[:,:j]) for j in (23,25)]
        if pairs:
            swap = z[:,:25].copy()
            swap[:,23:] = [pairs[r.lines].x[23:25] for r in items]
            pred.append(base['fit'](X[:,:25],y,w,swap))
        panel = 'dev' if d<=date_map['090'] else 'later'
        err = abs(np.column_stack(pred)-np.array([r.y for r in items])[:,None]).mean(0)
        print('audit',name,panel,d,len(items),*err)
        totals[panel] += len(items)
        by[panel].append(err)
    for panel,values in by.items():
        arr = np.array(values)
        print('mean',name,panel,totals[panel],len(values),*arr.mean(0),
              'wins',*(arr[:,1,None]<arr).sum(0))


for dt,items in samples.items():
    rows = [v for k,v in items.items() if k in common]
    score(str(dt),rows,rows)
pairs = matched(main)
score('local',main,[r for r in main if r.lines in pairs],pairs)
score('alternate',main,alternate)
screen = lambda rows:[r for r in rows if not disputed.intersection(r.lines)]
score('marked',screen(main),screen(main))
score('alt-marked',screen(main),screen(alternate))
