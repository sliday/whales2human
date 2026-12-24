#!/usr/bin/env python3
"""Score fixed-ms vs fixed-% click-timing tolerance on S782M (Mediterranean).

Standard-library only. Implements the frozen plan in
experiments/weber-mediterranean/plan.md (cross-ocean follow-up to T-1427 and T-1843).
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

S782M_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
BAD_TOKENS = {"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"}
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
MIN_GROUP_CALLS = 5
EVEN_RATIO = 1.3
BOOT_B = 1000
SEED = 20261223
LOG_2PI = math.log(2.0 * math.pi)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def parse_ymd(row: dict[str, str]) -> str | None:
    try:
        y = int(float((row.get("year") or "").strip()))
        m = int(float((row.get("month") or "").strip()))
        d = int(float((row.get("day") or "").strip()))
        return datetime.date(y, m, d).isoformat()
    except (ValueError, TypeError):
        return None


def load_groups(path: Path, clean_only: bool, min_nc: int, max_nc: int = 10) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S782M_SHA:
        raise ValueError("S782M SHA-256 mismatch")
    stats = defaultdict(int)
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    raw_groups: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            stats["total_rows"] += 1
            contam = (r.get("codacontam") or "").strip().lower()
            if clean_only and contam != "clean":
                stats["drop_contam"] += 1
                continue
            iso = parse_ymd(r)
            if iso is None:
                stats["drop_bad_date"] += 1
                continue
            loc = (r.get("loc") or "").strip().upper()
            ctype = (r.get("codatype") or "").strip()
            if loc in BAD_TOKENS or ctype.upper() in BAD_TOKENS:
                stats["drop_bad_label"] += 1
                continue
            nc_f = parse_float(r.get("nclicks"))
            if nc_f is None or int(nc_f) != nc_f:
                stats["drop_bad_nclicks"] += 1
                continue
            nc = int(nc_f)
            if nc < min_nc or nc > max_nc:
                stats["drop_nc_range"] += 1
                continue
            m = nc - 1
            gaps_s: list[float] = []
            ok = True
            for k in range(1, m + 1):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps_s.append(v)
            if not ok:
                stats["drop_bad_gap"] += 1
                continue
            dkey = (iso, loc, nc)
            if any(max(abs(a - b) for a, b in zip(gaps_s, prev)) <= DUP_TOL_S for prev in seen[dkey]):
                stats["drop_dup"] += 1
                continue
            seen[dkey].append(gaps_s)
            gaps_ms = [g * 1000.0 for g in gaps_s]
            raw_groups[(iso, loc, ctype, nc)].append(gaps_ms)
            stats["eligible_calls"] += 1

    groups: list[dict] = []
    for (iso, loc, ctype, nc), calls in sorted(raw_groups.items()):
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

        preds: list[float] = []
        r2s: list[float] = []
        abs_rs: list[float] = []
        pos_sq = [0.0] * m
        for c in calls:
            loo = [(col_sums[k] - c[k]) / (n - 1) for k in range(m)]
            scale = sum(c) / sum(loo)
            for k in range(m):
                p = scale * loo[k]
                res = c[k] - p
                preds.append(p)
                r2 = df_scale * res * res
                r2s.append(r2)
                abs_rs.append(abs(res))
                pos_sq[k] += r2

        rms_ms = math.sqrt(sum(r2s) / len(r2s))
        mad_ms = 1.4826 * statistics.median(abs_rs)
        pos_rms_ms = [math.sqrt(pos_sq[k] / n) for k in range(m)]

        groups.append({
            "date": iso,
            "loc": loc,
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
            "preds": preds,
            "r2s": r2s,
        })
        stats["kept_groups"] += 1
        stats["kept_calls"] += n
    return groups, dict(stats)


def fit_power_law(preds: list[float], r2s: list[float]) -> tuple[float, float]:
    n = len(preds)
    log_u = [math.log(p / 200.0) for p in preds]
    mean_lu = sum(log_u) / n

    def nll_for_beta(beta: float) -> tuple[float, float]:
        two_b = 2.0 * beta
        s = sum(r2 * math.exp(-two_b * lu) for lu, r2 in zip(log_u, r2s))
        a2 = max(s / n, 1e-12)
        return 0.5 * (LOG_2PI + math.log(a2) + two_b * mean_lu + 1.0), math.sqrt(a2)

    best_b = 0.0
    best_v = float("inf")
    for i in range(-10, 41):
        b = i * 0.05
        v, _ = nll_for_beta(b)
        if v < best_v:
            best_v, best_b = v, b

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


def pos_slope_uneven(groups: list[dict]) -> float | None:
    """Mean within-group log-RMS vs log-mean-gap OLS slope on uneven groups (ratio >= 1.3)."""
    slopes: list[float] = []
    for g in groups:
        if g["is_even"]:
            continue
        xs = [math.log(v) for v in g["mean_gaps"]]
        ys = [math.log(max(v, 1e-6)) for v in g["pos_rms_ms"]]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        sxx = sum((x - mx) ** 2 for x in xs)
        if sxx <= 1e-12:
            continue
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        slopes.append(sxy / sxx)
    return sum(slopes) / len(slopes) if slopes else None


def eval_subset(groups: list[dict]) -> dict | None:
    by_date: dict[str, list[dict]] = defaultdict(list)
    for g in groups:
        by_date[g["date"]].append(g)
    dates = sorted(by_date)
    if len(dates) < 5:
        return None

    date_nlls: dict[str, tuple[float, float, float, int]] = {}
    betas: list[float] = []
    tot_ms = tot_pct = tot_fit = 0.0
    tot_gaps = 0

    for d_hold in dates:
        tr_p: list[float] = []
        tr_r2: list[float] = []
        for d, gs in by_date.items():
            if d == d_hold:
                continue
            for g in gs:
                tr_p.extend(g["preds"])
                tr_r2.extend(g["r2s"])
        n_tr = len(tr_p)
        sig_ms2 = max(sum(tr_r2) / n_tr, 1e-12)
        c_pct2 = max(sum(r2 / (p * p) for p, r2 in zip(tr_p, tr_r2)) / n_tr, 1e-12)
        a_fit, b_fit = fit_power_law(tr_p, tr_r2)
        betas.append(b_fit)

        d_ms = d_pct = d_fit = 0.0
        d_gaps = 0
        for g in by_date[d_hold]:
            for p, r2 in zip(g["preds"], g["r2s"]):
                d_ms += 0.5 * (LOG_2PI + math.log(sig_ms2) + r2 / sig_ms2)
                vp = c_pct2 * p * p
                d_pct += 0.5 * (LOG_2PI + math.log(vp) + r2 / vp)
                sf = a_fit * ((p / 200.0) ** b_fit)
                vf = max(sf * sf, 1e-12)
                d_fit += 0.5 * (LOG_2PI + math.log(vf) + r2 / vf)
                d_gaps += 1
        date_nlls[d_hold] = (d_ms, d_pct, d_fit, d_gaps)
        tot_ms += d_ms
        tot_pct += d_pct
        tot_fit += d_fit
        tot_gaps += d_gaps

    nll_ms = tot_ms / tot_gaps
    nll_pct = tot_pct / tot_gaps
    nll_fit = tot_fit / tot_gaps
    delta_nll = nll_pct - nll_ms

    eq_date_deltas = [(date_nlls[d][1] - date_nlls[d][0]) / date_nlls[d][3] for d in dates]
    eq_date_delta = sum(eq_date_deltas) / len(dates)
    dates_fav_ms = sum(1 for x in eq_date_deltas if x > 0)

    rng = random.Random(SEED)
    nd = len(dates)
    boot_d: list[float] = []
    for _ in range(BOOT_B):
        s_ms = s_pct = 0.0
        s_g = 0
        for _i in range(nd):
            dm, dp, _df, dg = date_nlls[dates[rng.randrange(nd)]]
            s_ms += dm
            s_pct += dp
            s_g += dg
        boot_d.append((s_pct - s_ms) / s_g)
    boot_d.sort()

    pb = pos_slope_uneven(groups)
    return {
        "n_dates": nd,
        "n_groups": len(groups),
        "n_calls": sum(g["n"] for g in groups),
        "n_gaps": tot_gaps,
        "nll_ms": round(nll_ms, 5),
        "nll_pct": round(nll_pct, 5),
        "nll_fit": round(nll_fit, 5),
        "delta_nll": round(delta_nll, 5),
        "ci95": [round(boot_d[int(0.025 * BOOT_B)], 5), round(boot_d[int(0.975 * BOOT_B)], 5)],
        "eq_date_delta_nll": round(eq_date_delta, 5),
        "dates_fav_ms": dates_fav_ms,
        "median_beta_fit": round(statistics.median(betas), 4),
        "median_rms_ms": round(statistics.median(g["rms_ms"] for g in groups), 2),
        "median_mad_ms": round(statistics.median(g["mad_ms"] for g in groups), 2),
        "pos_beta_uneven": round(pb, 4) if pb is not None else None,
    }


def decide_verdict(subsets: dict[str, dict | None]) -> str:
    main = subsets["ALL_4_10_CLEAN"]
    bal = subsets["BAL_CLEAN"]
    hel = subsets["HEL_CLEAN"]
    if not main or not bal or not hel:
        return "MIXED_OR_TIE"
    if main["delta_nll"] > 0.02 and main["ci95"][0] > 0.0 and bal["delta_nll"] > 0.0 and hel["delta_nll"] > 0.0:
        return "FIXED_MS"
    if main["delta_nll"] < -0.02 and main["ci95"][1] < 0.0 and bal["delta_nll"] < 0.0 and hel["delta_nll"] < 0.0:
        return "FIXED_PCT"
    return "MIXED_OR_TIE"


def main() -> int:
    ap = argparse.ArgumentParser(description="Score Weber fixed-ms vs fixed-% tolerance on S782M.")
    ap.add_argument("--s782m", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    g_clean, st_clean = load_groups(args.s782m, clean_only=True, min_nc=4)
    g_5_10, st_5_10 = load_groups(args.s782m, clean_only=True, min_nc=5)
    g_all, st_all = load_groups(args.s782m, clean_only=False, min_nc=4)

    subsets = {
        "ALL_4_10_CLEAN": eval_subset(g_clean),
        "NC_5_10_CLEAN": eval_subset(g_5_10),
        "ALL_4_10_WITH_CONTAM": eval_subset(g_all),
        "BAL_CLEAN": eval_subset([g for g in g_clean if g["loc"] == "BAL"]),
        "HEL_CLEAN": eval_subset([g for g in g_clean if g["loc"] == "HEL"]),
        "EVEN_CLEAN": eval_subset([g for g in g_clean if g["is_even"]]),
        "UNEVEN_CLEAN": eval_subset([g for g in g_clean if not g["is_even"]]),
        # Added after scoring (#2124 review); not in the frozen plan and not used by the verdict.
        "NC_4_CLEAN": eval_subset([g for g in g_clean if g["nc"] == 4]),
        "NC_4_CLEAN_NO_2006_08_09": eval_subset(
            [g for g in g_clean if g["nc"] == 4 and g["date"] != "2006-08-09"]
        ),
    }
    verdict = decide_verdict(subsets)
    out = {
        "verdict": verdict,
        "load_stats": {
            "ALL_4_10_CLEAN": st_clean,
            "NC_5_10_CLEAN": st_5_10,
            "ALL_4_10_WITH_CONTAM": st_all,
        },
        "subsets": subsets,
    }
    if args.out is not None:
        args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    print("load_stats ALL_4_10_CLEAN:", st_clean)
    for k, v in subsets.items():
        if v is None:
            print(f"  {k:22s}: < 5 dates")
            continue
        print(
            f"  {k:22s} | dates={v['n_dates']:2d} grps={v['n_groups']:3d} calls={v['n_calls']:4d} | "
            f"delta_nll={v['delta_nll']:+.5f} CI95=[{v['ci95'][0]:+.5f}, {v['ci95'][1]:+.5f}] "
            f"eq_d={v['eq_date_delta_nll']:+.5f} ({v['dates_fav_ms']}/{v['n_dates']}) | "
            f"beta={v['median_beta_fit']:+.4f} rms={v['median_rms_ms']:.2f}ms mad={v['median_mad_ms']:.2f}ms "
            f"pos_beta={v['pos_beta_uneven']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
