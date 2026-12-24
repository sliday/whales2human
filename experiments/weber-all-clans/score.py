"""Test fixed-ms vs fixed-% click-timing tolerance across all 7 Pacific clans (S02).

Standard library only (Python 3.11+). See experiments/weber-all-clans/plan.md.
Usage:
    python3 -I experiments/weber-all-clans/score.py "$D/S02/pacific_coda_data.csv"
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
MIN_GROUP_CALLS = 8
EVEN_RATIO = 1.3
BOOT_DRAWS = 999
SEED = 2026
LOG_2PI = math.log(2.0 * math.pi)


def verify_sha(path: Path) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != S02_SHA:
        raise SystemExit(f"SHA-256 mismatch for {path}: got {got}, expected {S02_SHA}")


def parse_float(s: str) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def load_groups(path: Path) -> tuple[list[dict], dict[str, int]]:
    verify_sha(path)
    stats: dict[str, int] = defaultdict(int)
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    raw_groups: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)

    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            stats["total"] += 1
            clan = (r.get("clan_name") or "").strip()
            if not clan or clan == "#N/A":
                stats["no_clan"] += 1
                continue
            date = (r.get("date") or "").strip()
            if not DATE_RE.match(date):
                stats["bad_date"] += 1
                continue
            ctype = (r.get("coda_type") or "").strip()
            if not ctype or ctype == "#N/A":
                stats["no_type"] += 1
                continue
            nc_f = parse_float(r.get("nclicks") or "")
            if nc_f is None or int(nc_f) != nc_f:
                stats["bad_nclicks"] += 1
                continue
            nc = int(nc_f)
            if nc < 5 or nc > 10:
                stats["nclicks_out_of_range"] += 1
                continue
            m = nc - 1
            gaps_s: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}") or "")
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps_s.append(v)
            if not ok:
                stats["bad_gap"] += 1
                continue
            # Deduplicate within (date, clan, nclicks) using <= 2 ms tolerance
            dkey = (date, clan, nc)
            is_dup = False
            for prev in seen[dkey]:
                if max(abs(a - b) for a, b in zip(gaps_s, prev)) <= DUP_TOL_S:
                    is_dup = True
                    break
            if is_dup:
                stats["duplicate"] += 1
                continue
            seen[dkey].append(gaps_s)
            gaps_ms = [g * 1000.0 for g in gaps_s]
            raw_groups[(date, clan, ctype, nc)].append(gaps_ms)
            stats["eligible_calls"] += 1

    groups: list[dict] = []
    for (date, clan, ctype, nc), calls in sorted(raw_groups.items()):
        n = len(calls)
        if n < MIN_GROUP_CALLS:
            stats["small_group_calls"] += n
            continue
        m = nc - 1
        df_scale = m / (m - 1)
        col_sums = [sum(c[k] for c in calls) for k in range(m)]
        mean_gaps = [s / n for s in col_sums]
        ratio = max(mean_gaps) / min(mean_gaps)
        is_even = ratio < EVEN_RATIO

        pred_list: list[float] = []
        resid_sq_list: list[float] = []  # already scaled by df_scale
        abs_resid_list: list[float] = []
        pos_sq_sums = [0.0] * m

        for c in calls:
            # Leave-one-call-out template
            loo_means = [(col_sums[k] - c[k]) / (n - 1) for k in range(m)]
            scale = sum(c) / sum(loo_means)
            for k in range(m):
                p = scale * loo_means[k]
                r = c[k] - p
                pred_list.append(p)
                r2 = df_scale * r * r
                resid_sq_list.append(r2)
                abs_resid_list.append(abs(r))
                pos_sq_sums[k] += r2

        rms_ms = math.sqrt(sum(resid_sq_list) / len(resid_sq_list))
        mad_ms = 1.4826 * statistics.median(abs_resid_list)
        pos_rms_ms = [math.sqrt(pos_sq_sums[k] / n) for k in range(m)]

        groups.append({
            "date": date,
            "clan": clan,
            "ctype": ctype,
            "nc": nc,
            "n": n,
            "m": m,
            "mean_gap": sum(mean_gaps) / m,
            "mean_gaps": mean_gaps,
            "ratio": ratio,
            "is_even": is_even,
            "rms_ms": rms_ms,
            "mad_ms": mad_ms,
            "pos_rms_ms": pos_rms_ms,
            "preds": pred_list,
            "r2s": resid_sq_list,
        })
        stats["kept_groups"] += 1
        stats["kept_calls"] += n
    return groups, dict(stats)


def fit_power_law(preds: list[float], r2s: list[float]) -> tuple[float, float]:
    """MLE for sigma(p) = a * (p / 200)^beta minimizing Gaussian NLL."""
    n = len(preds)
    log_u = [math.log(p / 200.0) for p in preds]

    def nll_for_beta(beta: float) -> tuple[float, float]:
        two_b = 2.0 * beta
        s = 0.0
        for lu, r2 in zip(log_u, r2s):
            s += r2 * math.exp(-two_b * lu)
        a2 = max(s / n, 1e-12)
        # mean NLL = 0.5 * (log(2*pi) + log(a2) + 2*beta*mean(log_u) + 1)
        mean_lu = sum(log_u) / n
        return 0.5 * (LOG_2PI + math.log(a2) + two_b * mean_lu + 1.0), math.sqrt(a2)

    best_b = 0.0
    best_val = float("inf")
    for i in range(-10, 41):  # -0.5 to 2.0 in 0.05 steps
        b = i * 0.05
        v, _ = nll_for_beta(b)
        if v < best_val:
            best_val = v
            best_b = b

    lo, hi = best_b - 0.05, best_b + 0.05
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c = hi - gr * (hi - lo)
    d = lo + gr * (hi - lo)
    fc, _ = nll_for_beta(c)
    fd, _ = nll_for_beta(d)
    for _ in range(35):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc, _ = nll_for_beta(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd, _ = nll_for_beta(d)
    beta = 0.5 * (lo + hi)
    _, a = nll_for_beta(beta)
    return a, beta


def eval_nll_subset(groups: list[dict]) -> dict | None:
    """Leave-one-date-out Gaussian NLL per gap for M_ms, M_pct, and M_fit."""
    by_date: dict[str, list[dict]] = defaultdict(list)
    for g in groups:
        by_date[g["date"]].append(g)
    dates = sorted(by_date)
    if len(dates) < 5:
        return None

    date_stats: dict[str, tuple[float, float, float, int]] = {}
    betas: list[float] = []
    tot_ms = tot_pct = tot_fit = 0.0
    tot_gaps = 0

    for d_hold in dates:
        tr_preds: list[float] = []
        tr_r2s: list[float] = []
        for d, gs in by_date.items():
            if d == d_hold:
                continue
            for g in gs:
                tr_preds.extend(g["preds"])
                tr_r2s.extend(g["r2s"])
        n_tr = len(tr_preds)
        sig_ms2 = max(sum(tr_r2s) / n_tr, 1e-12)
        c_pct2 = max(sum(r2 / (p * p) for p, r2 in zip(tr_preds, tr_r2s)) / n_tr, 1e-12)
        a_fit, b_fit = fit_power_law(tr_preds, tr_r2s)
        betas.append(b_fit)

        d_ms = d_pct = d_fit = 0.0
        d_n = 0
        for g in by_date[d_hold]:
            for p, r2 in zip(g["preds"], g["r2s"]):
                d_ms += 0.5 * (LOG_2PI + math.log(sig_ms2) + r2 / sig_ms2)
                s_pct2 = c_pct2 * p * p
                d_pct += 0.5 * (LOG_2PI + math.log(s_pct2) + r2 / s_pct2)
                s_fit = a_fit * ((p / 200.0) ** b_fit)
                s_fit2 = max(s_fit * s_fit, 1e-12)
                d_fit += 0.5 * (LOG_2PI + math.log(s_fit2) + r2 / s_fit2)
                d_n += 1
        date_stats[d_hold] = (d_ms, d_pct, d_fit, d_n)
        tot_ms += d_ms
        tot_pct += d_pct
        tot_fit += d_fit
        tot_gaps += d_n

    nll_ms = tot_ms / tot_gaps
    nll_pct = tot_pct / tot_gaps
    nll_fit = tot_fit / tot_gaps
    delta = nll_pct - nll_ms  # > 0 means fixed-ms beats fixed-%

    rng = random.Random(SEED)
    deltas_boot: list[float] = []
    fit_vs_ms_boot: list[float] = []
    for _ in range(BOOT_DRAWS):
        b_ms = b_pct = b_fit = 0.0
        b_n = 0
        for _k in range(len(dates)):
            d = dates[rng.randrange(len(dates))]
            dm, dp, df, dn = date_stats[d]
            b_ms += dm
            b_pct += dp
            b_fit += df
            b_n += dn
        deltas_boot.append((b_pct - b_ms) / b_n)
        fit_vs_ms_boot.append((b_ms - b_fit) / b_n)
    deltas_boot.sort()
    fit_vs_ms_boot.sort()
    lo_idx = int(0.025 * BOOT_DRAWS)
    hi_idx = int(0.975 * BOOT_DRAWS)

    return {
        "dates": len(dates),
        "groups": len(groups),
        "calls": sum(g["n"] for g in groups),
        "gaps": tot_gaps,
        "nll_ms": nll_ms,
        "nll_pct": nll_pct,
        "nll_fit": nll_fit,
        "delta_pct_minus_ms": delta,
        "delta_ci": (deltas_boot[lo_idx], deltas_boot[hi_idx]),
        "fit_gain_over_ms": nll_ms - nll_fit,
        "fit_gain_ci": (fit_vs_ms_boot[lo_idx], fit_vs_ms_boot[hi_idx]),
        "mean_lodo_beta": sum(betas) / len(betas),
    }


def weighted_fe_slope(xs: list[float], ys: list[float], ws: list[float], strata: list) -> float:
    """Weighted OLS slope of y on x with stratum fixed effects (within-stratum demeaning)."""
    w_sum: dict = defaultdict(float)
    wx_sum: dict = defaultdict(float)
    wy_sum: dict = defaultdict(float)
    for x, y, w, s in zip(xs, ys, ws, strata):
        w_sum[s] += w
        wx_sum[s] += w * x
        wy_sum[s] += w * y
    num = den = 0.0
    for x, y, w, s in zip(xs, ys, ws, strata):
        mx = wx_sum[s] / w_sum[s]
        my = wy_sum[s] / w_sum[s]
        dx = x - mx
        num += w * dx * (y - my)
        den += w * dx * dx
    return num / den if den > 1e-12 else float("nan")


def beta_between_groups(groups: list[dict], metric_key: str = "rms_ms") -> dict | None:
    valid = [g for g in groups if g[metric_key] > 0.0]
    by_date: dict[str, list[dict]] = defaultdict(list)
    for g in valid:
        by_date[g["date"]].append(g)
    dates = sorted(by_date)
    if len(dates) < 5:
        return None

    def calc(gs: list[dict]) -> float:
        xs = [math.log(g["mean_gap"]) for g in gs]
        ys = [math.log(g[metric_key]) for g in gs]
        ws = [float(g["n"]) for g in gs]
        st = [g["nc"] for g in gs]
        return weighted_fe_slope(xs, ys, ws, st)

    est = calc(valid)
    rng = random.Random(SEED)
    boots: list[float] = []
    for _ in range(BOOT_DRAWS):
        sample: list[dict] = []
        for _k in range(len(dates)):
            sample.extend(by_date[dates[rng.randrange(len(dates))]])
        b = calc(sample)
        if math.isfinite(b):
            boots.append(b)
    boots.sort()
    lo = boots[int(0.025 * len(boots))]
    hi = boots[int(0.975 * len(boots))]
    return {
        "beta": est,
        "ci": (lo, hi),
        "dates": len(dates),
        "groups": len(valid),
        "calls": sum(g["n"] for g in valid),
        "med_err_ms": statistics.median(g[metric_key] for g in valid),
        "med_rel_pct": 100.0 * statistics.median(g[metric_key] / g["mean_gap"] for g in valid),
    }


def beta_within_uneven_positions(groups: list[dict]) -> dict | None:
    uneven = [g for g in groups if not g["is_even"]]
    by_date: dict[str, list[dict]] = defaultdict(list)
    for g in uneven:
        by_date[g["date"]].append(g)
    dates = sorted(by_date)
    if len(dates) < 5:
        return None

    def calc(gs: list[dict]) -> float:
        xs: list[float] = []
        ys: list[float] = []
        ws: list[float] = []
        st: list[int] = []
        for idx, g in enumerate(gs):
            for mg, prms in zip(g["mean_gaps"], g["pos_rms_ms"]):
                if prms > 0.0:
                    xs.append(math.log(mg))
                    ys.append(math.log(prms))
                    ws.append(float(g["n"]))
                    st.append(idx)
        return weighted_fe_slope(xs, ys, ws, st)

    est = calc(uneven)
    rng = random.Random(SEED)
    boots: list[float] = []
    for _ in range(BOOT_DRAWS):
        sample: list[dict] = []
        for _k in range(len(dates)):
            sample.extend(by_date[dates[rng.randrange(len(dates))]])
        b = calc(sample)
        if math.isfinite(b):
            boots.append(b)
    boots.sort()
    return {
        "beta": est,
        "ci": (boots[int(0.025 * len(boots))], boots[int(0.975 * len(boots))]),
        "dates": len(dates),
        "groups": len(uneven),
        "calls": sum(g["n"] for g in uneven),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("s02_csv", type=Path)
    args = ap.parse_args()

    groups, stats = load_groups(args.s02_csv)
    print(f"S02 rows={stats['total']} eligible_calls={stats['eligible_calls']} "
          f"kept_groups={stats['kept_groups']} kept_calls={stats['kept_calls']} "
          f"dups={stats['duplicate']} bad_date={stats['bad_date']}")

    subsets: list[tuple[str, list[dict]]] = [
        ("ALL_7_CLANS", groups),
        ("REG_ONLY", [g for g in groups if g["clan"] == "REG"]),
        ("REG_EVEN", [g for g in groups if g["clan"] == "REG" and g["is_even"]]),
        ("NON_REG_6_CLANS", [g for g in groups if g["clan"] != "REG"]),
        ("EVEN_ALL", [g for g in groups if g["is_even"]]),
        ("UNEVEN_ALL", [g for g in groups if not g["is_even"]]),
        ("NON_REG_EVEN", [g for g in groups if g["clan"] != "REG" and g["is_even"]]),
        ("NON_REG_UNEVEN", [g for g in groups if g["clan"] != "REG" and not g["is_even"]]),
    ]
    clans = sorted({g["clan"] for g in groups})
    for c in clans:
        subsets.append((f"CLAN:{c}", [g for g in groups if g["clan"] == c]))

    print("\n=== 1. LODO GAUSSIAN NLL (M_ms vs M_pct vs M_fit; delta = NLL_pct - NLL_ms, >0 favors fixed-ms) ===")
    for name, gs in subsets:
        res = eval_nll_subset(gs)
        if res is None:
            print(f"{name:16s} | SKIP (<5 dates; groups={len(gs)}, calls={sum(g['n'] for g in gs)})")
            continue
        print(
            f"{name:16s} | dates={res['dates']:3d} grp={res['groups']:3d} calls={res['calls']:5d} | "
            f"M_ms={res['nll_ms']:.5f} M_pct={res['nll_pct']:.5f} M_fit={res['nll_fit']:.5f} | "
            f"delta={res['delta_pct_minus_ms']:+.5f} [{res['delta_ci'][0]:+.5f}, {res['delta_ci'][1]:+.5f}] | "
            f"lodo_beta={res['mean_lodo_beta']:+.3f}"
        )

    print("\n=== 2. BETWEEN-GROUP BETA_MARKED (RMS & MAD, nclicks FE, call-weighted) ===")
    for name, gs in subsets:
        r_rms = beta_between_groups(gs, "rms_ms")
        r_mad = beta_between_groups(gs, "mad_ms")
        if r_rms is None or r_mad is None:
            print(f"{name:16s} | SKIP (<5 dates)")
            continue
        print(
            f"{name:16s} | dates={r_rms['dates']:3d} grp={r_rms['groups']:3d} calls={r_rms['calls']:5d} | "
            f"RMS beta={r_rms['beta']:+.3f} [{r_rms['ci'][0]:+.3f}, {r_rms['ci'][1]:+.3f}] "
            f"(med={r_rms['med_err_ms']:.2f}ms, {r_rms['med_rel_pct']:.2f}%) | "
            f"MAD beta={r_mad['beta']:+.3f} [{r_mad['ci'][0]:+.3f}, {r_mad['ci'][1]:+.3f}]"
        )

    print("\n=== 3. WITHIN-UNEVEN-GROUP ACROSS-GAP-POSITION BETA_MARKED ===")
    for name, gs in [
        ("UNEVEN_ALL", groups),
        ("UNEVEN_REG", [g for g in groups if g["clan"] == "REG"]),
        ("UNEVEN_NON_REG", [g for g in groups if g["clan"] != "REG"]),
    ]:
        r = beta_within_uneven_positions(gs)
        if r is None:
            print(f"{name:16s} | SKIP")
        else:
            print(
                f"{name:16s} | dates={r['dates']:3d} grp={r['groups']:3d} calls={r['calls']:5d} | "
                f"pos_beta={r['beta']:+.3f} [{r['ci'][0]:+.3f}, {r['ci'][1]:+.3f}]"
            )


if __name__ == "__main__":
    main()
