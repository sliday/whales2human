"""Checks made after the score. Needs the clicks from start_stop.py clicks.

    python3 after.py true WORK YEAR [WORK YEAR ...]      how many of the starts and stops can be the ends of a hunt
    python3 after.py swap YEAR [YEAR ...]                a stop, then another whale's start: other ways to work out chance, and the reverse"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import start_stop as T


def tracks(a):
    """For every whale of a recording, the steps of 5 s with two clicks or more, and those with any click at all"""
    path, cal = a
    z = np.load(path)
    d, steps = z["d"], len(z["noise"]) // T.BIN
    if len(d):
        d, u = T.lander.directions(d, cal, 11.8)
    if len(d) < 40 or steps < 2 * T.MINUTE + 1:
        return path.stem, steps, []
    e = np.arange(steps + 1) * T.BIN
    return path.stem, steps, [(np.histogram(x, e)[0]) for _, x in T.whales(d[:, 0].astype(float), T.lander.azel(u, cal["up"])[0])]


def load(args):
    arrays, jobs = json.loads((T.HERE / "array.json").read_text()), []
    for work, year in zip(args[::2], args[1::2]):
        cal = {k: np.array(v) for k, v in arrays[year].items()}
        jobs += [(f, cal) for f in sorted(Path(work).glob("clicks/*.npz"))]
    with Pool(4) as p:
        return p.map(tracks, jobs, chunksize=20)


def true(args):
    """A whale starts about 1.65 hunts in an hour of clicking. The rest of what we count are whales that turned to or away from us."""
    starts = hours = 0
    for _, steps, W in load(args):
        for n in W:
            k = np.convolve(n >= 2, np.ones(3), "same") > 0                                    # clicking, short gaps filled
            lo, hi = T.MINUTE, steps - T.MINUTE
            hours += k[lo:hi].sum() * T.BIN / 3600
            starts += sum(n[i] >= 2 and not (n[i - T.MINUTE:i] >= 2).any() and (n[i:i + T.MINUTE] >= 2).sum() >= 5 for i in range(lo, hi))
    print(f"{starts} starts in {hours:.0f} h of clicking, {starts / hours:.1f} an hour. A whale makes about 1.65 (Watwood et al. 2006), so at most about {1.65 * hours / starts:.0%} are the start of a hunt")


def swap(years):
    """Chance from the places of all events in recordings of the same length, whales more than 30 degrees apart"""
    import csv
    import re
    for ys in [[y] for y in years] + [years]:
        out = []
        for y in ys:
            E, L = {}, {}
            for r in csv.DictReader(open(T.HERE / f"{y}-events.csv")):
                E.setdefault(r["recording"], []).append((int(r["whale"]), r["kind"], int(r["step"]), float(r["bearing"])))
            for r in csv.DictReader(open(T.HERE / f"{y}-recordings.csv")):
                if int(r["whales"]) > 1 and r["recording"] in E:
                    week = int(np.datetime64("-".join(re.search(r"(\d{4})(\d\d)(\d\d)T", r["recording"]).groups())).astype(int)) // 7
                    L.setdefault(round(int(r["steps_of_5s"]) / 10), []).append((week, E[r["recording"]]))
            for R in L.values():
                P = {k: np.sort([p for _, e in R for _, kind, p, _ in e if kind == k]) for k in ("start", "stop")}
                if min(map(len, P.values())) < 50:
                    continue
                for week, e in R:
                    row = [week]
                    for a, b in (("stop", "start"), ("start", "stop")):
                        n = seen = chance = 0
                        for i, k, p, g in e:
                            if k == a:
                                n += 1
                                for j, l, q, h in e:
                                    if l == b and i != j and abs(T.turn(g - h)) > 30:
                                        seen += 0 <= q - p < T.MINUTE
                                        chance += (np.searchsorted(P[b], p + T.MINUTE) - np.searchsorted(P[b], p)) / len(P[b])
                        row += [seen, chance, n]
                    out.append(row)
        W = np.array(out)
        u, k = np.unique(W[:, 0], return_inverse=True)
        S = np.array([np.bincount(k, W[:, c]) for c in range(1, 7)])
        g = np.random.default_rng(0).integers(0, len(u), (4000, len(u)))
        text = []
        for c, name in ((0, "stop, then a start"), (3, "start, then a stop")):
            x, y, n = S[c], S[c + 1], S[c + 2]
            q = np.percentile(100 * (x - y)[g].sum(1) / n[g].sum(1), [2.5, 97.5])
            text.append(f"{name} {100 * (x - y).sum() / n.sum():+.1f} in 100 [{q[0]:+.1f}, {q[1]:+.1f}] {x.sum():.0f} pairs, {y.sum():.0f} by chance")
        print(f"  {' '.join(ys):16s}", " | ".join(text))


if __name__ == "__main__":
    {"true": true, "swap": swap}[sys.argv[1]](sys.argv[2:])
