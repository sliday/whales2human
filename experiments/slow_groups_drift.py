"""How much the pace changes inside a file, in development voices. No held-out sound. Usage: slow_groups_drift.py [TABLES LIST.csv]
Reads slow-groups-aeon.csv (14 July 2023) and, if given, the development tables of slow_groups_sound.py. Voices: those that count in the main test.
one-beat gap  0.7 to 1.3 beats of the file. At least 6 are needed, and 4 pairs of neighbours.
jitter        square root of half the mean squared difference between neighbouring one-beat gaps
drift         square root of the variance of the one-beat gaps less jitter squared, with a minus sign if that is below 0
noise         the same drift when the one-beat gaps of each voice come in random order (999 times), so there is none"""
import csv, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import slow_groups as G


def change(g, near):
    """drift and jitter of one-beat gaps g, near: positions whose next gap is a one-beat gap too"""
    j = .5 * np.mean((g[near + 1] - g[near]) ** 2); v = g.var(ddof=1) - j
    return np.sign(v) * abs(v) ** .5, j ** .5


def gaps(t, m):
    g = np.diff(t) / m; one = (g > .7) & (g < 1.3); near = np.flatnonzero(one[1:] & one[:-1])
    return (g[one], np.cumsum(one)[near] - 1) if one.sum() >= 6 and len(near) >= 4 else None


def show(name, voices):
    rng = np.random.default_rng(20261223)
    V = [x for t, end in voices if G.voice(t, end) and (x := gaps(t, G.beat(t)))]; a = 100 * np.array([change(*x) for x in V])
    none = 100 * np.array([[change(rng.permutation(g), near)[0] for _ in range(999)] for g, near in V]); q = lambda x: " / ".join(f"{y:+.1f}" for y in np.quantile(x, [.25, .5, .75]))
    print(f"{name}: {len(V)} voices. drift, % of a beat: quartiles {q(a[:, 0])}, above 6% {np.mean(a[:, 0] > 6):.0%}, above 7% {np.mean(a[:, 0] > 7):.0%}. jitter: quartiles {q(a[:, 1])}")
    print(f"   if no voice drifted: quartiles {q(none)}, above 6% {np.mean(none > 6):.0%}, above 7% {np.mean(none > 7):.0%}")
    print("   " + str([(round(float(max(d, 0)), 1), round(float(j), 1)) for d, j in a[np.argsort(a[:, 1])]]))


if __name__ == "__main__":
    J = defaultdict(list)
    if len(sys.argv) > 2:
        import slow_groups_sound as S
        files = S.listed(sys.argv[2], "dev"); S.scanned(files, Path(sys.argv[1])); place = S.places(); V = []
        for n, _ in files:
            z = np.load(Path(sys.argv[1]) / (n[:-5] + ".npz"))
            for q in S.find(z, place).values(): V += [(q[q[:, 5] == v, 0], float(z["seconds"])) for v in np.unique(q[:, 5])]
        show("Norway, 16 to 22 December 2023", V)
    for r in csv.DictReader(open(Path(__file__).with_name("slow-groups-aeon.csv"))): J[r["file"], r["bearing"]].append(float(r["second"]))
    show("14 July 2023", [(np.array(t), 533.) for t in J.values()])
