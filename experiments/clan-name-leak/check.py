"""Second program for plan.md. Own reading of the table, own way to name days, medians and ranks. No kinds of rhythm, no regression.

Usage: python3 -I experiments/clan-name-leak/check.py pacific_coda_data.csv --planted | --real
With --planted only the made-up intervals come from run.py. Needs NumPy.
"""
import csv
import importlib.util
import itertools
import pathlib
import sys

import numpy as np

LEN = range(4, 11)


def load(path):
    rows = {}
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        if len(r["date"]) == 10 and r["clan_name"] != "#N/A" and 4 <= int(r["nclicks"]) <= 10:
            x = np.array([float(r[f"ICI{i}"]) for i in range(1, int(r["nclicks"]))])
            if (x > 0).all():
                rows.setdefault((r["loc"], r["date"], r["clan_name"]), {}).setdefault(len(x) + 1, []).append(x)
    return rows


def run(rows):
    keys = sorted(rows)
    clan, year = np.array([k[2] for k in keys]), np.array([k[1][:4] for k in keys])
    nd = len(keys)
    # distance in rhythm between days: for a shared number of clicks, how far each call of a day is from the nearest calls of the other day
    shape = {n: [None] * nd for n in LEN}
    speed = {n: [None] * nd for n in LEN}
    for i, k in enumerate(keys):
        for n, xs in rows[k].items():
            xs = np.array(xs)
            shape[n][i], speed[n][i] = np.log(xs / xs.mean(1, keepdims=True)), np.log(xs.mean(1))
    near = np.zeros((nd, nd)); weight = np.zeros((nd, nd))
    value = np.full((nd, 7), np.nan)
    for a, n in enumerate(LEN):
        own = [i for i in range(nd) if shape[n][i] is not None and len(shape[n][i]) >= 3]
        for i in own:
            s = shape[n][i]
            close = []                                        # speed of the most alike call of every other day
            for j in own:
                if year[j] == year[i]:
                    continue
                d = ((s[:, None] - shape[n][j][None]) ** 2).mean(2)
                q = d.argmin(1)
                near[i, j] += len(s) * np.median(np.sqrt(d[np.arange(len(s)), q])); weight[i, j] += len(s)
                close.append(np.where(d[np.arange(len(s)), q] < .01, speed[n][j][q], np.nan))
            c = np.array(close)
            keep = np.isfinite(c).sum(0) >= 5
            if keep.sum() >= 3:
                value[i, a] = np.median(speed[n][i][keep] - np.nanmedian(c[:, keep], 0))
    dist = np.where(weight > 0, near / np.maximum(weight, 1), np.inf)
    names = sorted(set(clan))
    guess = np.array([min(names, key=lambda g: np.mean(np.sort(dist[i][clan == g])[:5])) for i in range(nd)])
    agree = np.mean([np.mean(guess[clan == g] == g) for g in names])
    out = {}
    for label, nm in (("published names", clan), ("names from rhythm", guess)):
        have = np.isfinite(value).any(1)
        ok = [g for g in names if ((nm == g) & have).sum() >= 5 and len(set(year[(nm == g) & have])) >= 2]
        t = np.full((2, len(ok), 7), np.nan)
        for i, g in enumerate(ok):
            ys = sorted(set(year[(nm == g) & have]))
            for h in (0, 1):
                v = value[(nm == g) & np.isin(year, ys[h::2])]
                for a in range(7):
                    if np.isfinite(v[:, a]).any():
                        t[h, i, a] = np.nanmedian(v[:, a])
        ranks = np.full_like(t, np.nan)
        for h in (0, 1):
            for a in range(7):
                q = np.where(np.isfinite(t[h, :, a]))[0]
                if len(q) > 1:
                    ranks[h, q, a] = t[h, q, a].argsort().argsort() / (len(q) - 1) - .5
        def score(o):
            x, y = [], []
            for a, b in itertools.permutations(range(7), 2):
                x.append(ranks[0, :, a]); y.append(ranks[1, o, b])
            x, y = np.concatenate(x), np.concatenate(y)
            m = np.isfinite(x) & np.isfinite(y)
            return x[m] @ y[m] / np.sqrt((x[m] @ x[m]) * (y[m] @ y[m]))
        orders = [list(o) for o in itertools.permutations(range(len(ok)))]
        r = score(orders[0])
        if len(orders) > 1000:
            pick = np.random.default_rng(3).choice(len(orders), 999, replace=False)
            orders = [orders[0]] + [orders[i] for i in pick]
        out[label] = r, np.mean([score(o) >= r - 1e-12 for o in orders]), len(ok)
    return agree, out


if __name__ == "__main__":
    if "--real" in sys.argv:
        agree, out = run(load(sys.argv[1]))
        print(f"days whose nearest clan by rhythm is the published one (clans equal): {agree:.2f}")
        for k, (r, p, g) in out.items():
            print(f"  {k:17} | rank r {r:+.2f}  one-sided p {p:.3f}  groups {g}")
    else:
        spec = importlib.util.spec_from_file_location("run", pathlib.Path(__file__).with_name("run.py"))
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        real, trials = m.read(sys.argv[1]), 10
        place = [("made", f"{y}-{i:03d}") for i, y in enumerate(real["year"])]
        for w in (1, 7, 9):
            rng, res = np.random.default_rng(200 + w), []
            for _ in range(trials):
                x, name = m.world(real, rng, **m.WORLDS[w][1])
                rows = {}
                for n in LEN:
                    for d, g in zip(real["day"][real["n"] == n], x[n]):
                        rows.setdefault((*place[d], str(name[d])), {}).setdefault(n, []).append(g)
                res.append(run(rows))
            print(m.WORLDS[w][0], "| agree %.2f" % np.mean([a for a, _ in res]))
            for k in ("published names", "names from rhythm"):
                q = np.array([o[k] for _, o in res])
                print(f"  {k:17} | rank r median {np.median(q[:, 0]):+.2f}, p<.05 {np.mean(q[:, 1] < .05):.2f}", flush=True)
