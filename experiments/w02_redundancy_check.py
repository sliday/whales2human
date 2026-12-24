"""Independent check for T-224 (w02_redundancy.py). Second implementation.

Does NOT import w02_redundancy.py or dive.py. Re-reads dive-events.csv and re-derives
the sound/movement counts, the within-tag hypergeometric expectation (own
convolution), the joint table, the agreement counts and the exact binomial
McNemar p, then asserts the decisive values. Same analyst, same data: a calculation
check, not replication.

Usage:
    python3 -I experiments/w02_redundancy_check.py
"""
import csv
from collections import defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load():
    with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("fast", "descending", "away"):
            r[k] = int(r[k])
    return rows


def expectation(rows):
    # Independent convolution: enumerate per-tag overlap counts via generating poly.
    poly = {0: 1}
    groups = defaultdict(list)
    for r in rows:
        groups[r["tag"]].append(r)
    for g in groups.values():
        n = len(g)
        f = sum(r["fast"] for r in g)
        a = sum(r["away"] for r in g)
        tag = {}
        for both in range(max(0, a + f - n), min(f, a) + 1):
            score = n - f - a + 2 * both
            tag[score] = comb(a, both) * comb(n - a, f - both)
        nxt = defaultdict(int)
        for s1, w1 in poly.items():
            for s2, w2 in tag.items():
                nxt[s1 + s2] += w1 * w2
        poly = dict(nxt)
    tot = sum(poly.values())
    exp = sum(s * w for s, w in poly.items()) / tot
    return exp


def binom_p(b, c):
    n = b + c
    if n == 0:
        return 1.0
    pmf = [comb(n, k) / 2 ** n for k in range(n + 1)]
    return min(1.0, sum(p for p in pmf if p <= pmf[b] + 1e-12))


def main():
    rows = load()
    fails = []

    def check(label, got, want):
        ok = got == want if isinstance(want, int) else abs(got - want) < 1e-2
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}: got {got}, want {want}")
        if not ok:
            fails.append(label)

    sound = sum(r["fast"] == r["away"] for r in rows)
    movement = sum(r["descending"] == r["away"] for r in rows)
    print("Launch counts:")
    check("n", len(rows), 45)
    check("sound", sound, 42)
    check("movement", movement, 43)
    check("within-tag expectation", expectation(rows), 26.24)

    print("Joint table (fast,desc,n,away):")
    expect = {(0, 0): (23, 0), (0, 1): (2, 2), (1, 0): (3, 2), (1, 1): (17, 17)}
    for (f, d), (en, ea) in expect.items():
        sub = [r for r in rows if r["fast"] == f and r["descending"] == d]
        check(f"({f},{d}) n", len(sub), en)
        check(f"({f},{d}) away", sum(r["away"] for r in sub), ea)

    both = sum(r["fast"] == r["away"] and r["descending"] == r["away"] for r in rows)
    fo = sum(r["fast"] == r["away"] and r["descending"] != r["away"] for r in rows)
    do = sum(r["descending"] == r["away"] and r["fast"] != r["away"] for r in rows)
    ne = sum(r["fast"] != r["away"] and r["descending"] != r["away"] for r in rows)
    ag = sum(r["fast"] == r["descending"] for r in rows)
    print("Agreement:")
    check("both correct", both, 40)
    check("fast-only", fo, 2)
    check("descending-only", do, 3)
    check("neither", ne, 0)
    check("agreement", ag, 40)
    check("McNemar p", binom_p(fo, do), 1.0)

    if fails:
        print(f"\nFAIL: {len(fails)} checks disagreed: {fails}")
        raise SystemExit(1)
    print("\nOK: independent recount agrees on every decisive count.")


if __name__ == "__main__":
    main()
