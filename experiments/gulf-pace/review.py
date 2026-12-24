"""Checks asked for by @siriusfreak in the review of #2560, after the score, without a vote.

    python3 review.py"""
import csv
from collections import Counter

import numpy as np

from hours import other_whales, files
from pace import APART, REPEAT, TOGETHER, TWIN, Gulf, text
from selves import like, moments, show

SITES = ["rest2018", "canyon2019", "slope2019"]
G, F = Gulf(".", SITES), Gulf(".", ["canyon2018"])
used = set(F.names[F.day[F.good]])
share = lambda r: f", {r[6]:.1%} of the squared error"
old = np.array([n in used for n in G.names])
c = np.bincount(np.r_[G.I, G.J], minlength=len(G.t))
w = 1 / np.sqrt(c[G.I] * c[G.J])
o = G.ahead()
d = G.day[o[:, 0].astype(int)]
print(f"1. {old[np.unique(G.day[G.I])].sum()} of {len(set(G.day[G.I]))} days have whales of the first files too, {w[old[G.day[G.I]]].sum() / w.sum():.0%} of the weight of A")
print("   A on the other days:", text(G.at_once(~old[G.day[G.I]])))
b = G.beyond(o[~old[d]])
print("   C on the other days:", text(b).replace("pairs", "moments") + share(b))
print("2. Days left out one by one")
for name, count in (("most pairs", Counter(G.names[G.day[G.I]]).most_common(1)[0]), ("most moments of C", Counter(G.names[d]).most_common(1)[0])):
    print(f"   {name}: {count[0]}, {count[1]}")
A = [(G.at_once(G.day[G.I] != k), G.names[k]) for k in np.unique(G.day[G.I])]
C = [(G.beyond(o[d != k]), G.names[k]) for k in np.unique(d)]
r, k = min(A)
print(f"   A is lowest without {k}:", text(r))
r, k = min(C)
print(f"   C is lowest without {k}:", text(r).replace("pairs", "moments") + share(r))
print(f"   lower end of C above 0 in {sum(r[1] > 0 for r, _ in C)} of {len(C)} cases")
q = "20180917"
i = int(np.flatnonzero(G.names == q)[0])
print(f"   without {q}: A", text(G.at_once(G.day[G.I] != i)))
r = G.beyond(o[d != i])
print(f"   without {q}: C", text(r).replace("pairs", "moments") + share(r))
m = moments(G, 600)
show(f"   without {q}, 10 minutes ahead", like(G, m[G.day[m[:, 0].astype(int)] != i]))
print("3. A when the mean of the day is taken off every whale")
z = G.z.copy()
n = np.bincount(G.day[G.good], minlength=len(G.names))
z[G.good] -= (np.bincount(G.day[G.good], G.z[G.good], len(G.names)) / np.maximum(n, 1))[G.day[G.good]]
print("  ", text(G.alike(z[G.I], z[G.J], G.I, G.J)))
print("4. Rules of the pairs")
for rule in ("as scored", "without the limit for repeats, as the plan reads", "pairs without a value for the echo left out"):
    I, J = [], []
    n = 0
    for s in SITES:
        W = sum(1 for _ in open(f"whales-{s}.csv")) - 1
        for p in csv.DictReader(open(f"pairs-{s}.csv")):
            t = float(p["twin"])
            if float(p["seconds"]) >= TOGETHER and float(p["apart"]) >= APART and not t > TWIN and (rule.startswith("without") or float(p["repeats"]) <= REPEAT) and not (rule.startswith("pairs") and np.isnan(t)):
                I.append(n + int(p["whale"])), J.append(n + int(p["other"]))
        n += W
    I, J = np.array(I), np.array(J)
    g = G.good[I] & G.good[J]
    print(f"   {rule}:", text(G.alike(G.z[I[g]], G.z[J[g]], I[g], J[g])))
from breaks import rows, two  # noqa: E402

print("5. Whales that had fallen silent, for the same moments as whales heard now")
earlier, now = other_whales(G, files(".", SITES))
R = rows(G, lambda i, T: (now(i, T), earlier(i, T)))
for name, col in (("those heard now", 0), ("those silent", 1)):
    f = [now, earlier][col]
    r = G.beyond(rows(G, lambda i, T: f(i, T) if np.isfinite([now(i, T), earlier(i, T)]).all() else np.nan))
    print(f"   {name} alone:", text(r).replace("pairs", "moments") + share(r))
print("6. C by whether the day has a scored pair in the first files, asked for by @DenisSergeevitch")
paired = np.isin(G.names[d], F.names[np.unique(F.day[F.I])])
for name, m in (("with", paired), ("without", ~paired)):
    r = G.beyond(o[m])
    print(f"   {name}:", text(r).replace("pairs", "moments") + share(r))
