"""Does a whale break a call off and start it again? See plan.md.

Usage: python3 -I experiments/slips/score.py S19A.csv --count | --real     (standard library)
--count shows the number of pairs without saying which call came first.
"""
import csv
import math
import random
import sys
from collections import defaultdict

random.seed(1)
LIMIT, WAIT = .10, 10.


MONTHS = {"מרץ": "03", "אפר": "04", "מאי": "05"}  # S19A spells some dates twice, 31-03-2015 and 31-מרץ-2015


def day_of(text):
    d, m, y = text.replace("/", "-").split("-")
    m = next((v for k, v in MONTHS.items() if m.startswith(k)), m)
    return f"{y}-{int(m):02d}-{int(d):02d}"


def calls(path):
    """Calls of each caller on one tag a day (the one with most calls), in time order."""
    out, size = defaultdict(list), defaultdict(int)
    with open(path, encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            if r["Tag"] == "sw133b":
                continue
            g = [float(r[f"ICI{k}"] or 0) for k in range(1, 41)]
            g = [x for x in g if x > 0]
            r["Date"] = day_of(r["Date"])
            size[r["Date"], r["Tag"]] += 1
            if len(g) >= 2:
                out[r["Date"], r["Tag"], r["Whale"]].append((float(r["TsTo"]), g, r["guy_coda_type"]))
    best = {}
    for (day, tag), n in size.items():
        if n > size.get((day, best.get(day)), 0):
            best[day] = tag
    return {(day, w): sorted(v) for (day, tag, w), v in out.items() if best[day] == tag}


def far(a, b):
    return sum(abs(math.log(x / y)) for x, y in zip(a, b)) / len(a)


def relation(short, full):
    """Is the short call the front of the full one, its back, or both? Same speed is required."""
    if len(short) >= len(full):
        return None
    front, back = far(short, full) < LIMIT, far(short, full[-len(short):]) < LIMIT
    return "front" if front and not back else "back" if back and not front else "both" if front else None


def pairs(data):
    """(day, relation, 1 if the short call came first, missing clicks, pause, types, kind)"""
    out = []
    for (day, _), v in data.items():
        alike = lambda c: sum(len(c) == len(g) and far(c, g) < LIMIT for _, g, _ in v)
        for (t, a, x), (u, b, y) in zip(v, v[1:]):
            pause = u - t - sum(a)
            if not 0 < pause < WAIT or len(a) == len(b):
                continue
            first = len(a) < len(b)
            short, full = (a, b) if first else (b, a)
            k = relation(short, full)
            if k:
                s, f = alike(short), alike(full)
                kind = "broken" if f >= 2 * s else "ornament" if s >= 2 * f else "unclear"
                out.append((day, k, int(first), len(full) - len(short), pause, (x, y) if first else (y, x), kind))
    return out


def test(rows):
    """Share with the short call first, two-sided p with the sign of whole tags flipped at random."""
    by = defaultdict(int)
    for r in rows:
        by[r[0]] += 2 * r[2] - 1
    v = list(by.values())
    s = abs(sum(v))
    n = 20000
    return sum(r[2] for r in rows), len(rows), (1 + sum(abs(sum(x * random.choice((-1, 1)) for x in v)) >= s for _ in range(n))) / (n + 1), len(v)


if __name__ == "__main__":
    data = calls(sys.argv[1])
    rows = pairs(data)
    print(f"days {len({d for d, _ in data})}, callers {len(data)}, calls {sum(map(len, data.values()))}, next calls within {WAIT:.0f} s: {sum(0 < u[0] - t[0] - sum(t[1]) < WAIT for v in data.values() for t, u in zip(v, v[1:]))}")
    for k in ("front", "back", "both"):
        for kind in ("broken", "ornament", "unclear"):
            q = [r for r in rows if r[1] == k and r[6] == kind]
            line = f"{k:5s} {kind:8s}: {len(q):3d} pairs on {len({r[0] for r in q}):2d} days, one click missing {sum(r[3] == 1 for r in q)}"
            if "--real" in sys.argv and q:
                a, n, p, _ = test(q)
                line += f" | short first {a} of {n} ({100 * a / n:.0f}%), p {p:.4f}"
            elif q:
                c = defaultdict(int)
                for r in q:
                    c[" in ".join(r[5])] += 1
                line += " | " + ", ".join(f"{x} {y}" for x, y in sorted(c.items(), key=lambda z: -z[1])[:6])
            print(line)
