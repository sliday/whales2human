"""The heart of a sleeping sperm whale. See plan.md.

Usage: python3 -I experiments/sleeping-heart/score.py S06_DIR --developed | --real
Needs NumPy and SciPy.
"""
import itertools
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

# start and length of rests of 500 s or more, from experiments/asleep/rest.py of T-1621
SEEN = {"sw15_078a": [(4039, 1040), (5667, 986), (7292, 903)]}
HELD = {"sw14_114a": [(6263, 1028)], "sw15_078b": [(4506, 1168), (6366, 1013), (8561, 603)], "sw15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)],
        "sw15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)], "sw15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)],
        "sw15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)], "sw15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)]}
CLOCK = {("sw15_090a", "sw15_090b"): 1449.7, ("sw15_100a", "sw15_100b"): 2751.0}
FAST, SLOW = 2.5, 15  # seconds between beats
HALF = 12  # samples on each side of a beat


def load(folder, tag):
    m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"{tag}prh*.mat")), variable_names=["Aw", "p", "fs"])
    return float(m["fs"].squeeze()), np.nan_to_num(m["Aw"]), np.nan_to_num(m["p"].ravel())


def band(a, fs):
    return sg.sosfiltfilt(sg.butter(3, [1, 4.6], "band", fs=fs, output="sos"), a, axis=0)


def envelope(hp, fs):
    e = sg.sosfiltfilt(sg.butter(2, .8, fs=fs, output="sos"), np.log(np.sqrt((hp ** 2).sum(1)) + 1e-5))
    return (e - e.mean()) / e.std()


def auto(e, fs):
    f = np.fft.rfft(e, 2 * len(e))
    c = np.fft.irfft(np.abs(f) ** 2)[:int(SLOW * fs) + 2] / np.arange(len(e), len(e) - int(SLOW * fs) - 2, -1)
    return c / c[0]


def beat(e, fs):
    """Height of the highest peak of the autocorrelation and its period in s."""
    c = auto(e, fs)
    k = np.arange(int(FAST * fs), int(SLOW * fs) + 1)
    k = k[(c[k] >= c[k - 1]) & (c[k] >= c[k + 1])]
    if not len(k):
        return 0., np.nan
    top = c[k].max()
    i = k[c[k] >= (.7 * top if top > 0 else top)][0]  # the first high peak, not a multiple of it
    a, b, d = c[i - 1:i + 2]
    return c[i], (i + .5 * (a - d) / (a - 2 * b + d)) / fs


def shuffled(e, fs, rng):
    cut = np.cumsum(rng.integers(int(2 * fs), int(4 * fs) + 1, size=len(e)))
    pieces = np.split(e, cut[cut < len(e)])
    return np.concatenate([pieces[i] for i in rng.permutation(len(pieces))])


def shape(hp, e, fs, period):
    """Mean burst over the three axes, aligned on its own waveform, and how much of the energy of a burst it holds."""
    at = sg.find_peaks(e, distance=int(.6 * period * fs), prominence=.5)[0]
    at = at[(at > HALF + 12) & (at < len(hp) - HALF - 12)]
    if len(at) < 10:
        return None
    for _ in range(8):
        mean = np.mean([hp[i - HALF:i + HALF] for i in at], 0)
        score = np.array([[(hp[i + h - HALF:i + h + HALF] * mean).sum() for h in range(-5, 6)] for i in at])
        at = np.clip(at + score.argmax(1) - 5, HALF + 6, len(hp) - HALF - 7)
    cut = np.array([hp[i - HALF:i + HALF] for i in at])
    # every burst against the mean of the others, so that a single large jolt cannot carry it
    total = cut.sum(0)
    same = np.median([np.corrcoef(x.ravel(), (total - x).ravel())[0, 1] for x in cut])
    return cut.mean(0), same


def alike(x, y):
    return max(np.corrcoef(x[max(0, h):len(x) + min(0, h)].ravel(), y[max(0, -h):len(y) + min(0, -h)].ravel())[0, 1] for h in range(-6, 7))


def phases(hp, rng):
    """Same spectra on and between the axes, random phases."""
    f = np.fft.rfft(hp, axis=0)
    turn = np.exp(2j * np.pi * rng.random(len(f)))
    turn[0] = 1
    return np.fft.irfft(f * turn[:, None], len(hp), axis=0)


def main():
    folder, rng = sys.argv[1], np.random.default_rng(1)
    tags = SEEN if "--developed" in sys.argv else HELD
    rows, env, shapes, bands = [], {}, {}, {}
    for tag, rests in tags.items():
        fs, A, p = load(folder, tag)
        for s, d in rests:
            i = slice(int((s + 60) * fs), int((s + d - 60) * fs))
            hp = band(A[i], fs)
            e = envelope(hp, fs)
            height, period = beat(e, fs)
            null = np.array([beat(shuffled(e, fs, rng), fs)[0] for _ in range(500)])
            n = len(e) // 3
            thirds = [60 / beat(e[k * n:(k + 1) * n], fs)[1] for k in (0, 1, 2)]
            f, c = sg.coherence(e, sg.detrend(p[i]), fs, nperseg=int(60 * fs), noverlap=int(45 * fs))
            sea = c[np.argmin(np.abs(f - 1 / period))]
            rows.append((tag, s, height, (1 + np.sum(null >= height)) / 501, 60 / period, thirds, sea))
            env[tag, s], bands[tag, s] = (fs, e), hp
            w = shape(hp, e, fs, period)
            if w is not None:
                shapes[tag, s] = w
            print(f"{tag} rest at {s:5} s: beat {60 / period:5.1f} a minute, height {height:.2f} (shuffled 99% {np.quantile(null, .99):.2f}), p {rows[-1][3]:.3f}, thirds {' '.join(f'{x:.1f}' for x in thirds)}, coherence with pressure {sea:.2f}", flush=True)
    good = [r for r in rows if r[3] < .01]
    print(f"1. a beat in {len(good)} of {len(rows)} rests")
    name, rate = np.array([r[0] for r in rows]), np.array([r[4] for r in rows])
    if len(tags) > 1:
        within = lambda x: sum(((x[name == t] - x[name == t].mean()) ** 2).sum() for t in set(name))
        null = np.array([within(rng.permutation(rate)) for _ in range(10000)])
        print("2. rate by tag:", ", ".join(f"{t} {rate[name == t].mean():.1f} (from {rate[name == t].min():.1f} to {rate[name == t].max():.1f})" for t in tags), f"| tags dealt anew p {(1 + np.sum(null <= within(rate) + 1e-9)) / 10001:.4f}")
    fixed = []
    for r in rows:
        k = (r[0], r[1])
        if k not in shapes:
            fixed.append(False)
            continue
        null = []
        for _ in range(100):
            h = phases(bands[k], rng)
            w = shape(h, envelope(h, env[k][0]), env[k][0], 60 / r[4])
            null.append(w[1] if w else 0)
        fixed.append(shapes[k][1] > max(null))
        print(f"3. {k[0]} rest at {k[1]:5}: a push is like the mean of the others r {shapes[k][1]:.2f}, random phases {np.mean(null):.2f} (best of 100 {max(null):.2f})", flush=True)
    print(f"3. fixed shape in {sum(fixed)} of {len(rows)} rests")
    for t in tags:
        keys = [k for k in shapes if k[0] == t]
        if len(keys) >= 2:
            print(f"   {t}: mean pushes of two rests alike r {np.mean([alike(shapes[a][0], shapes[b][0]) for a, b in itertools.combinations(keys, 2)]):.2f}")
    print(f"4a. coherence with pressure below .2 in {sum(r[6] < .2 for r in rows)} of {len(rows)}")
    for (a, b), offset in CLOCK.items():
        if a not in tags:
            continue
        for s, d in tags[a]:
            for u, v in tags[b]:
                if abs(u + offset - s) > 30:
                    continue
                fs, x = env[a, s]
                y = env[b, u][1]
                shift = int(round((u + offset - s) * fs))
                x, y = (x[shift:], y) if shift > 0 else (x, y[-shift:])
                n = min(len(x), len(y))
                x, y = x[:n], y[:n]
                r = lambda h: np.corrcoef(x[max(0, h):n + min(0, h)], y[max(0, -h):n + min(0, -h)])[0, 1]
                near = max(r(h) for h in range(-int(3 * fs), int(3 * fs) + 1, 2))
                step = int(6 * fs)
                far = [max(r(q + h) for h in range(-int(3 * fs), int(3 * fs) + 1, 2)) for q in [*range(int(60 * fs), int(300 * fs), step), *range(-int(300 * fs), -int(60 * fs), step)]]
                print(f"4b. {a} and {b}, common rest at {s} s: {60 / beat(x, fs)[1]:.1f} and {60 / beat(y, fs)[1]:.1f} a minute, together r {near:+.2f}, at far lags 95% {np.quantile(far, .95):+.2f}", flush=True)
    rise = np.array([r[5][2] - r[5][0] for r in rows])
    ok = np.isfinite(rise) & (np.abs(rise) < 6)
    by = np.array([rise[ok & (name == t)].sum() for t in tags])
    flips = np.array(list(itertools.product([1, -1], repeat=len(by)))) @ by
    print(f"5. last third minus first {rise[ok].mean():+.2f} a minute, higher in {(rise[ok] > 0).sum()} of {ok.sum()} rests, one-sided p {np.mean(flips >= by.sum() - 1e-9):.4f} (tags whole)")


if __name__ == "__main__":
    main()
