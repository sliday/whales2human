"""After the score: what is the order made of? Usage: attack.py S02.csv S19A.csv

1. A B A: how often does a call come back after one other call. 2. What is left when all A B A are cut to A.
3. Shuffles in blocks of four in place of ten, for drift within minutes. 4. Could the test of direction see a rule?
"""
import importlib.util
import pathlib
import random
import sys
from multiprocessing import Pool

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


def back(parts):
    n = sum(max(0, len(p) - 2) for p in parts)
    return sum(p[i] == p[i + 2] for p in parts for i in range(len(p) - 2)) / n


def cut(p):
    out = []
    for c in p:
        if len(out) >= 2 and out[-2] == c:
            out.pop()  # A B, then A: forget B
            continue
        if not out or out[-1] != c:
            out.append(c)
    return "".join(out)


def mix_no_returns(p, rng):
    """As in score.py, but A B A is forbidden as well, since the cut record has none."""
    x, n = list(p), len(p)
    for _ in range(12 * n):
        i = rng.randrange(n)
        b = i // 10 * 10
        j = rng.randrange(b, min(n, b + 10))
        if x[i] == x[j]:
            continue
        x[i], x[j] = x[j], x[i]
        if any(x[k] == x[k + g] for g in (1, 2) for m in (i, j) for k in (m - g, m) if 0 <= k < n - g):
            x[i], x[j] = x[j], x[i]
    return "".join(x)


def one(job):
    k, parts, plain, seed = job
    rng = random.Random(seed)
    flat = [c for c in map(s.collapse, parts) if len(c) >= 8]
    null = [[s.mix_no_repeats(p, rng) for p in flat] for _ in range(100)]
    aba = back(flat), [back(n) for n in null]
    short = [c for c in map(cut, flat) if len(c) >= 6]
    left = s.entropy(short), [s.entropy([mix_no_returns(p, rng) for p in short]) for _ in range(100)], sum(map(len, short))
    coarse = [c for c in map(s.collapse, plain) if len(c) >= 8]
    count = s.entropy(coarse), [s.entropy([s.mix_no_repeats(p, rng) for p in coarse]) for _ in range(100)]
    s.BLOCK = 4
    four = s.entropy(flat), [s.entropy([s.mix_no_repeats(p, rng) for p in flat]) for _ in range(100)]
    s.BLOCK = 10
    top = sorted(set("".join(flat)), key=lambda a: -sum(p.count(a) for p in flat))[:12]
    rule, ruled = dict(zip(top, top[1:] + top[:1])), {}
    for q in (.03, .06, .12):
        got = []
        for p in null[0]:
            x = list(p)
            for i in range(1, len(x)):
                if rng.random() < q and x[i - 1] in rule:
                    x[i] = rule[x[i - 1]]
            got.append(s.collapse("".join(x)))
        ruled[q] = got
    return k, aba, left, four, ruled, count


if __name__ == "__main__":
    data = {**s.pacific(sys.argv[1]), **s.callers(sys.argv[2])}
    full = s.types
    s.types = lambda gaps: full(gaps, 1)  # letters by click count alone
    plain = {**s.pacific(sys.argv[1]), **s.callers(sys.argv[2])}
    with Pool(8) as pool:
        res = pool.map(one, [(k, v, plain[k], 40 + i) for i, (k, v) in enumerate(data.items())], 1)
    z = lambda real, null: (real - np.mean(null)) / np.std(null)
    for k, a, l, f, _, c in res:
        print(f"{k}: call returns after one other {100 * a[0]:.1f}%, shuffled {100 * np.mean(a[1]):.1f}% (z {z(*a):.1f}) | without A B A ({l[2]} calls) order takes {np.mean(l[1]) - l[0]:+.3f} bits (z {-z(l[0], l[1]):.1f}) | blocks of four {np.mean(f[1]) - f[0]:+.3f} (z {-z(*f):.1f}) | click counts only {np.mean(c[1]) - c[0]:+.3f} (z {-z(*c):.1f})")
    sea = res[:-1]
    for name, i in (("without A B A", 2), ("blocks of four", 3), ("click counts only", 5)):
        r, n = np.mean([x[i][0] for x in sea]), np.mean([x[i][1] for x in sea], 0)
        print(f"seven clans, {name}: {n.mean() - r:+.3f} bits, z {(n.mean() - r) / n.std():.1f}, reached by {(n <= r).sum()} of 100")
    for q in (.03, .06, .12):
        print(f"direction with a rule in {100 * q:.0f}% of calls: p {s.direction([p for x in sea for p in x[4][q]], 1000)[2]:.3f}; single callers p {s.direction(res[-1][4][q], 1000)[2]:.3f}")
