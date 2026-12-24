"""Sections 1, 2 and 3 of plan-outside.md: reading, intervals, minutes, pairs, score."""
import hashlib
import math
import re

import numpy as np
from numba import njit

TOL = 1e-9
EDGE = 1e-11            # "on the edge": this close to a cut line that already includes TOL
SHA = "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
DATES = ("0716", "0918", "1028")
TRACKS = (705, 837, 2020)
MINUTES = (560, 523, 1167)


# ---------- section 1 ----------
def read(path, check=True):
    """Return three encounters (July, September, October), tracks in file order."""
    raw = open(path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    if check and sha != SHA:
        raise SystemExit(f"wrong checksum {sha}")
    enc = [[], [], []]
    for no, line in enumerate(raw.decode().splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        left, sep, right = line.partition("|")
        if not sep:
            raise SystemExit(f"line {no}: no '|'")
        lt = re.split(r"[\s,;]+", left.strip(" \t,;"))
        rt = re.split(r"[\s,;]+", right.strip(" \t,;"))
        day = re.sub(r"\D", "", lt[0])
        hit = [i for i, d in enumerate(DATES) if day.endswith(d)]
        if len(hit) != 1:
            raise SystemExit(f"line {no}: unknown date {lt[0]!r}")
        steps = np.array([int(q) for q in lt[2:]], dtype=np.int64)
        if len(steps) > 1 and steps[1:].min() <= 0:
            raise SystemExit(f"line {no}: a step of zero or less")
        d = np.array([np.nan if q == "-" else int(q) / 20000 for q in rt[1:]], dtype=float)
        enc[hit[0]].append((lt[1], np.cumsum(steps), int(rt[0]), d))
    return [Encounter(e) for e in enc], sha


class Encounter:
    def __init__(self, tracks):
        self.n = len(tracks)
        self.names = [q[0] for q in tracks]
        self.off = np.concatenate([[0], np.cumsum([len(q[1]) for q in tracks])]).astype(np.int64)
        ticks = np.concatenate([q[1] for q in tracks]) if tracks else np.zeros(0, np.int64)
        self.t = ticks / 100000.0
        # x[k] is the interval that starts at click k; NaN at the last click of a track
        self.x = np.full(len(ticks), np.nan)
        for i in range(self.n):
            a, b = self.off[i], self.off[i + 1]
            self.x[a:b - 1] = np.diff(ticks[a:b]) / 100000.0
        self.b0 = np.array([q[2] for q in tracks], dtype=np.int64)
        self.doff = np.concatenate([[0], np.cumsum([len(q[3]) for q in tracks])]).astype(np.int64)
        self.d = np.concatenate([q[3] for q in tracks]) if tracks else np.zeros(0)
        self.m, self.reg = regular(self.off, self.x)
        self.first = self.t[self.off[:-1]]
        self.last = self.t[self.off[1:] - 1]
        self.foff, self.ft, self.fx, self.freg, self.nfill = fill(self.off, self.t, self.x, self.m, self.reg)


# ---------- section 2, one whale ----------
@njit(cache=True)
def regular(off, x):
    """Running median over k-5..k+5 and the regular flag, for every interval."""
    m = np.full(len(x), np.nan)
    reg = np.zeros(len(x), np.bool_)
    for i in range(len(off) - 1):
        a, z = off[i], off[i + 1] - 1            # intervals a .. z-1
        for k in range(a, z):
            m[k] = np.median(x[max(a, k - 5):min(z, k + 6)])
            reg[k] = abs(x[k] / m[k] - 1) < 0.25 - TOL and 0.3 + TOL < m[k] < 2 - TOL
    return m, reg


@njit(cache=True)
def half_even(q):
    lo = math.floor(q)
    if abs(q - lo - 0.5) <= TOL:
        return int(lo) if int(lo) % 2 == 0 else int(lo) + 1
    return int(math.floor(q + 0.5))


@njit(cache=True)
def fill(off, t, x, m, reg):
    """Section 3. nfill[k] is n for a filled interval, else 0."""
    nfill = np.zeros(len(x), np.int64)
    for k in range(len(x)):
        if np.isnan(x[k]) or reg[k]:
            continue
        n = half_even(x[k] / m[k])
        if 2 <= n <= 6 and abs(x[k] / (n * m[k]) - 1) < 0.15 - TOL and 0.3 + TOL < m[k] < 2 - TOL:
            nfill[k] = n
    size = len(x) + int(np.sum(np.maximum(nfill - 1, 0)))
    ft, fx, fr = np.empty(size), np.empty(size), np.zeros(size, np.bool_)
    foff = np.zeros(len(off), np.int64)
    p = 0
    for i in range(len(off) - 1):
        for k in range(off[i], off[i + 1]):
            parts = max(1, nfill[k])
            for j in range(parts):
                ft[p] = t[k] + j * x[k] / parts if j else t[k]   # x is NaN at the last click
                fx[p] = x[k] / parts
                fr[p] = reg[k] or nfill[k] > 0
                p += 1
        foff[i + 1] = p
    return foff, ft, fx, fr, nfill


@njit(cache=True)
def minutes(off, t, x, reg):
    """Changes and counted minutes.
    Returns per minute: whale, minute, start, end (into the change list), v, u;
    per change: click index, e."""
    n = len(t)
    click, e = np.empty(n, np.int64), np.empty(n)
    whale, wmin = np.empty(n, np.int64), np.empty(n, np.int64)
    lo, hi = np.empty(n, np.int64), np.empty(n, np.int64)
    vv, uu = np.empty(n), np.empty(n)
    nm = nc = 0
    for i in range(len(off) - 1):
        a, z = off[i], off[i + 1]
        ks = np.array([k for k in range(a + 1, z - 1) if reg[k - 1] and reg[k]], dtype=np.int64)
        ws = np.floor((t[ks] + TOL) / 60).astype(np.int64)
        order = np.argsort(ws, kind="mergesort")     # stable: a rebuilt click can go back over a minute's edge
        p = 0
        while p < len(ks):
            w = ws[order[p]]
            start = nc
            while p < len(ks) and ws[order[p]] == w:
                k = ks[order[p]]
                click[nc] = k
                e[nc] = math.log(x[k] / x[k - 1])
                nc += 1
                p += 1
            if nc - start < 15:
                nc = start
                continue
            mid = np.median(e[start:nc])
            v = 1.4826 * np.median(np.abs(e[start:nc] - mid))
            if not v > 0.004:
                nc = start
                continue
            for q in range(start, nc):
                e[q] = min(4.0, max(-4.0, (e[q] - mid) / v))
            whale[nm], wmin[nm], lo[nm], hi[nm], vv[nm] = i, w, start, nc, v
            uu[nm] = 1000 * v * np.median(x[click[start:nc]])
            nm += 1
    return whale[:nm], wmin[:nm], lo[:nm], hi[:nm], vv[:nm], uu[:nm], click[:nc], e[:nc]


@njit(cache=True)
def echo(lo, hi, click, e):
    """r(0..6) of one encounter, with the number of pairs behind each value."""
    s, c = np.zeros(7), np.zeros(7)
    for q in range(len(lo)):
        for i in range(lo[q], hi[q]):
            for j in range(i, hi[q]):
                g = click[j] - click[i]
                if g > 6:
                    break
                s[g] += e[i] * e[j]
                c[g] += 1
    r = np.zeros(7)
    for g in range(7):
        if c[g] > 0:
            r[g] = s[g] / c[g]
    return r, c


# ---------- section 2, two whales, one of them moved ----------
@njit(cache=True)
def hears(first, last, A, B, M):
    return A != B and first[A] + 10 * M < last[B] - TOL and last[A] + 10 * M > first[B] + TOL


@njit(cache=True)
def gap(b0, doff, d, A, B, w, M):
    """Gap in direction (ms) in minute w of B, NaN if no common bin."""
    tot, cnt = 0.0, 0
    for b in range(6 * w, 6 * w + 6):
        p, q = b - b0[B], b - M - b0[A]
        if p < 0 or q < 0 or p >= doff[B + 1] - doff[B] or q >= doff[A + 1] - doff[A]:
            continue
        z = d[doff[A] + q] - d[doff[B] + p]
        if not np.isnan(z):
            tot += z
            cnt += 1
    return abs(tot / cnt) if cnt else np.nan


@njit(cache=True)
def last_at(t, a, z, s):
    """Index of the last click of t[a:z] at or before s (with the tie rule), a-1 if none."""
    s = s + TOL
    lo, hi = a, z
    while lo < hi:
        mid = (lo + hi) // 2
        if t[mid] <= s:
            lo = mid + 1
        else:
            hi = mid
    return lo - 1


@njit(cache=True)
def phase(t, x, reg, a, z, s):
    j = last_at(t, a, z, s)
    if j < a or j >= z - 1 or not reg[j]:
        return np.nan
    return 2 * math.pi * (s - t[j]) / x[j]


@njit(cache=True)
def nearest_click(t, a, z, s):
    j = last_at(t, a, z, s)
    best = np.inf
    if j >= a:
        best = abs(s - t[j])
    if j + 1 < z:
        best = min(best, abs(t[j + 1] - s))
    return best


@njit(cache=True)
def usable(At, Ax, Areg, a, z, Bt, k, M):
    """Phase of A at B's click k if the click may be used, else NaN."""
    f = phase(At, Ax, Areg, a, z, Bt[k] - 10 * M)
    if np.isnan(f):
        return f
    for j in (k - 1, k, k + 1):
        if not nearest_click(At, a, z, Bt[j] - 10 * M) > 0.015 + TOL:
            return np.nan
    return f


@njit(cache=True)
def score(off, first, last, At, Ax, Areg, b0, doff, d, Bt, mins, r, M):
    """One row per scored pair-minute: B, A, minute, gap, clicks, S, E, I, u, and the whale with
    the smallest gap that counts in this minute, whether or not its pair-minute could be scored."""
    if abs(M) < 12:
        raise ValueError("a move below 2 minutes is not allowed")
    whale, wmin, lo, hi, vv, uu, click, e = mins
    rows, pick = [], []
    c, s, ee = np.empty(len(e) + 1), np.empty(len(e) + 1), np.empty(len(e) + 1)
    kk = np.empty(len(e) + 1, np.int64)
    for q in range(len(whale)):
        B = whale[q]
        begin, low = len(rows), np.inf
        seen = []
        for A in range(len(off) - 1):
            if not hears(first, last, A, B, M):
                continue
            g = gap(b0, doff, d, A, B, wmin[q], M)
            if not g >= 0.5 - TOL:
                continue
            low = min(low, g)
            seen.append((float(A), g))
            n = 0
            for p in range(lo[q], hi[q]):
                f = usable(At, Ax, Areg, off[A], off[A + 1], Bt, click[p], M)
                if not np.isnan(f):
                    c[n], s[n], ee[n], kk[n] = math.cos(f), math.sin(f), e[p], click[p]
                    n += 1
            if n < 15:
                continue
            c[:n] -= np.mean(c[:n])
            s[:n] -= np.mean(s[:n])
            S = np.sum(c[:n] * ee[:n]) ** 2 + np.sum(s[:n] * ee[:n]) ** 2
            I = np.sum(c[:n] ** 2) ** 2 + 2 * np.sum(c[:n] * s[:n]) ** 2 + np.sum(s[:n] ** 2) ** 2
            E = 0.0
            for i in range(n):
                E += r[0] * (c[i] ** 2 + s[i] ** 2)
                for j in range(i + 1, n):
                    h = kk[j] - kk[i]
                    if h > 6:
                        break
                    E += 2 * r[h] * (c[i] * c[j] + s[i] * s[j])
            rows.append((float(B), float(A), float(wmin[q]), g, float(n), S, E, I, uu[q]))
        for A_, g in seen:
            if g <= low + TOL:
                pick.extend([A_] * (len(rows) - begin))
                break
    out = np.empty((len(rows), 10))
    for i in range(len(rows)):
        for j in range(9):
            out[i, j] = rows[i][j]
        out[i, 9] = pick[i]
    return out


def score_encounter(en, M, Bt=None, Bx=None):
    """Score B (rebuilt if Bt is given) against the recorded A moved by M."""
    if Bt is None:
        Bt, Bx, reg = en.t, en.x, en.reg
    else:
        _, reg = regular(en.off, Bx)
    mins = minutes(en.off, Bt, Bx, reg)
    r, _ = echo(mins[2], mins[3], mins[6], mins[7])
    return score(en.off, en.first, en.last, en.t, en.x, en.reg, en.b0, en.doff, en.d, Bt, mins, r, M), mins, r


def beat(rows):
    """2 sum((S - E)/u^2) / sum(I/u^4)."""
    if len(rows) == 0:
        return float("nan")
    S, E, I, u = rows[:, 5], rows[:, 6], rows[:, 7], rows[:, 8]
    return float(2 * np.sum((S - E) / u ** 2) / np.sum(I / u ** 4))


def nearest_rows(rows):
    """For each minute of each B, the first A whose gap is within TOL of the smallest scored gap."""
    keep, i = [], 0
    while i < len(rows):
        j = i
        while j < len(rows) and rows[j, 0] == rows[i, 0] and rows[j, 2] == rows[i, 2]:
            j += 1
        low = rows[i:j, 3].min()
        keep.append(i + int(np.flatnonzero(rows[i:j, 3] <= low + TOL)[0]))
        i = j
    return rows[keep]
