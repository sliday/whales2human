#!/usr/bin/env python3
"""Companion verifier and sensitivity suite for S09 100 kHz wideband click attribution.

Verifies `experiments/s09-wideband-hear.json` against the protocol in
`experiments/s09-wideband-hear-plan.md` (commit 304c3147b) using independent numerical/DSP solvers
(while sharing the frozen tracking, matching, and RNG design, plus scipy sosfiltfilt/find_peaks/spearmanr):
  - Damped Newton-Raphson / IRLS L2 logistic solver (instead of L-BFGS-B),
  - QR-decomposition orthogonal [1, f, f^2] absorption projection (instead of pinv),
  - Time-domain cross-correlation for tetrahedral TDOA (instead of FFT correlation),
  - Explicit FFT analytic signal + zero-padded FFT autocorrelation for IPI (instead of scipy.signal.hilbert / np.correlate),
  - Analytic-gradient bounded L-BFGS-B for 4-buoy 3D hyperbolic multilateration (instead of least_squares TRF),
  - `scipy.stats.rankdata` ROC-AUC and meet-in-the-middle `itertools.product` exact 2^N sign-flip test.

Also runs true leave-one-date-out deletion ranges and sensitivity checks S1-S10 (note: S7 evaluates
partner-buoy single-channel Tetra-Top audio on ref_buoy tracks as a partial proxy rather than full
4-ch Rec-C re-tracking, and S10 applies a labelled post-review constant-delay multipath screen).

Imports nothing from `s09_wideband_hear.py` or `s09_wideband_fetch.py`.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import itertools
import json
import math
import pathlib
import time

import numpy as np
from scipy.optimize import minimize
from scipy.signal import find_peaks, iirfilter, sosfiltfilt
from scipy.stats import rankdata, spearmanr, t as student_t

FS = 100000
C_SND = 1474.5
SEED = 42
MIN_PAIRS = 50
PRECAP = 6000
MAX_PAIRS = 4000
REG = 1.0
PARITY_TOL = 1e-4

NON_T1030_DATES = {"2023-12-01", "2023-12-03", "2023-12-14", "2023-12-22", "2024-01-05"}
ADJACENT_DROP_DATES = {"2023-12-19", "2024-01-05"}
ALL_LT24H_DROP_DATES = {"2023-12-01", "2023-12-19", "2024-01-05"}  # 2023-12-01 is 21h44m22s after 2023-11-30

NFFT = 1024
FREQS = np.fft.rfftfreq(NFFT, d=1.0 / FS)
E16 = np.linspace(2000.0, 7500.0, 11)
EWB = np.linspace(2000.0, 42000.0, 17)
FC_KHZ = 0.5 * (EWB[:-1] + EWB[1:]) / 1000.0
Q_ABS, _ = np.linalg.qr(np.column_stack([np.ones_like(FC_KHZ), FC_KHZ, FC_KHZ ** 2]))
B16 = [(FREQS >= E16[k]) & (FREQS < E16[k + 1]) for k in range(10)]
BWB = [(FREQS >= EWB[k]) & (FREQS < EWB[k + 1]) for k in range(16)]
M_C16 = (FREQS >= 2000.0) & (FREQS <= 7500.0)
M_CWB = (FREQS >= 2000.0) & (FREQS <= 42000.0)
M_LF = (FREQS >= 2000.0) & (FREQS < 16000.0)
M_HF = (FREQS >= 20000.0) & (FREQS < 42000.0)
HANN = 0.5 - 0.5 * np.cos(2.0 * math.pi * np.arange(300, dtype=np.float64) / 299.0)

# Analytic signal FFT multiplier for length 2000
L_IPI = 2000
H_ANALYTIC = np.zeros(L_IPI, dtype=np.float64)
H_ANALYTIC[0] = 1.0
H_ANALYTIC[1 : L_IPI // 2] = 2.0
H_ANALYTIC[L_IPI // 2] = 1.0

COLS = {
    "M_AMP16": [0, 1],
    "M_SPEC16": [2, 3, 4],
    "M_SPEC_WB": [5, 6, 7],
    "M_SLOPE_WB": [8, 9],
    "M_RESID_WB": [10, 11],
    "M_IPI_WB": [12, 13],
}


def digest_file(p: pathlib.Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def verify_manifest(root: pathlib.Path, sha_path: pathlib.Path) -> tuple[int, list[str]]:
    cnt = 0
    dates: set[str] = set()
    for raw in sha_path.read_text().splitlines():
        raw = raw.strip()
        if not raw:
            continue
        eh, rel = raw.split(None, 1)
        rel_s = rel.strip()
        fp = root / rel_s
        if not fp.exists():
            raise FileNotFoundError(f"Missing pinned slice: {fp}")
        got = digest_file(fp)
        if got != eh.strip():
            raise RuntimeError(f"SHA-256 mismatch on {rel_s}: {got} != {eh}")
        dates.add(pathlib.Path(rel_s).parts[0])
        cnt += 1
    return cnt, sorted(dates)


def auc_rankdata(y: np.ndarray, s: np.ndarray) -> float:
    yi = np.asarray(y, dtype=np.int64)
    sf = np.asarray(s, dtype=np.float64)
    n1 = int(np.sum(yi == 1))
    n0 = int(np.sum(yi == 0))
    if n1 == 0 or n0 == 0:
        return 0.5
    rk = rankdata(sf, method="average")
    return float((float(np.sum(rk[yi == 1])) - 0.5 * n1 * (n1 + 1)) / (n1 * n0))


def exact_signflip_mitm(vals: list[float]) -> tuple[float, str]:
    """Exact 2^N two-sided sign-flip p-value via meet-in-the-middle itertools.product."""
    arr = [float(v) for v in vals]
    n = len(arr)
    if n == 0 or n > 20:
        raise ValueError(f"Unsupported n={n}")
    obs_sum = abs(sum(arr))
    tol = obs_sum - 1e-12 * n
    mid = n // 2
    left = arr[:mid]
    right = arr[mid:]
    s_left = np.array(
        [sum(sg * v for sg, v in zip(bits, left)) for bits in itertools.product((-1.0, 1.0), repeat=len(left))],
        dtype=np.float64,
    )
    s_right = np.array(
        [sum(sg * v for sg, v in zip(bits, right)) for bits in itertools.product((-1.0, 1.0), repeat=len(right))],
        dtype=np.float64,
    )
    ge = 0
    for sl in s_left:
        ge += int(np.sum(np.abs(sl + s_right) >= tol))
    return float(ge / (1 << n)), f"exact_2^{n}"


def t_ci95(vals: list[float]) -> list[float]:
    a = np.asarray(vals, dtype=np.float64)
    n = len(a)
    m = float(np.mean(a))
    se = float(np.std(a, ddof=1) / math.sqrt(n))
    hw = float(student_t.ppf(0.975, n - 1)) * se
    return [m - hw, m + hw]


def sigmoid_stable(z: np.ndarray) -> np.ndarray:
    out = np.empty_like(z, dtype=np.float64)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return out


def fit_newton_irls(X: np.ndarray, y: np.ndarray, reg: float = REG) -> dict:
    """Strictly convex L2 logistic regression via damped Newton-Raphson / IRLS."""
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-9, sd, 1.0)
    Xs = (X - mu) / sd
    n, d = Xs.shape
    Xa = np.column_stack([Xs, np.ones(n, dtype=np.float64)])
    n1 = int(np.sum(y == 1))
    n0 = int(np.sum(y == 0))
    sw = np.where(y == 1, 0.5 / max(1, n1), 0.5 / max(1, n0)) * n
    reg_vec = np.r_[np.full(d, reg, dtype=np.float64), 1e-6]

    def loss_fn(w: np.ndarray) -> float:
        z = Xa @ w
        return float(np.sum(sw * (np.logaddexp(0.0, z) - y * z)) + 0.5 * np.sum(reg_vec * (w ** 2)))

    w = np.zeros(d + 1, dtype=np.float64)
    cur_loss = loss_fn(w)
    converged = False
    for _ in range(100):
        z = Xa @ w
        p = sigmoid_stable(z)
        g = Xa.T @ (sw * (p - y)) + reg_vec * w
        if float(np.max(np.abs(g))) / n < 1e-9:
            converged = True
            break
        wt = np.maximum(sw * p * (1.0 - p), 1e-12)
        H = (Xa.T * wt[None, :]) @ Xa + np.diag(reg_vec)
        step = np.linalg.solve(H, g)
        # Armijo backtracking line search
        slope = float(np.dot(g, step))
        alpha = 1.0
        while alpha > 1e-10:
            wn = w - alpha * step
            ln = loss_fn(wn)
            if ln <= cur_loss - 1e-4 * alpha * slope + 1e-12 * abs(cur_loss):
                w = wn
                cur_loss = ln
                break
            alpha *= 0.5
        else:
            raise RuntimeError("Newton-IRLS line search failed")
    if not converged:
        raise RuntimeError("Newton-IRLS failed to converge in 100 iterations")
    return dict(w=w[:-1], b=float(w[-1]), mu=mu, sd=sd)


def pred_newton(X: np.ndarray, mod: dict) -> np.ndarray:
    return sigmoid_stable(((X - mod["mu"]) / mod["sd"]) @ mod["w"] + mod["b"])


def cosine_distance(a: np.ndarray, b: np.ndarray) -> float:
    na = math.sqrt(float(np.dot(a, a)))
    nb = math.sqrt(float(np.dot(b, b)))
    if na < 1e-12 or nb < 1e-12:
        return 1.0
    c = float(np.dot(a, b)) / (na * nb)
    return 1.0 - max(-1.0, min(1.0, c))


def click_features_indep(c: int, x_raw: np.ndarray, x_16: np.ndarray, x_wb: np.ndarray) -> dict:
    w16 = x_16[c - 150 : c + 150].astype(np.float64)
    pk16 = 20.0 * math.log10(float(np.max(np.abs(w16))) + 1e-12)
    rms16 = 20.0 * math.log10(math.sqrt(float(np.mean(w16 * w16))) + 1e-12)

    wr = x_raw[c - 150 : c + 150].astype(np.float64) * HANN
    spec = np.fft.rfft(wr, n=NFFT)
    P = (spec.real ** 2 + spec.imag ** 2) + 1e-20

    sp16 = np.array([10.0 * math.log10(float(np.mean(P[m])) + 1e-20) for m in B16], dtype=np.float64)
    sp16_zm = sp16 - float(np.mean(sp16))
    cent16 = float(np.sum(FREQS[M_C16] * P[M_C16]) / (np.sum(P[M_C16]) + 1e-20)) / 1000.0

    spwb = np.array([10.0 * math.log10(float(np.mean(P[m])) + 1e-20) for m in BWB], dtype=np.float64)
    spwb_zm = spwb - float(np.mean(spwb))
    centwb = float(np.sum(FREQS[M_CWB] * P[M_CWB]) / (np.sum(P[M_CWB]) + 1e-20)) / 1000.0

    # QR orthogonal projection onto [1, f, f^2]
    sp_smooth = Q_ABS @ (Q_ABS.T @ spwb_zm)
    sp_resid = spwb_zm - sp_smooth
    hf_tilt = float(np.mean(spwb[8:]) - np.mean(spwb[:4]))
    sw_lf_hf = 10.0 * math.log10((float(np.mean(P[M_LF])) + 1e-20) / (float(np.mean(P[M_HF])) + 1e-20))

    # Independent analytic signal + FFT autocorrelation for IPI
    seg = x_wb[c - 200 : c + 1800].astype(np.float64)
    analytic = np.fft.ifft(np.fft.fft(seg) * H_ANALYTIC)
    env = np.abs(analytic)
    env = env - float(np.mean(env))
    ef = np.fft.rfft(env, n=4096)
    ac = np.fft.irfft(ef.real ** 2 + ef.imag ** 2, n=4096)[:L_IPI]
    ac = ac / (float(ac[0]) + 1e-12)
    ipi_2_9 = (200 + int(np.argmax(ac[200:900]))) / FS * 1000.0
    ipi_bull = (450 + int(np.argmax(ac[450:900]))) / FS * 1000.0

    return dict(
        pk16=pk16,
        rms16=rms16,
        sp16=sp16_zm,
        cent16=cent16,
        spwb=spwb_zm,
        centwb=centwb,
        sp_smooth=sp_smooth,
        sp_resid=sp_resid,
        hf_tilt=hf_tilt,
        sw_lf_hf=sw_lf_hf,
        ipi_2_9=ipi_2_9,
        ipi_bull=ipi_bull,
    )


def pair_vec(a: dict, b: dict, snap_ipi_diff: bool = False) -> np.ndarray:
    d_ipi = abs(a["ipi_2_9"] - b["ipi_2_9"])
    d_bull = abs(a["ipi_bull"] - b["ipi_bull"])
    if snap_ipi_diff:
        d_ipi = round(d_ipi * 100.0) / 100.0
        d_bull = round(d_bull * 100.0) / 100.0
    return np.array(
        [
            abs(a["pk16"] - b["pk16"]),
            abs(a["rms16"] - b["rms16"]),
            float(np.linalg.norm(a["sp16"] - b["sp16"])),
            cosine_distance(a["sp16"], b["sp16"]),
            abs(a["cent16"] - b["cent16"]),
            float(np.linalg.norm(a["spwb"] - b["spwb"])),
            cosine_distance(a["spwb"], b["spwb"]),
            abs(a["centwb"] - b["centwb"]),
            float(np.linalg.norm(a["sp_smooth"] - b["sp_smooth"])),
            abs(a["hf_tilt"] - b["hf_tilt"]),
            float(np.linalg.norm(a["sp_resid"] - b["sp_resid"])),
            cosine_distance(a["sp_resid"], b["sp_resid"]),
            d_ipi,
            d_bull,
        ],
        dtype=np.float64,
    )


def solve_3d_hyperbolic_lbfgs(p_ref: np.ndarray, p_obs: dict[str, np.ndarray], tdoas: dict[str, float]) -> tuple[np.ndarray, float]:
    """Independent 3D hyperbolic solver using bounded L-BFGS-B with analytic gradient."""
    obs = list(tdoas.keys())
    P_o = np.stack([p_obs[b] for b in obs], axis=0)
    dt_v = np.array([tdoas[b] for b in obs], dtype=np.float64)
    bounds = [
        (float(p_ref[0] - 8000.0), float(p_ref[0] + 8000.0)),
        (float(p_ref[1] - 8000.0), float(p_ref[1] + 8000.0)),
        (-450.0, -5.0),
    ]

    def obj_grad(X: np.ndarray):
        d0 = X - p_ref
        r0 = math.sqrt(float(np.dot(d0, d0)) + 1e-18)
        do = X[None, :] - P_o
        ro = np.sqrt(np.sum(do * do, axis=1) + 1e-18)
        res = (ro - r0) / C_SND - dt_v
        cost = 0.5 * float(np.sum(res * res))
        # d res_b / d X = (do_b / ro_b - d0 / r0) / C_SND
        jac = (do / ro[:, None] - d0[None, :] / r0) / C_SND
        grad = res @ jac
        return cost, grad

    best_x = None
    best_cost = float("inf")
    for ang in np.linspace(0.0, 2.0 * math.pi, 12, endpoint=False):
        for r0 in (300.0, 1000.0, 2500.0):
            x0 = np.array([p_ref[0] + r0 * math.cos(ang), p_ref[1] + r0 * math.sin(ang), -100.0], dtype=np.float64)
            sol = minimize(obj_grad, x0, jac=True, method="L-BFGS-B", bounds=bounds, options={"ftol": 1e-15, "gtol": 1e-12})
            if sol.fun < best_cost:
                best_cost = float(sol.fun)
                best_x = sol.x.copy()
    assert best_x is not None
    rms_ms = math.sqrt(2.0 * best_cost / len(obs)) * 1000.0
    return best_x, rms_ms


def detect_single_ch(x_raw: np.ndarray, sos_det, sos_16, sos_wb) -> list[dict]:
    xd = sosfiltfilt(sos_det, x_raw)
    x16 = sosfiltfilt(sos_16, x_raw)
    xwb = sosfiltfilt(sos_wb, x_raw)
    step = 50
    nb = len(xd) // step
    rms = np.sqrt(np.mean(xd[: nb * step].reshape(nb, step) ** 2, axis=1) + 1e-20)
    snr = 20.0 * np.log10((rms + 1e-12) / (float(np.median(rms)) + 1e-12))
    pks, _ = find_peaks(snr, height=13.0, distance=30)
    out = []
    nlen = len(x_raw)
    for pk in pks:
        c0 = int(pk * step)
        if c0 < 1500 or c0 + 3000 >= nlen:
            continue
        c = c0 + int(np.argmax(np.abs(xd[c0 - 250 : c0 + 250]))) - 250
        if c < 1500 or c + 3000 >= nlen:
            continue
        f = click_features_indep(c, x_raw, x16, xwb)
        f["t"] = c / FS
        f["c"] = c
        out.append(f)
    return out


def match_partners_and_3d(
    sw_clicks: list[dict],
    track_meta: dict[int, dict],
    ref_b: str,
    others: list[str],
    other_clicks: dict[str, list[dict]],
    bpos_fn,
    shift_s: float = 0.0,
    use_mode_strict: bool = False,
    unique_partner_clicks: bool = False,
) -> tuple[dict[str, list[tuple[int, dict]]], dict[int, float], int, dict[str, dict[str, int]]]:
    partner_matches: dict[str, list[tuple[int, dict]]] = {ob: [] for ob in others}
    track_tdoas: dict[int, dict[str, float]] = defaultdict(dict)
    sw_by_w: dict[int, list[int]] = defaultdict(list)
    for idx_s, cl in enumerate(sw_clicks):
        sw_by_w[cl["whale"]].append(idx_s)

    other_ts_sorted: dict[str, tuple[np.ndarray, list[dict]]] = {}
    for ob in others:
        if shift_s == 0.0:
            clist = other_clicks[ob]
            ts_o = np.array([x["t"] for x in clist], dtype=np.float64)
        else:
            # Circularly shift partner click timestamps by +shift_s mod 240.0 s
            shifted = sorted(((x["t"] + shift_s) % 240.0, x) for x in other_clicks[ob])
            ts_o = np.array([z[0] for z in shifted], dtype=np.float64)
            clist = [z[1] for z in shifted]
        other_ts_sorted[ob] = (ts_o, clist)

    raw_assign: dict[str, list[tuple[int, int, int, float]]] = {ob: [] for ob in others}
    for w_id, idxs in sw_by_w.items():
        t_mid = track_meta[w_id]["t_mid"]
        p_ref = bpos_fn(ref_b, t_mid)
        for ob in others:
            p_ob = bpos_fn(ob, t_mid)
            t_o, clist = other_ts_sorted[ob]
            if p_ref is None or p_ob is None or len(t_o) == 0:
                continue
            max_d = float(np.linalg.norm(p_ob - p_ref)) / C_SND + 0.005
            diffs = []
            for idx_s in idxs:
                tr = sw_clicks[idx_s]["t"]
                lo = int(np.searchsorted(t_o, tr - max_d))
                hi = int(np.searchsorted(t_o, tr + max_d))
                for j in range(lo, hi):
                    diffs.append(float(t_o[j] - tr))
            if len(diffs) < 8:
                continue
            bins = np.arange(-max_d, max_d + 0.004, 0.004)
            if len(bins) < 2:
                continue
            hist, eh = np.histogram(diffs, bins=bins)
            bi = int(np.argmax(hist))
            mode_dt = 0.5 * (float(eh[bi]) + float(eh[bi + 1]))
            inliers = [d for d in diffs if abs(d - mode_dt) <= 0.008]
            if len(inliers) < 8:
                continue
            center_dt = mode_dt if use_mode_strict else float(np.median(inliers))
            track_tdoas[w_id][ob] = center_dt
            for idx_s in idxs:
                tr = sw_clicks[idx_s]["t"]
                lo_t = max(tr - max_d, tr + center_dt - 0.008) if use_mode_strict else (tr + center_dt - 0.008)
                hi_t = min(tr + max_d, tr + center_dt + 0.008) if use_mode_strict else (tr + center_dt + 0.008)
                lo = int(np.searchsorted(t_o, lo_t))
                hi = int(np.searchsorted(t_o, hi_t))
                if hi > lo:
                    best_j = min(range(lo, hi), key=lambda j: abs((float(t_o[j]) - tr) - center_dt))
                    err = abs((float(t_o[best_j]) - tr) - center_dt)
                    raw_assign[ob].append((idx_s, best_j, w_id, err))

    conflict_stats: dict[str, dict[str, int]] = {}
    unique_surviving_by_w_ob: dict[tuple[int, str], list[float]] = defaultdict(list)
    for ob in others:
        _, clist = other_ts_sorted[ob]
        by_j: dict[int, list[tuple[int, int, int, float]]] = defaultdict(list)
        for item in raw_assign[ob]:
            by_j[item[1]].append(item)
        multi_track_peaks = sum(1 for v in by_j.values() if len({x[2] for x in v}) > 1)
        multi_track_assigns = sum(len(v) for v in by_j.values() if len({x[2] for x in v}) > 1)
        conflict_stats[ob] = dict(
            n_assignments=len(raw_assign[ob]),
            n_multi_track_peaks=multi_track_peaks,
            n_multi_track_conflicts=multi_track_assigns,
        )
        if unique_partner_clicks:
            kept = []
            for j, items in by_j.items():
                best_item = min(items, key=lambda x: (x[3], x[0]))
                kept.append(best_item)
            kept.sort(key=lambda x: x[0])
            partner_matches[ob] = [(x[0], clist[x[1]]) for x in kept]
            for idx_s, j, w_id, _ in kept:
                unique_surviving_by_w_ob[(w_id, ob)].append(float(clist[j]["t"] - sw_clicks[idx_s]["t"]))
        else:
            partner_matches[ob] = [(x[0], clist[x[1]]) for x in raw_assign[ob]]

    # When unique_partner_clicks is enabled, enforce >= 8 unique surviving matches per partner before 3D solve
    if unique_partner_clicks:
        filtered_tdoas: dict[int, dict[str, float]] = defaultdict(dict)
        for w_id, obs_d in track_tdoas.items():
            for ob, dt_val in obs_d.items():
                if len(unique_surviving_by_w_ob[(w_id, ob)]) >= 8:
                    filtered_tdoas[w_id][ob] = dt_val
        track_tdoas = filtered_tdoas

    track_range: dict[int, float] = {}
    z_bound_hits = 0
    if len(others) == 3:
        for w_id, tdoas in track_tdoas.items():
            if len(tdoas) != 3:
                continue
            t_mid = track_meta[w_id]["t_mid"]
            p_ref = bpos_fn(ref_b, t_mid)
            p_obs = {ob: bpos_fn(ob, t_mid) for ob in others}
            if p_ref is None or any(p is None for p in p_obs.values()):
                continue
            x_sol, rms_ms = solve_3d_hyperbolic_lbfgs(p_ref, p_obs, tdoas)
            r_ref = float(np.linalg.norm(x_sol - p_ref))
            if rms_ms <= 3.0 and r_ref <= 6000.0:
                track_range[w_id] = r_ref
                if float(x_sol[2]) >= -5.01:
                    z_bound_hits += 1
    return partner_matches, track_range, z_bound_hits, conflict_stats


def process_date_indep(d_dir: pathlib.Path, sos_det, sos_16, sos_wb) -> dict:
    meta = json.loads((d_dir / "meta.json").read_text())
    dt = meta["date"]
    ref_b = meta["ref_buoy"]
    others = meta["other_buoys"]
    arr4 = np.load(d_dir / f"Rec-{ref_b}_4ch.npy", mmap_mode="r")
    x0_raw = np.array(arr4[0], dtype=np.float32)
    bp = np.stack([sosfiltfilt(sos_det, np.array(arr4[c], dtype=np.float32)) for c in range(4)], axis=0)
    x0_16 = sosfiltfilt(sos_16, x0_raw)
    x0_wb = sosfiltfilt(sos_wb, x0_raw)

    step = 50
    nb = len(x0_raw) // step
    rms = np.sqrt(np.mean(bp[0, : nb * step].reshape(nb, step) ** 2, axis=1) + 1e-20)
    snr = 20.0 * np.log10((rms + 1e-12) / (float(np.median(rms)) + 1e-12))
    pks, _ = find_peaks(snr, height=13.0, distance=30)

    nlen = len(x0_raw)
    coh = []
    for pk in pks:
        c0 = int(pk * step)
        if c0 < 1500 or c0 + 3000 >= nlen:
            continue
        c = c0 + int(np.argmax(np.abs(bp[0, c0 - 250 : c0 + 250]))) - 250
        if c < 1500 or c + 3000 >= nlen:
            continue
        W = bp[:, c - 250 : c + 250].astype(np.float64)
        n0 = float(np.dot(W[0], W[0]))
        taus = []
        min_r = 1.0
        # Direct time-domain cross-correlation over lags [-45, +45] (independent of FFT)
        for ch in (1, 2, 3):
            xc_full = np.correlate(W[0], W[ch], mode="full")
            xc = xc_full[499 - 45 : 499 + 46]
            r = xc / (math.sqrt(n0 * float(np.dot(W[ch], W[ch]))) + 1e-12)
            bi = int(np.argmax(r))
            min_r = min(min_r, float(r[bi]))
            d_sub = (
                0.5 * (r[bi - 1] - r[bi + 1]) / (r[bi - 1] - 2.0 * r[bi] + r[bi + 1] + 1e-12)
                if 0 < bi < len(r) - 1
                else 0.0
            )
            taus.append((bi - 45 + d_sub) / FS * 1000.0)
        if min_r < 0.55:
            continue
        f = click_features_indep(c, x0_raw, x0_16, x0_wb)
        f["t"] = c / FS
        f["c"] = c
        f["tau"] = np.array(taus, dtype=np.float64)
        coh.append(f)

    tracks = []
    for idx, cl in enumerate(coh):
        best, bd = -1, 0.040
        for ti, trk in enumerate(tracks):
            if 0.0 < cl["t"] - trk["t"] <= 10.0:
                dist = float(np.linalg.norm(cl["tau"] - trk["tau"]))
                if dist < bd:
                    bd, best = dist, ti
        if best >= 0:
            tracks[best]["idxs"].append(idx)
            tracks[best]["t"] = cl["t"]
            tracks[best]["tau"] = 0.85 * tracks[best]["tau"] + 0.15 * cl["tau"]
        else:
            tracks.append({"idxs": [idx], "t": cl["t"], "tau": cl["tau"].copy()})

    sw_clicks = []
    spans: dict[int, tuple[float, float]] = {}
    track_meta: dict[int, dict] = {}
    wid = 0
    for trk in tracks:
        if len(trk["idxs"]) < 20:
            continue
        cw = [coh[i] for i in trk["idxs"]]
        tw = np.array([c["t"] for c in cw], dtype=np.float64)
        icis = np.diff(tw)
        med_ici = float(np.median(icis))
        reg_frac = float(np.mean((icis >= 0.20) & (icis <= 2.50)))
        med_lf_hf = float(np.median([c["sw_lf_hf"] for c in cw]))
        if not (0.25 <= med_ici <= 2.00 and reg_frac >= 0.50 and med_lf_hf >= 6.0):
            continue
        spans[wid] = (float(tw[0]), float(tw[-1]))
        track_meta[wid] = dict(
            n_clicks=len(cw),
            med_hf_tilt=float(np.median([c["hf_tilt"] for c in cw])),
            med_pk16=float(np.median([c["pk16"] for c in cw])),
            t_mid=float(np.median(tw)),
        )
        for c in cw:
            c["whale"] = wid
            sw_clicks.append(c)
        wid += 1
    sw_clicks.sort(key=lambda z: z["t"])

    trk_npz = np.load(d_dir / "tracks.npz")

    def bpos(b: str, t_s: float) -> np.ndarray | None:
        if f"Rec-{b}_x" not in trk_npz:
            return None
        ax = trk_npz[f"Rec-{b}_x"]
        ix = int(np.clip(round(t_s), 0, len(ax) - 1))
        p = np.array([ax[ix], trk_npz[f"Rec-{b}_y"][ix], trk_npz[f"Rec-{b}_z"][ix]], dtype=np.float64)
        return p if np.isfinite(p).all() else None

    other_clicks = {}
    for ob in others:
        xo = np.load(d_dir / f"Rec-{ob}_top.npy", mmap_mode="r")
        other_clicks[ob] = detect_single_ch(np.array(xo, dtype=np.float32), sos_det, sos_16, sos_wb)

    partner_matches, track_range, z_bound_hits, conflict_stats = match_partners_and_3d(
        sw_clicks, track_meta, ref_b, others, other_clicks, bpos, shift_s=0.0
    )
    strict_matches, strict_range, strict_z_hits, _ = match_partners_and_3d(
        sw_clicks, track_meta, ref_b, others, other_clicks, bpos,
        shift_s=0.0, use_mode_strict=True, unique_partner_clicks=True
    )
    _, decoy_range, _, _ = match_partners_and_3d(
        sw_clicks, track_meta, ref_b, others, other_clicks, bpos, shift_s=5.0
    )
    # Median inter-buoy baselines (m) from tracks.npz
    baselines_m: dict[str, float] = {}
    if f"Rec-{ref_b}_x" in trk_npz:
        p0 = np.array([float(np.nanmedian(trk_npz[f"Rec-{ref_b}_{ax}"])) for ax in ("x", "y", "z")])
        for ob in others:
            if f"Rec-{ob}_x" in trk_npz:
                po = np.array([float(np.nanmedian(trk_npz[f"Rec-{ob}_{ax}"])) for ax in ("x", "y", "z")])
                if np.isfinite(p0).all() and np.isfinite(po).all():
                    baselines_m[ob] = float(np.linalg.norm(po - p0))

    return dict(
        date=dt,
        ref_buoy=ref_b,
        other_buoys=others,
        buoys=meta["buoys"],
        n_coh=len(coh),
        n_sw_tracks=wid,
        n_sw_clicks=len(sw_clicks),
        sw_clicks=sw_clicks,
        spans=spans,
        track_meta=track_meta,
        track_range_m=track_range,
        z_bound_hits=z_bound_hits,
        conflict_stats=conflict_stats,
        strict_matches=strict_matches,
        strict_range_m=strict_range,
        strict_z_hits=strict_z_hits,
        decoy_range_m=decoy_range,
        partner_matches=partner_matches,
        baselines_m=baselines_m,
    )


def check_multipath_link_ts(
    ta: np.ndarray,
    tb: np.ndarray,
    dt_min: float = 0.025,
    dt_max: float = 1.15,
    n_bins: int = 115,
) -> tuple[bool, float, int, float]:
    """Constant-delay multipath screen matching T-1435/T-1858 (`adeon_listener.check_multipath_link`)."""
    dts = []
    for t in tb:
        lo = int(np.searchsorted(ta, t - dt_max))
        hi = int(np.searchsorted(ta, t + dt_max))
        for p in range(lo, hi):
            dt = float(t - ta[p])
            if dt_min <= abs(dt) <= dt_max:
                dts.append(dt)
    if len(dts) < 10:
        return False, 0.0, 0, 0.0
    arr = np.asarray(dts, dtype=np.float64)
    hist, edges = np.histogram(arr, bins=np.linspace(-dt_max, dt_max, n_bins + 1))
    k = int(np.argmax(hist))
    enrich = float(hist[k]) / (float(np.median(hist)) + 0.5)
    w_lo, w_hi = float(edges[max(0, k - 1)]), float(edges[min(len(edges) - 1, k + 2)])
    in_w = int(np.sum((arr >= w_lo) & (arr <= w_hi)))
    peak_dt = 0.5 * (float(edges[k]) + float(edges[k + 1]))
    return bool(in_w >= 10 and enrich >= 5.0), enrich, in_w, peak_dt


def find_multipath_pairs_by_date(
    records: dict[str, dict],
    dt_min: float = 0.025,
    dt_max: float = 1.15,
    n_bins: int = 115,
) -> tuple[dict[str, set[tuple[int, int]]], list[dict], int]:
    mp_by_date: dict[str, set[tuple[int, int]]] = {}
    flagged_list: list[dict] = []
    total_track_pairs = 0
    for dt, rec in sorted(records.items()):
        by_w: dict[int, list[float]] = defaultdict(list)
        for cl in rec["sw_clicks"]:
            by_w[cl["whale"]].append(cl["t"])
        wids = sorted(by_w.keys())
        mp_set: set[tuple[int, int]] = set()
        for ia in range(len(wids)):
            for ib in range(ia + 1, len(wids)):
                wa, wb = wids[ia], wids[ib]
                ta = np.sort(np.asarray(by_w[wa], dtype=np.float64))
                tb = np.sort(np.asarray(by_w[wb], dtype=np.float64))
                total_track_pairs += 1
                f_ab, e_ab, n_ab, d_ab = check_multipath_link_ts(ta, tb, dt_min, dt_max, n_bins)
                f_ba, e_ba, n_ba, d_ba = check_multipath_link_ts(tb, ta, dt_min, dt_max, n_bins)
                if f_ab or f_ba:
                    mp_set.add((wa, wb))
                    mp_set.add((wb, wa))
                    flagged_list.append(
                        dict(
                            date=dt,
                            whale_a=wa,
                            whale_b=wb,
                            flagged_ab=f_ab,
                            flagged_ba=f_ba,
                            max_enrich=round(max(e_ab, e_ba), 3),
                            max_in_window=max(n_ab, n_ba),
                            peak_dt_s=round(d_ab if f_ab else -d_ba, 4),
                        )
                    )
        mp_by_date[dt] = mp_set
    return mp_by_date, flagged_list, total_track_pairs


def load_records_from_rows_indep(rows_dir: pathlib.Path) -> tuple[int, dict[str, dict]]:
    """Load committed decisive click/track/buoy tables (fail-closed) and run independent QR/matching/3D solvers."""
    meta_path = rows_dir / "dates_meta.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"Missing {meta_path}")
    meta_all = json.loads(meta_path.read_text())
    if "2023-12-15" in meta_all:
        raise RuntimeError("Development date 2023-12-15 found in dates_meta.json")
    if len(meta_all) != 19:
        raise ValueError(f"Expected 19 blind dates in dates_meta.json, got {len(meta_all)}")

    expected_shards = ("2023a", "2023b", "2023c", "2024")
    sw_paths = [rows_dir / f"sw_clicks_{s}.csv.gz" for s in expected_shards]
    pf_paths = [rows_dir / f"partner_features_{s}.csv.gz" for s in expected_shards]
    pt_path = rows_dir / "partner_timestamps.csv.gz"
    bt_path = rows_dir / "buoy_tracks.csv.gz"
    for p in (*sw_paths, *pf_paths, pt_path, bt_path):
        if not p.exists():
            raise FileNotFoundError(f"Missing required decisive-rows file: {p}")

    sp16_cols = [f"sp16_{k}" for k in range(10)]
    spwb_cols = [f"spwb_{k}" for k in range(16)]

    def unpack_indep(row: dict[str, str]) -> dict:
        sp16 = np.array([float(row[k]) for k in sp16_cols], dtype=np.float64)
        spwb = np.array([float(row[k]) for k in spwb_cols], dtype=np.float64)
        sp_smooth = Q_ABS @ (Q_ABS.T @ spwb)
        return dict(
            pk16=float(row["pk16"]),
            rms16=float(row["rms16"]),
            sp16=sp16,
            cent16=float(row["cent16"]),
            spwb=spwb,
            centwb=float(row["centwb"]),
            sp_smooth=sp_smooth,
            sp_resid=spwb - sp_smooth,
            hf_tilt=float(row["hf_tilt"]),
            sw_lf_hf=float(row["sw_lf_hf"]),
            ipi_2_9=round(float(row["ipi_2_9"]) * 100) / FS * 1000.0,
            ipi_bull=round(float(row["ipi_bull"]) * 100) / FS * 1000.0,
        )

    sw_by_date: dict[str, list[dict]] = {dt: [] for dt in meta_all}
    for p_sw in sw_paths:
        with gzip.open(p_sw, "rt", newline="") as fh:
            for row in csv.DictReader(fh):
                dt = row["date"]
                if dt not in sw_by_date:
                    raise ValueError(f"Unexpected date {dt!r} in {p_sw.name}")
                cl = unpack_indep(row)
                cl["whale"] = int(row["whale"])
                cl["c"] = int(row["c"])
                cl["t"] = cl["c"] / FS
                tau = np.array([float(row["tau_1"]), float(row["tau_2"]), float(row["tau_3"])], dtype=np.float64)
                if not np.isfinite(tau).all():
                    raise ValueError(f"Non-finite tau in {p_sw.name} for {dt} c={cl['c']}")
                cl["tau"] = tau
                sw_by_date[dt].append(cl)

    pf_map: dict[tuple[str, str, int], dict] = {}
    for p_pf in pf_paths:
        with gzip.open(p_pf, "rt", newline="") as fh:
            for row in csv.DictReader(fh):
                dt = row["date"]
                if dt not in meta_all:
                    raise ValueError(f"Unexpected date {dt!r} in {p_pf.name}")
                key = (dt, row["buoy"], int(row["c"]))
                cl = unpack_indep(row)
                cl["c"] = key[2]
                cl["t"] = key[2] / FS
                pf_map[key] = cl

    other_by_date: dict[str, dict[str, list[dict]]] = {
        dt: {ob: [] for ob in m["other_buoys"]} for dt, m in meta_all.items()
    }
    with gzip.open(pt_path, "rt", newline="") as fh:
        for row in csv.DictReader(fh):
            dt, ob, c_val = row["date"], row["buoy"], int(row["c"])
            if dt not in other_by_date or ob not in other_by_date[dt]:
                raise ValueError(f"Unexpected partner click ({dt!r}, {ob!r}) in {pt_path.name}")
            cl = pf_map.get((dt, ob, c_val))
            if cl is None:
                cl = dict(c=c_val, t=c_val / FS)
            other_by_date[dt][ob].append(cl)

    bt_raw: dict[str, dict[str, list[tuple[int, float, float, float]]]] = defaultdict(lambda: defaultdict(list))
    with gzip.open(bt_path, "rt", newline="") as fh:
        for row in csv.DictReader(fh):
            dt = row["date"]
            if dt not in meta_all:
                raise ValueError(f"Unexpected date {dt!r} in {bt_path.name}")
            bt_raw[dt][row["buoy"]].append(
                (int(row["sec"]), float(row["x"]), float(row["y"]), float(row["z"]))
            )
    bt_map: dict[str, dict[str, dict[str, np.ndarray]]] = {}
    for dt, bmap in bt_raw.items():
        bt_map[dt] = {}
        for b_name, pts in bmap.items():
            pts.sort(key=lambda z: z[0])
            bt_map[dt][b_name] = dict(
                x=np.array([p[1] for p in pts], dtype=np.float64),
                y=np.array([p[2] for p in pts], dtype=np.float64),
                z=np.array([p[3] for p in pts], dtype=np.float64),
            )

    records: dict[str, dict] = {}
    for dt in sorted(meta_all.keys()):
        m = meta_all[dt]
        ref_b = m["ref_buoy"]
        others = m["other_buoys"]
        sw_clicks = sorted(sw_by_date[dt], key=lambda z: z["t"])
        if len(sw_clicks) != int(m["n_sw_clicks"]):
            raise ValueError(f"{dt}: expected {m['n_sw_clicks']} sw_clicks, loaded {len(sw_clicks)}")
        by_w: dict[int, list[dict]] = defaultdict(list)
        for cl in sw_clicks:
            by_w[cl["whale"]].append(cl)
        if len(by_w) != int(m["n_sw_tracks"]):
            raise ValueError(f"{dt}: expected {m['n_sw_tracks']} sw_tracks, loaded {len(by_w)}")
        btracks = bt_map.get(dt)
        expected_buoys = set(m["buoys"].keys())
        if btracks is None or set(btracks.keys()) != expected_buoys:
            raise ValueError(f"{dt}: buoy_tracks mismatch expected={sorted(expected_buoys)} got={sorted(btracks.keys()) if btracks else []}")
        for b_name, trk in btracks.items():
            if len(trk["x"]) == 0:
                raise ValueError(f"{dt}: empty buoy track for {b_name}")
        spans: dict[int, tuple[float, float]] = {}
        track_meta: dict[int, dict] = {}
        for wid in sorted(by_w.keys()):
            cw = by_w[wid]
            tw = np.array([c["t"] for c in cw], dtype=np.float64)
            spans[wid] = (float(tw[0]), float(tw[-1]))
            track_meta[wid] = dict(
                n_clicks=len(cw),
                med_hf_tilt=float(np.median([c["hf_tilt"] for c in cw])),
                med_pk16=float(np.median([c["pk16"] for c in cw])),
                t_mid=float(np.median(tw)),
            )

        def bpos(b: str, t_s: float, _bt=btracks) -> np.ndarray | None:
            if b not in _bt:
                return None
            ax = _bt[b]["x"]
            ix = int(np.clip(round(t_s), 0, len(ax) - 1))
            p = np.array([ax[ix], _bt[b]["y"][ix], _bt[b]["z"][ix]], dtype=np.float64)
            return p if np.isfinite(p).all() else None

        other_clicks = other_by_date[dt]
        partner_matches, track_range, z_bound_hits, conflict_stats = match_partners_and_3d(
            sw_clicks, track_meta, ref_b, others, other_clicks, bpos, shift_s=0.0
        )
        strict_matches, strict_range, strict_z_hits, _ = match_partners_and_3d(
            sw_clicks, track_meta, ref_b, others, other_clicks, bpos,
            shift_s=0.0, use_mode_strict=True, unique_partner_clicks=True
        )
        _, decoy_range, _, _ = match_partners_and_3d(
            sw_clicks, track_meta, ref_b, others, other_clicks, bpos, shift_s=5.0
        )
        baselines_m: dict[str, float] = {}
        if ref_b in btracks:
            p0 = np.array([float(np.nanmedian(btracks[ref_b][ax])) for ax in ("x", "y", "z")])
            for ob in others:
                if ob in btracks:
                    po = np.array([float(np.nanmedian(btracks[ob][ax])) for ax in ("x", "y", "z")])
                    if np.isfinite(p0).all() and np.isfinite(po).all():
                        baselines_m[ob] = float(np.linalg.norm(po - p0))
        records[dt] = dict(
            date=dt,
            ref_buoy=ref_b,
            other_buoys=others,
            buoys=m["buoys"],
            n_coh=m["n_coh"],
            n_sw_tracks=len(spans),
            n_sw_clicks=len(sw_clicks),
            sw_clicks=sw_clicks,
            spans=spans,
            track_meta=track_meta,
            track_range_m=track_range,
            z_bound_hits=z_bound_hits,
            conflict_stats=conflict_stats,
            strict_matches=strict_matches,
            strict_range_m=strict_range,
            strict_z_hits=strict_z_hits,
            decoy_range_m=decoy_range,
            partner_matches=partner_matches,
            baselines_m=baselines_m,
        )
    return 0, records


def build_regime_indep(
    records: dict[str, dict],
    dmin: float,
    dmax: float,
    bw: float,
    match_dt: bool = True,
    strict_both_endpoints: bool = False,
    per_date_seed: bool = False,
    mp_by_date: dict[str, set[tuple[int, int]]] | None = None,
) -> dict[str, dict]:
    shared_rng = np.random.default_rng(SEED)
    dd = {}
    for dt, rec in sorted(records.items()):
        rng = (
            np.random.default_rng(SEED + int(hashlib.sha256(dt.encode()).hexdigest()[:8], 16))
            if per_date_seed
            else shared_rng
        )
        cs = rec["sw_clicks"]
        spans = rec["spans"]
        mp_pairs = mp_by_date.get(dt, set()) if mp_by_date is not None else set()
        if rec["n_sw_tracks"] < 2 or len(cs) < 30:
            continue
        n = len(cs)
        ts = np.array([c["t"] for c in cs], dtype=np.float64)
        ws = np.array([c["whale"] for c in cs], dtype=np.int64)
        taus = np.stack([c["tau"] for c in cs], axis=0)
        ov = np.zeros(n, dtype=bool)
        for i in range(n):
            lo = int(np.searchsorted(ts, ts[i] - 10.0, "left"))
            hi = int(np.searchsorted(ts, ts[i] + 10.0, "right"))
            for j in range(lo, hi):
                if ws[j] != ws[i] and (int(ws[i]), int(ws[j])) not in mp_pairs and float(np.linalg.norm(taus[i] - taus[j])) >= 0.080:
                    ov[i] = True
                    break
        # Precompute per-whale sorted click timestamps for strict_both_endpoints check
        w_ts: dict[int, np.ndarray] = {}
        if strict_both_endpoints:
            for w in np.unique(ws):
                w_ts[int(w)] = ts[ws == w]

        def whale_near(w: int, t_q: float) -> bool:
            tw = w_ts[w]
            ix = int(np.searchsorted(tw, t_q))
            return (ix < len(tw) and abs(tw[ix] - t_q) <= 10.0) or (ix > 0 and abs(tw[ix - 1] - t_q) <= 10.0)

        pi, ni = [], []
        for i in np.where(ov)[0]:
            lo = int(np.searchsorted(ts, ts[i] + dmin, "left"))
            hi = int(np.searchsorted(ts, ts[i] + dmax, "right"))
            for j in range(lo, hi):
                if not ov[j]:
                    continue
                if ws[j] == ws[i]:
                    pi.append((i, j))
                elif (int(ws[i]), int(ws[j])) not in mp_pairs and float(np.linalg.norm(taus[i] - taus[j])) >= 0.080:
                    sa, sb = spans[int(ws[i])], spans[int(ws[j])]
                    if min(sa[1], sb[1]) >= max(sa[0], sb[0]):
                        if strict_both_endpoints:
                            if not (whale_near(int(ws[j]), float(ts[i])) and whale_near(int(ws[i]), float(ts[j]))):
                                continue
                        ni.append((i, j))
        if len(pi) < MIN_PAIRS or len(ni) < MIN_PAIRS:
            continue
        if len(pi) > PRECAP:
            pi = [pi[k] for k in rng.choice(len(pi), PRECAP, replace=False)]
        if len(ni) > PRECAP:
            ni = [ni[k] for k in rng.choice(len(ni), PRECAP, replace=False)]

        if match_dt:
            pb: dict[int, list[int]] = defaultdict(list)
            nb_d: dict[int, list[int]] = defaultdict(list)
            for k, (i, j) in enumerate(pi):
                pb[int((ts[j] - ts[i]) // bw)].append(k)
            for k, (i, j) in enumerate(ni):
                nb_d[int((ts[j] - ts[i]) // bw)].append(k)
            mpi, mni = [], []
            for bk in sorted(set(pb) & set(nb_d)):
                cnt = min(len(pb[bk]), len(nb_d[bk]))
                mpi.extend(rng.choice(pb[bk], cnt, replace=False).tolist())
                mni.extend(rng.choice(nb_d[bk], cnt, replace=False).tolist())
            if len(mpi) < MIN_PAIRS:
                continue
            if len(mpi) > MAX_PAIRS:
                sel = rng.choice(len(mpi), MAX_PAIRS, replace=False)
                mpi = [mpi[k] for k in sel]
                mni = [mni[k] for k in sel]
            sel_p = [pi[k] for k in mpi]
            sel_n = [ni[k] for k in mni]
        else:
            sel_p = pi[:MAX_PAIRS] if len(pi) <= MAX_PAIRS else [pi[k] for k in rng.choice(len(pi), MAX_PAIRS, replace=False)]
            sel_n = ni[:MAX_PAIRS] if len(ni) <= MAX_PAIRS else [ni[k] for k in rng.choice(len(ni), MAX_PAIRS, replace=False)]

        pairs = sel_p + sel_n
        X = np.vstack([pair_vec(cs[i], cs[j]) for i, j in pairs])
        y = np.array([1] * len(sel_p) + [0] * len(sel_n), dtype=np.int64)
        dt_arr = np.array([ts[j] - ts[i] for i, j in pairs], dtype=np.float64)
        wh_pairs = [(int(ws[i]), int(ws[j])) for i, j in pairs]
        dd[dt] = dict(X=X, y=y, dt=dt_arr, wh_pairs=wh_pairs, n1=len(sel_p), n0=len(sel_n))
    return dd


def run_lodo_irls(dd: dict[str, dict], cols: list[int], dates: list[str]) -> tuple[dict[str, dict], dict[str, dict], dict[str, np.ndarray]]:
    per_date, mods, probs = {}, {}, {}
    for te in dates:
        tr = [d for d in dates if d != te]
        Xtr = np.vstack([dd[d]["X"][:, cols] for d in tr])
        ytr = np.concatenate([dd[d]["y"] for d in tr])
        mod = fit_newton_irls(Xtr, ytr)
        p = pred_newton(dd[te]["X"][:, cols], mod)
        y = dd[te]["y"]
        ber = 0.5 * (float(np.mean(p[y == 1] < 0.5)) + float(np.mean(p[y == 0] >= 0.5)))
        per_date[te] = dict(ber=ber, auc=auc_rankdata(y, p), n1=dd[te]["n1"], n0=dd[te]["n0"])
        mods[te] = mod
        probs[te] = p
    return per_date, mods, probs


def run_selftest() -> None:
    print("Running s09_wideband_hear_check.py --selftest ...")
    # 1) Newton-IRLS vs exact gradient optimality on synthetic ill-conditioned data
    rng = np.random.default_rng(123)
    X = np.vstack([rng.normal(0.0, 1.0, (200, 3)), rng.normal(1.5, 1.0, (200, 3))])
    X[0] = [40.0, 40.0, 40.0]
    y = np.r_[np.ones(200, dtype=int), np.zeros(200, dtype=int)]
    mod = fit_newton_irls(X, y)
    a = auc_rankdata(y, pred_newton(X, mod))
    if a < 0.85:
        raise RuntimeError(f"Newton-IRLS AUC unexpectedly low: {a}")
    print(f"  [PASS 1/6] Damped Newton-IRLS converged cleanly (AUC={a:.4f})")

    # 2) Meet-in-the-middle exact sign-flip vs brute-force itertools.product
    v10 = [0.14, 0.21, -0.03, 0.09, 0.18, 0.05, 0.11, -0.02, 0.16, 0.08]
    p_mitm, m_mitm = exact_signflip_mitm(v10)
    obs = abs(sum(v10))
    p_brute = sum(1 for sg in itertools.product((-1.0, 1.0), repeat=10) if abs(sum(a * b for a, b in zip(sg, v10))) >= obs - 1e-11) / 1024.0
    if abs(p_mitm - p_brute) > 1e-12 or m_mitm != "exact_2^10":
        raise RuntimeError(f"MITM mismatch: {p_mitm} vs {p_brute}")
    print(f"  [PASS 2/6] Meet-in-the-middle exact sign-flip matches brute force ({p_mitm:.6f})")

    # 3) QR absorption projection annihilates quadratic absorption exactly
    quad = 1.5 - 0.35 * FC_KHZ - 0.012 * (FC_KHZ ** 2)
    quad -= quad.mean()
    resid = quad - Q_ABS @ (Q_ABS.T @ quad)
    if float(np.linalg.norm(resid)) > 1e-12:
        raise RuntimeError(f"QR failed to annihilate quadratic absorption: {np.linalg.norm(resid)}")
    print("  [PASS 3/6] QR orthogonal [1, f, f^2] projection verified")

    # 4) Analytic-gradient 3D hyperbolic solver recovers exact synthetic source
    p_ref = np.array([0.0, 0.0, -19.0])
    p_obs = {"A": np.array([220.0, 10.0, -10.0]), "C": np.array([50.0, 310.0, -19.0]), "D": np.array([-180.0, 240.0, -10.0])}
    true_x = np.array([650.0, -420.0, -180.0])
    r0 = float(np.linalg.norm(true_x - p_ref))
    tdoas = {b: (float(np.linalg.norm(true_x - p)) - r0) / C_SND for b, p in p_obs.items()}
    sol_x, rms_ms = solve_3d_hyperbolic_lbfgs(p_ref, p_obs, tdoas)
    err_m = float(np.linalg.norm(sol_x - true_x))
    if err_m > 1e-2 or rms_ms > 1e-3:
        raise RuntimeError(f"3D hyperbolic solver error too large: {err_m} m, rms={rms_ms} ms")
    print(f"  [PASS 4/6] Analytic-gradient 3D hyperbolic solver exact (err={err_m:.2e} m, rms={rms_ms:.2e} ms)")

    # 5) Negative mutation tests against strict recursive full-field parity validator (11 mutations)
    import copy
    base_indep = {
        "source": "S09 WhaleSonic (100 kHz, 19 blind dates; dev date 2023-12-15 strictly excluded)",
        "plan_commit": "304c3147b",
        "date_summary": {"2024-01-01": {"ref_buoy": "B", "other_buoys": ["C"], "n_coh": 100, "n_sw_tracks": 4, "n_sw_clicks": 80, "n_4buoy_localized_tracks": 2}},
        "regimes": {"SHORT": {"n_dates": 1, "dates": ["2024-01-01"], "dt_sanity_auc_mean": 0.5, "dt_sanity_per_date": {"2024-01-01": 0.5}, "lodo": {}}},
        "H1_transfer": {"verdict": "PASS_H1_TRANSFER", "models": {"M_AMP16": {"auc_short": 0.71, "mean_auc_drop": 0.16, "ci95_auc_drop": [0.11, 0.21], "passed_model_gate": True}}},
        "H2_wideband_gain": {"verdict": "FAIL_OR_UNDERPOWERED", "wb_minus_spec16_LONG": {"mean": -0.005, "ci95": [-0.09, 0.08], "p_date": 0.96, "per_date": {"2024-01-01": -0.005}}},
        "H3_absorption_vs_voice": {
            "H3a_range_vs_hf_tilt": {"n_dates": 2, "verdict": "FAIL_OR_UNDERPOWERED", "tracks_per_date": {"2024-01-01": 4}},
            "H3b_range_matched_LONG": {"M_SLOPE_WB": {"near_le_400m": {"n_dates": 2, "mean_auc": 0.59, "dt_sanity_mean": 0.50, "per_date": {"2024-01-01": 0.59}}}},
            "H3c_cross_buoy_attribution": {"same_depth": {"LONG": {"dt_sanity_auc_mean": 0.50, "models": {"M_SPEC_WB": {"same_buoy_mean_auc": 0.62, "cross_buoy_mean_auc": 0.60, "per_date_same_buoy": {"2024-01-01": 0.62}, "per_date_cross_buoy": {"2024-01-01": 0.60}}, "M_IPI_WB": {"same_buoy_mean_auc": 0.60, "cross_buoy_mean_auc": 0.55, "per_date_same_buoy": {"2024-01-01": 0.60}, "per_date_cross_buoy": {"2024-01-01": 0.55}}}}}},
        },
        "H4_ipi_depth_trap": {"verdict": "FAIL_OR_UNDERPOWERED", "same_minus_cross_depth_ipi_corr": {"mean": -0.09, "ci95": [-0.29, 0.11], "p_date": 0.39}},
    }
    base_prim = copy.deepcopy(base_indep)
    base_prim["elapsed_s"] = 10.0
    e0, _ = validate_primary_json(base_prim, base_indep)
    if e0:
        raise RuntimeError(f"Clean base failed parity validator: {e0}")
    mutations = [
        ("delete_H2", lambda d: d.__setitem__("H2_wideband_gain", {})),
        ("date_summary_tracks", lambda d: d["date_summary"]["2024-01-01"].__setitem__("n_sw_tracks", 999)),
        ("H1_auc_short", lambda d: d["H1_transfer"]["models"]["M_AMP16"].__setitem__("auc_short", 0.01)),
        ("H4_ci95", lambda d: d["H4_ipi_depth_trap"]["same_minus_cross_depth_ipi_corr"].__setitem__("ci95", [3.0, 4.0])),
        ("H3c_per_date_zero", lambda d: d["H3_absorption_vs_voice"]["H3c_cross_buoy_attribution"]["same_depth"]["LONG"]["models"]["M_SPEC_WB"]["per_date_cross_buoy"].__setitem__("2024-01-01", 0.0)),
        ("H3b_shift_0p004", lambda d: d["H3_absorption_vs_voice"]["H3b_range_matched_LONG"]["M_SLOPE_WB"]["near_le_400m"].__setitem__("mean_auc", 0.594)),
        ("H1_NaN", lambda d: d["H1_transfer"]["models"]["M_AMP16"].__setitem__("auc_short", float("nan"))),
        ("delete_source", lambda d: d.pop("source")),
        ("mutate_plan_commit", lambda d: d.__setitem__("plan_commit", "deadbeef")),
        ("extra_root_key", lambda d: d.__setitem__("rogue_key", 123)),
        ("H3c_IPI_shift_0p0004", lambda d: d["H3_absorption_vs_voice"]["H3c_cross_buoy_attribution"]["same_depth"]["LONG"]["models"]["M_IPI_WB"]["per_date_same_buoy"].__setitem__("2024-01-01", 0.6004)),
    ]
    for mname, fn in mutations:
        mut = copy.deepcopy(base_prim)
        fn(mut)
        em, _ = validate_primary_json(mut, base_indep)
        if not em:
            raise RuntimeError(f"Negative mutation test failed to catch {mname}")
    print("  [PASS 5/6] Strict full-field recursive parity validator caught 11/11 negative mutations")

    # 6) Multipath screen boundary parity (9 vs 10 matches, [0.025, 1.15] s bounds) & build_regime exclusion
    ta_syn = np.cumsum(rng.uniform(0.55, 0.85, 60))
    tb_echo = ta_syn + 0.16 + rng.normal(0.0, 0.002, len(ta_syn))
    tb_indep = np.cumsum(rng.uniform(0.45, 0.95, 60)) + 0.37
    f_echo, e_echo, n_echo, _ = check_multipath_link_ts(ta_syn, tb_echo)
    f_ind, _, _, _ = check_multipath_link_ts(ta_syn, tb_indep)
    if not f_echo or f_ind:
        raise RuntimeError(f"Multipath selftest failed: echo={f_echo} (enrich={e_echo}, n={n_echo}), indep={f_ind}")
    ta_b = np.arange(1, 21, dtype=np.float64) * 3.0
    f_n9, _, n_n9, _ = check_multipath_link_ts(ta_b[:9], ta_b[:9] + 0.16)
    f_n10, _, n_n10, _ = check_multipath_link_ts(ta_b[:10], ta_b[:10] + 0.16)
    f_lo, _, _, _ = check_multipath_link_ts(ta_b, ta_b + 0.020)
    f_hi, _, _, _ = check_multipath_link_ts(ta_b, ta_b + 1.20)
    if f_n9 or not f_n10 or f_lo or f_hi:
        raise RuntimeError(f"Multipath boundary check failed: n9={f_n9}({n_n9}) n10={f_n10}({n_n10}) lo={f_lo} hi={f_hi}")

    def _syn_click(t_val: float, w_id: int, tau_x: float) -> dict:
        return dict(
            t=t_val,
            whale=w_id,
            tau=np.array([tau_x, 0.0, 0.0], dtype=np.float64),
            pk16=0.1,
            rms16=0.05,
            sp16=np.zeros(10, dtype=np.float64),
            cent16=4.0,
            spwb=np.zeros(16, dtype=np.float64),
            centwb=10.0,
            sp_smooth=np.zeros(16, dtype=np.float64),
            sp_resid=np.zeros(16, dtype=np.float64),
            hf_tilt=0.0,
            ipi_2_9=4.0,
            ipi_bull=4.0,
        )

    cs_2w = [_syn_click(float(k) * 0.5, 0, 0.0) for k in range(40)] + [_syn_click(float(k) * 0.5 + 0.16, 1, 0.20) for k in range(40)]
    cs_2w.sort(key=lambda z: z["t"])
    rec_2w = {"2024-01-01": dict(n_sw_tracks=2, sw_clicks=cs_2w, spans={0: (0.0, 19.5), 1: (0.16, 19.66)})}
    dd_no_mp = build_regime_indep(rec_2w, 0.05, 2.50, 0.25, per_date_seed=True)
    dd_with_mp = build_regime_indep(rec_2w, 0.05, 2.50, 0.25, per_date_seed=True, mp_by_date={"2024-01-01": {(0, 1), (1, 0)}})
    if "2024-01-01" not in dd_no_mp or "2024-01-01" in dd_with_mp:
        raise RuntimeError("Multipath overlap-gate exclusion selftest failed on 2-whale synthetic scene")
    cs_3w = cs_2w + [_syn_click(float(k) * 0.5 + 0.31, 2, -0.20) for k in range(40)]
    cs_3w.sort(key=lambda z: z["t"])
    rec_3w = {"2024-01-01": dict(n_sw_tracks=3, sw_clicks=cs_3w, spans={0: (0.0, 19.5), 1: (0.16, 19.66), 2: (0.31, 19.81)})}
    dd_3w_mp = build_regime_indep(rec_3w, 0.05, 2.50, 0.25, per_date_seed=True, mp_by_date={"2024-01-01": {(0, 1), (1, 0)}})
    if "2024-01-01" not in dd_3w_mp or any(wp in {(0, 1), (1, 0)} for wp in dd_3w_mp["2024-01-01"]["wh_pairs"]):
        raise RuntimeError("Multipath negative-pair exclusion selftest failed on 3-whale synthetic scene")
    print(f"  [PASS 6/6] Constant-delay multipath screen verified (enrich={e_echo:.1f}, n={n_echo}, bounds 9/10 & [0.025, 1.15]s, overlap+negative exclusion)")
    print("ALL 6 VERIFIER SELFTESTS PASSED.")


def validate_primary_json(primary: dict, indep: dict) -> tuple[list[str], dict]:
    """Fail-closed strict recursive validator comparing EVERY key/value at tol=1e-4 (zero exemptions)."""
    errs: list[str] = []
    stats = dict(
        n_float_checks=0,
        n_float_pass_1e4=0,
        max_passing_1e4_diff=0.0,
        max_passing_1e4_path="",
        max_overall_diff=0.0,
        max_overall_path="",
        float_exceedances=[],
        n_exact_checks=0,
    )

    def walk(path: str, p_val, i_val) -> None:
        if isinstance(i_val, dict):
            if not isinstance(p_val, dict):
                errs.append(f"{path}: expected dict, got {type(p_val).__name__}")
                return
            if set(p_val.keys()) != set(i_val.keys()):
                missing = sorted(set(i_val.keys()) - set(p_val.keys()))
                extra = sorted(set(p_val.keys()) - set(i_val.keys()))
                errs.append(f"{path}: key mismatch missing={missing} extra={extra}")
            for k in sorted(set(i_val.keys()) & set(p_val.keys())):
                walk(f"{path}.{k}" if path else str(k), p_val[k], i_val[k])
        elif isinstance(i_val, list):
            if not isinstance(p_val, list) or len(p_val) != len(i_val):
                errs.append(f"{path}: list length/type mismatch primary={p_val} indep={i_val}")
                return
            for idx, (pv, iv) in enumerate(zip(p_val, i_val)):
                walk(f"{path}[{idx}]", pv, iv)
        elif isinstance(i_val, bool) or isinstance(i_val, int) or isinstance(i_val, str) or i_val is None:
            stats["n_exact_checks"] += 1
            if type(p_val) is not type(i_val) or p_val != i_val:
                errs.append(f"{path}: exact mismatch primary={p_val!r} indep={i_val!r}")
        elif isinstance(i_val, float):
            if not isinstance(p_val, (int, float)) or isinstance(p_val, bool):
                errs.append(f"{path}: expected float, got {p_val!r}")
                return
            pv_f, iv_f = float(p_val), float(i_val)
            stats["n_float_checks"] += 1
            if not (math.isfinite(pv_f) and math.isfinite(iv_f)):
                errs.append(f"{path}: non-finite float primary={pv_f} indep={iv_f}")
                return
            diff = abs(pv_f - iv_f)
            if diff > stats["max_overall_diff"]:
                stats["max_overall_diff"] = diff
                stats["max_overall_path"] = path
            if diff <= PARITY_TOL:
                stats["n_float_pass_1e4"] += 1
                if diff > stats["max_passing_1e4_diff"]:
                    stats["max_passing_1e4_diff"] = diff
                    stats["max_passing_1e4_path"] = path
            else:
                stats["float_exceedances"].append(dict(path=path, primary=pv_f, indep=iv_f, abs_diff=diff))
                errs.append(f"{path}: diff={diff:.6g} > tol={PARITY_TOL} (primary={pv_f} indep={iv_f})")
        else:
            errs.append(f"{path}: unsupported type {type(i_val).__name__}")

    allowed_root = set(indep.keys()) | {"elapsed_s", "input_mode"}
    if not isinstance(primary, dict):
        return ["root: primary JSON is not a dict"], stats
    missing_root = sorted(set(indep.keys()) - set(primary.keys()))
    extra_root = sorted(set(primary.keys()) - allowed_root)
    if missing_root or extra_root:
        errs.append(f"root: key mismatch missing={missing_root} extra={extra_root}")
    if "elapsed_s" in primary:
        el = primary["elapsed_s"]
        if not isinstance(el, (int, float)) or isinstance(el, bool) or not math.isfinite(float(el)) or float(el) < 0:
            errs.append(f"elapsed_s: invalid runtime value {el!r}")
    if "input_mode" in primary:
        im = primary["input_mode"]
        if im not in ("raw_100khz_slices", "committed_decisive_rows"):
            errs.append(f"input_mode: invalid provenance value {im!r}")
    for top_k in sorted(set(indep.keys()) & set(primary.keys())):
        walk(top_k, primary[top_k], indep[top_k])
    return errs, stats


def summarize_paired_indep(vals: list[float], per_date_map: dict[str, float]) -> dict:
    pv, pm = exact_signflip_mitm(vals)
    return dict(
        n_dates=len(vals),
        mean=float(np.mean(vals)),
        ci95=t_ci95(vals) if len(vals) >= 2 else None,
        p_date=pv,
        p_method=pm,
        n_pos=int(sum(v > 0 for v in vals)),
        n_neg=int(sum(v < 0 for v in vals)),
        per_date=per_date_map,
    )


def summarize_sensitivity_lodo(dd_s: dict[str, dict], dd_l: dict[str, dict], subset_dates: list[str] | None = None) -> dict:
    s_dates = sorted(dd_s.keys()) if subset_dates is None else sorted(d for d in subset_dates if d in dd_s)
    l_dates = sorted(dd_l.keys()) if subset_dates is None else sorted(d for d in subset_dates if d in dd_l)
    both = sorted(set(s_dates) & set(l_dates))
    out: dict = dict(n_short=len(s_dates), n_long=len(l_dates), n_both=len(both), dates_both=both)
    if len(s_dates) >= 2:
        out["dt_sanity_short"] = float(np.mean([auc_rankdata(dd_s[d]["y"], dd_s[d]["dt"]) for d in s_dates]))
    if len(l_dates) >= 2:
        out["dt_sanity_long"] = float(np.mean([auc_rankdata(dd_l[d]["y"], dd_l[d]["dt"]) for d in l_dates]))
    if len(both) < 2:
        return out
    res_m = {}
    for mn in ("M_AMP16", "M_SPEC16", "M_SPEC_WB", "M_SLOPE_WB", "M_RESID_WB", "M_IPI_WB"):
        pd_s, _, _ = run_lodo_irls(dd_s, COLS[mn], s_dates)
        pd_l, _, _ = run_lodo_irls(dd_l, COLS[mn], l_dates)
        drops = [pd_s[d]["auc"] - pd_l[d]["auc"] for d in both]
        p_d, pm = exact_signflip_mitm(drops)
        res_m[mn] = dict(
            auc_short=float(np.mean([pd_s[d]["auc"] for d in both])),
            auc_long=float(np.mean([pd_l[d]["auc"] for d in both])),
            mean_drop=float(np.mean(drops)),
            p_drop=p_d,
            p_method=pm,
            n_decayed=int(sum(v > 0 for v in drops)),
            n_dates=len(both),
        )
    # Also SPEC_WB - SPEC16 on LONG
    pd_wb, _, _ = run_lodo_irls(dd_l, COLS["M_SPEC_WB"], l_dates)
    pd_16, _, _ = run_lodo_irls(dd_l, COLS["M_SPEC16"], l_dates)
    diffs = [pd_wb[d]["auc"] - pd_16[d]["auc"] for d in l_dates]
    p_w, pm_w = exact_signflip_mitm(diffs)
    out["models"] = res_m
    out["wb_minus_spec16_LONG"] = dict(
        mean=float(np.mean(diffs)),
        p_date=p_w,
        p_method=pm_w,
        n_pos=int(sum(v > 0 for v in diffs)),
        n_dates=len(l_dates),
    )
    return out


def eval_cross_buoy_suite(
    records: dict[str, dict],
    lodo_mods: dict[str, dict],
    match_key: str = "partner_matches",
    snap_ipi_diff: bool = False,
) -> tuple[dict, dict, dict, dict, dict, dict]:
    sd_ipi, cd_ipi, sd_bull, cd_bull, sd_tilt, cd_tilt = {}, {}, {}, {}, {}, {}
    cb_partner_info = {"same_depth": {}, "cross_depth": {}}
    cb_dt_chk = {"same_depth": {"SHORT": {}, "LONG": {}}, "cross_depth": {"SHORT": {}, "LONG": {}}}
    cb_sb_chk = {"same_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)}, "cross_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)}}
    cb_cb_chk = {"same_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)}, "cross_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)}}
    partner_sb = {"same_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)}, "cross_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)}}
    rng_cb = np.random.default_rng(SEED)

    for dt in sorted(records.keys()):
        rec = records[dt]
        ref_b = rec["ref_buoy"]
        d_ref = rec["buoys"][ref_b]["array_depth_m"]
        if d_ref is None:
            continue
        cs = rec["sw_clicks"]
        spans = rec["spans"]
        n_cs = len(cs)
        ov_cs = np.zeros(n_cs, dtype=bool)
        if n_cs >= 2:
            ts_a = np.array([c["t"] for c in cs], dtype=np.float64)
            ws_a = np.array([c["whale"] for c in cs], dtype=np.int64)
            taus_a = np.stack([c["tau"] for c in cs], axis=0)
            for i in range(n_cs):
                lo = int(np.searchsorted(ts_a, ts_a[i] - 10.0, "left"))
                hi = int(np.searchsorted(ts_a, ts_a[i] + 10.0, "right"))
                for j in range(lo, hi):
                    if ws_a[j] != ws_a[i] and float(np.linalg.norm(taus_a[i] - taus_a[j])) >= 0.080:
                        ov_cs[i] = True
                        break
        best_sd, best_cd = None, None
        for ob in rec["other_buoys"]:
            d_ob = rec["buoys"][ob]["array_depth_m"]
            pm = rec[match_key][ob]
            if d_ob is None or len(pm) < 30:
                continue
            delta_d = abs(d_ob - d_ref)
            if delta_d <= 3.0 and (best_sd is None or len(pm) > len(rec[match_key][best_sd])):
                best_sd = ob
            if delta_d >= 5.0 and (best_cd is None or len(pm) > len(rec[match_key][best_cd])):
                best_cd = ob

        for tag, ob in (("same_depth", best_sd), ("cross_depth", best_cd)):
            if ob is None:
                continue
            pm = rec[match_key][ob]
            cb_partner_info[tag][dt] = dict(
                ref_buoy=ref_b,
                ref_depth_m=d_ref,
                partner_buoy=ob,
                partner_depth_m=rec["buoys"][ob]["array_depth_m"],
                n_matched_clicks=len(pm),
            )
            r_i = float(spearmanr([cs[i]["ipi_2_9"] for i, _ in pm], [po["ipi_2_9"] for _, po in pm]).statistic)
            r_b = float(spearmanr([cs[i]["ipi_bull"] for i, _ in pm], [po["ipi_bull"] for _, po in pm]).statistic)
            r_t = float(spearmanr([cs[i]["hf_tilt"] for i, _ in pm], [po["hf_tilt"] for _, po in pm]).statistic)
            if tag == "same_depth":
                if math.isfinite(r_i): sd_ipi[dt] = r_i
                if math.isfinite(r_b): sd_bull[dt] = r_b
                if math.isfinite(r_t): sd_tilt[dt] = r_t
            else:
                if math.isfinite(r_i): cd_ipi[dt] = r_i
                if math.isfinite(r_b): cd_bull[dt] = r_b
                if math.isfinite(r_t): cd_tilt[dt] = r_t
            pm_s = sorted((z for z in pm if ov_cs[z[0]]), key=lambda z: cs[z[0]]["t"])
            if len(pm_s) < 20:
                continue
            ts_m = np.array([cs[i]["t"] for i, _ in pm_s], dtype=np.float64)
            ws_m = np.array([cs[i]["whale"] for i, _ in pm_s], dtype=np.int64)
            taus_m = np.stack([cs[i]["tau"] for i, _ in pm_s], axis=0)
            for rname, dmin, dmax, bw in (("SHORT", 0.05, 2.50, 0.25), ("LONG", 20.0, 60.0, 2.0)):
                if dt not in lodo_mods[rname].get("M_AMP16", {}):
                    continue
                pi, ni = [], []
                for ak in range(len(pm_s)):
                    lo = int(np.searchsorted(ts_m, ts_m[ak] + dmin, "left"))
                    hi = int(np.searchsorted(ts_m, ts_m[ak] + dmax, "right"))
                    for bk in range(lo, hi):
                        if ws_m[bk] == ws_m[ak]:
                            pi.append((ak, bk))
                        elif float(np.linalg.norm(taus_m[ak] - taus_m[bk])) >= 0.080:
                            sa, sb = spans[int(ws_m[ak])], spans[int(ws_m[bk])]
                            if min(sa[1], sb[1]) >= max(sa[0], sb[0]):
                                ni.append((ak, bk))
                if len(pi) < MIN_PAIRS or len(ni) < MIN_PAIRS:
                    continue
                if len(pi) > PRECAP:
                    pi = [pi[k] for k in rng_cb.choice(len(pi), PRECAP, replace=False)]
                if len(ni) > PRECAP:
                    ni = [ni[k] for k in rng_cb.choice(len(ni), PRECAP, replace=False)]
                pb_m: dict[int, list[int]] = defaultdict(list)
                nb_m: dict[int, list[int]] = defaultdict(list)
                for k, (ak, bk) in enumerate(pi):
                    pb_m[int((ts_m[bk] - ts_m[ak]) // bw)].append(k)
                for k, (ak, bk) in enumerate(ni):
                    nb_m[int((ts_m[bk] - ts_m[ak]) // bw)].append(k)
                mpi, mni = [], []
                for bk in sorted(set(pb_m) & set(nb_m)):
                    cnt = min(len(pb_m[bk]), len(nb_m[bk]))
                    mpi.extend(rng_cb.choice(pb_m[bk], cnt, replace=False).tolist())
                    mni.extend(rng_cb.choice(nb_m[bk], cnt, replace=False).tolist())
                if len(mpi) < MIN_PAIRS:
                    continue
                if len(mpi) > MAX_PAIRS:
                    sel = rng_cb.choice(len(mpi), MAX_PAIRS, replace=False)
                    mpi, mni = [mpi[k] for k in sel], [mni[k] for k in sel]
                pairs_m = [pi[k] for k in mpi] + [ni[k] for k in mni]
                y_m = np.array([1] * len(mpi) + [0] * len(mni), dtype=np.int64)
                cb_dt_chk[tag][rname][dt] = auc_rankdata(y_m, np.array([ts_m[bk] - ts_m[ak] for ak, bk in pairs_m], dtype=np.float64))
                X_sb = np.vstack([pair_vec(cs[pm_s[ak][0]], cs[pm_s[bk][0]], snap_ipi_diff=snap_ipi_diff) for ak, bk in pairs_m])
                X_cb = np.vstack([pair_vec(cs[pm_s[ak][0]], pm_s[bk][1], snap_ipi_diff=snap_ipi_diff) for ak, bk in pairs_m])
                X_pt = np.vstack([pair_vec(pm_s[ak][1], pm_s[bk][1], snap_ipi_diff=snap_ipi_diff) for ak, bk in pairs_m])
                for mn, cols in COLS.items():
                    mod = lodo_mods[rname][mn][dt]
                    cb_sb_chk[tag][rname][mn][dt] = auc_rankdata(y_m, pred_newton(X_sb[:, cols], mod))
                    cb_cb_chk[tag][rname][mn][dt] = auc_rankdata(y_m, pred_newton(X_cb[:, cols], mod))
                    partner_sb[tag][rname][mn][dt] = auc_rankdata(y_m, pred_newton(X_pt[:, cols], mod))

    cb_summary = {}
    for tag in ("same_depth", "cross_depth"):
        cb_summary[tag] = {"partner_info": cb_partner_info[tag]}
        for rname in ("SHORT", "LONG"):
            dts_r = cb_dt_chk[tag][rname]
            cb_summary[tag][rname] = {
                "dt_sanity_auc_mean": float(np.mean(list(dts_r.values()))) if dts_r else None,
                "models": {},
            }
            for mn in COLS:
                dsb = dict(cb_sb_chk[tag][rname][mn])
                dcb = dict(cb_cb_chk[tag][rname][mn])
                ds = sorted(dcb.keys())
                cb_summary[tag][rname]["models"][mn] = dict(
                    n_dates=len(ds),
                    same_buoy_mean_auc=float(np.mean([dsb[d] for d in ds])) if ds else None,
                    cross_buoy_mean_auc=float(np.mean([dcb[d] for d in ds])) if ds else None,
                    per_date_same_buoy=dsb,
                    per_date_cross_buoy=dcb,
                )

    sh_ipi = sorted(set(sd_ipi) & set(cd_ipi))
    h4_corr_diff = (
        summarize_paired_indep([sd_ipi[d] - cd_ipi[d] for d in sh_ipi], {d: sd_ipi[d] - cd_ipi[d] for d in sh_ipi})
        if len(sh_ipi) >= 2
        else dict(n_dates=len(sh_ipi))
    )
    h4_drops = {}
    for tag in ("same_depth", "cross_depth"):
        sbs = cb_sb_chk[tag]["SHORT"]["M_IPI_WB"]
        cbl = cb_cb_chk[tag]["LONG"]["M_IPI_WB"]
        ds_h = sorted(set(sbs) & set(cbl))
        h4_drops[tag] = (
            summarize_paired_indep([sbs[d] - cbl[d] for d in ds_h], {d: sbs[d] - cbl[d] for d in ds_h})
            if len(ds_h) >= 2
            else dict(n_dates=len(ds_h))
        )
    h4_pass = bool(
        h4_corr_diff.get("n_dates", 0) >= 2
        and h4_corr_diff.get("mean", -1.0) > 0.0
        and h4_corr_diff.get("p_date", 1.0) < 0.05
        and h4_drops["cross_depth"].get("n_dates", 0) >= 2
        and h4_drops["cross_depth"].get("mean", -1.0) >= 0.08
        and h4_drops["cross_depth"].get("p_date", 1.0) < 0.05
    )
    h4_out = dict(
        same_depth_ipi_corr=dict(n_dates=len(sd_ipi), mean=float(np.mean(list(sd_ipi.values()))) if sd_ipi else None, per_date=sd_ipi),
        cross_depth_ipi_corr=dict(n_dates=len(cd_ipi), mean=float(np.mean(list(cd_ipi.values()))) if cd_ipi else None, per_date=cd_ipi),
        same_minus_cross_depth_ipi_corr=h4_corr_diff,
        same_depth_bull_corr=dict(n_dates=len(sd_bull), mean=float(np.mean(list(sd_bull.values()))) if sd_bull else None, per_date=sd_bull),
        cross_depth_bull_corr=dict(n_dates=len(cd_bull), mean=float(np.mean(list(cd_bull.values()))) if cd_bull else None, per_date=cd_bull),
        same_depth_tilt_corr=dict(n_dates=len(sd_tilt), mean=float(np.mean(list(sd_tilt.values()))) if sd_tilt else None, per_date=sd_tilt),
        cross_depth_tilt_corr=dict(n_dates=len(cd_tilt), mean=float(np.mean(list(cd_tilt.values()))) if cd_tilt else None, per_date=cd_tilt),
        ipi_same_short_minus_cross_long=h4_drops,
        verdict="PASS_H4_IPI_DEPTH_TRAP" if h4_pass else "FAIL_OR_UNDERPOWERED",
    )
    return cb_summary, h4_out, cb_sb_chk, cb_cb_chk, partner_sb, cb_partner_info


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--s09-dir", type=pathlib.Path)
    ap.add_argument("--sha256", type=pathlib.Path)
    ap.add_argument("--from-rows", type=pathlib.Path)
    ap.add_argument("--primary-json", type=pathlib.Path)
    ap.add_argument("--out-json", type=pathlib.Path)
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return
    if args.from_rows:
        if args.s09_dir or args.sha256:
            raise SystemExit("--from-rows cannot be combined with --s09-dir or --sha256.")
        if not (args.primary_json and args.out_json):
            raise SystemExit("Provide --from-rows, --primary-json, --out-json (or --selftest).")
    elif not (args.s09_dir and args.sha256 and args.primary_json and args.out_json):
        raise SystemExit("Provide (--s09-dir and --sha256) or --from-rows, plus --primary-json and --out-json (or --selftest).")

    t0 = time.time()
    primary = json.loads(args.primary_json.read_text())
    records = {}
    date_summary_indep = {}
    if args.from_rows:
        input_mode = "committed_decisive_rows"
        n_pinned, records = load_records_from_rows_indep(args.from_rows)
        for dt, rec in sorted(records.items()):
            date_summary_indep[dt] = dict(
                ref_buoy=rec["ref_buoy"],
                other_buoys=rec["other_buoys"],
                ref_depth_m=rec["buoys"][rec["ref_buoy"]]["array_depth_m"],
                other_depths_m={b: rec["buoys"][b]["array_depth_m"] for b in rec["other_buoys"]},
                n_coh=rec["n_coh"],
                n_sw_tracks=rec["n_sw_tracks"],
                n_sw_clicks=rec["n_sw_clicks"],
                n_4buoy_localized_tracks=len(rec["track_range_m"]),
            )
    else:
        input_mode = "raw_100khz_slices"
        n_pinned, pinned_dates = verify_manifest(args.s09_dir, args.sha256)
        sos_det = iirfilter(4, [2000.0 / (0.5 * FS), 20000.0 / (0.5 * FS)], btype="bandpass", ftype="butter", output="sos")
        sos_16 = iirfilter(4, [2000.0 / (0.5 * FS), 7500.0 / (0.5 * FS)], btype="bandpass", ftype="butter", output="sos")
        sos_wb = iirfilter(4, [2000.0 / (0.5 * FS), 45000.0 / (0.5 * FS)], btype="bandpass", ftype="butter", output="sos")

        # Strict manifest-date pinning and dev-date exclusion
        date_dirs = [args.s09_dir / dt for dt in pinned_dates if dt != "2023-12-15"]
        for d_dir in date_dirs:
            if not (d_dir / "meta.json").exists():
                raise FileNotFoundError(f"Missing meta.json for pinned date: {d_dir}")
            rec = process_date_indep(d_dir, sos_det, sos_16, sos_wb)
            dt = rec["date"]
            if dt == "2023-12-15":
                raise RuntimeError(f"Development date 2023-12-15 found in {d_dir}/meta.json")
            if dt != d_dir.name or dt in records:
                raise RuntimeError(f"Invalid or duplicate date {dt!r} in {d_dir.name!r}")
            records[dt] = rec
            date_summary_indep[dt] = dict(
                ref_buoy=rec["ref_buoy"],
                other_buoys=rec["other_buoys"],
                ref_depth_m=rec["buoys"][rec["ref_buoy"]]["array_depth_m"],
                other_depths_m={b: rec["buoys"][b]["array_depth_m"] for b in rec["other_buoys"]},
                n_coh=rec["n_coh"],
                n_sw_tracks=rec["n_sw_tracks"],
                n_sw_clicks=rec["n_sw_clicks"],
                n_4buoy_localized_tracks=len(rec["track_range_m"]),
            )

    dd_s = build_regime_indep(records, 0.05, 2.50, 0.25)
    dd_m = build_regime_indep(records, 5.0, 20.0, 2.0)
    dd_l = build_regime_indep(records, 20.0, 60.0, 2.0)

    # 1. Build completely independent full primary schema (zero reads of primary JSON)
    regimes_indep = {}
    lodo_res, lodo_mods, lodo_probs = {}, {}, {}
    for rname, dd in (("SHORT", dd_s), ("MEDIUM", dd_m), ("LONG", dd_l)):
        dates = sorted(dd.keys())
        dt_pd = {d: auc_rankdata(dd[d]["y"], dd[d]["dt"]) for d in dates}
        dt_m = float(np.mean(list(dt_pd.values()))) if dates else None
        r_blk = dict(n_dates=len(dates), dates=dates, dt_sanity_auc_mean=dt_m, dt_sanity_per_date=dt_pd, lodo={})
        lodo_res[rname], lodo_mods[rname], lodo_probs[rname] = {}, {}, {}
        if len(dates) >= 2:
            for mn, cols in COLS.items():
                pd, mods, probs = run_lodo_irls(dd, cols, dates)
                lodo_res[rname][mn] = pd
                lodo_mods[rname][mn] = mods
                lodo_probs[rname][mn] = probs
                bers = [pd[d]["ber"] for d in dates]
                aucs = [pd[d]["auc"] for d in dates]
                r_blk["lodo"][mn] = dict(
                    mean_ber=float(np.mean(bers)),
                    ci95_ber=t_ci95(bers),
                    mean_auc=float(np.mean(aucs)),
                    ci95_auc=t_ci95(aucs),
                    per_date=pd,
                )
        regimes_indep[rname] = r_blk

    both_sl = sorted(set(dd_s) & set(dd_l))
    dt_s_ok = regimes_indep["SHORT"]["dt_sanity_auc_mean"] is not None and 0.48 <= regimes_indep["SHORT"]["dt_sanity_auc_mean"] <= 0.52
    dt_l_ok = regimes_indep["LONG"]["dt_sanity_auc_mean"] is not None and 0.48 <= regimes_indep["LONG"]["dt_sanity_auc_mean"] <= 0.52
    h1_models = {}
    if len(both_sl) >= 2:
        for mn in COLS:
            sh_pd = lodo_res["SHORT"][mn]
            lg_pd = lodo_res["LONG"][mn]
            drops_map = {d: sh_pd[d]["auc"] - lg_pd[d]["auc"] for d in both_sl}
            rises_map = {d: lg_pd[d]["ber"] - sh_pd[d]["ber"] for d in both_sl}
            drops = [drops_map[d] for d in both_sl]
            rises = [rises_map[d] for d in both_sl]
            p_a, pm = exact_signflip_mitm(drops)
            p_b, _ = exact_signflip_mitm(rises)
            m_drop = float(np.mean(drops))
            passed_mod = bool(len(both_sl) >= 8 and dt_s_ok and dt_l_ok and m_drop >= 0.08 and p_a < 0.05)
            h1_models[mn] = dict(
                n_dates=len(both_sl),
                auc_short=float(np.mean([sh_pd[d]["auc"] for d in both_sl])),
                auc_long=float(np.mean([lg_pd[d]["auc"] for d in both_sl])),
                mean_auc_drop=m_drop,
                ci95_auc_drop=t_ci95(drops),
                p_auc=p_a,
                p_method=pm,
                n_decayed=int(sum(v > 0 for v in drops)),
                ber_short=float(np.mean([sh_pd[d]["ber"] for d in both_sl])),
                ber_long=float(np.mean([lg_pd[d]["ber"] for d in both_sl])),
                mean_ber_rise=float(np.mean(rises)),
                p_ber=p_b,
                per_date_auc_drop=drops_map,
                passed_model_gate=passed_mod,
            )
    h1_v = "PASS_H1_TRANSFER" if (h1_models.get("M_AMP16", {}).get("passed_model_gate") and h1_models.get("M_SPEC16", {}).get("passed_model_gate")) else "FAIL_OR_UNDERPOWERED"

    lg_dates = sorted(dd_l.keys())
    h2_indep = {}
    if len(lg_dates) >= 2:
        wb_pd, s16_pd = lodo_res["LONG"]["M_SPEC_WB"], lodo_res["LONG"]["M_SPEC16"]
        sl_pd, rs_pd = lodo_res["LONG"]["M_SLOPE_WB"], lodo_res["LONG"]["M_RESID_WB"]
        d_wb16 = {d: wb_pd[d]["auc"] - s16_pd[d]["auc"] for d in lg_dates}
        d_wbsl = {d: wb_pd[d]["auc"] - sl_pd[d]["auc"] for d in lg_dates}
        d_slrs = {d: sl_pd[d]["auc"] - rs_pd[d]["auc"] for d in lg_dates}
        s_wb16 = summarize_paired_indep([d_wb16[d] for d in lg_dates], d_wb16)
        s_wbsl = summarize_paired_indep([d_wbsl[d] for d in lg_dates], d_wbsl)
        s_slrs = summarize_paired_indep([d_slrs[d] for d in lg_dates], d_slrs)
        h2_pass = bool(len(lg_dates) >= 8 and s_wb16["mean"] >= 0.05 and s_wb16["p_date"] < 0.05)
        h2_indep = dict(
            wb_minus_spec16_LONG=s_wb16,
            wb_minus_slope_LONG=s_wbsl,
            slope_minus_resid_LONG=s_slrs,
            verdict="PASS_H2_WIDEBAND_GAIN" if h2_pass else "FAIL_OR_UNDERPOWERED",
        )

    h3a_tilt, h3a_pk, h3a_counts = {}, {}, {}
    for dt, rec in sorted(records.items()):
        rmap = rec["track_range_m"]
        if len(rmap) >= 4:
            wids = sorted(rmap.keys())
            rt = float(spearmanr([rmap[w] for w in wids], [rec["track_meta"][w]["med_hf_tilt"] for w in wids]).statistic)
            rp = float(spearmanr([rmap[w] for w in wids], [rec["track_meta"][w]["med_pk16"] for w in wids]).statistic)
            if math.isfinite(rt) and math.isfinite(rp):
                h3a_tilt[dt], h3a_pk[dt], h3a_counts[dt] = rt, rp, len(wids)
    h3a_tilt_sum = summarize_paired_indep(list(h3a_tilt.values()), h3a_tilt) if len(h3a_tilt) >= 2 else dict(n_dates=len(h3a_tilt), per_date=h3a_tilt)
    h3a_pk_sum = summarize_paired_indep(list(h3a_pk.values()), h3a_pk) if len(h3a_pk) >= 2 else dict(n_dates=len(h3a_pk), per_date=h3a_pk)
    h3a_pass = bool(h3a_tilt_sum.get("n_dates", 0) >= 2 and h3a_tilt_sum.get("mean", 1.0) < 0.0 and h3a_tilt_sum.get("p_date", 1.0) < 0.05)
    h3a_indep = dict(
        n_dates=len(h3a_tilt),
        tracks_per_date=h3a_counts,
        spearman_r_vs_hf_tilt=h3a_tilt_sum,
        spearman_r_vs_pk16=h3a_pk_sum,
        verdict="PASS_H3a_RANGE_SLOPE_LINK" if h3a_pass else "FAIL_OR_UNDERPOWERED",
    )

    h3b_indep = {}
    for mn in COLS:
        na, fa, ndt, fdt = {}, {}, {}, {}
        for dt in lg_dates:
            rmap = records[dt]["track_range_m"]
            if len(rmap) < 2:
                continue
            y_d, dt_d, p_d, wp = dd_l[dt]["y"], dd_l[dt]["dt"], lodo_probs["LONG"][mn][dt], dd_l[dt]["wh_pairs"]
            pos_idx = [k for k in range(len(y_d)) if y_d[k] == 1 and wp[k][0] in rmap]
            near_neg = [k for k in range(len(y_d)) if y_d[k] == 0 and wp[k][0] in rmap and wp[k][1] in rmap and abs(rmap[wp[k][0]] - rmap[wp[k][1]]) <= 400.0]
            far_neg = [k for k in range(len(y_d)) if y_d[k] == 0 and wp[k][0] in rmap and wp[k][1] in rmap and abs(rmap[wp[k][0]] - rmap[wp[k][1]]) >= 800.0]
            if len(pos_idx) >= 20 and len(near_neg) >= 20:
                sel = pos_idx + near_neg
                na[dt], ndt[dt] = auc_rankdata(y_d[sel], p_d[sel]), auc_rankdata(y_d[sel], dt_d[sel])
            if len(pos_idx) >= 20 and len(far_neg) >= 20:
                sel = pos_idx + far_neg
                fa[dt], fdt[dt] = auc_rankdata(y_d[sel], p_d[sel]), auc_rankdata(y_d[sel], dt_d[sel])
        sh_nf = sorted(set(na) & set(fa))
        h3b_indep[mn] = dict(
            near_le_400m=dict(n_dates=len(na), mean_auc=float(np.mean(list(na.values()))) if na else None, dt_sanity_mean=float(np.mean(list(ndt.values()))) if ndt else None, per_date=na),
            far_ge_800m=dict(n_dates=len(fa), mean_auc=float(np.mean(list(fa.values()))) if fa else None, dt_sanity_mean=float(np.mean(list(fdt.values()))) if fdt else None, per_date=fa),
            far_minus_near_paired=summarize_paired_indep([fa[d] - na[d] for d in sh_nf], {d: fa[d] - na[d] for d in sh_nf}) if len(sh_nf) >= 2 else dict(n_dates=len(sh_nf)),
        )

    h3c_indep, h4_indep, cb_sb_chk, cb_cb_chk, s7_partner_sb, cb_partner_info = eval_cross_buoy_suite(records, lodo_mods, "partner_matches")

    indep_full = dict(
        source="S09 WhaleSonic (100 kHz, 19 blind dates; dev date 2023-12-15 strictly excluded)",
        plan_commit="304c3147b",
        date_summary=date_summary_indep,
        regimes=regimes_indep,
        H1_transfer=dict(models=h1_models, verdict=h1_v),
        H2_wideband_gain=h2_indep,
        H3_absorption_vs_voice=dict(
            H3a_range_vs_hf_tilt=h3a_indep,
            H3b_range_matched_LONG=h3b_indep,
            H3c_cross_buoy_attribution=h3c_indep,
        ),
        H4_ipi_depth_trap=h4_indep,
    )
    parity_errors, parity_stats = validate_primary_json(primary, indep_full)

    # 2. True leave-one-date-out refit deletion ranges (primary S->L decay + H2 LONG wideband gain)
    lodo_del_ranges: dict[str, dict] = {}
    if len(both_sl) >= 3:
        for mn in ("M_AMP16", "M_SPEC16", "M_SPEC_WB", "M_SLOPE_WB", "M_RESID_WB", "M_IPI_WB"):
            vals = []
            for drop_d in both_sl:
                sub_s = [d for d in sorted(dd_s) if d != drop_d]
                sub_l = [d for d in sorted(dd_l) if d != drop_d]
                sub_b = [d for d in both_sl if d != drop_d]
                pds, _, _ = run_lodo_irls(dd_s, COLS[mn], sub_s)
                pdl, _, _ = run_lodo_irls(dd_l, COLS[mn], sub_l)
                vals.append(float(np.mean([pds[d]["auc"] - pdl[d]["auc"] for d in sub_b])))
            lodo_del_ranges[f"drop_{mn}"] = dict(min=min(vals), max=max(vals))
    if len(lg_dates) >= 3:
        vals_w = []
        for drop_d in lg_dates:
            sub_l = [d for d in lg_dates if d != drop_d]
            pwb, _, _ = run_lodo_irls(dd_l, COLS["M_SPEC_WB"], sub_l)
            p16, _, _ = run_lodo_irls(dd_l, COLS["M_SPEC16"], sub_l)
            vals_w.append(float(np.mean([pwb[d]["auc"] - p16[d]["auc"] for d in sub_l])))
        lodo_del_ranges["H2_wb_minus_spec16_LONG"] = dict(min=min(vals_w), max=max(vals_w))

    # 3. Pre-planned Sensitivities (S1..S8)
    # S1: Unmatched SHORT (match_dt=False)
    dd_s_unm = build_regime_indep(records, 0.05, 2.50, 0.25, match_dt=False)
    s1_unmatched_short = summarize_sensitivity_lodo(dd_s_unm, dd_l)

    # S2: Strict both-endpoints-active overlap
    dd_s_st = build_regime_indep(records, 0.05, 2.50, 0.25, strict_both_endpoints=True)
    dd_l_st = build_regime_indep(records, 20.0, 60.0, 2.0, strict_both_endpoints=True)
    s2_strict_both = summarize_sensitivity_lodo(dd_s_st, dd_l_st)

    # S3: Frozen SHORT model evaluated unchanged on SHORT, MEDIUM, LONG
    s3_frozen = {}
    all_three = sorted(set(dd_s) & set(dd_m) & set(dd_l))
    if len(both_sl) >= 2:
        for mn, cols in COLS.items():
            # Fit LODO models on SHORT (all dd_s dates), apply unchanged to dd_s, dd_m, dd_l
            sh_aucs, md_aucs, lg_aucs = {}, {}, {}
            for d in both_sl:
                mod = lodo_mods["SHORT"][mn][d]
                sh_aucs[d] = auc_rankdata(dd_s[d]["y"], pred_newton(dd_s[d]["X"][:, cols], mod))
                lg_aucs[d] = auc_rankdata(dd_l[d]["y"], pred_newton(dd_l[d]["X"][:, cols], mod))
                if d in dd_m:
                    md_aucs[d] = auc_rankdata(dd_m[d]["y"], pred_newton(dd_m[d]["X"][:, cols], mod))
            drops = [sh_aucs[d] - lg_aucs[d] for d in both_sl]
            p_d, pm = exact_signflip_mitm(drops)
            s3_frozen[mn] = dict(
                n_dates=len(both_sl),
                auc_short=float(np.mean([sh_aucs[d] for d in both_sl])),
                auc_medium=float(np.mean([md_aucs[d] for d in all_three])) if all_three else None,
                auc_long=float(np.mean([lg_aucs[d] for d in both_sl])),
                mean_drop=float(np.mean(drops)),
                p_drop=p_d,
                p_method=pm,
                n_decayed=int(sum(v > 0 for v in drops)),
            )

    # S4: Per-date RNG re-seeding
    dd_s_pd = build_regime_indep(records, 0.05, 2.50, 0.25, per_date_seed=True)
    dd_l_pd = build_regime_indep(records, 20.0, 60.0, 2.0, per_date_seed=True)
    s4_per_date_rng = summarize_sensitivity_lodo(dd_s_pd, dd_l_pd)

    # S5: Drop < 24 h adjacent dates as listed in frozen plan (2023-12-19, 2024-01-05)
    keep_non_adj = [d for d in sorted(records.keys()) if d not in ADJACENT_DROP_DATES]
    s5_drop_adj = summarize_sensitivity_lodo(dd_s, dd_l, subset_dates=keep_non_adj)

    # S5b: Drop ALL < 24 h adjacent later dates (also 2023-12-01, which is 21h44m22s after 2023-11-30)
    keep_all_ge24 = [d for d in sorted(records.keys()) if d not in ALL_LT24H_DROP_DATES]
    s5b_drop_all_lt24h = summarize_sensitivity_lodo(dd_s, dd_l, subset_dates=keep_all_ge24)

    # S6: Non-T-1030 fresh date subset (held-out full-LODO scores + standalone LODO)
    non_t1030_sl = [d for d in both_sl if d in NON_T1030_DATES]
    non_t1030_l = [d for d in lg_dates if d in NON_T1030_DATES]
    s6_non_t1030 = dict(
        dates_sl=non_t1030_sl,
        dates_long=non_t1030_l,
        heldout_full_lodo={
            mn: dict(
                auc_short=float(np.mean([lodo_res["SHORT"][mn][d]["auc"] for d in non_t1030_sl])) if non_t1030_sl else None,
                auc_long=float(np.mean([lodo_res["LONG"][mn][d]["auc"] for d in non_t1030_sl])) if non_t1030_sl else None,
                mean_drop=float(np.mean([lodo_res["SHORT"][mn][d]["auc"] - lodo_res["LONG"][mn][d]["auc"] for d in non_t1030_sl])) if non_t1030_sl else None,
            )
            for mn in COLS
        },
        standalone_lodo=summarize_sensitivity_lodo(dd_s, dd_l, subset_dates=sorted(NON_T1030_DATES)),
    )

    # S7 summary (computed on exact same matched active-overlap pairs above!)
    s7_summary = {}
    for tag in ("same_depth", "cross_depth"):
        s7_summary[tag] = {}
        for rname in ("SHORT", "LONG"):
            s7_summary[tag][rname] = {
                mn: dict(
                    n_dates=len(s7_partner_sb[tag][rname][mn]),
                    mean_auc=float(np.mean(list(s7_partner_sb[tag][rname][mn].values()))) if s7_partner_sb[tag][rname][mn] else None,
                    per_date=s7_partner_sb[tag][rname][mn],
                )
                for mn in COLS
            }

    # S8: Shifted-buoy +5.0 s decoy negative control for 4-buoy 3D multilateration
    real_3d_total = sum(len(rec["track_range_m"]) for rec in records.values())
    z_bound_total = sum(rec["z_bound_hits"] for rec in records.values())
    decoy_3d_total = sum(len(rec["decoy_range_m"]) for rec in records.values())
    s8_decoy = dict(
        shift_s=5.0,
        real_4buoy_localized_tracks_total=real_3d_total,
        real_z_bound_hits_ge_minus5p01m=z_bound_total,
        decoy_4buoy_localized_tracks_total=decoy_3d_total,
        per_date={
            dt: dict(real=len(rec["track_range_m"]), z_bound_hits=rec["z_bound_hits"], decoy=len(rec["decoy_range_m"]))
            for dt, rec in sorted(records.items())
        },
    )

    # S9: Strict literal-plan mode +/-8 ms matching (clipped to baseline/c + 5 ms) + unique 1-to-1 partner clicks
    s9_h3c, s9_h4, _, _, _, _ = eval_cross_buoy_suite(records, lodo_mods, "strict_matches")
    prim_assign_total = sum(v["n_assignments"] for rec in records.values() for v in rec["conflict_stats"].values())
    prim_peaks_total = sum(v["n_multi_track_peaks"] for rec in records.values() for v in rec["conflict_stats"].values())
    prim_conflict_total = sum(v["n_multi_track_conflicts"] for rec in records.values() for v in rec["conflict_stats"].values())
    strict_assign_total = sum(len(v) for rec in records.values() for v in rec["strict_matches"].values())
    strict_3d_total = sum(len(rec["strict_range_m"]) for rec in records.values())
    s9_h3a_tilt = {}
    for dt, rec in sorted(records.items()):
        rm = rec["strict_range_m"]
        if len(rm) >= 4:
            wids = sorted(rm.keys())
            rt = float(spearmanr([rm[w] for w in wids], [rec["track_meta"][w]["med_hf_tilt"] for w in wids]).statistic)
            if math.isfinite(rt):
                s9_h3a_tilt[dt] = rt
    s9_strict_mode = dict(
        primary_assignments_total=prim_assign_total,
        primary_multi_track_peaks_total=prim_peaks_total,
        primary_multi_track_conflicts_total=prim_conflict_total,
        primary_conflicts_by_date_buoy={
            dt: {ob: cs_v for ob, cs_v in rec["conflict_stats"].items() if cs_v["n_multi_track_conflicts"] > 0}
            for dt, rec in sorted(records.items())
            if any(cs_v["n_multi_track_conflicts"] > 0 for cs_v in rec["conflict_stats"].values())
        },
        strict_mode_1to1_assignments_total=strict_assign_total,
        strict_mode_4buoy_3d_tracks_total=strict_3d_total,
        strict_mode_H3a_tilt=summarize_paired_indep(list(s9_h3a_tilt.values()), s9_h3a_tilt) if len(s9_h3a_tilt) >= 2 else dict(n_dates=len(s9_h3a_tilt), per_date=s9_h3a_tilt),
        strict_mode_H4_corr_diff=s9_h4["same_minus_cross_depth_ipi_corr"],
        strict_mode_H4_drop_cross_depth=s9_h4["ipi_same_short_minus_cross_long"]["cross_depth"],
        strict_mode_H3c_LONG_cross_buoy={
            tag: {mn: s9_h3c[tag]["LONG"]["models"][mn]["cross_buoy_mean_auc"] for mn in COLS}
            for tag in ("same_depth", "cross_depth")
        },
    )

    # S10: Post-review labelled constant-delay multipath screen (`check_multipath_link`, T-1435/T-1858 parity)
    # Uses per_date_seed=True (matching S4) so excluding a track pair on one date never perturbs unaffected dates' RNG streams.
    mp_adeon, fl_adeon, n_tot_pairs = find_multipath_pairs_by_date(records, dt_min=0.025, dt_max=1.15, n_bins=115)
    mp_ext, fl_ext, _ = find_multipath_pairs_by_date(records, dt_min=0.015, dt_max=1.50, n_bins=150)
    mp_union = {dt: (mp_adeon.get(dt, set()) | mp_ext.get(dt, set())) for dt in records}
    s10_multipath = dict(
        total_track_pairs_screened=n_tot_pairs,
        per_date_seed=True,
        baseline_for_delta="S4_per_date_rng",
    )
    for mp_label, mp_map, fl_list in (
        ("adeon_exact_0p025_1p15s", mp_adeon, fl_adeon),
        ("s09_extended_0p015_1p50s", mp_ext, fl_ext),
        ("union_screen", mp_union, None),
    ):
        dd_s_mp = build_regime_indep(records, 0.05, 2.50, 0.25, per_date_seed=True, mp_by_date=mp_map)
        dd_l_mp = build_regime_indep(records, 20.0, 60.0, 2.0, per_date_seed=True, mp_by_date=mp_map)
        entry = summarize_sensitivity_lodo(dd_s_mp, dd_l_mp)
        entry["n_flagged_track_pairs"] = sum(len(v) // 2 for v in mp_map.values())
        entry["delta_vs_S4_mean_drop"] = {
            mn: entry["models"][mn]["mean_drop"] - s4_per_date_rng["models"][mn]["mean_drop"]
            for mn in ("M_AMP16", "M_SPEC16", "M_SPEC_WB", "M_SLOPE_WB", "M_RESID_WB", "M_IPI_WB")
        }
        if fl_list is not None:
            entry["flagged_pairs"] = fl_list
        s10_multipath[mp_label] = entry

    # Post-hoc diagnostics (explicitly labeled post-hoc; zero effect on frozen primary verdicts)
    # P1: Univariate -L2(2-42 kHz) and LODO weights on 2023-12-03
    p1_univar_wb_l2_long = {dt: auc_rankdata(dd_l[dt]["y"], -dd_l[dt]["X"][:, COLS["M_SPEC_WB"][0]]) for dt in lg_dates}
    p1_univar_wb_l2_short = {dt: auc_rankdata(dd_s[dt]["y"], -dd_s[dt]["X"][:, COLS["M_SPEC_WB"][0]]) for dt in both_sl}
    p1_l2_drops = [p1_univar_wb_l2_short[d] - p1_univar_wb_l2_long[d] for d in both_sl]
    p1_l2_p, _ = exact_signflip_mitm(p1_l2_drops)
    p1_l2_vs_spec16 = [p1_univar_wb_l2_long[d] - lodo_res["LONG"]["M_SPEC16"][d]["auc"] for d in lg_dates]
    p1_l2_vs_spec16_p, _ = exact_signflip_mitm(p1_l2_vs_spec16)
    p1_1203_weights = {}
    if "2023-12-03" in lodo_mods["LONG"].get("M_SPEC_WB", {}):
        ml03 = lodo_mods["LONG"]["M_SPEC_WB"]["2023-12-03"]
        ms03 = lodo_mods["SHORT"]["M_SPEC_WB"]["2023-12-03"]
        p1_1203_weights = dict(
            long_lodo_w=[float(x) for x in ml03["w"]],
            long_lodo_b=float(ml03["b"]),
            short_lodo_w=[float(x) for x in ms03["w"]],
            short_lodo_b=float(ms03["b"]),
            long_with_short_model_auc=auc_rankdata(
                dd_l["2023-12-03"]["y"],
                pred_newton(dd_l["2023-12-03"]["X"][:, COLS["M_SPEC_WB"]], ms03),
            ),
            long_univar_aucs=[
                auc_rankdata(dd_l["2023-12-03"]["y"], -dd_l["2023-12-03"]["X"][:, col])
                for col in COLS["M_SPEC_WB"]
            ],
        )

    # P2: Paired deep-ref vs shallow-partner M_IPI_WB + 6-date diff-in-diff (shallow loss - deep loss) + actual baselines
    p2_deep_vs_shallow_ipi = {}
    p2_diff_in_diff = {}
    for rname in ("SHORT", "LONG"):
        ref_d = cb_sb_chk["cross_depth"][rname]["M_IPI_WB"]
        sh_d = s7_partner_sb["cross_depth"][rname]["M_IPI_WB"]
        cb_d = cb_cb_chk["cross_depth"][rname]["M_IPI_WB"]
        ds_p2 = sorted(set(ref_d) & set(sh_d))
        if len(ds_p2) >= 2:
            diffs_ds = [ref_d[d] - sh_d[d] for d in ds_p2]
            p_ds, pm_ds = exact_signflip_mitm(diffs_ds)
            p2_deep_vs_shallow_ipi[rname] = dict(
                n_dates=len(ds_p2),
                deep_ref_mean_auc=float(np.mean([ref_d[d] for d in ds_p2])),
                shallow_partner_mean_auc=float(np.mean([sh_d[d] for d in ds_p2])),
                cross_buoy_mean_auc=float(np.mean([cb_d[d] for d in ds_p2])),
                deep_minus_shallow_mean=float(np.mean(diffs_ds)),
                ci95=t_ci95(diffs_ds),
                n_pos=int(sum(x > 0 for x in diffs_ds)),
                p_date=p_ds,
                p_method=pm_ds,
            )
        # Diff-in-diff on shared dates having BOTH a deep (same_depth) and shallow (cross_depth) partner
        sd_ref = cb_sb_chk["same_depth"][rname]["M_IPI_WB"]
        sd_pt = s7_partner_sb["same_depth"][rname]["M_IPI_WB"]
        shared_dd = sorted(set(sd_ref) & set(sd_pt) & set(ref_d) & set(sh_d))
        if len(shared_dd) >= 2:
            loss_deep = [sd_ref[d] - sd_pt[d] for d in shared_dd]
            loss_shallow = [ref_d[d] - sh_d[d] for d in shared_dd]
            extra_loss = [ls - ld for ls, ld in zip(loss_shallow, loss_deep)]
            p_ex, pm_ex = exact_signflip_mitm(extra_loss)
            p2_diff_in_diff[rname] = dict(
                n_dates=len(shared_dd),
                dates=shared_dd,
                deep_partner_loss_mean=float(np.mean(loss_deep)),
                shallow_partner_loss_mean=float(np.mean(loss_shallow)),
                extra_shallow_loss_mean=float(np.mean(extra_loss)),
                ci95=t_ci95(extra_loss),
                p_date=p_ex,
                p_method=pm_ex,
            )
    h4_baselines, h3c_baselines = [], []
    for tag in ("same_depth", "cross_depth"):
        h3c_dates = set(cb_sb_chk[tag]["SHORT"]["M_AMP16"]) | set(cb_sb_chk[tag]["LONG"]["M_AMP16"])
        for dt, info in cb_partner_info[tag].items():
            ob = info["partner_buoy"]
            if ob in records[dt]["baselines_m"]:
                b_m = records[dt]["baselines_m"][ob]
                h4_baselines.append(b_m)
                if dt in h3c_dates:
                    h3c_baselines.append(b_m)
    p2_baselines = dict(
        h4_all_pairs=dict(min_m=round(min(h4_baselines), 1) if h4_baselines else None, max_m=round(max(h4_baselines), 1) if h4_baselines else None, n_pairs=len(h4_baselines)),
        h3c_scored_pairs=dict(min_m=round(min(h3c_baselines), 1) if h3c_baselines else None, max_m=round(max(h3c_baselines), 1) if h3c_baselines else None, n_pairs=len(h3c_baselines)),
    )

    # P3: Paired decay difference (drop_M_SPEC_WB - drop_M_SPEC16)
    p3_decay_diff = {}
    if len(both_sl) >= 2:
        d_wb_16_drop = {
            d: (lodo_res["SHORT"]["M_SPEC_WB"][d]["auc"] - lodo_res["LONG"]["M_SPEC_WB"][d]["auc"])
            - (lodo_res["SHORT"]["M_SPEC16"][d]["auc"] - lodo_res["LONG"]["M_SPEC16"][d]["auc"])
            for d in both_sl
        }
        p3_decay_diff = summarize_paired_indep([d_wb_16_drop[d] for d in both_sl], d_wb_16_drop)

    # P4: Pure orthogonal ||Delta sp_smooth||_2 only (col 8, strictly orthogonal to sp_resid without HF_tilt)
    p4_pure_smooth = {}
    if len(both_sl) >= 2:
        pd_sm_s, _, _ = run_lodo_irls(dd_s, [8], sorted(dd_s))
        pd_sm_l, _, _ = run_lodo_irls(dd_l, [8], sorted(dd_l))
        sm_drops = [pd_sm_s[d]["auc"] - pd_sm_l[d]["auc"] for d in both_sl]
        sm_vs_res = [pd_sm_l[d]["auc"] - lodo_res["LONG"]["M_RESID_WB"][d]["auc"] for d in lg_dates]
        p_sm_d, _ = exact_signflip_mitm(sm_drops)
        p_sm_r, _ = exact_signflip_mitm(sm_vs_res)
        p4_pure_smooth = dict(
            short_mean_auc=float(np.mean([pd_sm_s[d]["auc"] for d in both_sl])),
            long_mean_auc=float(np.mean([pd_sm_l[d]["auc"] for d in lg_dates])),
            mean_drop=float(np.mean(sm_drops)),
            n_decayed=int(sum(x > 0 for x in sm_drops)),
            p_drop=p_sm_d,
            long_minus_resid_mean=float(np.mean(sm_vs_res)),
            long_minus_resid_p=p_sm_r,
        )

    # P5: Post-hoc 0.01 ms physical-grid tie-break diagnosis for 2024-01-02 SHORT cross_depth M_IPI_WB
    p5_tie_diag = {}
    if "2024-01-02" in records and "2024-01-02" in cb_partner_info["cross_depth"]:
        # Compare L-BFGS-B vs Newton-IRLS when |Delta IPI| differences are snapped to the physical 0.01 ms grid
        _, _, sb_snap_irls, _, _, _ = eval_cross_buoy_suite(records, lodo_mods, "partner_matches", snap_ipi_diff=True)
        tr02 = [d for d in sorted(dd_s) if d != "2024-01-02"]
        Xtr02 = np.vstack([dd_s[d]["X"][:, COLS["M_IPI_WB"]] for d in tr02])
        ytr02 = np.concatenate([dd_s[d]["y"] for d in tr02])
        mu02, sd02 = np.mean(Xtr02, axis=0), np.std(Xtr02, axis=0)
        sd02 = np.where(sd02 > 1e-9, sd02, 1.0)
        Xa02 = np.column_stack([(Xtr02 - mu02) / sd02, np.ones(len(Xtr02))])
        n1_02, n0_02 = int(np.sum(ytr02 == 1)), int(np.sum(ytr02 == 0))
        sw02 = np.where(ytr02 == 1, 0.5 / max(1, n1_02), 0.5 / max(1, n0_02)) * len(ytr02)
        sc02 = float(len(ytr02))

        def obj02(w):
            z = Xa02 @ w
            p = sigmoid_stable(z)
            loss = float(np.sum(sw02 * (np.logaddexp(0.0, z) - ytr02 * z)) + 0.5 * REG * np.sum(w[:-1] ** 2) + 0.5e-6 * w[-1] ** 2) / sc02
            grad = (Xa02.T @ (sw02 * (p - ytr02)) + np.r_[REG * w[:-1], 1e-6 * w[-1]]) / sc02
            return loss, grad

        sol02 = minimize(obj02, np.zeros(3), jac=True, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-8})
        mod_lbfgs02 = dict(w=sol02.x[:-1], b=float(sol02.x[-1]), mu=mu02, sd=sd02)
        mods_lbfgs_copy = {r: {m: dict(v) for m, v in d_m.items()} for r, d_m in lodo_mods.items()}
        mods_lbfgs_copy["SHORT"]["M_IPI_WB"]["2024-01-02"] = mod_lbfgs02
        _, _, sb_snap_lbfgs, _, _, _ = eval_cross_buoy_suite(records, mods_lbfgs_copy, "partner_matches", snap_ipi_diff=True)
        auc_s_irls = sb_snap_irls["cross_depth"]["SHORT"]["M_IPI_WB"]["2024-01-02"]
        auc_s_lbfgs = sb_snap_lbfgs["cross_depth"]["SHORT"]["M_IPI_WB"]["2024-01-02"]
        w_diff = [abs(float(a - b)) for a, b in zip(mod_lbfgs02["w"], lodo_mods["SHORT"]["M_IPI_WB"]["2024-01-02"]["w"])]
        p5_tie_diag = dict(
            date="2024-01-02",
            cell="H3c.cross_depth.SHORT.M_IPI_WB.per_date_same_buoy",
            raw_primary_auc=primary["H3_absorption_vs_voice"]["H3c_cross_buoy_attribution"]["cross_depth"]["SHORT"]["models"]["M_IPI_WB"]["per_date_same_buoy"]["2024-01-02"],
            raw_irls_auc=cb_sb_chk["cross_depth"]["SHORT"]["M_IPI_WB"]["2024-01-02"],
            raw_abs_diff=abs(
                primary["H3_absorption_vs_voice"]["H3c_cross_buoy_attribution"]["cross_depth"]["SHORT"]["models"]["M_IPI_WB"]["per_date_same_buoy"]["2024-01-02"]
                - cb_sb_chk["cross_depth"]["SHORT"]["M_IPI_WB"]["2024-01-02"]
            ),
            solver_weight_abs_diff=w_diff,
            snapped_0p01ms_lbfgs_auc=auc_s_lbfgs,
            snapped_0p01ms_irls_auc=auc_s_irls,
            snapped_0p01ms_abs_diff=abs(auc_s_lbfgs - auc_s_irls),
        )

    # Separate strict 1e-4 status from post-hoc documented 0.01 ms discrete tie resolution
    known_tie_path = "H3_absorption_vs_voice.H3c_cross_buoy_attribution.cross_depth.SHORT.models.M_IPI_WB.per_date_same_buoy.2024-01-02"
    only_known_tie = (
        len(parity_errors) == 1
        and len(parity_stats["float_exceedances"]) == 1
        and parity_stats["float_exceedances"][0]["path"] == known_tie_path
        and parity_stats["float_exceedances"][0]["abs_diff"] <= 5e-4
        and p5_tie_diag.get("snapped_0p01ms_abs_diff", 1.0) <= 1e-12
    )
    if not parity_errors:
        strict_status = "PASS"
        post_hoc_status = "PASS"
    elif only_known_tie:
        strict_status = "FAIL_1_DISCRETE_IPI_TIE"
        post_hoc_status = "PASS_ON_0P01MS_GRID"
    else:
        strict_status = "FAIL"
        post_hoc_status = "FAIL"

    out = dict(
        input_mode=input_mode,
        pinned_slices_verified=n_pinned,
        n_dates_loaded=len(records),
        parity_tol=PARITY_TOL,
        strict_1e4_parity_status=strict_status,
        post_hoc_0p01ms_tie_resolved_status=post_hoc_status,
        parity_stats=parity_stats,
        parity_errors=parity_errors,
        lodo_refit_deletion_ranges=lodo_del_ranges,
        sensitivities=dict(
            S1_unmatched_SHORT=s1_unmatched_short,
            S2_strict_both_endpoints=s2_strict_both,
            S3_frozen_SHORT_model=s3_frozen,
            S4_per_date_rng=s4_per_date_rng,
            S5_drop_adjacent_24h=s5_drop_adj,
            S5b_drop_all_lt24h=s5b_drop_all_lt24h,
            S6_non_T1030_subset=s6_non_t1030,
            S7_partner_buoy_single_channel=s7_summary,
            S8_shifted_buoy_5s_decoy=s8_decoy,
            S9_strict_mode_1to1_matching=s9_strict_mode,
            S10_multipath_screen=s10_multipath,
        ),
        post_hoc_diagnostics=dict(
            P1_univar_wb_l2=dict(
                short_mean_auc=float(np.mean([p1_univar_wb_l2_short[d] for d in both_sl])) if both_sl else None,
                long_mean_auc=float(np.mean([p1_univar_wb_l2_long[d] for d in lg_dates])) if lg_dates else None,
                mean_drop=float(np.mean(p1_l2_drops)) if p1_l2_drops else None,
                n_decayed=int(sum(x > 0 for x in p1_l2_drops)),
                p_drop=p1_l2_p,
                long_minus_spec16_mean=float(np.mean(p1_l2_vs_spec16)) if p1_l2_vs_spec16 else None,
                long_minus_spec16_p=p1_l2_vs_spec16_p,
                per_date_long=p1_univar_wb_l2_long,
                date_2023_12_03_collinearity=p1_1203_weights,
            ),
            P2_deep_vs_shallow_matched_ipi=p2_deep_vs_shallow_ipi,
            P2_diff_in_diff_6dates=p2_diff_in_diff,
            P2_used_interbuoy_baselines_m=p2_baselines,
            P3_wb_minus_spec16_decay_diff=p3_decay_diff,
            P4_pure_orthogonal_smooth_only=p4_pure_smooth,
            P5_ipi_0p01ms_grid_tie_check=p5_tie_diag,
        ),
        elapsed_s=round(time.time() - t0, 1),
    )
    args.out_json.write_text(json.dumps(out, indent=2) + "\n")
    print(
        f"VERIFIER COMPLETE in {out['elapsed_s']}s | STRICT_1e-4: {strict_status} "
        f"({parity_stats['n_float_pass_1e4']}/{parity_stats['n_float_checks']} floats <= 1e-4, "
        f"max_passing={parity_stats['max_passing_1e4_diff']:.2e}, {parity_stats['n_exact_checks']} exact) | "
        f"POST_HOC_0.01MS_GRID: {post_hoc_status}"
    )
    print(f"S8 Shifted-buoy +5.0 s decoy: real={real_3d_total} (z_bound={z_bound_total}) vs decoy={decoy_3d_total} 4-buoy 3D tracks")
    print(f"S9 Strict mode 1-to-1: primary={prim_assign_total} ({prim_peaks_total} shared peaks / {prim_conflict_total} conflicting assigns) vs strict={strict_assign_total} ({strict_3d_total} 3D tracks)")
    if post_hoc_status == "FAIL":
        for e in parity_errors[:20]:
            print("  PARITY ERR:", e)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
