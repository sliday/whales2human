"""Test whether opening tempo universally predicts closing slowdown across Pacific clans and Dominica.

Standard library only (Python 3.11+). See experiments/opening-tempo-closing/plan.md.
Usage:
    python3 -I experiments/opening-tempo-closing/score.py "$D/S01/sperm-whale-dialogues.csv" "$D/S02/pacific_coda_data.csv"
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

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"

S01_DEV_DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MIN_GAP = 0.015
DUP_TOL = 0.002
SHUFFLES = 499
SEED = 2026


def verify_sha(path: Path, expected: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise SystemExit(f"SHA-256 mismatch for {path}: got {got}, expected {expected}")


def parse_float(s: str) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def dedup_rows(rows: list[dict], key_fn) -> tuple[list[dict], int]:
    kept: list[dict] = []
    buckets: dict[tuple, list[list[float]]] = defaultdict(list)
    dropped = 0
    for r in rows:
        key = key_fn(r)
        gaps = r["gaps"]
        if any(all(abs(a - b) <= DUP_TOL for a, b in zip(gaps, prev)) for prev in buckets[key]):
            dropped += 1
            continue
        buckets[key].append(gaps)
        kept.append(r)
    return kept, dropped


def load_s01_dev(path: Path) -> tuple[list[dict], dict]:
    verify_sha(path, S01_SHA)
    raw_rows: list[dict] = []
    stats = defaultdict(int)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for lineno, r in enumerate(csv.DictReader(f), start=2):
            stats["total"] += 1
            tag = (r.get("REC") or "")[:6]
            if tag not in S01_DEV_DATES:
                stats["non_dev"] += 1
                continue
            k = int(float(r["nClicks"])) if (r.get("nClicks") or "").strip() else 0
            if k < 6:
                stats["lt6"] += 1
                continue
            gaps = [parse_float(r.get(f"ICI{i}", "")) for i in range(1, k)]
            if any(g is None or g <= MIN_GAP for g in gaps):
                stats["bad_gap"] += 1
                continue
            x_open = math.log(statistics.median(gaps[:3]))
            y = math.log(gaps[-1] / statistics.median(gaps[:-1]))
            raw_rows.append({
                "line": lineno, "date": S01_DEV_DATES[tag], "year": S01_DEV_DATES[tag][:4],
                "k": k, "gaps": gaps, "x_open": x_open, "y": y,
            })
    kept, dropped = dedup_rows(raw_rows, lambda r: (r["date"], r["k"]))
    stats["dedup_dropped"] = dropped
    stats["kept"] = len(kept)
    return kept, dict(stats)


def load_s02(path: Path) -> tuple[dict[str, list[dict]], dict]:
    verify_sha(path, S02_SHA)
    by_clan_raw: dict[str, list[dict]] = defaultdict(list)
    stats = defaultdict(int)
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
            k_f = parse_float(r.get("nclicks", ""))
            if k_f is None or k_f != int(k_f) or int(k_f) < 6:
                stats["lt6"] += 1
                continue
            k = int(k_f)
            gaps = [parse_float(r.get(f"ICI{i}", "")) for i in range(1, k)]
            if any(g is None or g <= MIN_GAP for g in gaps):
                stats["bad_gap"] += 1
                continue
            x_open = math.log(statistics.median(gaps[:3]))
            y = math.log(gaps[-1] / statistics.median(gaps[:-1]))
            by_clan_raw[clan].append({
                "line": lineno, "clan": clan, "date": date, "year": date[:4],
                "k": k, "gaps": gaps, "x_open": x_open, "y": y,
            })
    by_clan: dict[str, list[dict]] = {}
    dropped_total = 0
    kept_total = 0
    for clan, rows in sorted(by_clan_raw.items()):
        kept, dropped = dedup_rows(rows, lambda r: (r["date"], r["k"]))
        by_clan[clan] = kept
        dropped_total += dropped
        kept_total += len(kept)
    stats["dedup_dropped"] = dropped_total
    stats["kept"] = kept_total
    return by_clan, dict(stats)


def solve_ols(x_rows: list[list[float]], y_vals: list[float]) -> list[float]:
    n = len(x_rows)
    p = len(x_rows[0])
    # Normal equations X^T X b = X^T y (with tiny 1e-12 diagonal guard for degenerate folds)
    m = [[0.0] * (p + 1) for _ in range(p)]
    for i in range(n):
        row = x_rows[i]
        yi = y_vals[i]
        for a in range(p):
            va = row[a]
            m[a][p] += va * yi
            for b in range(p):
                m[a][b] += va * row[b]
    for a in range(p):
        m[a][a] += 1e-12
    for col in range(p):
        piv = max(range(col, p), key=lambda r: abs(m[r][col]))
        m[col], m[piv] = m[piv], m[col]
        div = m[col][col]
        for j in range(col, p + 1):
            m[col][j] /= div
        for r in range(p):
            if r != col:
                fac = m[r][col]
                for j in range(col, p + 1):
                    m[r][j] -= fac * m[col][j]
    return [m[i][p] for i in range(p)]


def predict_ols(x_rows: list[list[float]], coef: list[float]) -> list[float]:
    return [sum(c * v for c, v in zip(coef, row)) for row in x_rows]


def equal_date_mae(rows: list[dict], preds: list[float]) -> float:
    by_date: dict[str, list[float]] = defaultdict(list)
    for r, p in zip(rows, preds):
        by_date[r["date"]].append(abs(r["y"] - p))
    return sum(sum(errs) / len(errs) for errs in by_date.values()) / len(by_date)


def eval_clan_loyo(clan: str, rows: list[dict], s01_base: list[float], s01_aug: list[float]) -> dict:
    years = sorted({r["year"] for r in rows})
    dates = sorted({r["date"] for r in rows})
    fold_models: dict[str, tuple[list[float], list[float]]] = {}
    slopes: list[float] = []
    pred_base = [0.0] * len(rows)
    pred_aug = [0.0] * len(rows)

    for yr in years:
        train = [r for r in rows if r["year"] != yr]
        cb = solve_ols([[1.0, float(r["k"])] for r in train], [r["y"] for r in train])
        ca = solve_ols([[1.0, float(r["k"]), r["x_open"]] for r in train], [r["y"] for r in train])
        fold_models[yr] = (cb, ca)
        slopes.append(ca[2])
        for i, r in enumerate(rows):
            if r["year"] == yr:
                pred_base[i] = cb[0] + cb[1] * float(r["k"])
                pred_aug[i] = ca[0] + ca[1] * float(r["k"]) + ca[2] * r["x_open"]

    mae_b = equal_date_mae(rows, pred_base)
    mae_a = equal_date_mae(rows, pred_aug)
    gain = mae_b - mae_a

    # Single-year omission sensitivity on equal-date gain
    by_date_errs: dict[str, tuple[str, float, float]] = {}
    d_groups: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        d_groups[r["date"]].append(i)
    for d, idxs in d_groups.items():
        eb = sum(abs(rows[i]["y"] - pred_base[i]) for i in idxs) / len(idxs)
        ea = sum(abs(rows[i]["y"] - pred_aug[i]) for i in idxs) / len(idxs)
        by_date_errs[d] = (rows[idxs[0]]["year"], eb, ea)

    loyo_omit = []
    for omit_yr in years:
        kept_dates = [v for v in by_date_errs.values() if v[0] != omit_yr]
        gb = sum(v[1] for v in kept_dates) / len(kept_dates)
        ga = sum(v[2] for v in kept_dates) / len(kept_dates)
        loyo_omit.append((omit_yr, gb - ga))

    # Within-(date, k) shuffle null
    blocks: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        blocks[(r["date"], r["k"])].append(i)
    movable = [idxs for idxs in blocks.values() if len(idxs) >= 2]
    rng = random.Random(SEED)
    null_gains = []
    for _ in range(SHUFFLES):
        shuf_x = [r["x_open"] for r in rows]
        for idxs in movable:
            vals = [rows[i]["x_open"] for i in idxs]
            rng.shuffle(vals)
            for orig_i, val in zip(idxs, vals):
                shuf_x[orig_i] = val
        p_s = [
            fold_models[r["year"]][1][0]
            + fold_models[r["year"]][1][1] * float(r["k"])
            + fold_models[r["year"]][1][2] * shuf_x[i]
            for i, r in enumerate(rows)
        ]
        null_gains.append(mae_b - equal_date_mae(rows, p_s))
    null_gains.sort()
    p95 = null_gains[int(math.ceil(0.95 * len(null_gains))) - 1]
    ge = sum(1 for g in null_gains if g >= gain)

    # Cross-ocean transfer from S01 DEV
    tr_b = predict_ols([[1.0, float(r["k"])] for r in rows], s01_base)
    tr_a = predict_ols([[1.0, float(r["k"]), r["x_open"]] for r in rows], s01_aug)
    tr_gain = equal_date_mae(rows, tr_b) - equal_date_mae(rows, tr_a)

    # Mean closing slowdown ratio for descriptive context
    mean_y = sum(r["y"] for r in rows) / len(rows)

    return {
        "clan": clan,
        "n": len(rows),
        "n_dates": len(dates),
        "n_years": len(years),
        "mean_y": mean_y,
        "mean_slope": sum(slopes) / len(slopes),
        "min_slope": min(slopes),
        "max_slope": max(slopes),
        "mae_b": mae_b,
        "mae_a": mae_a,
        "gain": gain,
        "min_omit_gain": min(g for _, g in loyo_omit),
        "p95": p95,
        "upper_tail": (ge + 1) / (SHUFFLES + 1),
        "s01_transfer_gain": tr_gain,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("s01_csv", type=Path)
    parser.add_argument("s02_csv", type=Path)
    args = parser.parse_args()

    s01_rows, s01_stats = load_s01_dev(args.s01_csv)
    by_clan, s02_stats = load_s02(args.s02_csv)

    s01_base = solve_ols([[1.0, float(r["k"])] for r in s01_rows], [r["y"] for r in s01_rows])
    s01_aug = solve_ols([[1.0, float(r["k"]), r["x_open"]] for r in s01_rows], [r["y"] for r in s01_rows])

    print(f"S01 DEV (nClicks>=6, dedup): kept={s01_stats['kept']} (dropped={s01_stats['dedup_dropped']})")
    print(f"  S01 DEV slope on log(opening_ICI): {s01_aug[2]:+.6f} (nClicks slope={s01_aug[1]:+.6f})")
    print(f"S02 (nClicks>=6, named clan, valid date, dedup): kept={s02_stats['kept']} (dropped={s02_stats['dedup_dropped']})")

    print("\n=== Per-clan LOYO results (S02) ===")
    print(
        f"{'Clan':<6} {'n':>5} {'Dates':>5} {'Yrs':>3} {'MeanY':>7} {'Slope':>8} "
        f"{'BaseMAE':>8} {'AugMAE':>8} {'Gain':>8} {'MinOmit':>8} {'ShufP95':>8} {'S01->Cl':>8} {'Pass'}"
    )
    all_pass = True
    supported_count = 0
    for clan, rows in sorted(by_clan.items()):
        dates = {r["date"] for r in rows}
        years = {r["year"] for r in rows}
        if len(rows) < 50 or len(dates) < 5 or len(years) < 2:
            print(f"{clan:<6} {len(rows):>5} {len(dates):>5} {len(years):>3}  (below support floor)")
            continue
        supported_count += 1
        res = eval_clan_loyo(clan, rows, s01_base, s01_aug)
        ok = (
            res["mean_slope"] < 0
            and res["gain"] >= 0.01
            and res["min_omit_gain"] > 0
            and res["gain"] > res["p95"]
        )
        if not ok:
            all_pass = False
        print(
            f"{clan:<6} {res['n']:>5} {res['n_dates']:>5} {res['n_years']:>3} "
            f"{res['mean_y']:>+7.3f} {res['mean_slope']:>+8.4f} "
            f"{res['mae_b']:>8.5f} {res['mae_a']:>8.5f} {res['gain']:>+8.5f} "
            f"{res['min_omit_gain']:>+8.5f} {res['p95']:>+8.5f} {res['s01_transfer_gain']:>+8.5f} "
            f"{'PASS' if ok else 'FAIL'}"
        )

    verdict = "PASS (universal negative speed-slowdown)" if (supported_count > 0 and all_pass) else "RETIRE (not universal across Pacific clans)"
    print(f"\nSupported clans: {supported_count} | VERDICT: {verdict}")


if __name__ == "__main__":
    main()
