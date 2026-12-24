"""Remove absolute contrast from the previous rise baseline, then test its return."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import earlier
from rise import S, DAYS, fit, fixed, grid, select

PANELS = {"P": (fixed.TRAIN, fixed.TEST+["16_103a"]), **earlier.SPLITS}
BOUNDS = {**DAYS, **{d: t for d, t in earlier.STOPS.items() if d != "15_078b"}}


def screens():
    def read(name, digest):
        data = (fixed.ROOT/name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(name)
        return csv.DictReader(data.decode().splitlines())

    wear = {r["tag"][2:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in read("behaviour-labels/deployments.csv",
                          "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")}
    faults = defaultdict(list)
    for r in read("pressure-faults/faults.csv",
                  "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2"):
        faults[r["tag"][2:]].append((float(r["start_s"]), float(r["end_s"])))
    return wear, faults


def sustained(depth, h):
    # Return the event time and the last pressure check needed to confirm it.
    for j in range(h, len(depth)):
        if not np.isfinite(depth[j]):
            return None
        if depth[j] <= 1:
            return j, j
        if j+2 < len(depth) and np.isfinite(depth[j:j+3]).all():
            if np.all((depth[j:j+3] <= 1) | (depth[j-2:j+1]-depth[j:j+3] < .20)):
                return j, j+2
    return None


def collect(views, quality, shift=0, drop=.20, lasting=False, detail=False):
    wear, faults = quality
    clean, original = [], []
    for day, (view, depth) in views.items():
        rows = view[1]
        onset = {i: t[0] for t, i, _, _ in rows}
        on, off = wear[day]
        flow = Counter()
        for e in select(view, depth, flow, shift=shift, drop=drop, cap=np.inf):
            original.append(e)
            t = (e.issue+shift)/S
            left = min(e.start-3, t-6, (onset[e.line]+shift)/S-3)
            h = right = round(t+e.y)
            if lasting:
                stop = sustained(depth, h)
                if stop is None:
                    print("unconfirmed", day, e.line)
                    continue
                h, right = stop
                e = e._replace(y=h-t, end="surface" if depth[h] <= 1 else "slower")
            reason = ("wear" if left < on or right > off else
                      "fault" if any(a <= right and b >= left for a, b in faults[day]) else "")
            if reason:
                if detail:
                    print("discard", day, e.line, reason, left, right, on, off)
                continue
            clean.append(e)
        assert sum(flow.values()) == sum(r[3] > 1 for r in rows)
        if detail:
            print("flow", day, dict(flow), "clean", sum(e.day == day for e in clean))
    return clean, original


def model(train, test, sign=False):
    def features(e):
        x = e.x[:-2]
        if sign:
            x += (np.sign(e.x[-1]),)
        return e._replace(x=x+(abs(e.x[-1]),))

    tr, te = [list(map(features, group)) for group in (train, test)]
    predict, raw, beta, slope = fit(tr, np.inf)
    p = predict(te)
    m = np.array([e.x[-1] for e in te])
    typical = np.mean([e.x[-1] for e in tr])
    hidden = np.maximum(0, raw(te)+slope*(typical-m))
    return np.column_stack((p, hidden)), beta, (m, raw(te), slope)


def group_mean(values, days):
    return np.mean([values[days == d].mean(axis=0) for d in np.unique(days)], axis=0)


def compare(label, data, split, detail=False):
    fit_days, test_days = split
    assert {d[:-1] for d in fit_days}.isdisjoint(d[:-1] for d in test_days)
    train = [e for e in data if e.day in fit_days]
    test = sorted((e for e in data if e.day in test_days), key=lambda e: (e.day, e.issue, e.line))
    if not train or not test:
        print(label, "fit", len(train), "test", len(test), "empty")
        return
    p, beta, (m, raw, slope) = model(train, test)
    days = np.array([e.day for e in test])
    y = np.array([e.y for e in test])
    loss = abs(p-y[:, None])

    def summary(key, keep):
        if not keep.any():
            print(key, "empty")
            return
        a = group_mean(loss[keep], days[keep])
        print(key, "n", keep.sum(), len(np.unique(days[keep])), "wins",
              sum(loss[keep, 2] > loss[keep, 3]), "MAE", *a.round(6),
              "gain", round(a[2]-a[3], 6))
        return a[2]-a[3]

    gain = summary(f"{label} fit {len(train)} slope {beta:.6f}", np.ones(len(test), bool))
    if not detail:
        return
    print("magnitude", label, "training mean", np.mean([e.x[-2] for e in train]),
          "test range", m.min(), m.max())
    for e, v, est in zip(test, m, p):
        print("case", label, e.day, e.line, *(f"{a:.8f}" for a in (e.y, *est[2:4])),
              round(v, 6), e.end, round(est[4], 6), round(e.x[-1], 6))
    daily, ix = [], []
    for day in test_days:
        k = days == day
        value = summary("date "+day, k)
        if value is not None:
            daily.append(value)
            ix.append(np.flatnonzero(k))
            summary("omit "+day, ~k)
    for typ in ("surface", "slower"):
        summary(typ, np.array([e.end == typ for e in test]))
    faster = np.array([e.x[-1] > 0 for e in test])
    summary("quicker", faster)
    summary("other", ~faster)
    if len(daily) > 1:
        bootstrap = np.mean(list(product(daily, repeat=len(daily))), axis=1)
        print("interval", *np.percentile(bootstrap, [2.5, 97.5]))
    shifted = []
    for shifts in product(*(range(len(i)) for i in ix)):
        z = m.copy()
        for i, n in zip(ix, shifts):
            z[i] = np.roll(m[i], n)
        diff = loss[:, 2]-abs(y-np.maximum(0, raw+slope*(z-m)))
        shifted.append(group_mean(diff, days))
    assert abs(gain-shifted[0]) < 1e-8
    print("rotations", len(shifted), "at least observed", sum(a >= gain-1e-10 for a in shifted),
          "p95", np.percentile(shifted, 95))
    signed = model(train, test, sign=True)[0]
    print("conditional on sign", *group_mean(abs(signed[:, 2:4]-y[:, None]), days))
    # Recheck the historical signed comparison after screening.
    old = fit(train, np.inf)[0](test)
    np.testing.assert_allclose(old[:, 2], p[:, 3], atol=1e-8, rtol=0)
    print("prior signed", *group_mean(abs(old[:, 2:]-y[:, None]), days))


def siblings(data, s01, s19):
    for e in data:
        if e.day not in {d for _, tests in PANELS.values() for d in tests}:
            continue
        tag = e.day[-4:]
        table = s19 if tag in {"103a", "133a", "133b"} else s01
        t = next(t for t, i, _, _ in table[tag] if i == e.line)
        matches = [(s, line, role) for s in table if s[:3] == tag[:3] and s != tag
                   for u, line, _, role in table[s]
                   if len(u) == len(t) and max(abs(np.diff(t)-np.diff(u))) <= S//500]
        print("copies", e.day, e.line, matches)


def repair_check(views, quality, selected):
    """Post-score reconstruction only. Never pass these traces to a fit."""
    for e in selected:
        if (e.day, e.line) not in {("14_119b", 3508), ("16_133b", 3827)}:
            continue
        view, _ = views[e.day]
        fs = S/view[4]
        h = round(e.issue/S+e.y)
        choices = [(None, 0), (0, 0), (round(fs), 0)]
        if e.day == "16_133b":  # 8405.0 s is halfway between two native samples.
            choices += [(0, 1), (round(fs), 1)]
        for width, tick in choices:
            signals = view[2].copy()
            if width is not None:
                for a, b in quality[1][e.day]:
                    if a <= h and b >= e.start-3:
                        i, j = round(a*fs)+tick-width, round(b*fs)+tick+width
                        signals[i:j+1, 0] = np.interp(np.arange(i, j+1), [i-1, j+1],
                                                     signals[[i-1, j+1], 0])
            updated = (*view[:2], signals, *view[3:])
            depth = grid(updated)
            hits = [r for r in select(updated, depth, Counter(), cap=np.inf) if r.line == e.line]
            times = [(r.y, sustained(depth, round(r.issue/S+r.y))[0]-r.issue/S) for r in hits]
            print("audit", e.day, e.line, "padding", width, "tick", tick,
                  "drop", depth[h-2]-depth[h],
                  "ordinary and sustained", times)


def main(s01, folder, s19):
    original = fixed.annotations(s01)
    extra = fixed.annotations(s19, extra=True)
    views = {v[0]: (v, grid(v)) for v in fixed.inputs({**original, **extra}, folder, BOUNDS)}
    quality = screens()
    data, all_rows = collect(views, quality, detail=True)
    print("MAE seconds: projection, median, no magnitude, with magnitude, training mean")
    for name, split in PANELS.items():
        compare(name+" unscreened", all_rows, split)
        compare(name, data, split, detail=True)
    siblings(data, original, extra)
    repair_check(views, quality, all_rows)
    learn, test = PANELS["P"]
    counts = Counter(e.day for e in data if e.day in learn)
    largest = max(sorted(learn), key=lambda d: counts[d])
    compare("drop "+largest, data, ([d for d in learn if d != largest], test))
    compare("unit", data, (learn[4:], [d for d in test if d != "16_103a"]))
    for d in sorted(DAYS):
        compare("hold "+d, data, ([t for t in DAYS if t != d], [d]))
    for label, kwargs in [("sustained", {"lasting": True}), ("strong", {"drop": .4}),
                          *[(str(s), {"shift": int(s*S)}) for s in (-10, -.5, .5)]]:
        changed, _ = collect(views, quality, **kwargs)
        compare(label, changed, PANELS["P"])
        a, b = [{(e.day, e.line): e.y for e in group if e.day in test}
                for group in (data, changed)]
        print("removed", sorted(a.keys()-b.keys()), "added", sorted(b.keys()-a.keys()))
        if label == "sustained":
            print("new ends", [(k, a[k], b[k]) for k in sorted(a.keys() & b.keys())
                               if abs(a[k]-b[k]) > 1e-8])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
