"""Reconstruct CSV clocks, score from the stream of interrupting clicks, check the two tags."""

import csv
import hashlib
import math
import runpy
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean, median

import xlrd

HERE = Path(__file__).parent
FIT = {"106a", "114b", "119a", "061b", "078a", "085a"}
TEST = {"091b", "097a", "100b", "115b", "133b", "134a"}


def require(ok):
    if not ok:
        raise ValueError("recount mismatch")


def inputs(root):
    groups = {k: defaultdict(list) for k in ["fit", "main", "retag", "may"]}
    full = {}
    for row in (HERE / "inputs.tsv").read_text().splitlines():
        h, name, _ = row.split("\t")
        p = Path(root) / name
        require(hashlib.sha256(p.read_bytes()).hexdigest() == h)
        if name.endswith(".xls"):
            tab = xlrd.open_workbook(str(p)).sheets()[0]
            for i in range(1, tab.nrows):
                v = tab.row_values(i)
                ts = tuple(sorted(round(D(str(t)) * 10**6) for t in v[4:] if t != ""))
                groups["may"][p.stem].append((i + 1, int(v[1]), ts))
        else:
            with p.open(encoding="utf-8-sig", newline="") as fp:
                for i, v in enumerate(csv.DictReader(fp), 2):
                    rec = v["REC"]
                    tag = rec[2:6]
                    if name == "retag.csv":
                        full[i] = v
                    if tag in FIT and name == "dialogues.csv":
                        key = "fit"
                    elif tag in TEST:
                        key = "retag" if name == "retag.csv" else "main"
                    else:
                        continue
                    gaps = [
                        round(D(v.get(f"ICI{k}") or "0") * 1000000)
                        for k in range(1, int(v["nClicks"]))
                    ]
                    end = next((k for k, g in enumerate(gaps) if g <= 0), len(gaps))
                    ts = tuple(
                        accumulate(gaps[:end], initial=round(D(v["TsTo"]) * 1000000))
                    )
                    groups[key][rec].append((i, int(v["Whale"]), ts))
    for recs in groups.values():
        for seq in recs.values():
            seq.sort(key=lambda a: (a[-1][0], a[0]))
    return groups, full


def intervals(t):
    return tuple(b - a for a, b in pairwise(t))


def start(seq):
    unique = Counter(row[-1][0] for row in seq)
    for n in range(1, len(seq)):
        a, b = seq[n - 1 : n + 1]
        x = a[2][0]
        y = b[2][0]
        if unique[x] + unique[y] == 2 and a[1] != b[1] and 20000 < y - x <= 1500000:
            yield n, a, b


def interruptions(seq):
    # Enumerate A arrivals rather than waiting inside each B gap.
    for n, left, right in start(seq):
        for a, b in [(left, right), (right, left)]:
            for j, t in enumerate(a[2][2:11], 3):
                if n + 1 < len(seq) and seq[n + 1][2][0] <= t:
                    break
                if any(
                    right[2][0] <= v <= t
                    for _, r, ts in seq[: n - 1]
                    if r in {a[1], b[1]}
                    for v in ts
                ):
                    break
                past = [u for u in b[2] if u <= t]
                k = len(past)
                if not 2 <= k <= 10 or past[-1] <= a[2][j - 2] or t - past[-1] > 400000:
                    continue
                if not set(past).isdisjoint(a[2][:j]):
                    continue
                if all(
                    20000 <= x <= 600000 for x in intervals(a[2][:j]) + intervals(past)
                ):
                    yield a[0], b[0], k, t


def estimate(pts, prefix, age):
    dist = []
    for g, val, i in pts:
        if age < val <= age + 600000:
            dist.append(
                (
                    math.dist([math.log(a) for a in prefix], [math.log(b) for b in g]),
                    i,
                    val,
                )
            )
    return median([d[-1] for d in sorted(dist)[:21]]) if dist else None


def scores(groups, name, banks):
    scored = {}
    decisions = set()
    uncovered = missing = 0
    for rec, seq in groups[name].items():
        marks = {i: ts for i, _, ts in seq}
        require(len(marks) == len(seq))
        for ai, bi, k, t in interruptions(seq):
            key = (rec, ai, bi, k, t)
            require(key not in decisions)
            decisions.add(key)
            a, b = marks[ai], marks[bi]
            ix = a.index(t)
            u = b[k - 1]
            ag = intervals(a[:ix])
            bg = intervals(b[:k])
            age = t - u
            ax = estimate(banks[len(ag)], ag, u - a[ix - 1])
            bx = estimate(banks[len(bg)], bg, age)
            if ax is None or bx is None or estimate(banks[len(bg)], bg, 0) is None:
                uncovered += 1
                continue
            if len(b) == k or b[k] > t + 600000:
                missing += 1
                continue
            shift = median((-5000, 5000, (t - a[ix - 1] - ax) * 0.25))
            updated = median((t, t + 600000, u + bx + shift))
            scored[key] = (
                abs(b[k] - u - bx) / 1000,
                abs(b[k] - updated) / 1000,
            )
    require(len(decisions) == len(scored) + uncovered + missing)
    return decisions, scored, uncovered, missing


def span(a, b, hide):
    v = [x - y for i, (x, y) in enumerate(zip(a, b, strict=True), 1) if i != hide]
    return max(v) - min(v)


def clock(full):
    def stamps(row):
        v = full[row]
        return tuple(
            accumulate(
                [D(v["ICI" + str(k)]) * 1000000 for k in range(1, 5)],
                initial=D(v["TsTo"]) * 1000000,
            )
        )

    target = {
        i: stamps(i)
        for i, r in full.items()
        if r["Tag"] == "sw090b" and int(r["nClicks"]) == 5
    }
    print(
        "other tag five-click candidates incl all roles, no adjacency or offset window",
        len(target),
    )
    for i, j, k in [(2203, 2490, 4), (2204, 2491, 2)]:
        a = stamps(i)
        b = target[j]
        ranking = sorted((span(a, v, k), r) for r, v in target.items())
        require(ranking[0][1] == j)
        scale = [y / x for x, y in zip(intervals(a), intervals(b), strict=True)]
        changes = [
            abs(D(full[i][f"IPI{l}"]) - D(full[j][f"IPI{l}"])) for l in range(1, 6)
        ]
        ratio = D(full[j][f"IPI{k}"]) / D(full[i][f"IPI{k}"])
        print(
            "source",
            i,
            "two best masked spans_us",
            [(round(z, 4), r) for z, r in ranking[:2]],
            "max_gap_error_us",
            round(max(abs(x - y) for x, y in zip(intervals(a), intervals(b))), 4),
        )
        print(
            "gap_scale",
            round(min(scale), 6),
            round(max(scale), 6),
            "ipi_scale",
            round(ratio, 6),
            "change_ms",
            changes[k - 1],
            "max_others",
            max(changes[: k - 1] + changes[k:]),
        )
    for i in [2203, 2490]:
        a, b = stamps(i), stamps(i + 1)
        equal = [
            (u, v)
            for u in range(1, 6)
            for v in range(1, 6)
            if D(full[i][f"IPI{u}"]) == D(full[i + 1][f"IPI{v}"])
        ]
        print(
            "pair",
            i,
            i + 1,
            "start_gap_us",
            b[0] - a[0],
            "signed_click_gap_us",
            b[1] - a[3],
            "matching_IPI_indices",
            equal,
        )


def matches(groups, full):
    for name, recs in groups.items():
        if name not in ("main", "fit", "retag"):
            continue
        near = []
        clean = []
        for seq in recs.values():
            taken = set()
            for _, (i, _, a), (j, _, b) in start(seq):
                if len(a) == len(b) and all(
                    abs(x - y) < 2000 for x, y in zip(intervals(a), intervals(b))
                ):
                    continue
                candidates = sorted(
                    (abs(v - u), x, y)
                    for x, u in enumerate(a, 1)
                    for y, v in enumerate(b, 1)
                    if abs(v - u) < 2000
                )
                near.extend((i, j, x, y, d) for d, x, y in candidates)
                if (
                    name != "retag"
                    or not candidates
                    or candidates[0][0] >= 100
                    or not taken.isdisjoint({i, j})
                ):
                    continue
                if not all(
                    4 <= len(t) == int(full[row]["nClicks"])
                    and min(intervals(t)) >= 20000
                    and max(intervals(t)) <= 600000
                    and all(D(full[row][f"IPI{w}"]) > 0 for w in range(1, len(t) + 1))
                    for row, t in [(i, a), (j, b)]
                ):
                    continue
                _, x, y = candidates[0]
                taken.update([i, j])
                clean.append(D(full[i][f"IPI{x}"]) == D(full[j][f"IPI{y}"]))
        print(name, "<2ms", len(near))
        if name == "retag":
            tiny = [
                D(full[i][f"IPI{x}"]) == D(full[j][f"IPI{y}"]) > 0
                for i, j, x, y, d in near
                if d < 100
            ]
            print(
                "exact_IPI_main",
                sum(tiny),
                len(tiny),
                "disjoint",
                sum(clean),
                len(clean),
            )


def main(root):
    groups, full = inputs(root)
    banks = defaultdict(list)
    for rows in groups["fit"].values():
        for i, _, ts in rows:
            g = intervals(ts)
            for n in range(1, min(10, len(g))):
                if min(g[:n]) < 20000 or max(g[:n]) > 600000:
                    break
                banks[n].append((g[:n], g[n], i))
    compare = runpy.run_path(str(HERE / "bend.py"))
    other = compare["panels"](root)
    lib = compare["library"](c for rec in other["fit"] for c in rec)
    for name in ["main", "retag", "may"]:
        ids, errors, abstain, miss = scores(groups, name, banks)
        pts, flow = compare["analyze"](other[name], lib)
        require(len(pts) == len(errors) == sum(g["scored"] for g in flow.values()))
        expected = {(p.rec, p.ai, p.bi, p.k, p.t): p.errors()[:2] for p in pts}
        require(
            expected == errors
            and abstain == sum(g["unsupported"] for g in flow.values())
            and miss == sum(g["unscored"] for g in flow.values())
        )
        got = set()
        tested = 0
        blocks = defaultdict(list)
        for rec in other[name]:
            for l, r, prior, nxt in compare["starts"](rec):
                for a, b in [(l, r), (r, l)]:
                    for k in range(2, min(len(b.ts), 10) + 1):
                        tested += 1
                        cue = compare["trigger"](a, b, k, prior, nxt)
                        if not cue:
                            continue
                        limit = cue.t

                        def crop(c, t=limit):
                            return compare["replace"](
                                c, ts=tuple(x for x in c.ts if x <= t)
                            )

                        require(
                            cue
                            == compare["trigger"](
                                crop(a),
                                crop(b),
                                k,
                                [crop(p) for p in prior],
                                nxt if nxt and nxt <= limit else None,
                            )
                        )
                        key = (a.rec, a.i, b.i, k, cue.t)
                        require(key not in got)
                        got.add(key)
        require(got == ids)
        for (rec, *_), err in errors.items():
            blocks["late" if rec[2:5] in ("133", "134") else rec[2:5]].append(
                err[0] - err[1]
            )
        print(
            name,
            "tested triggers unsupported unscored scored gain_ms",
            tested,
            len(ids),
            abstain,
            miss,
            len(errors),
            round(mean(map(mean, blocks.values())), 5),
        )
    matches(groups, full)
    clock(full)


if __name__ == "__main__":
    main(sys.argv[1])
