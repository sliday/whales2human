"""Audit #1336 on its original risk sets. See plan.md for windows and limits."""

import argparse
import importlib.util
import itertools
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

source = Path(__file__).resolve().parents[1] / "off-beat" / "score.py"
spec = importlib.util.spec_from_file_location("parent", source)
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)
U = sc.wj.U
SIDES = ("before", "after")


def seconds(row):
    return sc.sec(row["start"])


def ordered(rows):
    return sorted(rows, key=lambda x: (x["start"], x["line"]))


def labels(rows):
    """Use only the start stream to define beat flags and projections."""
    streams = defaultdict(list)
    for x in ordered(rows):
        if x["focal"] is not None:
            streams[x["tag"], x["role"] if not x["focal"] else None].append(x)
    off, moved, beats = set(), set(), []
    for (_, role), stream in streams.items():
        labs, _ = sc.beat_labels(list(map(seconds, stream)), 0.5)
        for i, lab in enumerate(labs):
            if lab == sc.OFF:
                off.add(stream[i]["line"])
                moved.add(stream[(i + 1) % len(stream)]["line"])
            if role is not None and i:
                s = stream[i]["start"]
                p = s - stream[i - 1]["start"]
                if 3 * U // 2 <= p <= 8 * U:
                    beats.extend(s + d for d in (p, 2 * p) if d <= 12 * U)
    return off, moved, sorted(beats)


def cohort(rows, dates, flags, off, detail):
    ivs, ctx, marks, other = sc.prepare(rows, dates, flags, sc.wearer, lambda x: x["focal"] == 0)
    risk = sc.pairs(ivs)
    design = sc.design(ivs, risk, marks, other)
    events, exposed = {}, {side: {} for side in SIDES}
    for c in ctx.values():
        own = ordered([r for r in c["group"] if r["focal"] == 1])
        for prev, cur in itertools.pairwise(own):
            events[prev["line"]] = cur
    for v in ivs:
        if not v["event"]:
            continue
        b = events[v["line"]]
        for x in ctx[v["tag"]]["group"]:
            if x["focal"] != 0 or x["line"] not in off:
                continue
            t, s = v["stop"], seconds(x)
            if t - 1 < s <= t + 1:
                side = SIDES[int(s > t)]
                exposed[side].setdefault(b["line"], set()).add(x["line"])
                if detail:
                    print("exposed", side, v["date"], b["line"], x["line"])
    counts = [len(exposed[k]) for k in SIDES]
    assert (len(ivs), len(risk[3]), counts) == (1002, 959, [91, 73])
    assert list(design[risk[3]][:, [sc.HF, sc.UF]].sum(0)) == counts
    print("intervals, events, exposed", len(ivs), len(risk[3]), counts)
    return ivs, ctx, risk, events, exposed


def clocks(ctx, dates):
    for b in sorted(ctx):
        for a in sorted(ctx):
            if a == b or not dates[b] or dates[a] != dates[b]:
                continue
            B, A = ctx[b]["group"], ctx[a]["group"]
            pairs = [(x, y) for x in B for y in A if x["n"] >= 4 and sc.wj.same_gaps(x, y)]
            if len(pairs) < 20:
                continue
            times = np.array([seconds(y) for x, y in pairs])
            lag = np.array([seconds(x) - seconds(y) for x, y in pairs])
            center = max(lag, key=lambda d: np.sum(abs(lag - d) < 0.25))
            keep = abs(lag - center) < 0.25
            if keep.sum() < 20:
                continue
            slope, offset = np.polyfit(times[keep], lag[keep], 1)
            r = max(abs(lag[keep] - (times[keep] * slope + offset)))
            print(
                f"{b} <- {a}: {keep.sum()} anchors, {offset:.7f} s, "
                f"{1e6 * slope:.3f} ppm, drift/10s {1e4 * slope:.3f} ms, r {1e3 * r:.3f} ms"
            )
            mapped = {y["line"]: seconds(y) * (1 + slope) + offset for y in A}
            yield b, a, mapped, r, pairs


def travel(pairs, mapped, r, off, detail):
    near = [(x, y) for x, y in pairs if abs(seconds(x) - mapped[y["line"]]) <= 0.05]
    uses = Counter(z["line"] for pair in near for z in pair)
    links = [
        (x, y)
        for x, y in near
        if uses[x["line"]] == uses[y["line"]] == 1 and {x["focal"], y["focal"]} == {0, 1}
    ]
    delays, surprise = [], []
    for x, x2 in links:
        if not x["focal"]:
            continue
        for y1, y in links:
            if not y["focal"]:
                continue
            d1, d2 = y1["start"] - x["start"], y["start"] - x2["start"]
            if max(abs(d1), abs(d2)) > 10 * U:
                continue
            tau = 500 * (d1 - d2) / U
            early = d1 + d2 != 0 and (x if d1 + d2 > 0 else y)["line"] in off
            delays.append(tau)
            if early:
                surprise.append(tau)
            if detail:
                print("travel", x["line"], y["line"], tau, early)
    print(
        "near, directed",
        len(near),
        len(links),
        "apparent ms",
        sorted(delays),
        "early off",
        sorted(surprise),
        "clears",
        bool(delays and np.ptp(delays) > 2000 * r),
    )


def similar(x, y):
    return x["n"] == y["n"] and all(abs(i - j) < U // 100 for i, j in zip(x["gaps"], y["gaps"]))


def probes(ctx, b, a, mapped, shift):
    own = [x for x in ctx[b]["group"] if x["focal"] == 1]
    rest = [x for x in ctx[b]["group"] if x["focal"] != 1]
    for y in ctx[a]["group"]:
        t = mapped[y["line"]] + shift
        if not any(sc.sec(lo) <= t <= sc.sec(hi) for lo, hi, _ in ctx[b]["clusters"]):
            continue
        if any(abs(seconds(x) - t) < 0.05 and similar(x, y) for x in own):
            continue
        after = [x for x in own if 0 < t - seconds(x) <= 1]
        targets = after or [x for x in own if -1 <= t - seconds(x) <= 0]
        if targets:
            found = [x for x in rest if abs(seconds(x) - t) < 0.05]
            yield y, "after" if after else "before", targets, found


def masking(ctx, dates, flags, off, exposed, scored, detail):
    aligned = list(clocks(ctx, dates))
    for b, a, mapped, r, pairs in aligned:
        if b < a:
            travel(pairs, mapped, r, off, detail)
    for direction in (0, -1, 1):
        totals = defaultdict(Counter)
        overlap = defaultdict(set)
        for b, a, mapped, r, _ in aligned:
            local = Counter()
            for y, side, targets, found in probes(ctx, b, a, mapped, direction * r):
                lines = {x["line"] for x in found}
                starts = {x["line"] for x in targets}
                overlap["B", side].update(starts)
                own = y["focal"] == 1
                unexpected = own and y["line"] in off
                strong = unexpected and len(found) == 1 and similar(y, found[0])
                for group, use in [("all", True), ("own", own), ("off", unexpected)]:
                    if not use:
                        continue
                    c = totals[group, side]
                    c["n"] += 1
                    c["found"] += bool(lines)
                    c["cue flagged"] += bool(lines & flags)
                    c["B flagged"] += bool(starts & flags)
                    c["off found"] += bool(lines & off)
                    local[group, side] += 1
                    overlap[group, side].update(i for i in starts if exposed[side].get(i, set()) & lines)
                if strong:
                    overlap["strong", side].update(
                        i for i in starts if exposed[side].get(i, set()) & lines
                    )
                if detail and not direction:
                    print("probe", b, a, side, y["line"], sorted(starts), sorted(lines), unexpected)
            if not direction:
                print(
                    b,
                    a,
                    "probes before/after (all, own, off)",
                    [local[g, k] for g in ("all", "own", "off") for k in SIDES],
                )
        print("clock shift in r", direction)
        for key, counts in sorted(totals.items()):
            print(*key, dict(counts), "same events", sorted(overlap[key]))
        print("strong", [sorted(overlap["strong", s]) for s in SIDES])
        for s in SIDES:
            targets = overlap["B", s]
            print(
                s,
                "distinct B, in 959, exposed",
                len(targets),
                sorted(targets & scored),
                sorted(targets & exposed[s].keys()),
            )
        if not direction:
            assert [
                (totals[g, s]["found"], totals[g, s]["n"]) for g in ("all", "own") for s in SIDES
            ] == [(52, 56), (51, 63), (28, 28), (27, 29)]


def streams(rows):
    off, moved, beats = labels(rows)
    own = sorted(x["start"] for x in rows if x["focal"] == 1)
    others = ordered([x for x in rows if x["focal"] == 0])
    return (
        own,
        [x["start"] for x in others],
        beats,
        [x["start"] for x in others if x["line"] in off],
        [x["start"] for x in others if x["line"] in moved],
    )


def features(t, due, marks):
    own, other, beats, off, moved = marks

    def count(times, span, skip=0):
        return bisect_left(times, t - skip * U) - bisect_left(times, t - span * U)

    return (
        due is not None and abs(sc.sec(t) - due) <= 0.5,
        due is None,
        math.log1p(count(own, 60)),
        math.log1p(count(other, 60, 1)),
        bisect_right(beats, t + U // 2) > bisect_left(beats, t - U // 2),
        math.log1p(count(other, 1)),
        count(off, 1) > 0,
        count(moved, 1) > 0,
    )


def forecast(ivs, ctx, risk, events, by_line, detail):
    ev, member, _, first = risk
    times = {tag: streams(c["group"]) for tag, c in ctx.items()}
    X = []
    for i, j in zip(ev, member):
        v = ivs[j]
        b, start = ivs[i]["line"], v["line"]
        t = by_line[start]["end"] + events[b]["start"] - by_line[b]["end"]
        tag = v["tag"]
        f = features(t, v["due"], times[tag])
        if i == j:  # Delete present and future, and all click data, at each event.
            prefix = [
                {k: x[k] for k in ("tag", "line", "start", "focal", "role")}
                for x in ctx[tag]["group"]
                if x["start"] < t
            ]
            assert features(t, v["due"], streams(prefix))[:-1] == f[:-1]
        X.append(f)
    dates = np.array([ivs[i]["date"] for i in ev[first]])
    model = sc.Cox(np.array(X, float), first, dates)
    print("predictor off entries", int(model.X[first, 6].sum()), "prefix checks", len(first))
    base = list(range(6))
    for drop in (None, Counter(dates).most_common(1)[0][0]):
        keep = dates != drop
        scores = np.zeros((len(first), 5))
        for d in sorted(set(dates[keep])):
            use = keep & (dates != d)
            test = dates == d
            for k, cols in enumerate((base[:-1], base, base + [6], base + [7], base[:-1] + [6])):
                beta = model.fit(cols, use)
                *_, grad, lp = model.terms(cols, beta)
                assert np.max(abs(grad[use].sum(0) - beta)) < 1e-7
                scores[test, k] = lp[test]
            if not drop:
                print(
                    d,
                    int(test.sum()),
                    "gains activity, surprise, displaced, surprise alone",
                    "{:.7f} {:.7f} {:.7f} {:.7f}".format(
                        *tuple((scores[test, 1:] - scores[test][:, [0, 1, 1, 0]]).mean(0))
                    ),
                )
        print(
            "drop",
            drop,
            int(keep.sum()),
            "mean logs",
            scores[keep].mean(0),
            "gains",
            (scores[keep, 1:] - scores[keep][:, [0, 1, 1, 0]]).mean(0),
        )
        if detail and not drop:
            for i, values in zip(ev[first], scores):
                print("score", events[ivs[i]["line"]]["line"], *values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    rows, dates, flags = sc.load(args.root)
    sc.add_roles(args.root, rows)
    off, _, _ = labels(rows)
    print("rows, flags", len(rows), len(flags))
    ivs, ctx, risk, events, exposed = cohort(rows, dates, flags, off, args.detail)
    scored = {events[v["line"]]["line"] for v in ivs if v["event"]}
    masking(ctx, dates, flags, off, exposed, scored, args.detail)
    forecast(ivs, ctx, risk, events, {x["line"]: x for x in rows}, args.detail)


if __name__ == "__main__":
    main()
