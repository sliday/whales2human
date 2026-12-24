#!/usr/bin/env python3
"""Primary scorer for T-2466: Spectral peak frequency and stability vs. coda tempo in S03 (2023 Galapagos)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

EXPECTED_SHA256 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
SEED = 20261224
N_PERM = 10000
N_BOOT = 10000
MIN_ICI = 0.005


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_input(data_dir: Path) -> Path:
    p = data_dir / "s03_galapagos_2023.csv"
    if not p.exists():
        alt = data_dir / "codasp.galapagos.20260423.csv"
        if alt.exists():
            p = alt
    if not p.exists():
        raise FileNotFoundError(f"Missing S03 CSV in {data_dir}")
    got = sha256_file(p)
    if got != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch for S03: got {got}, expected {EXPECTED_SHA256}")
    return p


def load_s03(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, low_memory=False)
    ici_cols = sorted(
        [c for c in df.columns if c.startswith("ICI") and c[3:].isdigit()],
        key=lambda c: int(c[3:]),
    )
    ici_mat = df[ici_cols].apply(pd.to_numeric, errors="coerce").to_numpy(dtype=float)
    dates = df["date"].fillna("").astype(str).str.strip().str.replace(r"\.0$", "", regex=True).to_numpy()
    vowels = df["autovbycoda"].fillna("").astype(str).str.strip().to_numpy()
    pk1 = pd.to_numeric(df["mean_pk1"], errors="coerce").to_numpy(dtype=float)
    pk2 = pd.to_numeric(df["mean_pk2"], errors="coerce").to_numpy(dtype=float)
    mism = pd.to_numeric(df["mismatchpct"], errors="coerce").to_numpy(dtype=float)

    rows = []
    for i in range(len(df)):
        dt = dates[i]
        if not dt or not np.isfinite(pk1[i]) or not np.isfinite(mism[i]):
            continue
        row_icis = ici_mat[i]
        m = int(np.sum(np.isfinite(row_icis)))
        nci = m + 1
        if nci < 3 or nci > 40:
            continue
        vals = row_icis[:m]
        if not np.all(np.isfinite(vals)) or np.any(vals <= MIN_ICI):
            continue
        tempo = round(float(np.mean(np.log(vals))), 12)
        rows.append(
            (
                dt,
                nci,
                vowels[i],
                tempo,
                round(float(pk1[i]), 12),
                round(float(pk2[i]), 12) if np.isfinite(pk2[i]) else float("nan"),
                round(float(mism[i]), 12),
            )
        )
    return pd.DataFrame(rows, columns=["date", "nclicks", "vowel", "tempo", "pk1", "pk2", "mism"])


def sign_flip_p(vals: np.ndarray, seed: int = SEED, n_perm: int = N_PERM) -> float:
    n = len(vals)
    if n == 0:
        return float("nan")
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, n))
    means = np.abs(signs @ vals / n)
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_perm + 1))


def boot_ci(vals: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT) -> tuple[float, float]:
    n = len(vals)
    if n == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (float(lo), float(hi))


def eval_corr(df: pd.DataFrame, group_cols: list[str], x_col: str, y_col: str, min_n: int) -> dict:
    sub = df.dropna(subset=[x_col, y_col])
    cell_rows = []
    for keys, g in sub.groupby(["date"] + group_cols, sort=True):
        if len(g) < min_n:
            continue
        dt = keys[0] if isinstance(keys, tuple) else keys
        x = g[x_col].to_numpy(dtype=float)
        y = g[y_col].to_numpy(dtype=float)
        if np.std(x) == 0.0 or np.std(y) == 0.0:
            continue
        rho = float(stats.spearmanr(x, y).statistic)
        cell_rows.append((dt, len(g), rho))

    if not cell_rows:
        return {"n_cells": 0, "n_dates": 0, "n_codas": 0, "mean_rho": None, "ci_lo": None, "ci_hi": None, "p_signflip": None}
    cdf = pd.DataFrame(cell_rows, columns=["date", "n_codas", "rho"])
    by_date = cdf.groupby("date", sort=True)["rho"].mean().to_numpy(dtype=float)
    lo, hi = boot_ci(by_date)
    return {
        "n_cells": int(len(cdf)),
        "n_dates": int(len(by_date)),
        "n_codas": int(cdf["n_codas"].sum()),
        "mean_rho": float(np.mean(by_date)),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_signflip": sign_flip_p(by_date),
        "n_pos_dates": int(np.sum(by_date > 0)),
        "n_neg_dates": int(np.sum(by_date < 0)),
    }


def run_self_test() -> None:
    rng = np.random.default_rng(99)
    rows_ind, rows_cpl = [], []
    for d in range(20):
        for _ in range(20):
            t = rng.normal(-1.5, 0.3)
            rows_ind.append((f"d{d}", 5, "a", round(t, 12), round(rng.normal(4000, 300), 12), 0.0, 0.0))
            rows_cpl.append((f"d{d}", 5, "a", round(t, 12), round(4000 + 800 * t + rng.normal(0, 150), 12), 0.0, 0.0))
    cols = ["date", "nclicks", "vowel", "tempo", "pk1", "pk2", "mism"]
    r0 = eval_corr(pd.DataFrame(rows_ind, columns=cols), ["nclicks"], "tempo", "pk1", 8)["mean_rho"]
    r1 = eval_corr(pd.DataFrame(rows_cpl, columns=cols), ["nclicks"], "tempo", "pk1", 8)["mean_rho"]
    assert abs(r0) < 0.12 and r1 > 0.70, f"Self-test failed: r0={r0}, r1={r1}"
    print(f"SELF-TEST PASS: independent rho={r0:+.4f}, coupled rho={r1:+.4f}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir required")

    p = verify_input(args.data_dir)
    df = load_s03(p)

    results = {
        "n_eligible_codas": int(len(df)),
        "primary_pk1_vs_tempo_ge8": eval_corr(df, ["nclicks"], "tempo", "pk1", 8),
        "primary_mism_vs_tempo_ge8": eval_corr(df, ["nclicks"], "tempo", "mism", 8),
        "sens_pk1_vs_tempo_ge5": eval_corr(df, ["nclicks"], "tempo", "pk1", 5),
        "sens_mism_vs_tempo_ge5": eval_corr(df, ["nclicks"], "tempo", "mism", 5),
        "guard_pk2_vs_tempo_ge5": eval_corr(df, ["nclicks"], "tempo", "pk2", 5),
        "guard_pk1_within_vowel_a_ge5": eval_corr(df[df["vowel"] == "a"], ["nclicks"], "tempo", "pk1", 5),
        "guard_pk1_within_vowel_i_ge5": eval_corr(df[df["vowel"] == "i"], ["nclicks"], "tempo", "pk1", 5),
        "guard_pk1_vs_nclicks_by_date_ge10": eval_corr(df, [], "nclicks", "pk1", 10),
    }
    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
