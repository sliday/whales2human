"""T-2659 after the review by @siriusfreak: the chance level without random numbers, and companions against themselves with one clock moved. See plan.md, last part.

Usage: python3 -B experiments/course-sound/exact.py S06_PY DATA table|moved

table: every row of the page again. The chance of a stranger average is summed up in full: a pair of strangers by even chance, then a shift by even chance, as T-1614 draws them.
moved: the same two whales on the same day, with the clock of one moved by 30 to 180 minutes either way. This keeps the day, its water and its group, and breaks only the timing."""
import sys

import numpy as np

import course_sound as c  # reads the same arguments
import nose

t = c.course
FINE = 2e-4  # step of the scale from -1 to +1
MOVES = [m for m in range(-180, 181) if abs(m) >= 30]


def groups():
    return [sum(a[:8] == d for a, _ in t.pairs()) for d in sorted({a[:8] for a, _ in t.pairs()})]


def exact(pool, sizes, real):
    """mean of the stranger average, the value 95% lie below, share at or above `real`"""
    n = round(2 / FINE) + 1
    one = np.zeros(n)
    for r in pool:
        np.add.at(one, np.clip(np.rint((r + 1) / FINE).astype(int), 0, n - 1), 1 / len(pool) / len(r))
    times = int(np.lcm.reduce(sizes))  # an average over k pairs of a date is a sum of k values, each on a scale k times finer
    top = len(sizes) * times * (n - 1)
    size = 1 << int(np.ceil(np.log2(top + 1)))
    f = np.ones(size // 2 + 1, complex)
    for k in sizes:
        wide = np.zeros((n - 1) * times // k + 1)
        wide[::times // k] = one
        f *= np.fft.rfft(wide, size) ** k
    p = np.maximum(np.fft.irfft(f, size)[:top + 1], 0)
    x = np.arange(top + 1) * FINE / times / len(sizes) - 1
    return p @ x, x[np.searchsorted(np.cumsum(p), .95)], p[x >= real - FINE / 2].sum()


def row(name, folder):
    whales = t.motion(folder)
    real = c.average(whales)
    mean, need, p = exact(t.chance(whales), groups(), real)
    print(f"{name:52s} {len(groups())} dates  companions {real:+.3f}  strangers {mean:+.3f}  95% below {need:+.4f}  p {p:.5f}  {'passes' if real > max(need, mean + .15) else 'does not pass'}", flush=True)


def table(folder):
    c.setup({})
    row("four dates, sound compasses", folder)
    c.setup({}, released=True)
    row("files as released", folder)
    for d in ("sw15_078", "sw15_090", "sw15_091", "sw15_100"):
        c.setup({}, without=d)
        row(f"without {d}", folder)
    c.setup({})
    t.motion = nose.motion
    row("without the published posture", folder)
    t.motion = nose.published
    c.setup(dict.fromkeys(c.MIRROR, "acc"), released=True)
    row("T-1614's rule with photographs for clocks, as released", folder)
    for word, blame in (("accelerometer on all three", "acc acc acc"), ("106b by the magnetometer", "mag acc acc"), ("119b by the magnetometer", "acc acc mag"),
                        ("106b and 119b by the magnetometer", "mag acc mag"), ("magnetometer on all three", "mag mag mag")):
        c.setup(dict(zip(c.MIRROR, blame.split())))
        row(word, folder)


def moved(folder, n=20000):
    c.setup({})
    whales, rng = t.motion(folder), np.random.default_rng(1)
    late = {(a, b): (whales[b]["start"] - whales[a]["start"]) / 60 for a, b in t.pairs()}
    xy = {(p, m): t.aligned(whales[p[0]], whales[p[1]], late[p] + m) for p in late for m in [0] + MOVES}
    v = {p: np.array([t.score(*xy[p, m])[0] for m in MOVES]) for p in late}
    real = {p: t.score(*xy[p, 0])[0] for p in late}
    for p in late:
        ok = np.isfinite(v[p])
        print(f"  {whales[p[0]]['name']:8s}{whales[p[1]]['name']:8s} as they were {real[p]:+.3f}. Moved: {ok.sum()} of {len(MOVES)} moves leave 30 minutes, mean {v[p][ok].mean():+.3f}, at or above the real one {np.mean(v[p][ok] >= real[p]):.0%}")
    dates = sorted({p[0][:8] for p in late})
    usable = {d: [i for i in range(len(MOVES)) if any(np.isfinite(v[p][i]) for p in late if p[0][:8] == d)] for d in dates}
    together = c.average(whales)
    null = np.array([np.mean([np.nanmean([v[p][i] for p in late if p[0][:8] == d]) for d in dates for i in [rng.choice(usable[d])]]) for _ in range(n)])
    print(f"average of {len(dates)} dates {together:+.3f}. Moved, one move for a date: {null.mean():+.3f}, 95% below {np.quantile(null, .95):+.3f}, p {(1 + np.sum(null >= together)) / (1 + n):.4f}")
    for label, old in (("given own last five minutes", False), ("given also own older course", True)):
        def value(move):
            cases, before = t.both_ways([xy[p, move[p[0][:8]]] for p in late])
            return t.partial(cases, before) if old else t.partial(cases)
        r, z = value(dict.fromkeys(dates, 0)), []
        for _ in range(2000):
            z.append(value({d: MOVES[rng.choice(usable[d])] for d in dates}))
        print(f"next two minutes, {label}: {r:+.3f}. Moved: {np.mean(z):+.3f}, 95% below {np.quantile(z, .95):+.3f}, p {(1 + np.sum(np.array(z) >= r)) / 2001:.4f}", flush=True)


if __name__ == "__main__":
    {"table": table, "moved": moved}[sys.argv[3]](sys.argv[2])
