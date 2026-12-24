"""Vertical movement forecast from three non-wearer train openings."""
from collections import Counter,defaultdict
import csv
from datetime import date
from decimal import Decimal as D
import hashlib
from math import log
from pathlib import Path
from runpy import run_path
import sys
from typing import NamedTuple
import numpy as np
from scipy.io import loadmat

exp = Path(__file__).resolve().parents[1]
dev = '106a 114b 119a 061b 078a 085a 090a'.split()
later = '091a 097a 100b 103a 115b 133a 134a'.split()
roles_sha = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
dialogues_sha = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'
bounds_sha = 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'


class Case(NamedTuple):
    day: date
    group: tuple
    issue: D
    lines: tuple
    animal: str
    unit: str
    x: list
    y: float


def read(root,alternate=False):
    reader = run_path(str(exp/'half-second/sections.py'))
    meta = reader['rows'](root/'roles.csv',roles_sha)
    orig = reader['rows'](root/'dialogues.csv',dialogues_sha)
    bounds = reader['rows'](root/'deployments.csv',bounds_sha)
    parts = reader['crosswalk'](meta,orig)
    bounds = {r['tag'][5:]:(D(r['on_whale_s']),D(r['off_whale_s'])) for r in bounds.values()}
    with (exp.parent/'tools/encounters.csv').open() as stream:
        days = {v[5:]:date.fromisoformat(r['date']) for r in csv.DictReader(stream)
                for v in r['views'].split() if v.startswith('S19A:')}
    with (exp/'frame-qc/files.tsv').open() as f:
        files = {n[5:9]:(root/'S06'/n,h) for n,h,*_ in csv.reader(f,delimiter='\t')}
    assert len(files)==27
    for path,h in files.values():
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=h:
                raise ValueError(path.name)
    groups,labels = defaultdict(list),defaultdict(set)
    for i,r in meta.items():
        tag,role = r['Tag'][2:],int(r['Whale'])
        if role==1:
            labels[tag].add((r['IDN'],r['Unit']))
        g = (D(r['ICI1'] or 0),D(r['ICI2'] or 0))
        groups[tag,r['REC'],parts.get(i,'')].append((D(r['TsTo']),i,role,g))
    for tag in (sorted(set(labels)-set(dev+later)) if alternate else dev+later):
        (animal,unit), = labels[tag]
        mat = loadmat(files[tag][0],variable_names=['A','p','pitch','fs'],squeeze_me=True)
        fs = D(str(float(mat['fs'])))
        trace = np.column_stack((mat['p'],mat['pitch'],mat['A'])).astype(float)
        assert trace.shape[1]==5 and fs in (10,D('12.5'))
        blocks = {k:sorted(v) for k,v in groups.items() if k[0]==tag}
        yield tag,days[tag],animal,unit,blocks,bounds[tag],fs,trace


def features(past,triple,trace,fs,u):
    i = lambda d:int((u-d)*fs)
    p = lambda d:trace[i(d),0]
    depth = p(0)
    shallow = int(depth<10)
    x = [depth,log(1+max(depth,0)),shallow]
    for d in (2,5,15,30):
        v = (depth-p(d))/d
        x.extend([v,abs(v)])
    v5 = x[5]
    a = trace[i(5)+1:i(0)+1,2:]
    rms = np.sqrt(np.mean(np.sum((a-a.mean(0))**2,axis=1)))
    x.extend([v5-(p(5)-p(10))/5,v5**2,v5**2*shallow,trace[i(0),1],
              trace[i(0),1]-trace[i(5),1],rms])
    first,b,c = triple
    t = c[0]+D('.8')
    recent = [role for start,_,role,_ in past if t-10<=start<t]
    other = len({r for r in recent if r>1})
    za,zb,zc = (log(sum(r[-1])) for r in triple)
    x.extend([float(b[0]-first[0]),float(c[0]-b[0]),len(recent),other,
              zc,log(c[-1][1]/c[-1][0]),(za+zb)/2,abs(zb-za),zb-za])
    x.extend([(zb-za)*val for val in (abs(v5),shallow,int(other>=2))])
    assert len(x)==29 and np.isfinite(x).all()
    return x


def build(info,offset):
    tag,day,animal,unit,blocks,(on,off),fs,trace = info
    audit = Counter()
    cases = []
    for k,events in sorted(blocks.items()):
        streams = defaultdict(list)
        for mark in events:
            if mark[2]>1:
                streams[mark[2]].append(mark)
        for role,seq in sorted(streams.items()):
            audit['other'] += len(seq)
            freq = Counter(r[0] for r in seq)
            for triple in zip(seq,seq[1:],seq[2:]):
                a,b,c = triple
                if any(freq[r[0]]!=1 for r in triple):
                    audit['tie'] += 1
                    continue
                if not (1<=b[0]-a[0]<=10 and 1<=c[0]-b[0]<=10):
                    audit['spacing'] += 1
                    continue
                if any(min(r[-1])<D('.01') or sum(r[-1])>D('.8') for r in triple):
                    audit['opening'] += 1
                    continue
                t = c[0]+D('.8')
                issue = t+offset
                u = issue-1
                left,right = int((u-30)*fs),int(u*fs)
                i,j = int((issue+1)*fs),int((issue+11)*fs)
                if u-30<on or issue+11>off-30 or left<0 or j>=len(trace):
                    audit['clock'] += 1
                    continue
                if not np.isfinite(trace[left:right+1]).all():
                    audit['past'] += 1
                    continue
                x = features(events,triple,trace,fs,u)
                prior = [v for v in events if v[0]<t]
                assert x==features(prior,triple,trace[:right+1],fs,u)
                if not np.isfinite(trace[[i,j],0]).all():
                    audit['target'] += 1
                    continue
                y = abs((trace[j,0]-trace[i,0])/10)-x[6]
                cases.append(Case(day,k+(role,),t,tuple(v[1] for v in triple),animal,unit,x,y))
                audit['kept'] += 1
    print('support',offset,tag,day,animal,unit,fs,audit)
    return cases


def fit(train,y,w,test,rev=False):
    mu = np.average(train,axis=0,weights=w)
    sd = np.sqrt(np.average((train-mu)**2,axis=0,weights=w))
    sd[sd<1e-9] = 1.
    Y = np.average(y,weights=w)
    z = (train-mu)/sd
    h = z.T*w
    slopes = np.linalg.solve(h@z+np.eye(len(mu)),h@(y-Y))/sd
    pred = Y+(test-mu)@slopes
    if rev:
        return pred,pred-2*test[:,25:]@slopes[25:],slopes[25]
    return pred


def report(name,rows,pred,mask=None):
    if mask is None:
        mask = np.ones(len(rows),bool)
    err = abs(pred-np.array([r.y for r in rows])[:,None])
    for panel,tags in [('dev',dev),('later',later)]:
        means = []
        squares = []
        n = 0
        for tag in tags:
            subset = err[mask & np.array([r.group[0]==tag for r in rows])]
            if not len(subset):
                continue
            n += len(subset)
            means.append(subset.mean(0))
            squares.append((subset**2).mean(0))
            if name=='main':
                print('date',panel,tag,len(subset),*means[-1])
        if not means:
            print('absent',name,panel)
            continue
        e = np.array(means)
        print('result',name,panel,n,len(e),*e.mean(0))
        if name=='main':
            print('mse',panel,*np.mean(squares,0))
            for j,h in [(2,1),(3,0),(3,1),(3,2),(3,4),(3,7),(5,2),(5,3),(5,6)]:
                v = e[:,h]-e[:,j]
                se = v.std(ddof=1)/np.sqrt(len(e))
                print('contrast',panel,j,h,v.mean(),sum(v>0),se)


def evaluate(rows,name):
    x = np.array([r.x for r in rows])
    y = np.array([r.y for r in rows])
    predictions = np.zeros((len(x),8))
    freq = Counter(r.day for r in rows)
    groups = defaultdict(list)
    for j,r in enumerate(rows):
        groups[r.group].append(j)
    keys = sorted(groups)
    draws = 999 if name=='main' else 0
    rand = np.random.default_rng(2303).random((draws,len(keys)))
    signs = np.where(rand<.5,-1,1)[:,[keys.index(r.group) for r in rows]]
    shifted = x.copy()
    for ix in groups.values():
        d = np.roll(x[ix,25],1)
        shifted[ix,25:] = d[:,None]*np.column_stack([np.ones(len(ix)),x[ix,6],x[ix,2],x[ix,20]>=2])
    rolls = np.zeros_like(predictions)
    nulls = {}
    seen = set()
    for day in sorted(freq):
        test = np.array([i for i,r in enumerate(rows) if r.day==day])
        case = rows[test[0]]
        tr = np.array([i for i,r in enumerate(rows) if r.group[0] in dev and abs((r.day-day).days)>1
                       and (name!='id' or r.animal!=case.animal)
                       and (name!='unit' or r.unit!=case.unit)])
        w = np.array([1/freq[rows[i].day] for i in tr])
        for j,width in enumerate([17,23,25]):
            predictions[test,j] = fit(x[tr,:width],y[tr],w,x[test,:width])
        for j,width in [(3,26),(5,29)]:
            a,b,slope = fit(x[tr,:width],y[tr],w,x[test,:width],True)
            predictions[test,j] = a
            predictions[test,j+1] = b
            if j==3 and name=='main' and tuple(tr) not in seen:
                print('coefficient',case.group[0],len(tr),slope)
                seen.add(tuple(tr))
        if name!='main':
            continue
        nulls[day] = np.empty((draws,2))
        for i in range(-1,draws):
            if i==-1:
                z = shifted
            else:
                z = x.copy()
                z[:,25:] *= signs[i,:,None]
            for j,width in [(3,26),(5,29)]:
                p = fit(z[tr,:width],y[tr],w,z[test,:width])
                if i==-1:
                    rolls[test,j] = p
                else:
                    nulls[day][i,(j-3)//2] = np.mean(abs(p-y[test]))
    report(name,rows,predictions)
    if name!='main':
        return
    print('groups',len(groups),'singletons',sum(len(ids)==1 for ids in groups.values()))
    for i,r in enumerate(rows):
        print('row',r.day,'sw'+r.group[0],r.lines[2],r.y,*predictions[i,:7])
        print('window',r.day,r.group,r.issue,*r.lines)
    for panel,tags in [('dev',dev),('later',later)]:
        days = sorted({r.day for r in rows if r.group[0] in tags})
        scores = np.mean([nulls[d] for d in days],axis=0)
        for j,c in enumerate([3,5]):
            real = np.mean([np.mean([abs(predictions[i,c]-y[i]) for i,r in enumerate(rows)
                                     if r.day==d]) for d in days])
            decoy = np.mean([np.mean([abs(rolls[i,c]-y[i]) for i,r in enumerate(rows)
                                      if r.day==d]) for d in days])
            print('random',panel,c,real,decoy,sum(scores[:,j]>real),*np.quantile(scores[:,j],[.025,.5,.975]))
    keep = np.zeros(len(rows),bool)
    last = {}
    for i in sorted(range(len(rows)),key=lambda i:(rows[i].day,rows[i].issue,rows[i].lines[-1])):
        r = rows[i]
        if r.day not in last or r.issue>last[r.day]+42:
            keep[i] = True
            last[r.day] = r.issue
    for lab,mask in [('disjoint',keep),('shallow',x[:,2]==1),('deep',x[:,2]==0),
                     ('one',x[:,20]==1),('multi',x[:,20]>1)]:
        report(lab,rows,predictions,mask)


if __name__=='__main__':
    samples = defaultdict(list)
    for info in read(Path(sys.argv[1])):
        for offset in map(D,('0','-.5','.5')):
            samples[offset].extend(build(info,offset))
    rows = samples[D(0)]
    for name in ['main','id','unit']:
        evaluate(rows,name)
    for tag in dev+later:
        evaluate([r for r in rows if r.group[0]!=tag],'omit-'+tag)
    evaluate([r for r in rows if r.group[0] not in ('061b','106a','091a')],'clock')
    for offset in map(D,('-.5','.5')):
        evaluate(samples[offset],'offset'+str(offset))
