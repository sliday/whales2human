"""Do calls show their clan more clearly when another clan is near? See plan.md.

Usage: python3 -I experiments/near-strangers/score.py S02.csv --planted | --real
Needs NumPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"


def read(path):
    """One row for each episode: clan, place, days to the nearest other clan, choice and manner."""
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected version of S02")
    a = pd.read_csv(path, low_memory=False)
    a = a[(a.date.str.len() == 10) & a.clan_name.notna() & a.coda_type.notna()].rename(columns={"clan_name": "clan", "loc": "place", "nclicks": "n"})
    a["t"] = pd.to_datetime(a.date)
    a = a[a.groupby(["clan", "place", "date"]).n.transform("size") >= 10].sort_values(["clan", "place", "t"]).reset_index(drop=True)
    new = (a.clan != a.clan.shift()) | (a.place != a.place.shift()) | (a.t.diff().dt.days > 3)
    a["episode"] = new.cumsum()
    clans = sorted(a.clan.unique())
    # manner of calls of 4 to 10 clicks
    z = np.full((len(a), 3), np.nan)
    for n in range(4, 11):
        m = (a.n == n).values
        x = a.loc[m, [f"ICI{i}" for i in range(1, n)]].astype(float).values
        x = np.where(x > 0, x, np.nan)
        rest = x.sum(1)
        v = np.c_[np.log(rest / (n - 1)), np.log(x[:, -1] / ((rest - x[:, -1]) / (n - 2))), np.log(x[:, 0] / ((rest - x[:, 0]) / (n - 2)))]
        z[m] = v / np.nanstd(v, 0)
    a[["z0", "z1", "z2"]] = z
    zs = ["z0", "z1", "z2"]
    count = a.groupby(["clan", "coda_type"]).size().unstack(fill_value=0).reindex(clans)
    sums, sizes = a.groupby(["clan", "n"])[zs].sum(), a[a.z0.notna()].groupby(["clan", "n"]).size()
    out = []
    for _, g in a.groupby("episode"):
        clan, place = g.clan.iloc[0], g.place.iloc[0]
        own = count.loc[clan] - g.coda_type.value_counts().reindex(count.columns, fill_value=0)
        if own.sum() < 30:
            continue
        others = count.drop(clan)
        choice = np.log((own / own.sum() + .001) / (others.div(others.sum(axis=1), axis=0).mean() + .001))
        manner = pd.Series(np.nan, g.index)
        for n, q in g[g.z0.notna()].groupby("n"):
            left = sizes.get((clan, n), 0) - len(q)
            far = [c for c in clans if c != clan and sizes.get((c, n), 0) >= 10]
            if left < 10 or not far:
                continue
            home = ((sums.loc[(clan, n)] - q[zs].sum()) / left).values
            away = np.mean([(sums.loc[(c, n)] / sizes[c, n]).values for c in far], 0)
            manner[q.index] = np.linalg.norm(q[zs].values - away, axis=1) - np.linalg.norm(q[zs].values - home, axis=1)
        d = pd.DataFrame(dict(day=g.t, choice=g.coda_type.map(choice), manner=manner)).groupby("day").mean().mean()
        near = a[(a.place == place) & (a.clan != clan)].t.unique()
        gap = min((max((g.t.min() - s).days, (s - g.t.max()).days, 0) for s in map(pd.Timestamp, near)), default=9999)
        out.append((clan, place, gap, d.choice, d.manner))
    return pd.DataFrame(out, columns=["clan", "place", "gap", "choice", "manner"])


class Test:
    def __init__(self, e, name, strata, near=3):
        e = e[e[name].notna() & ((e.gap <= near) | (e.gap > 14))].copy()
        e["close"] = e.gap <= near
        key = e[strata].astype(str).agg("|".join, axis=1)
        k = e.close.groupby(key).agg(["sum", "size"])
        good = k[(k["sum"] > 0) & (k["sum"] < k["size"])]
        e = e[key.isin(good.index)]
        self.code = pd.factorize(key[e.index])[0]
        self.y, self.close = e[name].values, e.close.values
        self.usual = np.sqrt(np.mean([self.y[self.code == c].var(ddof=1) for c in range(self.code.max() + 1)]))

    def gap(self, close, y=None):
        y, v, w = self.y if y is None else y, [], []
        for c in range(self.code.max() + 1):
            m = self.code == c
            v.append(y[m & close].mean() - y[m & ~close].mean())
            w.append(min((m & close).sum(), (m & ~close).sum()))
        return np.average(v, weights=w)

    def deal(self, rng):
        close = self.close.copy()
        for c in range(self.code.max() + 1):
            m = np.flatnonzero(self.code == c)
            close[m] = close[rng.permutation(m)]
        return close


def main():
    rng, e = np.random.default_rng(1), read(sys.argv[1])
    for name in ("choice", "manner"):
        t = Test(e, name, ["clan"])
        if "--planted" in sys.argv:
            line = []
            for size in (0, .25, .5, 1):
                hits = 0
                for _ in range(200):
                    true = t.deal(rng)
                    y = t.y + size * t.usual * true
                    null = np.array([t.gap(t.deal(rng), y) for _ in range(200)])
                    hits += abs(t.gap(true, y) - null.mean()) > np.quantile(np.abs(null - null.mean()), .975)
                line.append(f"{size} found {hits / 200:.2f}")
            print(f"{name}: episodes near {t.close.sum()}, far {(~t.close).sum()} |", ", ".join(line), flush=True)
            continue
        for label, t in ((name, t), (f"  {name}, inside clan and place", Test(e, name, ["clan", "place"])), (f"  {name}, strangers within 1 day", Test(e, name, ["clan"], 1))):
            real, null = t.gap(t.close), np.array([t.gap(t.deal(rng)) for _ in range(10000)])
            half, d = np.quantile(np.abs(null - null.mean()), .95), real - null.mean()
            print(f"{label:34} near {t.close.sum():2}, far {(~t.close).sum():2}  {d / t.usual:+.2f} usual spreads ({(d - half) / t.usual:+.2f} to {(d + half) / t.usual:+.2f})  p {(1 + np.sum(np.abs(null - null.mean()) >= abs(d))) / 10001:.4f}")


if __name__ == "__main__":
    main()
