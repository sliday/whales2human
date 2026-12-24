"""Third-click surprise and time to next marked wearer onset. Python 3.11+."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, combinations
from math import exp, log, log2, sqrt
from pathlib import Path
from statistics import mean

HASH = {
    'retag.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2',
}
DEV = ('106a', '114b', '119a', '061b', '078a', '085a', '090a')
TEST = ('091a', '097a', '100b', '103a', '115b', '133a', '134a')
# Same positive wearer ID in S19A. 9999 is unknown, not a match.
SAME = (('078a', '085a'), ('114b', '133a'), ('091a', '097a'))
TOL = 2000  # microseconds
SEC = 1_000_000
EDGES = [x * 1000 for x in (50, 80, 110, 150, 200, 270, 370)]


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    start: int
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def t(self):
        return self.start + sum(self.gaps[:2])

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))

    @property
    def bins(self):
        return tuple(bisect_right(EDGES, x) for x in self.gaps[:2])


def micros(x):
    return round(Decimal(x or '0') * SEC)


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH[path.name]:
        raise ValueError(f'Unexpected input version: {path.name}')
    calls = []
    with path.open(encoding='utf-8-sig', newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            role = int(r['Whale'])
            # Unselected sw133b has 157 blank focal labels and no wearer ID.
            # No such row supplies a forecast or a wearer conflict flag.
            if (r.get('Focal') == '' and r['Tag'] == 'sw133b' and
                    role > 1 and r['IDN'] == '0'):
                continue
            if 'Focal' in r and (float(r['Focal']) != (role == 1) or
                                 (int(r['IDN']) != 0) != (role == 1) or role < 1):
                raise ValueError(f'Role conflict at {i}')
            gaps = []
            for j in range(1, int(r['nClicks'])):
                gap = micros(r.get(f'ICI{j}'))
                if gap <= 0:
                    break
                gaps.append(gap)
            calls.append(Call(i, r['REC'], role, micros(r['TsTo']), tuple(gaps)))
    return calls


def group(items, key):
    groups = defaultdict(list)
    for x in items:
        groups[key(x)].append(x)
    return groups


def similar(a, b):
    return all(abs(x-y) <= TOL for x, y in zip(a, b))


def disputes(calls):
    # Whole-call quality check only. Never feed B's later gaps into a model.
    flags = set()
    for block in group((c for c in calls if c.role == 1 and c.gaps),
                       lambda c: (c.tag[:3], len(c.gaps))).values():
        for a, b in combinations(block, 2):
            if a.tag != b.tag and similar(a.gaps, b.gaps):
                flags.update((a.row, b.row))
    return flags


def concordant(calls, audit):
    by_key = group(audit, lambda c: (c.tag, c.start))
    result = set()
    for c in calls:
        match = by_key.get((c.tag, c.start), [])
        if (len(match) == 1 and match[0].role == c.role and
                len(match[0].gaps[:2]) == len(c.gaps[:2]) and
                similar(match[0].gaps[:2], c.gaps[:2])):
            result.add(c.row)
    return result


def surprise(bins, history):
    x, y = bins
    same = [v for u, v in history if u == x]
    p = (sum(v == y for _, v in history) + .5) / (len(history) + 4)
    q = (same.count(y) + 4*p) / (len(same) + 4)
    return -log2(p), -log2(q), len(same)


@dataclass(frozen=True)
class Forecast:
    a: Call
    prior: tuple
    # Four nested models: pace, raw timing, marginal, conditional
    pace: tuple
    raw: tuple
    extra: tuple
    bits: float

    @property
    def tag(self):
        return self.a.tag

    def features(self, level):
        return sum((self.pace, self.raw, self.extra, (self.bits,))[:level], ())


@dataclass(frozen=True)
class Case:
    f: Forecast
    target: Call
    agree: bool

    @property
    def tag(self):
        return self.f.tag

    @property
    def seconds(self):
        return (self.target.start - self.f.a.t) / SEC


def openings(seq, counts):
    marks = [(t, c.row) for c in seq for t in c.marks]
    clean = []
    for a in seq:
        if a.role <= 1:
            continue
        if len(a.gaps) < 2 or not all(15000 <= x <= 600000 for x in a.gaps[:2]):
            counts['bad_prefix'] += 1
        elif any(r != a.row and a.start-TOL <= t <= a.t and
                 min(abs(t-x) for x in a.marks[:3]) <= TOL for t, r in marks):
            counts['collision'] += 1
        elif any(0 < a.start-c.start <= SEC and len(c.gaps) >= 2 and
                 c.t <= a.t and similar(a.gaps[:2], c.gaps[:2]) for c in seq):
            counts['echo'] += 1
        else:
            clean.append(a)
    return sorted(clean, key=lambda a: (a.t, a.row))


def candidates(seq, counts):
    """Emit forecasts in click-three order before looking up any target."""
    bs = sorted((b for b in seq if b.role == 1), key=lambda b: b.start)
    clean = openings(seq, counts)
    used = set()
    for a in clean:
        hist = [c.bins for c in clean if c.role == a.role and c.t < a.start]
        if not hist:
            counts['no_A_history'] += 1
            continue
        prior = [b for b in bs if b.start < a.start][-2:]
        if not prior or a.start - prior[-1].start > 10*SEC:
            counts['no_recent_B'] += 1
            continue
        if any(a.start <= t <= a.t for b in bs for t in b.marks):
            counts['B_active'] += 1
            continue
        if len(prior) == 2 and prior[0].start == prior[1].start:
            counts['tied_history'] += 1
            continue
        b = prior[-1]
        if b.row in used:
            counts['repeat_B'] += 1
            continue
        used.add(b.row)
        pre = [c for c in seq if a.start-10*SEC <= c.start < a.start]
        interval = (b.start - prior[0].start)/SEC if len(prior) == 2 else 1.
        pace = (log((a.t-b.start)/SEC), log(interval), int(len(prior) == 1),
                sum(c.role == 1 for c in pre))
        u, v = a.gaps[:2]
        raw = (log(u/SEC), log(v/SEC), abs(log(v/u)), (u+v)/SEC,
               sum(c.role > 1 for c in pre), log(1+len(hist)))
        marginal, bits, support = surprise(a.bins, hist)
        yield Forecast(a, tuple(prior), pace, raw, (marginal, log(1+support)), bits)


def select(calls, audit):
    flagged = disputes(calls)
    agree = concordant(calls, audit)
    cases = []
    for tag in DEV + TEST:
        local = [c for c in calls if c.tag == tag]
        if not local:
            continue
        counts = Counter()
        for seq in group(local, lambda c: c.rec).values():
            for f in candidates(seq, counts):
                future = sorted((c for c in seq if c.role == 1 and c.start > f.a.t),
                                key=lambda c: c.start)
                if any(c.row in flagged for c in f.prior):
                    counts['history_dispute'] += 1
                elif not future or future[0].start - f.a.t > 5*SEC:
                    counts['missing_or_late'] += 1
                elif len(future) > 1 and future[0].start == future[1].start:
                    counts['tied_target'] += 1
                elif future[0].start - f.a.t <= SEC//10:
                    counts['early'] += 1
                elif future[0].row in flagged:
                    counts['target_dispute'] += 1
                else:
                    rows = (*f.prior, f.a, future[0])
                    cases.append(Case(f, future[0], all(c.row in agree for c in rows)))
                    counts['scored'] += 1
        assert sum(counts.values()) == sum(c.role > 1 for c in local)
        print(tag, 'series', len(local), 'marks', sum(len(c.marks) for c in local),
              'segments', len({c.rec for c in local}), 'nonfocal', sum(counts.values()), dict(counts))
    assert len({c.target.row for c in cases}) == len(cases)
    return cases


def solve(matrix, rhs):
    """Gaussian elimination with pivoting for the small regularized system."""
    a = [row + [v] for row, v in zip(matrix, rhs)]
    for i in range(len(a)):
        k = max(range(i, len(a)), key=lambda j: abs(a[j][i]))
        a[k], a[i] = a[i], a[k]
        a[i] = [v / a[i][i] for v in a[i]]
        for j in range(len(a)):
            if j != i:
                a[j] = [v-a[j][i]*w for v, w in zip(a[j], a[i])]
    return [row[-1] for row in a]


def ridge(x, y):
    center = mean(y)
    cols = list(zip(*x))
    mu = [mean(c) for c in cols]
    sd = [sqrt(mean((v-m)**2 for v in c)) or 1. for c, m in zip(cols, mu)]
    z = [[(v-m)/s for v in c] for c, m, s in zip(cols, mu, sd)]
    gram = [[sum(a*b for a, b in zip(u, v)) + 10*(i == j)
             for j, v in enumerate(z)] for i, u in enumerate(z)]
    rhs = [sum(a*(b-center) for a, b in zip(u, y)) for u in z]
    coef = [v/s for v, s in zip(solve(gram, rhs), sd)]

    def predict(row):
        return center + sum((a-b)*w for a, b, w in zip(row, mu, coef, strict=True))
    return predict, coef[-1]


def training(rows, tag):
    exclude = next((pair for pair in SAME if tag in pair), (tag,))
    return [r for r in rows if r.tag in DEV and r.tag not in exclude]


def fit(rows, level):
    return ridge([c.f.features(level) for c in rows], [log(c.seconds) for c in rows])


def clip(x):
    return min(log(5), max(log(.1), x))


@dataclass
class Score:
    case: Case
    pred: tuple
    slope: float
    rotated: float | None = None

    @property
    def loss(self):
        return tuple((v-log(self.case.seconds))**2 for v in self.pred)


def score(rows, tags):
    out = []
    for tag in tags:
        test = [r for r in rows if r.tag == tag]
        if not test:
            continue
        train = training(rows, tag)
        models = [fit(train, i) for i in range(1, 5)]
        for block in group(test, lambda c: (c.f.a.rec, c.f.a.role)).values():
            movable = len({c.f.bits for c in block}) > 1
            for c in block:
                pred = tuple(clip(fn(c.f.features(i))) for i, (fn, _) in enumerate(models, 1))
                s = Score(c, pred, models[-1][1])
                if movable:
                    # All nonzero circular shifts: every other score visits once.
                    s.rotated = mean((clip(models[-1][0](c.f.features(3)+(d.f.bits,)))
                                      - log(c.seconds))**2 for d in block if d is not c)
                out.append(s)
    return out


def avg(rows, fn):
    return mean(mean(map(fn, block)) for block in group(rows, lambda s: s.case.tag).values())


def losses(rows):
    return [avg(rows, lambda s: s.loss[i]) for i in range(4)]


def fmt(values):
    return ' '.join(f'{v:.6f}' for v in values)


def report(title, rows):
    if not rows:
        print(title, 'no cases')
        return
    by = group(rows, lambda s: s.case.tag)
    print(title, 'n', len(rows), 'segments', len({s.case.f.a.rec for s in rows}))
    print('tag n pace raw marginal conditional gain slope/log-sec-per-bit')
    gains = []
    for tag, block in by.items():
        ls = losses(block)
        gains.append(ls[2]-ls[3])
        print(tag, len(block), fmt([*ls, gains[-1], block[0].slope]))
    ls = losses(rows)
    print('equal date MSE', fmt(ls), 'gain %', round(100*(1-ls[3]/ls[2]), 4))
    print('equal date MAE s', fmt(avg(rows, lambda s: abs(exp(s.pred[i])-s.case.seconds))
                                   for i in range(4)))
    print('bits marginal conditional', fmt([avg(rows, lambda s: s.case.f.extra[0]),
                                            avg(rows, lambda s: s.case.f.bits)]))
    if len(by) > 1:
        drops = [(sum(gains)-v)/(len(by)-1) for v in gains]
        print('date deletions min/max', fmt([min(drops), max(drops)]),
              'positive dates', sum(g > 0 for g in gains), '/', len(gains))
    movable = [s for s in rows if s.rotated is not None]
    if movable:
        print('movable n', len(movable), 'dates', len({s.case.tag for s in movable}),
              'aligned vs rotations', fmt([avg(movable, lambda s: s.loss[3]),
                                           avg(movable, lambda s: s.rotated)]))
    for label, subset in [('lead>300ms', [s for s in rows if s.case.seconds > .3]),
                          ('concordant', [s for s in rows if s.case.agree])]:
        if subset:
            print(label, len(subset), len({s.case.tag for s in subset}), fmt(losses(subset)))
    for label, fn in [('worst', min), ('best', max)]:
        s = fn(rows, key=lambda x: x.loss[2]-x.loss[3])
        print(label, 'A B rows', s.case.f.a.row, s.case.target.row,
              'bits, actual/marginal/full seconds',
              fmt([s.case.f.bits, s.case.seconds, *map(exp, s.pred[2:])]))


def save(path, scores):
    with path.open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['tag','rec','role','B_before','B_last','A','B_next','lead_s','agree',
                         'marginal_bits','bits','pace_s','raw_s','marginal_s','full_s',
                         'marginal_loss','full_loss','rotation_loss','slope'])
        for s in scores:
            c = s.case
            f = c.f
            writer.writerow([c.tag, f.a.rec, f.a.role,
                             f.prior[0].row if len(f.prior)==2 else '', f.prior[-1].row,
                             f.a.row, c.target.row, c.seconds, int(c.agree), f.extra[0],
                             f.bits, *map(exp, s.pred), *s.loss[2:], s.rotated, s.slope])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('--cases', type=Path)
    args = parser.parse_args()
    retag, original = [read(args.inputs / name) for name in HASH]
    print('S19A')
    rows = select(retag, original)
    dev = score(rows, DEV)
    slope = fit([c for c in rows if c.tag in DEV], 4)[1]
    print('all development slope', slope)
    report('development', dev)
    largest = Counter(s.case.tag for s in dev).most_common(1)[0][0]
    reduced = [r for r in rows if r.tag != largest]
    report('development refit without '+largest, score(reduced, DEV))
    transfer = score(rows, TEST)
    report('later', transfer)
    report('later refit without '+largest, score(reduced, TEST))
    if args.cases:
        save(args.cases, dev + transfer)
    print('S01 overlapping annotations only, no 103a')
    check = select(original, retag)
    report('S01 development', score(check, DEV))
    report('S01 later', score(check, TEST))


if __name__ == '__main__':
    main()
