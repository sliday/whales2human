"""Do sperm whales of different oceans use the same uneven rhythms? See plan.md.

Usage: python3 -I experiments/rhythm-universals/score.py S02.csv S28V.xlsx S782M.csv --count | --planted | --real
Needs NumPy, pandas and openpyxl.
"""
import hashlib
import itertools
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

SHA = {"S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "S28V": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
       "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"}
CLICKS, WIDTH, SIZE = range(5, 9), .2, 700
EC1, EC2 = set("ADFJNRSTUV"), {"K", "P"}


def read(paths):
    for (name, want), p in zip(SHA.items(), paths):
        if hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() != want:
            sys.exit(f"unexpected version of {name}")
    a = pd.read_csv(paths[0], low_memory=False)
    a = a[(a.date.str.len() == 10) & a.clan_name.notna()]
    a = a.assign(sea="Pacific", group=a.clan_name, day=a["loc"] + a.date, n=a.nclicks)
    c = pd.read_excel(paths[1], sheet_name="FULL")
    unit = c.FVUnit.astype(str)
    c = c[c.FVUnit.notna() & ~unit.str.contains("UNK|-|/")].copy()
    unit = c.FVUnit.astype(str)
    c = c.assign(sea="Caribbean", group=np.where(unit.isin(EC1), "EC1", np.where(unit.isin(EC2), "EC2", "unit " + unit)),
                 day=c.Year.astype(str) + "-" + c.Month.astype(str) + "-" + c.Day.astype(str), n=c.NumClicks)
    m = pd.read_csv(paths[2], low_memory=False)
    m = m[(m.codacontam == "clean") & m.dialectname.notna()].drop(columns=["day"])
    m = m.assign(sea="Mediterranean", group=m.dialectname, day=m["loc"] + m.date.astype(str), n=m.nclicks)
    gaps = [f"ICI{i}" for i in range(1, 8)]
    d = pd.concat([x[["sea", "group", "day", "n", *gaps]] for x in (a, c, m)], ignore_index=True)
    return d[d.n.isin(CLICKS)].reset_index(drop=True)


def frame(k):
    """Orthonormal axes for k gaps after removing their mean: first the straight trend, then the rest."""
    x = np.arange(k) - (k - 1) / 2
    q, r = np.linalg.qr(np.c_[np.ones(k), x, np.eye(k)[:, :k - 2]])
    q = q * np.sign(np.diag(r))
    return q[:, 1:k]


def one_missed(x, k):
    """Distance to the nearest shape that an even coda takes when one of its clicks is lost."""
    v = np.log(np.ones((k, k)) + np.eye(k))
    v = (v - v.mean(1, keepdims=True)) @ frame(k)
    return np.sqrt(((x[:, None] - v) ** 2).sum(2)).min(1)


def shapes(d, rng, drop=False):
    """For each number of clicks and sea: SIZE codas, groups equal, then days equal inside a group. Speed is gone."""
    out = {}
    for n in CLICKS:
        k = n - 1
        for sea, q in d[d.n == n].groupby("sea"):
            g = q[[f"ICI{i}" for i in range(1, n)]].astype(float).values
            ok = (g > 0).all(1)
            q, x = q[ok], np.log(g[ok])
            x = (x - x.mean(1, keepdims=True)) @ frame(k)
            if drop:
                keep = one_missed(x, k) > .3
                q, x = q[keep], x[keep]
            size = q.groupby("group").group.transform("size")
            q, x = q[size.values >= 20], x[size.values >= 20]
            if len(q) < 60:
                continue
            w = 1 / (q.groupby(["group", "day"]).day.transform("size") * q.groupby("group").day.transform("nunique")).values
            out[n, sea] = x[rng.choice(len(x), SIZE, p=w / w.sum())]
    return out


def turn(d, rng, trend):
    """Random rotation or reflection about the even rhythm. With trend, the straight speeding-up or slowing-down stays."""
    r = np.eye(d)
    s = 1 if trend else 0
    q, t = np.linalg.qr(rng.normal(size=(d - s, d - s)))
    r[s:, s:] = q * np.sign(np.diag(t))
    return r


def meet(x, y, r=None):
    """Mean log density of one sea at the codas of the other, both ways."""
    y = y if r is None else y @ r
    e = np.exp(-((x ** 2).sum(1)[:, None] + (y ** 2).sum(1) - 2 * x @ y.T) / (2 * WIDTH ** 2))
    return (np.log(e.mean(0) + 1e-4).mean() + np.log(e.mean(1) + 1e-4).mean()) / 2


def total(sets, rng=None, trend=False):
    """Mean over numbers of clicks and pairs of seas. With rng every sea is turned in its own way."""
    seas = sorted({s for _, s in sets})
    out = []
    for n in CLICKS:
        here = {s: sets[n, s] if rng is None else sets[n, s] @ turn(n - 2, rng, trend) for s in seas if (n, s) in sets}
        out += [meet(here[a], here[b]) for a, b in itertools.combinations(here, 2)]
    return np.mean(out)


def test(job):
    sets, trend, seed, k = job
    rng = np.random.default_rng(seed)
    real, null = total(sets), np.array([total(sets, rng, trend) for _ in range(k)])
    return real, null


def planted(job):
    paths, share, trend, seed = job
    rng = np.random.default_rng(seed)
    base = shapes(read(paths), rng)
    hits = 0
    for _ in range(12):
        sets = {key: v[:250] @ turn(key[0] - 2, rng, trend) for key, v in base.items()}
        for n in CLICKS:
            keys = [k for k in sets if k[0] == n]
            peak = [sets[keys[0]][rng.integers(250)] for _ in range(3)]
            for k in keys:
                take = rng.random(250) < share
                sets[k] = np.where(take[:, None], np.array(peak)[rng.integers(3, size=250)] + rng.normal(0, .1, (250, n - 2)), sets[k])
        real, null = test((sets, trend, int(rng.integers(1 << 30)), 100))
        hits += np.mean(null >= real) < .01 + 1e-9
    return share, trend, hits


def main():
    paths = sys.argv[1:4]
    d = read(paths)
    if "--count" in sys.argv:
        print(d.groupby(["n", "sea"]).agg(codas=("day", "size"), groups=("group", "nunique"), days=("day", "nunique")).to_string())
        return
    with ProcessPoolExecutor(8) as pool:
        if "--planted" in sys.argv:
            got = list(pool.map(planted, [(paths, share, trend, seed) for share in (0, .05, .1, .2) for trend in (False, True) for seed in range(4)]))
            for trend in (False, True):
                print("trend kept:" if trend else "free turn:", ", ".join(f"{100 * s:.0f}% of codas on three shared rhythms found {sum(h for q, t, h in got if (q, t) == (s, trend)) / 48:.2f}" for s in (0, .05, .1, .2)))
            return
        for label, drop in (("all codas", False), ("without codas that look like an even one with a lost click", True)):
            sets = shapes(d, np.random.default_rng(1), drop)
            for name, trend in (("any turn", False), ("trend kept", True)):
                parts = list(pool.map(test, [(sets, trend, 10 + i, 500) for i in range(8)]))
                real, null = parts[0][0], np.concatenate([p[1] for p in parts])
                print(f"{label} | {name}: closeness {real:.3f}, turned {null.mean():.3f} (best of {len(null)} {null.max():.3f}), {(real - null.mean()) / null.std():+.1f} sd, one-sided p {(1 + np.sum(null >= real)) / (1 + len(null)):.5f}", flush=True)


if __name__ == "__main__":
    main()
