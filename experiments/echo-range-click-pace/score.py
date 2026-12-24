#!/usr/bin/env python3
"""T-2580: Echo range, click pace, and pitch mediation on S744A (sw17_196a_data.mat).

Frozen plan: experiments/echo-range-click-pace/plan.md
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import scipy.io

EXPECTED_SHA256 = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
ALPHA = 10.0
MIN_CLICKS_PER_DIVE = 50
N_BOOT = 2000
N_SIGN_FLIPS = 10000
N_SHIFTS = 500


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def to_1d_float(val) -> np.ndarray:
    if val is None:
        return np.array([], dtype=float)
    arr = np.atleast_1d(np.asarray(val, dtype=float)).ravel()
    return arr


def fit_predict_ridge(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, alpha: float = ALPHA) -> tuple[np.ndarray, np.ndarray]:
    mu = X_tr.mean(axis=0)
    sd = X_tr.std(axis=0, ddof=0)
    sd = np.where(sd < 1e-12, 1.0, sd)
    Z_tr = (X_tr - mu) / sd
    Z_te = (X_te - mu) / sd
    y_mu = float(y_tr.mean())
    yc = y_tr - y_mu
    A = Z_tr.T @ Z_tr + alpha * np.eye(Z_tr.shape[1])
    w = np.linalg.solve(A, Z_tr.T @ yc)
    pred = y_mu + Z_te @ w
    return pred, w


def sign_flip_p(diffs: np.ndarray, seed: int = 20260401) -> float:
    d = np.asarray(diffs, dtype=float)
    obs = float(d.mean())
    n = len(d)
    if n == 0:
        return 1.0
    if n <= 16:
        count = 0
        total = 1 << n
        for mask in range(total):
            s = 0.0
            for j in range(n):
                s += d[j] if ((mask >> j) & 1) else -d[j]
            if s / n >= obs - 1e-15:
                count += 1
        return count / total
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(N_SIGN_FLIPS, n))
    perm_means = (signs * d[None, :]).mean(axis=1)
    return float((1 + np.sum(perm_means >= obs - 1e-15)) / (N_SIGN_FLIPS + 1))


def dive_boot_ci(mse0_d: np.ndarray, mse1_d: np.ndarray, seed: int = 20260401) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    n = len(mse0_d)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    m0 = mse0_d[idx].mean(axis=1)
    m1 = mse1_d[idx].mean(axis=1)
    rel = (m0 - m1) / np.where(m0 > 0, m0, 1.0)
    return float(np.quantile(rel, 0.025)), float(np.quantile(rel, 0.975))


def eval_lodo(dives: list[dict], x0_key: str, x1_key: str, y_key: str = "y") -> dict:
    valid = [d for d in dives if len(d[y_key]) >= MIN_CLICKS_PER_DIVE]
    if len(valid) < 2:
        return {"n_dives": len(valid), "n_clicks": sum(len(d[y_key]) for d in valid)}
    n_dives = len(valid)
    mse0_list = []
    mse1_list = []
    dmse_list = []
    by_dive = {}
    weights = []
    for hold in range(n_dives):
        X0_tr = np.vstack([valid[j][x0_key] for j in range(n_dives) if j != hold])
        X1_tr = np.vstack([valid[j][x1_key] for j in range(n_dives) if j != hold])
        y_tr = np.concatenate([valid[j][y_key] for j in range(n_dives) if j != hold])
        X0_te = valid[hold][x0_key]
        X1_te = valid[hold][x1_key]
        y_te = valid[hold][y_key]
        p0, _ = fit_predict_ridge(X0_tr, y_tr, X0_te)
        p1, w1 = fit_predict_ridge(X1_tr, y_tr, X1_te)
        m0 = float(np.mean((y_te - p0) ** 2))
        m1 = float(np.mean((y_te - p1) ** 2))
        dm = m0 - m1
        mse0_list.append(m0)
        mse1_list.append(m1)
        dmse_list.append(dm)
        weights.append(w1)
        by_dive[str(valid[hold]["dive_no"])] = {
            "n": int(len(y_te)),
            "mse0": m0,
            "mse1": m1,
            "dmse": dm,
            "rel": dm / m0 if m0 > 0 else 0.0,
        }
    mse0_arr = np.array(mse0_list)
    mse1_arr = np.array(mse1_list)
    dmse_arr = np.array(dmse_list)
    mean_m0 = float(mse0_arr.mean())
    mean_m1 = float(mse1_arr.mean())
    mean_dm = float(dmse_arr.mean())
    rel_gain = mean_dm / mean_m0 if mean_m0 > 0 else 0.0
    ci_lo, ci_hi = dive_boot_ci(mse0_arr, mse1_arr)
    p_sf = sign_flip_p(dmse_arr)
    w_arr = np.vstack(weights)
    return {
        "n_dives": n_dives,
        "n_clicks": int(sum(len(d[y_key]) for d in valid)),
        "mse0": mean_m0,
        "mse1": mean_m1,
        "dmse": mean_dm,
        "rel_gain": rel_gain,
        "rel_ci_lo": ci_lo,
        "rel_ci_hi": ci_hi,
        "p_sign_flip": p_sf,
        "n_dives_improved": int(np.sum(dmse_arr > 0)),
        "mean_added_weights": [float(v) for v in w_arr.mean(axis=0)[valid[0][x0_key].shape[1]:]],
        "by_dive": by_dive,
    }


def extract_dives(mat_path: Path) -> list[dict]:
    m = scipy.io.loadmat(str(mat_path), simplify_cells=True)
    whale = m["whale"]
    out = []
    for d in whale:
        dive_no = int(d["dive_no"])
        t = to_1d_float(d["CLclean"])
        n = len(t)
        if n < 10:
            continue
        bot = to_1d_float(d["bottom_dist"])
        echo_cnt = to_1d_float(d["echo_per_click"])
        echo_max = to_1d_float(d["echo_max_dist"])
        pitch = to_1d_float(d["pitch_per_click"])
        if len(bot) != n or len(pitch) != n:
            continue
        bs = to_1d_float(d["buzz_start"])
        be = to_1d_float(d["buzz_end"])
        buzz_adj = np.zeros(n, dtype=bool)
        for s_val, e_val in zip(bs, be):
            if math.isfinite(s_val) and math.isfinite(e_val):
                buzz_adj |= (t >= s_val - 0.5) & (t <= e_val + 0.5)
        ici = np.diff(t)  # length n - 1
        # Collect P1a eligible clicks
        idx_list = []
        for i in range(2, n - 1):
            if buzz_adj[i - 2] or buzz_adj[i - 1] or buzz_adj[i] or buzz_adj[i + 1]:
                continue
            g0, g1, g2 = ici[i - 2], ici[i - 1], ici[i]
            if not (math.isfinite(g0) and math.isfinite(g1) and math.isfinite(g2)):
                continue
            if not (0.25 <= g0 <= 2.50 and 0.25 <= g1 <= 2.50 and 0.25 <= g2 <= 2.50):
                continue
            if not (math.isfinite(bot[i - 1]) and bot[i - 1] > 0 and math.isfinite(bot[i - 2]) and bot[i - 2] > 0):
                continue
            if not (math.isfinite(pitch[i]) and math.isfinite(pitch[i - 1]) and math.isfinite(pitch[i - 2])):
                continue
            idx_list.append(i)
        if not idx_list:
            continue
        idx = np.array(idx_list, dtype=int)
        y = np.log(ici[idx])
        ln_prev = np.log(ici[idx - 1])
        d_ln_prev = ln_prev - np.log(ici[idx - 2])
        p_curr = pitch[idx]
        p_prev = pitch[idx - 1]
        d_p = p_curr - p_prev
        X0 = np.column_stack([ln_prev, d_ln_prev, p_curr, p_prev, d_p])
        bot_prev = bot[idx - 1]
        d_bot_prev = bot[idx - 1] - bot[idx - 2]
        X1 = np.column_stack([X0, bot_prev, d_bot_prev])

        # Strictly-future +50 placebo mask
        fut_mask = []
        fut_bot = []
        fut_dbot = []
        for i in idx_list:
            if i + 50 < n and math.isfinite(bot[i + 50]) and bot[i + 50] > 0 and math.isfinite(bot[i + 49]) and bot[i + 49] > 0:
                fut_mask.append(True)
                fut_bot.append(bot[i + 50])
                fut_dbot.append(bot[i + 50] - bot[i + 49])
            else:
                fut_mask.append(False)
        fut_mask_arr = np.array(fut_mask, dtype=bool)

        # P1b prey-echo subset
        if len(echo_cnt) == n and len(echo_max) == n:
            prey_mask = (echo_cnt[idx - 1] > 0) & np.isfinite(echo_max[idx - 1]) & (echo_max[idx - 1] > 0)
        else:
            prey_mask = np.zeros(len(idx), dtype=bool)

        # P2 pitch mediation subset (bot[i] finite and > 0)
        p2_mask = np.isfinite(bot[idx]) & (bot[idx] > 0)
        p2_bot_vals = bot[idx][p2_mask]
        med_p2_bot = float(np.median(p2_bot_vals)) if len(p2_bot_vals) else math.nan
        near_half_mask = p2_mask & (bot[idx] <= med_p2_bot)
        upper_half_mask = p2_mask & (bot[idx] > med_p2_bot)

        # Post hoc causal last-observed floor return (within 30 s): identify piecewise-linear knots in t
        fin_idx = np.where(np.isfinite(bot) & (bot > 0))[0]
        is_knot = np.zeros(n, dtype=bool)
        if len(fin_idx) >= 3:
            is_knot[fin_idx[0]] = True
            is_knot[fin_idx[-1]] = True
            slopes_t = np.diff(bot[fin_idx]) / np.diff(t[fin_idx])
            turns = np.where(np.abs(np.diff(slopes_t)) > 1e-6)[0] + 1
            is_knot[fin_idx[turns]] = True
        elif len(fin_idx) > 0:
            is_knot[fin_idx] = True
        knot_indices = np.where(is_knot)[0]
        knot_t = t[knot_indices]
        knot_b = bot[knot_indices]
        knot_arr = knot_t + knot_b  # arrival time of floor echo

        c_mask = []
        c_bot = []
        c_dbot = []
        for i in idx_list:
            # Latest knot k <= i-1 whose echo arrived before t[i] and within 30 s
            pos = int(np.searchsorted(knot_indices, i - 1, side="right")) - 1
            while pos >= 0 and knot_arr[pos] > t[i]:
                pos -= 1
            if pos >= 1 and (t[i] - knot_t[pos]) <= 30.0:
                c_mask.append(True)
                c_bot.append(float(knot_b[pos]))
                c_dbot.append(float(knot_b[pos] - knot_b[pos - 1]))
            else:
                c_mask.append(False)
        c_mask_arr = np.array(c_mask, dtype=bool)
        c_bot_arr = np.array(c_bot, dtype=float)
        c_dbot_arr = np.array(c_dbot, dtype=float)
        c_X0 = X0[c_mask_arr]
        c_X1 = np.column_stack([c_X0, c_bot_arr, c_dbot_arr]) if c_mask_arr.any() else np.empty((0, 7))
        c_y = y[c_mask_arr]
        c_near = c_bot_arr <= 0.30 if len(c_bot_arr) else np.zeros(0, dtype=bool)

        out.append({
            "dive_no": dive_no,
            "y": y,
            "X0": X0,
            "X1": X1,
            "bot_prev": bot_prev,
            "d_bot_prev": d_bot_prev,
            "fut_mask": fut_mask_arr,
            "fut_X0": X0[fut_mask_arr],
            "fut_X1_past": X1[fut_mask_arr],
            "fut_X1_future": np.column_stack([X0[fut_mask_arr], np.array(fut_bot), np.array(fut_dbot)]) if fut_mask_arr.any() else np.empty((0, 7)),
            "fut_y": y[fut_mask_arr],
            "bot_near_mask": bot_prev <= 0.30,
            "near_X0": X0[bot_prev <= 0.30],
            "near_X1": X1[bot_prev <= 0.30],
            "near_y": y[bot_prev <= 0.30],
            "near_half_X0": X0[near_half_mask],
            "near_half_X1": X1[near_half_mask],
            "near_half_y": y[near_half_mask],
            "upper_half_X0": X0[upper_half_mask],
            "upper_half_X1": X1[upper_half_mask],
            "upper_half_y": y[upper_half_mask],
            "causal_X0": c_X0,
            "causal_X1": c_X1,
            "causal_y": c_y,
            "causal_near_X0": c_X0[c_near] if len(c_near) else np.empty((0, 5)),
            "causal_near_X1": c_X1[c_near] if len(c_near) else np.empty((0, 7)),
            "causal_near_y": c_y[c_near] if len(c_near) else np.empty(0),
            "n_knots_eligible_prev": int(np.sum(is_knot[idx - 1])),
            "prey_X0": X1[prey_mask],
            "prey_X1": np.column_stack([X1[prey_mask], echo_max[idx - 1][prey_mask], echo_cnt[idx - 1][prey_mask]]) if prey_mask.any() else np.empty((0, 9)),
            "prey_y": y[prey_mask],
            "p2_y": y[p2_mask],
            "p2_pitch": pitch[idx][p2_mask],
            "p2_bot": bot[idx][p2_mask],
            "p2_X0": X0[p2_mask],
            "p2_X1": X1[p2_mask],
        })
    return out


def ols_slope(x: np.ndarray, y: np.ndarray) -> float:
    xc = x - x.mean()
    yc = y - y.mean()
    denom = float(np.dot(xc, xc))
    return float(np.dot(xc, yc) / denom) if denom > 1e-15 else 0.0


def ols_2var_beta1(x1: np.ndarray, x2: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    X = np.column_stack([np.ones(len(y)), x1, x2])
    b, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    return float(b[1]), float(b[2])


def run_p2_mediation(dives: list[dict]) -> dict:
    valid = [d for d in dives if len(d["p2_y"]) >= MIN_CLICKS_PER_DIVE]
    raw_slopes = []
    ctrl_slopes = []
    bot_slopes = []
    near_slopes = []
    mid_slopes = []
    near_ctrl_slopes = []
    mid_ctrl_slopes = []
    medians_b = []
    by_dive = {}
    for d in valid:
        y = d["p2_y"]
        p10 = d["p2_pitch"] / 10.0
        b = d["p2_bot"]
        b_raw = ols_slope(p10, y)
        b_ctrl, b_bot = ols_2var_beta1(p10, b, y)
        med_b = float(np.median(b))
        medians_b.append(med_b)
        near = b <= med_b
        mid = b > med_b
        s_near = ols_slope(p10[near], y[near]) if near.sum() >= 10 else float("nan")
        s_mid = ols_slope(p10[mid], y[mid]) if mid.sum() >= 10 else float("nan")
        c_near = ols_2var_beta1(p10[near], b[near], y[near])[0] if near.sum() >= 10 else float("nan")
        c_mid = ols_2var_beta1(p10[mid], b[mid], y[mid])[0] if mid.sum() >= 10 else float("nan")
        raw_slopes.append(b_raw)
        ctrl_slopes.append(b_ctrl)
        bot_slopes.append(b_bot)
        near_slopes.append(s_near)
        mid_slopes.append(s_mid)
        near_ctrl_slopes.append(c_near)
        mid_ctrl_slopes.append(c_mid)
        by_dive[str(d["dive_no"])] = {
            "n": int(len(y)),
            "median_bot": med_b,
            "beta_pitch_raw": b_raw,
            "beta_pitch_ctrl": b_ctrl,
            "beta_bot": b_bot,
            "beta_pitch_near": s_near,
            "beta_pitch_mid": s_mid,
            "beta_pitch_ctrl_near": c_near,
            "beta_pitch_ctrl_mid": c_mid,
        }
    raw_arr = np.array(raw_slopes)
    ctrl_arr = np.array(ctrl_slopes)
    diff_arr = raw_arr - ctrl_arr
    mean_raw = float(raw_arr.mean())
    mean_ctrl = float(ctrl_arr.mean())
    atten = float(1.0 - mean_ctrl / mean_raw) if abs(mean_raw) > 1e-12 else 0.0
    near_arr = np.array([v for v in near_slopes if math.isfinite(v)])
    mid_arr = np.array([v for v in mid_slopes if math.isfinite(v)])
    near_ctrl_arr = np.array([v for v in near_ctrl_slopes if math.isfinite(v)])
    mid_ctrl_arr = np.array([v for v in mid_ctrl_slopes if math.isfinite(v)])
    return {
        "n_dives": len(valid),
        "n_clicks": int(sum(len(d["p2_y"]) for d in valid)),
        "dive_median_bot_min": float(min(medians_b)),
        "dive_median_bot_max": float(max(medians_b)),
        "mean_beta_pitch_raw_per_10deg": mean_raw,
        "p_raw_positive": sign_flip_p(raw_arr, seed=20260403),
        "n_dives_raw_pos": int(np.sum(raw_arr > 0)),
        "mean_beta_pitch_ctrl_per_10deg": mean_ctrl,
        "p_ctrl_positive": sign_flip_p(ctrl_arr, seed=20260404),
        "n_dives_ctrl_pos": int(np.sum(ctrl_arr > 0)),
        "mean_beta_bot_per_sec": float(np.mean(bot_slopes)),
        "attenuation_fraction": atten,
        "p_attenuation": sign_flip_p(diff_arr, seed=20260405),
        "mean_beta_pitch_near": float(near_arr.mean()),
        "mean_beta_pitch_mid": float(mid_arr.mean()),
        "p_near_minus_mid": sign_flip_p(near_arr - mid_arr, seed=20260406) if len(near_arr) == len(mid_arr) else 1.0,
        "mean_beta_pitch_ctrl_near": float(near_ctrl_arr.mean()),
        "n_dives_ctrl_near_pos": int(np.sum(near_ctrl_arr > 0)),
        "mean_beta_pitch_ctrl_upper": float(mid_ctrl_arr.mean()),
        "n_dives_ctrl_upper_pos": int(np.sum(mid_ctrl_arr > 0)),
        "by_dive": by_dive,
    }


def run_shift_null(dives: list[dict], obs_dmse: float, n_shifts: int = N_SHIFTS) -> dict:
    valid = [d for d in dives if len(d["y"]) >= MIN_CLICKS_PER_DIVE]
    rng = np.random.default_rng(20260402)
    null_dmses = []
    # Precompute baseline MSE0 for each dive once
    n_dives = len(valid)
    mse0_by_dive = np.zeros(n_dives)
    for hold in range(n_dives):
        X0_tr = np.vstack([valid[j]["X0"] for j in range(n_dives) if j != hold])
        y_tr = np.concatenate([valid[j]["y"] for j in range(n_dives) if j != hold])
        p0, _ = fit_predict_ridge(X0_tr, y_tr, valid[hold]["X0"])
        mse0_by_dive[hold] = float(np.mean((valid[hold]["y"] - p0) ** 2))
    mean_m0 = float(mse0_by_dive.mean())

    for _ in range(n_shifts):
        shifted_X1 = []
        for d in valid:
            n = len(d["y"])
            if n > 400:
                sh = int(rng.integers(200, n - 200))
            else:
                sh = int(rng.integers(max(1, n // 4), max(2, 3 * n // 4)))
            bp = np.roll(d["bot_prev"], sh)
            dbp = np.roll(d["d_bot_prev"], sh)
            shifted_X1.append(np.column_stack([d["X0"], bp, dbp]))
        mse1_by_dive = np.zeros(n_dives)
        for hold in range(n_dives):
            X1_tr = np.vstack([shifted_X1[j] for j in range(n_dives) if j != hold])
            y_tr = np.concatenate([valid[j]["y"] for j in range(n_dives) if j != hold])
            p1, _ = fit_predict_ridge(X1_tr, y_tr, shifted_X1[hold])
            mse1_by_dive[hold] = float(np.mean((valid[hold]["y"] - p1) ** 2))
        null_dmses.append(mean_m0 - float(mse1_by_dive.mean()))
    arr = np.array(null_dmses)
    p_shift = float((1 + np.sum(arr >= obs_dmse - 1e-15)) / (len(arr) + 1))
    return {
        "n_shifts": n_shifts,
        "median_null_dmse": float(np.median(arr)),
        "p95_null_dmse": float(np.quantile(arr, 0.95)),
        "p_shift": p_shift,
    }


def self_test() -> None:
    rng = np.random.default_rng(12345)
    dives = []
    for d in range(24):
        n = 300
        ln_prev = rng.normal(-0.4, 0.15, size=n)
        d_ln = rng.normal(0.0, 0.05, size=n)
        p_curr = rng.normal(-10.0, 20.0, size=n)
        p_prev = p_curr + rng.normal(0.0, 2.0, size=n)
        d_p = p_curr - p_prev
        bot = rng.uniform(0.08, 0.50, size=n)
        dbot = rng.normal(0.0, 0.01, size=n)
        y = 0.7 * ln_prev + 0.4 * bot + rng.normal(0.0, 0.05, size=n)
        X0 = np.column_stack([ln_prev, d_ln, p_curr, p_prev, d_p])
        X1 = np.column_stack([X0, bot, dbot])
        dives.append({"dive_no": d + 1, "y": y, "X0": X0, "X1": X1})
    r = eval_lodo(dives, "X0", "X1")
    assert r["rel_gain"] > 0.40 and r["p_sign_flip"] < 0.01 and r["n_dives_improved"] == 24, f"Self-test failed: {r}"
    print(f"SELF-TEST PASS: planted echo->ICI dMSE={r['dmse']:+.6f} (rel={r['rel_gain']*100:+.1f}%, p={r['p_sign_flip']:.5f}, dives={r['n_dives_improved']}/24)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    if args.self_test:
        self_test()
        return 0
    if not args.data_dir:
        ap.error("--data-dir is required unless --self-test is given")
    mat_path = args.data_dir / "sw17_196a_data.mat"
    got_sha = sha256_file(mat_path)
    if got_sha != EXPECTED_SHA256:
        raise RuntimeError(f"SHA-256 mismatch for {mat_path}: {got_sha} != {EXPECTED_SHA256}")

    dives = extract_dives(mat_path)
    p1a = eval_lodo(dives, "X0", "X1")
    shift_null = run_shift_null(dives, p1a["dmse"])
    fut_past = eval_lodo(dives, "fut_X0", "fut_X1_past", "fut_y")
    fut_future = eval_lodo(dives, "fut_X0", "fut_X1_future", "fut_y")
    near_guard = eval_lodo(dives, "near_X0", "near_X1", "near_y")
    p1a_near_half = eval_lodo(dives, "near_half_X0", "near_half_X1", "near_half_y")
    p1a_upper_half = eval_lodo(dives, "upper_half_X0", "upper_half_X1", "upper_half_y")
    causal_all = eval_lodo(dives, "causal_X0", "causal_X1", "causal_y")
    causal_near = eval_lodo(dives, "causal_near_X0", "causal_near_X1", "causal_near_y")
    n_knots_prev = int(sum(d["n_knots_eligible_prev"] for d in dives if len(d["y"]) >= MIN_CLICKS_PER_DIVE))
    p1b_prey = eval_lodo(dives, "prey_X0", "prey_X1", "prey_y")
    p2 = run_p2_mediation(dives)

    # Frozen verdict rule (plan.md Section 4: CONFOUNDED_DIVE_PHASE when P1a passes but fails future placebo or collapses in near-bottom guard)
    near_guard_passed = near_guard["dmse"] > 0 and near_guard["p_sign_flip"] < 0.05
    if (
        p1a["rel_gain"] >= 0.005
        and p1a["p_sign_flip"] < 0.01
        and shift_null["p_shift"] < 0.01
        and fut_past["dmse"] > fut_future["dmse"]
        and near_guard_passed
    ):
        verdict = "SUPPORTED_SINGLE_WHALE_EXPLORATORY"
    elif (
        p1a["dmse"] > 0
        and p1a["p_sign_flip"] < 0.01
        and (fut_future["dmse"] >= fut_past["dmse"] or not near_guard_passed)
    ):
        verdict = "CONFOUNDED_DIVE_PHASE"
    else:
        verdict = "NOT_SUPPORTED"

    res = {
        "verdict": verdict,
        "sha256": got_sha,
        "n_marked_knots_at_prev_click": n_knots_prev,
        "P1a_seafloor_echo": p1a,
        "shift_null_P1a": shift_null,
        "future50_matched_past": fut_past,
        "future50_matched_placebo": fut_future,
        "near_bottom_guard_0p30s": near_guard,
        "P1a_near_half": p1a_near_half,
        "P1a_upper_half": p1a_upper_half,
        "posthoc_causal_last_return_30s_all": causal_all,
        "posthoc_causal_last_return_30s_near_0p30s": causal_near,
        "P1b_prey_echo": p1b_prey,
        "P2_pitch_mediation": p2,
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(res, indent=2), encoding="utf-8")

    print(f"VERDICT: {verdict}")
    print(f"Marked floor-return knots at i-1: {n_knots_prev}/{p1a['n_clicks']} ({100.0*n_knots_prev/p1a['n_clicks']:.2f}%)")
    print(f"P1a seafloor trace ({p1a['n_clicks']} clicks, {p1a['n_dives']} dives): MSE0={p1a['mse0']:.6f} -> MSE1={p1a['mse1']:.6f}, dMSE={p1a['dmse']:+.6f} ({p1a['rel_gain']*100:+.2f}%, 95% CI [{p1a['rel_ci_lo']*100:+.2f}%, {p1a['rel_ci_hi']*100:+.2f}%], p={p1a['p_sign_flip']:.5f}, improved={p1a['n_dives_improved']}/{p1a['n_dives']})")
    print(f"Shift null (500): median={shift_null['median_null_dmse']:+.6f}, p95={shift_null['p95_null_dmse']:+.6f}, p_shift={shift_null['p_shift']:.4f}")
    print(f"Future+50 matched ({fut_past['n_clicks']} clicks, {fut_past['n_dives']} dives): past {fut_past['rel_gain']*100:+.2f}% ({fut_past['dmse']:+.6f}) vs future+50 {fut_future['rel_gain']*100:+.2f}% ({fut_future['dmse']:+.6f})")
    print(f"Near-bottom guard <=0.30s ({near_guard['n_clicks']} clicks, {near_guard['n_dives']} dives): dMSE={near_guard['dmse']:+.6f} ({near_guard['rel_gain']*100:+.2f}%, p={near_guard['p_sign_flip']:.5f}, improved={near_guard['n_dives_improved']}/{near_guard['n_dives']})")
    print(f"Half-dive LODO dMSE: near_half ({p1a_near_half['n_clicks']} clicks, {p1a_near_half['n_dives']}d) dMSE={p1a_near_half['dmse']:+.6f} ({p1a_near_half['rel_gain']*100:+.2f}%, p={p1a_near_half['p_sign_flip']:.5f}) | upper_half ({p1a_upper_half['n_clicks']} clicks, {p1a_upper_half['n_dives']}d) dMSE={p1a_upper_half['dmse']:+.6f} ({p1a_upper_half['rel_gain']*100:+.2f}%, p={p1a_upper_half['p_sign_flip']:.5f})")
    print(f"[POST HOC causal last-return <=30s] all ({causal_all['n_clicks']} clicks, {causal_all['n_dives']}d): dMSE={causal_all['dmse']:+.6f} ({causal_all['rel_gain']*100:+.2f}%, p={causal_all['p_sign_flip']:.5f}) | near <=0.30s ({causal_near['n_clicks']} clicks, {causal_near['n_dives']}d): dMSE={causal_near['dmse']:+.6f} ({causal_near['rel_gain']*100:+.2f}%, p={causal_near['p_sign_flip']:.5f})")
    print(f"P1b prey echo ({p1b_prey['n_clicks']} clicks, {p1b_prey['n_dives']} dives): dMSE={p1b_prey['dmse']:+.6f} ({p1b_prey['rel_gain']*100:+.2f}%, p={p1b_prey['p_sign_flip']:.5f}, improved={p1b_prey['n_dives_improved']}/{p1b_prey['n_dives']})")
    print(f"P2 exploratory pitch mediation ({p2['n_clicks']} clicks, {p2['n_dives']} dives, med_bot {p2['dive_median_bot_min']:.2f}-{p2['dive_median_bot_max']:.2f}s): raw={p2['mean_beta_pitch_raw_per_10deg']:+.5f} -> ctrl={p2['mean_beta_pitch_ctrl_per_10deg']:+.5f}; raw near={p2['mean_beta_pitch_near']:+.5f} vs upper={p2['mean_beta_pitch_mid']:+.5f}; ctrl near={p2['mean_beta_pitch_ctrl_near']:+.5f} ({p2['n_dives_ctrl_near_pos']}/{p2['n_dives']} pos) vs ctrl upper={p2['mean_beta_pitch_ctrl_upper']:+.5f} ({p2['n_dives_ctrl_upper_pos']}/{p2['n_dives']} pos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
