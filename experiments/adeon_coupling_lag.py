"""Usage: python3 -s -E experiments/adeon_coupling_lag.py --test CLICKS_DIR
       python3 -s -E experiments/adeon_coupling_lag.py CLICKS_DIR OUT.npz never|near|hear:KM:SPEED [--worlds N] [--sizes MS ...] [--seed N]
       python3 -s -E experiments/adeon_coupling_lag.py --gate REAL.npz NEVER.npz,... [PUSH.npz ...]

A score for "A's click moves B's next click" that allows for the unknown travel time, on DEVELOPMENT files of #1545 only. Two
whales of one file are never scored at the same moment here. Needs numba 0.68.1.

THE SCORE, for reuse: search(As, B, loud, mem). As is a list of (train of A, levels of its clicks, seam or -1e9), B a train of
adeon_coupling.tracks, loud the levels of B's clicks, mem the memory of B's own changes for that recorder and day. It returns
seven sums that are added over whales, files and encounters:
  0, 1  twice the excess and the information of the first plan's beat (their ratio is that beat, ms2)
  2     log likelihood ratio of a 2.2 ms push against none, with A's cycle read at the recorder's time
  3     THE SEARCH: A's cycle is read 0 to 4 s earlier in steps of 0.2 s. In each minute every lag gets
        L = a2 D / (2 V) - a2^2 I / (8 V), a2 = 2.2^2 ms2, D and I the excess and the information at that lag after the two limits of
        the plan, V = 5.0767 the variance of an excess per unit of information (turned development pairs). A pair starts with equal
        weight on all lags; from one minute to the next the lag stays (0.7) or moves by one step (0.15 each way). The score is the
        log of the weighted mean likelihood over all minutes of the pair.
  4     the same, starting from the lags that whales within 3 km would have at that angle (table PRIOR, from the simulation below)
  5     the largest z over the lags, times the root of the information
  6     as 2, at the true mean lag of the minute (only for planted pushes)
THE COMPARISON: slide(turned A, s) for s in SLIDES gives A's clicks 5, 10, ... 60 s earlier and later. Every file draws one of these 24 or the real
moment itself. For the other direction of a pair the slide has the other sign. In every alignment that the sound did not make, the
weaker of two clicks of A and B within 8 ms is deleted first, as the detector does. Real pairs have lost it already.
"""

import argparse
import copy
import csv
import functools
import itertools
import multiprocessing
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adeon_coupling as ac
import beat_pace as bp
from adeon_coupling_score import copy_design, meet

HERE = Path(__file__).resolve().parent
LAGS = np.arange(0, 4.01, 0.2)
SIZE, V = 2.2, 5.076723414107733
STAY = np.eye(21) * 0.7 + np.eye(21, k=1) * 0.15 + np.eye(21, k=-1) * 0.15
STAY /= STAY.sum(1, keepdims=True)
MOVES = np.array([np.linalg.matrix_power(STAY, i) for i in range(9)])  # after so many minutes, eight at most
EDGE = np.array([15.0, 30, 50, 80, 120, 181])  # degrees between A and B, the rows of PRIOR
PRIOR = np.array([
    [1104, 2192, 1233, 1065, 905, 808, 599, 449, 411, 323, 221, 221, 139, 123, 64, 66, 31, 24, 9, 6, 4],
    [319, 1141, 1196, 1115, 974, 1025, 815, 734, 620, 548, 440, 315, 241, 214, 131, 82, 46, 24, 11, 6, 3],
    [70, 380, 640, 715, 711, 807, 773, 784, 900, 898, 861, 706, 539, 460, 312, 192, 136, 78, 31, 6, 2],
    [2, 88, 268, 335, 417, 464, 464, 570, 609, 666, 664, 705, 695, 889, 891, 826, 703, 487, 184, 63, 8],
    [3, 39, 115, 213, 263, 282, 358, 405, 520, 638, 498, 526, 640, 607, 775, 744, 867, 847, 786, 629, 246],
]) / 1.0
PRIOR /= PRIOR.sum(1, keepdims=True)
SLIDES = [s * q for q in range(5, 61, 5) for s in (1, -1)]  # s
BINS = 80  # longest file, in bins of 10 s
SPEED, FLOOR = 1500.0, 870.0  # m/s, and depth of the recorder in m


# ---------------------------------------------------------------- the score


@njit(cache=True)
def echo(x, y, slopes):
    """ac.share(x, y) >= ac.SHARE. Coarse cells, wide enough for every drift between two coarse ones, rule most pairs out."""
    na, nb = len(x), len(y)
    if min(na, nb) < 5:
        return False
    need, mean, n = 0.2 * min(na, nb), y.mean(), 0
    lag, at = np.empty(na * nb), np.empty(na * nb)
    for i in range(nb):
        for j in range(na):
            v = y[i] - x[j]
            if abs(v) <= 3.0:
                lag[n], at[n] = v, y[i] - mean
                n += 1
    if n < need:
        return False
    wide, maybe = 0.005 + 2 * 0.0002 * np.abs(at[:n]).max() + 1e-6, False
    cell = np.zeros(int(14 / wide) + 3, np.int64)
    for g in range(31):
        slope, top = -0.006 + 0.0004 * g, 0
        for i in range(n):
            c = int((lag[i] - slope * at[i] + 6.5) / wide)
            cell[c] += 1
            top = max(top, cell[c] + max(cell[c - 1], cell[c + 1]))
        for i in range(n):
            cell[int((lag[i] - slope * at[i] + 6.5) / wide)] = 0
        if top + 1e-9 >= need:
            maybe = True
            break
    if not maybe:
        return False
    z, fine = np.empty(n), np.zeros(2601, np.int64)
    for slope in slopes:  # two neighbouring cells of 5 ms hold every window: most drifts need no sorting
        fine[:] = 0
        for i in range(n):
            z[i] = lag[i] - slope * at[i]
            fine[int((z[i] + 6.5) / 0.005)] += 1
        if (fine[1:] + fine[:-1]).max() + 1e-9 < need:
            continue
        q, hi = np.sort(z), 0
        for i in range(n):
            while hi < n and q[hi] <= q[i] + 0.005:
                hi += 1
            if (hi - i) / min(na, nb) >= 0.2:
                return True
    return False


@njit(cache=True)
def intervals(t):
    """Intervals and which are regular, as in beat_pace.Train."""
    x = np.diff(t)
    ok = np.zeros(len(x), np.bool_)
    for k in range(len(x)):
        m = np.median(x[max(0, k - 5) : k + 6])
        ok[k] = abs(x[k] / m - 1) < 0.25 and 0.3 < m < 2.0
    return x, ok


@njit(cache=True)
def nearest(t, s):
    j = min(max(np.searchsorted(t, s), 1), len(t) - 1)
    return min(abs(s - t[j - 1]), abs(s - t[j]))


@njit(cache=True)
def louder(At, Al, Bt, Bl):
    """Which clicks of A and of B stay when the weaker of two within 8 ms is deleted."""
    a, b = np.ones(len(At), np.bool_), np.ones(len(Bt), np.bool_)
    for i in range(len(Bt)):
        j = min(max(np.searchsorted(At, Bt[i]), 1), len(At) - 1)
        if Bt[i] - At[j - 1] < At[j] - Bt[i]:
            j -= 1
        if abs(Bt[i] - At[j]) <= 0.008:
            if Bl[i] < Al[j]:
                b[i] = False
            else:
                a[j] = False
    return a, b


@njit(cache=True)
def by_lag(At, Ax, Aok, Bt, k, e, unit, mem, lags):
    """Excess and information of one pair-minute with A's cycle read at each lag. At lag 0 this is beat_pace.beat_terms."""
    n = len(k)
    D, info = np.zeros(len(lags)), np.zeros(len(lags))
    far, good, c, s = np.ones(n, np.bool_), np.zeros(n, np.bool_), np.zeros(n), np.zeros(n)
    for i in range(n):
        for q in (k[i] - 1, k[i], k[i] + 1):
            far[i] &= nearest(At, Bt[q]) > 0.015
    for m, lag in enumerate(lags):
        count, mc, ms, j = 0, 0.0, 0.0, 0
        for i in range(n):
            good[i] = False
            if not far[i]:
                continue
            q = Bt[k[i]] - lag
            if j == 0:
                j = max(0, np.searchsorted(At, q, side="right") - 1)
            while j + 1 < len(At) and At[j + 1] <= q:
                j += 1
            if At[j] > q or j >= len(Ax) or not Aok[j]:
                continue
            phase = 2 * np.pi * (q - At[j]) / Ax[j]
            c[i], s[i], good[i] = np.cos(phase), np.sin(phase), True
            count, mc, ms = count + 1, mc + c[i], ms + s[i]
        if count < 15:
            continue
        mc, ms = mc / count, ms / count
        ec = es = cc = ss = cs = expected = 0.0
        for i in range(n):
            if not good[i]:
                continue
            u, v = c[i] - mc, s[i] - ms
            ec, es, cc, ss, cs = ec + e[i] * u, es + e[i] * v, cc + u * u, ss + v * v, cs + u * v
            expected += mem[0] * (u * u + v * v)
            for j2 in range(i + 1, n):
                gap = k[j2] - k[i]
                if gap > 6:
                    break
                if good[j2]:
                    expected += 2 * mem[gap] * (u * (c[j2] - mc) + v * (s[j2] - ms))
        D[m] = (ec * ec + es * es - expected) / unit**2
        info[m] = (cc * cc + ss * ss + 2 * cs * cs) / unit**4
    return D, info


@njit(cache=True)
def pair(At, Al, seam, Away, Bt, Bl, Bway, Bx, Bok, mem, hide, late, prior, edge, moves, slopes, lags, out):
    """Adds the seven sums of one ordered pair to out."""
    if hide:
        a, b = louder(At, Al, Bt, Bl)
        if a.sum() < 18 or b.sum() < 18:
            return
        At = At[a]
        if not b.all():
            Bt, late = Bt[b], late[b]
            Bx, Bok = intervals(Bt)
    Ax, Aok = intervals(At)
    j = np.searchsorted(At, seam) - 1
    if 0 <= j < len(Aok):
        Aok[j] = False
    some = np.array([k for k in range(1, len(Bx)) if Bok[k] and Bok[k - 1]], np.int64)
    if len(some) == 0:
        return
    at = (Bt[some] // 10.0).astype(np.int64) // 6
    n, a2, last = len(lags), SIZE**2, -1
    flat, near = np.ones(n) / n, np.zeros(n)
    flat_sum = near_sum = 0.0
    all_d, all_i = np.zeros(n), np.zeros(n)
    for w in np.unique(at):
        k = some[at == w]
        if len(k) < 15:
            continue
        e = np.log(Bx[k] / Bx[k - 1])
        e = e - np.median(e)
        spread = 1.4826 * np.median(np.abs(e))
        if not spread > 0.004:
            continue
        e, unit = np.minimum(np.maximum(e / spread, -4.0), 4.0), 1000 * spread * np.median(Bx[k])
        angle, m = 0.0, 0
        for b_ in range(w * 6, w * 6 + 6):
            if b_ < len(Away) and Away[b_, 0] < 5 and Bway[b_, 0] < 5:
                angle += np.degrees(np.arccos(min(1.0, max(-1.0, (Away[b_] * Bway[b_]).sum()))))
                m += 1
        if m == 0 or angle / m < 15:
            continue
        D, info = by_lag(At, Ax, Aok, Bt, k, e, unit, mem, lags)
        if info.max() == 0:
            continue
        lo, hi = w * 60.0, (w + 1) * 60.0
        if echo(At[(At >= lo) & (At < hi)], Bt[(Bt >= lo) & (Bt < hi)], slopes):
            continue
        weight = min(1.0, (unit / 8) ** 4)
        D, info = weight * np.minimum(D, 6 * np.sqrt(info)), weight * info
        L = a2 / (2 * V) * D - a2 * a2 / (8 * V) * info
        out[0] += 2 * D[0]
        out[1] += info[0]
        out[2] += L[0]
        all_d += D
        all_i += info
        x = late[(Bt >= lo) & (Bt < hi)]
        true = x.mean() if len(x) else 0.0
        out[6] += L[int(min(n - 1, max(0, round((0.0 if np.isnan(true) else true) / 0.2))))]
        if last < 0:
            near = prior[max(0, np.searchsorted(edge, angle / m, side="right") - 1)].copy()
        else:
            step = moves[min(8, w - last)]
            flat, near = np.dot(flat, step), np.dot(near, step)
        last, top = w, L.max()
        flat, near = flat * np.exp(L - top), near * np.exp(L - top)
        flat_sum += top + np.log(flat.sum())
        near_sum += top + np.log(near.sum())
        flat, near = flat / flat.sum(), near / near.sum()
    if last < 0:
        return
    out[3] += flat_sum
    out[4] += near_sum
    best = -9.0
    for i in range(n):
        if all_i[i] > 0:
            best = max(best, all_d[i] / np.sqrt(all_i[i]))
    out[5] += best * np.sqrt(all_i.max())


def ways(x):
    w = np.full((BINS, 3), 9.0)
    for b, v in x.way.items():
        if 0 <= b < BINS:
            w[b] = v
    return w


def search(As, B, loud, mem, late=None, hide=True):
    """The seven sums of B driven by each A of the list (see the top of this file)."""
    out, way, none = np.zeros(7), ways(B), np.zeros(len(B.t))
    for A, level, seam in As:
        true = none if late is None else late.get(A.name, none)
        pair(A.t, level, seam, ways(A), B.t, loud, way, B.x, B.ok, mem, hide, true, PRIOR, EDGE, MOVES, ac.SLOPES, LAGS, out)
    return out


class Moved:
    """A whale's clicks and directions at another time."""

    def __init__(self, name, t, way):
        self.name, self.t, self.way = name, t, way


def turn(A, by, bins):
    """ac.turned without the intervals, which pair() measures itself: (clicks, levels, time of the seam)."""
    k = A.t < bins * bp.BIN
    t = (A.t[k] + by * bp.BIN) % (bins * bp.BIN)
    o = np.argsort(t)
    if len(o):  # none if all its clicks lie in the last, unfinished bin
        o = o[np.append(True, np.diff(t[o]) > bp.REPEAT)]
    if len(o) < bp.LEAST:
        return None
    way = {(b + by) % bins: v for b, v in A.way.items() if b < bins}
    return Moved(A.name, t[o], way), A.loud[k][o], by * bp.BIN if by else -1e9


def slide(moved, by):
    """The clicks some seconds later. Nothing is wrapped: what leaves the file meets nobody."""
    A, loud, seam = moved
    half = by % bp.BIN != 0
    from_ = lambda w: int(np.floor(w + 0.5 - by / bp.BIN + 1e-9)) if half else w - int(by // bp.BIN)  # noqa: E731
    return Moved(A.name, A.t + by, {w: A.way[q] for w in range(-1, 130) if (q := from_(w)) in A.way}), loud, seam + by


# ---------------------------------------------------------------- pushes made at the whale


class Swim:
    """Place in each second, recorder at the origin on the sea floor, starting on the measured bearing."""

    def __init__(self, seed, bearing, km, speed, seconds):
        g, n = np.random.default_rng(seed), int(seconds) + 80
        v = speed * np.clip(g.normal(1.4, 0.3), 0.7, 2.2)
        head = g.uniform(0, 2 * np.pi) + np.cumsum(g.normal(0, np.pi / 4 / 60**0.5, n))
        pitch, q, e = np.zeros(n), np.exp(-1 / 60), g.normal(0, np.radians(20), n)
        pitch[0] = e[0]
        for i in range(1, n):
            pitch[i] = q * pitch[i - 1] + (1 - q * q) ** 0.5 * e[i]
        far = 1000 * km * g.uniform() ** 0.5
        z = np.abs(FLOOR - g.uniform(300, 800) + np.cumsum(v * np.sin(pitch)))
        top = FLOOR - 150
        z = top - np.abs(top - z)  # turned back at the floor and at 150 m depth
        x, y = (np.cumsum(v * np.cos(pitch) * f(head)) for f in (np.cos, np.sin))
        self.at = np.arange(n) - 40.0
        self.p = np.column_stack([x - x[n // 2] + far * np.cos(bearing), y - y[n // 2] + far * np.sin(bearing), z])

    def __call__(self, t):
        return np.column_stack([np.interp(t, self.at, self.p[:, j]) for j in range(3)])

    def far(self, t):
        return np.linalg.norm(self(t), axis=1)

    def left(self, r):
        """Time at which the sound that reaches the recorder at r left the whale."""
        e = r.copy()
        for _ in range(4):
            e = r - self.far(e) / SPEED
        return e


@functools.lru_cache(400)
def path(n, name, bearing, km, speed, seconds):
    return Swim([bp.SEED, n, name, int(km)], bearing, km, speed, seconds)


def swim(n, x, km, speed, seconds):
    m = np.mean(list(x.way.values()), 0)
    return path(n, x.name, float(np.arctan2(m[1], m[0])), km, speed, seconds)


def seen(a, b, e):
    """Recorder time of the sound of A that B hears at time e."""
    place, s = b(e), e.copy()
    for _ in range(4):
        s = e - np.linalg.norm(a(s) - place, axis=1) / SPEED
    return s + a.far(s) / SPEED


def filled(A):
    """A as B would hear it: clicks that the recorder missed put back evenly, extra ones inside a cycle taken out."""
    x, good = list(A.t), A.x[A.ok]
    if len(good) < 5:
        return A
    mid, out = A.t[:-1][A.ok], [x[0]]
    usual = lambda s: np.median(good[max(0, (j := np.searchsorted(mid, s)) - 6) : j + 6])  # noqa: E731
    for i in range(1, len(x)):
        d, u = x[i] - out[-1], usual(x[i])
        if d < 0.75 * u and i + 1 < len(x) and abs((x[i + 1] - out[-1]) / u - 1) < 0.25:
            continue
        n = round(d / u)
        if 2 <= n <= 6 and abs(d / n / u - 1) < 0.25:
            out += list(out[-1] + d / n * np.arange(1, n))
        out.append(x[i])
    return bp.Train(A.name, np.array(out), np.zeros(len(out)))


def settled(start, push):
    """Clicks e whose interval after click k is that of start plus push(e)[k]. Each click depends on earlier ones only, so as many
    rounds as clicks are always enough. A fixed number is not when two whales keep nearly the same pace."""
    e = start
    for _ in start:
        old, e = e, start + np.append(0, np.cumsum(push(e)[:-1]))
        if np.abs(e - old).max() < 1e-7:
            break
    return e


def heard(B, others, size, n, km, speed, seconds):
    """B, answering every whale it hears: each interval grows by size ms times the cosine of A's phase at B. And, by whale, how
    much earlier (s) than B's click the recorder sees the click of A that B hears."""
    b, S = swim(n, B, km, speed, seconds), [swim(n, A, km, speed, seconds) for A in others]
    full = [filled(A) for A in others]
    start = b.left(B.t)
    e = settled(start, lambda e: size / 1000 * sum(np.nan_to_num(np.cos(A.phase(seen(a, b, e)))) for A, a in zip(full, S, strict=True)))
    new = bp.Train.__new__(bp.Train)
    new.name, new.way = B.name, B.way
    new.set(e + b.far(e) / SPEED)
    return new, {A.name: B.t - seen(a, b, start) for A, a in zip(others, S, strict=True)}


# ---------------------------------------------------------------- files


def pause(x, bins, rate, rng):
    """Silences of 1 to 3 s, rate a minute, as (start, end)."""
    at = np.sort(rng.uniform(0, bins * bp.BIN, rng.poisson(rate * bins * bp.BIN / 60)))
    return np.column_stack([at, at + rng.uniform(1, 3, len(at))])


def without(x, silent):
    keep = ~((x.t[:, None] >= silent[:, 0]) & (x.t[:, None] < silent[:, 1])).any(1)
    y = copy.copy(x)
    y.loud = x.loud[keep]
    y.set(x.t[keep])
    return y


def usual(x):
    return np.log(np.median(x.x[x.ok])) if x.ok.any() else 99.0


def never(job):
    """Whales of one file beside whales of another, which cannot have heard them. Place 0 plays the real moment, 1 to 99 are turns,
    101 to 124 slides."""
    n, file, mem, mates, a = job
    z = np.load(file)
    x, (bins, able), out = ac.tracks(z), ac.moves(float(z["seconds"])), []
    for v, mate in enumerate(mates):
        rng = np.random.default_rng([a.seed, n, v])
        y, by = ac.tracks(np.load(mate)), int(rng.integers(bins)) if a.what == "never" else 0
        u = x
        if a.pause:  # both whales fall silent together, at the moment that plays the real one
            silent = pause(x, bins, a.pause, rng)
            back = silent - by * bp.BIN
            back = np.concatenate([back, back + bins * bp.BIN])
            u = [q for t in x if len((q := without(t, silent)).t) >= bp.LEAST]
            y = [q for t in y if len((q := without(t, back)).t) >= bp.LEAST]
        like = {(p.name, q.name) for p in y for q in u if not a.like or abs(usual(p) - usual(q)) < a.like}
        at = lambda b: [q for t in y if (q := turn(t, b % bins, bins))]  # noqa: E731, B023
        real, least = at(by), able[0]
        some = np.random.default_rng([7, n, v]).permutation(np.arange(least, bins - least + 1))[:24]
        worlds = [(0, real), *((m, at(by + m)) for m in some)]
        worlds += [(101 + i, [slide(q, s) for q in real]) for i, s in enumerate(SLIDES)]
        for m, As in worlds:
            t = sum((search([q for q in As if (q[0].name, B.name) in like], B, B.loud, mem, None, not a.keep) for B in u), np.zeros(7))
            out.append((n, v, 0, m, *t))
    return out


def pushed(job):
    """Whales of one file, A turned by 90 s or more so that no slide reaches the same moment, B pushed by every A it hears."""
    n, file, mem, _, a = job
    z = np.load(file)
    seconds, (km, speed) = float(z["seconds"]), map(float, a.what.split(":")[1:])
    x, (bins, able), out = ac.tracks(z), ac.moves(seconds), []
    T, least = {b: [q for t in x if (q := turn(t, b, bins))] for b in able}, able[0]
    base = [b for b in able if 9 <= b <= bins - 9]
    for v, by in enumerate(np.random.default_rng([a.seed, n]).permutation(base)[: a.worlds].tolist()):
        for size in a.sizes:
            made = []
            for B in x:
                H = [ac.turned(A, by, bins) for A in x if A.name != B.name and any(q[0].name == A.name for q in T[by])]
                H = [A for A in H if A.t[0] < B.t[-1] and A.t[-1] > B.t[0]]
                if H:
                    made.append((*(heard(B, H, size, n * 100 + v, km, speed, seconds) if size else (B, None)), B.loud))
            worlds = [(0, None), *(((b - by) % bins, T[b]) for b in able if least <= (b - by) % bins <= bins - least)]
            worlds += [(101 + i, s) for i, s in enumerate(SLIDES)]
            for m, w in worlds:
                t = np.zeros(7)
                for D, late, loud in made:
                    As = w if 0 < m < 100 else T[by] if m == 0 else [slide(q, w if q[0].name < D.name else -w) for q in T[by]]
                    t += search([q for q in As if q[0].name != D.name], D, loud, mem, late, not a.keep)
                out.append((n, v, size, m, *t))
    return out


def files(folder):
    """Development files, their recorder-days, and the 112 files that hold 95% of the weighted information."""
    with (HERE / "adeon-coupling-files.csv").open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == "dev" and r["view"] == "first"]
    days = sorted({(r["site"], r["dep"], ac.date(r)) for r in rows})
    jobs = [(folder / f"{Path(r['path']).stem}.npz", days.index((r["site"], r["dep"], ac.date(r)))) for r in rows]
    rich = set((HERE / "adeon-coupling-lag-files.txt").read_text().split())
    return rows, days, jobs, [i for i, (p, _) in enumerate(jobs) if p.stem in rich]


def run(a):
    rows, days, jobs, use = files(a.clicks)
    ac.fit([j for j in jobs if j[0].exists()], rows, ["dev"])
    at, total, todo = [ac.start(r) for r in rows], defaultdict(lambda: np.zeros((2, bp.LAGS + 1))), []
    rng, same = np.random.default_rng(a.seed), lambda i, j, *k: all(rows[i][q] == rows[j][q] for q in k)
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        for d, q in pool.imap_unordered(ac.alone, jobs, 4):
            total[d] += q
        size = {i: ac.moves(float(np.load(jobs[i][0])["seconds"]))[0] for i in use}
        for i in use:
            mates = []
            if a.what == "never":  # another file of the same length and site, at least three days away
                can = [m for m in use if same(m, i, "site") and abs(at[m] - at[i]) >= 217 and abs(size[m] - size[i]) <= 1]
                mates = rng.choice(can, a.worlds) if can else []
            elif a.what == "near":  # 20 or 40 minutes away, at the same time in the file
                can = [m for m in range(len(rows)) if same(m, i, "site", "dep") and 1 <= abs(at[m] - at[i]) <= 2]
                mates = rng.permutation(can)[: a.worlds]
            mem = total[jobs[i][1]][0] / np.maximum(total[jobs[i][1]][1], 1)
            if len(mates) or a.what.startswith("hear"):
                todo.append((i, jobs[i][0], mem, [jobs[m][0] for m in mates], a))
        got = pool.imap_unordered(pushed if a.what.startswith("hear") else never, todo, 1)
        out = np.array([r for part in got for r in part], "f4")
    np.savez(a.out, rows=out, days=np.array([" ".join(d) for d in days]), day=np.array([d for _, d in jobs]))
    print(f"{a.what}: {len(todo)} files, {len(out)} rows")


# ---------------------------------------------------------------- shares of data sets with p <= 0.05


NAMES = ("beat", "likelihood, lag 0", "search", "search from the angle", "largest over lags", "true lag")
NULLS = ("turns, a move a file", "turns, a move an encounter", "slides, real one counted")
OTHER = {f"BLE {d}" for d in ("2019-10-03", "2018-11-29", "2018-11-26", "2020-06-01", "2019-06-29", "2019-04-06")}  # half B


def layouts(rows):
    """(size, world) -> file -> (the seven sums at place 0, of the turns in order, of place 0 and the 24 slides)."""
    r = rows[np.lexsort((rows[:, 3], rows[:, 0], rows[:, 1], rows[:, 2]))].astype(float)
    cut = np.flatnonzero(np.r_[True, (r[1:, :3] != r[:-1, :3]).any(1), True])
    out = {}
    for s, e in itertools.pairwise(cut):
        q = r[s:e]
        m, x = q[:, 3], q[:, 4:]
        t, w = x[(m > 0) & (m < 100)], np.concatenate([x[:1], x[m > 100]])
        if m[0] == 0 and len(t) >= 5 and len(w) == 25:
            out.setdefault((q[0, 2], int(q[0, 1])), {})[int(q[0, 0])] = x[0], t, w
    return out


def value(x):
    return np.concatenate([x[..., :1] / np.maximum(x[..., 1:2], 1e-9), x[..., 2:]], -1)


def p_values(items, rng, draws=499):
    """One data set of (place 0, turns, slides, encounter): p by comparison and score, and the largest p without one encounter."""
    units = max(i[3] for i in items) + 1
    x, b, u = np.zeros((units, 7)), np.zeros((3, units, draws, 7)), rng.random((units, draws))
    for real, t, w, e in items:
        x[e] += real
        b[0, e] += t[rng.integers(0, len(t), draws)]
        b[1, e] += t[(u[e] * len(t)).astype(int)]
        b[2, e] += w[rng.integers(0, 25, draws)]
    p = lambda y, z: (1 + (value(z) >= value(y) - 1e-12).sum(1)) / (draws + 1)  # noqa: E731
    left = [p(x.sum(0) - x[e], b.sum(1) - b[:, e]) for e in range(units) if x[e, 1] > 0]
    return p(x.sum(0), b.sum(1)), np.max(left, 0)


def gate(a):
    z = np.load(a.gate[1].split(",")[0])
    days, day = [str(d) for d in z["days"]], z["day"]
    met, rng = meet(days), np.random.default_rng(20261226)
    of = {f: met[d] for f, d in enumerate(day)}
    free = [w for p in a.gate[1].split(",") for w in layouts(np.load(p)["rows"]).values()]
    use = np.array(sorted({f for w in free for f in w}))
    real = np.load(a.gate[0])["rows"]
    copies = [copy_design(HERE / "adeon-coupling-supply.csv", real[np.isin(real[:, 0], use)], days, use, ac.TURNS, rng)[:2] for _ in range(20)]

    def sets(kind, t):
        """Files of one data set and the number of the draw of their encounter."""
        if kind == "held-out size":
            pick, unit = copies[t % 20]
            drawn = rng.integers(0, unit.max() + 1, unit.max() + 1)
            return [(use[i], n) for n, e in enumerate(drawn) for i in pick[unit == e]]
        some = sorted({of[f] for f in use if kind == "all" or (of[f] in OTHER) == (kind == "half B")})
        return [(f, n) for n, e in enumerate(rng.integers(0, len(some), len(some))) for f in use if of[f] == some[e]]

    print("share of data sets with p <= 0.05 / also without any one encounter:", " | ".join(NAMES))
    todo = [("never met", free, ("half A", "half B", "all", "held-out size"), 1000)]
    for p in a.gate[2:]:
        got = layouts(np.load(p)["rows"])
        todo += [(f"{Path(p).stem}, {s:.2f} ms", [w for (q, _), w in got.items() if q == s], ("held-out size",), 1000) for s in sorted({s for s, _ in got})]
    for title, worlds, kinds, count in todo:
        for kind in kinds:
            ps = []
            for t in range(count):
                own, items = {}, []
                for f, e in sets(kind, t):  # never met: one layout an encounter, so that no layout enters twice; pushes: one a file
                    w = worlds[own.setdefault(e if title == "never met" else (e, f), int(rng.integers(len(worlds))))]
                    if f in w:
                        items.append((*w[f], e))
                if items:
                    ps.append(p_values(items, rng))
            ps = np.array(ps) <= 0.05
            print(f"{title}, {len(worlds)} layouts, {kind}")
            for i, null in enumerate(NULLS):
                print(f"  {null:26s} " + "  ".join(f"{ps[:, 0, i, c].mean():.3f}/{ps[:, :, i, c].all(1).mean():.3f}" for c in range(6)), flush=True)
        if title == "never met":
            continue
        one = []
        for w in worlds:  # every file in the same layout of the whales
            drawn = [[(*w[f], e) for f, e in sets("held-out size", t) if f in w] for t in range(200)]
            one.append(np.mean([p_values(items, rng)[0][2, 2] <= 0.05 for items in drawn if items]))
        print("  search with slides, single layouts: " + " ".join(f"{q:.2f}" for q in sorted(one)), flush=True)


def test(folder):
    rng, hits = np.random.default_rng(3), 0
    for _ in range(600):
        x, few = np.sort(rng.uniform(0, 60, rng.integers(20, 110))), rng.uniform(0, 0.5)
        late = (x * (1 + rng.uniform(-0.007, 0.007)) + rng.uniform(-3, 3))[rng.random(len(x)) < few]
        y = np.sort(np.r_[rng.uniform(0, 60, rng.integers(5, 90)), late])
        got = echo(x, y, ac.SLOPES)
        hits += got
        assert got == (ac.share(x, y) >= ac.SHARE)
    _, _, jobs, use = files(folder)
    mem, n = np.array([1, -0.4, 0.1, 0, 0, 0, 0]), 0
    for i in use[::12]:
        z = np.load(jobs[i][0])
        x, (bins, able) = ac.tracks(z), ac.moves(float(z["seconds"]))
        by = int(able[len(able) // 3])
        for A in x:
            if (moved := turn(A, by, bins)) is None:
                continue
            far = ac.turned(A, by, bins)
            for B in x:
                if A is B:
                    continue
                for hide in (False, True):  # the first plan's beat, by the slow programs
                    a_, b_ = (ac.hidden(far, B) or (None, None)) if hide else (far, B)
                    want = np.zeros(2)
                    if a_:
                        units = {w[0]: w[3] for w in b_.windows}
                        for r in bp.beat_terms(a_, b_, mem, 0):
                            if not ac.echoes(a_, b_, r[6]):
                                w = min(1, (units[r[6]] / 8) ** 4)
                                want += 2 * w * min(r[0] - r[1], 6 * r[2] ** 0.5), w * r[2]
                                n += 1
                    assert np.allclose(search([moved], B, B.loud, mem, None, hide)[:2], want)
        A, B = (max(x, key=lambda q: len(q.t)) for _ in range(2))
        assert np.allclose(heard(B, [ac.turned(A, by, bins)], 0.0, i, 3, 1, float(z["seconds"]))[0].t, B.t, atol=1e-6)  # no push, no change
    g = np.cumsum(0.8 * np.exp(0.09 * rng.normal(size=600)))  # a push that follows A 3 s late is found there, and hardly at lag 0
    A, B = (bp.Train(k, t[t < 500], np.zeros((t < 500).sum())) for k, t in ((0, g), (1, np.cumsum(0.9 * np.exp(0.01 * rng.normal(size=600))))))
    t = [B.t[0]]
    for x in B.x:
        t.append(t[-1] + x + 0.012 * np.nan_to_num(np.cos(A.phase(np.array([t[-1] - 3.0]))))[0])
    B.set(np.array(t))
    A.way, B.way = {b: np.eye(3)[0] for b in range(50)}, {b: np.eye(3)[1] for b in range(50)}
    loud = np.ones(len(A.t)), np.ones(len(B.t))
    s = search([(A, loud[0], -1e9)], B, loud[1], mem, {0: np.full(len(B.t), 3.0)})
    assert s[6] > s[3] > s[2] + 2, s
    start, push = np.cumsum(0.8 * np.exp(0.01 * rng.normal(size=670))), lambda e: 0.002064 * np.cos(2 * np.pi * e / 0.8)
    e = [start[0]]  # like pace, click by click
    for x in np.diff(start):
        e.append(e[-1] + x + push(e[-1]))
    assert np.allclose(settled(start, push), e, rtol=0, atol=1e-6)
    print(f"self-tests passed: {hits} echoes in 600 cases, {n} pair-minutes as in the slow programs")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clicks", type=Path, nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("what", nargs="?")
    ap.add_argument("--worlds", type=int, default=20, help="layouts of every file")
    ap.add_argument("--sizes", type=float, nargs="+", default=[0.0], help="ms. In the sound 0.88 of a beat is left: 2.064 stands for 2.2")
    ap.add_argument("--seed", type=int, default=41)
    ap.add_argument("--procs", type=int, default=8)
    ap.add_argument("--keep", action="store_true", help="without the detector's 8 ms rule")
    ap.add_argument("--pause", type=float, default=0, help="never-met whales pause together so often a minute")
    ap.add_argument("--like", type=float, default=0, help="only never-met whales whose log intervals differ by less")
    ap.add_argument("--gate", nargs="+")
    ap.add_argument("--test", type=Path)
    a = ap.parse_args()
    if a.test:
        test(a.test)
    elif a.gate:
        gate(a)
    else:
        run(a)


if __name__ == "__main__":
    main()
