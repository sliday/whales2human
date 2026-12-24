"""Independent source recount, crossed predictions and personal weights."""
import csv
import hashlib
from collections import defaultdict, Counter
from datetime import datetime
from decimal import Decimal as D
from math import log, fsum
from pathlib import Path
from statistics import median
import sys
import numpy as np

root,out = map(Path,sys.argv[1:])
base = Path(__file__).resolve().parents[1]

# Verify independently before parsing any input or reading predictions.
for path, expected in (
    (root/'roles.csv', '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'),
    (root/'dialogues.csv', '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'),
    (base/'galapagos-ocean/extensions/dominica/retag_context.csv',
     'dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda'),
):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: {digest}")
    print("verified SHA-256", path.name, digest)


def read(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream))

ctx = read(base/'galapagos-ocean/extensions/dominica/retag_context.csv')
seq = defaultdict(list)
valid = {}
for i,r in enumerate(read(root/'roles.csv'),2):
    if int(r['Whale'])!=1:
        continue
    s = D(r['TsTo'])
    seq[r['Tag']].append((s,i))
    d = ctx[i-2]
    assert int(d['row'])==i and d['tag']==r['Tag']
    u,w,k = r['Unit'],r['IDN'],r['guy_coda_type']
    if (r['Focal'][:1]!='1' or d['motion']!='ok' or d['dual_credit']!='0' or not d['depth_m']
            or not w.isdigit() or len(w)!=4 or w in ('0000','9999') or len(u)!=1
            or not u.isalpha() or not k or 'NOISE' in k):
        continue
    n = int(r['nClicks'])
    if not 3<=n<=41:
        continue
    gaps = [D(r['ICI'+str(j)]) for j in range(1,n)]
    if min(gaps)<=0:
        continue
    day = datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05'),'%d-%m-%Y').date()
    valid[i] = ((w,k,n),s+sum(gaps),log(sum(gaps)/(n-1)),day,
                int(D(d['depth_m'])>=20)+int(D(d['depth_m'])>=40))

sections = defaultdict(set)
for r in read(root/'dialogues.csv'):
    if r['REC'].startswith('sw061b'):
        sections[D(r['TsTo'])].add(r['REC'][6:9])
block,ts = {},{}
marks = defaultdict(list)
for i,r in enumerate(read(root/'roles.csv'),2):
    rec = r['REC']
    ts[i] = D(r['TsTo'])
    if rec=='sw061b00':
        part, = sections[ts[i]]
        rec += '_'+part
    block[i] = (r["Tag"],rec)
    marks[block[i]].append((ts[i],i,int(r['Whale'])))

lines = [x.split() for x in out.read_text().splitlines() if x.split()]
pairs = {int(x[1]):x for x in lines if x[0]=='source'}
refs = {(x[1],x[2],int(x[3]),x[4],x[5]):list(map(float,x[6:])) for x in lines
        if x[0]=='cell' and x[1] in ('free-depth-main','memory-depth-main')}
fits = {int(x[2]):x for x in lines if x[:2]==['fit','main']}
samples = defaultdict(list)
cues = []
risk = Counter()
for tag,schedule in sorted(seq.items()):
    previous = None
    for (s,i),(t,j) in zip(sorted(schedule),sorted(schedule)[1:]+[(None,None)]):
        ok = (i in valid and j in valid and block[i]==block[j] and
              valid[i][0][0]==valid[j][0][0] and valid[i][1]<t<=s+15)
        prior = sorted(u for u,_,r in marks[block[i]] if r==2 and u<s)
        eligible = (len(prior)>1 and prior[-1]>=s-10 and prior[-1]-15<=prior[-2]<prior[-1])
        if previous is not None:
            risk[eligible,ok] += 1
        if not ok:
            previous = None
            continue
        y = log(t-s)
        w,k,_ = valid[i][0]
        day = valid[i][3]
        band = int(D(ctx[i-2]['depth_m'])>=20)
        line = pairs.pop(i)
        assert line[2:6]==[str(j),str(day),w,k] and abs(y-float(line[6]))<1e-9
        assert list(map(int,line[7:]))==[band,int(bool(prior and prior[-1]>=s-10)),
                                       int(abs(D(ctx[i-2]['vertical_ms']))>=D('.5'))]
        samples[k,band,w,day].append(y)
        if previous is not None and eligible:
            cues.append((i,w,day,previous,log(prior[-1]-prior[-2]),y))
        previous = y
assert not pairs
print('risk',risk)
scores = defaultdict(lambda:defaultdict(list))
for (k,b,w,d),raw in samples.items():
    bins = defaultdict(list)
    for (h,c,u,s),v in samples.items():
        if h==k and abs((d-s).days)>1:
            bins[(2 if w==u else 0)+int(c==b)].append(median(v))
    for name,parts in [('free',[bins[1],bins[2],bins[0]]),
                       ('memory',[bins[2],bins[3],bins[2]+bins[3]])]:
        if all(parts):
            y = median(raw)
            preds = np.array(list(map(median,parts)))
            np.testing.assert_allclose(refs.pop((name+'-depth-main',k,b,w,str(d))),
                                       [y,*preds],rtol=0,atol=1e-9)
            scores[name][w,d].append(abs(preds-y))
assert not refs
rotate = {}
for day in {v[2] for v in cues}:
    subset = [v for v in cues if v[2]==day]
    for n,r in enumerate(subset):
        rotate[r[0]] = subset[n-1][4]
for i,w,d,x,z,y in cues:
    pool = [v for v in cues if abs((d-v[2]).days)>1]
    own = [v for v in pool if v[1]==w]
    if len(own)<3:
        continue

    def weight(rows,sham=False):
        dates = Counter(r[2] for r in rows)
        matrix = []
        rhs = []
        for j,_,dt,a,b,c in rows:
            scale = dates[dt]**-.5
            matrix.append([((rotate[j] if sham else b)-a)*scale])
            rhs.append((c-a)*scale)
        return np.clip(np.linalg.lstsq(matrix,rhs,rcond=None)[0][0],0,1)

    a,b,c = weight(own),weight(pool),weight(own,True)
    p = np.array([x,x+a*(z-x),x+b*(z-x),x+c*(rotate[i]-x)])
    row = fits.pop(i)
    assert row[6:8]==[w,str(d)]
    np.testing.assert_allclose(list(map(float,row[3:6]+row[8:])),[a,b,c,y,*p],atol=1e-9,rtol=0)
    scores['pull'][w,d].append((p-y)**2)
assert not fits
for task,values in scores.items():
    ids = defaultdict(list)
    for (w,d),v in values.items():
        ids[w].append(np.mean(v,0))
    loss = np.mean([np.mean(a,0) for a in ids.values()],0)
    print(task,sum(map(len,values.values())),loss)

# Recompute the conditional diagnostic from CSV clocks and unscaled normal equations.
def features(r):
    i,w,d,x,z,y = r
    age = ts[i]-max(s for s,j,k in marks[block[i]] if k==2 and s<ts[i])
    return [1,x,float(valid[i][1]-ts[i]),float(ctx[i-2]['depth_m']),
            abs(float(ctx[i-2]['vertical_ms'])),float(age),z]


for forward in (False,True):
    results = defaultdict(list)
    signs = []
    for dt in sorted({v[2] for v in cues}):
        fit = [v for v in cues if abs((v[2]-dt).days)>1 and (not forward or v[2]<dt)]
        current = [v for v in cues if v[2]==dt and sum(r[1]==v[1] for r in fit)>=3]
        if not current:
            continue
        counts = Counter(v[2] for v in fit)
        wt = np.array([1/counts[v[2]] for v in fit])
        y = np.array([v[-1] for v in fit])
        errors,slopes = [],[]
        for cols in [list(range(6)),list(range(7)),[0,1],[0,1,6]]:
            X = np.array(list(map(features,fit)))[:,cols]
            U = np.array(list(map(features,current)))[:,cols]
            H = X.T*wt
            beta = np.linalg.solve(H@X,H@y)
            if cols[-1]==6:
                slopes.append(beta[-1])
            errors.append((U@beta-np.array([v[-1] for v in current]))**2)
        print('slopes',forward,dt,*slopes)
        signs.append(slopes)
        for v,e in zip(current,zip(*errors)):
            results[v[1],dt].append(e)
    byid = defaultdict(list)
    for (w,dt),errs in results.items():
        byid[w].append(np.mean(errs,0))
    av = np.array([np.mean(v,0) for v in byid.values()])
    print('audit',forward,sum(map(len,results.values())),len(signs),av.mean(0),
          'positive',(np.array(signs)>0).sum(0),'ID wins',(av[:,::2]>av[:,1::2]).sum(0))

blocks = defaultdict(list)
lookup = {v[0]:v for v in cues}
history = {}
for schedule in seq.values():
    events = sorted(schedule)
    for (s,h),(t,j),(_,i) in zip(events,events[1:],events[2:]):
        if (i in lookup and h in valid and block[h]==block[j]
                and valid[h][0][0]==valid[j][0][0] and valid[h][1]<t<=s+15):
            history[i] = log(t-s)
            blocks[block[i]].append(i)
rot = {i:lookup[v[j-1]][4] for v in blocks.values() if len(v)>1 for j,i in enumerate(v)}
more = [v for v in cues if v[0] in rot]
# Post-review audit. Keep the original folds and record the exact source rows.
previous_row = {}
for schedule in seq.values():
    ordered = sorted(schedule)
    previous_row.update({j:i for (_,i),(_,j) in zip(ordered,ordered[1:])})
donor = {i:v[j-1] for v in blocks.values() if len(v)>1 for j,i in enumerate(v)}


def last_pair(i):
    t = ts[i]
    prior = sorted((s,j) for s,j,r in marks[block[i]] if r==2 and s<t)
    if len(prior)<2 or prior[-1][0]<t-10:
        return None
    (a,h),(b,j) = prior[-2:]
    if not 0<b-a<=15:
        return None
    return h,j


audit = []
for forward in (False,True):
    results = defaultdict(list)
    for dt in sorted({v[2] for v in more}):
        fit = [v for v in more if abs((v[2]-dt).days)>1 and (not forward or v[2]<dt)]
        test = [v for v in more if v[2]==dt and sum(r[1]==v[1] for r in fit)>=3]
        if not test:
            continue
        counts = Counter(v[2] for v in fit)
        wt = np.sqrt([1/counts[v[2]] for v in fit])
        X = np.array([features(v)[:6]+[history[v[0]],v[4],rot[v[0]]] for v in fit+test])
        losses = []
        for add in [[],[7],[8]]:
            M = X[:,list(range(7))+add]
            beta = np.linalg.lstsq(M[:len(fit)]*wt[:,None],np.array([v[-1] for v in fit])*wt,rcond=None)[0]
            if forward and add==[7]:
                actual_beta = beta.copy()
            losses.append((M[len(fit):]@beta-[v[-1] for v in test])**2)
        if forward:
            for v,row,e in zip(test,X[len(fit):],zip(*losses)):
                i,w,_,_,_,y = v
                prev = previous_row[i]
                pair = last_pair(i)
                prior = last_pair(prev)
                identical = pair==last_pair(donor[i])
                fresh = sum(ts[j]>ts[prev] for j in pair)
                tied = any(ts[j]==ts[prev] for j in pair)
                old_loss = None
                if fresh and prior:
                    a,b = prior
                    held = np.r_[row[:7],log(ts[b]-ts[a])]
                    old_loss = (held@actual_beta-y)**2
                audit.append((i,w,dt,identical,fresh,tied,*e,old_loss))
                print('audit-row',i,w,dt,*pair,prior,identical,fresh,tied,*e,old_loss)
        for v,e in zip(test,zip(*losses)):
            results[v[1],dt].append(e)
    byid = defaultdict(list)
    for (w,dt),errs in results.items():
        byid[w].append(np.mean(errs,0))
        print('local-date',forward,w,dt,len(errs),*np.mean(errs,0))
    av = np.array([np.mean(v,0) for v in byid.values()])
    if len(av):
        print('local',forward,len(more),sum(map(len,results.values())),len(results),len(av),
              av.mean(0),'wins',(av[:,0]>av[:,1]).sum(),(av[:,2]>av[:,1]).sum())


def weights(rows):
    counts = Counter((r[1],r[2]) for r in rows)
    dates_per_id = Counter(w for w,d in counts)
    return np.array([1/(len(dates_per_id)*dates_per_id[r[1]]*counts[r[1],r[2]]) for r in rows])


other_path = {int(r[1]):r[2:] for r in lines if r[0]=='update'}
for i,w,d,same,fresh,tied,*errors in audit:
    row = other_path.pop(i)
    assert row[:2]==[str(same),str(fresh)]
    np.testing.assert_allclose([v for v in errors if v is not None],
                               list(map(float,row[2:])),rtol=0,atol=1e-8)
assert not other_path
mass = weights(audit)
for j in (3,4,5):
    for value in sorted(set(r[j] for r in audit)):
        ix = [i for i,r in enumerate(audit) if r[j]==value]
        gain = np.array([[audit[i][k]-audit[i][7] for k in (6,8)] for i in ix])
        print('partition',j,value,len(ix),mass[ix].sum(),*(mass[ix]@gain))

eligible = [r for r in audit if r[-1] is not None]


def compare(rows):
    # History alone, updated period and previous period.
    return weights(rows)@np.array([[r[6],r[7],r[9]] for r in rows])


print('fixed',len(eligible),*compare(eligible))
for j in (1,2):
    for key in sorted(set(r[j] for r in eligible)):
        keep = [r for r in eligible if r[j]==key]
        rest = [r for r in eligible if r[j]!=key]
        print('fixed-group',key,len(keep),*compare(keep),'without',*compare(rest))
