"""The next test, fixed before any new data: does the coda 1+1+3 last longer while a whale rises than while it sinks,
and while it hangs still below the surface than while it lies at it? See plan-new-tags.md.

  new_tags.py CODAS.csv DEPTH.csv     prints totals by day and a verdict, no times, no depths, no names
  new_tags.py --selftest
  new_tags.py --ours INPUTS           the same rule on the data the prediction came from. Not a test
CODAS.csv: day, tag, start_s, duration_s, kind. One row per coda on the record of a tag, whoever made it. day is any label, tags worn at the same time share it.
DEPTH.csv: tag, second, depth_m, about one row a second. Both clocks count seconds from the same start.
"""
import csv, sys
from collections import defaultdict
from itertools import product
from pathlib import Path
import numpy as np

KIND, SPEED, HALF, SHALLOW, LEAST, DAYS, FOUND = "1+1+3", 0.4, 15, 10.0, 5, 5, np.log(1.33)


MOVING = lambda z, v: None if z < SHALLOW or abs(v) <= SPEED else int(v < 0)                            # 0 sinking, 1 rising
STILL = lambda z, v: None if abs(v) >= 0.2 else 0 if z < 4 else 1 if 8 <= z <= 25 else None                 # 0 at the surface, 1 hanging below it


def days(codas, depth, side=MOVING):
    """{day: (ln duration rising minus sinking, codas sinking, codas rising)}. codas: (day, tag, start, duration), depth: {tag: (seconds, metres)}"""
    by = defaultdict(lambda: defaultdict(lambda: ([], [])))
    for day, tag, s, d in codas:
        t, z = depth[tag]
        if s - HALF < t[0] or s + HALF > t[-1] or d <= 0:
            continue
        a, now, b = np.interp((s - HALF, s, s + HALF), t, z)
        v = (b - a) / (2 * HALF)
        if side(now, v) is not None:
            by[day][tag][side(now, v)].append((int(s // 300), np.log(d)))
    out = {}
    for day, tags in by.items():
        sink, rise = max(tags.values(), key=lambda q: (min(len(q[0]), len(q[1])), len(q[0]) + len(q[1])))   # one tag a day
        if min(len(sink), len(rise)) >= LEAST:
            mean = lambda q: np.mean([np.mean([x for p, x in q if p == k]) for k in {p for p, _ in q}])      # five-minute pieces count alike
            out[day] = (mean(rise) - mean(sink), len(sink), len(rise))
    return out


def verdict(x):
    """Whole days change sign together. HOLDS: one-sided p <= .05. FAILS: not positive, or surely less than half of what we found."""
    x = np.asarray(x, float)
    if len(x) < DAYS:
        return "TOO FEW DAYS", np.nan
    flips = np.array(list(product((1, -1), repeat=len(x)))) if len(x) <= 14 else np.random.default_rng(1).choice((1, -1), (20000, len(x)))
    p = np.mean((flips * np.abs(x)).mean(1) >= x.mean() - 1e-12)
    top = x.mean() + 1.645 * x.std(ddof=1) / len(x) ** 0.5
    return ("HOLDS" if p <= 0.05 else "FAILS" if x.mean() <= 0 or top < FOUND / 2 else "UNDECIDED"), p


def show(found, words=("sinking", "rising")):
    print(f"{words[1]} against {words[0]}")
    for i, (d, a, b) in enumerate(found.values(), 1):
        print(f"day {i}: {np.exp(d) - 1:+.0%} ({a} codas {words[0]}, {b} {words[1]})")
    word, p = verdict([v[0] for v in found.values()])
    if found:
        print(f"mean over {len(found)} days {np.exp(np.mean([v[0] for v in found.values()])) - 1:+.0%}, longer on {sum(v[0] > 0 for v in found.values())}, p = {p:.3f}")
    print("VERDICT:", word)


def selftest():
    rng = np.random.default_rng(2)
    t = np.arange(3000.0)
    z = np.interp(t, (0, 200, 700, 1500, 2200, 3000), (5, 5, 600, 600, 5, 5))
    for effect, right in ((0.28, ("HOLDS",)), (0.0, ("FAILS", "UNDECIDED"))):
        said = []
        for _ in range(200):
            c = [(k, k, s, np.exp(0.12 * rng.normal() + 0.1 * u + effect * (s > 1000))) for k in range(8) for u in [rng.normal()] for s in np.r_[rng.uniform(250, 650, 8), rng.uniform(1550, 2100, 8)]]
            said.append(verdict([v[0] for v in days(c, {k: (t, z) for k in range(8)}).values()])[0])
        share = np.mean([w in right for w in said])
        print(f"planted {np.exp(effect) - 1:+.0%}: right word in {share:.0%}")
        assert share > 0.9
    rng = np.random.default_rng(3)
    for n in (5, 6, 8, 10):                                             # spread between days as in our own data, and half of our effect
        print(f"{n} days:", ", ".join(f"{name} {np.mean([verdict(rng.normal(m, 0.2, n))[0] == 'HOLDS' for _ in range(400)]):.0%}" for name, m in (("our effect", FOUND), ("half of it", FOUND / 2), ("none", 0))), "read HOLDS")
    print("selftest passed")


def ours(folder):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from score import HELD, OPEN, read
    from scipy.io import loadmat
    codas, _, on = read(folder)
    name, C, D = {**OPEN, **HELD}, [], {}
    for tag in codas:
        if tag != "sw133b":
            m = loadmat(next((Path(folder) / "S06").glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["p", "fs"])
            p, fs = m["p"].ravel(), float(m["fs"].ravel()[0])
            s = np.arange(int(len(p) / fs))
            D[tag] = s[on[tag][0]:on[tag][1]], p[(s * fs).astype(int)][on[tag][0]:on[tag][1]]
            C += [(name[tag[2:5]], tag, c[0], c[1]) for c in codas[tag] if c[3] == KIND]
    show(days(C, D))
    show(days(C, D, STILL), ("at the surface", "hanging"))


def main():
    if sys.argv[1] == "--selftest":
        return selftest()
    if sys.argv[1] == "--ours":
        return ours(sys.argv[2])
    codas = [(r["day"], r["tag"], float(r["start_s"]), float(r["duration_s"])) for r in csv.DictReader(open(sys.argv[1])) if r["kind"] == KIND]
    depth = defaultdict(list)
    for r in csv.DictReader(open(sys.argv[2])):
        depth[r["tag"]].append((float(r["second"]), float(r["depth_m"])))
    codas, depth = [c for c in codas if c[1] in depth], {k: tuple(np.array(sorted(v)).T) for k, v in depth.items()}
    show(days(codas, depth))
    show(days(codas, depth, STILL), ("at the surface", "hanging"))


if __name__ == "__main__":
    main()
