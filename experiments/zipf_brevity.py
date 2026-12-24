"""Are common coda types short? Zipf's law of brevity in seven Pacific clans.
Plan: experiments/zipf-brevity-plan.md

python3 -I experiments/zipf_brevity.py --pacific CSV [--count | --simulate N] [--even]
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict

import numpy as np

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MIN_CODAS, MIN_DAYS = 5, 2


def load(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA, "unexpected input file"
    out = []
    for r in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        n = int(r["nclicks"])
        if "#N/A" in (r["clan_name"], r["coda_type"]) or n < 3:
            continue
        g = np.array([float(r[f"ICI{j}"]) for j in range(1, n)])
        out.append((r["clan_name"], r["loc"] + r["date"], (n, r["coda_type"]), g))
    return out


def table(rows, even=False):
    """Types, their click counts and median durations (all clans), and log use [clan, type], NaN if unsupported.
    Use is the share of a clan's codas on a day, averaged over its days."""
    day, dur, days, gaps = defaultdict(Counter), defaultdict(list), defaultdict(set), defaultdict(list)
    for clan, d, k, g in rows:
        day[clan, d][k] += 1
        days[clan, k].add(d)
        dur[k].append(g.sum())
        gaps[k].append(g)
    total = Counter((clan, k) for clan, _, k, _ in rows)
    clans = sorted({c for c, _ in day})
    kinds = sorted(dur)
    if even:                                   # no gap much longer than the rest, which a missed click would leave
        kinds = [k for k in kinds if (m := np.median(gaps[k], 0)).max() < 1.5 * np.median(m)]
    use = np.full((len(clans), len(kinds)), np.nan)
    for i, c in enumerate(clans):
        ds = [v for (a, _), v in day.items() if a == c]
        for j, k in enumerate(kinds):
            if total[c, k] >= MIN_CODAS and len(days[c, k]) >= MIN_DAYS:
                use[i, j] = np.log(np.mean([v[k] / sum(v.values()) for v in ds]))
    ok = ~np.isnan(use).all(0)
    return clans, [k for k, o in zip(kinds, ok) if o], np.array([k[0] for k in kinds])[ok], np.array([np.median(dur[k]) for k in kinds])[ok], use[:, ok]


def tau(use, x, pairs):
    """Per clan: (concordant - discordant) / untied pairs of types. x may be [draw, type]."""
    a, b = pairs
    x = np.atleast_2d(x)
    dx = np.sign(x[:, a] - x[:, b])
    out = []
    for u in use:
        du = np.sign(u[a] - u[b])
        ok = ~np.isnan(du)
        s = dx[:, ok] * du[ok]
        out.append(s.sum(1) / np.maximum((s != 0).sum(1), 1))
    return np.array(out).T                    # [draw, clan]


def shuffles(x, group, runs, rng):
    out = np.tile(x, (runs, 1))
    for g in np.unique(group):
        i = np.flatnonzero(group == g)
        out[:, i] = x[rng.permuted(np.tile(i, (runs, 1)), axis=1)]
    return out


def score(n, dur, use, runs, rng):
    """The plain law over all types, and economy among types of one click count. Two-sided p from
    durations dealt anew to the types, alike in every clan."""
    a, b = np.triu_indices(len(n), 1)
    res = {}
    for name, group, keep in (("plain", np.zeros(len(n)), np.ones(len(a), bool)), ("same count", n, n[a] == n[b])):
        pairs = a[keep], b[keep]
        real = tau(use, dur, pairs)[0]
        null = tau(use, shuffles(dur, group, runs, rng), pairs).mean(1)
        p = (1 + (np.abs(null - null.mean()) >= abs(real.mean() - null.mean())).sum()) / (runs + 1)
        res[name] = real, p, np.quantile(null, (.025, .975))
    return res


def plant(n, dur, use, b, rng):
    """Deal the real use of types anew inside each click count, alike in all clans, then favor short ones."""
    order = np.arange(len(n))
    for g in np.unique(n):
        i = np.flatnonzero(n == g)
        order[i] = rng.permutation(i)
    z = np.zeros(len(n))
    for g in np.unique(n):
        i = n == g
        z[i] = (dur[i] - dur[i].mean()) / (dur[i].std() or 1)
    return use[:, order] - b * z


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--pacific", required=True)
    a.add_argument("--count", action="store_true")
    a.add_argument("--simulate", type=int, default=0)
    a.add_argument("--even", action="store_true")
    a = a.parse_args()
    rows = load(a.pacific)
    clans, kinds, n, dur, use = table(rows, a.even)
    print(f"{len(rows)} codas, {len(kinds)} types; types by clan", {c: int((~np.isnan(u)).sum()) for c, u in zip(clans, use)})
    if a.count:
        return
    rng = np.random.default_rng(1)
    if a.simulate:
        for b in (0, .15, .3, .45, .6):
            hit, t = 0, []
            for _ in range(a.simulate):
                r = score(n, dur, plant(n, dur, use, b, rng), 400, rng)["same count"]
                hit += r[1] < .025
                t.append(r[0].mean())
            print(f"tilt {b}: median tau {np.median(t):+.3f}, found {hit}/{a.simulate}", flush=True)
        return
    for name, (t, p, q) in score(n, dur, use, 20000, rng).items():
        print(f"{name}: tau {t.mean():+.3f}, p {p:.4f}, chance {q[0]:+.3f} to {q[1]:+.3f};", ", ".join(f"{c} {x:+.2f}" for c, x in zip(clans, t)))
    a_, b_ = np.triu_indices(len(n), 1)
    for g in np.unique(n):
        k = (n[a_] == g) & (n[b_] == g)
        if k.any():
            print(f"  {g} clicks, {(n == g).sum()} types: tau", " ".join(f"{x:+.2f}" for x in tau(use, dur, (a_[k], b_[k]))[0]))


if __name__ == "__main__":
    main()
