"""Exact fourth-return distribution within local triple-count classes."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from functools import lru_cache
import hashlib
from itertools import product, groupby
from pathlib import Path
from runpy import run_path
import sys
import numpy as np
import xlrd

exp = Path(__file__).resolve().parents[1]
panels = ('S19A','S04','S62R','undated','S05')


def verified(path,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)


def inputs(root):
    by = {name:defaultdict(list) for name in panels}
    reader = run_path(str(exp/'half-second/sections.py'))
    meta = reader['rows'](root/'roles.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    orig = reader['rows'](root/'dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
    parts = reader['crosswalk'](meta,orig)
    with (exp.parent/'tools/encounters.csv').open() as stream:
        days = {'sw'+s[5:]:r['date'] for r in csv.DictReader(stream)
                for s in r['views'].split() if s.startswith('S19A:')}
    for i,r in meta.items():
        role = int(r['Whale'])
        if role not in (1,2):
            continue
        k = (days[r['Tag']],r['Tag'],r['REC'],parts.get(i,''))
        g = [D(r[f'ICI{j}']) for j in range(1,int(r['nClicks']))] if int(r['nClicks'])<=41 else []
        animal = r['IDN'] if role==1 and r['IDN'] not in ('0000','9999') else ''
        by['S19A'][k].append((D(r['TsTo']),i,g,role,animal))

    def add(name,key,i,times,size,role=0):
        g = [b-a for a,b in zip(times,times[1:])] if len(times)==size else []
        by[name][key].append((times[0],i,g,role,''))

    for sh in run_path(str(exp/'may_wearer_join.py'))['load_s04'](root):
        if any(r['focal'] not in (0,1) for r in sh['rows']):
            continue
        for r in sh['rows']:
            t = sorted(D(str(float(x))) for x in r['times'])
            if t:
                add('S04',(sh['date'],sh['stem']),r['line'],t,r['size'],2-int(r['focal']))
    remote = {'CETI22-027':'2022-07-09'}
    for i,d in zip([70,86,104,109,116,157,184,192,205,221,225,232],[1,2,3,4,4,7,10,10,13,13,13,15]):
        remote[f'CETI23-{i:03d}'] = f'2023-03-{d:02d}'
    for line in (exp/'paired-opening.sha256').read_text().splitlines():
        if not line.endswith('.xls'):
            continue
        sha,s = line.split()
        path = root/s
        verified(path,sha)
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        p = 'S62R' if path.stem in remote else 'undated'
        for i in range(sh.nrows):
            t = [D(str(x)) for x in sh.row_values(i) if x!='']
            if len(t)>=2:
                add(p,(remote.get(path.stem,'unknown'),path.stem),i+1,t,len(t))
    assert len(by['S62R'])==13 and len(by['undated'])==20
    verified(root/'birth.csv','a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7')
    with (root/'birth.csv').open() as f:
        for i,r in enumerate(csv.DictReader(f),2):
            g = [D(r[f'ICI{j}'] or 'NaN') for j in range(1,40)]
            while g and (g[-1].is_nan() or not g[-1]):
                g.pop()
            by['S05']['2023-07-08',r['Recording']].append((D(r['TfS']),i,g,0,''))
    return by


def symbol(g,mode):
    if len(g)<2 or len(g)>40 or any(not x.is_finite() or x<=0 for x in g):
        return None
    if mode=='counts':
        return int(len(g)>=4)+int(len(g)>4)
    if mode=='trim':
        g = g[:-1]
        if len(g)<2:
            return None
    ratio = round(g[-1]*(len(g)-1)/sum(g[:-1]),9)
    return int(ratio>=D('.8'))+int(ratio>D('1.25'))


def pieces(block,mode,audit):
    out = []
    prev = end = None
    for t,i,g,role,animal in sorted(block):
        if mode in ('role1','role2') and mode!=f'role{role}':
            continue
        audit['marks'] += 1
        c = symbol(g,mode)
        if c is None or (prev is not None and (t-prev>10 or (mode=='split' and t<end))):
            if out:
                yield out
            out = []
        if c is None:
            audit['invalid'] += 1
            prev = None
            continue
        if mode!='runs' or not out or out[-1][0]!=c:
            out.append((c,i))
        prev,end = t,t+sum(g)
    if out:
        yield out


def hit(a,b,c,d,event='cycle'):
    if event=='end':
        return a==d
    if event=='flat':
        return a==b==c==d
    if event in ('pair','fixed'):
        return a==d and b==c and a!=b
    assert event=='cycle'

    return a==d and a!=b and a!=c and b!=c


def score(s,event="cycle"):
    return sum(hit(*w,event) for w in zip(s,s[1:],s[2:],s[3:]))


def key(s,event='cycle'):
    constraints = None
    if event=='fixed':
        runs = [(a,len(list(g))) for a,g in groupby(s)]
        q = tuple(sum(max(0,n-3) for x,n in runs if x==a) for a in range(3))
        constraints = len(s),runs[0][1],runs[-1][1],q
    return s[:2],s[-2:],tuple(sorted(Counter(zip(s,s[1:],s[2:])).items())),constraints


@lru_cache(maxsize=20000)
def histogram(start,finish,counts,constraints,event="cycle"):
    edges,initial = zip(*counts)
    choices = defaultdict(list)
    for j,(a,b,c) in enumerate(edges):
        choices[a,b].append((c,j))

    def allowed(j,d):
        n,first,last,_ = constraints
        if j<=first and (d==start[0])!=(j<first):
            return False
        if j>=n-last-1 and (d==finish[-1])!=(j>=n-last):
            return False
        return True

    @lru_cache(None)
    def paths(a,b,c,left,remain):
        if not any(left):
            return ((0,1),) if (b,c)==finish and not any(remain) else ()
        out = Counter()
        for d,j in choices[b,c]:
            if left[j]:
                q = remain
                if constraints:
                    if not allowed(constraints[0]-sum(left),d):
                        continue
                    if a==b==c==d:
                        if not remain[d]:
                            continue
                        q = remain[:d]+(remain[d]-1,)+remain[d+1:]
                after = left[:j]+(left[j]-1,)+left[j+1:]
                add = int(a>=0 and hit(a,b,c,d,event))
                for k,n in paths(b,c,d,after,q):
                    out[k+add] += n
        return tuple(sorted(out.items()))
    result = paths(-1,*start,initial,constraints[3] if constraints else ())
    paths.cache_clear()
    return dict(result)


def selftest():
    for n in range(4,10):
        groups = defaultdict(Counter)
        for s in product(range(3),repeat=n):
            groups[key(s)][score(s)] += 1
        for k,g in groups.items():
            assert histogram(*k)==g
    # Group independently by the complete run histogram and edge lengths.
    for n in range(4,10):
        exact = defaultdict(Counter)
        for seq in product(range(3),repeat=n):
            sizes = [(x,len(list(v))) for x,v in groupby(seq)]
            label = (key(seq,'fixed'),tuple(sorted(sizes)))
            exact[label][score(seq,'pair')] += 1
        for (base,_),h in exact.items():
            g = histogram(*base,'fixed')
            assert set(h)==set(g)
            assert all(g[i]*sum(h.values())==h[i]*sum(g.values()) for i in h)
    print('exhaustive through length 9 passed')


def analyze(blocks,mode,panel,rng=None,drop=None,event="cycle",detail=False):
    audit = Counter()
    # Each piece contributes a probability polynomial in the hit count.
    dist = np.ones(1)
    tilt = np.ones(1)
    logmax = 0.
    draws = np.zeros(9999,int)
    details = defaultdict(lambda: np.zeros(7))
    width = 12 if mode=='short' else 24
    for k,v in sorted(blocks.items()):
        if drop and any(x[4]==drop for x in v):
            continue
        details[k[0]]
        audit['blocks'] += 1
        for series in pieces(v,mode,audit):
            audit['strings'] += 1
            for j in range(0,len(series),width):
                chunk = series[j:j+width]
                if len(chunk)<4:
                    audit['tail'] += len(chunk)
                    continue
                s,indices = zip(*chunk)
                h = histogram(*key(s,event),event)
                obs = score(s,event)
                assert obs in h
                prob = np.array([h.get(i,0)/sum(h.values()) for i in range(max(h)+1)])
                mu = prob @ np.arange(len(prob))
                dist = np.convolve(dist,prob)
                alt = prob*np.exp2(np.arange(len(prob)))
                tilt = np.convolve(tilt,alt/alt.sum())
                logmax += np.log10(prob[-1])
                details[k[0]] += (len(s)-3,1,int(len(h)>1),min(h),max(h),mu,obs)
                if rng is not None:
                    cdf = prob.cumsum()
                    cdf[-1] = 1.
                    draws += np.searchsorted(cdf,rng.random(len(draws)),side='right')
                    if len(h)>1:
                        print('movable',panel,*k,indices[0],len(s),obs,mu,h)
    totals = sum(details.values(),np.zeros(7))
    windows,num,var,low,high,mean,actual = totals
    assert np.isclose(dist.sum(),1) and np.isclose(dist @ np.arange(len(dist)),mean)
    tail = dist[::-1].cumsum()[::-1]
    assert np.isclose(tilt.sum(),1)
    power = tilt[tail<=.05].sum()/tilt.sum()
    movable = [r[6]-r[5] for r in details.values() if r[2]>0]
    if rng is not None or detail:
        print('audit',panel,audit)
        for d,row in details.items():
            print('date',panel,d,*row,actual-mean-(row[6]-row[5]))
    if rng is not None:
        print('simulated',panel,(1+sum(draws>=actual))/10000,draws.mean())
    print('score',panel,drop or mode,*totals,actual-mean,len(movable),
          sum(x>1e-10 for x in movable),tail[int(actual)],dist[-1],power,dist[:int(actual)+1].sum(),min((sum(movable)-m for m in movable),default=0),max((sum(movable)-m for m in movable),default=0),logmax)


if __name__=='__main__':
    selftest()
    data = inputs(Path(sys.argv[1]))
    rng = np.random.default_rng(2302)
    for panel in panels:
        analyze(data[panel],'main',panel,rng)
    for panel in panels:
        for mode in ['short','runs','split','counts','trim']:
            analyze(data[panel],mode,panel)
    for mode in ['role1','role2']:
        analyze(data['S19A'],mode,'S19A')
    for lab in sorted({x[4] for b in data['S19A'].values() for x in b if x[4]}):
        analyze(data['S19A'],'main','S19A',drop=lab)
