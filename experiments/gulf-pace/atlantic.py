"""The same comparison off Blake Escarpment: is a whale more like itself some minutes later than like the whales around it? Written after the score, without a vote.

    python3 atlantic.py tables TRACKS SITE       TRACKS: pickle of adeon/scan.py. Writes the tables of tracks.py for it
    python3 atlantic.py score SITE [SITE ...]    these sites, the Gulf of Mexico in the same way, and the two against each other

ble508 is the only recorder there with files of 19 minutes. The others stop after 9, which allows no more than two minutes ahead."""
import csv
import gzip
import itertools
import pickle
import re
import sys
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from pace import Gulf
from selves import like, moments
from tracks import LONG, SHORT, STEP, TOGETHER, WINDOW, repeats, twin

HERE = Path(__file__).resolve().parent
GULF = "rest2018", "canyon2019", "slope2019"
BACK = 180                                                # s. Shorter windows than in selves.py, so that more whales of a 19 minute file count
SURE = 15.0                                               # degrees between two whales


def tables(source, site):
    whales, minutes, pairs = [], [], []
    for f, (L, *_) in sorted(pickle.load(open(source, "rb"))["files"].items()):
        name = re.search(r"\d{8}T\d{6}", f).group()
        begin, W = datetime.strptime(name, "%Y%m%dT%H%M%S").replace(tzinfo=timezone.utc).timestamp(), []
        for w in L:
            t, rows = np.asarray(w["t"], float), []
            for a in np.arange(t[0], t[-1] - WINDOW + 1, STEP):
                g = np.diff(t[(t >= a) & (t < a + WINDOW)])
                g = g[(g > SHORT) & (g < LONG)]
                if len(g) >= 8:
                    rows.append((a + WINDOW / 2, np.median(g)))
            if len(rows) >= 8:
                W.append((t, rows, np.degrees(np.angle(np.exp(1j * np.radians(np.asarray(w["az"], float))).mean()))))
        n = len(whales)
        for k, (t, rows, az) in enumerate(W):
            whales.append((n + k, name, round(begin + t[0]), round(begin + t[-1]), f"{np.median([p for _, p in rows]):.4f}", f"{az % 360:.0f}"))
            minutes += [(n + k, round(begin + a), f"{p:.4f}") for a, p in rows]
        for (i, (a, _, x)), (j, (b, _, y)) in itertools.combinations(enumerate(W), 2):
            lo, hi, angle = max(a[0], b[0]), min(a[-1], b[-1]), abs((x - y + 180) % 360 - 180)
            if hi - lo >= TOGETHER and angle >= SURE:
                pairs.append((n + i, n + j, round(hi - lo), f"{2 * np.sin(np.radians(angle / 2)):.3f}", f"{repeats(a, b, lo, hi):.2f}", f"{twin(a, b, lo, hi):.3f}"))
    save = lambda f, head, rows: (lambda w: (w.writerow(head), w.writerows(rows)))(csv.writer(f, lineterminator="\n"))
    with open(HERE / f"whales-{site}.csv", "w") as f:
        save(f, ["whale", "file", "first", "last", "interval", "bearing"], whales)
    with gzip.GzipFile(HERE / f"minutes-{site}.csv.gz", "wb", mtime=0) as z:
        z.write(("whale,time,interval\n" + "".join(",".join(map(str, r)) + "\n" for r in minutes)).encode())
    with open(HERE / f"pairs-{site}.csv", "w") as f:
        save(f, ["whale", "other", "seconds", "apart", "repeats", "twin"], pairs)
    print(f"{site}: {len(whales)} whales, {len(pairs)} pairs")


def draws(G, o, seed, reps=4000):
    """the difference itself less companion, whole days drawn anew"""
    i = o[:, 0].astype(int)
    w = o[:, 4] / np.bincount(i, o[:, 4])[i]
    k = np.unique(G.day[i], return_inverse=True)[1]
    n = k.max() + 1
    x, y, l = o[:, 1], o[:, 2], o[:, 3]
    P = np.column_stack([np.bincount(k, w * v, n) for v in (x * l, (x * x + l * l) / 2, y * l, (y * y + l * l) / 2)])
    f = lambda D: (lambda q: q[:, 0] / q[:, 1] - q[:, 2] / q[:, 3])(D @ P)
    rng = np.random.default_rng(seed)
    return f(np.ones((1, n)))[0], f(np.array([np.bincount(rng.integers(n, size=n), minlength=n) for _ in range(reps)], float))


def score(sites, lags=(120, 300, 480, 600)):
    warnings.simplefilter("ignore")
    A, M = Gulf(HERE, sites), Gulf(HERE, GULF)
    for lag in lags:
        r = []
        print(f"{lag / 60:.0f} minutes ahead")
        for name, G, seed in ((" ".join(sites), A, 1), ("Gulf of Mexico", M, 2)):
            o = moments(G, lag, BACK, 60.0)
            if not len(o) or len(set(o[:, 0])) < 15:
                print(f"  {name}: too few whales")
                continue
            a, (lo, hi), whales, days = like(G, o)
            print(f"  {name}: " + ", ".join(f"{n} {x:+.2f} ({p:+.2f} to {q:+.2f})" for n, x, p, q in zip(("itself", "companion", "difference"), a, lo, hi)) + f", {whales} whales, {days} days")
            r.append(draws(G, o, seed))
        if len(r) == 2:
            d = r[0][1] - r[1][1]
            print(f"  the difference here less the difference in the Gulf of Mexico: {r[0][0] - r[1][0]:+.2f} ({np.percentile(d, 2.5):+.2f} to {np.percentile(d, 97.5):+.2f})")


if __name__ == "__main__":
    what, *rest = sys.argv[1:]
    tables(*rest) if what == "tables" else score(rest)
