"""Independent reconstruction. Uses augmented least squares for ridge."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from math import floor, log, log1p
from pathlib import Path
import numpy as np
from scipy.io import loadmat

root = Path(sys.argv[1])
repo = Path(__file__).resolve().parents[2]
roster = ['sw'+s for s in '106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a'.split()]
pins = {'roles.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
        'deployments.csv': 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'}
sensors = {}
for line in (repo/'experiments/frame-qc/files.tsv').read_text().splitlines():
    name, sha, *_ = line.split()
    sensors['sw'+name[5:9]] = 'S06/'+name
    pins['S06/'+name] = sha
if len(sensors) != 27:
    raise ValueError('incomplete PRH list')
for path, sha in pins.items():
    with (root/path).open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != sha:
            raise ValueError(path)


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


days = {'sw'+s[5:]: date.fromisoformat(r['date']) for r in read(repo/'tools/encounters.csv')
        for s in r['views'].split() if s.startswith('S19A:')}
bounds = {'sw'+r['tag'][5:]: (D(r['on_whale_s']),D(r['off_whale_s']))
          for r in read(root/'deployments.csv')}
parts = [(D(r['TsTo']),r['REC'][6:9]) for r in read(root/'dialogues.csv')
         if r['REC'].startswith('sw061b')]
blocks = defaultdict(lambda: defaultdict(list))
for i,r in enumerate(read(root/'roles.csv'),2):
    tag, rec = r['Tag'], r['REC']
    if tag not in roster:
        continue
    s = D(r['TsTo'])
    if rec == 'sw061b00':
        part, = {v for t,v in parts if abs(s-t) <= D('.0001')}
        rec += '_'+part
    g,h = (D(r[k] or 'NaN') for k in ['ICI1','ICI2'])
    good = g.is_finite() and h.is_finite() and min(g,h) >= D('.01') and g+h <= D('.8')
    blocks[tag][rec].append((s,i,int(r['Whale']),log(g+h) if good else None,
                             log(h/g) if good else None))


def candidates(tag):
    on,off = bounds[tag]
    for marks in blocks[tag].values():
        for role in {m[2] for m in marks if m[2]>1}:
            stream = sorted(m for m in marks if m[2]==role)
            freq = Counter(m[0] for m in stream)
            for a,b,c in zip(stream,stream[1:],stream[2:]):
                if any(m[3] is None or freq[m[0]]!=1 for m in (a,b,c)):
                    continue
                h,k = b[0]-a[0], c[0]-b[0]
                t = c[0]+D('.8')
                if not (1<=h<=10 and 1<=k<=10 and t-31>=on and t+11<=off-30):
                    continue
                recent = [m[2] for m in marks if t-10<=m[0]<t]
                count = len({r for r in recent if r>1})
                delta = b[3]-a[3]
                ctx = [float(h),float(k),len(recent),count,c[3],c[4],
                       (a[3]+b[3])/2,abs(delta),delta]
                yield t,c[1],ctx


def features(tag):
    data = loadmat(root/sensors[tag],variable_names=('p','pitch','fs','A'),squeeze_me=True)
    p,pitch,A = (data[k] for k in ('p','pitch','A'))
    fs = D(str(data['fs']))
    for t,i,ctx in sorted(candidates(tag)):
        u = t-1
        j = {d:floor((u-d)*fs) for d in (0,2,5,10,15,30)}
        a,b = j[30],j[0]
        if a<0 or b>=min(map(len,(p,pitch,A))):
            continue
        if any(not np.isfinite(v[a:b+1]).all() for v in (p,pitch,A)):
            continue
        depth = p[b]
        surf = float(depth<10)
        x = [depth,log1p(max(0,depth)),surf]
        for d in (2,5,15,30):
            v = (depth-p[j[d]])/d
            x.extend([v,abs(v)])
        speed = (depth-p[j[5]])/5
        acc = A[j[5]+1:b+1]
        rms = np.linalg.norm(acc-acc.mean(axis=0))/np.sqrt(len(acc))
        x.extend([speed-(p[j[5]]-p[j[10]])/5, speed**2,surf*speed**2,
                  pitch[b],pitch[b]-pitch[j[5]],rms])
        x.extend(ctx)
        x.extend([ctx[-1]*abs(speed),ctx[-1]*surf,ctx[-1]*(ctx[3]>=2)])
        yield i,x,abs(speed),floor((t+1)*fs),floor((t+11)*fs),p


def sample(tag):
    rows = []
    eligible = 0
    for i,x,baseline,start,end,p in features(tag):
        eligible += 1
        if end<len(p) and np.isfinite(p[[start,end]]).all():
            y = abs(p[end]-p[start])/10 - baseline
            rows.append((i,x,y))
    print('eligible',days[tag],tag,eligible,len(rows),file=sys.stderr)
    return rows


def forecasts(train, test):
    X = np.array([x for x,y,w in train])
    y = np.array([y for x,y,w in train])
    w = np.array([w for x,y,w in train])
    offset = np.average(X,axis=0,weights=w)
    sd = np.sqrt(np.average((X-offset)**2,axis=0,weights=w))
    sd[sd<1e-9] = 1
    scaled = np.column_stack((np.ones(len(train)),(X-offset)/sd))
    for width in (17,23,25,26,29):
        design = scaled[:,:width+1]*np.sqrt(w[:,None])
        penalty = np.eye(width+1)[1:]
        coef = np.linalg.lstsq(np.vstack((design,penalty)),np.r_[y*np.sqrt(w),np.zeros(width)],
                               rcond=None)[0]
        for sign in ([1,-1] if width>25 else [1]):
            Z = np.array([x for i,x,t in test])
            Z[:,25:] *= sign
            yield coef[0]+((Z-offset)/sd)[:,:width]@coef[1:]


data = {tag:sample(tag) for tag in roster}
errors = {}
for tag,rows in data.items():
    if not rows:
        continue
    train = [(x,y,1/len(data[s])) for s in roster[:7] if abs((days[s]-days[tag]).days)>1
             for i,x,y in data[s]]
    pred = np.column_stack(list(forecasts(train,rows)))
    for (i,x,y),values in zip(rows,pred):
        print('row',days[tag],tag,i,y,*values)
    errors[tag] = np.mean(abs(pred-np.array([y for i,x,y in rows])[:,None]),axis=0)
for tag,error in errors.items():
    print('mae',days[tag],tag,len(data[tag]),*error)
for group in (roster[:7],roster[7:]):
    print('average',*np.mean([errors[t] for t in group if t in errors],axis=0))
