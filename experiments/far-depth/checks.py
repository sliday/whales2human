"""The checks named in plan.md. python checks.py GOC"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import far_depth as f
from tags import load

G = {}
N = 1999


def start(d):
    G["d"], G["P"] = load(d), f.places(d)


def own(z):
    """each depth against the mean of its own two neighbours: slow drift taken out"""
    out = {}
    for w, v in z.items():
        o = np.full(len(v), np.nan)
        if len(v) > 2:
            o[1:-1] = v[1:-1] - (v[:-2] + v[2:]) / 2
        out[w] = o
    return out


def job(a):
    name, lo, hi, k = a
    rng = np.random.default_rng(7)
    metres, greatest, pair, drift = (k.pop(q, None) for q in ("metres", "greatest", "pair", "drift"))
    D, c = f.pick(G["d"], G["P"], lo, hi, **k)
    if pair:
        same = [q for q in c if (q[0], q[2]) == ("4405883", "4405910")]
        c = same if pair == "only" else [q for q in c if q not in same]
    if greatest:                                                       # the deepest second instead of the hunting depth
        t = {w: G["d"][w] for w in D}
        z = {w: np.log([t[w][1][np.searchsorted(t[w][0], a):np.searchsorted(t[w][0], b)].max() for a, b, _ in v]) for w, v in D.items()}
    else:
        z = {w: v[:, 2] if metres else np.log(v[:, 2]) for w, v in D.items()}
    if len(c) < 10:
        return f"  {name:48s} only {len(c)} cases"
    if drift:
        z = own(z)

        def go(c, z):
            q = np.array([(z[x][i], z[y][j]) for x, i, y, j in c])
            q = q[~np.isnan(q).any(1)]
            return np.corrcoef(q.T)[0, 1]
        real, null = go(c, z), np.array([go(c, f.turn(z, rng)) for _ in range(N)])
        return f"  {name:48s} {len(c):3d} cases, leftovers go together {real:+.2f}, chance {np.percentile(null, 2.5):+.2f} to {np.percentile(null, 97.5):+.2f}, p {(1 + (null >= real).sum()) / (N + 1):.4f}"
    real, null, p = f.test(c, z, rng, N)
    return f"  {name:48s} {len(c):3d} cases, {real:+.4f}, chance {np.percentile(null, 2.5):+.3f} to {np.percentile(null, 97.5):+.3f}, p {p:.4f}, opposite side {(1 + (null >= real).sum()) / (N + 1):.4f}"


def main():
    J = []
    for arm, (lo, hi) in f.ARMS.items():
        J += [(f"{arm}: {n}", lo, hi, k) for n, k in (
            ("as planned", {}), ("greatest depth", {"greatest": 1}), ("metres", {"metres": 1}), ("dives from 100 m", {"deep": 100.}),
            ("overlap 30%", {"share": .3}), ("overlap 70%", {"share": .7}), ("only 4405883 and 4405910", {"pair": "only"}),
            ("without that pair", {"pair": "not"}), ("slow drift taken out", {"drift": 1}))]
    J += [("under 3 km: only 4405883 and 4405910", 0, 3, {"pair": "only"}), ("under 3 km: all pairs", 0, 3, {}), ("2 to 20 km", 2, 20, {}), ("5 to 20 km", 5, 20, {}), ("3 to 6 km", 3, 6, {}), ("6 to 20 km", 6, 20, {})]
    with ProcessPoolExecutor(8, initializer=start, initargs=(sys.argv[1],)) as ex:
        print("\n".join(ex.map(job, J)))


if __name__ == "__main__":
    main()
