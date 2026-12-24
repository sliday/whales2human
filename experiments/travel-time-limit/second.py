"""A second program for the planted sets of section 6, with other arithmetic. Imports nothing from the first one.

Recorded clicks and directions stay whole numbers (10 us and 0.05 us). A pushed click is its recorded whole number plus an
offset. A is moved forward instead of B back. The score uses the full matrix P. Slow, only for check_shared.py.
"""

import numpy as np
from numba import njit

SECOND, MS = 100_000, 20_000  # units per second and per ms
TIE = 1e-4  # 1e-9 s in units of 10 us


def medians(x):
    """Median of intervals k - 5 to k + 5 for every k."""
    padded = np.concatenate([np.full(5, np.nan), x, np.full(5, np.nan)])
    return np.nanmedian(np.lib.stride_tricks.sliding_window_view(padded, 11), axis=1)


def paced(m):
    return (m > 0.3 * SECOND + TIE) & (m < 2 * SECOND - TIE)


def filled(n):
    """Whole-number time, offset and regularity of every click of the filled copy."""
    x = np.diff(n)
    m = medians(x.astype(float))
    ok = (np.abs(x - m) / m < 0.25 - 1e-9) & paced(m)
    ratio = x / m
    half = np.abs(ratio % 1 - 0.5) <= 1e-9
    cut = np.where(half, 2 * np.rint(ratio / 2), np.rint(ratio)).astype(int)
    fits = np.abs(ratio - cut) < (0.15 - 1e-9) * cut
    cut = np.where(~ok & paced(m) & (cut >= 2) & (cut <= 6) & fits, cut, 1)
    base, late = np.repeat(n[:-1], cut), [np.arange(c) * w / c for c, w in zip(cut, x, strict=True)]
    good = np.repeat(ok | (cut > 1), cut)
    return np.append(base, n[-1]), np.append(np.concatenate(late), 0.0), np.append(good, False)


def minutes(n, d):
    """Counted minutes of a track with clicks n + d: number, clicks, e, u in ms."""
    x = np.diff(n) + np.diff(d)
    m = medians(x)
    ok = (np.abs(x - m) / m < 0.25 - 1e-9) & paced(m)
    k = np.flatnonzero(ok[1:] & ok[:-1]) + 1
    w = np.floor((n[k] + d[k] + TIE) / (60 * SECOND)).astype(int)
    out = []
    for one in np.unique(w):
        at = k[w == one]
        change = np.log(x[at]) - np.log(x[at - 1])
        change = change - np.median(change)
        v = 1.4826 * np.median(np.abs(change))
        if len(at) >= 15 and v > 0.004:
            out.append((int(one), at, np.clip(change / v, -4, 4), v * np.median(x[at]) / 100))
    return out


def memory(every):
    top, n = np.zeros(7), np.zeros(7)
    for _, k, e, _ in every:
        lag = k[None, :] - k[:, None]
        for g in range(7):
            top[g] += np.outer(e, e)[lag == g].sum()
            n[g] += (lag == g).sum()
    return top / n


def gaps(A, B, move, n_minutes):
    """Sum of the differences in direction and number of shared bins, by minute of B."""
    total, n = np.zeros(n_minutes, int), np.zeros(n_minutes, int)
    lo, hi = max(A["bin"] + move, B["bin"]), min(A["bin"] + move + len(A["way"]), B["bin"] + len(B["way"]))
    if lo < hi:
        a, b = A["way"][lo - move - A["bin"] : hi - move - A["bin"]], B["way"][lo - B["bin"] : hi - B["bin"]]
        both = A["has"][lo - move - A["bin"] : hi - move - A["bin"]] & B["has"][lo - B["bin"] : hi - B["bin"]]
        np.add.at(total, (np.arange(lo, hi) // 6)[both], (a - b)[both])
        np.add.at(n, (np.arange(lo, hi) // 6)[both], 1)
    return np.where(n > 0, np.abs(total) / np.maximum(n, 1), -1.0)  # in 0.05 us


def wide(g):
    return g >= 0.5 * MS - 1e-9 * MS


@njit(cache=True)
def pushed(n, sources, shift, waves, by, size):
    """Offsets of B's clicks. sources: whole number, offset and regularity of each whale's clicks, already chosen."""
    d, last = np.zeros(len(n)), np.zeros(len(sources), np.int64) - 1
    for k in range(len(n) - 1):
        total = 0.0
        for h, (a, late, ok) in enumerate(sources):
            j = last[h]
            while j + 1 < len(a) and (a[j + 1] - n[k] + shift) + late[j + 1] <= d[k] + TIE:
                j += 1
            while j >= 0 and (a[j] - n[k] + shift) + late[j] > d[k] + TIE:
                j -= 1
            last[h] = j
            if j >= 0 and ok[j] and (by[k] == -1 or by[k] == h):
                since = (n[k] - a[j] - shift) + d[k] - late[j]
                turn = 2 * np.pi * since / ((a[j + 1] - a[j]) + (late[j + 1] - late[j]))
                total += np.cos(turn + waves[h, 0] + waves[h, 1] * (n[k] + d[k]) / 100_000)
        d[k + 1] = d[k] + 100 * size * total
    return d


def used(A, n, d, k, shift):
    """Phase of A at B's clicks k, NaN where section 3 leaves the change out."""
    a = A["n"]
    j = np.searchsorted(a, n[k] + d[k] - shift + TIE, "right") - 1
    inside = (j >= 0) & (j < len(a) - 1)
    j = np.where(inside, j, 0)
    p = 2 * np.pi * ((n[k] - a[j] - shift) + d[k]) / (a[j + 1] - a[j])
    p[~(inside & A["ok"][j])] = np.nan
    for step in (-1, 0, 1):
        q = k + step
        right = np.clip(np.searchsorted(a, n[q] + d[q] - shift), 1, len(a) - 1)
        near = np.minimum(*(np.abs((n[q] - a[i] - shift) + d[q]) for i in (right - 1, right)))
        p[near <= 0.015 * SECOND + TIE] = np.nan
    return p


def prepare(tracks):
    """From beat.read's whole numbers: one dictionary per track."""
    out = []
    for n, first, ways in tracks:
        n = np.asarray(n, np.int64)
        x = np.diff(n)
        m = medians(x.astype(float))
        out.append({
            "n": n, "bin": first, "has": np.array([z is not None for z in ways]),
            "way": np.array([z or 0 for z in ways], int), "source": filled(n),
            "ok": (np.abs(x - m) / m < 0.25 - 1e-9) & paced(m),
        })  # fmt: skip
    return out


def one_encounter(tracks, move, rng, size, delay, nearest):
    """Rows of S - E over u^2 and I over u^4, with the gap and the minute they belong to."""
    shift, new, meets = move * 10 * SECOND, [], []
    for B in tracks:
        n = B["n"]
        who = [
            A for A in tracks if A is not B and A["n"][0] + shift < n[-1] and A["n"][-1] + shift > n[0]
        ]  # whole numbers, so touching is exact
        waves = 2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (len(who), 2))
        last = max(n[-1] // (60 * SECOND), (B["bin"] + len(B["way"])) // 6) + 2
        apart = np.array([gaps(A, B, move, last) for A in who]).reshape(len(who), last)
        by = np.full(len(n), -1)
        if nearest and who:
            counts = np.where(wide(apart), apart, np.inf)
            least = counts.min(0)
            best = np.argmax(counts <= least + 1e-9 * MS, axis=0)
            by = np.where(np.isfinite(least), best, -2)[n // (60 * SECOND)]
        d = np.zeros(len(n))
        if who:
            d = pushed(n, [A["source"] for A in who], shift + int(delay * SECOND), waves, by, size)
        new.append((d, minutes(n, d)))
        meets.append((who, apart))
    r = memory([m for _, every in new for m in every])
    rows = []
    for b, (B, (d, every), (who, apart)) in enumerate(zip(tracks, new, meets, strict=True)):
        for w, k, e, u in every:
            for h, A in enumerate(who):
                if w >= apart.shape[1] or not wide(apart[h, w]):
                    continue
                p = used(A, B["n"], d, k, shift)
                good = ~np.isnan(p)
                if good.sum() < 15:
                    continue
                X = np.column_stack([np.cos(p[good]), np.sin(p[good])])
                X -= X.mean(0)
                P, lag = X @ X.T, np.abs(np.subtract.outer(k[good], k[good]))
                expected = (P * np.append(r, 0)[np.minimum(lag, 7)]).sum()
                rows.append((b, w, apart[h, w], (e[good] @ P @ e[good] - expected) / u**2, (P**2).sum() / u**4))
    return rows


def one_set(encounters, seed, size, delay, nearest):
    """Moves, pooled beat and nearest-only beat, both with r recomputed."""
    rng = np.random.default_rng(seed)
    moves = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in encounters]
    every, near = [], []
    for tracks, move in zip(encounters, moves, strict=True):
        rows = one_encounter(tracks, move, rng, size, delay, nearest)
        every += rows
        best = {}
        for row in rows:  # in file order, so a tie leaves the first
            least = min((r[2] for r in best.get(row[:2], [])), default=np.inf)
            if row[2] <= least + 1e-9 * MS:
                best[row[:2]] = [r for r in best.get(row[:2], []) if r[2] <= row[2] + 1e-9 * MS] + [row]
        near += [rows[0] for rows in best.values()]
    return moves, *(2 * sum(r[3] for r in x) / sum(r[4] for r in x) for x in (every, near))
