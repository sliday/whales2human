"""Looks taken after the review of @siriusfreak on pull request 2229. Not planned.

    python3 -I experiments/unseen-turns/later3.py        two minutes"""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402

import again  # noqa: E402
import score  # noqa: E402
import season  # noqa: E402


def anchored(files):
    """Encounters counted from their first day: a day more than three days after it starts a new one, also without a gap."""
    out, first = {}, {}
    for d in sorted({f["day"] for f in files}):
        t = date(int(d[3:7]), int(d[7:9]), int(d[9:])).toordinal()
        if d[:3] not in first or t - first[d[:3]][1] > 3:
            first[d[:3]] = d, t
        out[d] = first[d[:3]][0]
    return np.array([out[f["day"]] for f in files])


def sums(speeds, z):
    n, j, i, k, t = (z[:, q].astype(int) for q in range(5))
    now, me, later = (np.array([speeds[a][b, c] for a, b, c in zip(n, x, y)]) for x, y in ((j, k), (i, k), (i, t)))
    c, own, w = z[:, 5], z[:, 6], z[:, 7]
    return np.array([w * c * now * later, w * c * c, w * own * me * later, w * own * own]).T


def ratio(s):
    return s[..., 0] / s[..., 1] / (s[..., 2] / s[..., 3])


def bounds(rows, unit, f, reps=100000, seed=0):
    """Value, 95% interval from many draws, jackknife interval, number of units."""
    u, q = np.unique(unit, return_inverse=True)
    s = np.array([np.bincount(q, x, len(u)) for x in rows.T]).T
    rng, draws = np.random.default_rng(seed), []
    for _ in range(reps // 10000):
        draws.append(f(s[rng.integers(len(u), size=(10000, len(u)))].sum(1)))
    v, without = f(s.sum(0)), f(s.sum(0) - s)
    jack = ((len(u) - 1) / len(u) * ((without - without.mean()) ** 2).sum()) ** 0.5
    return v, *np.percentile(np.concatenate(draws), [2.5, 97.5]), v - 1.96 * jack, v + 1.96 * jack, len(u)


def line(name, x):
    print(f"  {name:52s} {x[0]:+.3f}  ({x[1]:+.3f} to {x[2]:+.3f}), jackknife ({x[3]:+.3f} to {x[4]:+.3f}), {x[5]} units", flush=True)


def others(files, unit, z, rng):
    """Each neighbour replaced by a whale from another recording of the same encounter."""
    key, out = z[:, 0] * 10000 + z[:, 1] * 100 + z[:, 2], []
    for q in np.unique(key):
        rows = z[key == q]
        n, i = int(rows[0, 0]), int(rows[0, 2])
        far = [m for m in range(len(files)) if m != n and unit[m] == unit[n] and files[m]["season"] == files[n]["season"]]
        if not far:
            continue
        m = far[rng.integers(len(far))]
        s, _, a, r = files[m]["v"]
        j, k, t = rng.integers(len(s)), rows[:, 3].astype(int), rows[:, 4].astype(int)
        g = k < s.shape[1]
        g[g] &= np.isfinite(s[j, k[g]])
        mine = files[n]["v"]
        for kk, tt, own in zip(k[g], t[g], rows[g, 6]):
            c, w = np.cos(a[j, kk] - mine[2][i, tt]), 1e6 / (max(r[j, kk], 500.0) * max(mine[3][i, tt], 500.0))
            out.append((w * c * s[j, kk] * mine[0][i, tt], w * c * c, w * own * mine[0][i, kk] * mine[0][i, tt], w * own * own))
    return ratio(np.array(out).sum(0))


def main():
    new = season.season()
    old = [f for s in ("2017-2018", "2019-2020") for f in season.old(s)]
    print("A the course that lasts, neighbour / itself, 100,000 draws")
    for name, files in (("first score (2017-2018, 2019-2020)", old), ("third score (2018-2019)", new), ("all three seasons", old + new)):
        z, speeds = score.triples(files), [f["v"][0] for f in files]
        s, n = sums(speeds, z), z[:, 0].astype(int)
        unit, days = score.encounters(files), np.array([f["day"] for f in files])
        line(name, bounds(s, unit[n], ratio))
        line("  encounters counted from their first day", bounds(s, anchored(files)[n], ratio))
        lag = np.array([files[a]["step"] for a in n]) * (z[:, 4] - z[:, 3])
        line("  up to two minutes ahead", bounds(s[lag <= 120], unit[n][lag <= 120], ratio))
        line("  more than two minutes ahead", bounds(s[lag > 120], unit[n][lag > 120], ratio))
        for label, w in (("weight 1/(range x range), as planned", z[:, 7]), ("that times cosine squared", s[:, 1]), ("number of rows", np.ones(len(z)))):
            u, q = np.unique(unit[n], return_inverse=True)
            top = u[np.bincount(q, w).argmax()]
            g = unit[n] != top
            line(f"  without {top}, heaviest by {label}"[:52], bounds(s[g], unit[n][g], ratio))
        site = np.array([d[:3] for d in days])[n]
        print("    rows by site: " + ", ".join(f"{x} {np.mean(site == x):.1%}" for x in np.unique(site)))
        r = [others(files, unit, z, np.random.default_rng(k)) for k in range(50)]
        print(f"    neighbour taken from another recording of the same encounter: {np.mean(r):+.2f} on average of 50 draws, highest {max(r):+.2f}", flush=True)
    print("B the common turn, 100,000 draws")
    files = again.load()
    p, unit = again.parts(again.prepare(files), again.real(files)), again.encounters(files)
    line("second score", bounds(p, unit, again.solve))
    line("  encounters counted from their first day", bounds(p, anchored(files), again.solve))
    site = np.array([f["day"][:3] for f in files])
    print("    weight by site: " + ", ".join(f"{x} {p[site == x, 2].sum() / p[:, 2].sum():.1%}" for x in np.unique(site)))


if __name__ == "__main__":
    main()
