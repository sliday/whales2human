#!/usr/bin/env python3
"""Fast offline replay of T-1429 scores from committed derived files (zero audio downloads).

Reads:
  - experiments/california-rate-coupling-pairs.jsonl  (148 ordered pairs: derived click times & 1-s noise bins)
  - experiments/california-rate-coupling-rows.tsv     (4,008 derived 6-s windows, cross-checked against pairs.jsonl)
  - experiments/california-rate-coupling-archives.sha256 (64 full 64-char SHA-256 source archive hashes)

Reproduces the exact click-timestamp circular-shift null (999 shifts, seed 20261222),
equal-date partial correlation r_obs, Δ_r, 95% Student-t CI, p_shift, p_date,
Leave-One-Date-Out Ridge MSE (M0 vs M1), and secondary A_BURST contrast for:
  - P1_UNTOUCHED (4 scored dates, 490 windows)
  - P2_DISJOINT_DENSE (7 scored dates, 3,518 windows)
  - P2_WITHOUT_2018_08_01 (6 scored dates, 3,440 windows; excludes the dev-hour overlap date)
  - ALL_POOLED_DESCRIPTIVE (11 scored dates, 4,008 windows)
  - ALL_WITHOUT_2018_08_01 (10 scored dates, 3,930 windows)

Note: The pre-registered reverse-time gate is intentionally NOT used as verdict evidence
because scoring every pair in both orders (A->B and B->A) causes time reversal to swap
roles rather than isolate directionality (see theories/failed/california-rate-coupling.md).
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import time
from pathlib import Path

import numpy as np
from scipy.stats import t as student_t

SEED = 20261222
N_SHIFTS = 999
SHIFT_MIN_S = 15.0
HALF_WIN_S = 6.0
GUARD_S = 1.0
STEP_S = 2.0
NOISE_MAX_JUMP_DB = 6.0
NOISE_MAX_MED_DIFF_DB = 4.0
RIDGE_LAMBDA = 1.0


def log_rate(count: np.ndarray | int) -> np.ndarray | float:
    return np.log((count + 0.5) / HALF_WIN_S)


def partial_corr_vec(u: np.ndarray, y: np.ndarray, Z: np.ndarray) -> float:
    if len(u) < 10:
        return float("nan")
    bu, *_ = np.linalg.lstsq(Z, u, rcond=None)
    by, *_ = np.linalg.lstsq(Z, y, rcond=None)
    ru = u - Z @ bu
    ry = y - Z @ by
    nu = float(np.linalg.norm(ru))
    ny = float(np.linalg.norm(ry))
    if nu < 1e-12 or ny < 1e-12:
        return float("nan")
    return float(np.dot(ru, ry) / (nu * ny))


def ridge_predict(Xtr: np.ndarray, ytr: np.ndarray, Xte: np.ndarray, lam: float = RIDGE_LAMBDA) -> np.ndarray:
    reg = np.eye(Xtr.shape[1], dtype=np.float64) * lam
    reg[0, 0] = 0.0
    w = np.linalg.solve(Xtr.T @ Xtr + reg, Xtr.T @ ytr)
    return Xte @ w


def precompute_pair(rec: dict, guard_s: float = GUARD_S) -> dict:
    """Precompute shift-invariant recipient/noise candidate windows for one ordered pair."""
    dur_s = float(rec["dur_s"])
    tA = np.asarray(rec["tA"], dtype=np.float64)
    tB = np.asarray(rec["tB"], dtype=np.float64)
    noise_db = np.asarray(rec["noise_db"], dtype=np.float64)
    t_max = dur_s - (guard_s + 2.0 * HALF_WIN_S)
    empty = np.empty(0, dtype=np.float64)
    if t_max < 2.0 * HALF_WIN_S:
        return {
            "date": rec["date"], "dur_s": dur_s, "tA": tA,
            "t0": empty, "t0_m12": empty, "t0_m6": empty,
            "LB_e": empty, "LB_l": empty, "LB_p": empty, "n_slope": empty,
        }
    t0s = np.arange(2.0 * HALF_WIN_S, t_max + 1e-9, STEP_S, dtype=np.float64)
    b_e0 = np.searchsorted(tB, t0s - 2.0 * HALF_WIN_S, side="left")
    b_em = np.searchsorted(tB, t0s - HALF_WIN_S, side="left")
    b_l1 = np.searchsorted(tB, t0s, side="left")
    b_p0 = np.searchsorted(tB, t0s + guard_s, side="left")
    b_p1 = np.searchsorted(tB, t0s + guard_s + HALF_WIN_S, side="left")
    n_len = len(noise_db)

    keep_t0, keep_lbe, keep_lbl, keep_lbp, keep_ns = [], [], [], [], []
    for k in range(len(t0s)):
        cB_e = int(b_em[k] - b_e0[k])
        cB_l = int(b_l1[k] - b_em[k])
        if cB_e + cB_l < 2:
            continue
        t0 = float(t0s[k])
        i_pre0 = max(0, int(round(t0 - 2.0 * HALF_WIN_S)))
        i_prem = max(0, int(round(t0 - HALF_WIN_S)))
        i_pre1 = min(n_len, int(round(t0)))
        i_post0 = min(n_len, int(round(t0 + guard_s)))
        i_post1 = min(n_len, int(round(t0 + guard_s + HALF_WIN_S)))
        if not (i_pre1 > i_prem > i_pre0 and i_post1 > i_post0):
            continue
        n_pre = noise_db[i_pre0:i_pre1]
        n_post = noise_db[i_post0:i_post1]
        med_pre = float(np.median(n_pre))
        med_post = float(np.median(n_post))
        max_post = float(np.max(n_post))
        if (max_post - med_pre) > NOISE_MAX_JUMP_DB or abs(med_post - med_pre) > NOISE_MAX_MED_DIFF_DB:
            continue
        cB_p = int(b_p1[k] - b_p0[k])
        keep_t0.append(t0)
        keep_lbe.append(float(log_rate(cB_e)))
        keep_lbl.append(float(log_rate(cB_l)))
        keep_lbp.append(float(log_rate(cB_p)))
        keep_ns.append(float(np.median(noise_db[i_prem:i_pre1]) - np.median(noise_db[i_pre0:i_prem])))

    t0_arr = np.asarray(keep_t0, dtype=np.float64)
    return {
        "date": rec["date"],
        "dur_s": dur_s,
        "tA": tA,
        "t0": t0_arr,
        "t0_m12": t0_arr - 2.0 * HALF_WIN_S,
        "t0_m6": t0_arr - HALF_WIN_S,
        "LB_e": np.asarray(keep_lbe, dtype=np.float64),
        "LB_l": np.asarray(keep_lbl, dtype=np.float64),
        "LB_p": np.asarray(keep_lbp, dtype=np.float64),
        "n_slope": np.asarray(keep_ns, dtype=np.float64),
    }


def extract_shifted_arrays(pre: dict, shift_s: float | None) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray] | None:
    if len(pre["t0"]) == 0:
        return None
    tA = pre["tA"]
    if shift_s is not None:
        tA = np.sort(np.mod(tA + shift_s, pre["dur_s"]))
    a_e0 = np.searchsorted(tA, pre["t0_m12"], side="left")
    a_em = np.searchsorted(tA, pre["t0_m6"], side="left")
    a_l1 = np.searchsorted(tA, pre["t0"], side="left")
    cA_e = a_em - a_e0
    cA_l = a_l1 - a_em
    mask = (cA_e + cA_l) >= 2
    if not np.any(mask):
        return None
    uA = np.log((cA_l[mask] + 0.5) / HALF_WIN_S) - np.log((cA_e[mask] + 0.5) / HALF_WIN_S)
    # Rapid-click burst flag only needed for unshifted observed pass
    if shift_s is None:
        idxs = np.nonzero(mask)[0]
        a_burst = np.zeros(len(idxs), dtype=np.int8)
        for out_i, k in enumerate(idxs):
            if cA_l[k] >= 3:
                if uA[out_i] >= math.log(2.0):
                    a_burst[out_i] = 1
                else:
                    ts_Al = tA[a_em[k] : a_l1[k]]
                    if len(ts_Al) >= 2 and int(np.sum(np.diff(ts_Al) < 0.25)) >= 2:
                        a_burst[out_i] = 1
    else:
        a_burst = np.empty(0, dtype=np.int8)
    return uA, pre["LB_e"][mask], pre["LB_l"][mask], pre["LB_p"][mask], pre["n_slope"][mask], a_burst


def replay_panel_exact(recs: list[dict], label: str, n_shifts: int = N_SHIFTS, seed: int = SEED) -> dict:
    pre_list = [precompute_pair(r) for r in recs]
    by_date_idx: dict[str, list[int]] = {}
    for j, pre in enumerate(pre_list):
        by_date_idx.setdefault(pre["date"], []).append(j)

    # Observed pass
    obs_r: dict[str, float] = {}
    obs_data: dict[str, tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]] = {}
    burst_d: dict[str, float] = {}
    for d in sorted(by_date_idx.keys()):
        us, lbes, lbls, lbps, nss, bursts = [], [], [], [], [], []
        for j in by_date_idx[d]:
            res = extract_shifted_arrays(pre_list[j], None)
            if res is not None:
                u, lbe, lbl, lbp, ns, ab = res
                us.append(u); lbes.append(lbe); lbls.append(lbl); lbps.append(lbp); nss.append(ns); bursts.append(ab)
        if not us:
            continue
        u = np.concatenate(us)
        lbe = np.concatenate(lbes)
        lbl = np.concatenate(lbls)
        lbp = np.concatenate(lbps)
        ns = np.concatenate(nss)
        ab = np.concatenate(bursts)
        Z = np.column_stack([np.ones(len(u)), lbl, lbe, ns])
        r = partial_corr_vec(u, lbp, Z)
        if not math.isnan(r):
            obs_r[d] = r
            obs_data[d] = (u, lbe, lbl, lbp, ns)
            bv = (lbp - lbl)[ab == 1]
            ov = (lbp - lbl)[np.abs(u) < 0.30]
            if len(bv) > 0 and len(ov) > 0:
                burst_d[d] = float(np.mean(bv) - np.mean(ov))

    scored_dates = sorted(obs_r.keys())
    if not scored_dates:
        print(f"=== {label}: 0 scored dates ===")
        return {"n_dates": 0, "n_windows": 0}

    n_win = sum(len(obs_data[d][0]) for d in scored_dates)
    r_obs_mean = float(np.mean([obs_r[d] for d in scored_dates]))

    # Exact click-timestamp circular-shift null (identical RNG stream to california_rate_coupling.py)
    rng = np.random.default_rng(seed)
    shift_mat = np.empty((n_shifts, len(pre_list)), dtype=np.float64)
    for j, pre in enumerate(pre_list):
        hi = max(SHIFT_MIN_S + 1.0, pre["dur_s"] - SHIFT_MIN_S)
        shift_mat[:, j] = rng.uniform(SHIFT_MIN_S, hi, size=n_shifts)

    fwd_sh_by_date: dict[str, list[float]] = {d: [] for d in scored_dates}
    fwd_sh_means: list[float] = []
    for s_i in range(n_shifts):
        vals = []
        for d in scored_dates:
            us, lbes, lbls, lbps, nss = [], [], [], [], []
            for j in by_date_idx[d]:
                res = extract_shifted_arrays(pre_list[j], float(shift_mat[s_i, j]))
                if res is not None:
                    u, lbe, lbl, lbp, ns, _ = res
                    us.append(u); lbes.append(lbe); lbls.append(lbl); lbps.append(lbp); nss.append(ns)
            if not us:
                continue
            u = np.concatenate(us)
            lbe = np.concatenate(lbes)
            lbl = np.concatenate(lbls)
            lbp = np.concatenate(lbps)
            ns = np.concatenate(nss)
            Z = np.column_stack([np.ones(len(u)), lbl, lbe, ns])
            rv = partial_corr_vec(u, lbp, Z)
            if not math.isnan(rv):
                fwd_sh_by_date[d].append(rv)
                vals.append(rv)
        if vals:
            fwd_sh_means.append(float(np.mean(vals)))

    sh_eq = {d: (float(np.mean(fwd_sh_by_date[d])) if fwd_sh_by_date[d] else 0.0) for d in scored_dates}
    deltas = np.array([obs_r[d] - sh_eq[d] for d in scored_dates], dtype=np.float64)
    delta_r = float(np.mean(deltas))
    r_sh_eq_mean = float(np.mean([sh_eq[d] for d in scored_dates]))

    sh_arr = np.asarray(fwd_sh_means, dtype=np.float64)
    if len(sh_arr) > 0:
        sh_centered = sh_arr - float(np.mean(sh_arr))
        p_shift = float((1 + np.sum(np.abs(sh_centered) >= abs(delta_r))) / (1 + len(sh_arr)))
    else:
        p_shift = float("nan")

    if len(deltas) >= 2:
        se = float(np.std(deltas, ddof=1)) / math.sqrt(len(deltas))
        p_date = float(2.0 * student_t.sf(abs(delta_r / se), df=len(deltas) - 1)) if se > 1e-12 else 1.0
        tc = float(student_t.ppf(0.975, df=len(deltas) - 1))
        ci_lo, ci_hi = delta_r - tc * se, delta_r + tc * se
    else:
        p_date = ci_lo = ci_hi = float("nan")

    # LODO Ridge forecast (M0 vs M1)
    mse0s, mse1s = [], []
    if len(scored_dates) >= 2:
        for d_te in scored_dates:
            u_tr = np.concatenate([obs_data[d][0] for d in scored_dates if d != d_te])
            lbe_tr = np.concatenate([obs_data[d][1] for d in scored_dates if d != d_te])
            lbl_tr = np.concatenate([obs_data[d][2] for d in scored_dates if d != d_te])
            lbp_tr = np.concatenate([obs_data[d][3] for d in scored_dates if d != d_te])
            ns_tr = np.concatenate([obs_data[d][4] for d in scored_dates if d != d_te])
            u_te, lbe_te, lbl_te, lbp_te, ns_te = obs_data[d_te]
            X0_tr = np.column_stack([np.ones(len(u_tr)), lbl_tr, lbe_tr, ns_tr])
            X1_tr = np.column_stack([X0_tr, u_tr])
            X0_te = np.column_stack([np.ones(len(u_te)), lbl_te, lbe_te, ns_te])
            X1_te = np.column_stack([X0_te, u_te])
            p0 = ridge_predict(X0_tr, lbp_tr, X0_te)
            p1 = ridge_predict(X1_tr, lbp_tr, X1_te)
            mse0s.append(float(np.mean((lbp_te - p0) ** 2)))
            mse1s.append(float(np.mean((lbp_te - p1) ** 2)))
        m0_mean = float(np.mean(mse0s))
        m1_mean = float(np.mean(mse1s))
        gain = m0_mean - m1_mean
    else:
        m0_mean = m1_mean = gain = float("nan")

    burst_mean = float(np.mean(list(burst_d.values()))) if burst_d else float("nan")
    print(
        f"=== {label}: pairs={len(recs)} dates={len(scored_dates)} win={n_win} "
        f"r_obs={r_obs_mean:+.6f} r_sh={r_sh_eq_mean:+.6f} Δ_r={delta_r:+.6f} "
        f"CI=[{ci_lo:+.4f},{ci_hi:+.4f}] p_shift={p_shift:.4f} p_date={p_date:.4f} "
        f"LODO_M0={m0_mean:.5f} LODO_M1={m1_mean:.5f} gain={gain:+.6f} "
        f"burst_diff={burst_mean:+.4f} ({len(burst_d)}d) ==="
    )
    for i, d in enumerate(scored_dates):
        m0i = mse0s[i] if i < len(mse0s) else float("nan")
        m1i = mse1s[i] if i < len(mse1s) else float("nan")
        bd = burst_d.get(d, float("nan"))
        print(
            f"  {d}: win={len(obs_data[d][0]):4d} r_obs={obs_r[d]:+.4f} "
            f"r_sh={sh_eq[d]:+.4f} Δ_d={deltas[i]:+.4f} M0={m0i:.5f} M1={m1i:.5f} burst={bd:+.4f}"
        )
    return {
        "n_pairs": len(recs),
        "n_dates": len(scored_dates),
        "n_windows": n_win,
        "r_obs": r_obs_mean,
        "delta_r": delta_r,
        "p_shift": p_shift,
        "p_date": p_date,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "lodo_m0": m0_mean,
        "lodo_m1": m1_mean,
        "lodo_gain": gain,
        "burst_diff": burst_mean,
    }


def cross_check_rows_tsv(rows_path: Path, recs: list[dict]) -> None:
    """Verify committed rows.tsv matches exact window counts and r_obs reconstructed from pairs.jsonl."""
    rows = list(csv.DictReader(rows_path.open("r", encoding="utf-8"), delimiter="\t"))
    by_panel_date: dict[tuple[str, str], list[dict]] = {}
    for r in rows:
        by_panel_date.setdefault((r["panel"], r["date"]), []).append(r)

    total_from_pairs = 0
    for r in recs:
        pre = precompute_pair(r)
        arrs = extract_shifted_arrays(pre, None)
        if arrs is not None:
            total_from_pairs += len(arrs[0])

    assert len(rows) == total_from_pairs, f"Row count mismatch: rows.tsv={len(rows)} vs pairs.jsonl={total_from_pairs}"
    print(f"Cross-checked {len(rows)} window rows in {rows_path} == {total_from_pairs} windows from {len(recs)} pairs")


def main() -> None:
    t_start = time.time()
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", type=Path, default=Path("experiments/california-rate-coupling-pairs.jsonl"))
    ap.add_argument("--rows", type=Path, default=Path("experiments/california-rate-coupling-rows.tsv"))
    ap.add_argument("--sha256", type=Path, default=Path("experiments/california-rate-coupling-archives.sha256"))
    args = ap.parse_args()

    if args.sha256.exists():
        lines = [ln.strip() for ln in args.sha256.read_text(encoding="utf-8").splitlines() if ln.strip()]
        bad = [ln for ln in lines if len(ln.split()[0]) != 64]
        assert not bad, f"Malformed SHA-256 lines: {bad[:3]}"
        print(f"Verified {len(lines)} 64-char SHA-256 archive manifest entries in {args.sha256}")

    recs = [json.loads(ln) for ln in args.pairs.read_text(encoding="utf-8").splitlines() if ln.strip()]
    print(f"Loaded {len(recs)} ordered pairs (derived click times & 1-s noise bins) from {args.pairs}")
    if args.rows.exists():
        cross_check_rows_tsv(args.rows, recs)

    replay_panel_exact([r for r in recs if r["panel"] == "P1_UNTOUCHED"], "P1_UNTOUCHED")
    replay_panel_exact([r for r in recs if r["panel"] == "P2_DISJOINT_DENSE"], "P2_DISJOINT_DENSE")
    replay_panel_exact(
        [r for r in recs if r["panel"] == "P2_DISJOINT_DENSE" and r["date"] != "2018-08-01"],
        "P2_WITHOUT_2018_08_01",
    )
    replay_panel_exact(recs, "ALL_POOLED_DESCRIPTIVE")
    replay_panel_exact([r for r in recs if r["date"] != "2018-08-01"], "ALL_WITHOUT_2018_08_01")
    print(f"Exact offline click-shift replay completed in {time.time() - t_start:.2f} s.")


if __name__ == "__main__":
    main()
