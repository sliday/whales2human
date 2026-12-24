"""Does the repeated-wearer filter change the main minute comparisons?"""

import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reverse import view
from score import lm, match, result, rot, tally


def flagged(data):
    # Independent sort and scan. Only compare neighbours within 2 ms on gap one.
    groups = defaultdict(list)
    for i, r in enumerate(lm.read(data, "roles.csv")):
        n = int(r["nClicks"])
        if r["Whale"] != "1" or not 3 <= n <= 41:
            continue
        gaps = tuple(Decimal(r[f"ICI{j}"]) for j in range(1, n))
        if all(x.is_finite() and x > 0 for x in gaps):
            groups[r["Tag"][:-1], n].append((gaps, r["Tag"], i))
    bad = set()
    limit = Decimal(".002")
    for group in groups.values():
        group.sort()
        for j, (x, k, a) in enumerate(group):
            for y, m, b in group[j + 1 :]:
                if y[0] - x[0] >= limit:
                    break
                if k != m and all(abs(i - v) < limit for i, v in zip(x, y)):
                    bad.update((a, b))
    return bad


def detail(rows):
    rng = np.random.default_rng(2028)
    pairs = []
    shifts = []
    for a in lm.clocks:
        day = [r for r in rows if r["a"] == a]
        if not day:
            continue
        pairs.extend((a, x["t"], y["t"]) for x, y, _ in match(day))
        u = rot(day, "near", rng)
        if u is not None:
            shifts.append(u)
        print(a, tally(day, "near"))
    z = np.mean(shifts, axis=0)
    print("marked then unmarked, n/back/forward and depth errors")
    for m in (1, 0):
        print(view([r for r in rows if r["mark"] == m]))
    print("matches", len(pairs), "absolute tail", sum(abs(z[1:]) >= abs(z[0])), "/999")
    return set(pairs), z


def main(data, repo):
    marks, bad = lm.listing(data, "roles.csv")
    assert flagged(data) == bad
    print("flagged S19A rows across all tags", len(bad))
    base, lost = result(data, repo)
    clean, lost_clean = result(data, repo, clean=True)
    assert lost == lost_clean
    flags = {}
    for x, y in zip(base, clean, strict=True):
        key = (x["a"], x["t"])
        assert key == (y["a"], y["t"]) and x["out"] == y["out"]
        u = x["t"] + x["off"]
        g = lm.coda(marks[x["a"]], u - 30, u - 1, set())
        keep = [v for v in g if v[1] not in bad]
        assert x["mark"] == bool(g) and y["mark"] == bool(keep)
        flags[key] = (sum(v[1] in bad for v in g), x["mark"] != y["mark"], x["own"] != y["own"])
    for primary in (True, False):
        print(
            "primary" if primary else "auxiliary",
            "minutes, rows removed, affected minutes, lost any, lost own",
        )
        for rule in (None, "safe", "shallow", "near", "apart"):
            r, s = (
                [x for x in group if x["primary"] == primary and (not rule or x[rule])]
                for group in (base, clean)
            )
            q = [flags[x["a"], x["t"]] for x in r]
            print(
                rule or "all",
                len(r),
                sum(i for i, _, _ in q),
                sum(i > 0 for i, _, _ in q),
                sum(j for _, j, _ in q),
                sum(k for _, _, k in q),
            )
            if rule:
                print("  before", tally(r, rule), "after", tally(s, rule))
            if primary and rule == "near":
                print(
                    "any wearer label before and after",
                    tally(r, rule, "own"),
                    tally(s, rule, "own"),
                )
                old, p = detail(r)
                new, w = detail(s)
                print(
                    "pairs in only one set",
                    len(old ^ new),
                    "changed rotation contrasts",
                    np.count_nonzero(p[1:] != w[1:]),
                )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
