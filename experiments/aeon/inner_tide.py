"""Could a tide that keeps its phase give the common course inside the Gulf?    python3 inner_tide.py inner-tracks.csv.gz

A tide brings the same current back every 12.42 hours, for months. So whales of one recorder, three days apart or more, would swim alike at the same phase
and opposite ways half a period later. Planted: drifts are shuffled among all whales, then a tide of random direction and shape is added for each recorder,
so strong that two whales of one recording score about what they do score, once steady and once with the strength of spring and neap."""
import sys

import numpy as np

import aeon

F = aeon.F

M2, SPRING = 12.4206, 14.765 * 24


def table(path):
    W = []
    for (name, day), whales in F.read(path)[0].items():
        s = name.split(".")[1]
        hour = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")
        W += [(day[:-8] + name.split(".")[0], day, name, hour, w[:, 1].mean(), F.drift(w)[0]) for w in whales if len(w) >= 4]
    return [np.array(v) for v in zip(*W)]


U, D, R, H, B, Z = table(sys.argv[1])
i, j = np.nonzero((U[:, None] == U) & np.tri(len(U), k=-1, dtype=bool) & (abs(F.turn(B[:, None] - B)) >= F.APART))
c, gap, one = np.cos(np.radians(B[i] - B[j])), abs(H[i] - H[j]), R[i] == R[j]
phase = abs((gap / M2 + .5) % 1 - .5) * M2
same, half = (gap >= 72) & (phase < 1.5), (gap >= 72) & (phase > M2 / 2 - 1.5)


def score(z, k):
    n = c[k] * z[i[k]] * z[j[k]]
    return n.sum() / abs(n).sum()


def both(z):
    return score(z, one), score(z, same) - score(z, half)


if __name__ == "__main__":
    print("found: one recording %+.2f, three days apart or more, same phase less opposite phase %+.3f" % both(Z))
    rng = np.random.default_rng(0)
    for name, neap in (("steady tide", 1.), ("neap half as strong as spring", .5)):
        for size in (1.0, 1.5, 2.0):
            out = []
            for _ in range(20):
                z = rng.permutation(Z)
                for u in np.unique(U):
                    k = U == u
                    a, p, e = rng.uniform(0, 2 * np.pi, 2).tolist() + [rng.uniform(-.5, .5)]
                    t = 2 * np.pi * H[k] / M2 + p
                    x, y = np.cos(t), e * np.sin(t)
                    b = np.radians(B[k])
                    s = size * (1 + neap + (1 - neap) * np.cos(2 * np.pi * H[k] / SPRING + rng.uniform(0, 6.28))) / 2
                    z[k] += s * ((x * np.cos(a) - y * np.sin(a)) * np.cos(b) - (x * np.sin(a) + y * np.cos(a)) * np.sin(b))
                out.append(both(np.clip(z, -F.CUT, F.CUT)))
            o = np.array(out)
            print(f"planted, {name}, {size:.1f} errors of a drift: one recording {o[:, 0].mean():+.2f}, days apart {o[:, 1].mean():+.3f} ({o[:, 1].min():+.3f} to {o[:, 1].max():+.3f})")
