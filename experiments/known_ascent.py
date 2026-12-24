"""T-2509. Run from the root with clall.txt and the folder of six S06 MATs."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import count, permutations, product
from pathlib import Path
from statistics import fmean
import sys

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).with_name("behaviour-labels")
ON = {"sw14_106a": 0, "sw14_106b": 12898, "sw14_114a": 0,
      "sw14_114b": 4286, "sw15_100a": 0, "sw15_100b": 2751}
OFF = dict(zip(ON, (30625, 32120, 27988, 23360, 20510, 33920)))
S = 10**9


def checked(path, digest, lf=False):
    data = path.read_bytes()
    if lf:
        data = data.replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError("Check version of " + path.name)
    return data


def inputs(clicks, folder):
    raw = {t: [] for t in ON}
    sha = sha256()
    with clicks.open("rb") as f:
        for line in f:
            sha.update(line)
            row = line.split()
            if len(row) == 4 and (tag := row[2][1:-1].decode()) in ON:
                raw[tag].append(float(row[1]))
    if sha.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Check clall.txt")
    wear = checked(ROOT/"deployments.csv",
                   "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee", True)
    bounds = {r["tag"]: (float(r["on_whale_s"])+30, min(OFF[r["tag"]], float(r["off_whale_s"])-30))
              for r in csv.DictReader(wear.decode().splitlines()) if r["tag"] in ON}
    pins = {name: digest for digest, name in map(str.split, (ROOT/"inputs.sha256").read_text().splitlines())}
    pressure, marks = {}, {}
    for tag in ON:
        path = folder/(tag+"prh10.mat")
        checked(path, pins[path.name])
        mat = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
        p = mat["p"]
        if mat["fs"] != 10 or p.ndim != 1 or len(p) <= OFF[tag]*10:
            raise ValueError(tag)
        pressure[tag] = p
        c = np.unique(raw[tag])
        marks[tag] = c[c <= OFF[tag]]
    return marks, pressure, bounds


def starts(c):
    return np.r_[0, np.flatnonzero(np.diff(c) >= 480)+1]


def deep(p, start, end):
    return end-start >= 300 and np.median(p[int(start*10):int(end*10)+1]) >= 250


def peer(b):
    return b[:-1] + ("a" if b.endswith("b") else "b")


def phase(b, s, l, end, pressure, bounds):
    a = peer(b)
    tick = s+60*int(np.ceil((l+490-s)/60))
    print("scheduled", b, "minute", round((tick-s)/60), "s to last", round(end-tick, 2))
    for d in (-5, 0, 5):
        observed = ahead = quiet = shallow = 0
        for q in range(60):
            u = l+480+q-ON[a]
            t = l+490+q+d-ON[b]
            if not (bounds[a][0]+1 <= u <= bounds[a][1] and bounds[b][0]+121 <= t <= bounds[b][1]):
                continue
            z = depth(pressure[a], u)
            now, past, earlier = (depth(pressure[b], t-i) for i in (0, 60, 120))
            if not np.isfinite([z, now, past, earlier]).all():
                continue
            observed += 1
            shallow += int(z < 100)
            if end > t+ON[b]:
                ahead += 1
                quiet += int(max(past, earlier)-now <= 5)
        print("phase", b, d, "measured ahead ahead_without_rise A_shallow",
              observed, ahead, quiet, shallow)


def comparisons(a, b):
    """Index both starts and every B comparison that outlasts B's age."""
    for j, (r, last) in enumerate(a):
        for i, (s, end) in enumerate(b):
            age = last-s
            if 180 <= abs(s-r) < 900 and age >= 300 and last < end:
                other = tuple(k for k, (x, y) in enumerate(b) if k != i and y-x > age)
                if other:
                    yield j, i, other


def orders(runs, first=None):
    if first is None:
        limits = [max(y, r-300) for (_, y), (r, _) in zip(runs, runs[1:])] + [float('inf')]
    else:
        limits = [next(r for r in first if r > s)-480 for s, _ in runs]
    for lengths in permutations([y-x for x, y in runs]):
        if all(s+v <= cap+6e-8 for (s, _), v, cap in zip(runs, lengths, limits)):
            yield lengths


def move_ends(runs, marks, score):
    """Hold B fixed. Count orders of A preserving the historical comparisons."""
    sums = []
    for strict in (False, True):
        total = [1]*5
        for b in ("sw14_106a", "sw14_114b", "sw15_100a"):
            tag = peer(b)
            a, fixed = runs[tag], runs[b]
            original = set(comparisons(a, fixed))
            assert original and not list(comparisons(fixed, a))
            slots = sorted({j for j, _, _ in original})
            first = None
            if strict:
                first = np.r_[marks[tag][starts(marks[tag])], OFF[tag]] + ON[tag]
            shifts = {j: set() for j in slots}
            counts = [0]*5
            for lengths in orders(a, first):
                moved = [(s, s+d) for (s, _), d in zip(a, lengths)]
                now = set(comparisons(moved, fixed))
                same = now == original and not any(comparisons(fixed, moved))
                for j in slots:
                    shifts[j].add(float(moved[j][1]-a[j][1]))
                changed = all(abs(moved[j][1]-a[j][1]) > 6e-8 for j in slots)
                flags = [1, original <= now, same, changed, changed and same]
                counts = [n+v for n, v in zip(counts, flags)]
            assert counts[2] > 0  # the identity order fits
            total = [n*v for n, v in zip(total, counts)]
            print("orders", 480 if strict else 300, tag, counts,
                  "slot, min/max s", [(j+1, round(min(v), 2), round(max(v), 2))
                                      for j, v in shifts.items()])
            if not strict:
                sums.append(reference(a, fixed, b))
        print("orders all, retained, exact, moved, moved exact", total)
    n = hits = 0
    for parts in product(*sums):
        n += 1
        hits += sum(parts)/5 <= score+1e-9
    print("B orders", list(map(len, sums)), "tail", hits, n, round(hits/n, 7))


def reference(a, b, tag):
    """Check the bounds before dropping A from the historical calculation."""
    span = [y-x for x, y in a]
    shortest = min(y-x for x, y in b)
    slots = []
    for i, (s, _) in enumerate(b):
        for r, _ in a:
            if 180 <= abs(s-r) < 900:
                lo, hi = r-s+min(span), r-s+max(span)
                if lo < 300 or hi >= shortest:
                    raise ValueError("A can change the comparison")
                slots.append(i)
                print("bound", tag, i+1, "B age min/max, shortest B, margin s",
                      *(round(x, 3) for x in (lo, hi, shortest, shortest-hi)))
    return [sum(float(v[i]-fmean(v[:i]+v[i+1:]))/60 for i in slots) for v in orders(b)]


def retrospective(marks, pressure, bounds):
    runs = defaultdict(list)
    for tag, c in marks.items():
        p = pressure[tag]
        for seq in np.split(c, starts(c)[1:]):
            s, l = seq[0], seq[-1]
            if deep(p, s, l) and l+480 <= OFF[tag] and p[int(10*l)] >= 100:
                runs[tag].append((s+ON[tag], l+ON[tag]))
    differences, remain, cases = [], [], []
    for b in ON:
        a = runs[peer(b)]
        for j, i, other in comparisons(a, runs[b]):
            s, end = runs[b][i]
            last = a[j][1]
            others = [runs[b][k][1]-runs[b][k][0] for k in other]
            differences.append((end-s-fmean(others))/60)
            remain.append(end-last)
            cases.append((b, s, last, end))
            print("original", b, i+1, "difference min", round(differences[-1], 2),
                  "seconds left after 480", round(end-last-480, 1))
    print("recount", len(remain), round(fmean(differences), 4),
          "ahead", [sum(int(v > lag) for v in remain) for lag in (480, 490)])
    if len(remain) != 5 or round(fmean(differences), 1) != -2.6:
        raise ValueError("Original cases differ")
    for case in cases:
        phase(*case, pressure, bounds)
    move_ends(runs, marks, fmean(differences))


def shared(x, y, left):
    lo = round(left*S)
    u, v = (arr[(arr >= lo) & (arr < lo+60*S)] for arr in (x, y))
    d = (u[:, None] - v).ravel()
    d = np.sort(d[abs(d) <= 3*S])
    most = (d.searchsorted(d+4000000, side="right") - np.arange(len(d))).max(initial=0)
    return most >= 4 and most*5 >= min(len(u), len(v))


def depth(p, t):
    k = int(np.ceil(10*t))
    return float(np.median(p[k-10:k]))


def motion(p, t):
    now = depth(p, t)
    return [now/200] + [(depth(p, t-d)-now)/(d/2) for d in (60, 120, 300)]


@dataclass
class Row:
    b: str
    run: int
    minute: int
    t: float
    features: list
    stop: bool
    rising: bool
    shallow_a: bool


def prepare(marks, pressure, bounds, shift, counts):
    clipped = {k: c[(c >= bounds[k][0]) & (c <= bounds[k][1])] for k, c in marks.items()}
    for b, y in clipped.items():
        a = peer(b)
        x = clipped[a]
        # All comparisons are on B's clock. Keep unshifted times for indexing A's pressure.
        delta = ON[a]+shift-ON[b]
        lo = max(bounds[b][0], bounds[a][0]+delta)
        hi = min(bounds[b][1], bounds[a][1]+delta)
        xa, yb = np.rint((x+delta)*S).astype('int64'), np.rint(y*S).astype('int64')
        sa = x[starts(x)]
        sb = y[starts(y)]
        for run, s in enumerate(sb, 1):
            for minute in count(5):
                t = s+60*minute
                # Subtracting the two endpoints can round a complete minute down.
                if t > bounds[b][1] or (run < len(sb) and t >= sb[run]):
                    break
                counts['grid'] += 1
                u = t-10-delta
                j = y.searchsorted(t, 'right')
                if t-y[j-1] > 60:
                    counts['stale_B'] += 1
                    continue
                if t-301 < bounds[b][0] or not bounds[a][0]+301 <= u <= bounds[a][1]:
                    counts['coverage'] += 1
                    continue
                k = x.searchsorted(u, 'right')
                if k == 0 or u-x[k-1] >= 540:
                    counts['no_recent_A'] += 1
                    continue
                l, r = x[k-1], sa[sa.searchsorted(u, 'right')-1]
                if u-r < 300 or not 180 <= abs(s-r-delta) < 900:
                    counts['start'] += 1
                    continue
                pa, pb = pressure[a], pressure[b]
                if not (deep(pa, r, l) and deep(pb, s, y[j-1]) and depth(pb, t) >= 100):
                    counts['state'] += 1
                    continue
                windows = [l+delta-60, max(s, r+delta)]
                if min(windows) < lo or max(windows)+60 > min(hi, t-10)+1e-9:
                    counts['window'] += 1
                    continue
                if any(shared(xa, yb, z) for z in windows):
                    counts['shared'] += 1
                    continue
                own, other = motion(pb, t), motion(pa, u)
                if not np.isfinite(own+other).all():
                    counts['invalid'] += 1
                    continue
                features = own+[(t-s)/1800, (j-y.searchsorted(t-60, 'right'))/60]
                stop = u-l >= 480 and pa[int(l*10)] >= 100
                yield Row(b, run, minute, t, features+other+[(u-r)/1800], bool(stop),
                          own[1]*30 > 5 or own[2]*60 > 5, other[0]*200 < 100)


def forecast(rows, pressure, bounds, counts):
    complete, hits = [], []
    for row in rows:
        b = row.b
        if row.t+600 <= bounds[b][1]:
            future = [depth(pressure[b], row.t+j*60) for j in range(1, 11)]
            if np.isfinite(future).all():
                complete.append(row)
                hits.append(int(min(future) < 100))
                continue
        counts['missing'] += 1
        counts['missing_stops'] += int(row.stop)
    if not complete:
        return []
    features = np.array([r.features for r in complete])
    days = np.array([r.b[:-1] for r in complete])
    hits = np.array(hits)
    rotated = {}
    for b in ON:
        group = [r for r in complete if r.b == b]
        for i, r in enumerate(group):
            rotated[b, r.run, r.minute] = group[i-len(group)//2].stop
    scored = []
    for i, row in enumerate(complete):
        ref = np.flatnonzero(days != days[i])
        if not len(ref):
            counts['no_reference'] += 1
            continue
        def rate(n):
            d = ((features[ref, :n]-features[i, :n])**2).sum(axis=1)
            return hits[ref[np.argsort(d, kind='stable')[:40]]].mean()
        own, context = rate(6), rate(11)
        shifted = rotated[row.b, row.run, row.minute]
        pred = np.array([own, context, min(1, context+.1*row.stop), min(1, context+.1*shifted)])
        print('bet', row.b, row.run, row.minute, int(row.stop), int(row.rising),
              int(row.shallow_a), hits[i], *(f'{p:.7f}' for p in pred))
        scored.append((row, (pred-hits[i])**2, hits[i]))
    return scored


def report(label, sample):
    if not sample:
        print(label, 'none')
        return
    runs = defaultdict(list)
    for r, loss, hit in sample:
        runs[r.b, r.run].append(loss)
    dates = defaultdict(list)
    for (b, _), losses in runs.items():
        dates[b[:-1]].append(np.mean(losses, axis=0))
    daily = np.array([np.mean(v, axis=0) for v in dates.values()])
    avg = daily.mean(axis=0)
    gains = daily[:, 1]-daily[:, 2]
    deleted = [np.delete(gains, i).mean() for i in range(len(dates))] if len(dates) > 1 else []
    print(label, 'minutes runs dates hits', len(sample), len(runs), len(dates), sum(h for _, _, h in sample),
          'B context gap rotated', *(f'{v:.7f}' for v in avg), 'gain', round(float(avg[1]-avg[2]), 7),
          'delete', [round(float(x), 7) for x in deleted])
    return avg, deleted


def prefix_check(row, shift, marks, pressure, bounds):
    """Reissue an update with both records physically cut at their decision times."""
    b, t = row.b, row.t
    a = peer(b)
    ends = {b: t, a: t-10-(ON[a]+shift-ON[b])}
    past = {k: marks[k][marks[k] <= end] for k, end in ends.items()}
    p = {k: pressure[k][:int(np.ceil(10*end))] for k, end in ends.items()}
    limits = {k: (bounds[k][0], end) for k, end in ends.items()}
    if row not in prepare(past, p, limits, shift, Counter()):
        raise ValueError("Update changed when future was hidden")
    v = row.features
    print("prefix", b, row.run, row.minute, "B rises 60 120 and A depth",
          *(round(q, 2) for q in (30*v[1], 60*v[2], v[6]*200)))


def run(inputs, shift):
    counts = Counter()
    rows = list(prepare(*inputs, shift, counts))
    for row in rows:
        if row.stop:
            prefix_check(row, shift, *inputs)
    scored = forecast(rows, *inputs[1:], counts)
    stops = [it for it in scored if it[0].stop]
    no_rise = [it for it in stops if not it[0].rising]
    print('offset', shift, 'eligible', len(rows), 'stops', sum(r.stop for r in rows), dict(counts))
    for d in sorted({b[:-1] for b in ON}):
        report(d, [it for it in scored if it[0].b.startswith(d)])
        report(d+' updates', [it for it in stops if it[0].b.startswith(d)])
    full = report('all', scored)
    update = report('updates', stops)
    report('all no rise', [it for it in scored if not it[0].rising])
    still = report('updates no rise', no_rise)
    print('A shallow on updates', sum(r.shallow_a for r, _, _ in stops))
    def nr(sample):
        return len({(r.b, r.run) for r, _, _ in sample})
    support = (nr(stops) >= 3 and len({r.b[:-1] for r, _, _ in stops}) >= 2
               and len({h for _, _, h in stops}) == 2 and nr(no_rise) >= 2)
    if not support:
        return 'inconclusive'
    a, remove = full
    v, _ = update
    ok = v[2] < v[1]
    if shift == 0:
        ok = (min(v[:2])-v[2] >= .005 and a[2] < min(a[1], a[3])
              and min(remove) > 0 and still[0][2] < still[0][1])
    return 'pass' if ok else 'fail'


if __name__ == '__main__':
    data = inputs(*map(Path, sys.argv[1:]))
    retrospective(*data)
    checks = [run(data, shift) for shift in (0, -5, 5)]
    print('primary -5 +5', checks, 'verdict',
          'inconclusive' if checks[0] == 'inconclusive' else
          'candidate' if checks == ['pass']*3 else 'retire')
