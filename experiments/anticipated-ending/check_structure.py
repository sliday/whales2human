"""Recount H04–H08 from decimal source times and independently refit the main models."""

from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from itertools import combinations
from math import exp, log, log2
from pathlib import Path
from statistics import mean
import sys

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "second-gap-surprise")]
import check_surprise as audit

LATER = "091a 097a 100b 103a 115b 133a 134a".split()
TAGS = audit.DEV + LATER
CUTOFF = dict(
    zip(
        "061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
        [26800, 35570, 34230, 32455, 30625, 32145, 23360, 33440, 31590],
    )
)


def load(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def blocks(rows, key):
    result = defaultdict(list)
    for r in rows:
        result[key(r)].append(r)
    return list(result.values())


def clean(tag, marks):
    return marks[-1] < CUTOFF.get(tag, float("inf"))


def gaps(t):
    return [b - a for a, b in zip(t, t[1:])]


def ok(t):
    return len(t) >= 3 and all(15 <= x * 1000 <= 600 for x in gaps(t))


def disputed(records):
    views = defaultdict(list)
    for rec, seq in records.items():
        for i, role, t, _ in seq:
            if role == 1 and len(t) >= 2:
                views[rec[2:5], len(t)].append((rec[5], i, gaps(t)))
    result = set()
    for seq in views.values():
        for (u, i, x), (v, j, y) in combinations(seq, 2):
            if u != v and all(abs(a - b) <= D(".002") for a, b in zip(x, y)):
                result.update((i, j))
    return result


def ratio_slope(rows, x, y, key):
    # Pairwise differences yield the fixed-effect slope without demeaning.
    num = den = 0.0
    n = 0
    for block in blocks(rows, key):
        if len(set(r[x] for r in block)) < 2:
            continue
        n += len(block)
        for a, b in combinations(block, 2):
            dx = log(a[x] / b[x])
            num += dx * (a[y] - b[y]) / len(block)
            den += dx * dx / len(block)
    if den:
        return num / den, n


def check_shapes(records, ids, flags, folder):
    rows = []
    for rec, seq in records.items():
        tag = rec[2:6]
        for i, role, t, complete in seq:
            if (
                tag in TAGS
                and role == 1
                and i not in flags
                and clean(tag, t)
                and complete
                and ok(t)
            ):
                g = gaps(t)
                shape = "".join(
                    "+" if b >= D("1.25") * a else "-" if b <= D(".8") * a else "="
                    for a, b in zip(g, g[1:])
                )
                rows.append(
                    dict(
                        tag=tag,
                        rec=rec,
                        i=i,
                        n=len(g),
                        first=log(g[0]),
                        average=mean(map(log, g)),
                        duration=log(sum(g)),
                        shape=shape,
                    )
                )
    saved = {int(r["row"]): r for r in load(folder / "shapes.csv")}
    assert set(saved) == {r["i"] for r in rows}
    for tag in TAGS:
        freq = Counter(
            r["shape"] for r in rows if r["tag"] in audit.DEV and ids[r["tag"]] != ids[tag]
        )
        for r in rows:
            if r["tag"] == tag:
                r["count"] = freq[r["shape"]]
                record = saved[r["i"]]
                assert r["shape"] == record["shape"] and r["count"] == int(record["reference"])
    for tags in (audit.DEV, LATER):
        sample = [r for r in rows if r["tag"] in tags]
        print("shape panel", len(sample))
        for label, y in [
            ("H06", "first"),
            ("average", "average"),
            ("4–6 clicks", "first"),
            ("H08", "duration"),
        ]:
            series = {}
            for tag in tags:
                sub = [r for r in sample if r["tag"] == tag]
                if label == "4–6 clicks":
                    sub = [r for r in sub if 3 <= r["n"] <= 5]
                if label == "H08":
                    fit = ratio_slope(
                        [r for r in sub if r["count"] >= 5],
                        "count",
                        y,
                        lambda r: (r["rec"], r["n"]),
                    )
                else:
                    fit = ratio_slope(sub, "n", y, lambda r: r["rec"])
                if fit:
                    series[tag] = fit
            n = sum(k for v, k in series.values())
            print(
                label,
                n,
                "mean",
                mean(v for v, k in series.values()),
                "weighted",
                sum(v * k for v, k in series.values()) / n,
                "no 061b",
                mean(v for t, (v, k) in series.items() if t != "061b"),
                "negative",
                sum(v < 0 for v, k in series.values()),
                "of",
                len(series),
            )
        for k in (3, 4):
            diffs = defaultdict(list)
            for group in blocks(sample, lambda r: r["rec"]):
                a, b = [[r["first"] for r in group if r["n"] == n] for n in (k, k + 1)]
                if a and b:
                    diffs[group[0]["tag"]].append(mean(b) - mean(a))
            print(
                k + 1,
                "to",
                k + 2,
                "clicks",
                len(diffs),
                "dates",
                sum(map(len, diffs.values())),
                "segments",
                exp(mean(map(mean, diffs.values()))) if diffs else None,
            )


def refit(rows, ids, kind):
    def transform(y):
        return max(0.0, min(1.0, y)) if kind == "boundary" else max(0.0, y)

    errors = []
    for tag in TAGS:
        train = [r for r in rows if r["tag"] in audit.DEV and ids[r["tag"]] != ids[tag]]
        test = [r for r in rows if r["tag"] == tag]
        for r in train + test:
            r["x"] = r["fold"](tag)
        for offset, key in [(-1, "base"), (0, "full")]:
            model, _ = audit.fit(train, range(len(train[0]["x"]) + offset), transform=transform)
            for r in test:
                value = model(r)
                errors.append(abs(value - float(r["saved"][key])))
                r[key] = (value - r["y"]) ** 2
    assert max(errors) < 1e-8, max(errors)
    print(kind, len(rows), "max discrepancy", max(errors))
    for tags in (audit.DEV, LATER):
        subset = [r for r in rows if r["tag"] in tags]
        dates = blocks(subset, lambda r: r["tag"])
        print(
            "mean errors",
            *[mean(mean(r[key] for r in group) for group in dates) for key in ("base", "full")],
        )
        if kind == "tempo":
            for conflict in [False, True]:
                part = [r for r in subset if not conflict or r["conflict"]]
                print(
                    "conflict only",
                    conflict,
                    "correct",
                    sum(r["hit"] for r in part),
                    "of",
                    len(part),
                    "date mean",
                    mean(
                        mean(r["hit"] for r in group) for group in blocks(part, lambda r: r["tag"])
                    ),
                )


def check_tempo(records, ids, folder):
    saved = {int(r["A"]): r for r in load(folder / "tempo.csv")}
    rows = []
    for c in load(folder / "surprise-cases.csv"):
        seq = records[c["rec"]]
        times = {i: t for i, _, t, _ in seq}
        tag, ai = c["tag"], int(c["A"])
        a = times[ai]
        prev, b, z = [times.get(int(c[k] or 0), []) for k in ("B_before", "B_last", "B_next")]
        if not ok(b[:3]) or not ok(z[:3]) or b[2] >= a[0]:
            continue
        earlier = sorted(
            (t[0], i, t)
            for i, role, t, _ in seq
            if role == int(c["role"]) and len(t) > 2 and t[2] < a[0] and audit.valid(i, t, seq)
        )
        start, oldi, old = earlier[-1]
        if a[0] - start > 30 or (len(earlier) > 1 and earlier[-2][0] == start):
            continue
        if any(t and not clean(tag, t) for t in (a, old, prev, b, z)):
            continue
        r = saved[ai]
        assert oldi == int(r["A_old"])
        u, v, w, q = [t[2] - t[0] for t in (old, a, b, z)]
        assert [int(r[key]) for key in ("A0_us", "A_us", "B0_us", "B1_us")] == [
            int(x * 1000000) for x in (u, v, w, q)
        ]
        good = ok(prev[:3]) and prev[2] < a[0]
        trend = log(w / (prev[2] - prev[0])) if good else 0.0
        shape = log((b[2] - b[1]) / (b[1] - b[0]))
        roles = [role for _, role, t, _ in seq if a[0] - 10 <= t[0] < a[0]]
        x = [
            log(w),
            shape,
            abs(shape),
            trend,
            abs(trend),
            int(not good),
            log(a[0] - b[0]),
            roles.count(1),
            log(u / w),
            abs(log(u / w)),
            log(a[0] - start),
            len(roles) - roles.count(1),
            abs(log(v / w)),
        ]
        conflict = min(u, w) < v < max(u, w)
        hit = 0.5 if q == w or v == u else int((q - w) * (v - u) > 0)
        assert conflict == (int(r["match"]) * int(r["follow"]) < 0)
        assert hit == (1 + int(r["actual"]) * int(r["follow"])) / 2
        rows.append(
            dict(
                tag=tag,
                saved=r,
                hit=hit,
                conflict=conflict,
                y=abs(log(q / w)),
                fold=lambda tag, x=x: x,
            )
        )
    assert len(rows) == len(saved)
    refit(rows, ids, "tempo")


def check_boundary(records, ids, flags, folder):
    saved = {int(r["A"]): r for r in load(folder / "boundary.csv")}
    rows = []
    counts = defaultdict(Counter)
    for rec, seq in records.items():
        tag = rec[2:6]
        if tag not in TAGS:
            continue
        for i, role, t, _ in seq:
            if role <= 1 or len(t) < 4 or not ok(t[:4]) or not clean(tag, t):
                continue
            if not audit.valid(i, t, seq):
                continue
            if any(
                j != i
                and (
                    t[0] <= u[0] <= t[3]
                    or any(
                        t[3] - D(".002") <= x <= t[3] or (k == 1 and t[0] <= x <= t[3]) for x in u
                    )
                )
                for j, k, u, _ in seq
            ):
                continue
            g = gaps(t[:4])
            abc = [sum(x * 1000 >= edge for edge in (50, 80, 110, 150, 200, 270, 370)) for x in g]
            counts[tag].update(zip(abc, abc[1:]))
            before = [(u[0], j, k, u) for j, k, u, _ in seq if t[0] - 10 <= u[0] < t[0]]
            past = sorted(e for e in before if e[2] == 1)
            after = sorted((u[0], j, k, u) for j, k, u, _ in seq if u[0] > t[3])
            if not past or not after or not D(".1") < after[0][0] - t[3] <= 5:
                continue
            if (len(past) > 1 and past[-1][0] == past[-2][0]) or (
                len(after) > 1 and after[0][0] == after[1][0]
            ):
                continue
            if any(j in flags or not clean(tag, u) for _, j, _, u in (past[-1], after[0])):
                continue
            r = saved[i]
            assert (int(r["B_last"]), int(r["target"]), int(r["y"])) == (
                past[-1][1],
                after[0][1],
                int(after[0][2] == 1),
            )
            x = [
                log(t[3] - past[-1][0]),
                len(past),
                len(before) - len(past),
                *map(log, g),
                float(sum(g)),
            ]

            def encode(fold, x=x, abc=abc):
                c = tables[fold]
                p, q = [
                    (2 * c[a, b] + 1) / (8 + 2 * sum(c[a, j] for j in range(8)))
                    for a, b in zip(abc, abc[1:])
                ]
                return x + [-log2(p), -log2(q), int(q / p < 0.5)]

            rows.append(dict(tag=tag, saved=r, fold=encode, y=int(r["y"])))
    assert len(rows) == len(saved)
    tables = {
        tag: sum((counts[k] for k in audit.DEV if ids[k] != ids[tag]), Counter()) for tag in TAGS
    }
    for r in rows:
        assert r["fold"](r["tag"])[-1] == int(r["saved"]["cue"])
    refit(rows, ids, "boundary")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    records, ids = audit.source(folder / "inputs/retag.csv")
    flags = disputed(records)
    check_shapes(records, ids, flags, folder)
    check_tempo(records, ids, folder)
    check_boundary(records, ids, flags, folder)
