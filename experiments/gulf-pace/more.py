"""The second plan (plan-more.md): the hours of 2018 that had not been searched, and both arrays of 2019.

    python3 more.py count DATA      numbers only
    python3 more.py score DATA"""
import sys
from datetime import datetime, timezone

import numpy as np

import pace
from pace import Gulf, text

SITES = "rest2018", "canyon2019", "slope2019"
SEEN = 86400.0                                            # s. New days: this far from every pair the question was shaped with
LIMIT = 0.15


def new_days(data):
    """the same whales, but only pairs a day or more away from every pair of the first files of 2018"""
    old, G = Gulf(data, ["canyon2018"]), Gulf(data, SITES)
    t = np.maximum(old.first[old.I], old.first[old.J])
    s = np.maximum(G.first[G.I], G.first[G.J])
    m = abs(s[:, None] - t).min(1) >= SEEN
    G.I, G.J = G.I[m], G.J[m]
    return G


def leads(G, step, least):
    """does the change of one whale foretell the next change of the other, beside its own change and pace?"""
    o = []
    for i, j in [*zip(G.I, G.J), *zip(G.J, G.I)]:
        for T in np.arange(max(G.first[i], G.first[j]) + 2 * step, min(G.last[i], G.last[j]) - step + 1, step):
            a, b, c = [G.level(k, T - 2 * step, T - step, least) for k in (i, j)], [G.level(k, T - step, T, least) for k in (i, j)], G.level(i, T, T + step, least)
            if np.isfinite([*a, *b, c]).all():
                o.append((i, b[0] - a[0], b[0] - G.mean[i], 0.0, b[1] - a[1], c - b[0]))
    o = np.array(o)
    o[:, 1:] /= G.sd
    return G.beyond(o)


def count(G, name):
    print(name)
    pace.count(G)


def score(G, name, vote):
    a, b, c, d = G.planned()
    say = lambda x: "too few days, no vote" if a[5] < pace.FEW else vote if x else "NOT CONFIRMED"
    print(f"{name}\nA  two whales at once: {text(a)}\n   without the heaviest day: {text(b)}   {say(a[1] > 0 and b[1] > 0)}")
    print(f"B  changes of five minutes: {text(c).replace('pairs', 'steps')}, has to stay below {LIMIT:+.2f}   {say(c[2] < LIMIT)}")
    print(f"C  the others beside the own past, 15 minutes ahead: {text(d).replace('pairs', 'moments')}, {d[6]:.1%} of the squared error   {say(d[1] > 0)}")
    for w in (300, 600, 1200):
        r = G.beyond(G.ahead(w))
        print(f"   {w / 60:.0f} minutes ahead: {text(r).replace('pairs', 'moments')}, {r[6]:.1%} of the squared error")
    for step, least in ((120, 3), (300, 5)):
        r = leads(G, step, least)
        print(f"   a change of the other, then mine, steps of {step / 60:.0f} minutes: {text(r).replace('pairs', 'moments')}, {r[6]:.1%} of the squared error")


if __name__ == "__main__":
    what, data = sys.argv[1:3]
    hours, days = Gulf(data, SITES), new_days(data)
    if what == "count":
        count(hours, "new hours"), count(days, "new days")
    else:
        score(hours, "new hours", "HELD"), score(days, "new days", "HELD ON NEW DAYS")
