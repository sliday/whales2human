"""Does a clan's way of clicking carry over between numbers of clicks? See plan.md.

Usage: python3 -I experiments/accent/score.py S02.csv S01.csv --planted | --real
Needs NumPy and pandas.
"""
import hashlib
import itertools
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]
MEASURES, LENGTHS = ["speed", "last", "first"], range(4, 11)


def read(paths):
    """For each sea: dates by groups with the mean of every measure at every number of clicks."""
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, c = (pd.read_csv(p, low_memory=False) for p in paths)
    a = a[(a.date.str.len() == 10) & a.clan_name.notna()].rename(columns={"clan_name": "group", "nclicks": "n"})
    a["day"] = a["loc"] + a.date
    c = c[(c.Clan == "EC1") & ~c.CodaType.str.contains("NOISE") & c.Unit.notna() & (c.Unit != "ZZZ")].rename(columns={"Unit": "group", "nClicks": "n"})
    c["day"] = c.Date.str.replace("-", "/")
    out = {}
    for sea, d in (("Pacific", a), ("Dominica", c)):
        parts = []
        for n in LENGTHS:
            g = d[d.n == n]
            x = g[[f"ICI{i}" for i in range(1, n)]].astype(float).values
            ok = (x > 0).all(1)
            g, x = g[ok], x[ok]
            rest = x.sum(1)
            parts.append(pd.DataFrame(dict(group=g.group.values, day=g.day.values, n=n, speed=np.log(x.mean(1)),
                                           last=np.log(x[:, -1] / ((rest - x[:, -1]) / (n - 2))), first=np.log(x[:, 0] / ((rest - x[:, 0]) / (n - 2))))))
        t = pd.concat(parts)
        q = t.groupby(["group", "day", "n"]).agg(calls=("speed", "size"), **{m: (m, "mean") for m in MEASURES}).reset_index()
        q = q[q.calls >= 3]
        days = q.groupby("group").day.nunique()
        out[sea] = q[q.group.isin(days[days >= 5].index)]
    return out


def halves(q, rng, k=40):
    """Tables of centered values, splits by measure by half by group by number of clicks."""
    groups = sorted(q.group.unique())
    out = np.full((k, 3, 2, len(groups), len(LENGTHS)), np.nan)
    for s in range(k):
        for i, g in enumerate(groups):
            p = q[q.group == g]
            days = rng.permutation(p.day.unique())
            for h in (0, 1):
                m = p[p.day.isin(days[h::2])].groupby("n")[MEASURES].mean().reindex(LENGTHS)
                out[s, :, h, i] = m.values.T
    return groups, out - np.nanmean(out, 3, keepdims=True)


def link(a, b, other=True):
    """Correlation of half A at one number of clicks with half B at another (or the same). a, b: splits, groups, lengths."""
    n = a.shape[-1]
    pairs = [(i, j) for i in range(n) for j in range(n) if (i != j) == other]
    x = np.stack([a[..., i] for i, _ in pairs], -1).reshape(len(a), -1)
    y = np.stack([b[..., j] for _, j in pairs], -1).reshape(len(b), -1)
    ok = np.isfinite(x) & np.isfinite(y)
    x, y = np.where(ok, x, 0), np.where(ok, y, 0)
    return np.mean((x * y).sum(1) / np.sqrt((x ** 2).sum(1) * (y ** 2).sum(1)))


def orders(n, rng):
    if n <= 7:
        return [list(o) for o in itertools.permutations(range(n))]
    return [list(range(n))] + [list(rng.permutation(n)) for _ in range(5000)]


def main():
    rng = np.random.default_rng(1)
    for sea, q in read(sys.argv[1:3]).items():
        groups, t = halves(q, rng, 10 if "--planted" in sys.argv else 40)
        every = orders(len(groups), rng)
        print(f"{sea}: groups {len(groups)} ({', '.join(groups)}), dates {q.day.nunique()}")
        for m, name in enumerate(MEASURES):
            a, b = t[:, m, 0], t[:, m, 1]
            if "--planted" in sys.argv:
                line = []
                for part in (0, .25, .5, 1):
                    hits = 0
                    for _ in range(60):
                        mixed = part * b + (1 - part) * b[:, rng.permutation(len(groups))]
                        some = [every[i] for i in rng.integers(len(every), size=150)]
                        null = np.array([link(a, mixed[:, o]) for o in some])
                        hits += np.mean(null >= link(a, mixed)) < .05 / 3
                    line.append(f"{100 * part:.0f}% found {hits / 60:.2f}")
                print(f"   {name}:", ", ".join(line), flush=True)
                continue
            real = link(a, b)
            null = np.array([link(a, b[:, o]) for o in every])
            print(f"   {name:6} from one length to another r {real:+.2f}  (renamed {null.mean():+.2f}, 95% up to {np.quantile(null, .95):+.2f})  one-sided p {np.mean(null >= real - 1e-12):.4f}  | same length r {link(a, b, False):+.2f}")


if __name__ == "__main__":
    main()
