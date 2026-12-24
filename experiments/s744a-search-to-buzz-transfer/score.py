#!/usr/bin/env python3
"""Primary scorer for T-2473: Cross-ocean transfer of T-2472 intra-train search-click acceleration to Azores 2017 (S744A)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

EXPECTED_SHA256 = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
SEED = 20261224
N_PERM = 10000
N_BOOT = 10000
LAMBDA = 1.0

KIN_COLS = ["depth_last", "vspeed_mean", "pitch_mean", "ln_dur"]
ENV_COLS = ["bottom_dist_mean", "echo_frac"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_input(data_dir: Path) -> Path:
    p = data_dir / "sw17_196a_data.mat"
    if not p.exists():
        raise FileNotFoundError(f"Missing S744A MAT file: {p}")
    got = sha256_file(p)
    if got != EXPECTED_SHA256:
        raise ValueError(f"SHA-256 mismatch for S744A: {got}")
    return p


def load_trains(path: Path) -> pd.DataFrame:
    w = loadmat(path, squeeze_me=True, struct_as_record=False)["whale"]
    rows = []
    for k in range(len(w)):
        dive_no = int(w[k].dive_no)
        rt = w[k].CLreg
        rz = w[k].CLreg_depth
        if not hasattr(rt, "__len__") or not hasattr(rz, "__len__") or len(rt) < 10:
            continue
        td = np.asarray(rt, dtype=float)
        zd = np.asarray(rz, dtype=float)
        tc = np.atleast_1d(np.asarray(w[k].CLclean, dtype=float))
        pc = np.atleast_1d(np.asarray(w[k].pitch_per_click, dtype=float))
        bc = np.atleast_1d(np.asarray(w[k].bottom_dist, dtype=float))
        ec = np.atleast_1d(np.asarray(w[k].echo_per_click, dtype=float))
        bs = np.atleast_1d(np.asarray(w[k].buzz_start, dtype=float))
        bs = bs[np.isfinite(bs)]

        # Match each CLreg timestamp to nearest CLclean index
        idx = np.searchsorted(tc, td)
        idx = np.clip(idx, 0, len(tc) - 1)
        prev_idx = np.clip(idx - 1, 0, len(tc) - 1)
        use_prev = np.abs(tc[prev_idx] - td) < np.abs(tc[idx] - td)
        m_idx = np.where(use_prev, prev_idx, idx)
        dt_err = np.abs(tc[m_idx] - td)

        p_reg = np.where(dt_err <= 0.01, pc[m_idx], np.nan) if len(pc) == len(tc) else np.full(len(td), np.nan)
        b_reg = np.where(dt_err <= 0.01, bc[m_idx], np.nan) if len(bc) == len(tc) else np.full(len(td), np.nan)
        e_reg = np.where(dt_err <= 0.01, ec[m_idx], np.nan) if len(ec) == len(tc) else np.full(len(td), np.nan)

        start = 0
        for i in range(len(td) - 1):
            t0, t1 = float(td[i]), float(td[i + 1])
            has_buzz = bool(np.any((bs >= t0) & (bs <= t1)))
            if has_buzz or (t1 - t0 > 2.50):
                end = i + 1
                if end - start >= 5:
                    seg_t = td[start:end]
                    seg_z = zd[start:end]
                    seg_p = p_reg[start:end]
                    seg_b = b_reg[start:end]
                    seg_e = e_reg[start:end]
                    icis = np.diff(seg_t)
                    ici_first = float(icis[0])
                    ici_med = float(np.median(icis))
                    dur = float(seg_t[-1] - seg_t[0])
                    if (
                        dur > 0.0
                        and 0.20 <= ici_first <= 2.50
                        and 0.20 <= ici_med <= 2.50
                        and np.any(np.isfinite(seg_p))
                    ):
                        pitch_mean = float(np.nanmean(seg_p))
                        b_mean = float(np.nanmean(seg_b)) if np.any(np.isfinite(seg_b)) else float("nan")
                        e_frac = float(np.mean(np.isfinite(seg_e) & (seg_e > 0.0)))
                        rows.append(
                            {
                                "dive": dive_no,
                                "n_clicks": int(end - start),
                                "depth_last": float(seg_z[-1]),
                                "vspeed_mean": float((seg_z[-1] - seg_z[0]) / dur),
                                "pitch_mean": pitch_mean,
                                "ln_dur": float(np.log(dur)),
                                "ln_ici_med": float(np.log(ici_med)),
                                "ln_accel": float(np.log(ici_first) - np.log(ici_med)),
                                "bottom_dist_mean": b_mean,
                                "echo_frac": e_frac,
                                "y": 1.0 if has_buzz else 0.0,
                            }
                        )
                start = i + 1

    return pd.DataFrame(rows)


def sigmoid(z: np.ndarray) -> np.ndarray:
    return np.where(z >= 0, 1.0 / (1.0 + np.exp(-z)), np.exp(z) / (1.0 + np.exp(z)))


def fit_ridge_nr(X: np.ndarray, y: np.ndarray, lam: float = LAMBDA) -> np.ndarray:
    n, p = X.shape
    Xb = np.column_stack([np.ones(n), X])
    w = np.zeros(p + 1, dtype=float)
    reg = np.diag([0.0] + [lam] * p)
    for _ in range(50):
        pr = sigmoid(Xb @ w)
        grad = Xb.T @ (pr - y) + reg @ w
        W = np.clip(pr * (1.0 - pr), 1e-12, 0.25)
        H = (Xb.T * W) @ Xb + reg
        step = np.linalg.solve(H, grad)
        w -= step
        if float(np.max(np.abs(step))) < 1e-11:
            break
    return w


def log_loss(y: np.ndarray, p: np.ndarray) -> float:
    p = np.clip(p, 1e-15, 1.0 - 1e-15)
    return float(-np.mean(y * np.log(p) + (1.0 - y) * np.log(1.0 - p)))


def auroc(y: np.ndarray, score: np.ndarray) -> float:
    pos = score[y == 1.0]
    neg = score[y == 0.0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    diff = pos[:, None] - neg[None, :]
    return float((np.sum(diff > 0) + 0.5 * np.sum(diff == 0)) / (len(pos) * len(neg)))


def sign_flip_p(vals: np.ndarray, seed: int = SEED, n_perm: int = N_PERM) -> float:
    n = len(vals)
    obs = abs(float(np.mean(vals)))
    rng = np.random.default_rng(seed)
    signs = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, n))
    means = np.abs(signs @ vals / n)
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_perm + 1))


def boot_ci(vals: np.ndarray, seed: int = SEED, n_boot: int = N_BOOT) -> tuple[float, float]:
    n = len(vals)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, n, size=(n_boot, n))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return (float(lo), float(hi))


def eval_lodo_dives(df: pd.DataFrame, base_cols: list[str], full_cols: list[str]) -> dict:
    sub = df.dropna(subset=full_cols).copy()
    valid_dives = sorted(
        d for d, g in sub.groupby("dive") if (g["y"] == 1.0).any() and (g["y"] == 0.0).any()
    )
    sub = sub[sub["dive"].isin(valid_dives)].copy()

    dlls, daucs, ll0s, ll1s, auc0s, auc1s, betas = [], [], [], [], [], [], []
    all_y, all_p0, all_p1 = [], [], []
    for dv in valid_dives:
        tr = sub[sub["dive"] != dv]
        te = sub[sub["dive"] == dv]
        y_tr = tr["y"].to_numpy(dtype=float)
        y_te = te["y"].to_numpy(dtype=float)

        def run(cols):
            Xtr = tr[cols].to_numpy(dtype=float)
            Xte = te[cols].to_numpy(dtype=float)
            mu = np.mean(Xtr, axis=0)
            sd = np.std(Xtr, axis=0)
            sd = np.where(sd == 0.0, 1.0, sd)
            w = fit_ridge_nr((Xtr - mu) / sd, y_tr, LAMBDA)
            p = sigmoid(np.column_stack([np.ones(len(Xte)), (Xte - mu) / sd]) @ w)
            return p, w

        p0, _ = run(base_cols)
        p1, w1 = run(full_cols)
        ll0 = log_loss(y_te, p0)
        ll1 = log_loss(y_te, p1)
        a0 = auroc(y_te, p0)
        a1 = auroc(y_te, p1)
        ll0s.append(ll0)
        ll1s.append(ll1)
        dlls.append(ll0 - ll1)
        auc0s.append(a0)
        auc1s.append(a1)
        daucs.append(a1 - a0)
        betas.append(float(w1[-1]))
        all_y.append(y_te)
        all_p0.append(p0)
        all_p1.append(p1)

    arr = np.array(dlls, dtype=float)
    lo, hi = boot_ci(arr)
    y_cat = np.concatenate(all_y)
    return {
        "n_dives": int(len(valid_dives)),
        "n_trains": int(len(sub)),
        "n_buzz": int(sub["y"].sum()),
        "equal_dive_ll_base": float(np.mean(ll0s)),
        "equal_dive_ll_full": float(np.mean(ll1s)),
        "equal_dive_dll": float(np.mean(arr)),
        "ci_lo": lo,
        "ci_hi": hi,
        "p_signflip": sign_flip_p(arr),
        "n_pos_dives": int(np.sum(arr > 0)),
        "n_neg_dives": int(np.sum(arr < 0)),
        "pooled_dll": log_loss(y_cat, np.concatenate(all_p0)) - log_loss(y_cat, np.concatenate(all_p1)),
        "equal_dive_auc_base": float(np.mean(auc0s)),
        "equal_dive_auc_full": float(np.mean(auc1s)),
        "equal_dive_dauc": float(np.mean(daucs)),
        "min_beta_added": float(np.min(betas)),
        "mean_beta_added": float(np.mean(betas)),
    }


def run_self_test() -> None:
    rng = np.random.default_rng(19)
    rows = []
    for dv in range(20):
        for _ in range(30):
            k1 = rng.normal()
            acc = rng.normal()
            y = float(rng.uniform() < sigmoid(-1.0 + 0.5 * k1 + 1.1 * acc))
            rows.append({"dive": dv, "k1": k1, "acc": acc, "noise": rng.normal(), "y": y})
    sdf = pd.DataFrame(rows)
    r_sig = eval_lodo_dives(sdf, ["k1"], ["k1", "acc"])
    r_noi = eval_lodo_dives(sdf, ["k1"], ["k1", "noise"])
    assert r_sig["equal_dive_dll"] > 0.05 and abs(r_noi["equal_dive_dll"]) < 0.015
    print(f"SELF-TEST PASS: signal dLL={r_sig['equal_dive_dll']:+.4f}, noise dLL={r_noi['equal_dive_dll']:+.4f}")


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
    df = load_trains(p)

    # Model-free within-dive mean difference in ln_accel (BUZZ - RC)
    diffs = []
    for dv, g in df.groupby("dive", sort=True):
        if (g["y"] == 1.0).any() and (g["y"] == 0.0).any():
            diffs.append(float(g.loc[g["y"] == 1.0, "ln_accel"].mean() - g.loc[g["y"] == 0.0, "ln_accel"].mean()))
    d_arr = np.array(diffs, dtype=float)
    d_lo, d_hi = boot_ci(d_arr)

    results = {
        "counts": {
            "n_trains_all": int(len(df)),
            "n_buzz_all": int(df["y"].sum()),
            "n_rc_all": int(len(df) - df["y"].sum()),
            "n_dives_both": int(len(diffs)),
        },
        "primary1_kin_plus_accel": eval_lodo_dives(df, KIN_COLS, KIN_COLS + ["ln_accel"]),
        "primary2_kin_env_plus_accel": eval_lodo_dives(df, KIN_COLS + ENV_COLS, KIN_COLS + ENV_COLS + ["ln_accel"]),
        "ref_kin_plus_pace": eval_lodo_dives(df, KIN_COLS, KIN_COLS + ["ln_ici_med"]),
        "secondary_model_free_delta_accel": {
            "n_dives": int(len(d_arr)),
            "mean_delta": float(np.mean(d_arr)),
            "ci_lo": d_lo,
            "ci_hi": d_hi,
            "p_signflip": sign_flip_p(d_arr),
            "n_pos_dives": int(np.sum(d_arr > 0)),
            "n_neg_dives": int(np.sum(d_arr < 0)),
        },
    }
    print(json.dumps(results, indent=2))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
