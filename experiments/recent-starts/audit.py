"""Rebuild #1797 using the merged #1336 cohort. See plan.md."""

import argparse
import importlib.util
import math
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np

source = Path(__file__).resolve().parents[1] / "off-beat" / "score.py"
spec = importlib.util.spec_from_file_location("off_beat", source)
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)
U = sc.wj.U
MS = U // 1000


def streams(rows):
    own, other, beats, last = [], [], [], {}
    for r in rows:
        s = r["start"]
        if r["focal"] == 1:
            own.append(s)
        elif r["focal"] == 0:
            other.append(s)
            p = s - last.get(r["role"], s)
            if 3 * U // 2 <= p <= 8 * U:
                beats.extend(s + d for d in (p, 2 * p) if d <= 12 * U)
            last[r["role"]] = s
    return own, other, sorted(beats)


def features(t, due, series):
    own, other, beats = series
    i, j = bisect_left(other, t - U), bisect_left(other, t)
    return (
        due is not None and abs(sc.sec(t) - due) <= 0.5,
        due is None,
        math.log1p(bisect_left(own, t) - bisect_left(own, t - 60 * U)),
        math.log1p(i - bisect_left(other, t - 60 * U)),
        bisect_right(beats, t + U // 2) > bisect_left(beats, t - U // 2),
        i,
        j,
    )


def shared(a, b):
    return sc.wj.shared_click(a, b["clicks"])


def clean(window, bad):
    kept = []
    for a in window:
        if a["line"] not in bad and not any(shared(a, b) or sc.wj.same_gaps(a, b) for b in kept):
            kept.append(a)
    return kept


def separated(a, b):
    return (
        a["ipi"] is not None and b["ipi"] is not None and abs(a["ipi"] - b["ipi"]) > sc.wj.IPI_BAND
    )


def three(a, t):
    return len(a["clicks"]) >= 3 and a["clicks"][2] < t


def describe(window, kept, t, target, end):
    info = Counter()
    for a, b in combinations(window, 2):
        distinct = bool(a["role"] and b["role"] and a["role"] != b["role"])
        info["distinct" if distinct else "same/unknown"] += 1
        for key, yes in [
            ("tie", a["start"] == b["start"]),
            ("shared", shared(a, b)),
            ("gap", sc.wj.same_gaps(a, b)),
            ("before_E", a["start"] < end),
        ]:
            if yes:
                info[key] += 1
        if not (
            a in kept
            and b in kept
            and distinct
            and a["complete"]
            and b["complete"]
            and a["end"] > b["start"]
            and separated(a, b)
        ):
            continue
        info["proxy"] += 1
        if target and separated(a, target) and separated(b, target):
            info["apart_from_B"] += 1
        if three(a, t) and three(b, t) and any(b["start"] < c < t for c in a["clicks"]):
            info["visible"] += 1
    return info


def build(root, detail):
    rows, dates, flags = sc.load(root)
    sc.add_roles(root, rows)
    iv, ctx = sc.intervals(rows, dates, flags, sc.wearer)
    ev, member, _, first = sc.pairs(iv)
    assert all(dates.values()) and (len(flags), len(iv), len(first)) == (457, 1002, 959)
    print(
        "rows, flags, intervals, events, members",
        len(rows),
        len(flags),
        len(iv),
        len(first),
        len(ev),
    )
    independent, reasons, _, _ = sc.wj.build(rows, dates, flags)
    assert [(v["line"], v["event"]) for v in iv] == [(v["line"], v["event"]) for v in independent]
    print("exclusions", reasons)
    by_line = {r["line"]: r for r in rows}
    data, targets, bad = {}, {}, set()
    for tag, c in ctx.items():
        group = sorted(c["group"], key=lambda r: (r["start"], r["line"]))
        bs = [r for r in group if r["focal"] == 1]
        targets.update((a["line"], b) for a, b in pairwise(bs))
        clicks = sorted(x for b in bs for x in b["clicks"])
        other = [r for r in group if r["focal"] == 0]
        bad.update(a["line"] for a in other if sc.wj.shared_click(a, clicks))
        data[tag] = group, other, streams(group)
        print("view", dates[tag], tag, len(group), sum(v["tag"] == tag for v in iv))
    print("all A sharing B click", len(bad))
    X, event_lines, counts, days = [], [], [], []
    combos, event_combos, removed, used = set(), set(), set(), set()
    diagnostics = defaultdict(Counter)
    distinct = defaultdict(set)
    for i, j in zip(ev, member):
        v, origin = iv[j], iv[i]["line"]
        target = targets[origin]
        end = by_line[v["line"]]["end"]
        t = end + target["start"] - by_line[origin]["end"]
        group, other, series = data[v["tag"]]
        f = features(t, v["due"], series)
        window = other[f[-2] : f[-1]]
        kept = clean(window, bad)
        n = len(window)
        lines = tuple(r["line"] for r in window)
        used.update(lines)
        removed.update(set(lines) - {r["line"] for r in kept})
        roles = len({a["role"] for a in window})
        age = (t - window[-1]["start"]) / U if n else 0
        X.append(
            (
                *f[:5],
                math.log1p(bool(n)),
                math.log1p(n),
                n >= 2,
                age,
                math.log1p(bool(kept)),
                math.log1p(len(kept)),
                math.log1p(roles),
                0,
            )
        )
        counts.append(n)
        if n >= 2:
            assert n == 2
            combos.update(combinations(lines, 2))
            if detail:
                print("pair", target["line"], v["line"], *lines, "kept", len(kept))
            distinct["kept" if len(kept) == 2 else "suspect"].add(lines)
            for label in describe(window, kept, t, None, end):
                distinct[label].add(lines)
            diagnostics["members"].update(describe(window, kept, t, None, end))
        if i != j:
            continue
        assert features(t, v["due"], streams([r for r in group if r["start"] < t])) == f
        days.append(v["date"])
        event_lines.append(target["line"])
        info = describe(window, kept, t, target, end)
        diagnostics["events"].update(info)
        event_combos.update(combinations(lines, 2))
        if n == 2 and detail:
            conflicts = [
                (a["line"], b["line"], "prior" if y < t else "later/tied")
                for a in window
                for b in group
                if b["focal"] == 1
                for x in a["clicks"]
                for y in b["clicks"]
                if abs(x - y) <= MS
            ]
            print(
                "audit",
                target["line"],
                "third clicks",
                sum(three(a, t) for a in window),
                "shared with B",
                conflicts,
            )
        if detail and (n >= 2 or len(kept) != n):
            print(
                "case",
                v["date"],
                target["line"],
                lines,
                "kept",
                [a["line"] for a in kept],
                dict(info),
            )
        for shift in (-MS, 0, MS):
            times = series[1]
            k = bisect_left(times, t - shift) - bisect_left(times, t - U - shift)
            diagnostics[f"shift {shift // MS} ms"][k] += 1
            if k != n:
                diagnostics["changed by ms"][shift // MS] += 1
        diagnostics["third"][sum(three(a, t) for a in window)] += 1
        diagnostics["clean"][len(kept)] += 1
    print("A used, flagged, removed", len(used), len(used & flags), len(removed))
    for label, pairs in [("members", combos), ("events", event_combos)]:
        print(
            label, "unique pairs", len(pairs), Counter(dates[by_line[a]["tag"]] for a, b in pairs)
        )
    for key, value in diagnostics.items():
        print(key, value)
    for key, pairs in distinct.items():
        print(
            "unique member pairs",
            key,
            len(pairs),
            Counter(dates[by_line[a]["tag"]] for a, b in pairs),
        )
    X = np.array(X, float)
    # Post hoc. Preserve presence in every cell, restore one class at a time.
    second = X[:, 6] - X[:, 5]
    ok = X[:, 10] > X[:, 9]
    X = np.column_stack((X, X[:, 5] + second * ok, X[:, 5] + second * ~ok))
    for start, stop in zip(first, [*first[1:], len(ev)]):
        idx = np.flatnonzero(X[start:stop, 5]) + start
        idx = idx[np.argsort(member[idx])]
        X[idx, 12] = np.roll(X[idx, 7], 1)
    return sc.Cox(X, first, days), np.array(counts), event_lines


def score(model, counts, lines, detail):
    dates, first = model.dates, model.first
    many = np.maximum.reduceat(counts, first) >= 2
    n = counts[first]
    models = {
        "base": [],
        "P": [5],
        "C": [6],
        "X": [5, 7],
        "age": [5, 8],
        "extra": [5, 8, 7],
        "rotate": [5, 8, 12],
        "cleanP": [9],
        "cleanC": [10],
        "roles": [11],
    }
    contrasts = [
        "C-base",
        "P-base",
        "C-P",
        "C-cap",
        "X-P",
        "extra-age",
        "rotate-age",
        "cleanC-cleanP",
        "roles-C",
    ]
    print("gains", *contrasts)
    for drop in (None, Counter(dates).most_common(1)[0][0]):
        keep = dates != drop
        scores = {k: np.zeros(len(n)) for k in [*models, "cap", "pass", "suspect"]}
        day_means = []
        for d in sorted(set(dates[keep])):
            test = dates == d
            train = keep & ~test
            for key, extra in models.items():
                cols = list(range(5)) + extra
                beta = model.fit(cols, train)
                *_, grad, lp = model.terms(cols, beta)
                assert np.max(abs(grad[train].sum(0) - beta)) < 1e-7
                scores[key][test] = lp[test]
                if key == "C":
                    for name, col in [("cap", 5), ("pass", 13), ("suspect", 14)]:
                        scores[name][test] = model.terms([0, 1, 2, 3, 4, col], beta)[-1][test]
            gain = np.column_stack(
                [scores[a] - scores[b] for a, b in (x.split("-") for x in contrasts)]
            )
            day_means.append(gain[test].mean(0))
            if not drop:
                print(
                    d,
                    "N",
                    dict(Counter(n[test].tolist())),
                    "sets",
                    many[test].sum(),
                    "gains",
                    *[f"{x:.8f}" for x in day_means[-1]],
                )
        for key in ("pass", "suspect"):
            print(
                key,
                "restored first, complement last",
                (scores[key] - scores["cap"])[keep].sum(),
                (scores["C"] - scores[key])[keep].sum(),
            )
        print("drop", drop, keep.sum(), "pooled", gain[keep].mean(0))
        print(
            "gains over base",
            {k: float((v - scores["base"])[keep].mean()) for k, v in scores.items()},
        )
        print("equal-date", np.mean(day_means, axis=0))
        print(
            "wins losses ties",
            [(int(sum(x > 0)), int(sum(x < 0)), int(sum(x == 0))) for x in gain[keep].T],
        )
        for name, mask in [("event", n >= 2), ("other", many & (n < 2)), ("neither", ~many)]:
            print(name, sum(mask & keep), "sum refit, fixed", gain[mask & keep, 2:4].sum(0))
        if not drop:
            assert abs(gain[:, 0].mean() - 0.05017369) < 1e-7
            if detail:
                for i, line in enumerate(lines):
                    print(
                        "score",
                        line,
                        n[i],
                        int(many[i]),
                        *(scores[key][i] for key in [*models, "cap"]),
                    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root")
    parser.add_argument("--detail", action="store_true")
    args = parser.parse_args()
    score(*build(args.root, args.detail), args.detail)
