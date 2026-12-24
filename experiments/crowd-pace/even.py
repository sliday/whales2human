"""The tests again without tracks whose clicks are not even. Asked after the score, when a question of @solucas1 in #2560 showed that some tracks are chance rhythms in dolphin clicks.   python3 even.py

A track is even if one interval differs from the next by less than 10% of its length (median). A sperm whale has about 3%, clicks at random have 17%.
Gulf of Mexico: steps-SITE.csv of gulf-pace/dolphins.py. Elsewhere atlantic-even.csv.gz, the same measure for the rows of atlantic.csv.gz. An empty value: the clicks of 1,241 whales of the Northeast Channel were not at hand."""
import csv
import gzip
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np

import crowd
from crowd import GULF, HERE, NEW, Gulf, read_atlantic, slope

sys.path.insert(0, str(GULF))
import dolphins  # noqa: E402

CONTROL = "with nobody else at the same time"


def show(name, r):
    print(f"  {name:58s} {r[0]:+.1f}% ({r[1]:+.1f} to {r[2]:+.1f}), {r[3]} whales, {r[4]} days", flush=True)
    return r


def gulf(limit=0.10):
    """as crowd.gulf: tracks that are not even are neither a whale nor company"""
    dolphins.EVEN, crowd.Gulf = limit, dolphins.Even
    try:
        return crowd.gulf(NEW)
    finally:
        dolphins.EVEN, crowd.Gulf = 0.10, Gulf


def atlantic(limit=0.10):
    """region: interval, others, recorder, day of the even tracks, share of tracks that are not even by company, number measured"""
    u = np.array([float(r["unevenness"] or "nan") for r in csv.DictReader(gzip.open(HERE / "atlantic-even.csv.gz", "rt"))])
    rows = list(csv.DictReader(gzip.open(HERE / "atlantic.csv.gz", "rt")))
    region, rec = np.array([crowd.REGIONS.get(r["region"], r["region"]) for r in rows]), np.array([r["recorder"] + r["recording"] for r in rows])
    out = {}
    for g, (y, n, unit, day) in read_atlantic().items():
        k = region == g
        assert k.sum() == len(y)
        bad, m = u[k] >= limit, np.isfinite(u[k])
        c = Counter(rec[k][~bad])
        out[g] = y.astype(float)[m & ~bad], np.array([c[r] - 1.0 for r in rec[k][m & ~bad]]), unit[m & ~bad], day[m & ~bad], [np.mean(bad[m & (np.minimum(n.astype(int), 5) == q)]) for q in range(6) if (m & (np.minimum(n.astype(int), 5) == q)).any()], m.sum()
    return out


def main():
    G, _, y, n, once, apart, unit, day = crowd.gulf(NEW)
    print("Gulf of Mexico, new hours")
    show("as scored", slope(y, n, unit, day))
    show(CONTROL, slope(*(v[once == 0] for v in (y, n, unit, day))))
    F = Gulf(GULF, ("canyon2018",))
    first = {F.names[d] for d in F.day}
    for limit in (0.10, 0.06, 0.08, 0.12, 0.15):
        G, _, y, n, once, apart, unit, day = gulf(limit)
        print(f" only even tracks, limit {limit:.0%}")
        show("each doubling", slope(y, n, unit, day))
        show(CONTROL, slope(*(v[once == 0] for v in (y, n, unit, day))))
        print(f"  middle interval with none within half an hour {np.exp(np.median(y[n == 0])):.3f} s ({(n == 0).sum()} whales), with eleven or more {np.exp(np.median(y[n >= 11])):.3f} s ({(n >= 11).sum()})")
        if limit == 0.10:
            used = np.array([G.names[int(d)] in first for d in day])
            show("against whales of the same day", slope(y, n, day, day))
            show("no other whale within 0.08 in angle", slope(*(v[apart >= 0.08] for v in (y, n, unit, day))))
            show("without the dates of the first files", slope(*(v[~used] for v in (y, n, unit, day))))
            show("  the same, " + CONTROL, slope(*(v[~used & (once == 0)] for v in (y, n, unit, day))))
            show("without intervals above 0.8 s", slope(*(v[y < np.log(0.8)] for v in (y, n, unit, day))))
    for limit in (0.10, 0.08, 0.12):
        for g, (y, n, unit, day, bad, m) in atlantic(limit).items():
            if limit == 0.10:
                print(f"{g}: {m} whales measured, not even with 0, 1, 2, 3, 4, 5 or more others: {', '.join(f'{100 * b:.0f}%' for b in bad)}")
            r = show(f"{g}, limit {limit:.0%}, 98.33%", slope(y, n, unit, day, 98.33))
            if limit == 0.10:
                show("  against whales of the same day", slope(y, n, day, day))


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    main()
