"""The beat score of T-1171, with one rule for exact ties, and the filling of missed clicks (sections 2 to 4 of the plan).

The rules are those of experiments/beat_pace.py by @lemonleks, written again from the plan's text so that they run fast.
Imported by kept.py and limit.py. Times are in seconds, directions in ms, tracks are numbered by their place in the file.
"""

import hashlib
from typing import NamedTuple

import numpy as np
from numba import njit

DATES = ("2017-07-16", "2017-09-18", "2017-10-28")
SHA256 = "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
EPS = 1e-9  # two values this close count as equal, in the unit of the comparison
REGULAR, PACE_LOW, PACE_HIGH = 0.25, 0.3, 2.0
FILL, MOST = 0.15, 6  # tolerance and the largest number of parts of a filled interval
BIN, BINS, MINUTE = 10.0, 6, 60.0  # s, bins per minute, s
ENOUGH, SPREAD, CLIP, LAGS = 15, 0.004, 4.0, 6
APART, COINCIDE = 0.5, 0.015  # ms, s


class Track(NamedTuple):
    """Clicks of all tracks of one encounter in one array. Track i holds clicks off[i] to off[i + 1] - 1."""

    t: np.ndarray
    off: np.ndarray
    ok: np.ndarray  # is the interval that starts at this click regular? False at the last click of a track


class Ways(NamedTuple):
    """Directions by 10-s bin, NaN where there is none. Track i holds off[i] to off[i + 1] - 1, from bin first[i] on."""

    way: np.ndarray
    off: np.ndarray
    first: np.ndarray


class Minutes(NamedTuple):
    """Counted minutes. Track i holds minutes off[i] to off[i + 1] - 1; minute j holds changes lo[j] to hi[j] - 1."""

    off: np.ndarray
    w: np.ndarray
    lo: np.ndarray
    hi: np.ndarray
    u: np.ndarray  # ms
    k: np.ndarray  # click of each change, as an index into Track.t
    e: np.ndarray


class Heard(NamedTuple):
    """The whales that each track hears, in file order: who[off[i]] to who[off[i + 1] - 1]."""

    off: np.ndarray
    who: np.ndarray


class Encounter(NamedTuple):
    clicks: Track  # as recorded
    filled: Track  # only a source of pushes
    ways: Ways
    minutes: Minutes
    r: np.ndarray


# ---------------------------------------------------------------- intervals, filling, minutes


@njit(cache=True)
def pace(t, k, lo, hi):
    """m_k: the median of intervals k - 5 to k + 5 of the track with clicks lo to hi - 1."""
    a, b = max(lo, k - 5), min(hi - 2, k + 5)
    return np.median(t[a + 1 : b + 2] - t[a : b + 1])


@njit(cache=True)
def regular(t, off, eps):
    ok = np.zeros(len(t), np.bool_)
    for i in range(len(off) - 1):
        for k in range(off[i], off[i + 1] - 1):
            m = pace(t, k, off[i], off[i + 1])
            ok[k] = abs((t[k + 1] - t[k]) / m - 1) < REGULAR - eps and PACE_LOW + eps < m < PACE_HIGH - eps
    return ok


@njit(cache=True)
def parts(ratio, eps):
    """Nearest whole number; an exact half goes to the even one."""
    low = np.floor(ratio)
    if abs(ratio - low - 0.5) <= eps:
        return int(low + low % 2)
    return int(np.floor(ratio + 0.5))


@njit(cache=True)
def fill(t, off, ok, eps):
    """Copy of the tracks with missed clicks filled in."""
    new_t, new_ok, new_off = [], [], [0]
    for i in range(len(off) - 1):
        for k in range(off[i], off[i + 1] - 1):
            x, m, n, good = t[k + 1] - t[k], pace(t, k, off[i], off[i + 1]), 1, ok[k]
            if not good and PACE_LOW + eps < m < PACE_HIGH - eps:
                p = parts(x / m, eps)
                if 2 <= p <= MOST and abs(x / (p * m) - 1) < FILL - eps:
                    n, good = p, True
            for j in range(n):
                new_t.append(t[k] + x * j / n)
                new_ok.append(good)
        new_t.append(t[off[i + 1] - 1])
        new_ok.append(False)
        new_off.append(len(new_t))
    return np.array(new_t), np.array(new_off), np.array(new_ok)


@njit(cache=True)
def count_minutes(t, off, ok, eps):
    """Minutes with enough changes. A pushed track may step back in time, so clicks are sorted by their minute."""
    m_off, us = [0], [0.0 for _ in range(0)]
    ws, los, his, ks = [0 for _ in range(0)], [0 for _ in range(0)], [0 for _ in range(0)], [0 for _ in range(0)]
    es = [0.0 for _ in range(0)]
    for i in range(len(off) - 1):
        k = np.array([k for k in range(off[i] + 1, off[i + 1] - 1) if ok[k - 1] and ok[k]], dtype=np.int64)
        w = np.floor((t[k] + eps) / MINUTE).astype(np.int64)
        order = np.argsort(w, kind="mergesort")
        k, w = k[order], w[order]
        start = 0
        while start < len(k):
            stop = start
            while stop < len(k) and w[stop] == w[start]:
                stop += 1
            if stop - start >= ENOUGH:
                at = k[start:stop]
                x = t[at + 1] - t[at]
                e = np.log(x / (t[at] - t[at - 1]))
                e = e - np.median(e)
                v = 1.4826 * np.median(np.abs(e))
                if v > SPREAD:
                    los.append(len(ks))
                    for j in range(len(at)):
                        ks.append(at[j])
                        es.append(min(max(e[j] / v, -CLIP), CLIP))
                    his.append(len(ks))
                    ws.append(w[start])
                    us.append(1000 * v * np.median(x))
            start = stop
        m_off.append(len(ws))
    return np.array(m_off), np.array(ws), np.array(los), np.array(his), np.array(us), np.array(ks), np.array(es)


@njit(cache=True)
def memory(m):
    """r(g): mean product of two changes of one whale in one counted minute, g clicks apart."""
    total, n = np.zeros(LAGS + 1), np.zeros(LAGS + 1)
    for j in range(len(m.w)):
        for a in range(m.lo[j], m.hi[j]):
            for b in range(a, m.hi[j]):
                g = m.k[b] - m.k[a]
                if g > LAGS:
                    break
                total[g] += m.e[a] * m.e[b]
                n[g] += 1
    return total / np.maximum(n, 1)


def minutes_of(t, off, eps=EPS):
    return Minutes(*count_minutes(t, off, regular(t, off, eps), eps))


# ---------------------------------------------------------------- input


def encounter(tracks, eps=EPS):
    """From a list of (click times in 10 us, first bin, directions in 0.05 us or None)."""
    t = np.concatenate([x for x, _, _ in tracks]) / 1e5
    off = np.cumsum([0] + [len(x) for x, _, _ in tracks])
    way = np.concatenate([[np.nan if d is None else d / 20000 for d in y] for _, _, y in tracks])
    ways = Ways(way, np.cumsum([0] + [len(y) for *_, y in tracks]), np.array([b for _, b, _ in tracks]))
    clicks = Track(t, off, regular(t, off, eps))
    minutes = Minutes(*count_minutes(*clicks, eps))
    return Encounter(clicks, Track(*fill(*clicks, eps)), ways, minutes, memory(minutes))


def read(path, sha256=SHA256):
    """The tracks of each date, as recorded, in whole numbers."""
    with open(path, "rb") as f:
        raw = f.read()
    if sha256 and hashlib.sha256(raw).hexdigest() != sha256:
        raise SystemExit(f"SHA-256 mismatch for {path}")
    out = {}
    for line in raw.decode().splitlines():
        left, right = line.split("|")
        date, _, *numbers = left.split()
        first, *ways = right.split()
        ways = [None if d == "-" else int(d) for d in ways]
        out.setdefault(date, []).append((np.cumsum([int(n) for n in numbers]), int(first), ways))
    return out


def load(path, eps=EPS):
    tracks = read(path)
    return [encounter(tracks[date], eps) for date in DATES]


# ---------------------------------------------------------------- pairs, gaps in direction, phase


@njit(cache=True)
def hearing(t, off, move, eps):
    """Whom does each track hear once the others are moved by so many bins?"""
    n, h_off, who = len(off) - 1, [0], [0 for _ in range(0)]
    for b in range(n):
        for a in range(n):
            first, last = t[off[a]] + BIN * move, t[off[a + 1] - 1] + BIN * move
            if a != b and first < t[off[b + 1] - 1] - eps and last > t[off[b]] + eps:
                who.append(a)
        h_off.append(len(who))
    return np.array(h_off), np.array(who)


def heard(e, move, eps=EPS):
    return Heard(*hearing(e.clicks.t, e.clicks.off, move, eps))


@njit(cache=True)
def gap(ways, a, b, w, move):
    """Gap in direction (ms) between A, once moved, and B in minute w of B. -1 if they share no bin."""
    total, n = 0.0, 0
    for i in range(BINS * w, BINS * w + BINS):
        ib, ia = i - ways.first[b], i - move - ways.first[a]
        if 0 <= ib < ways.off[b + 1] - ways.off[b] and 0 <= ia < ways.off[a + 1] - ways.off[a]:
            d = ways.way[ways.off[a] + ia] - ways.way[ways.off[b] + ib]
            if not np.isnan(d):
                total += d
                n += 1
    return abs(total / n) if n else -1.0


@njit(cache=True)
def last_click(t, lo, hi, s):
    """Index of the last click at or before s among clicks lo to hi - 1, or lo - 1."""
    while lo < hi:
        mid = (lo + hi) // 2
        if t[mid] <= s:
            lo = mid + 1
        else:
            hi = mid
    return lo - 1


@njit(cache=True)
def phase(x, a, s, eps):
    """Phase of track a at time s, NaN if it has none."""
    j = last_click(x.t, x.off[a], x.off[a + 1], s + eps)
    if j < x.off[a] or not x.ok[j]:
        return np.nan
    return 2 * np.pi * (s - x.t[j]) / (x.t[j + 1] - x.t[j])


@njit(cache=True)
def distance(x, a, s):
    """From s to the nearest click of track a."""
    j = last_click(x.t, x.off[a], x.off[a + 1], s)
    before = s - x.t[j] if j >= x.off[a] else np.inf
    return min(before, x.t[j + 1] - s if j + 1 < x.off[a + 1] else np.inf)


# ---------------------------------------------------------------- the score


@njit(cache=True)
def used(clicks, a, t, minutes, j, move, eps):
    """Changes of minute j of B (whose clicks are t) that the score uses with whale a."""
    out = [0 for _ in range(0)]
    for i in range(minutes.lo[j], minutes.hi[j]):
        k = minutes.k[i]
        keep = not np.isnan(phase(clicks, a, t[k] - BIN * move, eps))
        for step in (-1, 0, 1):
            keep = keep and distance(clicks, a, t[k + step] - BIN * move) > COINCIDE + eps
        if keep:
            out.append(i)
    return np.array(out)


@njit(cache=True)
def centred(p):
    c, s = np.cos(p), np.sin(p)
    return c - c.mean(), s - s.mean()


@njit(cache=True)
def information(c, s):
    """I: the sum of all P_ij squared."""
    return (c * c).sum() ** 2 + 2 * (c * s).sum() ** 2 + (s * s).sum() ** 2


@njit(cache=True)
def score(clicks, ways, hear, t, minutes, move, eps, source, told):
    """One row per pair-minute: B, minute, A, gap, changes used, S / u^2, I / u^4, and for g = 0 to 6 the sum of P_ij / u^2
    over changes g clicks apart. The usual score has told = -1. With a delay in told, A's phase comes from the source copy
    that much earlier (section 7, "told the delay")."""
    out = []
    for b in range(len(hear.off) - 1):
        for h in range(hear.off[b], hear.off[b + 1]):
            a = hear.who[h]
            for j in range(minutes.off[b], minutes.off[b + 1]):
                apart = gap(ways, a, b, minutes.w[j], move)
                if apart < APART - eps:
                    continue
                i = used(clicks, a, t, minutes, j, move, eps)
                x, late = (clicks, 0.0) if told < 0 else (source, told)
                p = np.array([phase(x, a, t[k] - BIN * move - late, eps) for k in minutes.k[i]])
                i, p = i[~np.isnan(p)], p[~np.isnan(p)]
                if len(i) < ENOUGH:
                    continue
                c, s = centred(p)
                k, e, u = minutes.k[i], minutes.e[i], minutes.u[j]
                row = np.zeros(7 + LAGS + 1)
                row[0], row[1], row[2], row[3], row[4] = b, minutes.w[j], a, apart, len(i)
                row[5] = ((c * e).sum() ** 2 + (s * e).sum() ** 2) / u**2
                row[6] = information(c, s) / u**4
                for m in range(len(i)):
                    for n in range(m, len(i)):
                        g = k[n] - k[m]
                        if g > LAGS:
                            break
                        row[7 + g] += (1 if m == n else 2) * (c[m] * c[n] + s[m] * s[n]) / u**2
                out.append(row)
    table = np.zeros((len(out), 7 + LAGS + 1))
    for m in range(len(out)):
        table[m] = out[m]
    return table


def nearest(rows, eps=EPS):
    """Of each minute of B only the row with the smallest gap; of equal gaps the first A in the file."""
    if not len(rows):
        return rows
    _, minute = np.unique(rows[:, 0] * 1e6 + rows[:, 1], return_inverse=True)
    least = np.full(minute.max() + 1, np.inf)
    np.minimum.at(least, minute, rows[:, 3])
    close = np.flatnonzero(rows[:, 3] <= least[minute] + eps)
    close = close[np.lexsort((rows[close, 2], minute[close]))]
    return rows[close[np.unique(minute[close], return_index=True)[1]]]


def beats(tables, rs):
    """Beat in ms squared: pooled, then by encounter."""
    sums = np.array([[(x[:, 5] - x[:, 7:] @ r).sum(), x[:, 6].sum()] for x, r in zip(tables, rs, strict=True)])
    up, down = np.vstack([sums.sum(0), sums]).T
    return np.divide(2 * up, down, out=np.full(len(up), np.nan), where=down > 0)
