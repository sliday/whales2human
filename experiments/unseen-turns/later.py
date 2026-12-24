"""Looks chosen after the planned score. None of them changes the reading fixed in plan.md.

    python3 -I experiments/unseen-turns/later.py          about two minutes"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s  # noqa: E402


def visible(files, z, tau):
    """Exact average of the published test, per unit of turning variance, if all whales made the same turns. tau: s a turn lasts."""
    total, group = 0.0, z[:, 0] * 10000 + z[:, 1] * 100 + z[:, 2]
    for g in np.unique(group):
        r = z[group == g]
        f = files[int(r[0, 0])]
        a, b = (f["v"][2][int(x)] for x in r[0, 1:3])
        p, q = np.flatnonzero(np.isfinite(a)), np.flatnonzero(np.isfinite(b))
        c = np.exp(-abs(p[:, None] - q[None]) * f["step"] / tau) * np.cos(a[p][:, None] - b[q][None])
        c = c - c.mean(0) - c.mean(1)[:, None] + c.mean()
        total += (r[:, 6] * r[:, 5] * c[np.searchsorted(p, r[:, 3].astype(int)), np.searchsorted(q, r[:, 4].astype(int))]).sum()
    return total / (z[:, 6] * z[:, 5] ** 2).sum()


def main():
    sets = {k: s.load(k) for k in s.SEASONS}
    files, speeds = s.together(sets)
    z, unit = s.triples(files), s.encounters(files)

    print("A what the published test keeps of turns that all whales make together, by how long a turn lasts")
    last = sets["2019-2020"]
    rows = s.windows(last, (30, 60, 90, 120))
    for tau in (30.0, 60.0, 120.0, 300.0, 600.0):
        s.MEMORY = tau
        _, _, _, (_, turn), top = s.memory(last)
        k = visible(last, rows, tau)
        print(f"  {tau:4.0f} s: keeps {k:.3f}, turning as fitted {turn:.3f} gives {k * turn:+.4f}, upper limit {top:.3f} gives {k * top:+.4f}")
    s.MEMORY = 120.0
    print("  published upper limit +0.0133")

    print("B shared part of the lasting course, other cuts")
    show = lambda name, keep: s.show("  " + name, s.share(speeds, z, unit, keep))
    show("neighbour on the same side, cosine above 0.5", z[:, 5] > 0.5)
    show("neighbour on the other side, cosine below -0.5", z[:, 5] < -0.5)
    lag = np.array([files[int(n)]["step"] for n in z[:, 0]]) * (z[:, 4] - z[:, 3])
    show("two minutes later or less", lag <= 120)
    show("more than two minutes later", lag > 120)
    even = z.copy()
    even[:, 7] = 1.0
    s.show("  all rows weigh the same", s.share(speeds, even, unit))
    n, j, i, k, t = (z[:, q].astype(int) for q in range(5))
    listed = z.copy()
    listed[:, 7] = [1 / ((files[a]["v"][1][b, c] ** 2 + 0.49) * (files[a]["v"][1][d, e] ** 2 + 0.49)) for a, b, c, d, e in zip(n, j, k, i, t)]
    s.show("  weights from the listed errors (T-1254)", s.share(speeds, listed, unit))
    parts = []
    for u in np.unique(unit[n]):
        v = s.share(speeds, z, unit, unit[n] == u, reps=2)[0]
        parts.append((u, v[0], v[1], z[unit[n] == u, 7].sum() / z[:, 7].sum()))
    parts.sort(key=lambda x: -x[3])
    print("  heaviest encounters: " + "; ".join(f"{u} neighbour {a:+.2f}, itself {b:+.2f}, weight {w:.0%}" for u, a, b, w in parts[:8]))
    print(f"  of {len(parts)} encounters the neighbour's part is above 0 in {sum(x[1] > 0 for x in parts)}")

    print("C the scatter in a two-minute mean, and the best correlation a perfect forecast of the lasting course could reach")
    for name, f in sets.items():
        _, c, _, (steady, turn), _ = s.memory(f)
        m = 120 // f[0]["step"]
        mean = (m * c[0] + 2 * sum((m - q) * c[q] for q in range(1, m))) / m ** 2
        print(f"  {name}: variance of the mean {mean:.2f}, lasting {steady:.2f}, so at most r = {(steady / mean) ** 0.5:.2f}")

    print("D the sharper test with less scatter, 80% and 50% of turns copied, turns as fitted, 100 runs")
    both = [f for v in sets.values() for f in v]
    a, b = s.windows(sets["2017-2018"], (60, 120), True, True), s.windows(last, (30, 60, 90, 120), True, True)
    b[:, 0] += len(sets["2017-2018"])
    sharp = np.r_[a, b]
    for less in (1.0, 0.25, 0.1):
        for q, copies in enumerate((0.8, 0.5)):
            r = []
            for run in range(100):
                rng, w = np.random.default_rng([2028, int(100 * less), q, run]), []
                for v in sets.values():
                    m = s.model(v)
                    rest = m["shared"] + m["own"] + m["turn"]
                    m["square"] = rest + less * np.maximum(m["square"] - rest, 0.05)
                    w += s.world(v, rng, m, m["turn"], copies)
                r.append(s.turned(both, w, sharp, 7, 400, run))
            r = np.array(r)
            z0 = r[:, 0].mean() / r[:, 0].std()
            print(f"  scatter variance x {less:.2f}, {copies:.0%} copied: {r[:, 0].mean():+.4f}, sd {r[:, 0].std():.4f}, seen {(r[:, 1] > 0).mean():.0%}; "
                  f"for 80% at this scatter about {(2.8 / z0) ** 2:.0f} times these recordings", flush=True)


if __name__ == "__main__":
    main()
