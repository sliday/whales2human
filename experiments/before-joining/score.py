"""Rebuild #1797 and compare identical waits with pre-window tag state."""

import argparse
import csv
import importlib.util
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("parent", EXP / "off-beat/score.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)
U = sc.wj.U
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
SKIP = {"sw078c", "sw091a", "sw133a"}
MOVED = {"sw119b", "sw061b", "sw078a", "sw078c", "sw090b", "sw091b", "sw100b"}
LAGS = (150, 125, 175, 300, 100, 0)  # hundredths of seconds
H = list(range(5))
C, SHIFT = 5, 6
OWN = H + [7, 8, 9]


def streams(group):
    own, other, beats, previous = [], [], [], {}
    for r in sorted(group, key=lambda x: (x["start"], x["line"])):
        s = r["start"]
        if r["focal"] == 1:
            own.append(s)
        if r["focal"] == 0:
            other.append(s)
            gap = s - previous.get(r["role"], s)
            previous[r["role"]] = s
            if 3 * U // 2 <= gap <= 8 * U:
                beats.extend(s + d for d in (gap, 2 * gap) if d <= 12 * U)
    return own, other, sorted(beats)


def acoustic(t, due, duration, times):
    own, other, beats = times

    def activity(seq, a, b=0):
        return math.log1p(bisect_left(seq, t - b * U) - bisect_left(seq, t - a * U))

    error = abs(t / U - due) if due is not None else 4
    return (
        error <= 0.5,
        due is None,
        activity(own, 60),
        activity(other, 60, 1),
        bisect_right(beats, t + U // 2) > bisect_left(beats, t - U // 2),
        activity(other, 1),
        activity(other, 9, 8),
        activity(own, 12),
        duration,
        min(4, error),
    )


def traces(root, tag, times):
    """Exact strict cutoff. At 12.5 Hz four successive grid steps span five samples."""
    hashes = {
        name: h
        for h, name in (
            line.split() for line in (EXP / "translator/sensors.sha256").read_text().splitlines()
        )
    }
    (name,) = [s for s in hashes if "_" + tag[2:] + "prh" in s]
    path = sc.wj.checked(root / "S06", name, hashes)
    data = loadmat(path, squeeze_me=True, variable_names=["p", "A", "pitch", "fs"])
    p, a, pitch = (data[key].astype(float) for key in ("p", "A", "pitch"))
    rate = int(2 * data["fs"])
    assert rate in (20, 25) and rate == 2 * data["fs"]
    # Express (t-L)*fs in quarter samples. ceil(x)-1 = floor(x-epsilon).
    base = np.array(
        [(4 * (t - lag * U // 100) * rate - 1) // (2 * U) for t in times for lag in LAGS]
    )
    offsets = np.arange(21) * (rate // 5)
    result = []
    for part in np.array_split(base, 1 + len(base) // 5000):
        idx = (part[:, None] - offsets) // 4
        old = (part - 20 * rate) // 4
        assert np.all(old >= 0) and np.all(idx[:, 0] < len(p))
        z, past = idx[:, 0], idx[:, -1]
        steps = np.linalg.norm(np.diff(a[idx], axis=1), axis=2)
        result.append(
            np.column_stack(
                (
                    np.log1p(p[z].clip(min=0)),
                    p[z] < 1,
                    p[z] > 10,
                    (p[z] - p[past]) / 2,
                    (p[z] - p[old]) / 10,
                    pitch[z],
                    pitch[z] - pitch[past],
                    np.log(1e-10 + steps[:, :10].mean(1)),
                    np.log(1e-10 + steps[:, 10:].mean(1)),
                )
            )
        )
    return np.vstack(result).reshape(len(times), -1)


def build(root):
    rows, dates, flags = sc.load(root)
    sc.add_roles(root, rows)
    vs, ctx = sc.intervals(rows, dates, flags, sc.wearer)
    ev, mem, _, first = sc.pairs(vs)
    print(
        "rows, flags, intervals, events, members",
        len(rows),
        len(flags),
        len(vs),
        len(first),
        len(ev),
    )
    assert (len(vs), len(first)) == (1002, 959)
    with (root / sc.wj.S19A).open(encoding="utf-8-sig", newline="") as f:
        rec = {line: r["REC"] for line, r in enumerate(csv.DictReader(f), 2)}
    with sc.wj.checked(root, "deployments.csv", {"deployments.csv": WEAR}).open() as f:
        bounds = {
            "sw" + r["tag"][-4:]: (int(r["on_whale_s"]) + 90, int(r["off_whale_s"]) - 30)
            for r in csv.DictReader(f)
        }
    index = {x["line"]: x for x in rows}
    nxt, groups = {}, defaultdict(list)
    for tag, c in ctx.items():
        own = sorted(
            (x for x in c["group"] if x["focal"] == 1), key=lambda x: (x["start"], x["line"])
        )
        nxt.update({a["line"]: b for a, b in pairwise(own)})
    for i, v in enumerate(vs):
        groups[v["tag"], rec[v["line"]]].append(i)
    partners = {}
    for ids in groups.values():
        for i, j in zip(ids[::2], ids[1::2]):
            partners[i], partners[j] = j, i
    X = np.full((len(mem), 10 + 9 * len(LAGS)), np.nan)
    why = np.full(len(mem), "clock", dtype="U10")
    same, paired = np.zeros((2, len(mem)), bool)
    grouped = defaultdict(list)
    for k, i in enumerate(ev):
        grouped[vs[i]["tag"]].append(k)
    for tag, keys in grouped.items():
        group = ctx[tag]["group"]
        series = streams(group)
        valid, ticks = [], []
        for k in keys:
            i, j = ev[k], mem[k]
            origin, v = vs[i]["line"], vs[j]
            prev = index[v["line"]]
            elapsed = nxt[origin]["start"] - index[origin]["end"]
            t = prev["end"] + elapsed
            args = t, v["due"], (prev["end"] - prev["start"]) / U
            X[k, :10] = acoustic(*args, series)
            same[k] = rec[origin] == rec[v["line"]]
            paired[k] = partners.get(i) == j and v["stop"] - v["E"] > elapsed / U + 1e-9
            if i == j:
                prefix = streams([r for r in group if r["start"] < t])
                assert tuple(X[k, :10]) == acoustic(*args, prefix)
            if tag in SKIP:
                continue
            lo, hi = bounds[tag]
            if not lo * U <= t <= hi * U:
                why[k] = (
                    "before" if t < (lo - 90) * U else "after" if t >= (hi + 30) * U else "margin"
                )
                continue
            valid.append(k)
            ticks.append(t)
        if valid:
            X[valid, 10:] = traces(root, tag, ticks)
            assert np.isfinite(X[valid, -18:]).all()
            why[valid] = np.where(np.isfinite(X[valid]).all(1), "ok", "missing")
        print(
            tag,
            dates[tag],
            "members",
            dict(Counter(why[keys].tolist())),
            "events",
            dict(Counter(why[[k for k in keys if ev[k] == mem[k]]].tolist())),
        )
    events = [vs[i] for i in ev[first]]
    lines = np.array([nxt[v["line"]]["line"] for v in events])
    rivals = np.array([vs[j]["line"] for j in mem])
    return (
        X,
        first,
        np.array([v["date"] for v in events]),
        lines,
        rivals,
        paired,
        why == "ok",
        same,
        np.array([v["tag"] not in MOVED for v in events]),
    )


def fit(model, cols, train, test):
    beta = model.fit(cols, train)
    X, _, _, grad, lp = model.terms(cols, beta)
    assert np.max(abs(grad[train].sum(0) - beta)) < 1e-6
    return lp[test], X[np.repeat(test, model.size)] @ beta


def evaluate(label, data, detail=False):
    X, first, dates, lines, rivals, paired, good, same, stable = data
    size = np.diff(np.append(first, len(X)))
    if label == "parent":
        good = np.ones(len(X), bool)
    if label == "REC":
        good = good & same
    keep = good[first] & (
        np.add.reduceat(good.astype(int), first) >= (1 if label == "parent" else 2)
    )
    if label == "stable":
        keep &= stable
    if label == "drop":
        keep &= dates != Counter(dates[keep]).most_common(1)[0][0]
    use = good & np.repeat(keep, size)
    first = np.cumsum(use)[first[keep]] - 1
    dates, lines = dates[keep], lines[keep]
    X, paired, rivals = X[use], paired[use], rivals[use]
    model = sc.Cox(X, first, dates)
    states = [OWN + list(range(i, i + 9)) for i in range(10, X.shape[1], 9)]
    levels = [H] if label == "parent" else [H, OWN, states[0]]
    if label == "main":
        levels += states[1:]
    models = [cols for level in levels for cols in (level, level + [C])]
    if label != "parent":
        models.append(states[0] + [SHIFT])
    print(
        label,
        "events, members, with alternatives differing in C",
        len(first),
        len(X),
        (np.maximum.reduceat(X[:, C], first) > np.minimum.reduceat(X[:, C], first)).sum(),
        flush=True,
    )
    scores = np.empty((len(first), len(models)))
    eta = np.zeros((len(X), 2))
    for day in sorted(set(dates)):
        test = dates == day
        for k, cols in enumerate(models):
            scores[test, k], pred = fit(model, cols, ~test, test)
            if k in (4, 5):
                eta[np.repeat(test, model.size), k - 4] = pred
    gains = scores[:, 1 : 2 * len(levels) : 2] - scores[:, : 2 * len(levels) : 2]
    print(label, "mean logp", scores.mean(0), "cue gains", gains.mean(0))
    if label == "parent":
        assert round(gains.mean(), 5) == 0.05017
        return
    gains = np.column_stack((gains, scores[:, 4] - scores[:, 0], scores[:, -1] - scores[:, 4]))
    daily = []
    for day in sorted(set(dates)):
        test = dates == day
        daily.append(gains[test].mean(0))
        if label == "main":
            print(day, int(test.sum()), int((X[first[test], C] > 0).sum()), daily[-1])
    omissions = np.array([gains[dates != d].mean(0) for d in sorted(set(dates))])
    print(label, "pooled, equal, omit min/max, positive dates")
    for row in (
        gains.mean(0),
        np.mean(daily, axis=0),
        omissions.min(0),
        omissions.max(0),
        (np.array(daily) > 0).sum(0),
    ):
        print(row)
    if label not in ("main", "drop"):
        return
    if label == "main":
        print("motion gains over own", scores[:, 4:-1:2].mean(0) - scores[:, 2].mean())
        for present in (True, False):
            here = (X[first, C] > 0) == present
            print(
                "actual cue", present, here.sum(), (gains[here, 2] > 0).sum(), gains[here, 2].mean()
            )
    for cue in (eta[:, 1], X[:, C]):
        k = np.flatnonzero(paired)
        idx = np.searchsorted(first, k, side="right") - 1
        a = eta[first[idx], 0] - eta[k, 0]
        b = cue[first[idx]] - cue[k]
        discord = a * b < 0
        print(
            "pairs, opposite, state wins, dates",
            len(k),
            discord.sum(),
            (a[discord] > 0).sum(),
            dict(Counter(dates[idx[discord]].tolist())),
            "state wins by date",
            dict(Counter(dates[idx[discord & (a > 0)]].tolist())),
        )
        if detail and label == "main":
            for j in np.flatnonzero(discord):
                i, r = idx[j], k[j]
                print("pair", dates[i], lines[i], rivals[first[i]], rivals[r], a[j], b[j])
    if detail and label == "main":
        for i, line in enumerate(lines):
            print(
                "event", dates[i], line, rivals[first[i]], model.size[i], X[first[i], C], *scores[i]
            )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--detail", action="store_true")
    args = ap.parse_args()
    data = build(args.root)
    for label in ("parent", "main", "drop", "REC", "stable"):
        evaluate(label, data, args.detail)
