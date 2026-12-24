"""Reconstruct #1810, remove the last acceleration samples and test native sampling phase."""

import argparse
import csv
import importlib.util
import math
from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import pairwise, product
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
SLIP = {"sw119b", "sw061b", "sw078a", "sw078c", "sw090b", "sw091b", "sw100b"}
LAGS = (0, 10, 20, 30, 50, 100, 125, 150, 175, 300)  # hundredths
BASE = list(range(8))
C = [8]


def sensor(root, tag):
    hashes = {
        name: h
        for h, name in (
            r.split()
            for r in (EXP / "translator/sensors.sha256").read_text().splitlines()
        )
    }
    (name,) = [s for s in hashes if "_" + tag[2:] + "prh" in s]
    data = loadmat(
        sc.wj.checked(root / "S06", name, hashes),
        squeeze_me=True,
        variable_names=["p", "A", "pitch", "fs"],
    )
    assert data["fs"] in (10, 12.5)
    return int(2 * data["fs"]), *(
        data[key].astype(float) for key in ("p", "A", "pitch")
    )


def motion(times, rate, p, a, pitch):
    # Four ticks per native sample suffice for each successive 100 ms offset.
    result = []
    for lag in LAGS:
        base = np.array(
            [(4 * rate * (t - lag * U // 100) - 1) // (2 * U) for t in times]
        )
        idx = (base[:, None] - np.arange(21) * (rate // 5)) // 4
        z, past, old = idx[:, 0], idx[:, -1], (base - 20 * rate) // 4
        assert min(old) >= 0 and max(z) < len(p)
        step = np.linalg.norm(np.diff(a[idx], axis=1), axis=2)
        result.extend(
            [
                np.log1p(p[z].clip(min=0)),
                p[z] < 1,
                p[z] > 10,
                (p[z] - p[past]) / 2,
                (p[z] - p[old]) / 10,
                pitch[z],
                pitch[z] - pitch[past],
                np.log(1e-10 + step[:, :10].mean(1)),
                np.log(1e-10 + step[:, 10:].mean(1)),
            ]
        )
    return np.column_stack(result)


def history(group):
    own, other, beats, previous = [], [], [], {}
    for r in group:
        s = r["start"]
        if r["focal"] == 1:
            own.append(s)
        if r["focal"] == 0:
            other.append(s)
            gap = s - previous.get(r["role"], s)
            previous[r["role"]] = s
            if 3 * U // 2 <= gap <= 8 * U:
                beats.extend(s + d for d in (gap, 2 * gap) if d <= 12 * U)
    beats = sorted(beats)

    def features(t, due, duration):
        def count(seq, lo, hi=0):
            return math.log1p(
                bisect_left(seq, t - hi * U) - bisect_left(seq, t - lo * U)
            )

        error = 4 if due is None else abs(t / U - due)
        k = bisect_left(beats, t - U // 2)
        return (
            error <= 0.5,
            due is None,
            count(own, 60),
            count(other, 60, 1),
            k < len(beats) and beats[k] <= t + U // 2,
            count(own, 12),
            duration,
            min(4, error),
            count(other, 1),
        )

    return features


def whole_window(t, marks, gaps, rate, p):
    if any(
        bisect_left(seq, t) != bisect_left(seq, t - back * U // 10)
        for seq, back in ((marks, 24), (gaps, 94))
    ):
        return False
    start = ((t - 23 * U // 10) * rate - 1) // (2 * U)
    last = (t * rate - 1) // (2 * U)
    return np.all(p[start : last + 1] >= 1)


def build(root):
    rows, days, bad = sc.load(root)
    sc.add_roles(root, rows)
    waits, ctx = sc.intervals(rows, days, bad, sc.wearer)
    ev, mem, _, first = sc.pairs(waits)
    print(
        "rows, flagged, waits, events, members",
        len(rows),
        len(bad),
        len(waits),
        len(first),
        len(ev),
    )
    assert (len(waits), len(first)) == (1002, 959)
    with sc.wj.checked(root, "deployments.csv", {"deployments.csv": WEAR}).open() as f:
        bounds = {
            "sw" + r["tag"][-4:]: (
                (int(r["on_whale_s"]) + 90) * U,
                (int(r["off_whale_s"]) - 30) * U,
            )
            for r in csv.DictReader(f)
        }
    index = {x["line"]: x for x in rows}
    keys = defaultdict(list)
    for k, i in enumerate(ev):
        keys[waits[i]["tag"]].append(k)
    x = np.full((len(ev), 9 + 9 * len(LAGS)), np.nan)
    clear = np.zeros(len(ev), bool)
    full = np.zeros(len(ev), bool)
    lines = np.zeros(len(ev), int)
    for tag, kk in keys.items():
        if tag in SKIP:
            print(tag, "skip", len(kk))
            continue
        group = sorted(ctx[tag]["group"], key=lambda r: (r["start"], r["line"]))
        nxt = {u["line"]: v for u, v in pairwise(r for r in group if r["focal"] == 1)}
        clicks = sorted(t for r in group for t in r["clicks"])
        gaps = sorted(r["last"] for r in group if not r["complete"])
        features = history(group)
        valid, times = [], []
        lo, hi = bounds[tag]
        for k in kk:
            origin, v = waits[ev[k]]["line"], waits[mem[k]]
            r = index[v["line"]]
            t = r["end"] + nxt[origin]["start"] - index[origin]["end"]
            if not lo <= t <= hi:
                continue
            lines[k] = nxt[origin]["line"]
            args = t, v["due"], (r["end"] - r["start"]) / U
            x[k, :9] = features(*args)
            if ev[k] == mem[k]:
                assert tuple(x[k, :9]) == history([y for y in group if y["start"] < t])(
                    *args
                )
            clear[k] = all(
                bisect_left(seq, t) == bisect_left(seq, t - back * U // 10)
                for seq, back in ((clicks, 6), (gaps, 76))
            )
            valid.append(k)
            times.append(t)
        if valid:
            trace = sensor(root, tag)
            x[valid, 9:] = motion(times, *trace)
            full[valid] = [whole_window(t, clicks, gaps, *trace[:2]) for t in times]
        print(
            tag,
            days[tag],
            "members, within wear, finite",
            len(kk),
            len(valid),
            np.isfinite(x[valid]).all(1).sum(),
        )
    parent = [
        i
        for i in range(x.shape[1])
        if i < 9 or LAGS[(i - 9) // 9] not in (10, 20, 30, 50)
    ]
    good = np.isfinite(x[:, parent]).all(1)
    assert np.isfinite(x[good]).all()
    tags = np.array([waits[i]["tag"] for i in ev[first]])
    dates = np.array([days[t] for t in tags])
    return (x, first, lines[first], tags, dates, good, clear, full), (
        ctx,
        bad,
        bounds,
        days,
    )


def compare(data, label, detail):
    x, first, lines, tags, dates, good, clear, full = data
    if label == "clear":
        good = good & clear
    if label == "full":
        good = good & full
    keep = good[first] & (np.add.reduceat(good.astype(int), first) >= 2)
    if label == "drop":
        keep &= dates != "2015-03-02"
    use = good & np.repeat(keep, np.diff(np.r_[first, len(x)]))
    x, dates, lines = x[use], dates[keep], lines[keep]
    first = np.cumsum(use)[first[keep]] - 1
    print(label, "events,members,C present", len(first), len(x), sum(x[first, 8] > 0))
    model = sc.Cox(x, first, dates)

    def score(cols):
        out = np.empty(len(first))
        for d in sorted(set(dates)):
            test = dates == d
            beta = model.fit(cols, ~test)
            *_, g, lp = model.terms(cols, beta)
            assert np.max(abs(g[~test].sum(0) - beta)) < 1e-6
            out[test] = lp[test]
        return out

    def m(lag):
        start = 9 + 9 * LAGS.index(lag)
        return list(range(start, start + 9))

    base = score(BASE)
    gains = {}
    if label == "main":
        assert (len(first), len(x)) == (860, 98058)
        for lag, target in [(0, 0.09731), (150, 0.00037)]:
            gains[f"M{lag}"] = score(BASE + m(lag)) - base
            print("gate", lag, gains[f"M{lag}"].mean(), flush=True)
            assert round(gains[f"M{lag}"].mean(), 5) == target
        gains["noX"] = score(BASE + m(0)[:-2]) - base
    for lag in (0, 10, 20, 30, 50, 100) if label == "main" else (0, 30):
        gains[f"X{lag}"] = score(BASE + m(lag)[-2:]) - base
    if label == "main":
        cue = score(BASE + C)
        for lag in (0, 30):
            gains[f"CX{lag}"] = score(BASE + C + m(lag)[-2:]) - cue
    delta = np.column_stack(list(gains.values()))
    print(label, "columns", *gains)
    print(label, "baseline and positive gains", base.mean(), (delta > 0).sum(0))
    daily, omit = [], []
    for d in sorted(set(dates)):
        hit = dates == d
        daily.append(delta[hit].mean(0))
        omit.append(delta[~hit].mean(0))
        print(label, d, hit.sum(), daily[-1])
    print(
        label,
        "mean, equal, wins, omit min/max",
        delta.mean(0),
        np.mean(daily, 0),
        (np.array(daily) > 0).sum(0),
        np.min(omit, 0),
        np.max(omit, 0),
    )
    if detail:
        for i, line in enumerate(lines):
            print("event", label, line, model.size[i], base[i], *delta[i])
    return set(tags[keep])


def matched(starts, trace, detail):
    b, a = starts
    edges = sorted(
        (abs(t - s), i, j)
        for i, (t, z) in b.items()
        for j, (s, y) in a.items()
        if abs(t - s) <= 300 * U and abs(z - y) <= 5
    )
    used = set()
    for _, i, j in edges:
        if i in used or j in used:
            continue
        used.update((i, j))
        x = motion([b[i][0], a[j][0]], *trace)
        rise = np.array([x[:, 9 * k + 7] - x[:, 9 * k + 8] for k in (3, 0)])
        if detail:
            print("pair", i, j, *rise.ravel())
        yield np.column_stack(
            (rise, rise[:, 0] - rise[:, 1], rise[:, 0] > rise[:, 1])
        ).ravel()


def clicks(root, tags, context, detail):
    ctx, bad, bounds, days = context
    pairs = defaultdict(list)
    cell = defaultdict(list)
    exclusions = Counter()
    for tag in sorted(tags):
        trace = sensor(root, tag)
        rate, p, a, _ = trace
        starts = ({}, {})
        lo, hi = bounds[tag]
        rows = ctx[tag]["group"]
        marks = sorted(t for r in rows for t in r["clicks"])
        gaps = sorted(r["last"] for r in rows if not r["complete"])
        for r in rows:
            if (
                r["line"] in bad
                or not r["complete"]
                or r["n"] < 2
                or r["focal"] is None
            ):
                exclusions["row"] += 1
                continue
            exclusions["eligible rows"] += 1
            for i, t in enumerate(r["clicks"], 1):
                j = (t * rate - 1) // (2 * U)
                if not lo <= t <= hi or (tag == "sw106a" and t > 30000 * U):
                    exclusions["wear/106a"] += 1
                    continue
                z = slice(j - 4, j + 3)
                if (
                    j < 4
                    or j + 2 >= len(p)
                    or not np.all(p[z] >= 1)
                    or not np.isfinite(a[z]).all()
                    or not np.isfinite(p[z]).all()
                ):
                    exclusions["sensor/depth"] += 1
                    continue
                k = bisect_left(marks, t)
                if k + 1 < len(marks) and marks[k + 1] == t:
                    exclusions["ties"] += 1
                    continue
                clean = not (
                    k
                    and marks[k - 1] >= t - U // 2
                    or any(t - 15 * U // 2 <= b <= t for b in gaps)
                )
                exclusions["clear" if clean else "preceding"] += 1
                near = t * rate - 2 * U * j <= U
                group = ("B" if r["focal"] else "A") + ("1" if i == 1 else "+")
                if i == 1 and whole_window(t, marks, gaps, rate, p):
                    starts[1 - r["focal"]][r["line"]] = t, p[j]
                    exclusions["full " + group] += 1
                steps = np.log(1e-10 + np.linalg.norm(np.diff(a[z], axis=0), axis=1))
                if detail:
                    print(
                        "click", r["line"], i, tag, group, int(clean), int(near), *steps
                    )
                for panel in ["all"] + (["clear"] if clean else []):
                    cell[panel, group, tag, near].append((r["line"], steps))
        for pair in matched(starts, trace, detail):
            pairs[days[tag]].append(pair)
    print("phase exclusions", exclusions)
    daily = []
    print("matched columns at .3 s, then zero: B, A, difference, B win fraction")
    for day, rows in sorted(pairs.items()):
        daily.append(np.mean(rows, 0))
        print("matched", day, len(rows), daily[-1])
    biggest = min(pairs, key=lambda day: (-len(pairs[day]), day))
    for skip in (None, biggest):
        pooled = [r for day in pairs if day != skip for r in pairs[day]]
        equal = [r for day, r in zip(sorted(pairs), daily) if day != skip]
        print("matched skip", skip, len(pooled), np.mean(pooled, 0), np.mean(equal, 0))
    diff = np.array(daily)[:, 2]
    flips = [
        abs(diff @ signs) >= abs(sum(diff)) - 1e-12
        for signs in product([-1, 1], repeat=len(diff))
    ]
    print("flips", sum(flips), len(flips))
    return cell


def profiles(cell, days):
    print(
        "profile columns: near, far, difference, shift -1, shift +1, displaced, levels -3..2 relative to -2"
    )
    for panel, stable in [("clear", False), ("clear", True), ("all", False)]:
        for group in ("B1", "B+", "A1", "A+"):
            daily = defaultdict(list)
            lines = set()
            count = Counter()
            for tag, day in sorted(days.items()):
                if stable and tag in SLIP:
                    continue
                halves = [cell[panel, group, tag, near] for near in (True, False)]
                if min(map(len, halves)) < 3:
                    continue
                for near, half in zip(("near", "far"), halves):
                    count[near] += len(half)
                    lines.update(line for line, _ in half)
                n, f = [np.mean([s for _, s in half], 0) for half in halves]
                diff = n - f
                level = (n + f) / 2
                daily[day].append(
                    np.r_[
                        n[3] - n[1],
                        f[3] - f[1],
                        diff[3] - diff[1],
                        diff[2] - diff[1],
                        diff[4] - diff[1],
                        diff[1] - diff[0],
                        level - level[1],
                    ]
                )
                print("tag", panel, stable, group, tag, day, *map(len, halves))
            if not daily:
                print("empty", panel, stable, group)
                continue
            values = np.array([np.mean(daily[d], 0) for d in sorted(daily)])
            for d, v in zip(sorted(daily), values):
                print("date", panel, stable, group, d, *v[:6])
            print(
                "phase",
                panel,
                stable,
                group,
                len(lines),
                count["near"],
                count["far"],
                len(values),
                (values[:, 2] > 0).sum(),
                values.mean(0),
            )
            if len(values) > 1:
                leave = (values.sum(0) - values) / (len(values) - 1)
                print("omit", leave[:, 2].min(), leave[:, 2].max())


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("--detail", action="store_true")
    args = ap.parse_args()
    np.set_printoptions(precision=7, linewidth=250)
    data, context = build(args.root)
    for label in ("main", "clear", "drop", "full"):
        tags = compare(data, label, args.detail)
        if label == "main":
            profiles(clicks(args.root, tags, context, args.detail), context[-1])
