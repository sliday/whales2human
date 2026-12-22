"""Forecast one more array click from earlier intervals on two directional tracks."""
import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

DIGEST = "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
SEC = 100_000  # 10 microsecond ticks
BIN, MINUTE = 10*SEC, 60*SEC
SEED = 20261222


class Track(NamedTuple):
    name: int
    t: np.ndarray
    way: dict


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check beat-pace-trains.txt from 8f13f38fc")
    days = defaultdict(list)
    for line in path.read_text().splitlines():
        left, right = line.split(" | ")
        day, name, *ticks = left.split()
        first, *directions = right.split()
        way = {int(first)+i: int(d) for i, d in enumerate(directions) if d != "-"}
        days[day].append(Track(int(name), np.cumsum(np.array(ticks, dtype=np.int64)), way))
    return days


def certificate(t):
    """First click by which a retained pace bin is certain without future data."""
    d = np.diff(t)
    count = Counter()
    for i in range(len(d)-5):
        median = np.median(d[max(0, i-5):i+6])
        if 30_000 < median < 2*SEC and 4*abs(d[i]-median) < median:
            b = t[i]//BIN
            count[b] += 1
            if count[b] >= 5:
                return i+6
    return len(t)


class History(NamedTuple):
    t: np.ndarray
    track: np.ndarray
    median: np.ndarray
    past: np.ndarray
    direction: np.ndarray
    target: np.ndarray


def regular(past):
    last = past[:, -5:]
    med = np.sort(last, axis=1)[:, 2]
    ok = (med >= 30_000) & (med <= 2*SEC)
    ok &= (4*abs(last - med[:, None]) <= med[:, None]).all(axis=1)
    return med, ok


def histories(tracks, cutoffs):
    rows = []
    cuts = Counter()
    for tr in tracks:
        t = tr.t
        cuts["clicks"] += len(t)
        cuts["short"] += min(17, len(t))
        if len(t) < 18:
            continue
        past = sliding_window_view(np.diff(t), 12)
        i = np.arange(cutoffs[tr.name], len(t))
        cuts["uncertified"] += len(t)-17-len(i)
        median, ok = regular(past[i-12])
        cuts["irregular"] += int((~ok).sum())
        i = i[ok]
        way = np.array([tr.way.get(b-1, np.nan) for b in t[i]//BIN])
        cuts["no prior bearing"] += int(np.isnan(way).sum())
        good = np.isfinite(way)
        ix = i[good]
        rows.append(History(t[ix], np.full(len(ix), tr.name), median[ok][good], past[ix-12],
                            way[good], np.append(t, -1)[ix+1]))
    if not rows:
        raise ValueError('No track has 18 earlier clicks')
    full = [np.concatenate(v) for v in zip(*rows)]
    order = np.argsort(full[0], kind="stable")
    return History(*(v[order] for v in full)), cuts


def phase_rows(a, b, move, strict, cutoff, cuts):
    """Look up only the latest A click at each B time."""
    offset = move*SEC
    lo, hi = np.searchsorted(b.t, [a.t[cutoff]+offset, a.t[-1]+offset+250_001])
    j = np.arange(lo, hi)
    j = j[b.track[j] != a.name]
    at = b.t[j] - offset
    i = np.searchsorted(a.t, at, side="right")-1
    past = sliding_window_view(np.diff(a.t), 12)[i-12]
    med, ok = regular(past)
    age = at-a.t[i]
    ok &= (age >= (10_000 if strict else 1500)) & (4*age <= 5*med)
    j, age, med, past = j[ok], age[ok], med[ok], past[ok]
    cuts["candidate pairs"] += len(j)
    # Directions in the text are array delays in 0.05 microseconds.
    direction = np.array([a.way.get(k-1, np.nan) for k in (b.t[j]-offset)//BIN])
    apart = abs(direction-b.direction[j]) >= (20_000 if strict else 10_000)
    copies = (abs(past-b.past[j]) <= 150).sum(axis=1) >= 10
    cuts["bearing reject"] += int((~apart).sum())
    cuts["copy"] += int((apart & copies).sum())
    keep = apart & ~copies
    return j[keep], 2*np.pi*age[keep]/med[keep], med[keep]


def correct(train, residual, held):
    """Fit the correction and two unit responses for the artificial signal check."""
    x = np.column_stack((np.cos(train), np.sin(train)))
    z = np.column_stack((np.cos(held), np.sin(held)))
    centered = x-x.mean(axis=0)
    zc = z-x.mean(axis=0)
    rhs = centered.T @ np.column_stack((residual, x))
    w = np.linalg.solve(centered.T @ centered + 20*np.eye(2), rhs)
    return zc @ w, zc @ np.array([-w[1, 0], w[0, 0]]), z


class Data(NamedTuple):
    history: History
    raw: np.ndarray
    cuts: Counter
    # Fields per pair available at decision time: B index, A id, phase, A median.
    pairs: np.ndarray


def prepare(tracks, move=0, strict=False, certified=False):
    cutoffs = {a.name: max(17, certificate(a.t)) if certified else 17 for a in tracks}
    b, cuts = histories(tracks, cutoffs)
    raw = (b.target-b.t-(b.median+b.past[:, -1])/2)/100
    pairs = []
    for a in tracks:
        if len(a.t) > cutoffs[a.name]:
            j, phase, med = phase_rows(a, b, move, strict, cutoffs[a.name], cuts)
            if len(j):
                pairs.append(np.column_stack((j, np.full(len(j), a.name), phase, med)))
    return Data(b, raw, cuts, np.concatenate(pairs) if pairs else np.empty((0, 4)))


def local(data):
    b, raw, cuts, pairs = data
    if not len(pairs):
        return np.empty((0, 9))
    ix = pairs[:, 0].astype(int)
    keys = np.column_stack((pairs[:, 1], b.track[ix], b.t[ix]//MINUTE))
    order = np.lexsort(keys.T[::-1])
    starts = np.flatnonzero(np.any(np.diff(keys[order], axis=0), axis=1))+1
    output = []
    for group, indices in enumerate(np.split(order, starts)):
        k = ix[indices]
        mid = b.t[k[0]]//MINUTE*MINUTE + MINUTE//2
        train = (b.t[k] < mid) & (b.target[k] >= 0) & (b.target[k] < mid)
        test = b.t[k] >= mid
        cuts["calibration"] += int(train.sum())
        cuts["incomplete at split"] += int((~train & ~test).sum())
        if train.sum() < 12:
            cuts["too few prior"] += int(test.sum())
            continue
        if test.any():
            rows = indices[test]
            y = np.clip(raw[k[train]], -50, 50)
            pred, quad, z = correct(pairs[indices[train], 2], y, pairs[rows, 2])
            output.append(np.column_stack((ix[rows], pairs[rows, 1], np.full(len(rows), group), pred, quad, z)))
    return np.concatenate(output) if output else np.empty((0, 9))


class Sample(NamedTuple):
    day: str
    keys: np.ndarray
    weights: np.ndarray
    raw: np.ndarray
    target: np.ndarray
    x: np.ndarray
    z: np.ndarray
    order: np.ndarray
    counts: np.ndarray


def sample(day, data, decisions, clock=False):
    b, raw, cuts, _ = data
    ii = decisions[:, 0].astype(int)
    known = b.target[ii] >= 0
    cuts["unknown pairs"] = int((~known).sum())
    cuts["unknown B"] = len(np.unique(ii[~known]))
    if clock and day == "2017-10-28":
        known &= ~np.isin(b.t[ii]//MINUTE, [40, 41, 42, 43, 220, 221, 222, 223, 226, 227, 228])
    i, rows = ii[known], decisions[known]
    keys = np.column_stack((rows[:, 1], b.track[i], b.t[i])).astype(int)
    _, order, counts = np.unique(i, return_inverse=True, return_counts=True)
    wt = 1/(counts[order]*len(counts))
    y = np.clip(raw[i], -50, 50)
    # Save the two single-track references relative to the midpoint predictor.
    delta = (b.past[i, -1]-b.median[i])/200
    refs = np.column_stack((np.clip(raw[i]-delta, -50, 50), np.clip(raw[i]+delta, -50, 50)))
    return Sample(day, keys, wt, raw[i], y, rows, refs, order, counts)


def shared_features(data):
    b = data.history
    pairs = data.pairs
    i, phase = pairs[:, 0].astype(int), pairs[:, 2]
    drift = np.clip((b.past[i, -3:]-b.median[i, None])/100, -50, 50)
    return np.column_stack((pairs[:, :2], np.ones(len(i)), b.median[i]/SEC, pairs[:, 3]/SEC,
                            drift, np.cos(phase), np.sin(phase)))


def fit(x, y, weight):
    scale = np.sqrt(weight)
    return np.linalg.lstsq(x*scale[:, None], y*scale[:, None], rcond=None)[0]


def held_predictions(samples, day, z=None):
    train = [s for d, s in samples.items() if d != day]
    x = np.concatenate([s.x[:, 2:] for s in train])
    y = np.concatenate([np.column_stack((s.target, s.x[:, -2:])) for s in train])
    weight = np.concatenate([s.weights for s in train])
    if z is None:
        z = samples[day].x[:, 2:]
    return z[:, :-2] @ fit(x[:, :-2], y, weight), z @ fit(x, y, weight)


def score(samples, shared=False, details=False, plant=False):
    rng = np.random.default_rng(SEED)
    common = rng.uniform(0, 2*np.pi, 100)
    losses, calibration, contributions = [], [], []
    injected = defaultdict(list)
    for day, s in samples.items():
        w, y = s.weights, s.target
        if shared:
            base, model = held_predictions(samples, day)
            phase = s.x[:, -2:]
            design = np.column_stack((phase, np.ones(len(y))))
        else:
            model, phase = s.x[:, 3:6], s.x[:, 7:9]
            base = np.zeros_like(model)
            design = s.x[:, [3, 6]]
        before, after = y-base[:, 0], y-model[:, 0]
        loss = np.array([w @ (before**2), w @ (after**2)])
        losses.append(loss)
        saved = before**2-after**2
        changes = np.bincount(s.order, saved)/s.counts
        delta = np.bincount(s.keys[:, 2]//MINUTE, saved*w)
        contributions.extend((float(v), day, j) for j, v in enumerate(delta) if v)
        gram, cross = design.T @ (design*w[:, None]), (design*w[:, None]).T @ before
        potential = cross @ np.linalg.pinv(gram) @ cross
        calibration.append((gram, cross, potential))
        print(day, "pairs", len(y), "B", len(changes), "shared", sum(s.counts > 1),
              "capped", sum(abs(s.raw[np.unique(s.order, return_index=True)[1]]) > 50),
              "better same worse", sum(changes > 0), sum(changes == 0), sum(changes < 0))
        print("losses", *loss, "gain", 1-loss[1]/loss[0], "ceiling", potential/loss[0],
              "last median", *np.sum(w[:, None]*s.z**2, axis=0),
              "MAE", w @ abs(s.raw-base[:, 0]), w @ abs(s.raw-model[:, 0]))
        if shared:
            a = cross[:2]
            print("phase only ceiling", a @ np.linalg.pinv(gram[:2, :2]) @ a / loss[0])
        if details:
            for j, key in enumerate(s.keys):
                print("case", day, *key, y[j], base[j, 0], model[j, 0], design[j, 1], saved[j])
        if plant:
            # Linearity of both fits permits exact refitting by superposition.
            if shared:
                angle = common
            else:
                _, group = np.unique(s.x[:, 2], return_inverse=True)
                angle = rng.uniform(0, 2*np.pi, (max(group)+1, 100))[group]
            def signal(x, angle=angle):
                return x[:, :1]*np.cos(angle)-x[:, 1:]*np.sin(angle)
            start, end = signal(phase-base[:, 1:]), signal(phase-model[:, 1:])
            for amplitude in (2, 5):
                injected[amplitude].append([w @ (before[:, None]+amplitude*start)**2,
                                            w @ (after[:, None]+amplitude*end)**2])

    total = np.sum(losses, axis=0)
    print("equal-date", *(total/len(samples)), "gain", 1-total[1]/total[0])
    for day, loss in zip(samples, losses):
        other = total-loss
        print("without", day, 1-other[1]/other[0])
    gram, cross, separate = map(sum, zip(*calibration))
    print("ceiling common, separate", cross @ np.linalg.pinv(gram) @ cross/total[0], separate/total[0])
    if contributions:
        for v, day, minute in (min(contributions), max(contributions)):
            print("minute contribution", day, minute, v/total[0])
    for amplitude, trials in injected.items():
        b, m = np.sum(trials, axis=0)
        gain = 1-m/b
        print("planted", amplitude, np.median(gain), "passing", sum(gain >= .01), "of", len(gain))


def envelope(constant, linear, square):
    """Extreme fractional gains. Each missing decision has one target across all A choices."""
    def root(best):
        # Known baseline loss alone lower-bounds the denominator.
        worst = constant[1]+sum(2500*linear[:, 2]+50*abs(linear[:, 1])+square[:, 1])
        lo, hi = -worst/constant[0], 1.
        for _ in range(60):
            g = (lo+hi)/2
            fixed = constant[1] - (1-g)*constant[0]
            slope = linear[:, 1] - (1-g)*linear[:, 0]
            intercept = square[:, 1] - (1-g)*square[:, 0]
            # Columns are weighted coefficients of (y - prediction)^2.
            curve = g*linear[:, 2]
            lower = 2500*curve - 50*abs(slope)
            upper = 2500*curve + 50*abs(slope)
            values = lower if best else upper
            if (best and g > 0) or (not best and g < 0):
                interior = abs(slope) < 100*abs(curve)
                values[interior] = -slope[interior]**2 / (4*curve[interior])
            if fixed + (intercept+values).sum() <= 0:
                lo = g
            else:
                hi = g
        return (lo+hi)/2
    return root(False), root(True)


def diagnostics(inputs, samples, details):
    constant = np.zeros(2)
    linear, square = [], []
    upper = np.zeros(2)
    reference = 0.
    for day, s in samples.items():
        data = inputs[day]
        b, pairs = data.history, data.pairs
        i = pairs[:, 0].astype(int)
        ix, order, count = np.unique(i, return_inverse=True, return_counts=True)
        weights = 1/(len(ix)*count[order])
        missing = b.target[i] < 0
        base, full = held_predictions(samples, day, shared_features(data)[:, 2:])
        pred = np.column_stack((base[:, 0], full[:, 0]))
        y = np.clip(data.raw[i[~missing]], -50, 50)
        constant += np.sum(weights[~missing, None]*(y[:, None]-pred[~missing])**2, axis=0)
        for k in np.unique(order[missing]):
            at = order == k
            linear.append([*(-2*weights[at] @ pred[at]), float(weights[at].sum())])
            square.append(weights[at] @ (pred[at]**2))
            if details:
                for j in np.flatnonzero(at):
                    print("unknown", day, int(pairs[j, 1]), b.track[i[j]], b.t[i[j]], *pred[j])
        residual = y - pred[~missing, 0]
        reference += s.weights @ residual**2
        # Recover exact elapsed ticks to avoid rounding across a phase boundary.
        med = pairs[:, 3].astype(int)
        age = np.rint(pairs[:, 2]*med/(2*np.pi)).astype(int)
        quadrant = (age % med)*4//med
        print("quadrant pairs", day, *np.bincount(quadrant, minlength=4),
              "unknown", *np.bincount(quadrant[missing], minlength=4))
        med, age = med[~missing], age[~missing]
        for j, bins in enumerate((8, 16)):
            cells = (age % med)*bins//med
            sums = np.bincount(cells, weights=s.weights*residual)
            mass = np.bincount(cells, weights=s.weights)
            fitted = sums[cells]/mass[cells]
            upper[j] += s.weights @ fitted**2
            print("bin ceiling", day, bins, (s.weights @ fitted**2)/(s.weights @ residual**2))
    for omit in samples:
        retained = {d: s for d, s in samples.items() if d != omit}
        losses = np.zeros(2)
        for day, s in retained.items():
            first, second = held_predictions(retained, day)
            predictions = np.column_stack((first[:, 0], second[:, 0]))
            losses += s.weights @ (s.target[:, None] - predictions)**2
        print("refit without", omit, 1-losses[1]/losses[0])
    print("binned by date", *(upper/reference))
    print("missing", len(linear), "gain range", *envelope(constant, np.array(linear), np.array(square)))


def main(details):
    days = read(Path(__file__).with_name("beat-pace-trains.txt"))
    for name, move, strict in (("primary", 0, False), ("plus", 120, False),
                               ("minus", -120, False), ("strict", 0, True)):
        initial = name == "primary"
        for certified in (False, True):
            inputs = {day: prepare(tracks, move, strict, certified) for day, tracks in days.items()}
            original = inputs
            for shared in (False, True):
                if (not certified and shared) or (certified and not shared and not initial):
                    continue
                method = "shared" if shared else ("certified" if certified else "local")
                inputs = {d: t._replace(cuts=t.cuts.copy()) for d, t in original.items()}
                decisions = {d: (shared_features(t) if shared else local(t)) for d, t in inputs.items()}
                for clock in ([False, True] if initial and method != "certified" else [False]):
                    print("run", name, method, "clock" if clock else "all")
                    sets = {d: sample(d, t, decisions[d], clock) for d, t in inputs.items()}
                    for d, t in inputs.items():
                        print("coverage", d, dict(t.cuts))
                    if any(not len(t.target) for t in sets.values()):
                        print("no comparison on at least one date")
                        continue
                    full = initial and not clock and method != "certified"
                    score(sets, shared, details and full, full)
                    if full and shared:
                        diagnostics(inputs, sets, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--details", action="store_true")
    main(parser.parse_args().details)
