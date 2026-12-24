"""Event-triggered follow-up to T-1955. See third-plan.md."""
import sys
from collections import Counter, defaultdict
from itertools import product
from math import radians
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as fixed

NEW = ("16_103a", "16_133a")
ANON = ("16_133b",)
S = fixed.S
# The 17 late nose-up conflicts reported by the original timing audit.
MISSED = {3057, 3058, 3065, 3066, 3071, *range(3073, 3083), 3084, 3110}


def collect(views, shift=0):
    events = []
    for view in views:
        day, rows, signals, stop, step = view
        flow = Counter()
        group = list(fixed.cases(view, shift, flow, third=True))
        events.extend(group)
        if shift:
            continue
        assert sum(flow.values()) == sum(r[3] > 1 for r in rows)
        print("flow", day, dict(flow), "down", sum(e.n == 1 for e in group),
              "faster", sum(e.q > 0 for e in group),
              "already", sum(e.n*e.base[7] > 0 for e in group))
        if day == "15_100b":
            kept = {e.line for e in group}
            marks, owners = zip(*sorted((x, i) for t, i, _, _ in rows for x in t))
            for t, i, _, _ in rows:
                if i in MISSED:
                    cue = fixed.prefix(t, i, marks, owners, third=True)
                    print("missed", i, "kept" if i in kept else cue)
        if day in NEW + ANON:
            # Retrospective attachment check. Never a selection criterion.
            deep = np.flatnonzero(signals[:, 0] > 20)
            print("deep ticks", day, deep[0]*step/S, deep[-1]*step/S)
    return events


def describe(events, predict, pred, loss, wait):
    for e, p in zip(events, pred):
        print("case", e.day, e.line, e.rec, e.n, f"{e.q:.5f}", wait[e.day, e.line]/S,
              e.n*e.base[7] > 0, *(f"{v:.10f}" for v in (e.y, *p[2:])))

    def subset(label, cond):
        sel = np.array([cond(e) for e in events])
        return fixed.report(label, [e for e, ok in zip(events, sel) if ok], loss[sel])

    for side in (-1, 1):
        subset("nose "+str(side), lambda e: e.n == side)
    subset("still opposed", lambda e: e.n*e.base[7] < 0 and e.n*(e.base[4]+e.base[8]) < 0)
    gains = []
    for day in dict.fromkeys(e.day for e in events):
        mse = subset(day, lambda e: e.day == day)
        gains.append(mse[2]-mse[3])
        subset("omit "+day, lambda e: e.day != day)
    gains = np.array(gains)
    boot = np.mean(list(product(gains, repeat=len(gains))), axis=1)
    print("gain", gains.mean(), "percentiles", np.percentile(boot, [2.5, 97.5]))
    fixed.rotations(events, predict, gains)
    swapped = predict(events, np.array([-e.q for e in events]))
    fixed.report("reverse gaps", events, fixed.errors(events, swapped))


def run(label, events, wait, detail=False):
    train = [e for e in events if e.day in fixed.TRAIN]
    predict, slope = fixed.fit(train)
    print(label, "fit", len(train), "slope", slope)
    for name, days in [("reuse", fixed.TEST), ("new", NEW), ("anonymous", ANON)]:
        test = [e for e in events if e.day in days]
        if not test:
            print(label, name, "empty")
            continue
        pred = predict(test)
        loss = fixed.errors(test, pred)
        fixed.report(label+" "+name, test, loss)
        if detail:
            describe(test, predict, pred, loss, wait)


def paired_timing(a, b, adult, other, view):
    """Prefix ambiguity and movement by click three. Full matches are retrospective."""
    _, _, motion, stop, step = view
    marks, owners = zip(*sorted((x, i) for seq, i, _, _ in other for x in seq))
    t = next(seq for seq, i, _, _ in adult if i == a)
    u = next(seq for seq, j, _, _ in other if j == b)
    clash = fixed.prefix(u, b, marks, owners, third=True) == "clash"

    def count(seq, pool):
        gaps = np.diff(seq[:3])
        return sum(len(x) >= 3 and max(abs(np.diff(x[:3])-gaps)) <= S//500
                   for x, *_ in pool)

    def read(end):
        assert S//2 <= end < stop
        bins = range((end-S//2+step-1)//step, (end+step-1)//step)
        data = motion[bins.start:bins.stop]
        assert len(data) and np.isfinite(data).all()
        return np.median(data, axis=0), set(bins)

    def contrast(x):
        return 2*x[1]-x[0]-x[2]

    print("opening", a, b, count(u, adult), count(t, other),
          "signs", np.sign(contrast(t)), np.sign(contrast(u)), "clash", clash)
    for lag in (0, -S//2, S//2):
        (d, p), start = read(u[0]+lag)
        (old, _), _ = read(u[0]+lag-2*S)
        (now, _), end = read(u[2]+lag)
        print("motion", b, lag/S, "pitch, before, through", *np.round(
              [np.degrees(p), d-old, now-d], 6), "conflict", (d-old)*p > 0,
              "ticks", len(start), len(end), "shared", len(start & end))


def diagnostics(views, primary):
    """Post-score checks. Never change selection or forecasts above."""
    predict, _ = fixed.fit([e for e in primary if e.day in fixed.TRAIN])
    by_day = {v[0]: v for v in views}
    for day in NEW:
        flow = Counter()
        loose = list(fixed.cases(by_day[day], 0, flow, third=True, allow_clash=True))
        print("allow clashes", day, dict(flow))
        if loose:
            pred = predict(loose)
            fixed.report("contaminated", loose, fixed.errors(loose, pred))
            for e, p in zip(loose, pred):
                print("contaminated case", e.day, e.line, e.n, e.q, e.y, *p[2:])

    adult, other = (by_day[day][1] for day in ("16_133a", "16_133b"))
    scored = {e.line for e in primary if e.day == "16_133b"}
    pairs = [(i, j, k, (t[0]-u[0])/S) for t, i, _, k in adult for u, j, _, _ in other
             if 4 <= len(t) == len(u) and max(abs(np.diff(t)-np.diff(u))) <= S//500]
    left = Counter(r[0] for r in pairs)
    right = Counter(r[1] for r in pairs)
    for i, j, k, dt in pairs:
        if left[i] == right[j] == 1:
            print("clock pair", i, j, k, dt, "scored", j in scored)
            paired_timing(i, j, adult, other, by_day["16_133b"])

    original = [e for v in views if v[0] in fixed.DAYS for e in fixed.cases(v, 0, Counter())]
    old = {e.line for e in original if e.day in fixed.TEST}
    repeated = [e for e in primary if e.day in fixed.TEST and e.line in old]
    print("shared lines", sorted(e.line for e in repeated))
    if repeated:
        fixed.report("shared at three", repeated, fixed.errors(repeated, predict(repeated)))


def main(s01, sensors, s19):
    views = list(fixed.inputs(fixed.annotations(s01), sensors))
    views += list(fixed.inputs(fixed.annotations(s19, extra=True), sensors,
                               dict.fromkeys(NEW+ANON)))
    wait = {(day, i): t[2]-t[0] for day, rows, *_ in views
            for t, i, _, _ in rows if len(t) >= 3}

    def issue(e):
        return e.start+wait[e.day, e.line]

    def ordered(offset):
        return sorted(collect(views, offset), key=lambda e: (e.day, issue(e), e.line))

    print("MSE order: zero, previous, base, interaction")
    primary = ordered(0)
    run("third", primary, wait, detail=True)
    for offset in (-10, -.5, .5):
        rows = ordered(offset)
        run(f"time {offset}", rows, wait)
        old, new = [{(e.day, e.line): e.n for e in seq if e.day not in fixed.TRAIN}
                    for seq in (primary, rows)]
        print("lost", sorted(old.keys()-new.keys()), "new", sorted(new.keys()-old.keys()),
              "flip", sorted(k for k in old.keys() & new.keys() if old[k] != new[k]))
    run("strong", [e for e in primary if abs(e.base[4]) >= radians(5)
                   and abs(e.base[2]) >= .05], wait)
    last = defaultdict(lambda: -6*S)
    spaced = []
    for e in primary:
        if issue(e)-last[e.day] >= 6*S:
            spaced.append(e)
            last[e.day] = issue(e)
    run("spaced", spaced, wait)
    big = Counter(e.day for e in primary if e.day in fixed.TRAIN).most_common(1)[0][0]
    run("omit "+big, [e for e in primary if e.day != big], wait)
    diagnostics(views, primary)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
