"""Post-score influence and source checks, recorded after 5a0290056. See field-plan.md."""
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import math
import runpy
import sys
import numpy as np

F = runpy.run_path(str(Path(__file__).with_name('field.py')))
MIN = Decimal('.001')
S01_SHA = '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'


def vectors(path):
    view = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as h:
        for i, r in enumerate(csv.DictReader(h), 2):
            gaps = tuple(Decimal(r.get(f'ICI{j}') or '0') for j in range(1,int(r['nClicks'])))
            valid = all(x.is_finite() and 0 < x <= 1 for x in gaps)
            view[r['REC'][:6],Decimal(r['TsTo'])].append((i,gaps,valid,r['REC']))
    return view


def audit(source, retag):
    if sha256(source.read_bytes()).hexdigest() != S01_SHA:
        raise ValueError('Check S01 revision')
    early = vectors(source)
    later = vectors(retag)
    counts = Counter()
    replacement = None
    for key, entries in later.items():
        for i, gaps, full, rec in entries:
            if not full:
                counts['incomplete'] += 1
                continue
            counts['complete'] += 1
            keep = tuple(x for x in gaps if x >= MIN)
            if keep == gaps:
                continue
            counts['flagged'] += 1
            counts['short_marks'] += len(gaps)-len(keep)
            counts['in_opening'] += any(x < MIN for x in gaps[:2])
            if len(entries) == len(early[key]) == 1:
                counts['unique_on_both'] += 1
                j, old, complete, old_rec = early[key][0]
                counts['full_on_both'] += complete
                counts['identical_after'] += (complete and keep == old)
                if i == 3462:
                    assert j == 3368 and complete and keep == old and rec == old_rec
                    replacement = math.log(float(sum(old[:2])/2))
                    print('A',i,'S01',j,'mean opening ms',float(sum(gaps[:2])*500),
                          float(sum(old[:2])*500),'identical remaining intervals',len(old))
    print('S19A rows (short_marks counts intervals)',dict(counts))
    assert replacement is not None
    return replacement


def leverage(cs, groups, replacement):
    g = np.array([groups[c.x.tag] for c in cs])
    m = np.array([c.x.history + c.x.motion[0] for c in cs])
    a = np.array([c.x.cue.pace() for c in cs])
    y = np.array([c.target.pace() for c in cs])
    i, = [j for j,c in enumerate(cs) if c.x.cue.line == 3462]
    base = F['predict'](m,y-m[:,0],g)[0] + m[:,0]
    rmse = lambda v: np.sqrt(F['mean_by_group'](g,(v-y)**2))
    print(f'Observed target opening {1000*np.exp(y[i]):.5f} ms, M {1000*np.exp(base[i]):.5f} ms,',
          f'training cue range {1000*np.exp(min(a[g!=g[i]])):.5f} to {1000*np.exp(max(a[g!=g[i]])):.5f} ms')
    for scenario in ('original','test_only','train_only','both','bound_test'):
        original = a.copy()
        changed = a.copy()
        changed[i] = replacement
        if scenario == 'bound_test':
            pred = np.empty(len(y))
            for k in np.unique(g):
                te = g == k
                aa = a.clip(a[~te].min(),a[~te].max())
                pred[te] = F['predict'](np.column_stack((m,aa)),y-m[:,0],g)[0][te]
        else:
            first, second = original, changed
            if scenario == 'original':
                second = first
            if scenario == 'both':
                first = second
            if scenario == 'test_only':
                first, second = second, first
            # First on the fold holding 115b out, second where 115b is training data.
            u, v = [F['predict'](np.column_stack((m,x)),y-m[:,0],g)[0] for x in (first,second)]
            pred = np.where(g==g[i],u,v)
        pred += m[:,0]
        print(f'{scenario} MA {1000*np.exp(pred[i]):.5f} ms, RMSE {rmse(pred):.7f},',
              f'gain {F["gain"](rmse(base),rmse(pred)):+.4f}%')


def short(x):
    return min(x.gaps[:2]) < MIN


def support(tags, cases):
    """Generous retrospective catalogue check. Do not select or refit on these cases."""
    def candidates(c, others):
        return [z for z in others if c.complete and z.complete and len(c.gaps)==len(z.gaps)
                and all(abs(x-y)<=Decimal('.002') for x,y in zip(c.gaps,z.gaps))]

    totals = Counter()
    print('tag clean other_tag A three offsets roles')
    for tag in F['TAGS']:
        by = Counter()
        group = [c for c in cases if c.x.tag==tag]
        for c in group:
            local = (c.x.prior,c.x.cue,c.target)
            level = 0
            for other,calls in tags.items():
                if other==tag or other[:3]!=tag[:3]:
                    continue
                level = max(level,1)
                p,a,b = (candidates(x,calls) for x in local)
                if a:
                    level = max(level,2)
                for triple in product(p,a,b):
                    if not triple[0].start < triple[1].start < triple[2].start:
                        continue
                    level = max(level,3)
                    offsets = [y.start-x.start for x,y in zip(local,triple)]
                    if max(offsets)-min(offsets) <= .1+1e-10:
                        level = max(level,4)
                        if [x.focal for x in triple]==['0.0','1.0','0.0']:
                            level = 5
            by.update(range(level+1))
        print(tag,*(by[i] for i in range(6)))
        totals.update(by)
    print('sum',*(totals[i] for i in range(6)))


def recording_parts(source, path, folder, tags, bounds, moved, bad, cs):
    """Split sw061b00 as in #2100. Keep Bout. Report differences even if scores agree."""
    earlier = [(start, rec[6:9]) for (tag, start), seq in vectors(source).items()
               if tag == 'sw061b' for _, _, _, rec in seq]
    later = {i:start for (tag, start), seq in vectors(path).items()
             if tag == 'sw061b' for i, _, _, _ in seq}
    old = tags['061b']
    new = []
    parts = defaultdict(set)
    for r in old:
        tag, rec, bout = r.block
        if rec == 'sw061b00':
            part, = {v for t, v in earlier if abs(later[r.line]-t) <= Decimal('.0001')}
            parts[r.block].add(part)
            r = replace(r, block=(tag, rec+'/'+part, bout))
        new.append(r)
    print('March 2 parts', len(set.union(*parts.values())), 'blocks', len(parts),
          'mixed', sum(len(p)>1 for p in parts.values()))
    trace = F['sensor'](folder, '061b')
    def rebuild(seq):
        issues = F['issue'](seq, trace, *bounds['061b'], Counter())
        cases = F['outcomes'](issues, seq, bad, moved['061b'], Counter())
        inputs = [(x.cue.line, x.cue.pace(), x.prior.line, x.history, x.motion,
                   x.stale and (x.stale.line, x.stale.pace())) for x in issues]
        returns = [(z.x.cue.line,z.target.line,z.clean,z.moved) for z in cases]
        return inputs, returns, [z for z in cases if z.clean]
    x0, y0, _ = rebuild(old)
    x1, y1, revised = rebuild(new)
    alt = [z for t in F['TAGS'] for z in (revised if t == '061b' else cs) if z.x.tag == t]
    def blocks(rows):
        groups = defaultdict(list)
        for z in rows:
            groups[z.x.cue.block].append(z.x.cue.line)
        return [groups[b] for b in sorted(groups)]
    b0, b1 = blocks(cs), blocks(alt)
    print('March 2 unchanged inputs, returns, rotation sets, rotation order',
          x0==x1, y0==y1, sorted(b0)==sorted(b1), b0==b1)
    if x0!=x1 or y0!=y1 or b0!=b1:
        groups = F['grouping'](tags)
        main = F['score']('recording_parts',alt,groups)
        F['rotate'](alt,groups,main)


def challenge(source, path, folder):
    tags = F['read'](path)
    replacement = audit(source,path)
    groups = F['grouping'](tags)
    bad = F['disputed'](tags)
    bounds, moved = F['intervals']()
    cs, keep = [], []
    counts = Counter()
    for tag in F['TAGS']:
        calls = tags[tag]
        on,off = bounds[tag]
        issued = F['issue'](calls,F['sensor'](folder,tag),on,off,Counter())
        for c in F['outcomes'](issued,calls,bad,moved[tag],Counter()):
            if not c.clean:
                continue
            cs.append(c)
            x, s = c.x, c.x.cue.start
            flags = [name for name, row in [('A',x.cue), ('P',x.prior), ('target',c.target)] if short(row)]
            if any(row.block == x.cue.block and row.focal and max(s-30,on) <= row.start < s
                   and row.opened(s) and short(row) for row in calls):
                flags.append('recent')
            counts.update(flags)
            if not flags:
                keep.append(c)
    leverage(cs,groups,replacement)
    print('Clean rows touching short openings (flags may overlap)',dict(counts),'excluded',len(cs)-len(keep))
    main = F['score']('screen',keep,groups)
    stale = [c for c in keep if c.x.stale and not short(c.x.stale)]
    F['score']('screen_older',stale,groups)
    F['rotate'](keep,groups,main)
    omit = {k:F['score']('',[c for c in keep if groups[c.x.tag]!=k],groups,quiet=True)['pct']
            for k in dict.fromkeys(groups[c.x.tag] for c in keep)}
    print('omit and refit, %', ' '.join(f'{k}={v:+.3f}' for k,v in omit.items()))
    support(tags,cs)
    recording_parts(source,path,folder,tags,bounds,moved,bad,cs)


if __name__ == '__main__':
    challenge(*map(Path,sys.argv[1:]))
