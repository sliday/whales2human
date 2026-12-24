"""One-second forecast on S19A and S06. See field-plan.md. No network or raw output."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import csv
import math
import numpy as np
from scipy.io import loadmat

LABELS = Path(__file__).resolve().parents[1] / 'behaviour-labels'
TAGS = '106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 134a'.split()
LATER_ENDS = {'119a': 33419, '115b': 3196, '134a': 13469}
SHA = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
SHIFTS = (0., -.5, .5)


@dataclass
class Call:
    line: int
    block: tuple
    focal: str
    marks: tuple
    gaps: tuple
    complete: bool
    wearer: str

    @property
    def start(self):
        return self.marks[0]

    def opened(self, by):
        return len(self.marks) >= 3 and self.marks[2] < by

    def pace(self):
        return math.log((float(self.gaps[0]) + float(self.gaps[1])) / 2)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Check S19A revision')
    tags = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r['Tag'][2:]
            block = tag, r['REC'], r['Bout']
            t = [float(r['TsTo'])]
            g = []
            n = int(r['nClicks'])
            for k in range(1, n):
                x = Decimal(r.get('ICI' + str(k)) or '0')
                if not x.is_finite() or not 0 < x <= 1:
                    break
                g.append(x)
                t.append(t[-1] + float(x))
            assert r['Focal'] in ('1.0', '0.0', '') and math.isfinite(t[0])
            tags[tag].append(Call(i, block, r['Focal'], tuple(t), tuple(g), len(g) == n-1, r['IDN']))
    for calls in tags.values():
        calls.sort(key=lambda c: (c.start, c.line))
    return tags


def disputed(tags):
    # Same day key verified for this release. Used only AFTER issuing the forecasts.
    claimed = defaultdict(list)
    bad = set()
    for tag, calls in tags.items():
        for c in calls:
            if c.focal != '1.0' or not c.complete:
                continue
            group = claimed[tag[:3], len(c.gaps)]
            for o in group:
                if tag != o.block[0] and all(abs(x-y) <= Decimal('.002') for x,y in zip(c.gaps, o.gaps)):
                    bad.update((c.line, o.line))
            group.append(c)
    return bad


def intervals():
    with (LABELS/'deployments.csv').open(encoding='utf8', newline='') as f:
        bounds = {r['tag'][5:]: (int(r['on_whale_s']), int(r['off_whale_s'])) for r in csv.DictReader(f)}
    moved = defaultdict(list)
    with (LABELS/'bouts.csv').open(encoding='utf8', newline='') as f:
        for r in csv.DictReader(f):
            if r['tag_position'] == 'moved':
                moved[r['tag'][5:]].append((int(r['start_s']), int(r['end_s'])))
    return bounds, moved


def sensor(folder, tag):
    digest, name = next(line.split() for line in (LABELS/'inputs.sha256').read_text().splitlines()
                        if line.split()[-1][5:9] == tag)
    file = folder/name
    if sha256(file.read_bytes()).hexdigest() != digest:
        raise ValueError('Check S06 v2: ' + name)
    m = loadmat(file, variable_names=['p','A','fs'], squeeze_me=True)
    p, a, fs = m['p'], m['A'], float(m['fs'])
    assert a.shape == (len(p),3) and fs == (12.5 if tag == '134a' else 10)
    return np.arange(len(p))/fs, p, a


def movement(trace, s):
    clock, pressure, accel = trace
    out = []
    for shift in SHIFTS:
        cuts = np.searchsorted(clock, (s+shift-11) + np.arange(11))
        if min(np.diff(cuts)) <= 0:
            return None
        p = pressure[cuts[0]:cuts[-1]]
        if not (np.isfinite(p).all() and p.min() >= -5 and p.max() <= 1300):
            return None
        spans = list(zip(cuts, cuts[1:]))
        v = np.stack([accel[a:b].mean(axis=0) for a,b in spans])
        norms = np.linalg.norm(v, axis=1)
        if not (np.isfinite(norms).all() and .5 <= norms.min() and norms.max() <= 1.5):
            return None
        v /= norms[:,None]
        angles = np.arccos(np.clip((v[:-1]*v[1:]).sum(axis=1), -1, 1))
        first = pressure[cuts[0]:cuts[1]].mean()
        last = pressure[cuts[-2]:cuts[-1]].mean()
        out.append((math.asinh(last/10), (last-first)/9, math.log1p(angles.sum())))
    return tuple(out)


@dataclass
class Issue:
    cue: Call
    prior: Call
    history: tuple
    motion: tuple
    stale: object

    @property
    def tag(self):
        return self.cue.block[0]


def issue(calls, trace, on, off, counts):
    """No reply selection here. A lock releases on a B start visible by the new deadline."""
    lines = sorted((t, c.line) for c in calls for t in c.marks)
    wearer = [c for c in calls if c.focal == '1.0']
    starts = [c.start for c in wearer]
    blocks = defaultdict(list)
    for c in calls:
        blocks[c.block].append(c)
    issued = []
    lock = -math.inf
    for a in calls:
        if a.focal != '0.0':
            continue
        s, tag = a.start, a.block[0]
        d = s+1
        counts['candidates'] += 1
        if not a.opened(d):
            counts['not_open'] += 1
            continue
        if any(line != a.line for _,line in lines[bisect_left(lines, (s,)):bisect_left(lines, (d,))]):
            counts['collision'] += 1
            continue
        i = bisect_left(starts, s)
        if not i or wearer[i-1].block != a.block or starts[i-1] < max(on, s-60) or not wearer[i-1].opened(s):
            counts['no_prior'] += 1
            continue
        b = wearer[i-1]
        if s-11.5 < on or d+12 > min(off,trace[0][-1]):
            counts['attachment'] += 1
            continue
        if s-11.5 < 3 or (tag == '078a' and s-11.5 <= 4000.1 and s-.5 >= 3998.1):
            counts['fault'] += 1
            continue
        m = movement(trace, s)
        if m is None:
            counts['sensor'] += 1
            continue
        # Given the collision veto there is no B start in [s,d).
        if d <= lock+10 and b.start < lock:
            counts['locked'] += 1
            continue
        lock = d
        past = [c for c in blocks[a.block] if max(on,s-60) <= c.start < s and c.focal]
        recent = [c for c in past if c.start >= s-30]
        old = next((c for c in reversed(past) if c.focal == '0.0'), None)
        z = [c.pace() for c in recent if c.opened(s)]
        h = (b.pace(), math.log1p(s-b.start), math.log1p(sum(c.focal == '1.0' for c in recent)),
             math.log1p(sum(c.focal == '0.0' for c in recent)), math.fsum(z)/len(z) if z else b.pace())
        issued.append(Issue(a, b, h, m, old if old and old.opened(s) else None))
        counts['issued'] += 1
    return issued


@dataclass
class Case:
    x: Issue
    target: Call
    clean: bool
    moved: bool


def outcomes(issued, calls, bad, segments, counts):
    b = [c for c in calls if c.focal == '1.0']
    starts = [c.start for c in b]
    cases = []
    for x in issued:
        d = x.cue.start+1
        j = bisect_left(starts, d)
        if j == len(b) or starts[j] > d+10:
            counts['unlisted'] += 1
        elif starts[j] < d+.25:
            counts['early'] += 1
        elif b[j].block != x.cue.block:
            counts['outside'] += 1
        elif not b[j].opened(math.inf):
            counts['incomplete_opening'] += 1
        else:
            conflict = b[j].line in bad or x.prior.line in bad
            clean = not conflict and b[j].complete and x.prior.complete
            moved = any(l <= d+12 and r > d-12.5 for l,r in segments)
            counts['disputed' if conflict else 'clean' if clean else 'incomplete'] += 1
            cases.append(Case(x, b[j], clean, moved))
    assert len({c.target.line for c in cases}) == len(cases)
    return cases


def grouping(tags, by_wearer=False):
    groups = {t: t for t in TAGS}
    edges = [('090a','091b'), ('097a','100b')]
    if by_wearer:
        carrier = {}
        for tag, seq in tags.items():
            for c in seq:
                if c.focal == '1.0' and c.wearer:
                    day = tag[:3]
                    edges.append((carrier.setdefault(c.wearer, day), day))
    for u,v in edges:
        ids = {groups[k] for k in TAGS if k[:3] in (u[:3],v[:3])}
        if len(ids) > 1:
            for k in TAGS:
                if groups[k] in ids:
                    groups[k] = min(ids)
    return groups


def predict(x, y, group):
    pred = np.empty(len(y))
    slopes = []
    for g in np.unique(group):
        test = group == g
        train = x[~test]
        sd = train.std(0)
        z = (x-train.mean(0))/np.where(sd < 1e-10, 1, sd)
        y0 = y[~test].mean()
        coef = np.linalg.solve(z[~test].T@z[~test] + 10*np.eye(x.shape[1]), z[~test].T@(y[~test]-y0))
        pred[test] = y0 + z[test]@coef
        slopes.append(coef[-1])
    return pred, slopes


def errors(cs, groups, shift=0, cue=None):
    g = np.array([groups[c.x.tag] for c in cs])
    h = np.array([c.x.history for c in cs])
    m = np.column_stack((h, [c.x.motion[shift] for c in cs]))
    a = np.array([c.x.cue.pace() for c in cs]) if cue is None else cue
    y = np.array([c.target.pace() for c in cs])
    p = h[:,0]
    forecasts = {'P':p}
    models = {'H':h, 'HA':np.column_stack((h,a)), 'M':m, 'MA':np.column_stack((m,a))}
    if all(c.x.stale for c in cs):
        models['MS'] = np.column_stack((m,[c.x.stale.pace() for c in cs]))
    for k, x in models.items():
        pred, coef = predict(x,y-p,g)
        forecasts[k] = pred+p
        if k == 'MA':
            beta = coef
    return g, y, forecasts, np.array(beta)


def mean_by_group(g, v):
    return np.mean([v[g == k].mean() for k in np.unique(g)])


def gain(a, b):
    return float(100*(1-b/a)) if a else float('nan')


def score(name, cs, groups, shift=0, detail=False, quiet=False):
    size = len({groups[c.x.tag] for c in cs})
    if size < 2:
        if not quiet:
            print(name, len(cs), size, 'insufficient groups')
        return {}
    g, y, pred, beta = errors(cs, groups, shift)
    mse = {k:(f-y)**2 for k,f in pred.items()}
    rmse = {k:float(np.sqrt(mean_by_group(g,v))) for k,v in mse.items()}
    mae = {k:mean_by_group(g,abs(np.exp(y)-np.exp(v)))*1000 for k,v in pred.items()}
    pct = gain(rmse['M'],rmse['MA'])
    diff = mse['M']-mse['MA']
    out = dict(n=len(cs), groups=size, pct=pct, slopes=int(sum(beta>0)), rmse=rmse, mae=mae)
    if not quiet:
        print(f'{name} n={len(cs)} groups={size} positive_slopes={out["slopes"]} '
              f'gain_MA={pct:+.3f}% gain_HA={gain(rmse["H"],rmse["HA"]):+.3f}% '
              f'gain_M={gain(rmse["H"],rmse["M"]):+.3f}%')
        print('  log_RMSE/ms_MAE', ' '.join(f'{k}={e:.6f}/{mae[k]:.2f}' for k,e in rmse.items()))
    if detail:
        print('group N M_MSE MA_MSE gain_MSE | largest change, cue/target CSV lines and gain')
        for k in dict.fromkeys(g):
            take = g == k
            i = np.flatnonzero(take)[np.argmax(abs(diff[take]))]
            print(k, take.sum(), *(f'{v[take].mean():.7f}' for v in (mse['M'],mse['MA'],diff)),
                  '|', cs[i].x.cue.line, cs[i].target.line, f'{diff[i]:+.7f}')
        print('tag N mean squared error reduction')
        for k in TAGS:
            ids = [i for i,c in enumerate(cs) if c.x.tag == k]
            print(k,len(ids),f'{diff[ids].mean():+.7f}' if ids else '-')
        for label,subset in [('first',TAGS[:7]),('other',TAGS[7:])]:
            ids = [i for i,c in enumerate(cs) if c.x.tag in subset]
            vals = [np.mean([v[[i for i in ids if cs[i].x.tag==tag]].mean()
                     for tag in subset if any(cs[i].x.tag==tag for i in ids)]) for v in (mse['M'],mse['MA'])]
            print(label,'equal-date MSE',len(ids),*(f'{v:.7f}' for v in vals))
    return out


def rotate(cs, groups, base, n=999):
    rng = np.random.default_rng(271224)
    blocks = defaultdict(list)
    for i,c in enumerate(cs):
        blocks[c.x.cue.block].append(i)
    order = [blocks[b] for b in sorted(blocks)]
    a = np.array([c.x.cue.pace() for c in cs])
    changed = sum(len(idx) for idx in order if len(set(a[idx])) > 1)
    g = np.array([groups[c.x.tag] for c in cs])
    m = np.array([c.x.history + c.x.motion[0] for c in cs])
    target = np.array([c.target.pace() for c in cs])
    y = target-m[:,0]
    dist = []
    for _ in range(n):
        x = a.copy()
        for idx in order:
            x[idx] = np.roll(a[idx], rng.integers(0,len(idx)))
        f,_ = predict(np.column_stack((m,x)),y,g)
        statistic = np.sqrt(mean_by_group(g, (f+m[:,0]-target)**2))
        dist.append(gain(base['rmse']['M'],statistic))
    median, upper = np.quantile(dist,[.5,.95])
    print(f'rotations movable={changed}/{len(a)} median={median:+.4f}% p95={upper:+.4f}%',
          'at_least_observed',sum(v>=base['pct'] for v in dist),'of',n)
    return 2*changed > len(a) and base['pct'] > upper


def analysis(all_cases, extended, tags):
    groups = grouping(tags)
    print('primary groups',list(groups.values()))
    cs = [c for c in all_cases if c.clean]
    main = score('clean',cs,groups,detail=True)
    score('label_only',all_cases,groups)
    score('extended_ends',[c for c in extended if c.clean],groups)
    score('not_moved',[c for c in cs if not c.moved],groups)
    alternatives = [score('clock_minus',cs,groups,1),score('clock_plus',cs,groups,2),
                    score('without_2_March',[c for c in cs if c.x.tag != '061b'],groups),
                    score('wearers',cs,grouping(tags,True))]
    stale = score('older_cue',[c for c in cs if c.x.stale],groups)
    if not main:
        return 'inconclusive'
    delete = {}
    if main['groups'] >= 3:
        for k in dict.fromkeys(groups[c.x.tag] for c in cs):
            keep = [c for c in cs if groups[c.x.tag] != k]
            delete[k] = score('',keep,groups,quiet=True)['pct']
        print('omit and refit, %', ' '.join(f'{k}={v:+.3f}' for k,v in delete.items()))
    rotation_ok = rotate(cs,groups,main)
    if main['groups'] < 6:
        return 'inconclusive'
    if main['pct'] <= 0:
        return 'forecast failed'
    passed = (main['pct'] >= 5 and 2*main['slopes'] > main['groups'] and
              main['rmse']['MA'] < main['rmse']['P'] and min(delete.values()) > 0 and
              stale and stale['groups'] >= 4 and stale['rmse']['MA'] < stale['rmse']['MS'] and
              rotation_ok and all(row and row['pct']>0 for row in alternatives))
    return 'lead only' if passed else 'inconclusive'


def run(path,folder):
    tags = read(path)
    bounds, moved = intervals()
    bad = disputed(tags)
    counts, by_tag = Counter(), {}
    all_cases, extended = [], []
    print('CSV rows',sum(map(len,tags.values())),'known wearers disputed',len(bad))
    for tag in TAGS:
        calls = tags[tag]
        trace = sensor(folder,tag)
        on,off = bounds[tag]
        stats = Counter()
        requests = issue(calls,trace,on,off,stats)
        rows = outcomes(requests,calls,bad,moved[tag],stats)
        assert stats['candidates'] == stats['issued']+sum(stats[k] for k in
            ('not_open','collision','no_prior','attachment','fault','sensor','locked'))
        assert stats['issued'] == len(rows)+sum(stats[k] for k in
            ('unlisted','early','outside','incomplete_opening'))
        by_tag[tag] = stats
        counts.update(stats)
        all_cases.extend(rows)
        if tag in LATER_ENDS:
            extra = issue(calls,trace,on,LATER_ENDS[tag],Counter())
            extended.extend(outcomes(extra,calls,bad,moved[tag],Counter()))
        else:
            extended.extend(rows)
    keys = ('candidates not_open collision no_prior attachment fault sensor locked issued '
            'unlisted early outside incomplete_opening disputed incomplete clean').split()
    print('tag total',' '.join(keys))
    for t in TAGS:
        print(t,len(tags[t]),*(by_tag[t][k] for k in keys))
    print('sum',sum(len(tags[t]) for t in TAGS),*(counts[k] for k in keys))
    assert len({c.target.line for c in all_cases}) == len(all_cases)
    print('Distinct clean targets',len({c.target.line for c in all_cases if c.clean}))
    print('Verdict:',analysis(all_cases,extended,tags))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('s19a', type=Path)
    ap.add_argument('s06', type=Path)
    args = ap.parse_args()
    run(args.s19a, args.s06)
