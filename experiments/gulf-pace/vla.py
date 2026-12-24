"""Clicks and their angle of arrival on the four-hydrophone vertical arrays (SHRU) of the Gulf of Mexico programme."""
import numpy as np
import soundfile as sf
from numba import njit
from scipy.fft import ifft, rfft, rfftfreq

FS, C = 9766.0, 1500.0
Z = np.array([175.0, 200.0, 250.0, 275.0])                 # depths of the hydrophones (m)
BAND = 1800.0, 4600.0
GRID = np.arange(-1, 1.0001, 0.005)                        # sine of the angle, + means from above
BEND = np.arange(9) * 8 / (75.0 ** 2 / 2 / C * FS)          # 1 / range from 0 to 1 / 286 m


def delays(sine, bend):
    """Samples after the hydrophone at 200 m. A sound from above comes later to a deeper hydrophone, one from close by bends"""
    d = Z - Z[1]
    sine, bend = np.broadcast_arrays(np.asarray(sine, float)[..., None], np.asarray(bend, float)[..., None])
    far = d * sine + d * d * (1 - sine ** 2) * bend / 2
    r = 1 / np.maximum(bend, 1e-9)
    near = np.sqrt(np.maximum(r * r * (1 - sine ** 2) + (r * sine + d) ** 2, 0)) - r
    return np.where(bend < 1e-6, far, near) / C * FS


DELAY = delays(np.repeat(GRID, len(BEND)), np.tile(BEND, len(GRID)))


def envelope(x, size=16384, pad=512):
    """Hilbert envelope between 1.8 and 4.6 kHz of one hydrophone, piece by piece"""
    n, hop = len(x), size - 2 * pad
    m = -(-n // hop)
    y = np.zeros(m * hop + 2 * pad, np.float32)
    y[pad:pad + n] = x
    f = rfftfreq(size, 1 / FS)
    w = (np.clip((f - BAND[0] + 150) / 300, 0, 1) * np.clip((BAND[1] + 100 - f) / 200, 0, 1)).astype(np.float32) * 2
    s = rfft(np.lib.stride_tricks.sliding_window_view(y, size)[::hop][:m], axis=1) * w
    z = np.zeros((m, size), np.complex64)
    z[:, :s.shape[1]] = s
    return np.abs(ifft(z, axis=1, overwrite_x=True)[:, pad:pad + hop]).ravel()[:n]


@njit(cache=True)
def pick(e, thr, mind):
    out = []
    i, n = 1, len(e) - 1
    while i < n:
        if e[i] > thr[i // 9766] and e[i] >= e[i - 1] and e[i] > e[i + 1]:
            j = i
            for k in range(i + 1, min(n, i + mind)):
                if e[k] > e[j]:
                    j = k
            out.append(j)
            i = j + mind
        else:
            i += 1
    return np.array(out)


@njit(cache=True)
def sweep(e, noise, pk, delay, tol):
    """For every click of the hydrophone at 200 m the angle at which the weakest of the other three is strongest"""
    m, g = len(pk), len(delay)
    best, score, lev = np.zeros(m, np.int64), np.zeros(m, np.float32), np.zeros((m, 4), np.float32)
    n = len(e)
    for q in range(m):
        p = pk[q]
        s = p // 9766
        if p < 1000 or p > n - 1000:
            continue
        for a in range(g):
            low, tot = 1e9, 0.0
            for c in range(4):
                if c == 1:
                    continue
                k = p + int(round(delay[a, c]))
                v = 0.0
                for r in range(k - tol, k + tol + 1):
                    if e[r, c] > v:
                        v = e[r, c]
                v /= noise[s, c]
                low = min(low, v)
                tot += np.log(v + 1e-9)
            z = np.log(low + 1e-9) + 0.3 * tot - 0.05 * (a % 9)              # a straight wave unless a bent one fits clearly better
            if a == 0 or z > score[q]:
                score[q], best[q] = z, a
        for c in range(4):
            k = p + int(round(delay[best[q], c]))
            v = 0.0
            for r in range(k - tol, k + tol + 1):
                if e[r, c] > v:
                    v = e[r, c]
            lev[q, c] = v / noise[s, c]
    return best, score, lev


def peak(e, k, tol):
    """Position of the strongest value near k, between samples"""
    a = np.arange(-tol, tol + 1)
    w = e[np.clip(k[:, None] + a, 1, len(e) - 2)]
    m = np.clip(k + a[w.argmax(1)], 1, len(e) - 2)
    l, c, r = np.log(e[m - 1] + 1e-12), np.log(e[m] + 1e-12), np.log(e[m + 1] + 1e-12)
    return m + np.clip(0.5 * (l - r) / np.minimum(l - 2 * c + r, -1e-6), -0.5, 0.5)


def clicks(x, thr=6.0):
    """time (s), arrivals at the other three hydrophones after it (samples), sine of the angle, bend (1/m), level over noise at each hydrophone"""
    n = len(x) // 9766 * 9766
    e = np.empty((n, 4), np.float32)
    noise = np.full((n // 9766, 4), np.nan, np.float32)
    for c in (1, 0, 2, 3):                                                    # the other three only if the hydrophone at 200 m has something
        e[:, c] = envelope(x[:n, c])
        noise[:, c] = np.maximum(np.median(e[:, c].reshape(-1, 9766)[:, ::5], 1), 1e-7)
        if c == 1:
            pk = pick(e[:, 1], noise[:, 1] * thr, int(0.006 * FS))
            if not len(pk):
                return np.zeros((0, 14), np.float32), noise
    b, s, lev = sweep(e, noise, pk, DELAY, 4)
    ok = lev.min(1) > thr * 0.5
    pk, b, lev = pk[ok], b[ok], lev[ok]
    t = peak(e[:, 1], pk, 0)
    lag = np.column_stack([peak(e[:, c], pk + np.round(DELAY[b, c]).astype(int), 4) - t for c in (0, 2, 3)]) if len(pk) else np.zeros((0, 3))
    return np.column_stack([t / FS, lag, GRID[b // len(BEND)], BEND[b % len(BEND)], lev, colour(x, pk, pk + np.round(DELAY[b, 0]).astype(int))]), noise


BANDS = (1000, 2000), (2000, 3000), (3000, 4000), (4000, 4700)
WIN = np.hanning(98)[1:-1].astype(np.float32)


def colour(x, p, q):
    """Energy of a click in four bands above the usual energy of the minute (dB), mean of the hydrophones at 200 and 175 m, 10 ms"""
    if not len(p):
        return np.zeros((0, 4))
    f = rfftfreq(len(WIN), 1 / FS)
    m = np.array([(f >= a) & (f < b) for a, b in BANDS], float)
    a = np.arange(len(WIN)) - len(WIN) // 2
    power = lambda y, k: (abs(rfft((y[np.clip(k[:, None] + a, 0, len(y) - 1)] * WIN).astype(np.float32), axis=1)) ** 2) @ m.T
    quiet = np.linspace(200, len(x) - 200, 400).astype(int)
    z = [power(x[:, c], k) / (np.median(power(x[:, c], quiet), 0) + 1e-20) for c, k in ((1, p), (0, q))]
    return 10 * np.log10((z[0] + z[1]) / 2 + 1e-9)


def solve(d):
    """Sine of the angle and 1 / range from the three delays by least squares, and what is left (samples)"""
    from scipy.optimize import least_squares
    out = np.zeros((len(d), 3))
    for i, r in enumerate(d):
        f = lambda p: delays(p[0], abs(p[1]) / 1000)[[0, 2, 3]] - r[1:4]
        q = least_squares(f, [r[4], r[5] * 1000], loss="soft_l1", bounds=([-1, 0], [1, 10]) if 0 < r[5] < 0.01 else (-np.inf, np.inf))
        out[i] = q.x[0], abs(q.x[1]) / 1000, np.sqrt(np.mean(f(q.x) ** 2))
    return out


def read(path, begin, seconds):
    """Some files hold a broken frame. What cannot be read stays silent and counts as a gap"""
    n, out = int(seconds * FS), None
    for piece in (seconds, 5):
        out = np.zeros((n, 4), np.float32)
        try:
            for a in range(0, seconds, piece):
                k = int(a * FS)
                try:
                    with sf.SoundFile(path) as f:
                        f.seek(int(begin * FS) + k)
                        x = f.read(min(int(piece * FS), n - k), dtype="float32", always_2d=True)
                    out[k:k + len(x)] = x
                except sf.LibsndfileError:
                    if piece == seconds:
                        raise
            return out
        except sf.LibsndfileError:
            continue
    return out
