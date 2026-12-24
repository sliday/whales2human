"""Do resting sperm whales jolt more toward the end of a rest, and in series? See plan.md.

Usage: python3 -I experiments/dreams/score.py S06_DIR --count | --planted | --real
Needs NumPy and SciPy. Rests are those of T-1621 and T-1773.
"""
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal as sg

RESTS = {
    "sw15_078a": [(4039, 1040), (5667, 986), (7292, 903)],
    "sw14_114a": [(6263, 1028)],
    "sw15_078b": [(4506, 1168), (6366, 1013), (8561, 603)],
    "sw15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)],
    "sw15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)],
    "sw15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)],
    "sw15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)],
    "sw15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)],
}
WHALE = dict(sw15_078a="FORK", sw14_114a="SOPH", sw15_078b="NALGENE", sw15_085a="FORK", sw15_090a="PINCHY", sw15_090b="FORK", sw15_100a="LAIUS", sw15_100b="SOPH")
EDGE, HOT, JOIN = 60, 6., 10
rng = np.random.default_rng(1)


def rests(folder, hot=HOT):
    """For each rest without its first and last minute: tag, start, usable seconds, seconds of jolts"""
    out = []
    for tag, spans in RESTS.items():
        m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"{tag}prh*.mat")), variable_names=["Aw", "fs"])
        fs = float(m["fs"].squeeze())
        sos = sg.butter(4, [1, 4.6], "band", fs=fs, output="sos")
        for a, d in spans:
            x = np.nan_to_num(m["Aw"][int((a + EDGE - 20) * fs):int((a + d - EDGE + 20) * fs)])
            push = np.linalg.norm(sg.sosfiltfilt(sos, x, axis=0), axis=1)[int(20 * fs):]
            n = d - 2 * EDGE
            v = np.array([push[int(i * fs):int((i + 1) * fs)].max() for i in range(n)])
            s = np.flatnonzero(v > hot * np.median(v))
            j = [h for i, h in enumerate(s) if i == 0 or h - s[i - 1] > JOIN]
            out.append((tag, a, n, np.array(j, float)))
    return out


def late(data):
    """Mean place of a jolt in its rest, 0 start, 1 end, each jolt the same weight"""
    return np.concatenate([(j + .5) / n for *_, n, j in data]).mean()


def close(data):
    """Share of jolts with another one within 45 s after"""
    k = [np.diff(j) for *_, j in data if len(j) > 1]
    return (np.concatenate(k) < 45).mean() if k else np.nan


def turned(data):
    """Each rest turned in a circle by a random amount: keeps series, breaks the place"""
    return [(t, a, n, np.sort((j + rng.integers(n)) % n)) for t, a, n, j in data]


def strewn(data):
    """Jolts at random seconds, more than JOIN apart: breaks series"""
    out = []
    for t, a, n, j in data:
        k, free = len(j), n - (len(j) - 1) * (JOIN + 1)
        out.append((t, a, n, np.sort(rng.choice(free, k, replace=False)) + np.arange(k) * (JOIN + 1) if k else j))
    return out


def test(data, f, null, k=4000):
    r, z = f(data), np.array([f(null(data)) for _ in range(k)])
    return r, z.mean(), np.quantile(z, .975), (1 + (z >= r).sum()) / (1 + k)


if __name__ == "__main__":
    data = rests(sys.argv[1])
    total = sum(len(j) for *_, j in data)
    print(f"rests {len(data)}, {sum(n for *_, n, _ in data) / 3600:.1f} hours, jolts {total}, in a rest {sorted(len(j) for *_, j in data)}")
    if "--planted" in sys.argv:
        for grow in (1, 2, 3, 5):  # so many times more often at the end than at the start
            hit = 0
            for _ in range(200):
                fake = []
                for t, a, n, j in data:
                    p = grow ** (np.arange(n) / n)
                    fake.append((t, a, n, np.sort(rng.choice(n, len(j), replace=False, p=p / p.sum())).astype(float)))
                hit += test(fake, late, turned, 300)[3] < .025
            print(f"jolts {grow} times as frequent at the end as at the start: found {hit / 200:.2f}")
    if "--real" in sys.argv:
        for word, f, null in (("1. place in the rest", late, turned), ("2. next jolt within 45 s", close, strewn)):
            r, m, u, p = test(data, f, null)
            print(f"{word}: {r:.3f}, by chance {m:.3f} (97.5% {u:.3f}), p {p:.4f}")
        for w in sorted(set(WHALE.values())):
            q = [x for x in data if WHALE[x[0]] == w]
            print(f"   {w}: rests {len(q)}, jolts {sum(len(x[3]) for x in q)}, place {late(q):.2f}")
        for a, b, lag in (("sw15_090a", "sw15_090b", 1449.7), ("sw15_100a", "sw15_100b", 2751.0)):
            u = np.concatenate([x[1] + EDGE + x[3] for x in data if x[0] == a])
            v = np.concatenate([x[1] + EDGE + x[3] + lag for x in data if x[0] == b])
            both = lambda s: int((np.abs(u[:, None] - v[None] - s) < 5).any(1).sum())
            print(f"   {a} and {b}: {len(u)} and {len(v)} jolts, within 5 s of each other {both(0)}, with the clock moved {np.mean([both(s) for s in range(-600, 601, 15) if abs(s) > 20]):.1f}")
        third = np.histogram(np.concatenate([(j + .5) / n for *_, n, j in data]), 5, (0, 1))[0]
        print(f"   jolts by fifth of the rest: {third.tolist()}")
        for hot in (4., 9.):
            q = rests(sys.argv[1], hot)
            r, m, u, p = test(q, late, turned)
            print(f"   threshold {hot:.0f}: jolts {sum(len(x[3]) for x in q)}, place {r:.3f} (97.5% {u:.3f}), p {p:.4f}")
