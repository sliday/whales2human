"""Post-score challenge. Oracle calibration is a ceiling, not a forecast."""

import csv
import runpy
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import mean

v = runpy.run_path(str(Path(__file__).with_name("voice.py")))
bucket, fmt, pt = v["bucket"], v["fmt"], v["pt"]


def shift(q):
    knots = {t - x for _, x, t, _ in q}
    return max(
        sum((2 * (x - t) + b > 0 if up else 2 * (x - t) + b < 0) for _, x, t, up in q)
        for b in {0} | {2 * k + j for k in knots for j in (-1, 1)}
    )


def bound(q):
    # Requests use doubled input and midpoint (integer). Between cuts use half steps.
    adj = {
        i: [j for j, y, s, u in q if not u and x <= y and t >= s]
        for i, x, t, h in q
        if h
    }
    pairs = {}

    def extend(i, seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in pairs or extend(pairs[j], seen):
                pairs[j] = i
                return True
        return False

    for i in adj:
        extend(i, set())
    # Keep reachable high requests and unreachable low requests.
    high = set(adj) - set(pairs.values())
    low = set()
    while True:
        more = {j for i in high for j in adj[i]} - low
        if not more:
            break
        low.update(more)
        high.update(pairs[j] for j in more)
    assert len(set(pairs.values())) == len(pairs) and not (
        set(pairs) & set(pairs.values())
    )
    floor = min((2 * t - 1 for _, _, t, _ in q), default=0)
    step = {
        x: max([floor] + [2 * t + 1 for i, y, t, _ in q if i in high and y <= x])
        for _, x, _, _ in q
    }
    w = [step[x] for x in sorted(step)]
    assert w == sorted(w)
    wins = sum((step[x] > 2 * t if up else step[x] < 2 * t) for _, x, t, up in q)
    assert wins + len(pairs) == len(q)
    return wins, sorted((i, j) for j, i in pairs.items())


def requests(rs, key):
    out = []
    for r in rs:
        a, b, _, y = r.v
        if a == b:
            continue
        target = getattr(r, key)
        assert target in "AB"
        out.append((r.ids[2], 2 * y, a + b, (a > b) == (target == "A")))
    return out


def certify(rows, byid, title, key):
    print(
        "\n", title, key, "n raw shift monotone flatanchors | conflict X lines up:down"
    )
    totals = Counter()
    byday = []
    byx = {z.ids[2]: z for z in rows}
    directions = bucket(rows, lambda r: (byid[r.ids[2]].tag, byid[r.ids[3]].tag))
    for direction, block in sorted(directions.items()):
        q = requests(block, key)
        best, pairs = bound(q)
        raw = sum(r.swap == getattr(r, key) and r.swap != "=" for r in block)
        num = [len(block), raw, shift(q), best, len(block) - len(q)]
        assert raw <= num[2] <= best
        totals.update(dict(enumerate(num)))
        byday.append((block[0].group, num))
        print("/".join(direction), *num, "|", *(f"{a}:{b}" for a, b in pairs))
        for i, j in pairs:
            a, b = byx[i], byx[j]
            if set(a.ids).isdisjoint(b.ids):
                print(
                    "disjoint first",
                    *(f"{r.ids} {r.v} {getattr(r, key)}" for r in [a, b]),
                )
                break
    print("total", *(totals[i] for i in range(5)))
    if byday:
        agg = []
        for _, g in sorted(bucket(byday, lambda z: z[0]).items()):
            n, *counts = map(sum, zip(*(x[1] for x in g)))
            agg.append([c / n for c in counts[:3]])
        print("equal raw shift monotone", fmt(map(mean, zip(*agg))))


def combine(p, s, t):
    return (p if s != "-" else t, s if s == t else "-")


def fusion(name, rows, swap=False):
    print(
        "\n",
        name,
        "known outsider | pulse timing override | pulse right/wrong/false | with agreement right/wrong/false",
    )

    def stats(block):
        issued = Counter()
        points = []
        for z in block:
            p, s = (z.swap, z.remote) if swap else (z.local, z.safe)
            h, r = combine(p, s, z.timing)
            for i, dec in enumerate((s, r)):
                if dec != "-":
                    issued[
                        i,
                        "O"
                        if z.truth == "O"
                        else ("right" if dec == z.truth else "wrong"),
                    ] += 1
            if z.truth != "O":
                points.append([pt(t, z.truth) for t in (p, z.timing, h)])
        raw = [issued[i, k] for i in range(2) for k in ("right", "wrong", "O")]
        av = list(map(mean, zip(*points)))
        return len(points), av, raw

    gr = {}
    for g, b in sorted(bucket(rows, lambda r: r.group).items()):
        n, av, raw = stats(b)
        if n:
            gr[g] = av
        print(g, n, len(b) - n, fmt(av), *raw)
    n, av, raw = stats(rows)
    print("ALL", n, len(rows) - n, fmt(av), *raw)
    for omit in [None] + list(gr):
        keep = [p for g, p in gr.items() if g != omit]
        if keep:
            print("equal omit", omit, fmt(map(mean, zip(*keep))))
    for z in rows:
        if z.truth == "O" and (z.remote if swap else z.safe) == z.timing:
            print("outsider accepted by both", *z.ids[:3], z.timing)


def extra(root, marks, p, rows):
    with (root / "retag.csv").open(encoding="utf-8-sig", newline="") as fp:
        ret = list(csv.DictReader(fp))
    rec = {(r["REC"], Decimal(r["TsTo"])) for r in ret}
    tags = bucket(ret, lambda r: (r["Tag"], Decimal(r["TsTo"])))
    count = Counter((m.tag, m.t) for m in marks)
    extended = p.copy()
    for m in marks:
        t = Decimal(m.t) / v["T"]
        z = tags.get((m.tag, t), [])
        if (m.rec, t) in rec or count[m.tag, m.t] != 1 or len(z) != 1 or len(m.g) < 2:
            continue
        u = z[0]
        if len(m.g) + 1 != int(u["nClicks"]):
            continue
        if any(
            not u[f"ICI{k}"] or abs(v["ticks"](u[f"ICI{k}"]) - g) > 1000
            for k, g in enumerate(m.g, 1)
        ):
            continue
        pulse = v["pulse"](u)
        if pulse is not None:
            extended[m.i] = pulse
    previously = {i for z in rows for i in z.ids[:3]}
    more = []
    for a, b, x, free in v["opps"](marks):
        keys = [a.i, b.i, x.i]
        if all(i in extended for i in keys) and not all(i in p for i in keys):
            more.append(
                v["call"](
                    a,
                    b,
                    x,
                    None,
                    [extended[i] for i in keys] + [None],
                    ["disjoint"] if free else [],
                )
            )
    print(
        "extra views",
        len(extended) - len(p),
        "extra triples",
        len(more),
        "share any old A/B with old marks",
        sum(bool(previously.intersection(z.ids[:2])) for z in more),
        "same A,B as an old scored triple",
        sum(z.ids[:2] in {r.ids[:2] for r in rows} for z in more),
    )
    return more


def halves(known, marks, vals):
    print("\nknown n, flips, raw / double / 3ms strict wins")
    for k, rs in sorted(
        bucket(known, lambda z: (z.group, min(z.v[2:]) < 2000000)).items()
    ):
        hits = Counter()
        for r in rs:
            a, b, _, y = r.v
            for i, u in enumerate(
                (y, 2 * y if y < 2000000 else y, 3000000 if y < 2000000 else y)
            ):
                hits[i] += v["guess"](a, b, u)[0] == r.truth
        print(
            *k,
            len(rs),
            sum("=" not in (r.local, r.swap) and r.local != r.swap for r in rs),
            *(hits[i] for i in range(3)),
        )
    links = v["match"](marks)[0]
    byid = {m.i: m for m in marks}
    pairs = []
    for i, j in sorted(links.items()):
        if i < j and i in vals and j in vals:
            a, b = sorted((vals[i], vals[j]))
            pairs.append((byid[i].group, a, b))
    print(
        "all links with medians, straddles, double within .10, constant within .10, both below 2"
    )
    for g, block in sorted(bucket(pairs, lambda z: z[0]).items()):
        st = [(a, b) for _, a, b in block if a < 2000000 <= b]
        print(
            g,
            len(block),
            len(st),
            sum(abs(2 * a - b) <= 100000 for a, b in st),
            sum(abs(3000000 - b) <= 100000 for _, b in st),
            sum(b < 2000000 for _, a, b in block),
        )


def main(root):
    rows = v["build"](root)
    marks, vals, _, _ = v["load"](root)
    byid = {m.i: m for m in marks}
    both = [z for z in rows if z.swap is not None]
    known = [z for z in both if z.truth != "O"]
    for title, rs in [
        ("known", known),
        ("local-correct", [r for r in known if r.local == r.truth]),
        ("strict-clean", [r for r in known if {"strict", "clean4"} <= r.flags]),
    ]:
        for key in ("local", "truth"):
            certify(rs, byid, title, key)
    halves(known, marks, vals)
    fusion("paired original", both)
    fusion("paired swap", both, True)
    fusion("local", rows)
    added = extra(root, marks, vals, rows)
    fusion("extra", added)
    fusion("extra disjoint", [r for r in added if "disjoint" in r.flags])
    fusion("combined", rows + added)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
