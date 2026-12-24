"""Checks after the score, without a vote.    python3 after.py DATA SITE [SITE ...]"""
import csv
import sys

import numpy as np

from pace import Gulf, text


def main(data, sites):
    G = Gulf(data, sites)
    say = lambda name, r: print(f"  {name}: {text(r)}")
    apart, twin = {}, {}
    n = 0
    for s in sites:
        for q in csv.DictReader(open(f"{data}/pairs-{s}.csv")):
            k = n + int(q["whale"]), n + int(q["other"])
            apart[k], twin[k] = float(q["apart"]), float(q["twin"])
        n += sum(1 for _ in open(f"{data}/whales-{s}.csv")) - 1
    a, e = np.array([apart[k] for k in zip(G.I, G.J)]), np.array([twin[k] for k in zip(G.I, G.J)])
    print("A, the pace of two whales heard at once")
    say("all", G.at_once())
    for c, s in enumerate(sites):
        if len(sites) > 1 and (G.site[G.I] == c).any():
            say(f"{s} alone", G.at_once(G.site[G.I] == c))
    for x in (0.08, 0.12, 0.2):
        say(f"angles {x} apart or more", G.at_once(a >= x))
    for x in (0.21, 0.18):
        say(f"at most {x} of the clicks repeat the other", G.at_once(e <= x))
    c = np.bincount(np.r_[G.I, G.J], minlength=len(G.t))
    w = np.bincount(G.day[G.I], 1 / np.sqrt(c[G.I] * c[G.J]), len(G.names))
    top = np.argsort(-w)
    say("without the three heaviest days", G.at_once(~np.isin(G.day[G.I], top[:3])))
    one = [G.at_once(G.day[G.I] != d, 2)[0] for d in np.unique(G.day[G.I])]
    print(f"  any one day left out: {min(one):+.2f} to {max(one):+.2f}")
    v = [(G.z[G.I[G.day[G.I] == d]] * G.z[G.J[G.day[G.I] == d]]).mean() for d in np.unique(G.day[G.I]) if (G.day[G.I] == d).sum() >= 3]
    print(f"  {np.sum(np.array(v) > 0)} of {len(v)} days with three pairs or more are above 0")
    d = abs(np.exp(G.z[G.I] * G.sd + G.mean[G.I]) - np.exp(G.z[G.J] * G.sd + G.mean[G.J])) * 1000
    m = np.exp(G.z[G.good] * G.sd + G.mean[G.good])
    print(f"  middle interval of a whale {np.median(m):.2f} s (90% from {np.percentile(m, 5):.2f} to {np.percentile(m, 95):.2f}). Two at once differ by {np.median(d):.0f} ms in the middle, any two by {np.median(abs(m[:, None] - m)[np.triu_indices(len(m), 1)]) * 1000:.0f} ms")
    if len(sites) > 1:
        print("whales of the two arrays, 47 km from each other")
        mid = (G.first + G.last) / 2
        ok = G.good[:, None] & G.good & (G.site[:, None] < G.site)
        gap = abs(mid[:, None] - mid) / 3600
        for lo, hi in ((0, 1.5), (1.5, 6), (6, 24)):
            i, j = np.nonzero(ok & (gap >= lo) & (gap < hi))
            if len(i) > 20:
                say(f"{lo:g} to {hi:g} h apart", G.alike(G.z[i], G.z[j], i, j))
        i, j = np.nonzero(np.triu(G.good[:, None] & G.good & (G.site[:, None] == G.site), 1) & (gap < 1.5))
        say("the same array, 0 to 1.5 h apart", G.alike(G.z[i], G.z[j], i, j))
    print("B, changes from five minutes to the next")
    i, j, x, y = G.steps()
    say("all", G.alike(x, y, i, j))
    big = abs(y) > np.percentile(abs(np.r_[x, y]), 75)
    say("when the second whale changes most", G.alike(x[big], y[big], i[big], j[big]))
    f = np.r_[x, y]
    print(f"  a usual change is {np.median(abs(f)):.0%} of the interval")
    print("C, the others beside the own past, 15 minutes ahead")
    keep = G.I, G.J
    G.I, G.J = G.I[a >= 0.08], G.J[a >= 0.08]
    r = G.beyond(G.ahead())
    print(f"  only others 0.08 apart or more: {text(r).replace('pairs', 'moments')}, {r[6]:.1%}")
    G.I, G.J = keep
    h, _ = G.heaviest()
    o = G.ahead()
    r = G.beyond(o[G.day[o[:, 0].astype(int)] != h])
    print(f"  without the heaviest day: {text(r).replace('pairs', 'moments')}, {r[6]:.1%}")


main(sys.argv[1], sys.argv[2:])
