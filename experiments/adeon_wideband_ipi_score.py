#!/usr/bin/env python3
"""Offline stdlib-only pre-registered scorer for ADEON 375-512 kHz wideband IPI study.

Reads experiments/adeon-wideband-ipi-days.csv and the committed 3D track / coordination tables
in experiments/adeon/ (season-recordings.csv, heading-days.csv, formation-days.csv,
vertical-recordings.csv, neighbours-days.csv), excludes all 20 quarantined DEV days, and scores
all pre-registered primary and secondary hypotheses (H1, H2a, H2b, H3, H4) plus sensitivities S1-S7.

Zero third-party dependencies (Python 3.12 stdlib only) for fast CI and offline replay.
Plan: experiments/adeon-wideband-ipi-plan.md
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime as dt
import json
import math
import random
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
ADEON_DIR = REPO_ROOT / "experiments" / "adeon"
DEFAULT_CSV = REPO_ROOT / "experiments" / "adeon-wideband-ipi-days.csv"

SEED = 20261223
N_PERM = 10000
N_BOOT = 2000


def _f(v: str | None) -> float | None:
    if v is None or v == "":
        return None
    x = float(v)
    return None if math.isnan(x) else x


def median(xs: list[float]) -> float:
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return math.nan
    m = n // 2
    return s[m] if n % 2 == 1 else 0.5 * (s[m - 1] + s[m])


def percentile(xs: list[float], p: float) -> float:
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return math.nan
    if n == 1:
        return s[0]
    k = (p / 100.0) * (n - 1)
    lo = int(math.floor(k))
    hi = min(n - 1, lo + 1)
    return s[lo] + (k - lo) * (s[hi] - s[lo])


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs) if xs else math.nan


def ranks(xs: list[float]) -> list[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    out = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[order[k]] = avg_r
        i = j + 1
    return out


def pearson(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 3:
        return math.nan
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs)
    dy = sum((y - my) ** 2 for y in ys)
    if dx <= 1e-30 or dy <= 1e-30:
        return math.nan
    return num / math.sqrt(dx * dy)


def spearman(xs: list[float], ys: list[float]) -> float:
    if len(xs) < 3:
        return math.nan
    return pearson(ranks(xs), ranks(ys))


def spearman_perm(xs: list[float], ys: list[float], rng: random.Random, n_perm: int = N_PERM) -> tuple[float, float]:
    r_obs = spearman(xs, ys)
    if math.isnan(r_obs):
        return math.nan, math.nan
    rx = ranks(xs)
    ry = ranks(ys)
    ge = 0
    perm = list(ry)
    for _ in range(n_perm):
        rng.shuffle(perm)
        if abs(pearson(rx, perm)) >= abs(r_obs) - 1e-12:
            ge += 1
    return r_obs, (ge + 1) / (n_perm + 1)


def solve_ols(X: list[list[float]], y: list[float]) -> list[float]:
    """Solve normal equations (X^T X + 1e-12 I) b = X^T y via Gaussian elimination with partial pivoting."""
    p = len(X[0])
    n = len(X)
    A = [[0.0] * (p + 1) for _ in range(p)]
    for j in range(p):
        for k in range(p):
            A[j][k] = sum(X[i][j] * X[i][k] for i in range(n))
        A[j][j] += 1e-12
        A[j][p] = sum(X[i][j] * y[i] for i in range(n))
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(A[r][col]))
        A[col], A[piv] = A[piv], A[col]
        diag = A[col][col]
        if abs(diag) < 1e-15:
            continue
        for r in range(col + 1, p):
            fac = A[r][col] / diag
            for c in range(col, p + 1):
                A[r][c] -= fac * A[col][c]
    b = [0.0] * p
    for col in range(p - 1, -1, -1):
        if abs(A[col][col]) < 1e-15:
            b[col] = 0.0
        else:
            b[col] = (A[col][p] - sum(A[col][c] * b[c] for c in range(col + 1, p))) / A[col][col]
    return b


def residuals(y: list[float], Z: list[list[float]]) -> list[float]:
    b = solve_ols(Z, y)
    return [y[i] - sum(Z[i][j] * b[j] for j in range(len(b))) for i in range(len(y))]


def partial_spearman(xs: list[float], ys: list[float], Z: list[list[float]], rng: random.Random, n_perm: int = N_PERM) -> tuple[float, float]:
    """Freedman-Lane permutation test of partial rank correlation r(rank(x), rank(y) | Z)."""
    if len(xs) < len(Z[0]) + 4:
        return math.nan, math.nan
    rx = ranks(xs)
    ry = ranks(ys)
    ex = residuals(rx, Z)
    ey = residuals(ry, Z)
    r_obs = pearson(ex, ey)
    if math.isnan(r_obs):
        return math.nan, math.nan
    # Freedman-Lane: fit ry ~ Z, permute ey, add back fitted values, re-residualize (equivalent to permuting ey against ex)
    ge = 0
    perm = list(ey)
    for _ in range(n_perm):
        rng.shuffle(perm)
        ey_p = residuals(perm, Z)
        if abs(pearson(ex, ey_p)) >= abs(r_obs) - 1e-12:
            ge += 1
    return r_obs, (ge + 1) / (n_perm + 1)


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Exact two-sided Fisher test (sum of table probabilities <= p_obs) for [[a, b], [c, d]]."""
    r1, r2 = a + b, c + d
    c1, c2 = a + c, b + d
    n = r1 + r2
    if n == 0 or r1 == 0 or r2 == 0 or c1 == 0 or c2 == 0:
        return 1.0
    denom = math.comb(n, c1)

    def prob(k: int) -> float:
        return math.comb(r1, k) * math.comb(r2, c1 - k) / denom

    p_obs = prob(a)
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    total = 0.0
    for k in range(lo, hi + 1):
        pk = prob(k)
        if pk <= p_obs * (1.0 + 1e-12):
            total += pk
    return min(1.0, total)


def mann_whitney_perm(xs: list[float], ys: list[float], rng: random.Random, n_perm: int = N_PERM) -> dict:
    """Two-sided permutation Mann-Whitney U (rank-sum) test + mean/median difference + bootstrap 95% CI."""
    nx, ny = len(xs), len(ys)
    if nx == 0 or ny == 0:
        return {"nx": nx, "ny": ny, "u_auc": math.nan, "diff_mean": math.nan, "diff_med": math.nan, "p_perm": math.nan}
    comb = xs + ys
    r = ranks(comb)
    rx_sum = sum(r[:nx])
    u_x = rx_sum - nx * (nx + 1) / 2.0
    auc = u_x / (nx * ny)
    target = abs(rx_sum - nx * (nx + ny + 1) / 2.0)
    ge = 0
    idx = list(range(nx + ny))
    for _ in range(n_perm):
        rng.shuffle(idx)
        s = sum(r[idx[i]] for i in range(nx))
        if abs(s - nx * (nx + ny + 1) / 2.0) >= target - 1e-12:
            ge += 1
    p_perm = (ge + 1) / (n_perm + 1)
    # Bootstrap 95% CI on mean difference (x - y)
    diffs = []
    for _ in range(N_BOOT):
        bx = [xs[rng.randrange(nx)] for _ in range(nx)]
        by = [ys[rng.randrange(ny)] for _ in range(ny)]
        diffs.append(mean(bx) - mean(by))
    return {
        "nx": nx,
        "ny": ny,
        "mean_x": round(mean(xs), 4),
        "med_x": round(median(xs), 4),
        "mean_y": round(mean(ys), 4),
        "med_y": round(median(ys), 4),
        "diff_mean": round(mean(xs) - mean(ys), 4),
        "diff_mean_ci95": [round(percentile(diffs, 2.5), 4), round(percentile(diffs, 97.5), 4)],
        "diff_med": round(median(xs) - median(ys), 4),
        "u_auc": round(auc, 4),
        "p_perm": round(p_perm, 6),
    }


def kruskal_wallis_perm(groups: dict[str, list[float]], rng: random.Random, n_perm: int = N_PERM) -> dict:
    valid = {k: v for k, v in groups.items() if len(v) >= 2}
    if len(valid) < 2:
        return {"k": len(valid), "H": math.nan, "p_perm": math.nan}
    keys = sorted(valid)
    sizes = [len(valid[k]) for k in keys]
    flat = [x for k in keys for x in valid[k]]
    n = len(flat)
    r = ranks(flat)

    def h_stat(rank_vals: list[float]) -> float:
        off = 0
        s = 0.0
        for sz in sizes:
            rsum = sum(rank_vals[off : off + sz])
            s += (rsum * rsum) / sz
            off += sz
        return (12.0 / (n * (n + 1))) * s - 3.0 * (n + 1)

    h_obs = h_stat(r)
    ge = 0
    perm = list(r)
    for _ in range(n_perm):
        rng.shuffle(perm)
        if h_stat(perm) >= h_obs - 1e-12:
            ge += 1
    return {
        "k": len(keys),
        "n_total": n,
        "H": round(h_obs, 4),
        "p_perm": round((ge + 1) / (n_perm + 1), 6),
        "by_group": {k: {"n": len(valid[k]), "med": round(median(valid[k]), 4), "mean": round(mean(valid[k]), 4)} for k in keys},
    }


def binom_two_sided_gt_half(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    p_obs = math.comb(n, k) * (0.5 ** n)
    tot = 0.0
    for j in range(n + 1):
        pj = math.comb(n, j) * (0.5 ** n)
        if pj <= p_obs * (1.0 + 1e-12):
            tot += pj
    return min(1.0, tot)


def load_coordination_tables() -> dict[str, dict]:
    """Load station-day coordination metrics from committed ADEON tables (2017-2018 & 2019-2020)."""
    coord: dict[str, dict] = collections.defaultdict(dict)

    # Season 1 (2017-2018): season-recordings.csv -> aggregate by station_day
    s1_w = collections.defaultdict(lambda: [0.0, 0.0, 0, 0.0])  # w_sum, wp_sum, dpm_sum, dp_sum
    with (ADEON_DIR / "season-recordings.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            sd = r["station_day"]
            s1_w[sd][0] += float(r["weight"])
            s1_w[sd][1] += float(r["weighted_product"])
            s1_w[sd][2] += int(r["depth_pair_minutes"])
            s1_w[sd][3] += float(r["depth_product_sum"])
    for sd, (w, wp, dpm, dp) in s1_w.items():
        if w > 0:
            coord[sd]["course_vel"] = wp / w
            coord[sd]["course_weight"] = w
        if dpm > 0:
            coord[sd]["depth_corr"] = dp / dpm
            coord[sd]["depth_pair_min"] = dpm

    # Season 3 (2019-2020): heading-days.csv, formation-days.csv, vertical-recordings.csv, neighbours-days.csv
    with (ADEON_DIR / "heading-days.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            sd = r["station_day"]
            coord[sd]["course_vel"] = float(r["common_velocity_m2_s2"])
            coord[sd]["course_weight"] = float(r["weight"])
    with (ADEON_DIR / "formation-days.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            if r["score"] == "":
                continue
            sd = r["station_day"]
            coord[sd]["form_score"] = float(r["score"])
            coord[sd]["form_weight"] = float(r["weight"])
    v3 = collections.defaultdict(lambda: [0, 0.0])
    with (ADEON_DIR / "vertical-recordings.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            sd = r["station_day"]
            v3[sd][0] += int(r["pair_minutes"])
            v3[sd][1] += float(r["product_sum"])
    for sd, (pm, ps) in v3.items():
        if pm > 0:
            coord[sd]["depth_corr"] = ps / pm
            coord[sd]["depth_pair_min"] = pm
    with (ADEON_DIR / "neighbours-days.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            sd = r["deployment"].split("_")[0] + r["date"]
            if r["pace_ab"] != "":
                coord[sd]["pace_ab"] = float(r["pace_ab"])
    return coord


def load_days(csv_path: Path) -> list[dict]:
    coord = load_coordination_tables()
    rows = []
    with csv_path.open(newline="") as f:
        for r in csv.DictReader(f):
            r_parsed = dict(r)
            for k in ("n_whales", "day_max_whales", "n_whale_minutes", "rec_minutes", "n_recs_day", "day_n_sel", "pair_both_qual"):
                r_parsed[k] = int(r[k])
            for k in (
                "med_depth_m", "med_range_m", "single_dz_m", "day_ipi_ms", "day_z_joint_h",
                "day_med_snr_db", "pair_dipi_ms", "day_cep_ipi_ms",
                "bef_ipi_ms", "bef_z_joint_h", "aft_ipi_ms", "aft_z_joint_h",
                "bef_lg_nonharm_z", "aft_lg_nonharm_z", "bef_quiet_z_joint_h", "aft_quiet_z_joint_h",
            ):
                r_parsed[k] = _f(r.get(k))
            r_parsed["coord"] = coord.get(r["station_day"], {})
            rows.append(r_parsed)
    return rows


def merge_encounters(rows: list[dict], max_gap_days: int = 2) -> list[dict]:
    """Merge station-days at the same site within <= max_gap_days into independent encounter units."""
    by_site: dict[str, list[dict]] = collections.defaultdict(list)
    for r in rows:
        by_site[r["site"]].append(r)
    encounters: list[dict] = []
    for site, srows in sorted(by_site.items()):
        srows = sorted(srows, key=lambda x: x["date"])
        clusters: list[list[dict]] = []
        for r in srows:
            d_cur = dt.date.fromisoformat(r["date"])
            if not clusters:
                clusters.append([r])
            else:
                d_prev = dt.date.fromisoformat(clusters[-1][-1]["date"])
                if (d_cur - d_prev).days <= max_gap_days:
                    clusters[-1].append(r)
                else:
                    clusters.append([r])
        for idx, cl in enumerate(clusters):
            ipis = [r["day_ipi_ms"] for r in cl if r["day_ipi_ms"] is not None]
            if not ipis:
                continue
            cw = sum(r["coord"].get("course_weight", 0.0) for r in cl)
            cwp = sum(r["coord"].get("course_weight", 0.0) * r["coord"].get("course_vel", 0.0) for r in cl if "course_vel" in r["coord"])
            fw = sum(r["coord"].get("form_weight", 0.0) for r in cl)
            fws = sum(r["coord"].get("form_weight", 0.0) * r["coord"].get("form_score", 0.0) for r in cl if "form_score" in r["coord"])
            encounters.append({
                "encounter_id": f"{site}_E{idx:03d}_{cl[0]['date']}",
                "site": site,
                "season": cl[0]["season"],
                "n_days": len(cl),
                "day_ipi_ms": median(ipis),
                "day_z_joint_h": max(r["day_z_joint_h"] for r in cl if r["day_z_joint_h"] is not None),
                "n_whales": max(r["n_whales"] for r in cl),
                "day_max_whales": max(r["day_max_whales"] for r in cl),
                "med_depth_m": median([r["med_depth_m"] for r in cl]),
                "med_range_m": median([r["med_range_m"] for r in cl]),
                "day_med_snr_db": median([r["day_med_snr_db"] for r in cl if r["day_med_snr_db"] is not None]),
                "day_n_sel": sum(r["day_n_sel"] for r in cl),
                "coord": {
                    **({"course_vel": cwp / cw, "course_weight": cw} if cw > 0 else {}),
                    **({"form_score": fws / fw, "form_weight": fw} if fw > 0 else {}),
                },
            })
    return encounters


def build_confounder_matrix(rows: list[dict], include_depth: bool = True) -> list[list[float]]:
    sites = sorted({r["site"] for r in rows})
    seasons = sorted({r["season"] for r in rows})
    Z = []
    for r in rows:
        vec = [1.0]
        for s in sites[1:]:
            vec.append(1.0 if r["site"] == s else 0.0)
        for se in seasons[1:]:
            vec.append(1.0 if r["season"] == se else 0.0)
        vec.append(math.log(max(r["med_range_m"], 1.0)))
        if include_depth:
            vec.append(r["med_depth_m"])
        vec.append(r["day_med_snr_db"] if r["day_med_snr_db"] is not None else 0.0)
        vec.append(math.log(max(r["day_n_sel"], 1)))
        Z.append(vec)
    return Z


def score_h1(qual: list[dict], rng: random.Random, small_lt: float = 4.0, large_ge: float = 4.2, group_ge: int = 3) -> dict:
    small = [r for r in qual if r["day_ipi_ms"] < small_lt]
    mid = [r for r in qual if small_lt <= r["day_ipi_ms"] < large_ge]
    large = [r for r in qual if r["day_ipi_ms"] >= large_ge]

    lg_grp = sum(1 for r in large if r["n_whales"] >= group_ge)
    sm_grp = sum(1 for r in small if r["n_whales"] >= group_ge)
    p_fisher = fisher_exact_two_sided(lg_grp, len(large) - lg_grp, sm_grp, len(small) - sm_grp)
    rate_lg = lg_grp / len(large) if large else math.nan
    rate_sm = sm_grp / len(small) if small else math.nan

    # Bootstrap 95% CI on rate difference (small - large)
    rate_diffs = []
    if large and small:
        for _ in range(N_BOOT):
            rl = sum(1 for _ in range(len(large)) if large[rng.randrange(len(large))]["n_whales"] >= group_ge) / len(large)
            rs = sum(1 for _ in range(len(small)) if small[rng.randrange(len(small))]["n_whales"] >= group_ge) / len(small)
            rate_diffs.append(rs - rl)

    mw_nw = mann_whitney_perm([float(r["n_whales"]) for r in large], [float(r["n_whales"]) for r in small], rng)

    grp_hi = [r["day_ipi_ms"] for r in qual if r["n_whales"] >= group_ge]
    grp_lo = [r["day_ipi_ms"] for r in qual if r["n_whales"] < group_ge]
    mw_ipi = mann_whitney_perm(grp_hi, grp_lo, rng)

    ipis = [r["day_ipi_ms"] for r in qual]
    nws = [float(r["n_whales"]) for r in qual]
    r_sp, p_sp = spearman_perm(ipis, nws, rng)
    Z = build_confounder_matrix(qual, include_depth=True)
    r_part, p_part = partial_spearman(ipis, nws, Z, rng)

    power_ok = len(large) >= 15 and len(small) >= 40
    return {
        "n_qual": len(qual),
        "n_small": len(small),
        "n_mid": len(mid),
        "n_large": len(large),
        "power_gate_met": power_ok,
        "H1a_group_rate": {
            "large_ge_k": f"{lg_grp}/{len(large)}",
            "large_rate": round(rate_lg, 4) if not math.isnan(rate_lg) else None,
            "small_ge_k": f"{sm_grp}/{len(small)}",
            "small_rate": round(rate_sm, 4) if not math.isnan(rate_sm) else None,
            "diff_small_minus_large": round(rate_sm - rate_lg, 4) if rate_diffs else None,
            "diff_ci95": [round(percentile(rate_diffs, 2.5), 4), round(percentile(rate_diffs, 97.5), 4)] if rate_diffs else None,
            "fisher_p_two_sided": round(p_fisher, 6),
        },
        "H1a_n_whales_large_vs_small": mw_nw,
        "H1b_ipi_group_vs_small": mw_ipi,
        "H1b_spearman_ipi_nw": {"r": round(r_sp, 4) if not math.isnan(r_sp) else None, "p_perm": round(p_sp, 6) if not math.isnan(p_sp) else None},
        "H1b_partial_spearman_ipi_nw": {"r": round(r_part, 4) if not math.isnan(r_part) else None, "p_perm": round(p_part, 6) if not math.isnan(p_part) else None},
    }


def score_h2a(qual: list[dict], rng: random.Random) -> dict:
    out = {}
    specs = [
        ("shared_course", "course_vel", "course_weight"),
        ("side_by_side", "form_score", "form_weight"),
        ("shared_depth", "depth_corr", "depth_pair_min"),
        ("click_pace", "pace_ab", None),
    ]
    for label, vkey, wkey in specs:
        sub = [r for r in qual if vkey in r["coord"]]
        if not sub:
            out[label] = {"n_days": 0}
            continue
        sm = [r for r in sub if r["day_ipi_ms"] < 4.0]
        md = [r for r in sub if 4.0 <= r["day_ipi_ms"] < 4.2]
        lg = [r for r in sub if r["day_ipi_ms"] >= 4.2]
        lg5 = [r for r in sub if r["day_ipi_ms"] >= 5.0]
        ipis = [r["day_ipi_ms"] for r in sub]
        vals = [r["coord"][vkey] for r in sub]
        r_sp, p_sp = spearman_perm(ipis, vals, rng)
        w_tot = sum(r["coord"][wkey] for r in sub) if wkey else len(sub)
        w_sm = sum(r["coord"][wkey] for r in sm) if wkey else len(sm)
        w_lg = sum(r["coord"][wkey] for r in lg) if wkey else len(lg)
        sm_val_w = (sum(r["coord"][wkey] * r["coord"][vkey] for r in sm) / w_sm) if (wkey and w_sm > 0) else (mean([r["coord"][vkey] for r in sm]) if sm else math.nan)
        lg_val_w = (sum(r["coord"][wkey] * r["coord"][vkey] for r in lg) / w_lg) if (wkey and w_lg > 0) else (mean([r["coord"][vkey] for r in lg]) if lg else math.nan)
        out[label] = {
            "n_days": len(sub),
            "n_small_lt4p0": len(sm),
            "n_mid_4p0_4p2": len(md),
            "n_large_ge4p2": len(lg),
            "n_bull_ge5p0": len(lg5),
            "small_day_share": round(len(sm) / len(sub), 4),
            "small_day_binom_p": round(binom_two_sided_gt_half(len(sm), len(sub)), 6),
            "small_weight_share": round(w_sm / w_tot, 4) if w_tot > 0 else None,
            "large_weight_share": round(w_lg / w_tot, 4) if w_tot > 0 else None,
            "small_weighted_metric": round(sm_val_w, 4) if not math.isnan(sm_val_w) else None,
            "large_weighted_metric": round(lg_val_w, 4) if not math.isnan(lg_val_w) else None,
            "spearman_ipi_metric": {"r": round(r_sp, 4) if not math.isnan(r_sp) else None, "p_perm": round(p_sp, 6) if not math.isnan(p_sp) else None},
        }
    return out


def score_h2b(rows: list[dict], rng: random.Random, z_min: float = 4.5) -> dict:
    """10-min within-encounter repeatability & multi-whale size coherence vs within-(site,season) stranger-day null."""
    out = {}
    for label, pred in (("all_qual_pairs", lambda r: True), ("single_whale_nw1", lambda r: r["n_whales"] == 1), ("multi_whale_nw_ge2", lambda r: r["n_whales"] >= 2), ("large_group_nw_ge3", lambda r: r["n_whales"] >= 3)):
        sub = [
            r for r in rows
            if r["bef_ipi_ms"] is not None and r["aft_ipi_ms"] is not None
            and r["bef_z_joint_h"] is not None and r["aft_z_joint_h"] is not None
            and r["bef_z_joint_h"] >= z_min and r["aft_z_joint_h"] >= z_min
            and pred(r)
        ]
        if len(sub) < 3:
            out[label] = {"n_pairs": len(sub)}
            continue
        bef = [r["bef_ipi_ms"] for r in sub]
        aft = [r["aft_ipi_ms"] for r in sub]
        obs_abs = [abs(a - b) for b, a in zip(bef, aft)]
        obs_med = median(obs_abs)
        obs_mean = mean(obs_abs)
        r_sp, p_sp = spearman_perm(bef, aft, rng)

        # Within-(site, season) stranger-day null: permute aft within each (site, season) stratum!
        strata: dict[tuple[str, str], list[int]] = collections.defaultdict(list)
        for i, r in enumerate(sub):
            strata[(r["site"], r["season"])].append(i)
        null_meds = []
        le = 0
        for _ in range(N_PERM):
            perm_aft = list(aft)
            for idxs in strata.values():
                if len(idxs) >= 2:
                    vals = [aft[i] for i in idxs]
                    rng.shuffle(vals)
                    for i, v in zip(idxs, vals):
                        perm_aft[i] = v
            nm = median([abs(pa - b) for b, pa in zip(bef, perm_aft)])
            null_meds.append(nm)
            if nm <= obs_med + 1e-12:
                le += 1
        out[label] = {
            "n_pairs": len(sub),
            "obs_med_abs_dipi_ms": round(obs_med, 4),
            "obs_mean_abs_dipi_ms": round(obs_mean, 4),
            "null_med_abs_dipi_ms": round(mean(null_meds), 4),
            "p_stranger_one_sided": round((le + 1) / (N_PERM + 1), 6),
            "frac_within_0p25ms": round(sum(1 for d in obs_abs if d <= 0.25) / len(obs_abs), 4),
            "frac_within_0p50ms": round(sum(1 for d in obs_abs if d <= 0.50) / len(obs_abs), 4),
            "spearman_bef_aft": {"r": round(r_sp, 4), "p_perm": round(p_sp, 6)},
        }
    return out


def score_h3(qual: list[dict], rng: random.Random) -> dict:
    by_site: dict[str, list[float]] = collections.defaultdict(list)
    for r in qual:
        by_site[r["site"]].append(r["day_ipi_ms"])
    kw = kruskal_wallis_perm(by_site, rng)
    pairwise = {}
    for a, b in (("ble", "sav"), ("ble", "wil"), ("sav", "wil")):
        if len(by_site[a]) >= 3 and len(by_site[b]) >= 3:
            pairwise[f"{a}_vs_{b}"] = mann_whitney_perm(by_site[a], by_site[b], rng)
    ipis = [r["day_ipi_ms"] for r in qual]
    deps = [r["med_depth_m"] for r in qual]
    r_raw, p_raw = spearman_perm(ipis, deps, rng)
    Z_nd = build_confounder_matrix(qual, include_depth=False)
    r_part, p_part = partial_spearman(ipis, deps, Z_nd, rng)
    by_site_depth = {}
    for st in sorted(by_site):
        ssub = [r for r in qual if r["site"] == st]
        if len(ssub) >= 5:
            rs, ps = spearman_perm([r["day_ipi_ms"] for r in ssub], [r["med_depth_m"] for r in ssub], rng)
            by_site_depth[st] = {"n": len(ssub), "r": round(rs, 4), "p_perm": round(ps, 6)}
    return {
        "H3a_site_kruskal": kw,
        "H3a_pairwise": pairwise,
        "H3b_depth_raw_spearman": {"n": len(qual), "r": round(r_raw, 4), "p_perm": round(p_raw, 6)},
        "H3b_depth_partial_spearman": {"r": round(r_part, 4), "p_perm": round(p_part, 6)},
        "H3b_by_site": by_site_depth,
    }


def score_h4(rows: list[dict], rng: random.Random) -> dict:
    out = {}
    for min_dz in (50.0, 100.0):
        sub = [
            r for r in rows
            if r["n_whales"] == 1
            and r["pair_both_qual"] == 1
            and r["pair_dipi_ms"] is not None
            and abs(r["pair_dipi_ms"]) <= 0.50
            and r["single_dz_m"] is not None
            and abs(r["single_dz_m"]) >= min_dz
            and r["bef_ipi_ms"] is not None
        ]
        if len(sub) < 3:
            out[f"dz_ge_{int(min_dz)}m"] = {"n_dives": len(sub), "power_gate_met": False}
            continue
        dzs = [r["single_dz_m"] for r in sub]
        dpcts = [100.0 * r["pair_dipi_ms"] / r["bef_ipi_ms"] for r in sub]
        r_sp, p_sp = spearman_perm(dzs, dpcts, rng)
        # Slope (% per 100 m)
        mx, my = mean(dzs), mean(dpcts)
        denom = sum((x - mx) ** 2 for x in dzs)
        slope_100m = (sum((x - mx) * (y - my) for x, y in zip(dzs, dpcts)) / denom * 100.0) if denom > 1e-12 else math.nan
        slopes = []
        for _ in range(N_BOOT):
            idxs = [rng.randrange(len(sub)) for _ in range(len(sub))]
            bx = [dzs[i] for i in idxs]
            by = [dpcts[i] for i in idxs]
            bmx, bmy = mean(bx), mean(by)
            bd = sum((x - bmx) ** 2 for x in bx)
            if bd > 1e-12:
                slopes.append(sum((x - bmx) * (y - bmy) for x, y in zip(bx, by)) / bd * 100.0)
        out[f"dz_ge_{int(min_dz)}m"] = {
            "n_dives": len(sub),
            "power_gate_met": len(sub) >= 15,
            "spearman_r": round(r_sp, 4),
            "p_perm": round(p_sp, 6),
            "slope_pct_per_100m": round(slope_100m, 4) if not math.isnan(slope_100m) else None,
            "slope_ci95": [round(percentile(slopes, 2.5), 4), round(percentile(slopes, 97.5), 4)] if slopes else None,
        }
    return out


def score_s7_controls(rows: list[dict]) -> dict:
    qzs = []
    for r in rows:
        for k in ("bef_quiet_z_joint_h", "aft_quiet_z_joint_h"):
            if r[k] is not None:
                qzs.append(r[k])
    # Non-harmonic large-whale secondary peaks inside SMALL multi-whale groups (nw>=3, day_ipi<4.0)
    sm_multi = [r for r in rows if r["day_ipi_ms"] is not None and r["day_ipi_ms"] < 4.0 and r["n_whales"] >= 3]
    hidden_4p5 = 0
    hidden_5p5 = 0
    for r in sm_multi:
        lzs = [r[k] for k in ("bef_lg_nonharm_z", "aft_lg_nonharm_z") if r[k] is not None]
        if lzs and max(lzs) >= 4.5:
            hidden_4p5 += 1
        if lzs and max(lzs) >= 5.5:
            hidden_5p5 += 1
    return {
        "n_quiet_files": len(qzs),
        "quiet_z_median": round(median(qzs), 3) if qzs else None,
        "quiet_z_max": round(max(qzs), 3) if qzs else None,
        "quiet_fp_ge4p5": f"{sum(1 for z in qzs if z >= 4.5)}/{len(qzs)}",
        "quiet_fp_ge5p5": f"{sum(1 for z in qzs if z >= 5.5)}/{len(qzs)}",
        "small_multi_nw_ge3_n": len(sm_multi),
        "hidden_nonharm_large_ge4p5": f"{hidden_4p5}/{len(sm_multi)}",
        "hidden_nonharm_large_ge5p5": f"{hidden_5p5}/{len(sm_multi)}",
    }


def score_all(csv_path: Path) -> dict:
    rng = random.Random(SEED)
    all_rows = load_days(csv_path)
    dev_rows = [r for r in all_rows if r["split"] == "DEV"]
    blind_rows = [r for r in all_rows if r["split"] != "DEV"]
    untouched_rows = [r for r in all_rows if r["split"] == "BLIND_UNTOUCHED"]

    blind_qual = [r for r in blind_rows if r["day_ipi_ms"] is not None]
    untouched_qual = [r for r in untouched_rows if r["day_ipi_ms"] is not None]
    enc_qual = merge_encounters(blind_qual, max_gap_days=2)
    enc_untouched = merge_encounters(untouched_qual, max_gap_days=2)

    # Strict Z >= 5.5 subset and CEP-only subset (S3)
    strict_z_qual = [r for r in blind_qual if r["day_z_joint_h"] is not None and r["day_z_joint_h"] >= 5.5]
    cep_qual = []
    for r in blind_rows:
        if r["day_cep_ipi_ms"] is not None:
            rc = dict(r)
            rc["day_ipi_ms"] = r["day_cep_ipi_ms"]
            cep_qual.append(rc)

    # Site & season slices (S4)
    ble_qual = [r for r in blind_qual if r["site"] == "ble"]
    s4_seasons = {}
    for se in ("2017-2018", "2018-2019", "2019-2020"):
        sub = [r for r in blind_qual if r["season"] == se]
        s4_seasons[se] = score_h1(sub, rng)

    # Threshold sensitivities (S5)
    s5 = {
        "large_ge4p0_nw3": score_h1(blind_qual, rng, small_lt=4.0, large_ge=4.0, group_ge=3)["H1a_group_rate"],
        "large_ge4p5_nw3": score_h1(blind_qual, rng, small_lt=4.0, large_ge=4.5, group_ge=3)["H1a_group_rate"],
        "large_ge5p0_nw3": score_h1(blind_qual, rng, small_lt=4.0, large_ge=5.0, group_ge=3)["H1a_group_rate"],
        "large_ge4p2_nw2": score_h1(blind_qual, rng, small_lt=4.0, large_ge=4.2, group_ge=2)["H1a_group_rate"],
        "large_ge4p2_nw4": score_h1(blind_qual, rng, small_lt=4.0, large_ge=4.2, group_ge=4)["H1a_group_rate"],
        "large_ge4p2_nw5": score_h1(blind_qual, rng, small_lt=4.0, large_ge=4.2, group_ge=5)["H1a_group_rate"],
    }

    ipis = [r["day_ipi_ms"] for r in blind_qual]
    out = {
        "accounting": {
            "total_station_days": len(all_rows),
            "dev_excluded": len(dev_rows),
            "blind_total": len(blind_rows),
            "blind_qualifying": len(blind_qual),
            "blind_abstained": len(blind_rows) - len(blind_qual),
            "untouched_total": len(untouched_rows),
            "untouched_qualifying": len(untouched_qual),
            "blind_encounters_ge3d": len(enc_qual),
            "untouched_encounters_ge3d": len(enc_untouched),
            "blind_ipi_summary_ms": {
                "min": round(min(ipis), 4) if ipis else None,
                "p10": round(percentile(ipis, 10), 4) if ipis else None,
                "p25": round(percentile(ipis, 25), 4) if ipis else None,
                "med": round(median(ipis), 4) if ipis else None,
                "p75": round(percentile(ipis, 75), 4) if ipis else None,
                "p90": round(percentile(ipis, 90), 4) if ipis else None,
                "max": round(max(ipis), 4) if ipis else None,
            },
        },
        "H1_primary_blind": score_h1(blind_qual, rng),
        "H1_S1_untouched": score_h1(untouched_qual, rng),
        "H1_S2_encounters": score_h1(enc_qual, rng),
        "H1_S2_untouched_encounters": score_h1(enc_untouched, rng),
        "H1_S3_strict_Z5p5": score_h1(strict_z_qual, rng),
        "H1_S3_cep_only": score_h1(cep_qual, rng),
        "H1_S4_ble_only": score_h1(ble_qual, rng),
        "H1_S4_by_season": s4_seasons,
        "H1_S5_thresholds": s5,
        "H2a_coordination_blind": score_h2a(blind_qual, rng),
        "H2a_coordination_untouched": score_h2a(untouched_qual, rng),
        "H2b_coherence_blind": score_h2b(blind_rows, rng, z_min=4.5),
        "H2b_coherence_untouched": score_h2b(untouched_rows, rng, z_min=4.5),
        "H2b_coherence_strict_Z5p5": score_h2b(blind_rows, rng, z_min=5.5),
        "H3_site_depth_blind": score_h3(blind_qual, rng),
        "H3_site_depth_untouched": score_h3(untouched_qual, rng),
        "H3_site_depth_encounters": score_h3(enc_qual, rng),
        "H4_single_whale_dive_blind": score_h4(blind_rows, rng),
        "S7_controls_blind": score_s7_controls(blind_rows),
    }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Score pre-registered ADEON 375-512 kHz wideband IPI study offline.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    res = score_all(args.csv)
    txt = json.dumps(res, indent=2, sort_keys=True)
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(txt + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
