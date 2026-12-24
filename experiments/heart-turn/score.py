"""Does the beat of a sleeping whale change when it turns from head down to head up? See plan.md.

Usage: python3 -I experiments/heart-turn/score.py S06_DIR --planted | --real
Needs NumPy and SciPy. The beat is read as in T-1773 (its envelope and autocorrelation are repeated here).
"""
import itertools
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

TURN = {"sw15_078a": [(4039, 1040), (5667, 986), (7292, 903)], "sw15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)],
        "sw15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)],
        "sw15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)]}
STAY = {"sw14_114a": [(6263, 1028)], "sw15_078b": [(4506, 1168), (6366, 1013), (8561, 603)],
        "sw15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)],
        "sw15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)]}
WEAK = ("sw15_090b", "sw15_100b")
NEAR, FAR = 30, 150  # the pieces compared lie 30 to 150 s before and after
rng = np.random.default_rng(1)


def load(tag):
    m = scipy.io.loadmat(next(pathlib.Path(sys.argv[1]).glob(f"{tag}prh*.mat")), variable_names=["Aw", "pitch", "fs"])
    fs = float(m["fs"].squeeze())
    hp = sg.sosfiltfilt(sg.butter(3, [1, 4.6], "band", fs=fs, output="sos"), np.nan_to_num(m["Aw"]), axis=0)
    return fs, hp, np.degrees(np.nan_to_num(m["pitch"].ravel()))


def rate(hp, fs, usual=None, squeeze=1.):
    """Beats a minute; with `usual` only within 35% of it"""
    if squeeze != 1:
        n = int(len(hp) / squeeze)
        hp = np.stack([np.interp(np.arange(n) * squeeze, np.arange(len(hp)), hp[:, k]) for k in range(3)], 1)
    e = sg.sosfiltfilt(sg.butter(2, .8, fs=fs, output="sos"), np.log(np.sqrt((hp ** 2).sum(1)) + 1e-5))
    e = (e - e.mean()) / e.std()
    top = int(15 * fs)
    c = np.fft.irfft(np.abs(np.fft.rfft(e, 2 * len(e))) ** 2)[:top + 2] / np.arange(len(e), len(e) - top - 2, -1)
    c /= c[0]
    lo, hi = (2.5, 15) if usual is None else (60 / usual / 1.35, 60 / usual / .65)
    k = np.arange(int(lo * fs), min(int(hi * fs), top) + 1)
    k = k[(c[k] >= c[k - 1]) & (c[k] >= c[k + 1])]
    if not len(k) or c[k].max() < .1:
        return np.nan
    i = k[np.argmax(c[k])] if usual else k[c[k] >= .7 * c[k].max()][0]
    a, b, d = c[i - 1:i + 2]
    return 60 * fs / (i + .5 * (a - d) / (a - 2 * b + d))


def step(r, t, squeeze=1.):
    """ln of the rate after over the rate before the second t of the record"""
    fs, hp, _, usual = r[:4]
    cut = lambda a, b: hp[int(a * fs):int(b * fs)]
    return np.log(rate(cut(t + NEAR, t + FAR), fs, usual, squeeze) / rate(cut(t - FAR, t - NEAR), fs, usual))


def rests(which):
    out = []
    for tag, spans in which.items():
        fs, hp, pitch = load(tag)
        for a, d in spans:
            usual = rate(hp[int((a + 60) * fs):int((a + d - 60) * fs)], fs)
            sec = np.array([np.median(pitch[int(i * fs):int((i + 1) * fs)]) for i in range(a, a + d)])
            up = np.convolve(sec > 0, np.ones(31) / 31, "same") > .5
            turn = np.flatnonzero(np.diff(up[60:-60].astype(int)) == 1)
            out.append((fs, hp, tag, usual, a, d, a + 60 + int(turn[0]) if len(turn) else None))
    return out


if __name__ == "__main__":
    with_turn, without = rests(TURN), rests(STAY)
    good = [r for r in with_turn if r[2] not in WEAK]
    calm = [r for r in without if r[2] not in WEAK]
    print("turns, s into the rest:", ", ".join(f"{r[2][5:]} {r[6] - r[4]}" for r in with_turn))
    fits = lambda r, t: r[4] + 30 + FAR <= t <= r[4] + r[5] - 30 - FAR
    print(f"usable turns on accepted tags: {sum(fits(r, r[6]) for r in good)} of {len(good)}; on 090b {sum(fits(r, r[6]) for r in with_turn if r[2] in WEAK)} of 5")
    good, weak = [r for r in good if fits(r, r[6])], [r for r in with_turn if r[2] in WEAK and fits(r, r[6])]
    # the same measure in rests without a turn, at the same minutes of the rest
    def places(grow=0.):
        out = []
        for r in calm:
            v = [(t, step(r, r[4] + t, 1 + grow)) for t in range(180, 660, 20) if fits(r, r[4] + t)]
            out.append(np.array([q for q in v if np.isfinite(q[1])]).reshape(-1, 2))
        return [v for v in out if len(v)]

    pool = places()
    all_ = np.concatenate(pool)[:, 1]
    print(f"rests without a turn {len(pool)}, places {len(all_)}: change {100 * all_.mean():+.1f}%, spread {100 * all_.std():.1f}%")

    def like(times, src, n):
        """n sets of steps, one for each turn: a random rest without a turn, a place within 60 s of the same minute"""
        out = np.empty((n, len(times)))
        for j, t in enumerate(times):
            near = [v[np.abs(v[:, 0] - t) <= 60, 1] for v in src]
            near = [v for v in near if len(v)]
            out[:, j] = [rng.choice(near[k]) for k in rng.integers(len(near), size=n)]
        return out

    def against(x, times, n=20000):
        null = like(times, pool, n).mean(1)
        return x.mean() - null.mean(), np.mean(np.abs(null - null.mean()) >= abs(x.mean() - null.mean())), np.quantile(np.abs(null - null.mean()), .95)

    if "--planted" in sys.argv:
        times = [r[6] - r[4] for r in good]
        null = like(times, pool, 20000).mean(1)
        lim = np.quantile(np.abs(null - null.mean()), .95)
        for grow in (0, .03, .05, .08, .12):
            x = like(times, places(grow), 2000).mean(1)
            print(f"beat {100 * grow:.0f}% faster after the turn: found {np.mean(np.abs(x - null.mean()) >= lim):.2f}", flush=True)
    if "--real" in sys.argv:
        for word, rs in (("accepted tags", good), ("090b, weak", weak)):
            x = np.array([step(r, r[6]) for r in rs])
            k = np.isfinite(x)
            d, p, half = against(x[k], [r[6] - r[4] for r, q in zip(rs, k) if q])
            print(f"{word}: read {k.sum()} of {len(x)}, change at the turn {100 * x[k].mean():+.1f}%, against rests without a turn {100 * d:+.1f}% (95% of chance within {100 * half:.1f}), two-sided p {p:.4f}")
            print("   " + ", ".join(f"{r[2][5:]} {100 * v:+.0f}%" for r, v in zip(rs, x)))
            gap = []
            for r, v in zip(rs, x):
                y = [step(r, t) for t in range(r[6] + FAR + 30, r[4] + r[5] - 29 - FAR, 20)]
                if np.isfinite(v) and np.isfinite(y).any():
                    gap.append(v - np.nanmean(y))
            gap = np.array(gap)
            signs = np.array(list(itertools.product((1, -1), repeat=len(gap))))
            print(f"   against later places in the same rest, {len(gap)} rests: {100 * gap.mean():+.1f}%, two-sided p {np.mean(np.abs(signs @ gap) >= abs(gap.sum()) - 1e-12):.4f}")
