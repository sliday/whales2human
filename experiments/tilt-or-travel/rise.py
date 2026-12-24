"""Remaining pressure-defined rise at the third mark. See rise-plan.md."""
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import product
from math import log, prod
from pathlib import Path
from typing import NamedTuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as fixed

S = fixed.S
DAYS = {**fixed.DAYS, "16_103a": None}


class Rise(NamedTuple):
    day: str
    line: int
    start: int
    issue: int
    x: tuple
    end: str
    y: float


def grid(view):
    """Integer k uses only samples strictly before k."""
    day, rows, signals, stop, step = view
    end = (np.arange(stop//S+1)*S+step-1)//step
    d = np.full(len(end), np.nan)
    for count in np.unique(np.diff(end)):
        idx = np.flatnonzero(np.diff(end) == count)+1
        d[idx] = np.median(signals[end[idx, None]-np.arange(1, count+1), 0], axis=1)
    return d


def select(view, depth, flow, shift=0, drop=.2, cap=60, spaced=False, local_only=False):
    day, rows, signals, stop, step = view
    marks, owners = zip(*sorted((x, i) for t, i, _, _ in rows for x in t))
    if local_only:
        by_rec = defaultdict(list)
        for click, line, rec, _ in rows:
            by_rec[rec].extend((x, line) for x in click)
        local = {rec: tuple(zip(*sorted(events))) for rec, events in by_rec.items()}
    active = np.zeros(len(depth), dtype=bool)
    active[3:] = (depth[3:] > 1) & (depth[1:-2]-depth[3:] >= drop)
    last_off = np.maximum.accumulate(np.where(active, 0, np.arange(len(active))))

    def read(end):
        a, b = ((x+step-1)//step for x in (end-S, end))
        return np.median(signals[a:b], axis=0)

    used = set()
    last = -60*S
    for t, i, rec, role in sorted(rows, key=lambda r: (r[0][2] if len(r[0]) >= 3 else 0, r[1])):
        if role <= 1:
            continue
        if local_only:
            marks, owners = local[rec]
        cue = fixed.prefix(t, i, marks, owners, third=True)
        if isinstance(cue, str):
            flow[cue] += 1
            continue
        right = bisect_right(marks, t[2])
        assert cue == fixed.prefix(t[:3], i, marks[:right], owners[:right], third=True)
        span, q = cue
        a, b = t[0]+shift, t[2]+shift
        k, j = a//S, b//S
        if a < 3*S or b < 6*S or b >= stop:
            flow["time"] += 1
            continue
        if not np.isfinite(depth[k-2:j+1]).all():
            flow["history"] += 1
            continue
        if not active[k]:
            flow["not_rising"] += 1
            continue
        if not active[k:j+1].all():
            flow["interrupted"] += 1
            continue
        first = int(last_off[k]+1)
        if first > 3 and not np.isfinite(depth[first-3:first]).all():
            flow["history"] += 1
            continue
        before = [read(a-h*S)[0] for h in (0, 2)]
        m = np.array([read(b-h*S) for h in range(6)])
        d, p = m.T
        if not np.isfinite([*before, *d, p[0], p[2]]).all():
            flow["history"] += 1
            continue
        if before[0] <= 1 or before[1]-before[0] < drop:
            flow["not_rising"] += 1
            continue
        if d[0] <= 1 or d[2]-d[0] < drop:
            flow["interrupted"] += 1
            continue
        if (b-last < 60*S if spaced else first in used):
            flow["repeat"] += 1
            continue
        used.add(first)
        last = b
        v = (d[2]-d[0])/2
        counts = Counter(r == 1 for times, _, group, r in rows
                         if rec == group and t[0]-10*S <= times[0] < t[0])
        x = (log(d[0]), v, (d[5]-d[0])/5, p[0], p[0]-p[2], log(1+b/S-first),
             min(cap, (d[0]-1)/v), sum(abs(np.diff(d))), counts[True], counts[False],
             span, abs(q), q)
        # Eligibility and deduplication are fixed before checking any future sample.
        end, y = "cap", float(cap)
        until = j+cap if np.isfinite(cap) else len(depth)-1
        for h in range(j+1, until+1):
            if h >= len(depth) or not np.isfinite(depth[h]):
                end = "missing"
                break
            if not active[h]:
                end, y = ("surface" if depth[h] <= 1 else "slower"), (h*S-b)/S
                break
        if end == "missing" or (end == "cap" and b+cap*S > stop):
            flow["missing_faster" if q > 0 else "missing_other"] += 1
            continue
        flow[end] += 1
        yield Rise(day, i, first, t[2], x, end, y)


def fit(train, cap):
    x = np.array([e.x for e in train])
    y = np.array([e.y for e in train])
    mean = x.mean(axis=0)
    scale = np.divide(1., x.std(axis=0), out=np.zeros_like(mean), where=np.ptp(x, axis=0)>0)
    z = (x-mean)*scale

    def ridge(a):
        return np.linalg.solve(a.T@a+10*np.eye(a.shape[1]), a.T@(y-y.mean()))

    base, full = ridge(z[:, :-1]), ridge(z)

    def predict(test):
        a = np.array([e.x for e in test])
        w = (a-mean)*scale
        return np.column_stack((a[:, 6], np.full(len(test), np.median(y)),
                                y.mean()+w[:, :-1]@base, y.mean()+w@full)).clip(0, cap)
    # Unclipped full fit as an affine function of q for frozen perturbations.
    def raw(test):
        return y.mean()+(np.array([e.x for e in test])-mean)*scale@full
    return predict, raw, full[-1], scale[-1]*full[-1]


def summary(label, test, errors):
    if not test:
        print(label, "empty")
        return
    groups = defaultdict(list)
    for e, row in zip(test, errors):
        groups[e.day].append(row)
    avg = np.mean([np.mean(group, axis=0) for group in groups.values()], axis=0)
    print(label, len(test), len(groups), "wins", sum(errors[:, 3] < errors[:, 2]),
          "MAE", *np.round(avg, 7), "gain", round(avg[2]-avg[3], 7))
    return avg


def controls(test, raw, slope, baseline, cap):
    days = list(dict.fromkeys(e.day for e in test))
    groups = [np.array([i for i, e in enumerate(test) if e.day == d]) for d in days]
    q = np.array([e.x[-1] for e in test])
    y = np.array([e.y for e in test])
    w = np.zeros(len(test))
    for ix in groups:
        w[ix] = 1/(len(ix)*len(days))

    def gain(new):
        return baseline-w@abs(y-(raw+(new-q)*slope).clip(0, cap))

    obs = gain(q)
    print("gain actual", obs, "reverse", gain(-q), "movable", sum(len(g) for g in groups if len(g)>1))
    rng = np.random.default_rng(1955)
    for block in (False, True):
        sizes = [2 if block else len(g) for g in groups]
        choices = (product(*(range(n) for n in sizes)) if prod(sizes) <= 10000
                   else rng.integers(sizes, size=(999, len(sizes))))
        gains = []
        for shifts in choices:
            new = q.copy()
            for g, j in zip(groups, shifts):
                new[g] = q[g]*(-1 if j else 1) if block else np.roll(q[g], j)
            gains.append(gain(new))
        print("sign blocks" if block else "rotations", len(gains),
              "at least observed", sum(x >= obs-1e-10 for x in gains),
              "p95", np.percentile(gains, 95))


def evaluate(label, data, cap=60, exclude=(), detail=False):
    train = [e for e in data if e.day in fixed.TRAIN and e.day not in exclude]
    test = [e for e in data if e.day not in fixed.TRAIN and e.day not in exclude]
    if not train or not test:
        print(label, "insufficient data", len(train), len(test))
        return
    predict, raw, beta, slope = fit(train, cap)
    pred = predict(test)
    loss = abs(pred-np.array([e.y for e in test])[:, None])
    print("fit", label, len(train), "slope", beta)
    avg = summary(label, test, loss)
    if not detail:
        return
    for e, p in zip(test, pred):
        print("case", e.day, e.line, e.start, e.issue/S, round(e.x[-1], 6), e.end,
              *(f"{v:.8f}" for v in (e.y, *p)))

    def subset(name, cond):
        sel = np.array([cond(e) for e in test])
        return summary(name, [e for e in test if cond(e)], loss[sel])

    gains = []
    for day in dict.fromkeys(e.day for e in test):
        values = subset(day, lambda e: e.day == day)
        gains.append(values[2]-values[3])
        subset("omit "+day, lambda e: e.day != day)
    subset("2016", lambda e: e.day.startswith("16"))
    subset("quicker", lambda e: e.x[-1] > 0)
    subset("other", lambda e: e.x[-1] <= 0)
    boot = np.mean(list(product(gains, repeat=len(gains))), axis=1)
    print("date interval", len(boot), np.percentile(boot, [2.5, 97.5]))
    controls(test, raw(test), slope, avg[2], cap)


def copies(events, tags):
    for e in events:
        if e.day == "16_103a":
            continue
        tag = e.day[-4:]
        t = next(times for times, i, _, _ in tags[tag] if i == e.line)
        siblings = [name for name in tags if name[:3] == tag[:3] and name != tag]
        matches = [(j, role) for name in siblings for u, j, _, role in tags[name]
                   if len(t) == len(u) and max(abs(np.diff(t)-np.diff(u))) <= S//500]
        if matches:
            print("copy", e.day, e.line, matches)


def date_folds(rows, cap):
    """Secondary analysis only. Each contributing date has its own training fit."""
    losses = []
    for day in sorted({e.day for e in rows}):
        fit_rows = [e for e in rows if e.day != day]
        held = [e for e in rows if e.day == day]
        predict, _, beta, _ = fit(fit_rows, cap)
        err = abs(predict(held)[:, 2:]-np.array([e.y for e in held])[:, None])
        losses.append(err.mean(axis=0))
        print("fold", cap, day, len(held), "beta", round(beta, 5), *np.round(losses[-1], 6))
    print("fold average", cap, *np.mean(losses, axis=0))


def follow(rows, tags):
    train = [e for e in rows if e.day in fixed.TRAIN]
    test = [e for e in rows if e.day not in fixed.TRAIN]
    predict, raw, beta, slope = fit(train, np.inf)
    pred = predict(test)
    loss = abs(pred-np.array([e.y for e in test])[:, None])
    print("full fit", len(train), "slope", beta)
    summary("full", test, loss)
    reverse = np.maximum(0, raw(test)-2*slope*np.array([e.x[-1] for e in test]))
    robust = []
    for i, e in enumerate(test):
        t = next(times for times, line, _, _ in tags[e.day[-4:]] if line == e.line)
        certain = abs(2*t[1]-t[0]-t[2]) > S//250
        robust.append(certain)
        print("full case", e.day, e.line, "age", round(e.issue/S-e.start, 4), e.end,
              "stable", certain, *(f"{v:.8f}" for v in (e.y, *pred[i, 2:], *loss[i, 2:])))
    keep = [e for e, ok in zip(test, robust) if ok]
    summary("stable observed", keep, loss[robust])
    swapped = loss.copy()
    swapped[:, 3] = abs(reverse-np.array([e.y for e in test]))
    summary("stable reversed", keep, swapped[robust])


def main(s01, folder, s19):
    tags = fixed.annotations(s01)
    tags["103a"] = fixed.annotations(s19, extra=True)["103a"]
    inputs = [(v, grid(v)) for v in fixed.inputs(tags, folder, DAYS)]

    def collect(detail=False, **kwargs):
        events = []
        for view, d in inputs:
            flow = Counter()
            group = list(select(view, d, flow, **kwargs))
            assert sum(flow.values()) == sum(r[3] > 1 for r in view[1])
            if detail:
                print("flow", view[0], dict(flow), "faster", sum(e.x[-1]>0 for e in group))
            events += group
        return events

    print("MAE in seconds: to surface, training median, base, acceleration")
    data = collect(detail=True)
    evaluate("primary", data, detail=True)
    copies(data, tags)
    busy = Counter(e.day for e in data if e.day in fixed.TRAIN).most_common(1)[0][0]
    evaluate("omit "+busy, data, exclude=[busy])
    shared = ["14_114b", "14_119a"]
    evaluate("wearers", data, exclude=shared)
    evaluate("units", data, exclude=shared+["14_106a", "15_061b", "16_103a"])
    for shift in (-10, -.5, .5):
        other = collect(shift=round(shift*S))
        evaluate("offset "+str(shift), other)
        a, b = [{(e.day, e.line) for e in group if e.day not in fixed.TRAIN}
                for group in (data, other)]
        print("removed", sorted(a-b), "added", sorted(b-a))
    evaluate("strong", collect(drop=.4))
    evaluate("long", collect(cap=120), cap=120)
    evaluate("spaced", collect(spaced=True))
    print("Post-score follow-up without the time cap")
    uncapped = collect(detail=True, cap=np.inf)
    follow(uncapped, tags)
    date_folds(data, 60)
    date_folds(uncapped, np.inf)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
