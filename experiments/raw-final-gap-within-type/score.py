"""Test raw final-gap scaling exponents within published Pacific coda types (S02).

Standard library only (Python 3.11+). See experiments/raw-final-gap-within-type/plan.md.
Usage:
    python3 -I experiments/raw-final-gap-within-type/score.py "$D/S02/pacific_coda_data.csv" [--details]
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
MIN_GAP = 0.015
DUP_TOL = 0.002
SHUFFLES = 499
SEED = 2026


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


def load_s02_panels(path: Path) -> tuple[dict[tuple[str, str], list[dict]], dict]:
    verify_sha(path)
    stats = defaultdict(int)
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    by_panel: dict[tuple[str, str], list[dict]] = defaultdict(list)

    with path.open(newline="", encoding="utf-8-sig") as f:
        for lineno, r in enumerate(csv.DictReader(f), start=2):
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
            kf = parse_float(r.get("nclicks", ""))
            if kf is None or kf != int(kf) or int(kf) < 5:
                stats["lt5"] += 1
                continue
            k = int(kf)
            gaps = [parse_float(r.get(f"ICI{i}", "")) for i in range(1, k)]
            if any(g is None or g <= MIN_GAP for g in gaps):
                stats["bad_gap"] += 1
                continue
            if any(all(abs(a - b) <= DUP_TOL for a, b in zip(gaps, prev)) for prev in seen[(clan, date, k)]):
                stats["dedup_dropped"] += 1
                continue
            seen[(clan, date, k)].append(gaps)
            stats["kept"] += 1
            by_panel[(clan, ctype)].append({
                "line": lineno,
                "clan": clan,
                "ctype": ctype,
                "date": date,
                "year": date[:4],
                "k": k,
                "x": math.log(statistics.median(gaps[:3])),
                "y": math.log(gaps[-1]),
            })

    supported = {}
    for key, rows in sorted(by_panel.items()):
        dates = {r["date"] for r in rows}
        years = {r["year"] for r in rows}
        if len(rows) >= 50 and len(dates) >= 5 and len(years) >= 2:
            supported[key] = rows
    stats["all_panels"] = len(by_panel)
    stats["supported_panels"] = len(supported)
    stats["supported_codas"] = sum(len(v) for v in supported.values())
    return supported, dict(stats)


def eq_date_mae(rows: list[dict], preds: list[float]) -> float:
    by_d: dict[str, list[float]] = defaultdict(list)
    for r, p in zip(rows, preds):
        by_d[r["date"]].append(abs(r["y"] - p))
    return sum(sum(v) / len(v) for v in by_d.values()) / len(by_d)


def eval_panel_loyo(rows: list[dict]) -> dict:
    years = sorted({r["year"] for r in rows})
    n = len(rows)
    p0 = [0.0] * n
    p05 = [0.0] * n
    p1 = [0.0] * n
    pfit = [0.0] * n
    fold_fit: dict[str, tuple[float, float, float]] = {}
    slopes = []

    for yr in years:
        tr = [r for r in rows if r["year"] != yr]
        mx = sum(r["x"] for r in tr) / len(tr)
        my = sum(r["y"] for r in tr) / len(tr)
        sxx = sum((r["x"] - mx) ** 2 for r in tr)
        sxy = sum((r["x"] - mx) * (r["y"] - my) for r in tr)
        beta = sxy / (sxx + 1e-12)
        fold_fit[yr] = (mx, my, beta)
        slopes.append(beta)
        for i, r in enumerate(rows):
            if r["year"] == yr:
                dx = r["x"] - mx
                p0[i] = my
                p05[i] = my + 0.5 * dx
                p1[i] = my + 1.0 * dx
                pfit[i] = my + beta * dx

    m0 = eq_date_mae(rows, p0)
    m05 = eq_date_mae(rows, p05)
    m1 = eq_date_mae(rows, p1)
    mfit = eq_date_mae(rows, pfit)
    return {
        "n": n,
        "n_dates": len({r["date"] for r in rows}),
        "n_years": len(years),
        "mean_slope": sum(slopes) / len(slopes),
        "m0": m0,
        "m05": m05,
        "m1": m1,
        "mfit": mfit,
        "fold_fit": fold_fit,
        "rows": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("s02_csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()

    panels, stats = load_s02_panels(args.s02_csv)
    print(
        f"S02 eligible (nclicks>=5, named clan/type, valid date, gap>15ms, dedup): "
        f"kept={stats['kept']} (dedup_dropped={stats['dedup_dropped']})"
    )
    print(
        f"Supported (clan, coda_type) panels (>=50 codas, >=5 dates, >=2 yrs): "
        f"{stats['supported_panels']} panels ({stats['supported_codas']} codas) out of {stats['all_panels']} total"
    )

    results = {key: eval_panel_loyo(rows) for key, rows in panels.items()}
    keys = sorted(results.keys())
    k_pan = len(keys)

    eq_m0 = sum(results[k]["m0"] for k in keys) / k_pan
    eq_m05 = sum(results[k]["m05"] for k in keys) / k_pan
    eq_m1 = sum(results[k]["m1"] for k in keys) / k_pan
    eq_mfit = sum(results[k]["mfit"] for k in keys) / k_pan
    mean_slope = sum(results[k]["mean_slope"] for k in keys) / k_pan
    med_slope = statistics.median(results[k]["mean_slope"] for k in keys)

    m1_beats_m0 = sum(1 for k in keys if results[k]["m1"] < results[k]["m0"])
    m1_beats_m05 = sum(1 for k in keys if results[k]["m1"] < results[k]["m05"])
    m05_beats_m0 = sum(1 for k in keys if results[k]["m05"] < results[k]["m0"])
    m05_beats_m1 = sum(1 for k in keys if results[k]["m05"] < results[k]["m1"])
    mfit_beats_m0 = sum(1 for k in keys if results[k]["mfit"] < results[k]["m0"])

    print("\n=== Equal-panel LOYO MAE across all supported (clan, coda_type) panels ===")
    print(f"  M0   (fixed beta=0.0):      {eq_m0:.6f}")
    print(f"  M0.5 (sqrt  beta=0.5):      {eq_m05:.6f}  (gain vs M0: {eq_m0 - eq_m05:+.6f}; wins {m05_beats_m0}/{k_pan})")
    print(f"  M1   (prop  beta=1.0):      {eq_m1:.6f}  (gain vs M0: {eq_m0 - eq_m1:+.6f}, vs M0.5: {eq_m05 - eq_m1:+.6f}; beats M0.5 on {m1_beats_m05}/{k_pan})")
    print(f"  Mfit (LOYO OLS beta_hat):   {eq_mfit:.6f}  (gain vs M0: {eq_m0 - eq_mfit:+.6f}; wins {mfit_beats_m0}/{k_pan})")
    print(f"  Within-type LOYO slopes:    mean={mean_slope:+.4f}, median={med_slope:+.4f}")

    # Per-clan summary
    by_clan: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for k in keys:
        by_clan[k[0]].append(k)
    print("\n=== Per-clan summary (equal-panel averages) ===")
    print(f"{'Clan':<6} {'Pan':>3} {'Codas':>5} {'Slope':>7} {'M0':>8} {'M0.5':>8} {'M1':>8} {'Mfit':>8} {'M0.5-M1':>8}")
    for clan, ckeys in sorted(by_clan.items()):
        c_n = sum(results[k]["n"] for k in ckeys)
        c_sl = sum(results[k]["mean_slope"] for k in ckeys) / len(ckeys)
        c_m0 = sum(results[k]["m0"] for k in ckeys) / len(ckeys)
        c_m05 = sum(results[k]["m05"] for k in ckeys) / len(ckeys)
        c_m1 = sum(results[k]["m1"] for k in ckeys) / len(ckeys)
        c_mf = sum(results[k]["mfit"] for k in ckeys) / len(ckeys)
        print(f"{clan:<6} {len(ckeys):>3} {c_n:>5} {c_sl:>+7.3f} {c_m0:>8.5f} {c_m05:>8.5f} {c_m1:>8.5f} {c_mf:>8.5f} {c_m05 - c_m1:>+8.5f}")

    # Leave-one-clan-out sensitivity
    print("\nLeave-one-clan-out (M0.5 - M1, positive favors M1):")
    loco_m1_vs_m05 = []
    loco_m1_vs_m0 = []
    for drop_clan in sorted(by_clan):
        kept = [k for k in keys if k[0] != drop_clan]
        d_m0 = sum(results[k]["m0"] for k in kept) / len(kept)
        d_m05 = sum(results[k]["m05"] for k in kept) / len(kept)
        d_m1 = sum(results[k]["m1"] for k in kept) / len(kept)
        loco_m1_vs_m05.append(d_m05 - d_m1)
        loco_m1_vs_m0.append(d_m0 - d_m1)
        print(f"  omit {drop_clan:<4}: M0-M1={d_m0 - d_m1:+.6f}, M0.5-M1={d_m05 - d_m1:+.6f}")

    # 499 within-(clan, coda_type, date) shuffles of x for Mfit vs M0
    rng = random.Random(SEED)
    # Precompute date index groups per panel
    panel_date_blocks = {}
    for k in keys:
        by_d: dict[str, list[int]] = defaultdict(list)
        for i, r in enumerate(results[k]["rows"]):
            by_d[r["date"]].append(i)
        panel_date_blocks[k] = [idxs for idxs in by_d.values() if len(idxs) >= 2]

    obs_mfit_gain = eq_m0 - eq_mfit
    null_gains = []
    for _ in range(SHUFFLES):
        tot_mfit = 0.0
        for k in keys:
            rows = results[k]["rows"]
            fold_fit = results[k]["fold_fit"]
            shuf_x = [r["x"] for r in rows]
            for idxs in panel_date_blocks[k]:
                vals = [rows[i]["x"] for i in idxs]
                rng.shuffle(vals)
                for orig, val in zip(idxs, vals):
                    shuf_x[orig] = val
            preds = [
                fold_fit[r["year"]][1] + fold_fit[r["year"]][2] * (shuf_x[i] - fold_fit[r["year"]][0])
                for i, r in enumerate(rows)
            ]
            tot_mfit += eq_date_mae(rows, preds)
        null_gains.append(eq_m0 - (tot_mfit / k_pan))

    null_gains.sort()
    p95 = null_gains[int(math.ceil(0.95 * len(null_gains))) - 1]
    ge = sum(1 for g in null_gains if g >= obs_mfit_gain)
    tail = (ge + 1) / (SHUFFLES + 1)
    print(f"\n499 within-(clan, type, date) shuffles for Mfit vs M0 (seed {SEED}):")
    print(f"  obs_gain={obs_mfit_gain:+.6f}, null_median={statistics.median(null_gains):+.6f}, p95={p95:+.6f}, upper_tail={tail:.4f}")

    # Frozen gates for proportional scaling M1
    g1 = (eq_m0 - eq_m1 >= 0.01) and (eq_m05 - eq_m1 >= 0.01)
    g2 = (m1_beats_m05 / k_pan) >= 0.75
    g3 = all(v > 0 for v in loco_m1_vs_m0) and all(v > 0 for v in loco_m1_vs_m05)
    g4 = obs_mfit_gain > p95
    print("\n=== Frozen gates for proportional scaling (M1, beta=1.0) ===")
    print(f"  1. M1 beats M0 & M0.5 by >=0.01: {eq_m0 - eq_m1:+.6f} / {eq_m05 - eq_m1:+.6f} -> {'PASS' if g1 else 'FAIL'}")
    print(f"  2. M1 beats M0.5 on >=75% panels: {m1_beats_m05}/{k_pan} ({100*m1_beats_m05/k_pan:.1f}%) -> {'PASS' if g2 else 'FAIL'}")
    print(f"  3. M1 beats M0 & M0.5 on all LOCO: {g3} -> {'PASS' if g3 else 'FAIL'}")
    print(f"  4. Mfit vs M0 > shuffle p95: {obs_mfit_gain:+.6f} > {p95:+.6f} -> {'PASS' if g4 else 'FAIL'}")
    verdict = "PASS (proportional scaling M1)" if (g1 and g2 and g3 and g4) else "RETIRE M1 (proportional scaling fails frozen gates)"
    print(f"\nVERDICT: {verdict}")

    if args.details:
        print("\n=== Panel breakdown ===")
        print(f"{'Clan':<5} {'Type':<8} {'n':>4} {'D':>3} {'Y':>2} {'Slope':>7} {'M0':>7} {'M0.5':>7} {'M1':>7} {'Mfit':>7}")
        for k in keys:
            r = results[k]
            print(f"{k[0]:<5} {k[1]:<8} {r['n']:>4} {r['n_dates']:>3} {r['n_years']:>2} {r['mean_slope']:>+7.3f} {r['m0']:>7.4f} {r['m05']:>7.4f} {r['m1']:>7.4f} {r['mfit']:>7.4f}")


if __name__ == "__main__":
    main()
