"""T-ADEON-1. Does what a foraging sperm whale hears from a neighbour change its next click, pace, pause or path?

    python3 neighbours.py tracks.pkl [tracks.pkl ...] [--inject]

Each input is written by scan.py: {file: (whales, detections)} with one dictionary per whale. Every test compares
simultaneous whales in one file with the same whales after one record has been shifted in time. --inject adds a
known coupling to the recipient first and must be detected (positive control)."""
import argparse
import os
import pickle

import numpy as np

C = 1500.0
BINS = np.arange(0, 0.51, 0.05)
SHIFTS = np.r_[-40:-4:1.0, 5:41:1.0]
# The old and the new lander of a site recorded side by side for up to three weeks, so the first dates of a test
# deployment hold the same whales as the development data. First independent date of each test deployment:
START = {"ble/adeon_ble_amar705.1-2-3-4.16": "20191117", "sav/adeon_sav_amar679.1-2-3-4.16": "20191027",
         "wil/adeon_wil_amar532.1-2-3-4.16": "20191025", "hat/adeon_hat_amar378.1-2-3-4.16": "20191024",
         # first season: the day after the change of recorder
         "ble/adeon_ble_amar508": "20180611", "sav/adeon_sav_amar505": "20180615", "wil/adeon_wil_amar379": "20180616"}

# The 2017-2018 recorders stopped when the development recorders started. Last date used, two days before the change:
LAST = {"ble/adeon_ble_amar508": "20181103", "wil/adeon_wil_amar379": "20181107"}


def tracks(path):
    """Tables written by scan.py on this machine, without the dates shared with a development deployment."""
    with open(path, "rb") as f:
        d = pickle.load(f)
    first, last = START.get(d["station"], ""), LAST.get(d["station"], "9")
    d["files"] = {k: v for k, v in d["files"].items() if first <= k.split(".")[-2][:8] <= last}
    return d


def runmed(x, k):
    h = k // 2
    return np.array([np.median(x[max(0, i - h):i + h + 1]) for i in range(len(x))])


def sperm(x):
    """Usual-click train: at least 60 clicks, median interval above 0.4 s, locally regular."""
    if len(x["t"]) < 60:
        return False
    i = np.diff(x["t"])
    return np.median(i) > 0.4 and (abs(np.log(i / runmed(i, 7))) < 0.12).mean() > 0.4


def position(x, t, depth):
    r, d = np.interp(t, x["t"], x["r"]), np.interp(t, x["t"], x["dep"])
    a = np.radians(np.interp(t, x["t"], x["az"]))
    return np.stack([r * np.cos(a), r * np.sin(a), depth - d], -1)


def separation(a, b):
    """Median angle in degrees between two whales as seen from the lander, over their common time."""
    t = np.linspace(max(a["t"][0], b["t"][0]), min(a["t"][-1], b["t"][-1]), 25)
    if t[-1] - t[0] < 20:
        return 0.0
    v = [np.radians([np.interp(t, x["t"], x["az"]), np.interp(t, x["t"], x["el"])]) for x in (a, b)]
    c = np.sin(v[0][1]) * np.sin(v[1][1]) + np.cos(v[0][1]) * np.cos(v[1][1]) * np.cos(v[0][0] - v[1][0])
    return float(np.degrees(np.median(np.arccos(np.clip(c, -1, 1)))))


def copy_share(a, b, maxlag=2.6, width=0.004):
    """Largest share of B's clicks, in any 60 s, that follow or precede a click of A by one constant lag.
    A second echo path of one whale gives nearly 1. Two whales with their own rhythm give about 0.1."""
    top = 0.0
    edges = np.arange(-maxlag, maxlag + width, width)
    for s in np.arange(max(a[0], b[0]), min(a[-1], b[-1]), 60.0):
        x, y = b[(b >= s) & (b < s + 60)], a[(a >= s - 3) & (a < s + 63)]
        if len(x) >= 20 and len(y) >= 20:
            d = (y[None] - x[:, None]).ravel()
            h = np.histogram(d[abs(d) < maxlag], edges)[0]
            top = max(top, (h + np.r_[h[1:], 0]).max() / len(x))
    return top


def loud_seconds(noise):
    """Seconds in which the noise floor is more than 3 dB above the file median. Clicks are masked there."""
    return noise > np.median(noise[:-1]) + 3


def pairs(files, depth):
    for f, (whales, _, noise) in sorted(files.items()):
        w = [x for x in whales if sperm(x)]
        day = f.split(".")[-2][:8]
        for a in w:
            for b in w:
                if a is not b and separation(a, b) >= 5 and max(copy_share(a["t"], b["t"]), copy_share(b["t"], a["t"])) < 0.25:
                    yield f, day, a, b, loud_seconds(noise), depth


# ------------------------------------------------------------------ 1. the next click
def next_interval(b, loud):
    """Recipient's next interval against a forecast from its own previous three, all known at the click."""
    t = b["t"]
    i = np.diff(t)
    rows = []
    for k in range(6, len(t) - 1):
        h = i[k - 6:k]
        m = np.median(h)
        if not 0.35 <= m <= 2 or (abs(np.log(h / m)) < 0.25).sum() < 5 or abs(np.log(h[-1] / m)) > 0.25:
            continue
        p = 0.5 * h[-1] + 0.3 * h[-2] + 0.2 * m if abs(np.log(h[-2] / m)) < 0.25 else m
        z = np.log(i[k] / p)
        if abs(z) < 0.35 and not b["amb"][k] and not loud[int(t[k])]:
            rows.append((t[k], p, z))
    return np.array(rows).reshape(-1, 3)


def click_test(data, strength=0.0):
    parts = []
    for f, day, a, b, loud, depth in data:
        q = next_interval(b, loud)
        q = q[(q[:, 0] > a["t"][0]) & (q[:, 0] < a["t"][-1])]
        if len(q) < 20:
            continue
        pa, pb = position(a, q[:, 0], depth), position(b, q[:, 0], depth)
        n = np.linalg.norm
        extra = (n(pa - pb, axis=1) + n(pb, axis=1) - n(pa, axis=1)) / C     # A's click recorded at t reaches B at t+extra
        parts.append((day, a["t"], q, extra, n(pa - pb, axis=1)))

    def lags(shift, scale=1.0):
        out = []
        for _, ta, q, extra, _ in parts:
            s = ta + shift
            j = np.searchsorted(s, q[:, 0] - scale * extra)
            u = np.full(len(q), np.nan)
            ok = j < len(s)
            u[ok] = s[j[ok]] - (q[ok, 0] - scale * extra[ok])
            u[u > q[:, 1]] = np.nan                                           # must arrive before the forecast click
            out.append(u)
        return np.concatenate(out)

    z = np.concatenate([p[2][:, 2] - np.median(p[2][:, 2]) for p in parts])
    real = lags(0.0)
    if strength:
        z = z + strength * (real < 0.15)
    prof = lambda u: np.array([z[(u >= lo) & (u < hi)].mean() for lo, hi in zip(BINS[:-1], BINS[1:])]) * 100
    res = {}
    for name, scale in (("heard", 1.0), ("recorder", 0.0)):
        null = np.array([prof(lags(s, scale)) for s in SHIFTS])
        dev = prof(lags(0.0, scale)) - null.mean(0)
        res[name] = dev, null.std(0, ddof=1)
    return dict(clicks=len(z), pairs=len(parts), days=len({p[0] for p in parts}),
                distance=np.percentile(np.concatenate([p[4] for p in parts]), [5, 50, 95]), **res)


def phase_test(data, strength=0.0, block=60.0):
    """Same forecasts without using any position. If B reacted to A at any fixed delay, B's forecast error would
    follow the phase of A's clicks in B's cycle. Sum of first-harmonic power over 60 s blocks, 1 = no relation."""
    parts = []
    for f, day, a, b, loud, depth in data:
        q = next_interval(b, loud)
        q = q[(q[:, 0] > a["t"][0]) & (q[:, 0] < a["t"][-1])]
        if len(q) >= 20:
            pa, pb = position(a, q[:, 0], depth), position(b, q[:, 0], depth)
            n = np.linalg.norm
            parts.append((day, a["t"], q, (n(pa - pb, axis=1) + n(pb, axis=1) - n(pa, axis=1)) / C))

    def power(shift):
        tot = cnt = 0.0
        for _, ta, q, extra in parts:
            s = ta + shift
            j = np.searchsorted(s, q[:, 0])
            ok = j < len(s)
            u = np.full(len(q), np.inf)
            u[ok] = s[j[ok]] - q[ok, 0]
            z = q[:, 2].copy()
            if strength:                                                     # planted at the true arrival, seen at the recorder
                jj = np.searchsorted(ta, q[:, 0] - extra)
                k = jj < len(ta)
                v = np.full(len(q), np.inf)
                v[k] = ta[jj[k]] - (q[k, 0] - extra[k])
                z = z + strength * (v < 0.15)
            ok = u < q[:, 1]
            blk = (q[:, 0] // block).astype(int)
            for g in np.unique(blk):
                m = ok & (blk == g)
                if m.sum() >= 15:
                    e = z[m] - z[m].mean()
                    w = np.exp(2j * np.pi * u[m] / q[m, 1])
                    w = w - w.mean()
                    tot += abs((e * w).sum()) ** 2 / ((e ** 2).mean() * (abs(w) ** 2).sum())
                    cnt += 1
        return tot / cnt, cnt
    o, n = power(0.0)
    null = np.array([power(s)[0] for s in SHIFTS[::2]])
    return dict(power=o, blocks=int(n), null=null.mean(), sd=null.std(ddof=1))


# ------------------------------------------------------------------ 2. slow changes of pace
def pace(x, dur, step=2.0):
    t = x["t"]
    i = np.diff(t)
    ok = (abs(np.log(i / runmed(i, 9))) < 0.25) & (i < 2)
    k = ((t[1:] + t[:-1]) / 2 / step).astype(int)
    s = np.full(int(dur / step), np.nan)
    for q in np.unique(k[ok]):
        if q < len(s):
            s[q] = np.log(i[ok & (k == q)]).mean()
    o = np.full(len(s), np.nan)
    for q in np.flatnonzero(np.isfinite(s)):
        w = s[max(0, q - 30):q + 31]
        w = w[np.isfinite(w)]
        if len(w) > 10:
            o[q] = s[q] - w.mean()
    return o


def pace_test(data, strength=0.0, seed=0):
    rng = np.random.default_rng(seed)
    cache, rows = {}, []
    for f, day, a, b, loud, _ in data:
        if id(a) > id(b) or min(len(a["t"]), len(b["t"])) < 150:
            continue
        for x in (a, b):
            if id(x) not in cache:
                cache[id(x)] = pace(x, len(loud) - 1)
        rows.append((day, cache[id(a)], cache[id(b)]))
    if strength:
        rows = [(d, a, b + strength * np.nan_to_num(a)) for d, a, b in rows]

    def sums(a, b):
        g = np.isfinite(a) & np.isfinite(b)
        return (a[g] * b[g]).sum(), (a[g] ** 2).sum(), (b[g] ** 2).sum()

    corr = lambda s: s[:, 0].sum() / np.sqrt(s[:, 1].sum() * s[:, 2].sum())
    obs = np.array([sums(a, b) for _, a, b in rows])
    null = [corr(np.array([sums(a, np.roll(b, rng.integers(20, len(b) - 20))) for _, a, b in rows])) for _ in range(200)]
    return dict(pairs=len(rows), days=len({r[0] for r in rows}), r=corr(obs), null=np.mean(null), sd=np.std(null))


# ------------------------------------------------------------------ 3. pauses
def pauses(x, loud, lo=4.0, hi=60.0):
    """Gaps of lo to hi s, five times the local interval, with regular clicking on both sides and no noise step."""
    t = x["t"]
    i = np.diff(t)
    m = runmed(i, 11)
    out = []
    for k in np.flatnonzero((i > lo) & (i < hi) & (i > 5 * m)):
        if (((t > t[k] - 10) & (t <= t[k])).sum() >= 8 and ((t >= t[k + 1]) & (t < t[k + 1] + 10)).sum() >= 8
                and not loud[int(t[k]):int(t[k + 1]) + 1].any()):
            out.append(t[k])
    return np.array(out)


def pause_test(data, strength=0.0, seed=0, window=(0.0, 10.0)):
    rng = np.random.default_rng(seed)
    rows, cache = [], {}
    for f, day, a, b, loud, _ in data:
        if min(len(a["t"]), len(b["t"])) < 150:
            continue
        for x in (a, b):
            if id(x) not in cache:
                cache[id(x)] = pauses(x, loud)
        pa, pb = cache[id(a)], cache[id(b)]
        if len(pa) and len(pb):
            t0, t1 = b["t"][0], b["t"][-1]
            pa = pa[(pa > t0) & (pa < t1 - window[1])]
            if strength and len(pa):
                pb = np.sort(np.r_[pb, pa[rng.random(len(pa)) < strength] + 5])
            rows.append((day, pa, pb, t0, t1))
    o, e = {}, {}
    for day, pa, pb, t0, t1 in rows:
        for p in pa:
            o[day] = o.get(day, 0) + ((pb >= p + window[0]) & (pb < p + window[1])).sum()
            e[day] = e.get(day, 0) + len(pb) * (window[1] - window[0]) / (t1 - t0)
    days = sorted(e)
    o, e = np.array([o[d] for d in days], float), np.array([e[d] for d in days])
    boot = [o[q].sum() / e[q].sum() for q in rng.integers(len(days), size=(4000, len(days)))]
    return dict(days=len(days), observed=int(o.sum()), expected=e.sum(), ratio=o.sum() / e.sum(),
                ci=np.percentile(boot, [2.5, 97.5]))


# ------------------------------------------------------------------ 4. approach
def approach_test(data, near=400.0, far=1000.0, step=5.0, ahead=60.0, strength=0.0):
    """Metres gained in 60 s towards the place where a neighbour paused, against the same whales at shifted times."""
    rows, cache = [], {}

    def track(x, dur, depth):
        g = np.arange(step / 2, dur, step)
        p = np.full((len(g), 3), np.nan)
        ok = (x["r"] < 4500) & (x["dep"] > 30)
        t = x["t"][ok]
        if len(t) > 100:
            q = position(x, t, depth)
            for i, c in enumerate(g):
                w = abs(t - c) < 15
                if w.sum() >= 8:
                    p[i] = np.median(q[w], 0)
        return p
    for f, day, a, b, loud, depth in data:
        if min(len(a["t"]), len(b["t"])) < 150:
            continue
        for x in (a, b):
            if id(x) not in cache:
                cache[id(x)] = track(x, len(loud) - 1, depth), pauses(x, loud)
        if len(cache[id(a)][1]):
            rows.append((day, cache[id(a)][0], cache[id(b)][0], (cache[id(a)][1] / step).astype(int)))
    w = int(ahead / step)

    def gain(shift):
        g = []
        for day, a, b, ev in rows:
            for k in ev + shift:
                if 0 <= k < len(b) - w:
                    p = a[max(0, k - 3):k + 1]
                    p = p[np.isfinite(p[:, 0])]
                    if len(p) and np.isfinite(b[[k, k + w], 0]).all():
                        d = np.linalg.norm(b[[k, k + w]] - p[-1], axis=1)
                        if near <= d[0] < far:
                            g.append(np.clip(d[0] - d[1], -200, 200))
        return np.array(g)
    o = gain(0) + strength
    null = [gain(s).mean() for s in range(-60, 61, 3) if abs(s) >= 6]
    return dict(events=len(o), gain=o.mean(), null=np.mean(null), sd=np.std(null, ddof=1))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tracks", nargs="+")
    p.add_argument("--inject", action="store_true")
    p.add_argument("--metres", type=float, default=20.0, help="planted approach")
    a = p.parse_args()
    data = []
    for path in a.tracks:
        d = tracks(path)
        data += list(pairs(d["files"], d["depth"]))
    print(f"{len(data)} ordered pairs of simultaneous whales, {len({x[0] for x in data})} files, "
          f"{len({(x[5], x[1]) for x in data})} station-days")
    k = 1.0 if a.inject else 0.0
    r = click_test(data, 0.03 * k)
    print(f"1 next click: {r['clicks']} forecasts, {r['pairs']} pairs, distance 5/50/95% {r['distance'].round()} m")
    for name in ("heard", "recorder"):
        dev, sd = r[name]
        print(f"  {name:8s} deviation %", " ".join(f"{x:6.2f}" for x in dev))
        print(f"  {'':8s} null sd %   ", " ".join(f"{x:6.2f}" for x in sd), f" chi2 {((dev / sd) ** 2).sum():.1f} on {len(dev)}")
    r = phase_test(data, 0.03 * k)
    print(f"1b any fixed delay: power {r['power']:.4f}, shifted {r['null']:.4f} sd {r['sd']:.4f}, {r['blocks']} blocks")
    r = pace_test(data, 0.1 * k)
    print(f"2 pace: r {r['r']:+.4f}, shifted {r['null']:+.4f} sd {r['sd']:.4f}, {r['pairs']} pairs, {r['days']} days")
    r = pause_test(data, 0.05 * k)
    print(f"3 pauses within 10 s: {r['observed']} observed, {r['expected']:.1f} expected, ratio {r['ratio']:.3f} "
          f"95% {r['ci'].round(3)}, {r['days']} days")
    r = approach_test(data, strength=a.metres * k)
    print(f"4 approach in 60 s from 400-1000 m: {r['gain']:+.1f} m, shifted {r['null']:+.1f} sd {r['sd']:.1f}, {r['events']} events")


if __name__ == "__main__":
    main()
