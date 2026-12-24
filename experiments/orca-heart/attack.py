"""After the score: fairer chance, the same rate in stretches of one tag, and the tail. Usage: attack.py DIR"""
import importlib.util
import pathlib
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
rng, D = np.random.default_rng(3), pathlib.Path(sys.argv[1])


def envelope(h, fs):
    return s.band(.12, 3, fs, np.log(np.sqrt((h ** 2).sum(1)) + 1e-5), 2)[::int(fs / 10)]


def curve(e, f=10.):
    n = len(e)
    c = s.sg.correlate(e, e, "full")[n - 1:]
    c = c / c[0] * n / (n - np.arange(n))
    at = lambda x: np.interp(x * 60 / s.RATE * f, np.arange(n), c)
    return (at(1) + at(2) - at(.5) - at(1.5)) / 2


def shuffled(h, fs, lo, hi):
    """the size of the acceleration itself, cut into pieces of lo to hi seconds and dealt anew: keeps bursts, loses rhythm"""
    cut = np.cumsum(rng.uniform(lo, hi, int(len(h) / fs / lo) + 2) * fs).astype(int)
    v = np.split(h, cut[cut < len(h)])
    return np.concatenate([v[i] for i in rng.permutation(len(v))])


sets = {"test tags": s.HELD, "tuning tags": s.TUNING}
for word, tags in sets.items():
    W = [(t, w) for t in tags for w in s.windows(D / f"oo{t}.npz")]
    on, off = [(t, w) for t, w in W if not w[3]], [(t, w) for t, w in W if w[3]]
    for lo, hi in ((1, 2), (2, 4)):
        z, r, p = [], [], []
        for t, w in on + off:
            c = curve(envelope(w[4], w[5]))
            null = np.array([curve(envelope(shuffled(w[4], w[5], lo, hi), w[5])).max() for _ in range(300)])
            z.append((c.max() - null.mean()) / null.std()), r.append(s.RATE[c.argmax()]), p.append((1 + (null >= c.max()).sum()) / 301)
        z = np.array(z)
        n = len(on)
        print(f"{word}, pieces of {lo} to {hi} s dealt anew: {n} stretches, mean height over chance {z[:n].mean():+.2f} spreads, {z[:n].mean() * n ** .5:+.1f} standard errors; off the whale {np.round(z[n:], 2)}")
    print("   " + ", ".join(f"{t} {w[0]:.0f}: {a:.1f} (p {b:.3f})" for (t, w), a, b in zip(on, r, p)))
    # do stretches of one tag agree on the rate better than stretches of different tags? no chance level needed
    name, x = np.array([t for t, _ in on]), np.log(r[:n])
    same = (name[:, None] == name) & (np.arange(n)[:, None] < np.arange(n))
    if len(set(name)) > 2:
        gap = np.abs(x[:, None] - x)
        real = gap[same].mean()
        null = np.array([gap[np.ix_(o, o)][same].mean() for o in (rng.permutation(n) for _ in range(20000))])
        print(f"   rates of one tag differ by {100 * real:.0f}% ({same.sum()} pairs), dealt anew {100 * null.mean():.0f}%, one-sided p {np.mean(null <= real):.3f}")
    # the tail: strongest rhythm of the sway in the same stretch, and how the push follows the phase of the sway
    line = []
    for (t, w), rate in zip(on, r):
        m = np.load(D / f"oo{t}.npz")
        fs, a = float(m["fs"]), np.nan_to_num(m["Aw"].astype(float))
        a /= np.median(np.linalg.norm(a, axis=1))
        i, k = int(w[0] * fs), len(w[4])
        g = s.band(.12, 1, fs, a)[i:i + k]
        f, P = s.sg.welch(g, fs, nperseg=min(k, int(25 * fs)), nfft=int(100 * fs), axis=0)
        P, u = P.sum(1), (f > 10 / 60) & (f < 1)
        near = lambda q: P[(f > q / 60 * .9) & (f < q / 60 * 1.1)].mean() / np.median(P[u])
        line.append(f"{t} {w[0]:.0f}: beat {rate:.0f}, sway {60 * f[u][P[u].argmax()]:.0f} a minute, power of the sway at the beat {near(rate):.1f} and at half of it {near(rate / 2):.1f} of its median")
    print("   " + "\n   ".join(line))
