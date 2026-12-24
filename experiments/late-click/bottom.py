"""Announced and abrupt pauses at the bottom of the dive. See plan-4.md.

Usage: python3 -I experiments/late-click/bottom.py clall.txt ListOfTagsUsed.txt S06_DIR --count | --real
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("move", pathlib.Path(__file__).with_name("move.py"))
mv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mv)


def pauses(q):
    """Pauses at the bottom, from click times and depths alone."""
    q = q.sort_values("sss")
    t, z = q.sss.values, q.z.values
    g = np.diff(t)
    ok = (g >= .2) & (g <= 2.5)
    run = np.arange(len(g)) - np.maximum.accumulate(np.where(ok, -1, np.arange(len(g))))
    e = np.flatnonzero((g >= 3) & (np.r_[0, run[:-1]] >= 21))
    # a dive: clicks without a silence of 5 minutes or a click above 50 m between them
    dive = np.cumsum(np.r_[0, (g > 300) | (z[1:] < 50)])
    top = pd.Series(z).groupby(dive).transform("max").values
    back = np.searchsorted(t, t[e] - 20)
    speed = np.abs(z[e] - z[back]) / np.maximum(t[e] - t[back], 1)
    keep = (z[e] >= .8 * top[e]) & (top[e] >= 300) & (speed < .5) & (e > 6)
    e = e[keep]
    last = np.log(g[e - 1] / np.median(np.stack([g[e - k] for k in range(2, 7)]), 0)) if len(e) else np.array([])
    return pd.DataFrame(dict(at=t[e], late=(last > np.log(1.05)) & (last < np.log(1.4)), even=np.abs(last) < np.log(1.02), wide=(last > np.log(.95)) & (last < np.log(1.02)), length=np.log(run[e - 1]), pause=np.log(g[e])))


def main():
    d = pd.read_csv(sys.argv[1], sep=" ", index_col=None)
    place = pd.read_csv(sys.argv[2], sep=r"\s+").set_index("tag").location
    rng, rows = np.random.default_rng(1), []
    for tag, q in d.groupby("tag"):
        p = pauses(q)
        row = dict(tag=tag, block=f"{place.get(tag, tag[:2])}{tag[:4]}", date=tag[:8], late=p.late.sum(), even=p.even.sum(), wide=p.wide.sum())
        if tag[2:] in mv.TAGS and "--count" not in sys.argv:
            fs, turn, jerk = mv.movement(next(pathlib.Path(sys.argv[3]).glob(f"sw??_{tag[5:]}prh*.mat")))
            for k, x in (("turn", turn), ("jerk", jerk)):
                p[k] = mv.window(x, fs, p["at"].values, mv.BEFORE) - mv.window(x, fs, p["at"].values, mv.REST)
        for k in ("length", "pause", "turn", "jerk"):
            if k in p:
                for other in ("even", "wide"):
                    if min(p.late.sum(), p[other].sum()) >= 5:
                        row[k, other] = p.loc[p.late, k].mean() - p.loc[p[other], k].mean()
        rows.append(row)
    r = pd.DataFrame(rows)
    use = r[(r.late >= 5) & (r.even >= 5)]
    mine = use[use.tag.str[2:].isin(mv.TAGS)]
    print(f"bottom pauses: announced {r.late.sum()}, abrupt {r.even.sum()}; tags with 5 of each {len(use)} ({use.late.sum()} and {use.even.sum()}), with movement {len(mine)} ({mine.late.sum()} and {mine.even.sum()})")
    if "--count" in sys.argv:
        return
    for k, unit, label in (("turn", "date", "turning before the last click"), ("length", "block", "length of the series"), ("pause", "block", "length of the pause"), ("jerk", "date", "jerk before the last click")):
        for other in ("even", "wide"):
            q = r[r[k, other].notna()] if (k, other) in r else r[:0]
            v, code, draws = q[k, other].values, pd.factorize(q[unit])[0], []
            for _ in range(4000):
                w = np.bincount(rng.integers(code.max() + 1, size=code.max() + 1), minlength=code.max() + 1)[code]
                draws.append((w * v).sum() / w.sum())
            f = lambda x: 100 * (np.exp(x) - 1)
            print(f"{label:30} {'against within 2%' if other == 'even' else 'against 5% early to 2% late':28} {f(v.mean()):+.1f}% ({f(np.quantile(draws, .0125)):+.1f} to {f(np.quantile(draws, .9875)):+.1f}), above zero in {(v > 0).sum()} of {len(v)} tags")


if __name__ == "__main__":
    main()
