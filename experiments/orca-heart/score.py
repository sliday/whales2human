"""Is there a heartbeat in the tags of killer whales while they glide? See plan.md.

Usage: python3 -I score.py DIR --count | --planted | --real | --tuning      (NumPy, SciPy)
DIR holds oo*.npz made by cut.py: acceleration in the frame of the whale at 50 samples a second, depth and pitch.
"""
import pathlib
import sys

import numpy as np
import scipy.signal as sg

TUNING = ("11_244a", "11_244b")
HELD = ("09_235a", "09_240a", "09_244a", "09_245b", "09_247a", "10_261a", "10_261m", "10_265m", "11_245a", "14_263m")
RATE = 10 * 1.02 ** np.arange(102)  # 10 to 74 a minute
COPIES = 500
rng = np.random.default_rng(1)


def band(lo, hi, fs, x, order=3):
    return sg.sosfiltfilt(sg.butter(order, (lo, hi), "band", fs=fs, output="sos"), x, axis=0)


def windows(path):
    """still stretches of 30 s or more: (start, seconds, depth, off the whale, acceleration from 1 to 5 Hz, samples a second)

    off the whale: steeper than 70 degrees, or the tag never goes below 5 m again from a minute after it"""
    m = np.load(path)
    fs = float(m["fs"])
    a = np.nan_to_num(m["Aw"].astype(float))
    a /= np.median(np.linalg.norm(a, axis=1))
    p, q, n = np.nan_to_num(m["p"].ravel()), np.degrees(m["pitch"].ravel()), int(20 * fs)
    sway = np.sqrt(np.convolve((band(.1, 1, fs, a) ** 2).sum(1), np.ones(n) / n, "same"))
    d = np.diff(np.r_[0, ((p > 1.5) & (sway < .025)).astype(int), 0])
    h = band(1, 5, fs, a)
    return [(x / fs, (y - x) / fs, np.median(p[x:y]), abs(np.nanmedian(q[x:y])) > 70 or not (p[y + int(60 * fs):] > 5).any(), h[x:y], fs) for x, y in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if y - x >= 30 * fs]


def curve(h, fs):
    """how much better the envelope repeats after one and two beats than after a half and one and a half, for each rate"""
    e = np.log(np.sqrt((h ** 2).sum(1)) + 1e-5)
    k = int(fs / 10)
    e = band(.12, 3, fs, e, 2)[::k]
    n, f = len(e), fs / k
    c = sg.correlate(e, e, "full")[n - 1:]
    c = c / c[0] * n / (n - np.arange(n))
    at = lambda x: np.interp(x * 60 / RATE * f, np.arange(n), c)
    return (at(1) + at(2) - at(.5) - at(1.5)) / 2


def copy(h):
    """same spectra on and between the axes, random phases"""
    F = np.fft.rfft(h, axis=0)
    return np.fft.irfft(F * np.exp(2j * np.pi * rng.random(len(F)))[:, None], len(h), axis=0)


def tests(tags, copies=COPIES, null=None):
    """tags: {tag: [(h, fs), ...]}. Test 1 on the best score of each window, test 2 on the common rate of a tag"""
    smooth = lambda c: np.apply_along_axis(np.convolve, -1, c, np.ones(5) / 5, "same")
    real = {t: np.array([curve(*w) for w in v]) for t, v in tags.items()}
    if null is None:
        null = {t: np.array([[curve(copy(h), fs) for h, fs in v] for _ in range(copies)]) for t, v in tags.items()}
    mean, sd = {t: z.max(2).mean(0) for t, z in null.items()}, {t: z.max(2).std(0) for t, z in null.items()}
    one = lambda c: np.concatenate([(c[t].max(-1) - mean[t]) / sd[t] for t in c], -1).mean(-1)
    pool = {t: z.mean(1) for t, z in null.items()}
    pool = {t: smooth(z).max(1) for t, z in pool.items()}
    many = [t for t in tags if len(tags[t]) >= 2]
    two = lambda c: np.sum([(smooth(c[t].mean(-2)).max(-1) - pool[t].mean()) / pool[t].std() for t in many], 0)
    p = lambda f: (1 + (f(null) >= f(real)).sum()) / (1 + len(next(iter(null.values()))))
    each = {t: ((1 + (null[t].max(2) >= c.max(1)).sum(0)) / (1 + len(null[t])), RATE[c.argmax(1)], RATE[smooth(c.mean(0)).argmax()], (1 + (pool[t] >= smooth(c.mean(0)).max()).sum()) / (1 + len(pool[t]))) for t, c in real.items()}
    return one(real), p(one), two(real), p(two), each, null


def plant(h, fs, rate, mg):
    """pushes of a damped wave of 3 Hz along the body and half of it up and down, every beat 5% early or late"""
    t = np.arange(0, .8, 1 / fs)
    push = band(1, 5, fs, np.r_[np.zeros(int(fs)), np.sin(2 * np.pi * 3 * t) * np.exp(-t / .2), np.zeros(int(fs))])
    out, s = np.zeros((len(h) + 4 * len(push), 3)), rng.random() * 60 / rate
    while s * fs < len(h) + len(push):
        i = int(s * fs)
        out[i:i + len(push)] += push[:, None] / np.abs(push).max() * np.array([1, 0, .5]) * mg / 1000
        s += 60 / rate * (1 + .05 * rng.standard_normal())
    return h + out[len(push):len(push) + len(h)]


if __name__ == "__main__":
    found = {t: windows(pathlib.Path(sys.argv[1]) / f"oo{t}.npz") for t in (TUNING if "--tuning" in sys.argv else HELD)}
    for t, v in found.items():
        print(f"{t}: " + "; ".join(f"{s:.0f} s, {n:.0f} long, {z:.0f} m, {'off the whale, ' if q else ''}{1000 * np.sqrt((h ** 2).sum(1).mean()):.1f} mg" for s, n, z, q, h, _ in v))
    off = {t: [(h, fs) for *_, q, h, fs in v if q] for t, v in found.items()}
    on = {t: [(h, fs) for *_, q, h, fs in v if not q] for t, v in found.items()}
    on = {t: v for t, v in on.items() if v}
    print(f"on the whale {sum(map(len, on.values()))} stretches of {len(on)} tags, {sum(len(h) / fs for v in on.values() for h, fs in v):.0f} s; hanging free {sum(map(len, off.values()))}")
    if "--planted" in sys.argv:
        *_, null = tests(on, 200)
        for mg in (0, 1, 1.5, 2, 3):
            hit = []
            for _ in range(20):
                fake = {}
                for t, v in on.items():
                    r = rng.uniform(14, 35)
                    fake[t] = [(plant(copy(h), fs, r * np.exp(.08 * rng.standard_normal()), mg), fs) for h, fs in v]
                _, a, _, b, _, _ = tests(fake, null=null)
                hit.append((a < .025, b < .025, a < .025 and b < .025))
            print(f"pushes of {mg} mg: test 1 {100 * np.mean(hit, 0)[0]:.0f}%, test 2 {100 * np.mean(hit, 0)[1]:.0f}%, both {100 * np.mean(hit, 0)[2]:.0f}% of 20 made-up sets")
    if "--real" in sys.argv or "--tuning" in sys.argv:
        for word, d in (("on the whale", on), ("hanging free", {t: v for t, v in off.items() if v})):
            if not d:
                continue
            a, pa, b, pb, each, _ = tests(d)
            print(f"{word}: test 1, mean height over chance {a:+.2f} spreads, p {pa:.4f}; test 2, common rate {b:+.2f}, p {pb:.4f}")
            for t, (p, r, common, pc) in each.items():
                print(f"   {t}: common rate {common:.1f} a minute (p {pc:.3f}); " + ", ".join(f"{x:.1f} (p {y:.3f})" for x, y in zip(r, p)))
