"""Do the same types of calls bunch on certain days in every group? See plan.md.

Usage: python3 -I experiments/topic-words/score.py S02.csv S01.csv --planted | --real
Needs NumPy, pandas and SciPy.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"]


def read(paths):
    for p, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {p}")
    a, c = (pd.read_csv(p, low_memory=False) for p in paths)
    a = a[(a.date.str.len() == 10) & a.clan_name.notna() & a.coda_type.notna()]
    a = pd.DataFrame(dict(group=a.clan_name, stratum=a["loc"] + a.date.str[:4], day=a.date, type=a.coda_type.astype(str)))
    c = c[(c.Clan == "EC1") & ~c.CodaType.str.contains("NOISE") & c.Unit.notna() & (c.Unit != "ZZZ")]
    c = pd.DataFrame(dict(group=c.Unit, stratum="all", day=c.Date.str.replace("-", "/"), type=c.CodaType))
    out = {}
    for sea, d in (("Pacific", a), ("Dominica", c)):
        d = d[d.groupby(["group", "stratum", "day"]).type.transform("size") >= 20]
        out[sea] = d[d.groupby(["group", "stratum"]).day.transform("nunique") >= 3]
    return out


def bunching(d):
    """Day correlation of every type in every group, pooled over strata."""
    rows = []
    for g, q in d.groupby("group"):
        strata = [pd.crosstab(p.day, p.type) for _, p in q.groupby("stratum")]
        for t, calls in q.type.value_counts().items():
            if calls < 15:
                continue
            top = bottom = 0
            for x in strata:
                if t not in x:
                    continue
                n, k = x.sum(axis=1).values, x[t].values
                p = k.sum() / n.sum()
                if 0 < p < 1:
                    v, left = p * (1 - p), n * (1 - n / n.sum())
                    top += ((k - n * p) ** 2).sum() - v * left.sum()
                    bottom += v * (left * (n - 1)).sum()
            if bottom:
                rows.append((g, t, calls, calls / len(q), top / bottom))
    r = pd.DataFrame(rows, columns=["group", "type", "calls", "share", "rho"])
    r["value"] = np.nan
    for g, q in r.groupby("group"):
        if len(q) >= 5:
            y, x = rankdata(q.rho) / len(q), np.log(q.share.values)
            left = y - np.polyval(np.polyfit(x, y, 1), x)
            r.loc[q.index, "value"] = left / left.std()
    return r[r.value.notna()]


def matrix(r, col="value"):
    m = r.pivot(index="group", columns="type", values=col)
    return m.loc[:, m.notna().sum() >= 2].values


def agree(m):
    """Correlation over all pairs of groups and the types they share."""
    ok = np.isfinite(m)
    x = np.where(ok, m, 0)
    cross = (x.sum(0) ** 2 - (x ** 2).sum(0)).sum()
    size = ((x ** 2).sum(0) * (ok.sum(0) - 1)).sum()
    return cross / size


def deal(m, rng):
    m = m.copy()
    for row in m:
        i = np.flatnonzero(np.isfinite(row))
        row[i] = row[rng.permutation(i)]
    return m


def main():
    rng = np.random.default_rng(1)
    for sea, d in read(sys.argv[1:3]).items():
        r = bunching(d)
        m = matrix(r)
        print(f"{sea}: groups {r.group.nunique()}, types in two groups or more {m.shape[1]}, values {np.isfinite(m).sum()}, days {d.groupby(['group', 'day']).ngroups}")
        if "--planted" in sys.argv:
            line = []
            for part in (0, .1, .25, .5):
                hits = 0
                for _ in range(300):
                    now = np.sqrt(1 - part) * deal(m, rng) + np.sqrt(part) * rng.normal(size=m.shape[1])
                    hits += np.mean([agree(deal(now, rng)) >= agree(now) for _ in range(200)]) < .025
                line.append(f"{100 * part:.0f}% found {hits / 300:.2f}")
            print("   shared part of the variance:", ", ".join(line), flush=True)
            continue
        real, null = agree(m), np.array([agree(deal(m, rng)) for _ in range(5000)])
        print(f"   agreement of groups r {real:+.2f} (chance {null.mean():+.2f}, 95% up to {np.quantile(null, .95):+.2f}), one-sided p {(1 + np.sum(null >= real)) / 5001:.4f}; mean day correlation {r.rho.mean():.3f}")
        t = r.groupby("type").agg(groups=("value", "size"), value=("value", "mean"), rho=("rho", "mean"), share=("share", "mean"))
        t = t[t.groups >= (3 if sea == "Pacific" else 4)].sort_values("value")
        for name, part in (("least bunched", t.head(6)), ("most bunched", t.tail(6))):
            print(f"   {name}:", "; ".join(f"{i} {x.value:+.2f} (day correlation {x.rho:.3f}, {int(x.groups)} groups)" for i, x in part.iterrows()))


if __name__ == "__main__":
    main()
