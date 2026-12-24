"""After the score, asked by @solucas1 in #2560: what does the line "2 to 3 kHz above 4 to 4.7 kHz" of tracks.py drop, and what becomes of A, B and C without it?

    python3 dolphins.py steps CLICKS SITE all|filter TRACKS OUT.csv      how even the clicks of each track are. CLICKS: folder of scan.py, TRACKS: folder of whales-SITE.csv
    python3 dolphins.py score FILTERED UNFILTERED                       folders with the tables of tracks.py and steps-SITE.csv, here . and unfiltered

The tables in unfiltered come from tracks.py with that line replaced by m = np.ones(len(d), bool).

Evenness: for a click 0.7 to 1.3 middle intervals after the last one, by how much of the middle interval it differs from the interval before (median).
A whale is even. Clicks at random are not, they give 17%."""
import csv
import glob
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import more
import pace
import tracks

EVEN = 0.10
SITES = "canyon2018", "rest2018", "canyon2019", "slope2019"


def steps(a):
    path, rows, use = a
    z = np.load(path)
    d, t = z["d"], z["t"]
    n = len(t) / float(z["seconds"])
    if use == "filter":
        m = d[:, 11] > d[:, 13]
        d, t = d[m], t[m]
    s = tracks.sine(d)
    begin = tracks.datetime.strptime(Path(path).stem[5:], "%Y_%m%d_%H%M%S").replace(tzinfo=tracks.timezone.utc).timestamp()
    out = []
    for r in rows:
        lo, hi, m = float(r["first"]) - begin, float(r["last"]) - begin, float(r["interval"])
        k = (t >= lo) & (t <= hi) & (abs(s - float(r["sine"])) < tracks.HALF)
        i = np.diff(t[k])
        ok = (i > 0.7 * m) & (i < 1.3 * m)
        j = ok[1:] & ok[:-1]
        out.append([r["whale"], f"{np.median(abs(np.diff(i))[j]) / m if j.sum() >= 10 else np.nan:.4f}", int(j.sum()), f"{np.mean(d[k, 11] > d[k, 13]):.3f}", f"{n:.2f}"])
    return out


def make(clicks, site, use, folder, out):
    by = {}
    for r in csv.DictReader(open(f"{folder}/whales-{site}.csv")):
        by.setdefault(r["file"], []).append(r)
    with Pool(3) as p, open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("whale unevenness steps share_low clicks_per_second".split())
        for o in p.imap(steps, [(f"{clicks}/SHRU_{n}.npz", v, use) for n, v in sorted(by.items())]):
            w.writerows(o)


class Even(pace.Gulf):
    """only tracks whose clicks are even"""
    def __init__(self, data, sites):
        self.even = np.concatenate([[float(r["unevenness"]) < EVEN for r in csv.DictReader(open(f"{data}/steps-{s}.csv"))] for s in sites])
        super().__init__(data, sites)
        self.good &= self.even
        m = self.good[self.I] & self.good[self.J]
        self.I, self.J = self.I[m], self.J[m]
        self.settle()


def rare(G, least=5):
    """A without the days on which fewer than five pairs were heard"""
    k = np.bincount(G.day[G.I], minlength=len(G.names))
    w = G.z[G.I] ** 2 + G.z[G.J] ** 2
    few = k[G.day[G.I]] < least
    return G.at_once(~few), len(set(G.day[G.I][few])), few.sum(), (w / 2)[few].sum() / (w / 2).sum()


def score(folders):
    for name, data in zip(("with the filter, as published", "without the filter"), folders):
        print(name)
        for s in SITES:
            u = np.array([float(r["unevenness"]) for r in csv.DictReader(open(f"{data}/steps-{s}.csv"))])
            print(f"   {s:11s} {len(u):5d} tracks, {np.mean(~(u < EVEN)):4.0%} uneven (10% or more), middle of the even ones {np.median(u[u < EVEN]):.1%}")
    rng = np.random.default_rng(0)
    t = np.cumsum(rng.exponential(1 / 3, 200000))
    i = np.diff(t) / 0.7
    ok = (i > 0.7) & (i < 1.3)
    print(f"   clicks at random, 3 a second: {np.median(abs(np.diff(i))[ok[1:] & ok[:-1]]):.1%}")
    for title, data, kind in (("1. as published", folders[0], pace.Gulf), ("2. filter, and only even tracks", folders[0], Even), ("3. no filter", folders[1], pace.Gulf), ("4. no filter, only even tracks", folders[1], Even)):
        more.Gulf = kind
        G, N = kind(data, more.SITES), more.new_days(data)
        a, b, c, d = G.planned()
        print(f"{title}\n   new hours\n     A {pace.text(a)}\n       without the heaviest day {pace.text(b)}\n     B {pace.text(c).replace('pairs', 'steps')}\n     C {pace.text(d).replace('pairs', 'moments')}, {d[6]:.1%} of the squared error")
        a, b, c, d = N.planned()
        r, n, m, w = rare(G)
        print(f"     A without the {n} days with fewer than 5 pairs ({m} pairs) {pace.text(r)}")
        print(f"   new days\n     A {pace.text(a)}\n       without the heaviest day {pace.text(b)}\n     C {pace.text(d).replace('pairs', 'moments')}", flush=True)


def limits(data):
    global EVEN
    print("The limit for even tracks, with the filter, new hours")
    for EVEN in (0.06, 0.08, 0.10, 0.12, 0.15):
        G = Even(data, more.SITES)
        print(f"   {EVEN:.0%}: A {pace.text(G.at_once())}\n        C {pace.text(G.beyond(G.ahead())).replace('pairs', 'moments')}", flush=True)
    EVEN = 0.10


if __name__ == "__main__":
    if sys.argv[1] == "steps":
        make(*sys.argv[2:7])
    else:
        score(sys.argv[2:4])
        limits(sys.argv[2])
