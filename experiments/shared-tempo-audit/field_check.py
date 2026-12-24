"""Second field calculation by the same analyst. Integer clocks and augmented least squares.

Rebuild the decisions from the source. Call field.py only to compare, including a replay with
future marks removed and future motion unreadable. Use the same CSV and MAT files.
"""
from collections import Counter, defaultdict, namedtuple
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from pathlib import Path
import csv
import math
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
LAB = HERE.parent/'behaviour-labels'
ROSTER = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 134a'.split()
SEC = 10**9
Row = namedtuple('Row','id tag place t marks gaps full b')
Entry = namedtuple('Entry','a p o recent x sensors')
Case = namedtuple('Case','entry target screened')


def rows(path):
    if sha256(path.read_bytes()).hexdigest() != '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856':
        raise ValueError('S19A')
    by_tag = defaultdict(list)
    by_day = defaultdict(list)
    for i, d in enumerate(csv.DictReader(path.read_text(encoding='utf-8-sig').splitlines()),2):
        tag = d['REC'][2:6]
        t = round(Decimal(d['TsTo'])*SEC)
        gaps = []
        for j in range(1,int(d['nClicks'])):
            value = Decimal(d.get('ICI%d'%j) or 0)
            if not 0 < value <= 1:
                break
            gaps.append(round(value*SEC))
        b = d['Whale']=='1'
        assert b == (d['Focal']=='1.0')
        c = Row(i,tag,(d['REC'],d['Bout']),t,list(accumulate(gaps,initial=t)),gaps,
                len(gaps)+1==int(d['nClicks']),b)
        by_tag[tag].append(c)
        if b and c.full:
            by_day[tag[:3]].append(c)
    conflicts = set()
    for seq in by_day.values():
        for u,v in combinations(seq,2):
            if (u.tag!=v.tag and len(u.gaps)==len(v.gaps) and
                    max(abs(a-b) for a,b in zip(u.gaps,v.gaps)) <= 2000000):
                conflicts.update([u.id,v.id])
    return by_tag, conflicts


def motion(mat, s):
    fs = float(mat['fs'].item())
    p = mat['p'].flatten()
    answers = []
    for shift in (0,-SEC//2,SEC//2):
        speeds,gravity = [],[]
        for j in range(10):
            edge = s+shift+(j-11)*SEC
            a,b = (math.ceil(u*fs/SEC) for u in (edge,edge+SEC))
            if a<0 or a==b or not all(-5<=z<=1300 for z in p[a:b]):
                return
            speeds.append(math.fsum(p[a:b])/(b-a))
            v = np.array([math.fsum(col)/(b-a) for col in mat['A'][a:b].T])
            if not .5<=math.hypot(*v)<=1.5:
                return
            gravity.append(v)
        angles = [math.atan2(math.hypot(*np.cross(u,v)),u@v) for u,v in zip(gravity,gravity[1:])]
        answers.append((math.asinh(speeds[-1]/10),(speeds[-1]-speeds[0])/9,math.log1p(math.fsum(angles))))
    return answers


def val(c):
    return math.log((c.marks[2]-c.t)/(2*SEC))


def shown(c,end):
    return len(c.marks)>2 and c.marks[2]<end


def recount(seq,mat,on,off,conflicts):
    seq = sorted(seq,key=lambda r:(r.t,r.id))
    asked, scored = {},[]
    for a in seq:
        s = a.t
        d = s+SEC
        if a.b or not shown(a,d):
            continue
        if any(s<=z<d for r in seq if r.id!=a.id and r.t<d for z in r.marks):
            continue
        if (s-11.5*SEC < on*SEC or d+12*SEC > off*SEC or
                (d/SEC+12)*mat['fs'].item() > len(mat['p'])-1 or
                s<14.5*SEC or (a.tag=='078a' and 3998.6*SEC<=s<=4011.6*SEC)):
            continue
        past = [r for r in seq if max(on*SEC,s-60*SEC)<=r.t<s]
        p = next((r for r in past[::-1] if r.b),None)
        if p is None or p.place!=a.place or not shown(p,s):
            continue
        if any(p.t < item.a.t+SEC and s-item.a.t <= 10*SEC for item in asked.values()):
            continue
        recent = [r for r in past if r.place==a.place and r.t>=s-30*SEC]
        n = len([r for r in recent if r.b])
        seen = [r for r in recent if shown(r,s)]
        avg = math.fsum(val(r) for r in seen)/len(seen) if seen else val(p)
        x = [val(p),math.log1p((s-p.t)/SEC),math.log1p(n),math.log1p(len(recent)-n),avg]
        sensors = motion(mat,s)
        if sensors is None:
            continue
        other = next((r for r in past[::-1] if r.place==a.place and not r.b),None)
        entry = Entry(a,p,other if other and shown(other,s) else None,seen,x,sensors)
        asked[a.id] = entry
    for entry in asked.values():
        d = entry.a.t+SEC
        b = next((r for r in seq if r.b and r.t>=d),None)
        if (b is None or not d+SEC//4<=b.t<=d+10*SEC or b.place!=entry.a.place or len(b.marks)<3 or
            not b.full or not entry.p.full or conflicts.intersection((entry.p.id,b.id))):
            continue
        ok = all(min(c.gaps[:2])>=1000000 for c in [entry.a,entry.p,b,*entry.recent])
        scored.append(Case(entry,b,ok))
    return asked,scored


def recalc(cs, substitute=False):
    key = np.array([{'091b':'090a','100b':'097a'}.get(c.target.tag,c.target.tag) for c in cs])
    p = np.array([c.entry.x[0] for c in cs])
    h = np.array([c.entry.x+list(c.entry.sensors[0]) for c in cs])
    y = np.array([val(c.target) for c in cs])
    cue = np.array([substitute if substitute and c.entry.a.id==3462 else val(c.entry.a) for c in cs])
    answers = []
    for design in [h,np.column_stack((h,cue))]:
        scores = []
        for test in sorted(set(key)):
            mask = key!=test
            dev = design[mask]
            sd = dev.std(axis=0)
            sd[sd<1e-10]=1
            X = np.column_stack((np.ones(len(cs)),(design-dev.mean(axis=0))/sd))
            aug = np.vstack((X[mask],math.sqrt(10)*np.eye(X.shape[1])[1:]))
            rhs = np.r_[y[mask]-p[mask],np.zeros(dev.shape[1])]
            b = np.linalg.lstsq(aug,rhs,rcond=None)[0]
            residual = X[~mask]@b+p[~mask]-y[~mask]
            scores.append(np.mean(residual**2))
        answers.append(scores)
    results = np.array(answers)
    print('cases',len(cs),'RMSE',*(f'{v:.8f}' for v in np.sqrt(np.mean(results,axis=1))),
          'gain %',f'{100*(1-np.sqrt(sum(answers[1])/sum(answers[0]))):+.5f}')
    return results


def check_past(f, seq, trace, on, off, request):
    d = request.cue.start+1
    # Retain catalogue metadata and the support clock but withhold each future mark.
    earlier = [replace(c,marks=tuple(t for t in c.marks if t<d),
                       gaps=c.gaps[:sum(t<d for t in c.marks[1:])],complete=False)
               for c in seq if c.start<d]
    cut = np.searchsorted(trace[0],d-1.5)
    prefix = trace[0],trace[1][:cut],trace[2][:cut]
    items = f['issue'](earlier,prefix,on,off,Counter())
    z = next(r for r in items if r.cue.line==request.cue.line)
    assert (z.history,z.motion,z.cue.pace(),z.stale and z.stale.line)==(
        request.history,request.motion,request.cue.pace(),request.stale and request.stale.line)


def check_links(cases,rows_by_tag):
    """Direct integer-time search centred on each remote cue. Ignore the score."""
    steps = Counter()
    dates = Counter()
    for z in cases:
        p,a,b = z.entry.p,z.entry.a,z.target
        flags = set()
        for tag,seq in rows_by_tag.items():
            if a.tag==tag or tag[:3]!=a.tag[:3]:
                continue
            flags.add(1)
            def partners(row):
                return [(w.t-row.t,w) for w in seq if row.full and w.full
                        and len(w.marks)==len(row.marks)
                        and max(map(lambda x,y:abs(x-y),w.gaps,row.gaps))<=2000000]
            for mid,v in partners(a):
                flags.add(2)
                for lo,u in partners(p):
                    if u.t>=v.t:
                        continue
                    for hi,w in partners(b):
                        if w.t<=v.t:
                            continue
                        flags.add(3)
                        if max(abs(lo-hi),abs(hi-mid),abs(lo-mid))<=SEC//10:
                            flags.add(4)
                            if v.b and not u.b and not w.b:
                                flags.add(5)
        if 5 in flags:
            dates[a.tag]+=1
        steps.update(flags)
    print('second tags',*(steps[i] for i in range(1,6)),dict(dates))


def check(csv_path,folder,source):
    rows_by_tag,bad = rows(csv_path)
    bounds = {r['tag'][5:]:(int(r['on_whale_s']),int(r['off_whale_s']))
              for r in csv.DictReader((LAB/'deployments.csv').read_text().splitlines())}
    hashes = {s.split()[1]:s.split()[0] for s in (LAB/'inputs.sha256').read_text().splitlines()}
    f = runpy.run_path(str(HERE/'field.py'))
    tags = f['read'](csv_path)
    assert f['disputed'](tags)==bad
    cases, primary = [],[]
    issued = 0
    for tag in ROSTER:
        name, = [k for k in hashes if '_'+tag+'prh' in k]
        assert sha256((folder/name).read_bytes()).hexdigest()==hashes[name]
        mat = loadmat(folder/name,variable_names=['fs','p','A'])
        req,good = recount(rows_by_tag[tag],mat,*bounds[tag],bad)
        cases.extend(good)
        trace = f['sensor'](folder,tag)
        attempts = f['issue'](tags[tag],trace,*bounds[tag],Counter())
        assert list(req)==[v.cue.line for v in attempts]
        for x in attempts:
            z = req[x.cue.line]
            assert x.prior.line==z.p.id and (x.stale and x.stale.line)==(z.o and z.o.id)
            np.testing.assert_allclose(z.x,x.history,atol=1e-8,rtol=0)
            np.testing.assert_allclose(z.sensors,x.motion,atol=1e-8,rtol=0)
            check_past(f,tags[tag],trace,*bounds[tag],x)
        issued+=len(req)
        primary.extend(c for c in f['outcomes'](attempts,tags[tag],bad,[],Counter()) if c.clean)
    assert [(z.entry.a.id,z.target.id) for z in cases]==[(z.x.cue.line,z.target.line) for z in primary]
    print('checked decisions and prefix replays',issued,'eligible',len(cases),'disputed rows',len(bad))
    ref = recalc(cases)
    g,y,outputs,_ = f['errors'](primary,f['grouping'](tags))
    actual = [[np.mean((y[g==k]-outputs[model][g==k])**2) for k in sorted(set(g))] for model in ('M','MA')]
    np.testing.assert_allclose(actual,ref,rtol=0,atol=1e-8)
    print('max absolute group MSE discrepancy',f'{np.max(abs(ref-actual)):.3g}')
    if sha256(source.read_bytes()).hexdigest()!='1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
        raise ValueError('S01')
    line = list(csv.DictReader(source.read_text(encoding='utf-8-sig').splitlines()))[3368-2]
    alt = math.log((float(line['ICI1'])+float(line['ICI2']))/2)
    print('alternate input')
    recalc(cases,alt)
    print('screened')
    recalc([z for z in cases if z.screened])
    check_links(cases,rows_by_tag)


if __name__ == '__main__':
    check(*map(Path,sys.argv[1:]))
