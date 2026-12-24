"""How long does the shared pace last, and is it enough for the forecast? Written after the score, without a vote.

    python3 hours.py DATA SITE [SITE ...]"""
import csv
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

from breaks import angles, rows, two
from pace import AHEAD, BACK, Gulf, text

GAPS = (0, 10), (10, 30), (30, 60), (60, 90), (90, 150), (150, 240), (240, 480), (480, 1200), (1200, 1680)


def files(data, sites):
    f = [f"{s} {q['file']}" for s in sites for q in csv.DictReader(open(f"{data}/whales-{s}.csv"))]
    return np.unique(f, return_inverse=True)[1]


def fade(G, s, reps=2000):
    """likeness of whales of which one had fallen silent before the other was first heard"""
    ok = G.good[:, None] & G.good & (G.site[:, None] == G.site)
    gap = (G.first[None] - G.last[:, None]) / 60                             # from the end of the row to the beginning of the column
    turn = np.array([[np.nan, np.nan] if x is None else [x[0, 1], x[-1, 1]] for x in s])
    o = [("heard at once, by the plan", G.at_once(reps=reps))]
    j, i = np.nonzero(ok & (gap >= 0) & (gap < 10) & (abs(turn[:, None, 1] - turn[None, :, 0]) > 0.1))
    o.append(("0 to 10 min after it, from another angle", G.alike(G.z[i], G.z[j], i, j, reps)))
    for lo, hi in GAPS:
        j, i = np.nonzero(ok & (gap >= lo) & (gap < hi))
        o.append((f"{lo} to {hi} min after it" if hi <= 240 else f"{lo // 60} to {hi // 60} h after it", G.alike(G.z[i], G.z[j], i, j, reps)))
    return o


def other_whales(G, file):
    """whales of the recording that fell silent before this one was heard, without the one that could most easily be itself on its last dive"""
    same = {f: np.nonzero((file == f) & G.good)[0] for f in set(file)}
    level = np.array([p.mean() if len(p) else np.nan for p in G.p])
    mates = defaultdict(list)
    for i, j in zip(G.I, G.J):
        mates[i].append(j), mates[j].append(i)

    def earlier(i, T):
        k = np.array([j for j in same[file[i]] if G.last[j] < G.first[i] - 60 and T - G.last[j] < 5400], int)
        if len(k) < 2:
            return np.nan
        own = G.level(i, -1e12, T, 5)
        return level[np.delete(k, abs(level[k] - own).argmin())].mean()

    now = lambda i, T: np.nanmean([G.level(j, T - BACK, T, 5) for j in mates[i]] or [np.nan])
    return earlier, now


def model(a):
    """paces drawn anew for these whales: a pace of the hour that drifts, one of the whale, slow changes, noise. No whale minds another"""
    G, share, hours, seed = a
    rng = np.random.default_rng(seed)
    mid, common = (G.first + G.last) / 2, np.zeros(len(G.t))
    for c in range(G.site.max() + 1):
        k = np.nonzero(G.site == c)[0]
        k, x, last = k[np.argsort(mid[k])], 0.0, -1e12
        for q in k:
            r = np.exp(-(mid[q] - last) / 3600 / hours)
            x, last = r * x + np.sqrt(1 - r * r) * rng.normal(), mid[q]
            common[q] = x
    old = G.p
    m = np.array([np.median(p) if len(p) else np.nan for p in old])
    spread = np.nanstd((m - G.mean)[G.good])
    new = []
    for q, (t, p) in enumerate(zip(G.t, old)):
        x = np.zeros(len(t))
        for n in range(1, len(t)):
            r = np.exp(-(t[n] - t[n - 1]) / 600)
            x[n] = r * x[n - 1] + rng.normal() * np.sqrt(1 - r * r)
        own = np.sqrt(share) * common[q] + np.sqrt(1 - share) * rng.normal()
        new.append(G.mean[q] + spread * 0.85 * own + 0.05 * x + 0.06 * rng.normal(size=len(t)))
    G.p = new
    G.settle()
    out = G.at_once(reps=2)[0], G.beyond(G.ahead(), 2)
    G.p = old
    G.settle()
    return out[0], out[1][0], out[1][6]


def main(data, sites):
    G, file = Gulf(data, sites), files(data, sites)
    s = angles(G, data, sites)
    print("1. Two whales of one array, by the time from the last click of the one to the first of the other")
    for name, r in fade(G, s):
        print(f"  {name}: {text(r)}")
    print("2. The forecast 15 minutes ahead from whales that fell silent before this one was heard")
    earlier, now = other_whales(G, file)
    o = rows(G, earlier)
    r = G.beyond(o)
    print(f"  without the one whose pace is nearest to its own, which could be itself on its last dive: {text(r).replace('pairs', 'moments')}, {r[6]:.1%}")
    print("  both in one forecast, those heard now and those silent: " + two(G, rows(G, lambda i, T: (now(i, T), earlier(i, T)))))
    print("3. Is a pace of the hour enough? Drawn paces, no whale minds another. Seen:", f"likeness {G.at_once(reps=2)[0]:+.2f}, coefficient {G.beyond(G.ahead(), 2)[0]:+.2f}")
    with Pool() as pool:
        for share, hours in ((0.6, 2), (0.8, 2), (0.8, 6)):
            r = np.array(pool.map(model, [(G, share, hours, k) for k in range(200)]))
            q = np.percentile(r, [2.5, 50, 97.5], 0)
            print(f"  the hour has {share:.0%} of the spread and drifts over {hours} h: likeness {q[1, 0]:+.2f} ({q[0, 0]:+.2f} to {q[2, 0]:+.2f}), coefficient {q[1, 1]:+.2f} ({q[0, 1]:+.2f} to {q[2, 1]:+.2f}), squared error {q[1, 2]:.1%}")


if __name__ == "__main__":
    import warnings
    warnings.simplefilter("ignore")
    main(sys.argv[1], sys.argv[2:])
