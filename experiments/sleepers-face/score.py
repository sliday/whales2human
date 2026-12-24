"""Which way does the back of a resting whale point? See plan.md.

Usage: python3 -I experiments/sleepers-face/score.py S06_DIR --planted | --real
Needs NumPy and SciPy.
"""
import itertools
import pathlib
import sys

import numpy as np
import scipy.io

RESTS = {"sw15_078a": [(4039, 1040), (5667, 986), (7292, 903)], "sw14_114a": [(6263, 1028)], "sw15_078b": [(4506, 1168), (6366, 1013), (8561, 603)],
         "sw15_085a": [(5839, 929), (7282, 694), (15190, 579), (16251, 543)], "sw15_090a": [(13494, 1130), (15104, 987), (16542, 964), (18086, 1127), (19728, 809)],
         "sw15_090b": [(12053, 1104), (13652, 884), (15099, 959), (16636, 1126), (18272, 796)], "sw15_100a": [(4065, 1176), (5741, 782), (13440, 1459), (15487, 1114), (17188, 1166), (19070, 1102)],
         "sw15_100b": [(10683, 1472), (12748, 1170), (14429, 1131), (16324, 1084)]}
WHALE = {"sw15_078a": "FORK", "sw15_085a": "FORK", "sw15_090b": "FORK", "sw14_114a": "SOPH", "sw15_100b": "SOPH", "sw15_078b": "NALGENE", "sw15_090a": "PINCHY", "sw15_100a": "LAIUS"}
PAIRS = [("sw15_090a", "sw15_090b", 1449.7), ("sw15_100a", "sw15_100b", 2751.0)]
rng = np.random.default_rng(1)


def back(folder, tag):
    """Direction of the back on the horizon, clockwise from magnetic north, once a second, as a complex number."""
    m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"{tag}prh*.mat")), variable_names=["pitch", "roll", "head", "fs"])
    k = np.round(np.arange(int(len(m["pitch"]) / m["fs"].item())) * m["fs"].item()).astype(int)
    p, r, h = (np.nan_to_num(m[x].ravel()[k]) for x in ("pitch", "roll", "head"))
    # dorsal axis in north and east; pitch is up, roll as in the files, checked on whales that swim
    north = -np.sin(p) * np.cos(r) * np.cos(h) + np.sin(r) * np.sin(h)
    east = -np.sin(p) * np.cos(r) * np.sin(h) - np.sin(r) * np.cos(h)
    z = north + 1j * east
    return z / np.maximum(np.abs(z), 1e-9)


mean = lambda z: z.mean()
unit = lambda z: z / np.maximum(np.abs(z), 1e-12)


def compass(d):
    return max(abs(mean(d)), abs(mean(d ** 2)))


def chance(n, k=20000):
    z = np.exp(2j * np.pi * rng.random((k, n)))
    return np.maximum(np.abs(z.mean(1)), np.abs((z ** 2).mean(1)))


def together(a, b):
    """a, b: for each pair the mean unit vectors of the common rests. Length of the mean relative vector, weighted."""
    return sum(abs((x * np.conj(y)).sum()) for x, y in zip(a, b)) / sum(len(x) for x in a)


def matchings(a, b):
    return np.array([together(a, [y[list(o)] for y, o in zip(b, q)]) for q in itertools.product(*[itertools.permutations(range(len(y))) for y in b])])


def main():
    if "--planted" in sys.argv:
        for spread in (20, 40, 60, 1000):
            one = two = 0
            for _ in range(300):
                a = [np.exp(2j * np.pi * rng.random(k)) for k in (5, 4)]
                b = [x * np.exp(1j * (rng.random() * 2 * np.pi + np.radians(spread) * rng.normal(size=len(x)))) for x in a]
                one += np.mean(matchings(a, b)[1:] >= together(a, b) - 1e-9) < .025
                two += np.mean(chance(8, 2000) >= compass(np.exp(1j * np.radians(spread) * rng.normal(size=8)))) < .025
            print(f"spread {spread if spread < 999 else 'random'} degrees: companion found {one / 300:.2f}, compass found {two / 300:.2f}")
        return
    z = {t: back(sys.argv[1], t) for t in RESTS}
    each = {}
    for t, rests in RESTS.items():
        each[t] = []
        for s, d in rests:
            v = z[t][s + 60:s + d - 60]
            each[t].append(mean(v))
            turn = np.degrees(np.angle(np.exp(1j * np.unwrap(np.angle(v))[-1]) / np.exp(1j * np.unwrap(np.angle(v))[0])))
            whole = np.degrees(np.unwrap(np.angle(v[::10]))[-1] - np.unwrap(np.angle(v[::10]))[0])
            print(f"{t} {WHALE[t]:8} rest at {s:5}: back to {np.degrees(np.angle(mean(v))) % 360:4.0f} degrees, steadiness R {abs(mean(v)):.2f}, turned {whole:+5.0f} degrees from start to end")
    a, b, names = [], [], []
    for p, q, off in PAIRS:
        x, y = [], []
        for s, d in RESTS[p]:
            for u, e in RESTS[q]:
                if abs(u + off - s) <= 30:
                    lo, hi = int(max(s, u + off)) + 60, int(min(s + d, u + e + off)) - 60
                    v, w = z[p][lo:hi], z[q][lo - int(round(off)):hi - int(round(off))]
                    r = mean(v * np.conj(w))
                    print(f"   {WHALE[p]} and {WHALE[q]} at {s}: angle between the backs {np.degrees(np.angle(r)) % 360:4.0f}, steadiness {abs(r):.2f}")
                    x.append(unit(mean(v)))
                    y.append(unit(mean(w)))
                    names.append(r)
        a.append(np.array(x))
        b.append(np.array(y))
    null = matchings(a, b)
    print(f"1. companion: likeness of the angle over common rests {together(a, b):.2f}, other matchings {null.mean():.2f}, p {np.mean(null >= together(a, b) - 1e-9):.4f} of {len(null)}")
    for name, group in (("tags", {t: [t] for t in RESTS}), ("whales", {w: [t for t in RESTS if WHALE[t] == w] for w in set(WHALE.values())})):
        d = np.array([unit(np.sum([unit(x) for t in ts for x in each[t]])) for ts in group.values()])
        print(f"2. compass, {name}: one way {abs(mean(d)):.2f} toward {np.degrees(np.angle(mean(d))) % 360:.0f}, one axis {abs(mean(d ** 2)):.2f} along {np.degrees(np.angle(mean(d ** 2))) / 2 % 180:.0f}, p {np.mean(chance(len(d)) >= compass(d)):.4f}")


if __name__ == "__main__":
    main()
