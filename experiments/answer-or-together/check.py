"""Second, independent implementation of plan.md (written from the plan alone).

Usage: python3 -I experiments/answer-or-together/check.py DIR
DIR holds S19A/ and S01/. Standard library only. Covers the data selection, the observed score
(expected count from a brute-force grid of shifts), and both planted worlds at L = 0.15 s.
"""
import csv, math, multiprocessing, random, sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict, namedtuple
from pathlib import Path

L = 0.15
WINDOWS = ("near", "before", "after")
EDGES = ((-L, L), (-1.0, -L), (L, 1.0))
ANSWER_WORLDS, TOGETHER_WORLDS, TUNE_WORLDS = 1000, 500, 200
Coda = namedtuple("Coda", "start end role voice ici")          # role "w" (wearer) or "o" (other)
Cluster = namedtuple("Cluster", "tag date t0 span codas")


# ---------- 1. data ----------
def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def intervals(row):
    """The first nClicks - 1 non-zero intervals. A zero is an empty slot and adds no time."""
    known = [float(row[f"ICI{i}"] or 0) for i in range(1, 41)]
    return [x for x in known if x > 0][: int(float(row["nClicks"])) - 1]


def clicks(c):
    out = [c.start]
    for x in c.ici:
        out.append(out[-1] + x)
    return out


def screen(codas):
    """Drop other-voice codas that look like a wearer coda listed twice."""
    wearer = [c for c in codas if c.role == "w"]
    wclicks = sorted(t for c in wearer for t in clicks(c))
    kept, dropped = list(wearer), Counter()
    for c in codas:
        if c.role == "w":
            continue
        shared = any(bisect_right(wclicks, t + 0.001) > bisect_left(wclicks, t - 0.001) for t in clicks(c))
        copy = any(abs(c.start - w.start) <= 2 and len(c.ici) == len(w.ici)
                   and all(abs(a - b) <= 0.01 for a, b in zip(c.ici, w.ici)) for w in wearer)
        if shared or copy:
            dropped["shared click" if shared else "same rhythm"] += 1
        else:
            kept.append(c)
    return sorted(kept), dropped


def load(folder):
    s01 = {r["codaNUM2018"]: r["Date"].replace("/", "-") for r in read(folder / "S01/DominicaCodas.csv")}
    codas, dates = defaultdict(list), defaultdict(Counter)
    for r in read(folder / "S19A/dswp-2014-2016-retagged-maor-2025.csv"):
        if r["codaNUM2018"] in s01:
            dates[r["Tag"]][s01[r["codaNUM2018"]]] += 1
        if r["Focal"]:
            ici, start = intervals(r), float(r["TsTo"])
            role = "w" if float(r["Focal"]) == 1 else "o"
            codas[r["Tag"]].append(Coda(start, start + sum(ici), role, role + r["Whale"], ici))
    best = {}
    for tag in sorted(codas):
        d, m, y = dates[tag].most_common(1)[0][0].split("-")
        date, n = f"{y}-{m}-{d}", sum(c.role == "w" for c in codas[tag])
        if n > best.get(date, ("", 0))[1]:
            best[date] = (tag, n)
    clusters = []
    for date, (tag, _) in sorted(best.items()):
        kept, dropped = screen(codas[tag])
        groups, latest = [], -math.inf
        for c in kept:
            if c.start > latest + 30:
                groups.append([])
            groups[-1].append(c)
            latest = max(latest, c.end)
        good = []
        for g in groups:
            roles, span = Counter(c.role for c in g), max(c.end for c in g) - g[0].start
            if min(roles["w"], roles["o"]) >= 2 and span >= 25:
                good.append(Cluster(tag, date, g[0].start, span, g))
        n = Counter(c.role for k in good for c in k.codas)
        print(f"{date}  {tag}  clusters {len(good):3d}  wearer {n['w']:4d}  others {n['o']:4d}"
              f"  screened out {dict(dropped)}")
        clusters += good
    return clusters


# ---------- 2. score ----------
def observed(ws, os):
    n = [0, 0, 0]
    for o in os:
        for w in ws[bisect_left(ws, o - 1.01): bisect_right(ws, o + 1.01)]:
            d = round(o - w, 6)
            if abs(d) < L:
                n[0] += 1
            elif -1 < d < 0:
                n[1] += 1
            elif 0 < d < 1:
                n[2] += 1
    return n


def expected_grid(ws, os, t0, span, step=0.005):
    """Literal version: shift, wrap, count again, average over a grid of shifts."""
    half = [2 + (i + 0.5) * step for i in range(round(8 / step))]
    n = [0, 0, 0]
    for u in half + [-x for x in half]:
        for o in os:
            p = t0 + (o - t0 + u) % span
            for i, (a, b) in enumerate(EDGES):                 # a < p - w < b
                n[i] += bisect_left(ws, p - a) - bisect_right(ws, p - b)
    return [x / (2 * len(half)) for x in n]


def expected_fast(ws, os, t0, span):
    """Closed form for the planted worlds; compared with the grid in the output."""
    def cdf(u):                                                # share of shifts below u
        return (min(max(u + 10, 0), 8) + min(max(u - 2, 0), 8)) / 16
    n = [0.0, 0.0, 0.0]
    for o in os:
        for turn in (-span, 0.0, span):
            q = o - turn                                       # shifted start is q + u, if inside the span
            lo, hi = t0 - q, t0 + span - q
            for w in ws[bisect_left(ws, q - 11): bisect_right(ws, q + 11)]:
                for i, (a, b) in enumerate(EDGES):
                    a1, b1 = max(a + w - q, lo), min(b + w - q, hi)
                    if b1 > a1:
                        n[i] += cdf(b1) - cdf(a1)
    return n


def starts(codas):
    return [sorted(c.start for c in codas if c.role == r) for r in "wo"]


def total(parts):
    return [sum(p[i] for p in parts) for i in range(3)]


# ---------- 3. planted worlds ----------
def pools(clusters):
    gaps, lengths = defaultdict(list), defaultdict(list)
    for k in clusters:
        last = {}
        for c in k.codas:
            lengths[k.tag, c.role].append(c.end - c.start)
            if c.voice in last and c.start - last[c.voice] <= 60:
                gaps[k.tag, c.role].append(c.start - last[c.voice])
            last[c.voice] = c.start
    return gaps, lengths


def plant(k, gaps, lengths, g, p, together, rng):
    """One planted cluster; returns wearer starts and other starts."""
    seen = defaultdict(list)
    for c in k.codas:
        seen[c.voice].append(c.start)
    voices = []                                                # [next start, end of coda, begin, stop, role]
    for v, ts in sorted(seen.items()):
        a, b = sorted(min(max(t + rng.uniform(-5, 5), k.t0), k.t0 + k.span) for t in (ts[0], ts[-1]))
        voices.append([a, -math.inf, a, b, v[0]])
    out = {"w": [], "o": []}
    while True:
        me = min(voices)
        t, role = me[0], me[4]
        if t == math.inf:
            return out["w"], out["o"]
        out[role].append(t)
        length, gap = rng.choice(lengths[k.tag, role]), rng.choice(gaps[k.tag, role])
        me[1] = t + length
        me[0] = t + max(g * gap, length + 0.05)
        if me[0] > me[3]:
            me[0] = math.inf
        for v in voices:
            if v is me or not v[2] <= t <= v[3] or rng.random() >= p[v[4]]:
                continue
            while True:
                delay = abs(rng.gauss(0, 0.4)) if together else L + rng.expovariate(1 / 0.3)
                if delay < 1:
                    break
            if v[1] <= t + delay < v[0] and t + delay <= v[3]: # not in a coda, own start not earlier
                v[0] = t + delay


def world(job):
    """[number of codas, R near, R before, R after] of one planted world."""
    which, together, (g, pw, po), seed = job
    clusters, gaps, lengths = DATA[which]
    rng, n, obs, exp = random.Random(seed), 0, [], []
    for k in clusters:
        ws, os = plant(k, gaps, lengths, g, {"w": pw, "o": po}, together, rng)
        n += len(ws) + len(os)
        obs.append(observed(ws, os))
        exp.append(expected_fast(ws, os, k.t0, k.span))
    return [n] + [a / b for a, b in zip(total(obs), total(exp))]


def run(pool, which, together, theta, n, name):
    return pool.map(world, [(which, together, theta, f"{which}/{together}/{name}/{i}") for i in range(n)], 5)


def mean(xs):
    return sum(xs) / len(xs)


def solve(a, b):
    """Solve a 3 x 3 linear system by Cramer's rule."""
    def det(m):
        return sum(m[0][i] * (m[1][(i + 1) % 3] * m[2][(i + 2) % 3] - m[1][(i + 2) % 3] * m[2][(i + 1) % 3])
                   for i in range(3))
    d = det(a)
    return [det([[b[r] if c == j else a[r][c] for c in range(3)] for r in range(3)]) / d for j in range(3)]


def tune(pool, which, together, target):
    """Newton steps on (g, p_w, p_o) with the same random seeds at every step."""
    def miss(theta, name="tune", n=TUNE_WORLDS):
        rows = run(pool, which, together, theta, n, name)
        return [mean([r[i] for r in rows]) / t - 1 for i, t in zip((0, 2, 3), target)]
    theta, best = [1.0, 0.2, 0.2], None
    for _ in range(12):
        m = miss(theta)
        if best is None or max(map(abs, m)) < best[0]:
            best = (max(map(abs, m)), theta)
        if best[0] < 0.004:
            break
        slopes = []
        for j in range(3):
            up = list(theta)
            up[j] += 0.05
            slopes.append([(x - y) / 0.05 for x, y in zip(miss(up), m)])
        step = solve([[slopes[j][i] for j in range(3)] for i in range(3)], m)
        theta = [min(max(x - min(max(s, -0.2), 0.2), lo), hi)
                 for x, s, lo, hi in zip(theta, step, (0.3, 0, 0), (5, 1, 1))]
    return best[1], miss(best[1], "fresh")


def quantile(xs, q):
    xs = sorted(xs)
    i = q * (len(xs) - 1)
    lo = int(i)
    return xs[lo] + (i - lo) * (xs[min(lo + 1, len(xs) - 1)] - xs[lo])


def main():
    clusters = load(Path(sys.argv[1]).expanduser())
    fork = multiprocessing.get_context("fork")
    for which, ks in (("all dates", clusters), ("without sw061b", [k for k in clusters if k.tag != "sw061b"])):
        DATA[which] = (ks, *pools(ks))
    with fork.Pool(8) as pool:
        for which, (ks, _, _) in DATA.items():
            args = [(*starts(k.codas), k.t0, k.span) for k in ks]
            obs = total([observed(a[0], a[1]) for a in args])
            per_cluster = pool.starmap(expected_grid, args, 1)
            exp, fast = total(per_cluster), total([expected_fast(*a) for a in args])
            ratio = [a / b for a, b in zip(obs, exp)]
            n = sum(len(k.codas) for k in ks)
            print(f"\n== {which}: {len(ks)} clusters, {n} codas")
            for i, w in enumerate(WINDOWS):
                print(f"  {w:6s} observed {obs[i]:4d}  expected {exp[i]:8.3f} (closed form {fast[i]:8.3f})"
                      f"  R {ratio[i]:.3f}")
            if which == "all dates":
                for date in sorted({k.date for k in ks}):
                    idx = [i for i, k in enumerate(ks) if k.date == date]
                    o = total([observed(*args[i][:2]) for i in idx])
                    e = total([per_cluster[i] for i in idx])
                    print(f"    {date}  " + "  ".join(f"{w} {a}/{b:.2f}" for w, a, b in zip(WINDOWS, o, e)))
            limit = None
            for together, name, worlds in ((False, "answering only", ANSWER_WORLDS),
                                           (True, "together", TOGETHER_WORLDS)):
                theta, m = tune(pool, which, together, (n, ratio[1], ratio[2]))
                rows = run(pool, which, together, theta, worlds, "main")
                near = [r[1] for r in rows]
                print(f"  {name}: g {theta[0]:.3f}  p_w {theta[1]:.3f}  p_o {theta[2]:.3f};  miss on "
                      f"{TUNE_WORLDS} fresh worlds: codas {m[0]:+.1%}, before {m[1]:+.1%}, after {m[2]:+.1%}"
                      f"  -> {'within' if max(map(abs, m)) <= 0.03 else 'NOT within'} 3%")
                print(f"    {worlds} worlds: mean codas {mean([r[0] for r in rows]):.1f}, before "
                      f"{mean([r[2] for r in rows]):.3f}, after {mean([r[3] for r in rows]):.3f}")
                print(f"    R near median {quantile(near, .5):.3f}, 95% range {quantile(near, .025):.3f} to "
                      f"{quantile(near, .975):.3f}, max {max(near):.3f}")
                hits = sum(x >= ratio[0] for x in near)
                print(f"    at or above the observed {ratio[0]:.3f}: {hits}/{worlds} = {hits / worlds:.2%}")
                if limit is None:
                    limit = quantile(near, .975)
                else:
                    print(f"    above the answering-only 97.5% point {limit:.3f}: "
                          f"{mean([x > limit for x in near]):.1%}")
            sys.stdout.flush()


DATA = {}
if __name__ == "__main__":
    main()
