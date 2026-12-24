"""After the score: what does the interval exclude, and how often would a push be found? Uses the functions of score.py, which stays as frozen.

    python3 -I experiments/rank-spacing/power.py              (from the repository root, two minutes on twelve cores)
    python3 -I experiments/rank-spacing/power.py --by-season  (a baseline for each season, three of the pushes, one minute)

The audit in score.py runs 12 tries that differ only in the range noise. Here 200 tries, and the station-days are drawn anew in each, with the effect that the real data show taken out first.
"""
import os, sys
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import score as s

ROOT = Path(__file__).resolve().parents[2]
TESTS = [("no push", 0.0), ("reactive", -0.20), ("reactive", -0.25), ("reactive", 0.25), ("persistent", -0.20), ("persistent", -0.30), ("persistent", -0.40), ("persistent", -0.50)]
BY_SEASON, SEASON2 = "--by-season" in sys.argv, set()
if BY_SEASON:
    TESTS = [("reactive", -0.25), ("persistent", -0.30), ("persistent", -0.50)]


def tracks():
    """(by recording, meta, pairs) of both seasons together"""
    a = ROOT / "experiments/adeon"
    one = s.load_season_tables(a / "heading-windows.csv", a / "heading-pairs.csv", "ADEON4_2019_2020")
    two = s.load_season_tables(a / "season-windows.csv", a / "season-pairs.csv", "ADEON2_2017_2018")
    SEASON2.update(two[0])
    return tuple({**x, **y} for x, y in zip(one, two))


def by_day(rows):
    # score.py fits the pooled number with one baseline for both seasons. --by-season fits each season alone
    two = np.array([r["rec"] in SEASON2 for r in rows]) if BY_SEASON else np.zeros(len(rows), bool)
    e = np.zeros(len(rows))
    for v in np.unique(two):
        i = np.flatnonzero(two == v)
        e[i] = s.weighted_lodo_fit([rows[j] for j in i], ["v_b_last", "v_b_mean", "v_grp_all"])[0]
    near = np.array([r["d0"] for r in rows]) < s.D_NEAR_M
    day = np.unique(np.array([r["day"] for r in rows])[near], return_inverse=True)[1]
    a, w = (np.array([r[k] for r in rows])[near] for k in ("alpha", "w_prec"))
    return np.bincount(day, w * e[near] * a), np.bincount(day, w * a * a)


def tries(job):
    kind, push, seeds = job
    tr, meta, pairs = tracks()
    base = {(r["rec"], r["b"], r["k"]): (r["d0"], r["alpha"]) for r in s.extract_forecasts(tr, meta, pairs)[0]}
    N, D = by_day(s.extract_forecasts(tr, meta, pairs)[0])
    real, out = N.sum() / D.sum(), []
    for seed in seeds:
        moved = s.inject_raw_tracks(tr, pairs, mode="persistent", s_rep=push if kind == "persistent" else 0.0, d_rep=s.D_NEAR_M, range_noise=0.15, seed=100 + seed)
        rows = s.extract_forecasts(moved, meta, pairs)[0]
        if kind == "reactive":
            for r in rows:
                g = base.get((r["rec"], r["b"], r["k"]))
                if g and g[0] < s.D_NEAR_M:
                    r["v_b_next"] = float(np.clip(r["v_b_next"] + push * g[1], -s.V_CLIP_MPS, s.V_CLIP_MPS))
        n, d = by_day(rows)
        shift, rng = n.sum() / d.sum() - real, np.random.default_rng(seed)
        found = 0
        for _ in range(10):
            k = rng.integers(len(n), size=len(n))
            m = n[k] - real * d[k]
            z = np.abs((rng.choice((-1, 1), (999, len(m))) * m).sum(1))
            found += (1 + np.sum(z >= abs(m.sum()) - 1e-12)) / 1000 < 0.025
        out.append((shift, found / 10))
    return out


def main():
    tr, meta, pairs = tracks()
    N, D = by_day(s.extract_forecasts(tr, meta, pairs)[0])
    k = np.random.default_rng(20261223).integers(len(N), size=(20000, len(N)))
    low = np.quantile(N[k].sum(1) / D[k].sum(1), 0.025)
    print(f"observed {N.sum() / D.sum():+.4f} m/s, lower 95% limit {low:+.3f}")
    with ProcessPoolExecutor(12) as pool:
        for kind, push in TESTS:
            r = np.array(sum(pool.map(tries, [(kind, push, range(i, 200, 12)) for i in range(12)]), []))
            m = r[:, 0].mean()
            line = f"{kind:10s} {push:+.2f} m/s: shows as {m:+.3f}, found in {r[:, 1].mean():.0%} of tries"
            print(line + (f"; {'excluded' if m < low else 'NOT excluded'} by the 95% interval" if push < 0 else ""), flush=True)


if __name__ == "__main__":
    main()
