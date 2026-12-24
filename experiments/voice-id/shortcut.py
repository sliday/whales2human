"""Post-score measurement probes. Donor classes use the answer; not predictions."""

import runpy
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

m = runpy.run_path(str(Path(__file__).with_name("may.py")))
pt = m["v"]["pt"]


def binary(a, b, x):
    if a == b:
        return "="
    return "A" if x == a else "B"


def replace(a, b, truth, q, pool):
    tag, sheet, f, _ = q
    hits = [[], []]
    for t, i, g, x in pool:
        if t == tag and i != sheet:
            hits[g != f].append(pt(m["level"](a, b, x), truth))
    return tuple(map(mean, hits)) if all(hits) else None


def trials(root):
    rows = m["build"](root)
    record = {}
    for tag, numbers in m["VIEWS"].items():
        for i in numbers:
            ms, values = m["table"](root, f"{tag}_Coda_{i}")
            for r in ms:
                if r.i in values:
                    record[tag, i, r.i] = (r.role, *values[r.i][1:3])
    pool = {}
    for r in rows:
        key = (r.tag, r.sheet, r.ids[-1])
        f, amp, _ = record[key]
        if key in pool:
            raise ValueError("duplicate query")
        pool[key] = (r.tag, r.sheet, f, amp)
    for r in rows:
        vals = [record[r.tag, r.sheet, i] for i in r.ids]
        bits = [z[2] for z in vals]
        a, b, x = [z[1] for z in vals]
        bit = binary(*bits)
        q = pool[r.tag, r.sheet, r.ids[-1]]
        assert m["level"](a, b, x) == r.choices[1]
        donors = replace(a, b, r.truth, q, pool.values())
        yield r, q[2], bits[-1], bit, donors


def main(root):
    rows = list(trials(root))
    ok = True
    for name, free in [("full", False), ("disjoint recipients", True)]:
        print(name)
        for tag in m["VIEWS"]:
            block = [z for z in rows if z[0].tag == tag and (not free or z[0].free)]
            counts = Counter((f, x) for _, f, x, _, _ in block)
            print(
                tag,
                "Focal=0 low high; 1 low high:",
                *(counts[f, x] for f in ("0", "1") for x in (False, True)),
            )
            wins = sum(z[3] == z[0].truth for z in block)
            ties = sum(z[3] == "=" for z in block)
            subset = [z for z in block if z[4] is not None]
            n = len(block)
            print(
                "n bit wins losses ties accuracy level",
                n,
                wins,
                n - wins - ties,
                ties,
                f"{(wins + ties / 2) / n:.6f}",
                f"{mean(pt(z[0].choices[1], z[0].truth) for z in block):.6f}",
            )
            if not subset:
                print("donors unavailable")
                if not free and tag != "sw140a":
                    ok = False
                continue
            scores = [
                (pt(r.choices[1], r.truth), *d, mean(d)) for r, _, _, _, d in subset
            ]
            rates = list(map(mean, zip(*scores, strict=True)))
            print(
                "covered original same opposite balanced",
                len(subset),
                *(f"{x:.6f}" for x in rates),
            )
            if not free and tag != "sw140a":
                ok &= rates[1] >= rates[0] - 0.05 and rates[1] > rates[2]
    print("compatible with class shortcut by diagnostic:", ok)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
