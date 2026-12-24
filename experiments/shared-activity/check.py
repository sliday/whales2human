"""Decimal inputs, separate sequence smoother, augmented least squares."""
import csv
from collections import defaultdict, Counter
from datetime import date
from decimal import Decimal as D
from pathlib import Path
from math import log
import sys
import numpy as np
import xlrd

root,out = map(Path,sys.argv[1:3])
base = Path(__file__).resolve().parents[1]


def table(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


dates = {'sw'+v[5:]:date.fromisoformat(r['date']) for r in table(base.parent/'tools/encounters.csv')
         for v in r['views'].split() if v.startswith('S19A:')}
parts = defaultdict(set)
for r in table(root/'dialogues.csv'):
    if r['REC'].startswith('sw061b'):
        parts[D(r['TsTo'])].add(r['REC'][6:9])
data = defaultdict(list)
marks = {}
view = sys.argv[3] if len(sys.argv)>3 else 'first'
if view not in ('first','last','review','labelled','original'):
    raise ValueError(view)
raw = table(root/'roles.csv')
wearers = defaultdict(set)
credited = defaultdict(list)
for j,call in enumerate(raw,2):
    if call['Whale']=='1':
        name = call['Tag']
        d = dates[name]
        wearers[d].add(name)
        n = int(call['nClicks'])
        if 3<=n<=41:
            g = tuple(D(call['ICI'+str(q)]) for q in range(1,n))
            if min(g)>0:
                credited[d].append((j,name,g))
bad = {i for group in credited.values() for i,k,g in group
       if any(k!=h and len(g)==len(v) and max(map(lambda a,b:abs(a-b),g,v))<D('.002')
              for _,h,v in group)}
print('disputed',len(bad))
for i,r in enumerate(raw,2):
    rec,tag,t = r['REC'],r['Tag'],D(r['TsTo'])
    if view in ('first','last'):
        pick = sorted(wearers[dates[tag]])[0 if view=='first' else -1]
        if tag!=pick or i in bad:
            continue
    if view in ('review','labelled') and tag=='sw133b':
        continue
    if view=='review' and tag in ('sw119b','sw090b','sw091b'):
        continue
    part = ''
    if rec=='sw061b00':
        part, = parts[t]
    data[dates[tag],tag+'_'+rec+'_'+part].append((t,i,int(r['Whale'])))
    n = int(r["nClicks"])
    if 3<=n<=41:
        gaps = [D(r["ICI"+str(h)]) for h in range(1,n)]
        if min(gaps)>0:
            marks[i] = (t+sum(gaps),n)
for f in (root/'S04').glob('*.xls'):
    if f.stem in ['sw140b_Coda_19','sw140b_Coda_21','sw140b_Coda_26']:
        continue
    if view in ('first','last') and f.stem in ('sw140b_Coda_27','sw143a_Coda_8'):
        continue
    sh = xlrd.open_workbook(str(f)).sheet_by_index(0)
    if not set(sh.col_values(1)[1:])<={0,1}:
        continue
    dt = date(2018,5,23 if f.stem.startswith('sw143') else 20)
    for j in range(1,sh.nrows):
        vals = [D(str(t)) for t in sh.row_values(j)[4:] if t!='']
        if vals:
            data[dt,f.stem].append((min(vals),j+1,2-int(sh.cell_value(j,1))))
            if 3<=len(vals)<=41 and sh.cell_value(j,0)==len(vals):
                marks[f.stem,j+1] = (max(vals),len(vals))

records = [l.split() for l in out.read_text().splitlines()]
cases = {(r[1],r[2],int(r[3])):r[4:] for r in records if r[0]=='case'}
signals = {(r[2],r[3],int(r[4])):r[5:] for r in records if r[:2]==['cue','five']}
sequences = []
cues = []
for (dt,rec),events in sorted(data.items()):
    chunks = []
    for e in sorted(events):
        if e[2] not in (1,2):
            continue
        if not chunks or e[0]-chunks[-1][-1][0]>30:
            chunks.append([])
        chunks[-1].append(e)
    for chunk in chunks:
        left,num,_ = chunk[0]
        bins = []
        while left+8<=chunk[-1][0]:
            v = [(t,i) for t,i,r in chunk if left<=t<left+8 and r==1]
            n = sum(left<=t<left+8 and r==2 for t,i,r in chunk)
            bins.append((len(v),n,left+8,v))
            left += 8
        if len(bins)<3:
            continue
        name = rec+'@'+str(num)
        bits = (np.array([u[:2] for u in bins])>1).astype(int)
        sequences.append((dt,name,bits))
        for j in range(1,len(bins)-1):
            m,n,edge,v = bins[j]
            if not v:
                continue
            t,i = v[-1]
            info = marks.get((rec,i) if dt.year==2018 else i)
            if not info or info[0]>=edge:
                continue
            y = int(np.all(bits[j+1]!=bits[j]))
            x = [*bits[j-1],*bits[j],m,n,float(edge-t),float(info[0]-t),int(bits[j].all()),int(info[1]==5)]
            r = signals.pop((str(dt),name,j))
            assert int(r[0])==i and int(r[1])==y
            np.testing.assert_allclose(x,np.array(r[7:17],float),atol=1e-8)
            cues.append((dt,x,y,float(r[3]),float(r[4])))
assert not signals
print('cues',len(cues),sum(v[2] for v in cues))


def smooth(seqs):
    # Train via filtered probabilities and backward smoothing conditionals.
    T = np.array([[.85,.15],[.15,.85]])
    p = np.array([[.2]*seqs[0].shape[1],[.8]*seqs[0].shape[1]])
    for _ in range(20):
        count = np.ones((2,2))
        pos = np.ones_like(p)
        mass = np.full((2,1),2.)
        for s in seqs:
            likelihood = np.prod(np.where(s[:,None,:],p,1-p),axis=2)
            f = np.empty_like(likelihood)
            prior = np.full(2,.5)
            for j,e in enumerate(likelihood):
                v = e*prior
                f[j] = v/v.sum()
                prior = f[j]@T
            sm = np.empty_like(f)
            sm[-1] = f[-1]
            cond = f[:-1,:,None]*T
            cond /= cond.sum(1,keepdims=True)
            for j in range(len(f)-2,-1,-1):
                pair = cond[j]*sm[j+1]
                count += pair
                sm[j] = pair.sum(1)
            pos += sm.T@s
            mass += sm.sum(0)[:,None]
        T = count/count.sum(1,keepdims=True)
        p = pos/mass
    return T,p


def forward(model,s):
    T,p = model
    q = np.array([.5,.5])
    out = []
    for obs in s:
        v = q*np.prod(np.where(obs,p,1-p),axis=1)
        q = v@T/v.sum()
        if p.shape[1]==2:
            a,b = p.T
            out.append(q@np.array([(1-a)*(1-b),(1-a)*b,a*(1-b),a*b]).T)
        else:
            out.append(q@p[:,0])
    return np.array(out)


models = {}
for dt in sorted({r[0] for r in sequences}):
    def training(d):
        return d.year<2018 and abs((d-dt).days)>1
    train = [s for d,_,s in sequences if training(d)]
    key = dt if dt.year<2018 else 'May'
    if key not in models:
        models[key] = [smooth([s[:,ix] for s in train]) for ix in [[0,1],[0],[1]]]
    shared,one,two = models[key]
    losses = []
    for d,name,s in sequences:
        if d!=dt:
            continue
        a = forward(one,s[:,:1])
        b = forward(two,s[:,1:])
        ind = np.column_stack([(1-a)*(1-b),(1-a)*b,a*(1-b),a*b])
        joint = forward(shared,s)
        for j in range(1,len(s)-1):
            row = cases.pop((str(d),name,j))
            c,y = s[j:j+2]@[2,1]
            assert [c,y]==list(map(int,row[:2]))
            np.testing.assert_allclose(np.r_[joint[j],ind[j]],np.array(row[2:10],float),rtol=0,atol=1e-8)
            losses.append([-log(joint[j,y]),-log(ind[j,y]),(joint[j,c]-int(c==y))**2,
                           (ind[j,c]-int(c==y))**2])
    print('checked',dt,len(losses),*np.mean(losses,0))
    freq = Counter(d for d,*_ in cues)
    tr = [v for v in cues if training(v[0])]
    te = [v for v in cues if v[0]==dt]
    if not te:
        continue
    wt = np.array([1/freq[r[0]] for r in tr])
    for size in [9,10]:
        X = np.array([v[1][:size] for v in tr])
        mu = np.average(X,0,wt)
        sd = np.sqrt(np.average((X-mu)**2,0,wt))
        sd[sd<1e-10] = 1
        A = np.column_stack([np.ones(len(X)),(X-mu)/sd])
        F = np.vstack([A*np.sqrt(wt[:,None]),np.eye(size+1)[1:]*np.sqrt(.5)])
        y = np.r_[np.array([v[2] for v in tr])*np.sqrt(wt),np.zeros(size)]
        beta = np.linalg.lstsq(F,y,rcond=None)[0]
        for v in te:
            pred = np.clip(np.r_[1,(v[1][:size]-mu)/sd]@beta,0,1)
            assert abs(pred-v[3 if size==10 else 4])<1e-8
assert not cases
