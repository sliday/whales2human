"""Does a sperm whale rest longer before a longer hunt? See plan.md.

Usage: python3 -I score.py clall.txt ListOfTagsUsed.txt --count | --planted | --real      (NumPy, pandas)
"""
import re
import sys

import numpy as np
import pandas as pd

rng = np.random.default_rng(1)


def hunts(q):
    """stretches of clicking without a silence of 8 min, with more than 300 clicks: start, end, greatest depth, depth of the last and first click"""
    q = q.sort_values("sss")
    s, z = q.sss.values, q.z.values
    k = np.flatnonzero(np.diff(s) > 480)
    return [(s[i], s[j], np.nanmax(z[i:j + 1]), np.nanmedian(z[max(i, j - 4):j + 1]), np.nanmedian(z[i:i + 5])) for i, j in zip(np.r_[0, k + 1], np.r_[k, len(s) - 1]) if j - i > 300]


def table(path):
    rows = []
    for tag, q in pd.read_csv(path, sep=" ").groupby("tag"):
        h = hunts(q)
        for n, (a, b) in enumerate(zip(h, h[1:])):
            # the last hunt of a record may be cut short by the end of the tag, so it is no outcome
            if n + 1 == len(h) - 1 or not 480 < b[0] - a[1] < 1800:
                continue
            rows.append((tag, n, np.log((b[0] - a[1]) / 60), np.log((b[1] - b[0]) / 60), np.log((a[1] - a[0]) / 60), a[2] / 1000, a[3] / 1000, b[4] / 1000, b[2] / 1000))
    d = pd.DataFrame(rows, columns=["tag", "n", "rest", "next", "last", "deep", "up", "down", "nextdeep"])
    d = d[d.groupby("tag").tag.transform("size") >= 4].dropna().reset_index(drop=True)
    d["date"] = [re.sub(r"[a-z]+$", "", t.split("_")[0][:2] + t.split("_")[0][2:] + "_" + t.split("_")[1]) for t in d.tag]
    return d


def inside(d, x):
    """what is left of x once the mean of the tag, the last hunt, both ways through the water and the place in the record are taken out"""
    w = lambda v: v - v.groupby(d.tag).transform("mean")
    C = np.column_stack([w(d[c]) for c in ("last", "deep", "up", "down", "n")])
    v = w(x).values
    return v - C @ np.linalg.lstsq(C, v, rcond=None)[0]


def slope(rest, out):
    return rest @ out / (rest @ rest)


def test(d, out, n=5000):
    r, y = inside(d, d.rest), inside(d, out)
    b, g = slope(r, y), d.groupby("tag").indices.values()
    null = np.empty(n)
    for i in range(n):
        o = np.arange(len(d))
        for k in g:
            o[k] = rng.permutation(k)
        null[i] = slope(r[o], y)
    p = (1 + (null >= b).sum()) / (n + 1)
    dates = list(d.groupby("date").indices.values())
    boot = []
    for _ in range(1000):
        k = np.concatenate([dates[i] for i in rng.integers(len(dates), size=len(dates))])
        boot.append(slope(r[k], y[k]))
    return b, *np.quantile(boot, [.025, .975]), p, null


if __name__ == "__main__":
    d = table(sys.argv[1])
    place = pd.read_csv(sys.argv[2], sep=None, engine="python").set_index("tag").location
    d["place"] = d.tag.map(place).fillna("not named")
    print(f"{len(d)} rests between hunts on {d.tag.nunique()} tags, {d.date.nunique()} dates; rest {np.exp(d.rest.median()):.1f} min (middle half {np.exp(d.rest.quantile(.25)):.1f} to {np.exp(d.rest.quantile(.75)):.1f}), hunt {np.exp(d.next.median()):.1f} min ({np.exp(d.next.quantile(.25)):.1f} to {np.exp(d.next.quantile(.75)):.1f}); by place " + ", ".join(f"{k} {v}" for k, v in d.groupby("place").tag.nunique().items()))
    if "--planted" in sys.argv:
        r, y = inside(d, d.rest), inside(d, d.next)
        g = list(d.groupby("tag").indices.values())
        *_, null = test(d, d.next, 2000)
        limit = np.quantile(null, .975)
        for b in (0, .05, .1, .15, .2, .3):
            hit = 0
            for _ in range(400):
                o = np.arange(len(d))
                for k in g:
                    o[k] = rng.permutation(k)
                hit += slope(r, y[o] + b * r) > limit
            print(f"a hunt longer by {b * 10:.1f}% after a rest longer by 10%: found in {hit / 4:.0f}% of 400 made-up sets")
    if "--real" in sys.argv:
        line = lambda w, k, o="next": print(f"{w}: {k.tag.nunique()} tags, {len(k)} rests, slope {(v := test(k, k[o]))[0]:+.2f} (95% {v[1]:+.2f} to {v[2]:+.2f}), one-sided p {v[3]:.4f}")
        line("THE VOTE, length of the next hunt", d)
        line("greatest depth of the next hunt, km", d, "nextdeep")
        for k, v in d.groupby("place"):
            if v.tag.nunique() >= 5:
                line("   " + k, v)
        # recovery, the other way round: the rest after a longer hunt
        w = lambda v: v - v.groupby(d.tag).transform("mean")
        C = np.column_stack([w(d[c]) for c in ("last", "deep", "up", "down", "n")])
        c = np.linalg.lstsq(C, w(d.rest).values, rcond=None)[0]
        print("the rest itself, by the last hunt (log), its depth (km), last click (km), first click of the next (km), place in the record: " + " ".join(f"{x:+.3f}" for x in c))
