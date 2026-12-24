"""Follow several diving sperm whales in 3-D with one four-hydrophone seafloor lander.

Works on the ADEON four-channel recordings (tetrahedral array, 16 kHz). No absolute array orientation is
needed: directions are recovered up to a rotation about the vertical, which leaves ranges, depths and
distances between whales unchanged.

detect()  clicks in the 2-7.6 kHz band with a slowness vector from six hydrophone pairs
fit_array() ellipsoid calibration: every plane wave must have the same speed
fit_up()  vertical direction from direct/echo pairs, which share a vertical plane
whales()  one click train per whale, with range and depth from the direct path and its surface echo
"""

import io
import time
import urllib.request

import numpy as np
from numba import njit
from scipy.signal import butter

FS = 16000
EDGE = 0.589  # nominal hydrophone spacing, m. The scale is absorbed by fit_array().
C = 1500.0  # nominal sound speed, m/s
BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
VERT = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float) * EDGE / (2 * np.sqrt(2))
PAIRS = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
DELTA = np.array([VERT[j] - VERT[i] for i, j in PAIRS])
PINV = np.linalg.pinv(DELTA)
SOS = butter(4, [2000, 7600], "band", fs=FS, output="sos").astype(np.float64)
LOW = butter(4, [1400, 3700], "band", fs=FS, output="sos").astype(np.float64)  # recordings made at 8 kHz
LOW_KHZ = dict(sos=LOW, thr=8.0, h=64)  # detector settings for them, chosen on 2018-2019 recordings thinned to 8 kHz
LOW_TRACK = dict(loose=1.5, snr=9.0)
SLOPES = np.arange(-2.0, 2.01, 0.25) * 1e-3  # drift of the echo delay, s per s
DEPTH = dict(ble=868.0, sav=790.0, wil=460.0, chb=401.0, jax=317.0, hat=291.0, vac=212.0)


def fetch(name, last=None, tries=4):
    head = {"Range": f"bytes=0-{last}"} if last else {}
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(BASE + name, headers=head), timeout=120).read()
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(2**k)


def load(name, seconds=None, size=None):
    """float32 array (4, n). With seconds, only the first part of the file is requested."""
    import soundfile as sf

    last = None
    if seconds:
        head = fetch(name, 41)  # FLAC stream header holds the length
        frames = int.from_bytes(head[21:26], "big") & ((1 << 36) - 1)
        last = int(size * seconds * FS / max(frames, seconds * FS) * 1.4) + 50000
    with sf.SoundFile(io.BytesIO(fetch(name, last))) as f:
        if f.samplerate != FS or f.channels != 4:
            raise ValueError(f"unexpected format {f.samplerate} Hz, {f.channels} channels")
        return f.read(int(seconds * FS) if seconds else -1, dtype="float32").T


def load_low(names, seconds=None, size=None):
    """Four single-channel files at 8 kHz, brought to 16 kHz so that the rest of the code is unchanged."""
    import soundfile as sf
    from scipy.signal import resample_poly

    out = []
    for k, name in enumerate(names):
        last = None
        if seconds:
            frames = int.from_bytes(fetch(name, 41)[21:26], "big") & ((1 << 36) - 1)
            last = int(size[k] * min(1, seconds * FS / 2 / frames) * 1.5) + 50000
        with sf.SoundFile(io.BytesIO(fetch(name, last))) as f:
            if f.samplerate != FS // 2 or f.channels != 1:
                raise ValueError(f"unexpected format {f.samplerate} Hz, {f.channels} channels")
            out.append(f.read(int(seconds * FS / 2) if seconds else -1, dtype="float32"))
    if np.ptp([len(q) for q in out]) > 0:
        raise ValueError(f"channels of unequal length {[len(q) for q in out]}")
    return resample_poly(np.stack(out), 2, 1, axis=1).astype("float32")


@njit(cache=True, fastmath=True)
def _band(x, sos):
    n = x.shape[0]
    y = np.empty(n, np.float32)
    k = sos.shape[0]
    z1 = np.zeros(k)
    z2 = np.zeros(k)
    for i in range(n):
        v = float(x[i])
        for q in range(k):
            o = sos[q, 0] * v + z1[q]
            z1[q] = sos[q, 1] * v - sos[q, 4] * o + z2[q]
            z2[q] = sos[q, 2] * v - sos[q, 5] * o
            v = o
        y[i] = v
    return y


@njit(cache=True, fastmath=True)
def _energy(y, w):
    n = y.shape[1]
    e = np.zeros(n)
    p = np.zeros(n)
    for i in range(n):
        p[i] = y[0, i] ** 2 + y[1, i] ** 2 + y[2, i] ** 2 + y[3, i] ** 2
    s = 0.0
    for i in range(n):
        s += p[i]
        if i >= w:
            s -= p[i - w]
        k = i - w // 2 + 1
        if k >= 0:
            e[k] = max(s, 0.0) / w
    return e


@njit(cache=True)
def _pick(e, nf, thr, mind):
    out = []
    last = -(10**9)
    lastv = 0.0
    for i in range(1, len(e) - 1):
        if e[i] > thr * nf[i // 16000] and e[i] >= e[i - 1] and e[i] > e[i + 1]:
            if i - last < mind:
                if e[i] > lastv:
                    out[-1] = i
                    last = i
                    lastv = e[i]
            else:
                out.append(i)
                last = i
                lastv = e[i]
    return np.array(out, dtype=np.int64)


def quiet(x, sos=SOS):
    """Prescreen on hydrophone 1. True when fewer than six 10 ms blocks exceed the noise by 12 dB."""
    p = np.convolve(_band(x[0], sos) ** 2, np.ones(8, np.float32) / 8, "same")
    nb = len(p) // FS
    c = 0
    nf = np.zeros(nb)
    for k in range(nb):
        q = p[k * FS : (k + 1) * FS]
        nf[k] = np.median(q[::8])
        c += (q.reshape(-1, 160).max(1) > 16 * nf[k]).sum()
    return c < 6, nf * 4


def detect(x, thr=15.0, mind=int(0.008 * FS), h=48, maxlag=9, sos=SOS):
    """Rows: time s, SNR dB, three slowness components x C, noise dB, misclosure samples, lowest pair
    correlation, centroid kHz, energy fraction in 2-4 kHz. Also the noise power per second."""
    y = np.stack([_band(x[c], sos) for c in range(4)])
    e = _energy(y, 8)
    nb = len(e) // FS + 1
    nf = np.array(
        [np.median(e[k * FS : (k + 1) * FS][::8]) if len(e[k * FS : (k + 1) * FS]) > 100 else np.inf for k in range(nb)]
    )
    nf[nf <= 0] = np.inf
    pk = _pick(e, nf, thr, mind)
    pk = pk[(pk > h + maxlag + 2) & (pk <= y.shape[1] - 3 * h // 2)]
    if not len(pk):
        return np.zeros((0, 10)), nf
    n = 2 * h
    seg = y[:, pk[:, None] + np.arange(-h // 2, n - h // 2)[None]] * np.hanning(n).astype("f4")[None, None]
    nfft = 256
    spec = np.fft.rfft(seg, nfft, axis=2)
    en = np.sqrt((seg**2).sum(2))
    tau = np.zeros((len(pk), 6))
    cc = np.zeros((len(pk), 6))
    ang = np.arange(spec.shape[2]) * 2 * np.pi / nfft
    off = np.arange(-16, 17) / 16
    wgt = np.full(len(ang), 2.0)
    wgt[0] = wgt[-1] = 1
    row = np.arange(len(pk))
    for k, (i, j) in enumerate(PAIRS):
        cross = spec[j] * np.conj(spec[i])
        r = np.fft.irfft(cross, nfft, axis=1)
        r = np.concatenate([r[:, -maxlag:], r[:, : maxlag + 1]], 1)
        m0 = r.argmax(1) - maxlag
        rr = (cross * np.exp(1j * ang[None] * m0[:, None]) * wgt[None]) @ np.exp(1j * np.outer(ang, off))
        rr = rr.real / nfft
        m = rr.argmax(1)
        q = np.clip(m, 1, len(off) - 2)
        a, b, d = rr[row, q - 1], rr[row, q], rr[row, q + 1]
        den = a - 2 * b + d
        dl = np.where(np.abs(den) > 1e-20, 0.5 * (a - d) / np.where(den == 0, 1, den), 0).clip(-1, 1)
        tau[:, k] = m0 + off[q] + dl / 16
        cc[:, k] = rr[row, m] / (en[i] * en[j] + 1e-30)
    s = -(tau / FS) @ PINV.T
    res = np.sqrt(((tau / FS + s @ DELTA.T) ** 2).mean(1)) * FS
    snr = 10 * np.log10(e[pk] / nf[pk // FS])
    pw = (np.abs(spec) ** 2).sum(0)
    fq = np.fft.rfftfreq(nfft, 1 / FS)
    g = (fq >= 2000) & (fq <= 7600)
    pw, fq = pw[:, g], fq[g]
    cen = (pw * fq).sum(1) / pw.sum(1)
    low = pw[:, fq < 4000].sum(1) / pw.sum(1)
    out = np.column_stack([pk / FS, snr, s * C, 10 * np.log10(nf[pk // FS]), res, cc.min(1), cen / 1000, low])
    return out, nf


def usable(d):
    """Keep coherent arrivals. The bound on the slowness is wide because the array is not yet calibrated."""
    if not len(d):
        return d
    m = np.linalg.norm(d[:, 2:5], axis=1)
    return d[(d[:, 6] < 0.5) & (m > 0.4) & (m < 1.6) & (d[:, 7] > 0.35)]


# ---------------------------------------------------------------- calibration
def fit_array(tables, per=150, seed=0):
    """T maps raw slowness to unit vectors: the loud clicks of all files must lie on one ellipsoid."""
    rng = np.random.default_rng(seed)
    pts = []
    for d in tables:
        d = d[(d[:, 6] < 0.2) & (d[:, 7] > 0.65) & (d[:, 1] > 18)]
        if len(d) >= 15:
            pts.append(d[rng.permutation(len(d))[:per]][:, 2:5])
    s = np.concatenate(pts).astype(float)
    a = np.column_stack(
        [s[:, 0] ** 2, s[:, 1] ** 2, s[:, 2] ** 2, 2 * s[:, 0] * s[:, 1], 2 * s[:, 0] * s[:, 2], 2 * s[:, 1] * s[:, 2]]
    )
    w = np.ones(len(s))
    for _ in range(60):
        c = np.linalg.lstsq(a * w[:, None], w, rcond=None)[0]
        r = a @ c - 1
        w = 1 / (1 + (r / 0.04) ** 2)
    m = np.array([[c[0], c[3], c[4]], [c[3], c[1], c[5]], [c[4], c[5], c[2]]])
    ev, vec = np.linalg.eigh(m)
    t = np.sqrt(ev)[:, None] * vec.T
    u = s @ t.T
    n = np.linalg.norm(u, axis=1)
    g = abs(n - 1) < 0.08
    u = u[g] / n[g, None]
    q = np.random.default_rng(1).normal(size=(4000, 3))
    q /= np.linalg.norm(q, axis=1)[:, None]
    above = []
    for b in np.array_split(q, 40):                                          # in parts: thousands of files need 19 GB at once
        p = u @ b.T
        above.append((p > -0.05).mean(0) + 0.05 * p.mean(0))
    up = q[np.concatenate(above).argmax()]
    return dict(T=t, up=up, eig=ev, on_ellipsoid=float(g.mean()), files=len(pts), clicks=len(s))


def directions(d, cal, snr=11.8):
    v = d[:, 2:5].astype(float) @ cal["T"].T
    n = np.linalg.norm(v, axis=1)
    g = (abs(n - 1) < 0.12) & (d[:, 1] > snr) & (d[:, 7] > 0.4)
    return d[g], (v / n[:, None])[g]


def azel(u, up):
    a = np.cross(up, [1, 0, 0]) if abs(up[0]) < 0.9 else np.cross(up, [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(up, a)
    return np.degrees(np.arctan2(u @ b, u @ a)), np.degrees(np.arcsin(np.clip(u @ up, -1, 1)))


def fixed_lag_echoes(d, cal, snr=14.0):
    """Unit normals of the planes through direct/echo pairs, found without knowing the vertical."""
    d, u = directions(d, cal, snr)
    if len(d) < 50:
        return np.zeros((0, 3))
    t = d[:, 0].astype(float)
    i, j = _pairs_any(t, u, 1.25, np.cos(np.radians(2.5)))
    if len(i) < 10:
        return np.zeros((0, 3))
    ok = _common_lag(t, u, i, j, 15.0, 0.0035, np.radians(1.2)) >= 5
    n = np.cross(u[i[ok]], u[j[ok]])
    m = np.linalg.norm(n, axis=1)
    g = m > np.sin(np.radians(4))
    return n[g] / m[g, None]


@njit(cache=True)
def _pairs_any(t, u, maxlag, cosmin):
    a = []
    b = []
    for i in range(len(t)):
        j = i + 1
        while j < len(t) and t[j] - t[i] < maxlag:
            if u[i, 0] * u[j, 0] + u[i, 1] * u[j, 1] + u[i, 2] * u[j, 2] < cosmin:
                a.append(i)
                b.append(j)
            j += 1
    return np.array(a, dtype=np.int64), np.array(b, dtype=np.int64)


@njit(cache=True)
def _common_lag(t, u, i, j, win, ltol, dtol):
    m = len(i)
    lag = t[j] - t[i]
    o = np.argsort(lag)
    sup = np.zeros(m, np.int64)
    for a in range(m):
        k = o[a]
        for step in (-1, 1):
            b = a + step
            while 0 <= b < m and abs(lag[o[b]] - lag[k]) < ltol:
                q = o[b]
                if abs(t[i[q]] - t[i[k]]) < win:
                    x = 0.0
                    y = 0.0
                    for z in range(3):
                        x += ((u[j[q], z] - u[i[q], z]) - (u[j[k], z] - u[i[k], z])) ** 2
                        y += (u[i[q], z] - u[i[k], z]) ** 2
                    if x < dtol * dtol and y < 2 * dtol * dtol:
                        sup[k] += 1
                b += step
    return sup


def fit_up(tables, cal, most=80, per=150):
    """Vertical = the direction all direct/echo planes contain. Sign from the horizon estimate."""
    norm = []
    for d in sorted(tables, key=len, reverse=True)[:most]:
        n = fixed_lag_echoes(d, cal)
        if len(n) > 5:
            norm.append(n[np.random.default_rng(0).permutation(len(n))[:per]])
    x = np.concatenate(norm)
    w = np.ones(len(x))
    for _ in range(50):
        _, vec = np.linalg.eigh((x * w[:, None]).T @ x)
        up = vec[:, 0]
        r = x @ up
        w = 1 / (1 + (r / 0.1) ** 2)
    if up @ cal["up"] < 0:
        up = -up
    horizon = float(np.degrees(np.arccos(np.clip(up @ cal["up"], -1, 1))))
    return dict(
        cal,
        up=up,
        planes=len(x),
        off_plane=float(np.degrees(np.arcsin(np.median(abs(r))))),
        horizon_disagreement=horizon,
    )


# ---------------------------------------------------------------- one train per whale
def ad(a):
    return (a + 180) % 360 - 180


@njit(cache=True)
def cand(t, az, el, maxlag, daz, mind):
    n = len(t)
    I = []
    J = []
    for i in range(n):
        j = i + 1
        while j < n and t[j] - t[i] < maxlag:
            if (
                el[j] > el[i] + mind
                and abs((az[j] - az[i] + 180) % 360 - 180) * np.cos(np.radians((el[i] + el[j]) / 2)) < daz
            ):
                I.append(i)
                J.append(j)
            j += 1
    return np.array(I), np.array(J)


@njit(cache=True)
def support(ti, L, azi, eli, elj, SLOPES, win, tol, loose):
    m = len(ti)
    best = np.zeros(m, np.int64)
    bs = np.zeros(m, np.int64)
    ns = len(SLOPES)
    order = np.argsort(ti)
    inv = np.empty(m, np.int64)
    for q in range(m):
        inv[order[q]] = q
    lo = 0
    for q in range(m):
        k = order[q]
        while ti[order[lo]] < ti[k] - win:
            lo += 1
        c = np.zeros(ns, np.int64)
        r = lo
        ce = np.cos(np.radians(eli[k]))
        lastt = np.full(ns, -1.0)
        while r < m and ti[order[r]] <= ti[k] + win:
            p = order[r]
            r += 1
            if ti[p] == ti[k]:
                continue
            dt = ti[p] - ti[k]
            dl = L[p] - L[k]
            if abs(dl) > tol + 0.0021 * abs(dt):
                continue
            if (
                abs((azi[p] - azi[k] + 180) % 360 - 180) * ce > 2.5 * loose
                or abs(eli[p] - eli[k]) > 3.0 * loose
                or abs(elj[p] - elj[k]) > 4.0 * loose
            ):
                continue
            for s in range(ns):
                if abs(dl - SLOPES[s] * dt) < tol and lastt[s] != ti[p]:
                    c[s] += 1
                    lastt[s] = ti[p]
        b = c.argmax()
        best[k] = c[b]
        bs[k] = b
    return best, bs


@njit(cache=True)
def density(t, az, el, win, loose):
    n = len(t)
    c = np.zeros(n, np.int64)
    lo = 0
    for i in range(n):
        while t[lo] < t[i] - win:
            lo += 1
        j = lo
        ce = np.cos(np.radians(el[i]))
        while j < n and t[j] <= t[i] + win:
            if j != i and abs((az[j] - az[i] + 180) % 360 - 180) * ce < 1.5 * loose and abs(el[j] - el[i]) < 2 * loose:
                c[i] += 1
            j += 1
    return c


@njit(cache=True)
def comp(ti, L, azi, eli, elj, sl, gap, tol, sup, loose):
    """union-find in time order: link a pair to earlier pairs whose lag is on its slope"""
    m = len(ti)
    par = np.arange(m)
    o = np.argsort(ti)

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    for q in range(m):
        k = o[q]
        r = q - 1
        cnt = 0
        ce = np.cos(np.radians(eli[k]))
        while r >= 0 and ti[k] - ti[o[r]] <= gap and cnt < 6:
            p = o[r]
            r -= 1
            dt = ti[p] - ti[k]
            dl = L[p] - L[k]
            s = 0.5 * (sl[k] + sl[p])
            if (
                abs(dl - s * dt) < tol + 0.0004 * abs(dt)
                and abs((azi[p] - azi[k] + 180) % 360 - 180) * ce < 2.5 * loose
                and abs(eli[p] - eli[k]) < 3.0 * loose
            ):
                par[f(k)] = f(p)
                cnt += 1
    return np.array([f(a) for a in range(m)])


def runmed(x, k):
    n = len(x)
    h = k // 2
    return np.array([np.median(x[max(0, i - h) : i + h + 1]) for i in range(n)])


def locate(el, lag, H):
    ta = np.tan(np.radians(np.maximum(el, 0.5)))
    lo = np.zeros_like(ta)
    hi = np.full_like(ta, H - 1.0)
    f = lambda d: np.sqrt(((H - d) / ta) ** 2 + (H + d) ** 2) - np.sqrt(((H - d) / ta) ** 2 + (H - d) ** 2) - C * lag
    for _ in range(40):
        m = (lo + hi) / 2
        g = f(m) > 0
        hi = np.where(g, m, hi)
        lo = np.where(g, lo, m)
    d = (lo + hi) / 2
    return (H - d) / ta, d


def whales(d, cal, H, snr=None, minn=30, win=12.0, tol=0.0025):
    snr = snr or cal.get("snr", 11.8)
    loose = cal.get("loose", 1.0)                                            # angular tolerances, wider for the 8 kHz recordings
    d, U = directions(d, cal, snr)
    n = len(d)
    if n < minn:
        return [], None
    t = d[:, 0].astype(float)
    az, el = azel(U, cal['up'])
    I, J = cand(t, az, el, 1.25, 4.0, 1.5)
    echo = np.full(n, -1)
    who = np.full(n, -1)
    if len(I) > 5:
        L = t[J] - t[I]
        s, b = support(t[I], L, az[I], el[I], el[J], SLOPES, win, tol, loose)
        den = density(t, az, el, win, loose)
        g = (s >= 6) & (s >= 0.3 * den[I])
        order = np.argsort(-s)
        order = order[g[order]]
        usedI = np.zeros(n, bool)
        usedJ = np.zeros(n, bool)
        kp = []
        for k in order:
            if usedJ[J[k]] or usedI[I[k]] or usedJ[I[k]] or usedI[J[k]]:
                continue
            usedI[I[k]] = True
            usedJ[J[k]] = True
            kp.append(k)
        kp = np.array(kp, int)
        if len(kp):
            cmpt = comp(t[I[kp]], L[kp], az[I[kp]], el[I[kp]], el[J[kp]], SLOPES[b[kp]], 40.0, 0.004, s[kp], loose)
            echo[J[kp]] = I[kp]
            ids, c = np.unique(cmpt, return_counts=True)
            w = 0
            for q in ids[np.argsort(-c)]:
                m = kp[cmpt == q]
                if len(m) < minn // 2:
                    continue
                who[I[m]] = w
                w += 1
    # attach unpaired, non-echo clicks to whales by direction
    W = [k for k in range(who.max() + 1)]
    lagc = np.full(n, np.nan)
    if len(I) > 5 and len(kp):
        lagc[I[kp]] = L[kp]
    free = np.flatnonzero((who < 0) & (echo < 0))
    bestd = np.full(len(free), 1.3 * loose)
    bw = np.full(len(free), -1)
    sec = np.full(len(free), 9.0)
    for k in W:
        m = np.flatnonzero(who == k)
        A = runmed(np.unwrap(np.radians(az[m])), 9)
        E = runmed(el[m], 9)
        i = np.interp(t[free], t[m], A)
        e = np.interp(t[free], t[m], E)
        p = np.searchsorted(t[m], t[free])
        near = (
            np.minimum(
                abs(t[free] - t[m][np.clip(p - 1, 0, len(m) - 1)]), abs(t[free] - t[m][np.clip(p, 0, len(m) - 1)])
            )
            < 15
        )
        dd = np.hypot(ad(az[free] - np.degrees(i)) * np.cos(np.radians(e)), el[free] - e)
        dd[~near] = 99
        z = dd < bestd
        sec = np.where(z, bestd, np.minimum(sec, dd))
        bw[z] = k
        bestd = np.where(z, dd, bestd)
    who[free] = bw
    amb = np.zeros(n, bool)
    amb[free] = sec - bestd < 0.6 * loose
    out = []
    for k in W:
        m = np.flatnonzero(who == k)
        mm = m[np.isfinite(lagc[m])]
        A = np.interp(t[m], t[mm], runmed(np.degrees(np.unwrap(np.radians(az[mm]))), 15))
        E = np.interp(t[m], t[mm], runmed(el[mm], 15))
        LL = np.interp(t[m], t[mm], runmed(lagc[mm], 5))
        r, dep = locate(E, LL, H)
        out.append(
            dict(
                t=t[m],
                az=A,
                el=E,
                lag=LL,
                r=r,
                dep=dep,
                snr=d[m, 1],
                lev=d[m, 1] + d[m, 5],
                cen=d[m, 8],
                paired=np.isfinite(lagc[m]),
                amb=amb[m],
                raw_el=el[m],
                raw_az=az[m],
            )
        )
    left = np.flatnonzero((who < 0) & (echo < 0))
    hit = np.flatnonzero((who >= 0) & np.isfinite(lagc))
    mate = np.full(n, -1)
    mate[echo[echo >= 0]] = np.flatnonzero(echo >= 0)
    return out, dict(
        direct=U[hit],
        echo=U[mate[hit]],
        delay=lagc[hit],
        t=t[left],
        az=az[left],
        el=el[left],
        snr=d[left, 1],
        necho=int((echo >= 0).sum()),
        n=n,
    )


def refine_up(tables, cal, depth, most=150, seed=0):
    """Tilt the vertical until measured echo delays agree with those implied by the two elevations."""
    from scipy.optimize import least_squares

    rng = np.random.default_rng(seed)
    d, e, g = [], [], []
    for k in rng.permutation(len(tables)):
        if len(d) >= most:
            break
        if not 300 <= len(tables[k]) <= 12000:
            continue
        w, r = whales(tables[k], cal, depth)
        if r is None or len(r.get("delay", [])) < 100 or not any(np.median(np.diff(x["t"])) > 0.4 for x in w):
            continue
        q = rng.permutation(len(r["delay"]))[:150]
        q = q[(r["direct"][q] * r["echo"][q]).sum(1) < np.cos(np.radians(4))]
        d.append(r["direct"][q]), e.append(r["echo"][q]), g.append(r["delay"][q])
    files = len(d)
    d, e, g = np.concatenate(d), np.concatenate(e), np.concatenate(g)
    nrm = np.cross(d, e)
    nrm /= np.linalg.norm(nrm, axis=1)[:, None]

    def res(p):
        up = p / np.linalg.norm(p)
        t1, t2 = (np.tan(np.arcsin(np.clip(v @ up, -1, 1))) for v in (d, e))
        r = 2 * depth / np.where(abs(t1 + t2) < 1e-3, 1e-3, t1 + t2)
        z = depth - r * t1
        lag = (np.hypot(r, depth + z) - np.hypot(r, depth - z)) / C
        return np.r_[np.degrees(np.arcsin(nrm @ up)) / 4, (lag - g) / 0.03]

    s = least_squares(res, cal["up"], loss="soft_l1")
    up = s.x / np.linalg.norm(s.x)
    r = res(up)
    return dict(
        cal,
        up=up,
        up_files=files,
        up_pairs=len(d),
        up_moved=float(np.degrees(np.arccos(np.clip(up @ cal["up"], -1, 1)))),
        off_plane=float(np.median(abs(r[: len(d)])) * 4),
        delay_error=float(np.median(abs(r[len(d) :])) * 0.03),
    )
