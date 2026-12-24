"""A second click detector, direction finder and tracker for ADEON's four-channel recorders, written from the array's
description only (Ch3 corner, Ch1 up, Ch2 and Ch4 level arms, 0.5 m, 16 kHz). No detection code of adeon_codas.py used.

Clicks: short-time over background energy on each channel, averaged over channels in dB.
Direction: phase-weighted cross-correlation of all six channel pairs, least squares for the slowness vector.
Tracker: density peaks of direction in 20 s windows, linked through time (batch, not click by click).
Time: (1) energy peak of the four channels aligned to the corner; (2) matched filter with the track's own mean envelope.
"""
import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

FS, C, ARM = 16000, 1500.0, 0.5
POS = np.array([[0, 0, ARM], [ARM, 0, 0], [0, 0, 0], [0, ARM, 0]])  # Ch1..Ch4
PAIRS = [(i, j) for i in range(4) for j in range(i + 1, 4)]
D = np.array([POS[i] - POS[j] for i, j in PAIRS])
BAND = (1500, 7000)
ON, EACH = 9.0, 6.0  # dB over background: mean of channels, and the least that three channels must reach
NEAR = 0.004  # s between two energy peaks
HALF = 48  # samples each side for the correlation (3 ms)
UP = 8
RES, SPEED = 0.6, (0.85, 1.15)  # samples rms misfit of the six delays; length of slowness times C
MERGE = 0.025


def bandpass(x):
    sos = signal.butter(4, BAND, "bandpass", fs=FS, output="sos")
    return signal.sosfiltfilt(sos, x, axis=0).astype("f4")


def background(e):
    """Median energy in 1 s blocks, smoothed over 5 blocks, per channel."""
    n = max(1, len(e) // FS)
    m = np.array([np.median(b, 0) for b in np.array_split(e, n)])
    m = signal.medfilt(m, (min(5, n - (n + 1) % 2), 1)) if n >= 5 else m
    at = (np.arange(n) + 0.5) * len(e) / n
    return np.column_stack([np.interp(np.arange(len(e)), at, m[:, k]) for k in range(e.shape[1])])


def delays(y, at):
    """Delay (samples) of each channel pair round each peak, by phase-weighted correlation inside the array's limits."""
    w = np.hanning(2 * HALF + 2)[1:-1]
    seg = y[at[:, None] + np.arange(-HALF, HALF)] * w[None, :, None]
    n = 4 * HALF
    F = np.fft.rfft(seg, n, axis=1)
    f = np.fft.rfftfreq(n, 1 / FS)
    F[:, (f < BAND[0]) | (f > BAND[1])] = 0
    out = np.zeros((len(at), 6))
    for k, (i, j) in enumerate(PAIRS):
        X = F[:, :, i] * np.conj(F[:, :, j])
        X /= np.abs(X) ** 0.5 + 1e-20
        r = np.fft.irfft(X, n * UP, axis=1)
        m = int(np.ceil(np.linalg.norm(D[k]) / C * FS * 1.12 * UP))
        r = np.concatenate([r[:, -m:], r[:, : m + 1]], 1)
        b = np.clip(r.argmax(1), 1, 2 * m - 1)
        q = np.arange(len(b))
        l, c, h = r[q, b - 1], r[q, b], r[q, b + 1]
        s = np.where(np.abs(l - 2 * c + h) > 0, 0.5 * (l - h) / (l - 2 * c + h), 0)
        out[:, k] = (b + np.clip(s, -1, 1) - m) / UP
    return out


def beam(y, at, tau, a, b):
    """Four channels aligned to the corner channel and added, from a before to b after (samples)."""
    n = a + b
    N = n + 32
    seg = y[at[:, None] + np.arange(-a - 16, b + 16)]
    F = np.fft.rfft(seg, axis=1)
    f = np.fft.rfftfreq(N)
    F *= np.exp(2j * np.pi * f[None, :, None] * tau[:, None, :])
    return np.fft.irfft(F.sum(2), N, axis=1)[:, 16:-16]


def detect(x):
    """Rows of time at the corner, level (dB), 1-4.5 over 6.5-7.8 kHz (dB), misfit, unit vector to the source."""
    y = bandpass(x)
    e = uniform_filter1d(y**2, 16, axis=0)
    r = 10 * np.log10(e / np.maximum(background(e), 1e-20) + 1e-9)
    s = r.mean(1)
    k = int(NEAR * FS)
    p = np.flatnonzero((s == maximum_filter1d(s, 2 * k + 1)) & (s > ON))
    p = p[(p > 400) & (p < len(x) - 700)]
    p = p[(maximum_filter1d(r, 13, axis=0)[p] > EACH).sum(1) >= 3]
    out = []
    for q in np.array_split(p, len(p) // 2000 + 1):
        if not len(q):
            continue
        lag = delays(y, q)
        S = np.linalg.lstsq(D, -lag.T * C / FS, rcond=None)[0].T  # slowness times C, points to the source
        miss = np.sqrt(np.mean((lag + S @ D.T * FS / C) ** 2, 1))
        v = np.linalg.norm(S, axis=1)
        ok = (miss < RES) & (v > SPEED[0]) & (v < SPEED[1])
        q, S, miss, v = q[ok], S[ok], miss[ok], v[ok]
        if not len(q):
            continue
        u = S / v[:, None]
        tau = -(S @ POS.T) * FS / C  # arrival after the corner, samples
        g = beam(y, q, tau, 40, 40)
        env = uniform_filter1d(g**2, 8, axis=1)
        b = np.clip(env.argmax(1), 1, 78)
        z = np.arange(len(q))
        l, c, h = np.log(env[z, b - 1] + 1e-30), np.log(env[z, b] + 1e-30), np.log(env[z, b + 1] + 1e-30)
        t = q - 40 + b + np.clip(0.5 * (l - h) / (l - 2 * c + h - 1e-12), -1, 1)
        W = np.abs(np.fft.rfft((x[q[:, None] + np.arange(-32, 96)] * np.hanning(128)[None, :, None]), axis=1)) ** 2
        f = np.fft.rfftfreq(128, 1 / FS)
        W = W.mean(2)
        ratio = 10 * np.log10(W[:, (f >= 1000) & (f <= 4500)].mean(1) / W[:, (f >= 6500) & (f <= 7800)].mean(1))
        out.append(np.column_stack([t / FS, s[q], ratio, miss, u]))
    c = np.concatenate(out) if out else np.empty((0, 7))
    return c[np.argsort(c[:, 0])], y


def merge(c):
    """Of clicks from one direction within 25 ms keep the first that is within 6 dB of the loudest."""
    keep = np.ones(len(c), bool)
    i = 0
    for i in range(len(c)):
        if not keep[i]:
            continue
        j = np.arange(i, np.searchsorted(c[:, 0], c[i, 0] + MERGE))
        j = j[keep[j] & (c[j, 4:] @ c[i, 4:] > np.cos(np.radians(8)))]
        best = j[np.argmax(c[j, 1] >= c[j, 1].max() - 6)]
        keep[j] = False
        keep[best] = True
    return c[keep]


STEP, SPAN, KERNEL, LINK, GATE, LEAST, BLIND = 5.0, 20.0, 2.5, 6.0, 5.0, 8, 15.0


def deg(a, b):
    return np.degrees(np.arccos(np.clip(a @ b.T, -1, 1)))


def track(c):
    """Lists of row numbers, one per whale direction."""
    if len(c) < 18:
        return []
    paths, t, u = [], c[:, 0], c[:, 4:]
    for mid in np.arange(0, t[-1] + STEP, STEP):
        i = np.flatnonzero(np.abs(t - mid) <= SPAN / 2)
        peaks = []
        if len(i) >= LEAST:
            G = np.exp(-0.5 * (deg(u[i], u[i]) / KERNEL) ** 2)
            left = np.ones(len(i), bool)
            while left.any():
                j = np.argmax(np.where(left, G @ left, -1))
                m = u[i][j]
                for _ in range(5):
                    w = np.exp(-0.5 * (deg(u[i], m[None])[:, 0] / KERNEL) ** 2) * left
                    m = w @ u[i]
                    m /= np.linalg.norm(m)
                near = (deg(u[i], m[None])[:, 0] < 2.5 * KERNEL) & left
                if near.sum() < LEAST:
                    break
                peaks.append(m)
                left &= ~near
        live = [p for p in paths if mid - p[-1][0] <= BLIND]
        if peaks and live:
            A = deg(np.array([p[-1][1] for p in live]), np.array(peaks))
            while A.min() < LINK:
                a, b = np.unravel_index(A.argmin(), A.shape)
                live[a].append((mid, peaks[b]))
                peaks[b] = None
                A[a], A[:, b] = 999, 999
        paths += [[(mid, m)] for m in peaks if m is not None]
    if not paths:
        return []
    off = np.full((len(paths), len(t)), 999.0)
    for k, p in enumerate(paths):
        s, m = np.array([q[0] for q in p]), np.array([q[1] for q in p])
        w = np.column_stack([np.interp(t, s, m[:, d]) for d in range(3)])
        w /= np.linalg.norm(w, axis=1)[:, None]
        a = np.degrees(np.arccos(np.clip((w * u).sum(1), -1, 1)))
        off[k] = np.where((t >= s[0] - SPAN / 2) & (t <= s[-1] + SPAN / 2), a, 999)
    who = np.where(off.min(0) < GATE, off.argmin(0), -1)
    return [np.flatnonzero(who == k) for k in range(len(paths)) if (who == k).sum() >= 18]


def refine(c, y, rows):
    """Times of a track by a matched filter: envelope of each aligned click against the track's mean envelope."""
    a, b, reach = 160, 320, 128
    at = np.rint(c[rows, 0] * FS).astype(int)
    ok = (at > a + 200) & (at < len(y) - b - 200)
    out = np.full(len(rows), np.nan)
    if ok.sum() < 5:
        return out
    q = at[ok]
    tau = -(c[rows][ok][:, 4:] @ POS.T) * FS / C
    env = np.sqrt(uniform_filter1d(beam(y, q, tau, a, b) ** 2, 8, axis=1))
    env = env / np.linalg.norm(env, axis=1)[:, None]
    lag = np.zeros(len(q), int)
    z, n = np.arange(len(q)), 2 * env.shape[1]
    for _ in range(4):
        T = np.median(np.array([np.roll(e, -s) for e, s in zip(env, lag)]), 0)
        T = T - T.mean()
        r = np.fft.irfft(np.fft.rfft(env, n, axis=1) * np.conj(np.fft.rfft(T, n)), n, axis=1)
        r = np.concatenate([r[:, -reach:], r[:, : reach + 1]], 1)
        lag = r.argmax(1) - reach
    p = np.clip(lag + reach, 1, 2 * reach - 1)
    l, m, h = r[z, p - 1], r[z, p], r[z, p + 1]
    out[ok] = (q + lag + np.clip(0.5 * (l - h) / (l - 2 * m + h - 1e-12), -1, 1)) / FS
    return out


def run(x):
    """All clicks, and for each track its rows and refined times."""
    c, y = detect(x)
    c = merge(c)
    tr = track(c)
    return c, tr, [refine(c, y, r) for r in tr]


def self_test():
    rng = np.random.default_rng(1)
    n = 60 * FS
    x = rng.normal(size=(n, 4)) * 0.01
    us = np.array([[0.6, 0.0, 0.8], [0.0, 0.8, 0.6]])
    truth = []
    for u, step in zip(us, (0.8, 0.93)):
        t = np.cumsum(step + 0.03 * rng.normal(size=60))
        t = t[t < 58]
        truth.append(t)
        for s in t:
            k = np.arange(int(s * FS) - 60, int(s * FS) + 60)
            for ch in range(4):
                d = k / FS - s + POS[ch] @ u / C
                x[k, ch] += 0.3 * np.exp(-0.5 * (d / 1.5e-4) ** 2) * np.cos(2 * np.pi * 4000 * d)
    c, tr, fine = run(x)
    assert len(tr) == 2, len(tr)
    for r, f in zip(tr, fine):
        m = np.median(c[r, 4:], 0)
        k = int(np.argmax(us @ m))
        assert deg(m[None] / np.linalg.norm(m), us[k : k + 1])[0, 0] < 1
        for v in (c[r, 0], f):
            d = np.array([v[np.abs(v - s).argmin()] - s for s in truth[k]])
            assert (np.abs(d) < 3e-4).mean() > 0.9, d
    print("self-test passed")


if __name__ == "__main__":
    self_test()
