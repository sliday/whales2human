"""Second program for pooled-course-power-plan.md. Standard library only, shares no code with pooled_course_power.py.

    python3 -I experiments/pooled_course_power_check.py [--rho 1] [--drop 0] [--seed 7] [--draws 1000]

Normal equations instead of QR. The first block recomputes what the plan asked for. The finer steps of f and --drop,
which leaves out the station-days with most forecasts, were added after the score."""
import argparse
import csv
import math
import random
from collections import Counter
from pathlib import Path

FOLDER = Path(__file__).resolve().parent / "adeon"


def clip(x):
    return max(-2.5, min(2.5, x))


def dot(a, b):
    return math.fsum(map(float.__mul__, a, b))


def fit(columns, y):
    """Least squares by Gauss-Jordan on the normal equations."""
    n = len(columns)
    a = [[dot(p, q) for q in columns] + [dot(p, y)] for p in columns]
    for i in range(n):
        k = max(range(i, n), key=lambda r: abs(a[r][i]))
        a[i], a[k] = a[k], a[i]
        a[i] = [x / a[i][i] for x in a[i]]
        for r in range(n):
            if r != i:
                a[r] = [x - a[r][i] * z for x, z in zip(a[r], a[i])]
    return [r[n] for r in a]


def left(y, columns):
    out = list(y)
    for b, c in zip(fit(columns, y), columns):
        out = [o - b * x for o, x in zip(out, c)]
    return out


def spread(v):
    m = math.fsum(v) / len(v)
    return math.sqrt(math.fsum((x - m) ** 2 for x in v) / len(v))


def partial(y, m, columns):
    a, b = left(y, columns), left(m, columns)
    return dot(a, b) / (len(y) * spread(a) * spread(b))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--draws", type=int, default=1000)
    p.add_argument("--rho", type=float, default=1.0)
    p.add_argument("--drop", type=int, default=0)
    a = p.parse_args()
    rows = [r for n in ("season-forecasts.csv", "later-forecasts.csv") for r in csv.DictReader(open(FOLDER / n))]
    count = Counter(r["station_day"] for r in rows)
    heavy = [d for d, _ in count.most_common(a.drop)]
    rows = [r for r in rows if r["station_day"] not in heavy]
    if heavy:
        print("left out:", ", ".join(f"{d} ({count[d]})" for d in heavy))
    get = lambda k: [clip(float(r[k])) for r in rows]
    own, older, pooled, y = [get("own_last"), get("own_mean")], get("older"), get("pooled"), get("next")
    m = [clip(float(r["neighbours_x"]) * float(r["axis_x"]) + float(r["neighbours_y"]) * float(r["axis_y"])) for r in rows]
    day = [r["station_day"] for r in rows]
    real = [partial(y, m, own + x) for x in ([], [older], [pooled])]
    print(f"{len(rows)} forecasts, {len(set(day))} station-days, rows 1 to 3:", " ".join(f"{r:+.4f}" for r in real))

    base = [u - v for u, v in zip(y, left(y, own))]
    noise = left(y, own + [older, m, pooled])
    m1, m2 = left(m, own), left(m, own + [older])

    def strength(cue):
        lo, hi = 0.0, 10.0
        for _ in range(40):
            mid = (lo + hi) / 2
            r = partial([clip(b + mid * c + e) for b, c, e in zip(base, cue, noise)], m, own)
            lo, hi = (mid, hi) if r < real[0] else (lo, mid)
        return lo

    g, days, columns, rng = strength(pooled), sorted(set(day)), own + [pooled], random.Random(a.seed)
    target = left(m, columns)                                               # orthogonal to the columns, so it needs only y
    size = spread(target)
    for rho in [a.rho]:
        k = min(1.0, (1 - rho) * dot(m1, m1) / dot(m2, m2))
        cue = [u - k * v for u, v in zip(m, m2)]
        c = strength(cue)
        print(f"rho {rho}, strengths {g:.3f} and {c:.3f}")
        for f in (0.0, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 1.0):
            mean = [b + (1 - f) * g * q + f * c * t for b, q, t in zip(base, pooled, cue)]
            found = []
            for _ in range(a.draws):
                sign = {d: rng.choice((-1.0, 1.0)) for d in days}
                z = [clip(u + sign[d] * e) for u, d, e in zip(mean, day, noise)]
                found.append(dot(target, z) / (len(z) * size * spread(left(z, columns))))
            print(f"  f {f:.2f}  row 3 {math.fsum(found) / len(found):+.3f}  at or below the published value {sum(x <= real[2] for x in found) / len(found):6.1%}")


if __name__ == "__main__":
    main()
