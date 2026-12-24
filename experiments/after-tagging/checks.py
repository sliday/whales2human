"""The checks named in plan.md. python checks.py S06"""
import sys
from concurrent.futures import ProcessPoolExecutor

from after_tagging import *


def job(a):
    name, go, lo, hi, near, shift = a
    r, null, p = test(go, lo, hi, np.random.default_rng(3), 4999, near, shift)
    return f"  {name:34s} {r:2d} joint, by chance {null.mean():4.2f}, p {p:.4f}"


def listing(go):
    """per departure of the earlier tag: pair, hour, seconds to the companion's nearest departure"""
    for x, y in PAIRS:
        if len(go[x]) and len(go[y]):
            for a in go[x]:
                h = (a - max(ADD[x], ADD[y])) / HOUR
                if h >= 0:
                    yield x + y[-1], h, abs(go[y] - a).min()


def up_line(tag, p, fs, step=10):
    """up or not every 10 s between the first and the last departure, on the common clock"""
    g = leave(tag, p, fs)
    i = np.arange(0, len(p), int(step * fs))
    t = np.array([common(tag, k, fs) for k in i]); m = (t >= g[0]) & (t <= g[-1])
    return t[m], (p[i] < SURFACE)[m]


def both_up(U, lo, hi, move):
    num = tot = 0.0
    for x, y in PAIRS:
        t, u = U[x]; s, v = U[y]; s = s + (move[y] - move[x] if move else 0)
        z = max(ADD[x], ADD[y]); m = (t >= z + lo * HOUR) & (t < z + hi * HOUR) & (t >= s[0]) & (t <= s[-1])
        if m.sum() > 60:
            a, b = u[m], v[np.clip(np.searchsorted(s, t[m]), 0, len(s) - 1)]
            num += (a & b).sum() - a.sum() * b.sum() / len(a); tot += len(a)
    return 60 * num / tot


def main():
    raw = load(sys.argv[1])
    go = {t: leave(t, *v) for t, v in raw.items()}
    L = list(listing(go)); late = [("from hour 3, as planned", go, 3, 99, TOGETHER, SHIFT)]
    late += [(f"from hour {h}", go, h, 99, TOGETHER, SHIFT) for h in (2, 4, 5, 6)]
    late += [(f"within {n} s", go, 3, 99, n, SHIFT) for n in (10, 30, 120)]
    late += [(f"surface at {s} m", {t: leave(t, *v, surface=s) for t, v in raw.items()}, 3, 99, TOGETHER, SHIFT) for s in (5, 25)]
    late += [(f"slides up to {m} min", go, 3, 99, TOGETHER, 60 * m) for m in (20, 60)]
    late += [(f"without {d}", {t: v for t, v in go.items() if t[:8] != d}, 3, 99, TOGETHER, SHIFT) for d in sorted({t[:8] for t in go})]
    with ProcessPoolExecutor(6) as ex:
        print("\n".join(ex.map(job, late)))
    pair, hour, gap = (np.array(v) for v in zip(*L)); near = gap <= TOGETHER; rng = np.random.default_rng(4)
    print("joint departures, hours after the later tagging:", ", ".join(f"{p} {h:.1f}" for p, h, n in zip(pair, hour, near) if n))
    print(f"share of departures that are joint: before hour 3 {near[hour < 3].sum()} of {(hour < 3).sum()}, after {near[hour >= 3].sum()} of {(hour >= 3).sum()}")
    d = near[hour < 3].mean() - near[hour >= 3].mean(); null = []
    for _ in range(9999):
        n = near.copy()
        for q in sorted(set(pair)):
            n[pair == q] = rng.permutation(n[pair == q])
        null.append(n[hour < 3].mean() - n[hour >= 3].mean())
    print(f"early minus late share {d:+.2f}, joint marks shuffled within pairs: p two-sided {min(1, 2 * min((1 + (np.array(null) >= d - 1e-9).sum()) / 10000, (1 + (np.array(null) <= d + 1e-9).sum()) / 10000)):.3f}")
    U = {t: up_line(t, *v) for t, v in raw.items()}
    for name, lo, hi in (("whole record", 0, 99), ("first 3 hours", 0, 3), ("from hour 3", 3, 99)):
        r = both_up(U, lo, hi, None); null = np.array([both_up(U, lo, hi, {t: rng.uniform(-SHIFT, SHIFT) for t in U}) for _ in range(999)])
        print(f"both up beyond their shares, min per joint hour, {name:13s} {r:+.2f}, by chance {null.mean():+.2f} ({np.percentile(null, 2.5):+.2f} to {np.percentile(null, 97.5):+.2f}), p high {(1 + (null >= r).sum()) / 1000:.3f}")


if __name__ == "__main__":
    main()
