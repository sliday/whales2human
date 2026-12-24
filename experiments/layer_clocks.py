"""Reconstruct #481 on S160W and vary one relative clock per tag pair."""

import argparse
import hashlib
import itertools
import math
import warnings
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import rdata


SOURCE = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
PAIRS = {1: ("241a", "241b"), 3: ("244a", "245a"),
         8: ("255b", "255c"), 9: ("259a", "259b")}
MINUTE = 60000  # milliseconds
SHIFTS = (-20000, 0, 20000)


@dataclass
class Series:
    start: int
    labels: np.ndarray
    depth: np.ndarray
    valid: np.ndarray
    history: dict


def load(path, extra=()):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Expected the S160W supplement at 0a36e4c")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        archive = rdata.read_rda(path)
    m = archive["mtab"]
    mask = archive["fitBool_baseline"]
    if mask.dtype != bool or mask.shape != (len(m),) or not m.index.is_unique:
        raise ValueError("Check baseline flags or R row names")
    tracks = {}
    for tag in itertools.chain(*PAIRS.values(), extra):
        indices = np.flatnonzero(m.ind == "sw19_" + tag)
        subset = m.iloc[indices]
        times, z, strokes, marks = subset[
            ["datetime", "depth_first", "fluken", "BUZZ_pres"]
        ].to_numpy(dtype=float).T
        start = round(float(times[0])*1000)
        clock = start + np.arange(len(times))*MINUTE
        if not np.all(abs(times*1000-clock) < .01) or start % 100:
            raise ValueError(f"Check minute spacing or precision on {tag}")
        if not np.isin(marks[~np.isnan(marks)], (0, 1)).all():
            raise ValueError(f"Invalid flag on {tag}")
        valid = mask[indices] & np.isfinite(z)
        activity = np.isfinite(strokes) & np.isfinite(marks)
        history = {}
        for i in range(5, len(times)):
            if valid[i-5:i+1].all() and activity[i-5:i].all():
                dz = z[i]-z[i-1]
                motion = (z[i], dz, abs(dz), z[i]-z[i-5],
                          strokes[i-1], strokes[i-5:i].mean())
                history[i] = motion, marks[i-5:i]
        tracks[tag] = Series(start, subset.index.to_numpy(), z, valid, history)
    return tracks


@dataclass(frozen=True)
class Trial:
    a: int  # R row name of the cue start
    b: int  # R row name of the decision
    lag: float
    center: float
    mark: int
    stay: int
    x: tuple
    time: int


def direction(caller, recipient, shift):
    # B(i) - shifted A(j) must be in [60,120) seconds. Since both
    # clocks step by one minute, j-i is constant throughout this view.
    skip, excess = divmod(recipient.start-caller.start-shift-MINUTE, MINUTE)
    lag = (MINUTE+excess)/1000
    flow = Counter(B=len(recipient.labels)-len(recipient.history))
    cases = {}
    for i, (b, flags) in recipient.history.items():
        j = i + skip
        if j not in caller.history:
            flow["A"] += 1
            continue
        a, cues = caller.history[j]
        center = (caller.depth[j-1]+caller.depth[j])/2
        gap = center-b[0]
        if min(center, b[0]) < 100:
            flow["shallow"] += 1
        elif abs(gap) > 75:
            flow["outside"] += 1
        elif i+2 >= len(recipient.labels) or not recipient.valid[i+1:i+3].all():
            flow["future"] += 1
        else:
            x = b + a + (flags[-1], flags.mean(), cues[:-1].mean(), gap,
                         abs(gap), abs(gap-2*b[1]), lag)
            hit = max(abs(recipient.depth[i+1:i+3]-center)) <= 75
            row = int(recipient.labels[i])
            cases[row] = Trial(int(caller.labels[j-1]), row, lag, center,
                               int(cues[-1]), int(hit), x, recipient.start+i*MINUTE)
    flow["keep"] = len(cases)
    assert flow.total() == len(recipient.labels)
    return cases, flow


def probes(delta):
    # d = second start minus first start (mod 60 s) at a grid tie.
    knot = (delta + MINUTE//2) % MINUTE - MINUTE//2
    edges = [SHIFTS[0], SHIFTS[-1]]
    if edges[0] < knot < edges[1]:
        edges.insert(1, knot)
    return sorted({0, *edges, *((u+v)//2 for u, v in zip(edges, edges[1:]))})


def support(rows):
    yes = sum(r.mark for r in rows.values())
    hits = sum(r.stay for r in rows.values())
    return yes, len(rows)-yes, hits, len(rows)-hits


def changes(old, new):
    both = [(old[k], r) for k, r in new.items() if k in old]
    return (len(old)-len(both), len(new)-len(both), len(both),
            *(sum(getattr(u, k) != getattr(v, k) for u, v in both)
              for k in ("a", "mark", "center", "stay")))


def inventory(tracks, details):
    cache, stable = {}, {}
    for g, (first, second) in PAIRS.items():
        a, b = tracks[first], tracks[second]
        offsets = probes(b.start-a.start)
        settings = [(d, -d) for d in offsets] + [(s, s) for s in SHIFTS if s]
        for f, r in settings:
            left, fl = direction(a, b, f)
            right, fr = direction(b, a, r)
            assert left.keys().isdisjoint(right)
            rows = cache[g, f, r] = left | right
            if f == r or details:
                print("flow", g, f, r, *((fl+fr)[k] for k in
                      ("B", "A", "shallow", "outside", "future", "keep")))
            if details:
                for t in rows.values():
                    date = datetime.fromtimestamp(t.time/1000, timezone.utc).date()
                    print("trial", g, f, r, t.a, t.b, t.lag, f"{t.center:.9f}",
                          t.mark, t.stay, date)
        ref = cache[g, 0, 0]
        same = set(ref)
        for f, r in settings:
            rows = cache[g, f, r]
            counts = support(rows)
            print("view", g, f, r, *counts, int(min(counts) >= 8), *changes(ref, rows))
            if f == -r:
                same &= {k for k in rows if k in ref and ref[k].a == rows[k].a}
        stable[g] = same
        print("stable", g, len(same), *support({k: ref[k] for k in same}))
    return cache, stable


def fit(x, y, test):
    """Penalized IRLS by augmented least squares; intercept is free."""
    center, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd == 0] = 1.
    design = np.column_stack((np.ones(len(x)), (x-center)/sd))
    reg = np.column_stack((np.zeros(x.shape[1]), np.eye(x.shape[1])*math.sqrt(10)))
    w = np.zeros(design.shape[1])
    for _ in range(50):
        linear = design @ w
        p = np.exp(-np.logaddexp(0., -linear))
        scale = np.sqrt(p*(1-p))
        mat = np.vstack((design*scale[:, None], reg))
        rhs = np.r_[scale*linear + (y-p)/scale, np.zeros(len(reg))]
        nxt = np.linalg.lstsq(mat, rhs, rcond=None)[0]
        if np.max(abs(w-nxt)) < 1e-11:
            return nxt[0]+((test-center)/sd) @ nxt[1:]
        w = nxt
    raise ArithmeticError("Logistic fit did not converge")


def evaluate(groups, stable, lag, label, details=False):
    rows = [t for block in groups.values() for t in block.values()]
    ids = np.repeat(list(groups), [len(block) for block in groups.values()])
    x = np.array([t.x for t in rows])
    if not lag:
        x = x[:, :-1]
    y = np.array([t.stay for t in rows])
    mark = np.array([t.mark for t in rows])
    means, common = [], []
    for g in groups:
        take = ids == g
        if not take.any():
            raise ValueError("No decisions for a whole deployment")
        base, cue = (fit(x[~take], v[~take], x[take]) for v in (y, mark))
        q = np.exp(-np.logaddexp(0., -cue))
        updated = base+math.log(1.5)*(mark[take]-q)
        losses = np.logaddexp(0., np.array([base, updated])*(1-2*y[take]))
        gains = losses[0]-losses[1]
        means.append(gains.mean())
        fixed = np.array([b in stable[g] for b in groups[g]])
        if fixed.any():
            common.append(gains[fixed].mean())
        if label:
            print("fold", label, int(lag), g, len(gains),
                  *(f"{v:.9f}" for v in losses.mean(axis=1)), f"{means[-1]:+.9f}",
                  f"{common[-1]:+.9f}" if fixed.any() else "NA")
            if details:
                for b, p, a, u, gain in zip(groups[g], base, q, updated, gains):
                    print("prediction", label, int(lag), g, b, int(b in stable[g]),
                          *(f"{v:.10f}" for v in (p, a, u, gain)))
    avg = np.mean(means)
    omissions = [(sum(means)-v)/3 for v in means]
    fixed_gain = np.mean(common) if common else math.nan
    if label:
        print("score", label, int(lag), len(rows), f"{avg:+.9f}", f"{fixed_gain:+.9f}",
              *(f"{v:+.9f}" for v in omissions))
    return (avg, fixed_gain, *means, *omissions)


def ties(tracks, cache, stable):
    def keys(block):
        return frozenset((r.a, r.b) for r in block.values())

    choices = []
    for g, (first, second) in PAIRS.items():
        a, b = tracks[first], tracks[second]
        representatives = {}
        for d in [0, *probes(b.start-a.start)]:
            representatives.setdefault(keys(cache[g, d, -d]), d)
        choices.append(list(representatives.values()))
        for s in (-20000, 20000):
            target = keys(cache[g, s, s])
            print("distance", g, s, len(representatives),
                  min(len(target ^ k) for k in representatives))

        knot = (b.start-a.start+MINUTE//2) % MINUTE - MINUTE//2
        if -20000 < knot < 20000:
            for d in (knot-100, knot, knot+100):
                groups = {h: cache[h, 0, 0] for h in PAIRS}
                groups[g] = direction(a, b, d)[0] | direction(b, a, -d)[0]
                score = evaluate(groups, stable, True, None)
                print("near", g, d, len(groups[g]), sum(x > 0 for x in score[2:6]),
                      *(f"{v:+.9f}" for v in score))
    for ds in itertools.product(*choices):
        groups = {g: cache[g, d, -d] for g, d in zip(PAIRS, ds)}
        score = evaluate(groups, stable, False, None)
        print("selection", *ds, sum(map(len, groups.values())),
              *(f"{v:+.9f}" for v in score))


def run(path, details, check_ties):
    tracks = load(path)
    cache, stable = inventory(tracks, details)
    for lag in (True, False):
        for s, expected in zip(SHIFTS, (-.006164, -.003001, .002036)):
            groups = {g: cache[g, s, s] for g in PAIRS}
            score = evaluate(groups, stable, lag, f"caller{s}", details)
            if lag and abs(score[0]-expected) > .000001:
                raise ValueError("Failed to reproduce #481")
        values = []
        for ds in itertools.product(SHIFTS, repeat=len(PAIRS)):
            groups = {g: cache[g, d, -d] for g, d in zip(PAIRS, ds)}
            enough = sum(min(support(block)) >= 8 for block in groups.values())
            score = evaluate(groups, stable, lag, None)
            gain, fixed = score[:2]
            wins = sum(v > 0 for v in score[2:6])
            robust = min(score[6:]) > 0
            values.append((gain, fixed, enough, wins, robust))
            if details:
                print("grid", int(lag), *ds, enough, *(f"{v:+.9f}" for v in score))
        gain, fixed, enough, wins, robust = np.array(values).T
        print("range", int(lag), len(values), *(f"{v:+.9f}" for v in
              (min(gain), max(gain), min(fixed), max(fixed))),
              *(int(a.sum()) for a in (gain > 0, gain >= .002, wins >= 3, robust,
                 enough >= 3, (gain >= .002) & (enough >= 3),
                 (gain >= .002) & (wins >= 3) & (robust > 0), fixed > 0)))
    if check_ties:
        ties(tracks, cache, stable)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("supplement", type=Path)
    cli.add_argument("--details", action="store_true")
    cli.add_argument("--ties", action="store_true", help="Check all selections and both grid ties")
    args = cli.parse_args()
    run(args.supplement, args.details, args.ties)
