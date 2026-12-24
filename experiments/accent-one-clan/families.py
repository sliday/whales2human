"""Does speed carry over between numbers of clicks among families of ONE clan, EC2? See plan.md.

Usage: python3 -I experiments/accent-one-clan/families.py S28V.xlsx --counts | --planted | --real
Needs NumPy, pandas and openpyxl. Splits, link and measures are those of T-1709 (experiments/accent/score.py).
"""
import hashlib
import importlib.util
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("score", pathlib.Path(__file__).parent.parent / "accent" / "score.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
EC2 = ["15", "16", "4", "5", "K", "P", "X"]
SPLITS, WORLDS = 40, 200


def days_table(path, names=EC2, merge=()):
    """Mean of the logs of the three measures by family, date and number of clicks, with 3 calls or more.

    names: families to keep. merge: families to count as one group, called EC1."""
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S28V version")
    d = pd.read_excel(path, sheet_name="FULL")
    d["group"] = d.FVUnit.astype(str)
    d = d[d.group.isin([*names, *merge]) & d.NumClicks.between(4, 10)].copy()
    d.loc[d.group.isin(merge), "group"] = "EC1"
    d["day"] = [f"{y:04d}-{m:02d}-{k:02d}" for y, m, k in zip(d.Year, d.Month, d.Day)]
    parts = []
    for n in s.LENGTHS:
        g = d[d.NumClicks == n]
        x = g[[f"ICI{i}" for i in range(1, n)]].astype(float).values
        ok = (x > 0).all(1)
        g, x = g[ok], x[ok]
        parts.append(pd.DataFrame(dict(group=g.group.values, day=g.day.values, n=n, speed=np.log(x.mean(1)),
                                       last=np.log(x[:, -1] / x[:, :-1].mean(1)), first=np.log(x[:, 0] / x[:, 1:].mean(1)))))
    q = pd.concat(parts).groupby(["group", "day", "n"]).agg(calls=("speed", "size"), **{m: (m, "mean") for m in s.MEASURES}).reset_index()
    return q[q.calls >= 3]


def year_halves(q):
    """One table: half A is the first year of a family, half B its later years. Families met in two years or more."""
    q = q.assign(year=q.day.str[:4])
    first = q.groupby("group").year.transform("min")
    keep = q.groupby("group").year.transform("nunique") > 1
    groups = sorted(q[keep].group.unique())
    out = np.full((1, 3, 2, len(groups), len(s.LENGTHS)), np.nan)
    for h, part in enumerate((q[keep & (q.year == first)], q[keep & (q.year != first)])):
        for i, g in enumerate(groups):
            out[0, :, h, i] = part[part.group == g].groupby("n")[s.MEASURES].mean().reindex(s.LENGTHS).values.T
    return groups, out - np.nanmean(out, 3, keepdims=True)


def test(a, b, every):
    real, null = s.link(a, b), np.array([s.link(a, b[:, o]) for o in every])
    return real, null, np.mean(null >= real - 1e-12)


def main():
    q, mode = days_table(sys.argv[1]), sys.argv[2]
    if mode == "--counts":
        for g, p in q.groupby("group"):
            print(f"{g:3} calls {p.calls.sum():4}, dates {p.day.nunique()}: {', '.join(sorted(p.day.unique()))}; numbers of clicks {', '.join(map(str, sorted(p.n.unique())))}")
        return
    rng = np.random.default_rng(1)
    groups, t = s.halves(q, rng, SPLITS)
    every = [list(o) for o in itertools.permutations(range(len(groups)))]
    if mode == "--planted":
        for m, name in enumerate(s.MEASURES):
            a, b = t[:, m, 0], t[:, m, 1]
            total, count = np.nansum(a, -1, keepdims=True), np.isfinite(a).sum(-1, keepdims=True)
            others = (total - np.nan_to_num(a)) / np.maximum(count - np.isfinite(a), 1)
            line = []
            for part in (0, .5, 1):
                hits = 0
                for _ in range(WORLDS):
                    while True:
                        o = rng.permutation(len(groups))
                        if np.all(o != np.arange(len(groups))):
                            break
                    new = b[:, o] + part * others
                    null = np.array([s.link(a, new[:, every[i]]) for i in rng.integers(1, len(every), 200)])
                    hits += np.mean(null >= s.link(a, new)) < .05
                line.append(f"{part:g} found {hits / WORLDS:.2f}")
            print(f"{name}: moved toward the namesake by", ", ".join(line), flush=True)
        return
    for title, names, tab, orders in (("any two halves of the dates", groups, t, every), ("first year against later years", *year_halves(q), None)):
        orders = orders or [list(o) for o in itertools.permutations(range(len(names)))]
        print(f"{title}: {len(names)} families ({', '.join(names)}), {len(orders)} orders")
        for m, name in enumerate(s.MEASURES):
            a, b = tab[:, m, 0], tab[:, m, 1]
            real, null, p = test(a, b, orders)
            half = np.quantile(np.abs(null - null.mean()), .95)
            print(f"   {name:6} r {real:+.2f} (band {real - half:+.2f} to {real + half:+.2f}, renamed {null.mean():+.2f})  one-sided p {p:.4f}  | same length r {s.link(a, b, False):+.2f}")


if __name__ == "__main__":
    main()
