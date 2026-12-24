"""Does the beat of resting sperm whales (T-1773) turn up in resting humpback whales, at the rate their hearts are known to have? See plan.md.

Usage: python3 -I experiments/hump-heart/score.py HUMP_DIR S06_DIR --count | --bare | --planted | --real      (NumPy, SciPy)
HUMP_DIR holds the files mn*prh.mat, S06_DIR the files sw*prh*.mat. The method is that of experiments/sleeping-heart/score.py. Changed is only the
band, 1 to 2.3 Hz in place of 1 to 4.6, since the humpback files have 5 samples a second.
"""
import importlib.util
import pathlib
import re
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

here = pathlib.Path(__file__).resolve().parents[1] / "sleeping-heart"


def imp(name):
    spec = importlib.util.spec_from_file_location(name, here / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


heart = imp("score")
rng = np.random.default_rng(1)
FS, STILL, LONG = 5., .02, 120  # samples a second, g, s
LOW, HIGH = 10, 16  # beats a minute, from the electrocardiograms of four other humpbacks


def tag(path):
    m = scipy.io.loadmat(path)
    a, p = np.nan_to_num(m["Aw" if "Aw" in m else "A"].astype(float)), np.nan_to_num(m["p"].ravel().astype(float))
    n = min(len(a), len(p))
    return a[:n], p[:n]


def still(a, p):
    """Stretches of 120 s or more below 3 m in which, by pieces of 20 s, the whale does not stroke, rise, sink or turn."""
    w = int(20 * FS)
    q = len(a) // w
    slow = sg.sosfiltfilt(sg.butter(2, .4, fs=FS, output="sos"), a, axis=0)
    beat = sg.sosfiltfilt(sg.butter(2, [.08, .6], "band", fs=FS, output="sos"), a, axis=0)
    stroke = np.sqrt((beat[:q * w].reshape(q, w, 3) ** 2).mean(1).sum(1))
    d = slow[:q * w].reshape(q, w, 3).mean(1)
    d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
    turn = np.r_[np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))), 0]
    z = p[:q * w].reshape(q, w)
    ok = (stroke < STILL) & (np.ptp(z, axis=1) / 20 < .15) & (z.mean(1) > 3) & (turn < 10)
    e = np.flatnonzero(np.diff(np.r_[0, ok, 0]))
    return [(i * w, j * w) for i, j in zip(e[::2], e[1::2]) if (j - i) * 20 >= LONG]


def envelope(a):
    return heart.envelope(sg.sosfiltfilt(sg.butter(3, [1, 2.3], "band", fs=FS, output="sos"), a, axis=0), FS)


def test(a, n=500):
    e = envelope(a)
    top, period = heart.beat(e, FS)
    return top, 60 / period, (1 + sum(heart.beat(heart.shuffled(e, FS, rng), FS)[0] >= top for _ in range(n))) / (n + 1), e


def swell(e, p, rate):
    """Coherence of the bursts with the depth at the rate of the beat."""
    k = int(40 * FS)
    f, c = sg.coherence(e, sg.detrend(p), FS, nperseg=k, noverlap=k * 3 // 4, nfft=4 * k)
    return c[np.argmin(np.abs(f - rate / 60))]


def bare():
    off = imp("offwhale")
    for f in sorted(pathlib.Path(sys.argv[2]).glob("sw*prh*.mat")):
        t = re.match(r"(sw\d\d_\d+[a-d])", f.name)[1]
        fs, a, p = heart.load(sys.argv[2], t)
        q = off.final_rise(p, a, fs)
        if q:
            x = a[int((q[0] + 120) * fs):int((q[1] - 120) * fs)]
            x = sg.decimate(x, int(round(fs / FS)), ftype="fir", axis=0) if fs > 6 else x
            yield from (x[i:i + 800] for i in range(0, len(x) - 800, 800))


if __name__ == "__main__":
    data = {re.search(r"mn\d\d_\d+[ab]", f.name)[0]: tag(f) for f in sorted(pathlib.Path(sys.argv[1]).glob("mn*prh.mat"))} if "--bare" not in sys.argv and "--planted" not in sys.argv else {}
    rests = {k: still(*v) for k, v in data.items()}
    if "--count" in sys.argv:
        print(f"{sum(map(len, rests.values()))} still stretches on {sum(bool(v) for v in rests.values())} whales: " + ", ".join(f"{k} {len(v)} ({sum(j - i for i, j in v) / FS / 60:.0f} min)" for k, v in rests.items() if v))
    if "--bare" in sys.argv:
        r = [test(x, 200)[1:3] for x in bare()]
        q = np.array(r)
        print(f"tags without a whale, {len(q)} pieces of 160 s: p < .01 in {100 * np.mean(q[:, 1] < .01):.0f}%, rate of all between {LOW} and {HIGH} in {100 * np.mean((q[:, 0] >= LOW) & (q[:, 0] <= HIGH)):.0f}%")
    if "--planted" in sys.argv:  # bursts of one form and of a given size, 12 a minute give or take 5%, laid on tags without a whale made as quiet as the humpbacks
        x = [a * .0009 / np.sqrt((sg.sosfiltfilt(sg.butter(3, [1, 2.3], "band", fs=FS, output="sos"), a, axis=0) ** 2).sum(1).mean()) for a in bare()]
        for size in (.5, 1, 1.5, 2, 3):
            hit = near = 0
            for a in x[::4]:
                y, t = a.copy(), rng.uniform(0, 5)
                while t < len(y) / FS - 3:
                    i = int(t * FS)
                    s = np.arange(10) / FS
                    y[i:i + 10] += size / 1000 * 1.4 * np.outer(np.exp(-s / .6) * np.sin(2 * np.pi * 1.6 * (s + (i / FS - t))), [.7, .3, .6])
                    t += 5 * (1 + .05 * rng.normal())
                _, rate, p, _ = test(y, 200)
                hit, near = hit + (p < .01), near + (abs(rate / 12 - 1) < .1)
            print(f"push of {size} mg: found at p < .01 in {100 * hit / len(x[::4]):.0f}%, rate right in {100 * near / len(x[::4]):.0f}% of {len(x[::4])} pieces")
    if "--real" in sys.argv:
        rows = []
        for k, (a, p) in data.items():
            for i, j in rests[k]:
                top, rate, pv, e = test(a[i:j])
                c = swell(e, p[i:j], rate)
                rows.append((k, rate, pv, c))
                print(f"{k} at {i / FS / 60:6.1f} min, {(j - i) / FS:.0f} s, {p[i:j].mean():.0f} m deep: {rate:4.1f} a minute, height {top:.2f}, p {pv:.3f}, coherence with depth {c:.2f}")
        tags = np.array([r[0] for r in rows])
        rate, pv, c = np.array([r[1:] for r in rows]).T
        fine = c < .5  # the bursts do not move with the depth
        names = sorted(set(tags))
        inside, sure = (rate >= LOW) & (rate <= HIGH) & fine, (pv < .01) & fine
        for word, v, luck in (("rate between 10 and 16", inside, 28), ("a beat at p < .01", sure, 2)):
            share = [np.mean(np.concatenate([v[tags == k] for k in rng.choice(names, len(names))])) for _ in range(4000)]
            print(f"{word}: {v.sum()} of {len(rows)} stretches, {100 * v.mean():.0f}% (95% over whales {100 * np.quantile(share, .025):.0f} to {100 * np.quantile(share, .975):.0f}), tags without a whale {luck}%")
        print("  by whale: " + ", ".join(f"{k} {inside[tags == k].sum()} of {np.sum(tags == k)}, median {np.median(rate[tags == k]):.1f}" for k in names))
