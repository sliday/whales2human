"""Caller depth from the surface echoes of its own codas, and whether it is deeper 10 to 60 s later.

Every constant here is stated in plan.md. Import only; score.py and rehearse.py run it.
"""
import numpy as np
from scipy.signal import butter, sosfiltfilt

DT = .0005                 # bin, s
BINS = 800                 # 400 ms after each click
LO, HI = 40, 780           # echo delays searched: 20 to 390 ms
METRES = .77               # depth per ms of delay, sound at 1,540 m/s, there and back
BACK, NEXT, AHEAD = 30., 10., 60.
LEAST, NEED, TOP, RATE = 4, .7, 15., .5


def rows(x, fs, codas, marks):
    """One contrast row per coda. codas: lists of click times; marks: every marked click of any whale."""
    e = np.abs(sosfiltfilt(butter(4, [5000, 14000], "bandpass", fs=fs, output="sos"), x))
    b = int(round(DT * fs))
    n = len(e) // b
    e = np.log10(np.sqrt((e[: n * b].reshape(n, b) ** 2).mean(1)) + 1e-7)
    out = []
    for clicks in codas:
        view = []
        for t in clicks:
            k = int(t / DT)
            a = max(0, k - 24)
            k = a + int(e[a : k + 24].argmax())
            w = np.full(BINS, np.nan)
            m = min(BINS, n - k)
            w[:m] = e[k : k + m]
            for u in marks:
                q = int(u / DT) - k
                if 60 < q < BINS:
                    w[q - 14 : q + 60] = np.nan
            view.append(w)
        view = np.array(view)
        s = np.full(BINS, np.nan)
        ok = ~np.isnan(view).all(0)
        s[ok] = np.nanmedian(view[:, ok], 0)
        s = np.nan_to_num(np.clip(s - np.nanmedian(s[400:]), -1, 2))
        c = np.zeros(BINS)
        for k in range(20, BINS - 3):
            c[k] = s[k : k + 3].mean() - np.median(s[k - 20 : k - 5])
        out.append(c)
    return np.array(out)


def path(rows, t):
    """Best echo path: mean contrast and delay in ms at each coda. The caller moves at most 2.5 m/s."""
    e = rows[:, LO:HI]
    n, size = e.shape
    s, back = e[0].copy(), np.zeros((n, size), int)
    for i in range(1, n):
        w = int(np.ceil(5. * max(t[i] - t[i - 1], .5) / 1540 / DT)) + 1
        w = min(w, size - 1)
        pad = np.full(size + 2 * w, -9e9)
        pad[w : w + size] = s
        v = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1)
        j = (v - np.abs(np.arange(-w, w + 1)) * 1e-6).argmax(1)
        back[i] = np.clip(np.arange(size) - w + j, 0, size - 1)
        s = e[i] + v[np.arange(size), j]
    k = [int(s.argmax())]
    for i in range(n - 1, 0, -1):
        k.append(int(back[i][k[-1]]))
    return s.max() / n, (np.array(k[::-1]) + LO) * DT * 1000


def chance(rows, t, seed=1):
    """Largest path score in 100 copies whose rows are each rotated by a random delay."""
    g = np.random.default_rng(seed)
    best = -9.
    for _ in range(100):
        r = rows.copy()
        for i in range(len(r)):
            r[i, LO:HI] = np.roll(r[i, LO:HI], g.integers(HI - LO))
        best = max(best, path(r, t)[0])
    return best


def read(t, e, i):
    """State of coda i, then its depth, later rate, earlier rate (m/s, down is positive), score, codas used."""
    later = np.flatnonzero((t >= t[i] + NEXT) & (t <= t[i] + AHEAD))
    if not len(later):
        return "no later coda", None, None, None, None, 0
    k = np.flatnonzero((t >= t[i] - BACK) & (t <= t[i] + AHEAD))
    if len(k) < LEAST:
        return "few codas", None, None, None, None, len(k)
    s, tau = path(e[k], t[k])
    if s < NEED or s <= chance(e[k], t[k]):
        return "no echo", None, None, None, s, len(k)
    d, a = tau * METRES, int(np.flatnonzero(k == i)[0])
    rate = (d[-1] - d[a]) / (t[k[-1]] - t[i])
    before = (d[a] - d[0]) / (t[i] - t[k[0]]) if t[i] - t[k[0]] >= NEXT else None
    if d[a] < TOP:
        return "shallow", d[a], rate, before, s, len(k)
    return ("deeper" if rate >= RATE else "not deeper"), d[a], rate, before, s, len(k)
