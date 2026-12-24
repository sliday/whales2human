"""recount.py TABLES [MOVES]: the score of plan.md written again from its text. Shares no code with coda_loudness.py except
the click runs of array_codas.py (#1090), which the plan names. Reads the same tables. Prints counts, effects and p."""
import bisect
import importlib.util
import math
import random
import statistics as st
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("array_codas", Path(__file__).resolve().parent.parent / "array_codas.py")
ac = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ac)
DATA = {}


def codas(t, z):
    blank = np.zeros(len(t))
    limit = max(abs(z)) - 0.4
    good = [(r[0], r[1], r[3]) for r in ac.table(np.column_stack([t, blank, z, blank]))
            if r[5] == "coda" and r[6] <= 8 and abs(r[3]) <= limit]
    good.sort()
    return [c for k, c in enumerate(good) if k == 0 or c[0] - good[k - 1][0] > 10]


def score_one(T, Z, V, c, move, early):
    """[(before, after)] of all listeners of one coda, or None if a window leaves the recording."""
    t0, t1, way = c[0] + move, c[1] + move, c[2]
    if early:
        t0, t1 = t0 - (t1 - t0) - 16, t0 - 16
    if t0 - 15 < T[0] or t1 + 16 > T[-1] or c[1] + move > T[-1]:
        return None
    first, last = bisect.bisect_left(T, t0 - 15), bisect.bisect_left(T, t0)
    whales = []
    for k in range(first, last):
        best = None
        for w in whales:
            off = abs(Z[k] - st.median(Z[m] for m in w[-3:]))
            if off <= 0.15 and T[k] - T[w[-1]] <= 4 and (best is None or off < best[0]):
                best = off, w
        if best is None:
            whales.append([k])
        elif T[k] - T[best[1][-1]] > 0.03:
            best[1].append(k)
    out = []
    for w in whales:
        if len(w) < 8 or t0 - T[w[-1]] > 4:
            continue
        gaps = [T[b] - T[a] for a, b in zip(w, w[1:])]
        pace, at = st.median(gaps), st.median(Z[m] for m in w[-3:])
        if not 0.3 <= pace <= 2 or abs(at - way) < 1 or sum(abs(g - pace) <= 0.25 * pace for g in gaps) < 0.6 * len(gaps):
            continue
        slope = st.linear_regression([T[m] for m in w], [Z[m] for m in w]).slope
        seen, when, heard = at, T[w[-1]], []
        for k in range(last, bisect.bisect_right(T, t1 + 16)):
            wait = T[k] - when
            guess = seen + slope * wait
            if wait > 0.03 and abs(Z[k] - guess) <= 0.15 + 0.02 * min(wait, 10):
                seen, when = (guess + Z[k]) / 2, T[k]
                if T[k] >= t1 + 1:
                    heard.append(max(V[k] - 6, 0))
        due = 15 / pace
        out.append((sum(max(V[m] - 6, 0) for m in w) / max(due, len(w)), sum(heard) / max(due, len(heard))))
    return out


def world(job):
    seed, early = job
    rng, out = random.Random(seed), {}
    for name, (T, Z, V, C) in DATA.items():
        move = 0 if seed is None else rng.uniform(60, 600) * rng.choice((-1, 1))
        out[name] = [q for c in C if (q := score_one(T, Z, V, c, move, early))]
    return out


def main():
    for p in sorted(Path(sys.argv[1]).glob("20*.npy")):
        x = np.load(p, allow_pickle=False)
        t, z = x[:, 0] / 1e5, x[:, 1] / 1e4
        DATA[p.stem] = t.tolist(), z.tolist(), x[:, 2].tolist(), codas(t, z)
    moves = int(sys.argv[2]) if len(sys.argv) > 2 else 400
    for early in (False, True):
        with get_context("fork").Pool() as pool:
            real, *null = pool.map(world, [(None, early)] + [(k, early) for k in range(moves)], chunksize=5)
        line = {}
        for name in DATA:
            a, b = zip(*[q for w in null for c in w[name] for q in c])
            f = st.linear_regression(a, b)
            line[name] = f, st.fmean(abs(y - f.intercept - f.slope * x) for x, y in zip(a, b))

        def effect(w):
            signed, size = [], []
            for name, cs in w.items():
                f, usual = line[name]
                for c in cs:
                    rest = [y - f.intercept - f.slope * x for x, y in c]
                    signed.append(st.fmean(rest))
                    size.append(st.fmean(map(abs, rest)) - usual)
            return st.fmean(signed), st.fmean(size)

        chance, seen = [effect(w) for w in null], effect(real)
        print("before the coda" if early else "after the coda", "| codas", [len(c) for c in real.values()],
              "listeners", [sum(map(len, c)) for c in real.values()])
        for i, name in enumerate(("signed", "size")):
            mid = st.fmean(c[i] for c in chance)
            p = (1 + sum(abs(c[i] - mid) >= abs(seen[i] - mid) for c in chance)) / (moves + 1)
            assert math.isfinite(p)
            print(f"   {name}: {seen[i] - mid:+.2f} dB, p {p:.3f}")


if __name__ == "__main__":
    main()
