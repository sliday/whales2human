"""Offline four-link audit; independent of forecast eligibility."""

import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, pairwise
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rounds as r


def similar(x, y):
    if not all(r.good(m.t[:3]) for m in (x, y)):
        return False
    return all(
        abs((a - b) - (c - d)) < 2000
        for (a, b), (c, d) in zip(pairwise(x.t[:3]), pairwise(y.t[:3]))
    )


def mode(offsets):
    top = Counter(round(Fraction(v, r.US)) for v in offsets).most_common(2)
    if not top or top[0][1] < 5 or (len(top) == 2 and top[1][1] == top[0][1]):
        return None
    return top[0][0]


def links(edges, second):
    kept = [(x, y) for x, y, d in edges if abs(d - second * r.US) <= 1500000]
    left = Counter(x for x, y in kept)
    right = Counter(y for x, y in kept)
    return {x: y for x, y in kept if left[x] == right[y] == 1}


def ordered(w, v):
    return (
        len({m.rec for m in v}) == 1
        and all(x.start < y.start for x, y in pairwise(v))
        and all(
            (w[i].role == w[j].role) == (v[i].role == v[j].role)
            for i, j in combinations(range(4), 2)
        )
    )


def strict(w, v):
    if any(similar(seq[j], seq[j + 1]) for seq in (w, v) for j in (0, 2)):
        return False
    offsets = [b.start - a.start for a, b in zip(w, v, strict=True)]
    return all(abs(offsets[j + 1] - offsets[j]) > 2000 for j in (0, 2)) and all(
        abs(b.duration - a.duration) <= 2000 for a, b in zip(w, v, strict=True)
    )


def saving(w):
    p, q, a, b = w
    if p.role != a.role:
        p, q = q, p

    def change(i):
        return (b.t[i] - a.t[i]) - (q.t[i] - p.t[i])

    return abs(change(0)) - abs(change(-1))


def sign(d):
    return (d > 0) - (d < 0)


def compare(rows, alt):
    cases, _ = r.issue(rows)
    full = [c for c in cases if all(x.usable for x in c.w)]
    print(
        "B scored",
        sum(c.b.usable for c in cases),
        "both",
        len(r.paired(cases)),
        "full",
        len(full),
        "previous extended",
        sum(any(x.t[-1] > c.b.start for x in c.w[:2]) for c in full),
    )
    maps = {d: {} for d in (0, -10, 10)}
    for tag, others in sorted(r.bins(alt, lambda x: x.tag).items()):
        group = [x for x in rows if x.tag[:3] == tag[:3]]
        edges = [
            (a, b, b.start - a.start) for a in group for b in others if similar(a, b)
        ]
        peak = mode(d for _, _, d in edges)
        print("tag", tag, "votes", len(edges), "mode_s", peak, end="")
        if peak is not None:
            for delta, lookup in maps.items():
                lookup[tag] = links(edges, peak + delta)
                print(" delta", delta, "links", len(lookup[tag]), end="")
        print()
    for delta, lookup in maps.items():
        paired = []
        linked = 0
        ordered_count = 0
        for case in full:
            w = case.w
            found = False
            for tag, mapping in sorted(lookup.items()):
                if not all(m in mapping for m in w):
                    continue
                found = True
                v = [mapping[m] for m in w]
                if not ordered(w, v):
                    continue
                ordered_count += 1
                if all(m.usable for m in v):
                    paired.append((w, v))
                break
            linked += found
        print(
            "delta_s",
            delta,
            "four",
            linked,
            "ordered",
            ordered_count,
            "usable",
            len(paired),
        )
        for label, subset in [
            ("full", paired),
            ("strict", [(w, v) for w, v in paired if strict(w, v)]),
        ]:
            table = Counter((sign(saving(w)), sign(saving(v))) for w, v in subset)
            days = Counter(w[0].tag for w, v in subset)
            print(
                label,
                len(subset),
                "agree",
                sum(n for (a, b), n in table.items() if a == b),
                "dates",
                sorted(days.items()),
                "signs",
                sorted(table.items()),
            )


if __name__ == "__main__":
    panels, alt = r.load(sys.argv[1])
    compare(panels["S01"], alt)
