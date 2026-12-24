"""Does another whale leave the surface when one does? See plan.md.

    python3 step.py table out.csv.gz NAME=tracks.pkl [...]     descents from the tracks of ../adeon/scan.py
    python3 step.py count descents.csv.gz                      descents, pairs and days. No moment is compared
    python3 step.py score descents.csv.gz                      the planned score, once"""
import csv
import gzip
import pickle
import re
import sys

import numpy as np

STEP, LEAST = 20.0, 3                          # s, and clicks with an echo in each step
RATE, OFF, LONG, DEEPER, SHALLOW = (0.6, 2.2), 20.0, 60.0, 60.0, 650.0     # m/s, m off the line, s, m gained, first depth in m
APART, OVER = 8.0, 30.0                        # two whales: degrees between their bearings, and seconds in which both are heard
NEAR, FAR = 3.0, 20.0                          # minutes
REPS = 4000
HEAD = "deployment,file,left,rate,from,to,first_depth,last_depth,range,bearing,start,end".split(",")


def descent(w):
    """The longest steady way down at the beginning of a track, as rate and moment at depth 0"""
    p = w["paired"]
    t, z = w["t"][p], w["dep"][p]
    if len(t) < 15:
        return None
    b = np.floor(t / STEP)
    u, n = np.unique(b, return_counts=True)
    u = u[n >= LEAST]
    T, Z = np.array([t[b == q].mean() for q in u]), np.array([np.median(z[b == q]) for q in u])
    for e in range(len(T), 3, -1):
        a, c = np.polyfit(T[:e], Z[:e], 1)
        if RATE[0] <= a <= RATE[1] and np.median(abs(Z[:e] - a * T[:e] - c)) < OFF and T[e - 1] - T[0] >= LONG and Z[e - 1] - Z[0] >= DEEPER and Z[0] < SHALLOW:
            return -c / a, a, T[0], T[e - 1], Z[0], Z[e - 1], np.median(w["r"][p]), np.median(w["az"][p]), w["t"][0], w["t"][-1]


def table(out, sources):
    with gzip.open(out, "wt", newline="") as f:
        o = csv.writer(f)
        o.writerow(HEAD)
        for s in sources:
            name, path = s.split("=")
            files = pickle.load(open(path, "rb"))["files"]
            for k in sorted(files):
                for w in files[k][0]:
                    d = descent(w)
                    if d is not None:
                        o.writerow([name, re.search(r"\d{8}T\d{6}", k).group(), *(f"{v:.2f}" for v in d)])


def load(path):
    rows = list(csv.DictReader(gzip.open(path, "rt")))
    d = {k: np.array([float(r[k]) for r in rows]) for k in HEAD[2:]}
    d["file"] = np.array([f"{r['deployment']} {r['file']}" for r in rows])
    d["day"] = np.array([f[:-7] for f in d["file"]])
    return d


def both(d, i, j):
    return np.minimum(d["end"][i], d["end"][j]) - np.maximum(d["start"][i], d["start"][j]) >= OVER


def pairs(d):
    """Two whales on their way down in one file: indices, and minutes between the moments they left the surface"""
    i, j = np.triu_indices(len(d["left"]), 1)
    m = (d["file"][i] == d["file"][j]) & (abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180) >= APART) & both(d, i, j)
    return i[m], j[m]


def chance(d):
    """Of two whales of different days, put into one file: how many are less than NEAR apart, for one that is NEAR to FAR apart"""
    i, j = np.triu_indices(len(d["left"]), 1)
    kind = np.char.partition(d["file"], " ")[:, 0]
    m = (d["day"][i] != d["day"][j]) & (kind[i] == kind[j]) & both(d, i, j)
    g = abs(d["left"][i[m]] - d["left"][j[m]]) / 60
    return (g < NEAR).sum() / ((g >= NEAR) & (g < FAR)).sum()


def excess(d, i, j, reps=REPS, seed=0):
    """Pairs less than NEAR apart beyond chance, for 100 whales on their way down. Whole days are drawn"""
    g, c = abs(d["left"][i] - d["left"][j]) / 60, chance(d)
    u, k = np.unique(d["day"], return_inverse=True)
    n = np.bincount(k, minlength=len(u))
    a, b = (np.bincount(k[i][m], minlength=len(u)) for m in (g < NEAR, (g >= NEAR) & (g < FAR)))
    r = np.random.default_rng(seed).integers(len(u), size=(reps, len(u)))
    f = lambda a, b, n: 100 * (a - c * b) / n
    return f(a.sum(), b.sum(), n.sum()), np.percentile(f(a[r].sum(1), b[r].sum(1), n[r].sum(1)), [2.5, 97.5]), a.sum(), c * b.sum(), n.sum(), len(u)


def say(name, d, m=None):
    i, j = pairs(d)
    if m is not None:
        i, j = i[m(i, j)], j[m(i, j)]
    v, q, a, b, n, days = excess(d, i, j)
    print(f"  {name:42s} {a:4d} pairs within {NEAR:.0f} min, {b:6.1f} by chance. For 100 whales {v:+.1f} ({q[0]:+.1f} to {q[1]:+.1f}), {n} whales, {days} days")
    return v, q


def distance(d, i, j):
    p = d["range"] * np.exp(1j * np.radians(d["bearing"]))
    return abs(p[i] - p[j])


def only(d, m):
    return {k: v[m] for k, v in d.items()}


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table(sys.argv[2], sys.argv[3:])
    else:
        d = load(sys.argv[2])
        i, j = pairs(d)
        kind = np.char.partition(d["file"], " ")[:, 0]
        for s in ["all", *dict.fromkeys(kind)]:
            m = np.ones(len(kind), bool) if s == "all" else kind == s
            print(f"  {s:8s} {m.sum()} whales on their way down on {len(set(d['day'][m]))} days, {m[i].sum()} pairs in one file on {len(set(d['day'][i][m[i]]))} days")
        if sys.argv[1] == "score":
            v, q = say("ALL", d)
            print("  ->", "IN STEP" if q[0] > 0 else "APART" if q[1] < 0 else "")
            g = abs(d["left"][i] - d["left"][j]) / 60
            print("  minutes apart 0-1 1-2 2-3 3-5 5-8 8-12 12-20:", np.histogram(g, [0, 1, 2, 3, 5, 8, 12, 20])[0])
            say("less than 1.5 km apart", d, lambda i, j: distance(d, i, j) < 1500)
            say("1.5 km apart or more", d, lambda i, j: distance(d, i, j) >= 1500)
            say("bearings 25 degrees apart or more", d, lambda i, j: abs((d["bearing"][i] - d["bearing"][j] + 180) % 360 - 180) >= 25)
            for s in dict.fromkeys(kind):
                if (kind[i] == s).sum() >= 10:
                    say(s, only(d, kind == s))
