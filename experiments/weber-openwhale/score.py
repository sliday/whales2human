#!/usr/bin/env python3
"""Recount for theories/current/weber-openwhale-audit.md, from the two tables that build.py makes. Standard library only.

1. Slope of log scatter on log gap for machine-found click groups with max/min gap <= 1.45, by source, with intervals over files.
   S07 is also scored after dropping repeated clips.
2. The same filter on calls with a fixed error in ms (true slope 0).
3. T-1427's comparison between groups (groups.csv), with and without its outlier rule.

Usage: python3 -I experiments/weber-openwhale/score.py
"""
from __future__ import annotations

import csv
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def ols_slope(xs: list[float], ys: list[float], ws: list[float] | None = None) -> float:
    if ws is None:
        ws = [1.0] * len(xs)
    wsum = sum(ws)
    mx = sum(w * x for w, x in zip(ws, xs)) / wsum
    my = sum(w * y for w, y in zip(ws, ys)) / wsum
    num = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys))
    den = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs))
    return num / den if den > 1e-12 else float("nan")


def cluster_boot_ci(
    xs: list[float], ys: list[float], clusters: list[str], n_boot: int = 800, seed: int = 20261223
) -> tuple[float, float]:
    rng = random.Random(seed)
    by_c: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for x, y, c in zip(xs, ys, clusters):
        by_c[c].append((x, y))
    keys = sorted(by_c)
    slopes = []
    for _ in range(n_boot):
        bx, by = [], []
        for _ in range(len(keys)):
            for x, y in by_c[rng.choice(keys)]:
                bx.append(x)
                by.append(y)
        s = ols_slope(bx, by)
        if not math.isnan(s):
            slopes.append(s)
    slopes.sort()
    return slopes[int(0.025 * len(slopes))], slopes[int(0.975 * len(slopes))]


def detrend_sd(gs: list[float]) -> float:
    n = len(gs)
    mx = 0.5 * (n - 1)
    mg = sum(gs) / n
    num = sum((i - mx) * (g - mg) for i, g in enumerate(gs))
    den = sum((i - mx) ** 2 for i in range(n))
    sl = num / den if den > 1e-12 else 0.0
    ss = sum((g - (mg + sl * (i - mx))) ** 2 for i, g in enumerate(gs))
    return math.sqrt(ss / max(n - 2, 1))


def main() -> None:
    with (HERE / "openwhale_5_10_even_candidates.csv").open(encoding="utf-8") as f:
        cands = list(csv.DictReader(f))
    assert len(cands) == 426, f"Expected 426 candidate rows, got {len(cands)}"

    lx = [math.log(float(r["mean_ici_ms"])) for r in cands]
    ly = [math.log(float(r["detrended_sd_ms"])) for r in cands]
    sds = [float(r["detrended_sd_ms"]) for r in cands]
    clus = [r["file"] for r in cands]
    b_all = ols_slope(lx, ly)
    lo_all, hi_all = cluster_boot_ci(lx, ly, clus)
    print(f"All public candidates (max/min<=1.45): n={len(cands)}, files={len(set(clus))}, "
          f"beta={b_all:+.3f} (95% file-cluster CI [{lo_all:+.3f}, {hi_all:+.3f}]), med_sd={statistics.median(sds):.2f} ms")

    by_src: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in cands:
        by_src[r["source"]].append(r)
    for src in sorted(by_src):
        rs = by_src[src]
        if len(rs) < 10:
            continue
        sx = [math.log(float(r["mean_ici_ms"])) for r in rs]
        sy = [math.log(float(r["detrended_sd_ms"])) for r in rs]
        ss = [float(r["detrended_sd_ms"]) for r in rs]
        sc = [r["file"] for r in rs]
        bs = ols_slope(sx, sy)
        slo, shi = cluster_boot_ci(sx, sy, sc)
        print(f"  {src:24}: n={len(rs):3d}, files={len(set(sc)):3d}, beta={bs:+.3f} [{slo:+.3f}, {shi:+.3f}], med_sd={statistics.median(ss):.2f} ms")

    kept: list[dict[str, str]] = []
    for r in by_src["WhAM_DSWP_S07"]:
        same = lambda k: r["n_clicks"] == k["n_clicks"] and all(abs(float(r[c]) - float(k[c])) < 0.05 for c in ("mean_ici_ms", "detrended_sd_ms"))
        if not any(same(k) for k in kept):
            kept.append(r)
    sx = [math.log(float(r["mean_ici_ms"])) for r in kept]
    sy = [math.log(float(r["detrended_sd_ms"])) for r in kept]
    slo, shi = cluster_boot_ci(sx, sy, [r["file"] for r in kept])
    print(f"  S07, one of each repeated call: n={len(kept)}, beta={ols_slope(sx, sy):+.3f} [{slo:+.3f}, {shi:+.3f}]")
    for src in ("WhAM_DSWP_S07", "DCLDE2022_6ch_Hawaii", "NOAA_ADEON_4CH"):
        print(f"  {src}: median scatter {statistics.median(100 * float(r['detrended_sd_ms']) / float(r['mean_ici_ms']) for r in by_src[src]):.1f}% of the gap")

    # Truncation bias simulation under pure fixed-ms motor error (beta_true = 0)
    rng = random.Random(20261223)
    means_pool = [float(r["mean_ici_ms"]) for r in cands]
    for sigma in (10.0, 30.0, 60.0, 80.0):
        sim_x, sim_y, sim_sd = [], [], []
        for _ in range(10):
            for mu in means_pool:
                gs = [mu + rng.gauss(0.0, sigma) for _ in range(5)]
                if min(gs) >= 35.0 and (max(gs) / min(gs)) <= 1.45:
                    sd = detrend_sd(gs)
                    if sd > 0.05:
                        sim_x.append(math.log(sum(gs) / len(gs)))
                        sim_y.append(math.log(sd))
                        sim_sd.append(sd)
        bsim = ols_slope(sim_x, sim_y)
        print(f"SIM beta_true=0 (sigma={sigma:4.1f} ms) + max/min<=1.45: n={len(sim_x):4d}, apparent beta={bsim:+.3f}, med_sd={statistics.median(sim_sd):.2f} ms")

    with (HERE / "groups.csv").open(encoding="utf-8") as f:
        grows = list(csv.DictReader(f))
    for rule in ("T-1427", "no outlier rule"):
        for min_n in (5, 8):
            sub = [r for r in grows if r["rule"] == rule and int(r["n_calls"]) >= min_n]
            gw = [float(r["n_calls"]) for r in sub]
            bg = ols_slope([math.log(float(r["mean_gap_ms"])) for r in sub], [math.log(float(r["rms_err_ms"])) for r in sub], gw)
            print(f"groups, {rule}, at least {min_n} calls: {len(sub)} groups, {int(sum(gw))} calls, beta={bg:+.2f}, median error {statistics.median(float(r['rms_err_ms']) for r in sub):.0f} ms")


if __name__ == "__main__":
    main()
