#!/usr/bin/env python3
"""Wideband (100 kHz) single-hydrophone sperm whale click attribution, seawater-absorption
confounding, 4-buoy 3D range control, and cross-buoy transfer on Arctic S09 recordings.

Implements the S09 100 kHz evaluation protocol from experiments/s09-wideband-hear-plan.md
(commit 304c3147b; documented implementation deviations listed in theories/current/s09-wideband-hear.md
Section 4) strictly on the 19 evaluation dates (excluding development date 2023-12-15).

Usage:
  python3 -I experiments/s09_wideband_hear.py --selftest
  python3 -I experiments/s09_wideband_hear.py \
    --s09-dir "$S09_DIR" --sha256 experiments/s09-wideband-slices.sha256 \
    --out-json experiments/s09-wideband-hear.json
  python3 -I experiments/s09_wideband_hear.py \
    --from-rows experiments/s09-wideband-rows \
    --out-json /tmp/s09-wideband-hear.json
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import io
import json
import math
import pathlib
import sys
import time

import numpy as np
from scipy.optimize import least_squares, minimize
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt
from scipy.special import expit
from scipy.stats import spearmanr, t as student_t

FS = 100000
C_SND = 1474.5
SEED = 42
MIN_PAIRS_CLASS = 50
FILE_PRECAP = 6000
MAX_PAIRS_CLASS = 4000
L2_REG = 1.0
DT_LO, DT_HI = 0.48, 0.52

# Fixed spectral grids (Section 2.2)
NFFT_SPEC = 1024
FREQS_SPEC = np.fft.rfftfreq(NFFT_SPEC, d=1.0 / FS)
EDGES_16 = np.linspace(2000.0, 7500.0, 11)
EDGES_WB = np.linspace(2000.0, 42000.0, 17)
FC_WB_KHZ = 0.5 * (EDGES_WB[:-1] + EDGES_WB[1:]) / 1000.0
X_ABS = np.column_stack([np.ones_like(FC_WB_KHZ), FC_WB_KHZ, FC_WB_KHZ ** 2])
P_ABS = X_ABS @ np.linalg.pinv(X_ABS)
MASK_16_BANDS = [(FREQS_SPEC >= EDGES_16[i]) & (FREQS_SPEC < EDGES_16[i + 1]) for i in range(10)]
MASK_WB_BANDS = [(FREQS_SPEC >= EDGES_WB[i]) & (FREQS_SPEC < EDGES_WB[i + 1]) for i in range(16)]
MASK_CENT_16 = (FREQS_SPEC >= 2000.0) & (FREQS_SPEC <= 7500.0)
MASK_CENT_WB = (FREQS_SPEC >= 2000.0) & (FREQS_SPEC <= 42000.0)
MASK_SW_LF = (FREQS_SPEC >= 2000.0) & (FREQS_SPEC < 16000.0)
MASK_SW_HF = (FREQS_SPEC >= 20000.0) & (FREQS_SPEC < 42000.0)
HANN_300 = np.hanning(300).astype(np.float64)

MODEL_COLS = {
    "M_AMP16": [0, 1],
    "M_SPEC16": [2, 3, 4],
    "M_SPEC_WB": [5, 6, 7],
    "M_SLOPE_WB": [8, 9],
    "M_RESID_WB": [10, 11],
    "M_IPI_WB": [12, 13],
}


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def verify_sha256_manifest(root: pathlib.Path, sha_path: pathlib.Path) -> dict[str, str]:
    expected: dict[str, str] = {}
    for ln in sha_path.read_text().splitlines():
        ln = ln.strip()
        if not ln:
            continue
        h, rel = ln.split(None, 1)
        expected[rel.strip()] = h.strip()
    for rel, eh in expected.items():
        fp = root / rel
        if not fp.exists():
            raise FileNotFoundError(f"Missing slice file pinned in {sha_path}: {fp}")
        got = sha256_file(fp)
        if got != eh:
            raise RuntimeError(f"SHA-256 mismatch for {rel}: got {got}, expected {eh}")
    return expected


def roc_auc_exact(y_true: np.ndarray, scores: np.ndarray) -> float:
    y = np.asarray(y_true, dtype=np.int64)
    s = np.asarray(scores, dtype=np.float64)
    n1, n0 = int(np.sum(y == 1)), int(np.sum(y == 0))
    if n1 == 0 or n0 == 0:
        return 0.5
    order = np.argsort(s, kind="mergesort")
    ss, ys = s[order], y[order]
    ranks = np.empty(len(s), dtype=np.float64)
    i = 0
    while i < len(s):
        j = i + 1
        while j < len(s) and ss[j] == ss[i]:
            j += 1
        ranks[i:j] = 0.5 * (i + j - 1) + 1.0
        i = j
    return float((float(np.sum(ranks[ys == 1])) - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def exact_sign_flip_p(vals: list[float]) -> tuple[float, str]:
    x = np.asarray(vals, dtype=np.float64)
    n = len(x)
    if n == 0:
        raise ValueError("exact_sign_flip_p requires non-empty input")
    if n > 20:
        raise ValueError(f"exact_sign_flip_p expects n <= 20, got {n}")
    obs = abs(float(np.mean(x)))
    total = 1 << n
    # Vectorized exact 2^n enumeration in chunks of 65536
    chunk = 65536
    ge = 0
    shifts = np.arange(n, dtype=np.uint32)
    for s0 in range(0, total, chunk):
        s1 = min(total, s0 + chunk)
        ints = np.arange(s0, s1, dtype=np.uint32)[:, None]
        signs = np.where((ints >> shifts[None, :]) & 1, 1.0, -1.0)
        means = np.abs((signs @ x) / n)
        ge += int(np.sum(means >= obs - 1e-12))
    return float(ge / total), f"exact_2^{n}"


def ci95(vals: list[float]) -> list[float]:
    x = np.asarray(vals, dtype=np.float64)
    n = len(x)
    if n < 2:
        raise ValueError(f"ci95 requires at least 2 observations, got {n}")
    m = float(np.mean(x))
    half = float(student_t.ppf(0.975, n - 1)) * float(np.std(x, ddof=1) / math.sqrt(n))
    return [m - half, m + half]


def fit_logistic_lbfgs(X: np.ndarray, y: np.ndarray, reg: float = L2_REG) -> dict:
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-9, sd, 1.0)
    Xs = (X - mu) / sd
    Xa = np.column_stack([Xs, np.ones(len(Xs), dtype=np.float64)])
    n1, n0 = int(np.sum(y == 1)), int(np.sum(y == 0))
    sw = np.where(y == 1, 0.5 / max(1, n1), 0.5 / max(1, n0)) * len(y)
    scale = float(len(y))

    def obj(w: np.ndarray):
        z = Xa @ w
        p = expit(z)
        loss = float(
            np.sum(sw * (np.logaddexp(0.0, z) - y * z))
            + 0.5 * reg * np.sum(w[:-1] ** 2)
            + 0.5e-6 * w[-1] ** 2
        ) / scale
        grad = (Xa.T @ (sw * (p - y)) + np.r_[reg * w[:-1], 1e-6 * w[-1]]) / scale
        return loss, grad

    res = minimize(obj, np.zeros(Xa.shape[1]), jac=True, method="L-BFGS-B", options={"ftol": 1e-11, "gtol": 1e-8})
    if not res.success:
        raise RuntimeError(f"L-BFGS-B failed to converge: {res.message}")
    return dict(w=res.x[:-1], b=float(res.x[-1]), mu=mu, sd=sd)


def pred_logistic(X: np.ndarray, mod: dict) -> np.ndarray:
    return expit(((X - mod["mu"]) / mod["sd"]) @ mod["w"] + mod["b"])


def cos_dist(a: np.ndarray, b: np.ndarray) -> float:
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na < 1e-12 or nb < 1e-12:
        return 1.0
    return float(1.0 - np.clip(float(np.dot(a, b)) / (na * nb), -1.0, 1.0))


def extract_mono_click_features(c: int, x_raw: np.ndarray, x_16: np.ndarray, x_wb: np.ndarray) -> dict:
    # ±1.5 ms direct-pulse window
    w16 = x_16[c - 150 : c + 150].astype(np.float64)
    pk16 = 20.0 * math.log10(float(np.max(np.abs(w16))) + 1e-12)
    rms16 = 20.0 * math.log10(float(math.sqrt(float(np.mean(w16 ** 2)))) + 1e-12)

    wraw = x_raw[c - 150 : c + 150].astype(np.float64) * HANN_300
    P = np.abs(np.fft.rfft(wraw, n=NFFT_SPEC)) ** 2 + 1e-20
    sp16_raw = np.array([10.0 * math.log10(float(np.mean(P[m])) + 1e-20) for m in MASK_16_BANDS], dtype=np.float64)
    sp16_zm = sp16_raw - float(np.mean(sp16_raw))
    cent16 = float(np.sum(FREQS_SPEC[MASK_CENT_16] * P[MASK_CENT_16]) / (np.sum(P[MASK_CENT_16]) + 1e-20)) / 1000.0

    spwb_raw = np.array([10.0 * math.log10(float(np.mean(P[m])) + 1e-20) for m in MASK_WB_BANDS], dtype=np.float64)
    spwb_zm = spwb_raw - float(np.mean(spwb_raw))
    centwb = float(np.sum(FREQS_SPEC[MASK_CENT_WB] * P[MASK_CENT_WB]) / (np.sum(P[MASK_CENT_WB]) + 1e-20)) / 1000.0
    sp_smooth = P_ABS @ spwb_zm
    sp_resid = spwb_zm - sp_smooth
    hf_tilt = float(np.mean(spwb_raw[8:]) - np.mean(spwb_raw[:4]))
    sw_lf_hf = 10.0 * math.log10((float(np.mean(P[MASK_SW_LF])) + 1e-20) / (float(np.mean(P[MASK_SW_HF])) + 1e-20))

    # Wideband IPI on [-2, +18] ms (2-45 kHz)
    seg = x_wb[c - 200 : c + 1800].astype(np.float64)
    env = np.abs(hilbert(seg))
    env = env - float(np.mean(env))
    ac = np.correlate(env, env, mode="full")[len(env) - 1 :]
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


def pair_feature_vec(a: dict, b: dict) -> np.ndarray:
    return np.array(
        [
            abs(a["pk16"] - b["pk16"]),
            abs(a["rms16"] - b["rms16"]),
            float(np.linalg.norm(a["sp16"] - b["sp16"])),
            cos_dist(a["sp16"], b["sp16"]),
            abs(a["cent16"] - b["cent16"]),
            float(np.linalg.norm(a["spwb"] - b["spwb"])),
            cos_dist(a["spwb"], b["spwb"]),
            abs(a["centwb"] - b["centwb"]),
            float(np.linalg.norm(a["sp_smooth"] - b["sp_smooth"])),
            abs(a["hf_tilt"] - b["hf_tilt"]),
            float(np.linalg.norm(a["sp_resid"] - b["sp_resid"])),
            cos_dist(a["sp_resid"], b["sp_resid"]),
            abs(a["ipi_2_9"] - b["ipi_2_9"]),
            abs(a["ipi_bull"] - b["ipi_bull"]),
        ],
        dtype=np.float64,
    )


def detect_single_channel_clicks(x_raw: np.ndarray, sos_det, sos_16, sos_wb) -> list[dict]:
    x_det = sosfiltfilt(sos_det, x_raw)
    x_16 = sosfiltfilt(sos_16, x_raw)
    x_wb = sosfiltfilt(sos_wb, x_raw)
    step = 50
    nb = len(x_det) // step
    rms = np.sqrt(np.mean(x_det[: nb * step].reshape(nb, step) ** 2, axis=1) + 1e-20)
    snr = 20.0 * np.log10((rms + 1e-12) / (float(np.median(rms)) + 1e-12))
    pks, _ = find_peaks(snr, height=13.0, distance=30)
    out = []
    n_len = len(x_raw)
    for pk in pks:
        c0 = int(pk * step)
        if c0 < 1500 or c0 + 3000 >= n_len:
            continue
        c = c0 + int(np.argmax(np.abs(x_det[c0 - 250 : c0 + 250]))) - 250
        if c < 1500 or c + 3000 >= n_len:
            continue
        f = extract_mono_click_features(c, x_raw, x_16, x_wb)
        f["t"] = c / FS
        f["c"] = c
        out.append(f)
    return out


def process_date(d_dir: pathlib.Path, sos_det, sos_16, sos_wb) -> dict:
    meta = json.loads((d_dir / "meta.json").read_text())
    dt = meta["date"]
    ref_b = meta["ref_buoy"]
    others = meta["other_buoys"]
    arr4 = np.load(d_dir / f"Rec-{ref_b}_4ch.npy", mmap_mode="r")
    x0_raw = np.array(arr4[0], dtype=np.float32)
    bp = np.stack([sosfiltfilt(sos_det, np.array(arr4[c], dtype=np.float32)) for c in range(4)], axis=0)
    x0_16 = sosfiltfilt(sos_16, x0_raw)
    x0_wb = sosfiltfilt(sos_wb, x0_raw)

    # Coherent 4-ch click detection on ref_buoy
    step = 50
    nb = len(x0_raw) // step
    rms = np.sqrt(np.mean(bp[0, : nb * step].reshape(nb, step) ** 2, axis=1) + 1e-20)
    snr = 20.0 * np.log10((rms + 1e-12) / (float(np.median(rms)) + 1e-12))
    pks, _ = find_peaks(snr, height=13.0, distance=30)

    n_len = len(x0_raw)
    coh_clicks = []
    for pk in pks:
        c0 = int(pk * step)
        if c0 < 1500 or c0 + 3000 >= n_len:
            continue
        c = c0 + int(np.argmax(np.abs(bp[0, c0 - 250 : c0 + 250]))) - 250
        if c < 1500 or c + 3000 >= n_len:
            continue
        W = bp[:, c - 250 : c + 250].astype(np.float64)
        F = np.fft.rfft(W, n=1024, axis=1)
        taus = []
        min_r = 1.0
        n0 = float(np.sum(W[0] ** 2))
        for ch in (1, 2, 3):
            xc = np.fft.irfft(F[0] * np.conj(F[ch]), n=1024)
            xc = np.concatenate([xc[-45:], xc[:46]])
            r = xc / (math.sqrt(n0 * float(np.sum(W[ch] ** 2))) + 1e-12)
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
        feat = extract_mono_click_features(c, x0_raw, x0_16, x0_wb)
        feat["t"] = c / FS
        feat["c"] = c
        feat["tau"] = np.array(taus, dtype=np.float64)
        coh_clicks.append(feat)

    # Greedy causal tracking in tetrahedral delay space (zero acoustic features)
    tracks = []
    for idx, cl in enumerate(coh_clicks):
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

    # Filter to regular sperm whale (SW) tracks per Section 2.1
    sw_clicks = []
    spans: dict[int, tuple[float, float]] = {}
    track_meta: dict[int, dict] = {}
    wid = 0
    for trk in tracks:
        if len(trk["idxs"]) < 20:
            continue
        cs_w = [coh_clicks[i] for i in trk["idxs"]]
        ts_w = np.array([c["t"] for c in cs_w], dtype=np.float64)
        icis = np.diff(ts_w)
        med_ici = float(np.median(icis))
        reg_frac = float(np.mean((icis >= 0.20) & (icis <= 2.50)))
        med_lf_hf = float(np.median([c["sw_lf_hf"] for c in cs_w]))
        if not (0.25 <= med_ici <= 2.00 and reg_frac >= 0.50 and med_lf_hf >= 6.0):
            continue
        spans[wid] = (float(ts_w[0]), float(ts_w[-1]))
        track_meta[wid] = dict(
            n_clicks=len(cs_w),
            med_ici=med_ici,
            reg_frac=reg_frac,
            med_lf_hf=med_lf_hf,
            med_hf_tilt=float(np.median([c["hf_tilt"] for c in cs_w])),
            med_pk16=float(np.median([c["pk16"] for c in cs_w])),
            t_mid=float(np.median(ts_w)),
        )
        for c in cs_w:
            c["whale"] = wid
            sw_clicks.append(c)
        wid += 1
    sw_clicks.sort(key=lambda z: z["t"])

    # Partner buoy detection, cross-buoy click matching, and 4-buoy 3D range multilateration
    trk_npz = np.load(d_dir / "tracks.npz")
    buoy_tracks: dict[str, dict[str, np.ndarray]] = {}
    for b_name in [ref_b] + list(others):
        if f"Rec-{b_name}_x" in trk_npz:
            buoy_tracks[b_name] = {
                ax: np.array(trk_npz[f"Rec-{b_name}_{ax}"], dtype=np.float64)
                for ax in ("x", "y", "z")
            }

    other_clicks: dict[str, list[dict]] = {}
    for ob in others:
        xo = np.load(d_dir / f"Rec-{ob}_top.npy", mmap_mode="r")
        other_clicks[ob] = detect_single_channel_clicks(np.array(xo, dtype=np.float32), sos_det, sos_16, sos_wb)

    return finalize_date_record(
        dt=dt,
        ref_b=ref_b,
        others=others,
        buoys=meta["buoys"],
        n_coh=len(coh_clicks),
        sw_clicks=sw_clicks,
        spans=spans,
        track_meta=track_meta,
        buoy_tracks=buoy_tracks,
        other_clicks=other_clicks,
    )


def finalize_date_record(
    dt: str,
    ref_b: str,
    others: list[str],
    buoys: dict,
    n_coh: int,
    sw_clicks: list[dict],
    spans: dict[int, tuple[float, float]],
    track_meta: dict[int, dict],
    buoy_tracks: dict[str, dict[str, np.ndarray]],
    other_clicks: dict[str, list[dict]],
) -> dict:
    def bpos(b: str, t_s: float) -> np.ndarray | None:
        if b not in buoy_tracks:
            return None
        arr_x = buoy_tracks[b]["x"]
        idx = int(np.clip(round(t_s), 0, len(arr_x) - 1))
        p = np.array([arr_x[idx], buoy_tracks[b]["y"][idx], buoy_tracks[b]["z"][idx]], dtype=np.float64)
        return p if np.isfinite(p).all() else None

    other_ts = {ob: np.array([x["t"] for x in other_clicks[ob]], dtype=np.float64) for ob in others}

    # Match each SW track to each other buoy
    # partner_matches[ob]: list of (sw_click_idx_in_sw_clicks, partner_click_dict)
    partner_matches: dict[str, list[tuple[int, dict]]] = {ob: [] for ob in others}
    matched_partner_cs: dict[str, set[int]] = {ob: set() for ob in others}
    track_tdoas: dict[int, dict[str, float]] = defaultdict(dict)
    sw_by_w: dict[int, list[int]] = defaultdict(list)
    for idx_s, cl in enumerate(sw_clicks):
        sw_by_w[cl["whale"]].append(idx_s)

    for w_id, idxs in sw_by_w.items():
        t_mid = track_meta[w_id]["t_mid"]
        p_ref = bpos(ref_b, t_mid)
        for ob in others:
            p_ob = bpos(ob, t_mid)
            if p_ref is None or p_ob is None or len(other_clicks[ob]) == 0:
                continue
            max_d = float(np.linalg.norm(p_ob - p_ref)) / C_SND + 0.005
            t_o = other_ts[ob]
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
            med_dt = float(np.median(inliers))
            track_tdoas[w_id][ob] = med_dt
            for idx_s in idxs:
                tr = sw_clicks[idx_s]["t"]
                lo = int(np.searchsorted(t_o, tr + med_dt - 0.008))
                hi = int(np.searchsorted(t_o, tr + med_dt + 0.008))
                if hi > lo:
                    best_j = min(range(lo, hi), key=lambda j: abs((float(t_o[j]) - tr) - med_dt))
                    partner_matches[ob].append((idx_s, other_clicks[ob][best_j]))
                    matched_partner_cs[ob].add(int(other_clicks[ob][best_j]["c"]))
                # Also record any click inside strict mode +/-8 ms window (for S9 export completeness)
                lo_m = int(np.searchsorted(t_o, max(tr - max_d, tr + mode_dt - 0.008)))
                hi_m = int(np.searchsorted(t_o, min(tr + max_d, tr + mode_dt + 0.008)))
                for j_m in range(lo_m, hi_m):
                    matched_partner_cs[ob].add(int(other_clicks[ob][j_m]["c"]))

    # 4-buoy 3D range multilateration (only when 3 other buoys matched)
    track_range_m: dict[int, float] = {}
    if len(others) == 3:
        for w_id, tdoas in track_tdoas.items():
            if len(tdoas) != 3:
                continue
            t_mid = track_meta[w_id]["t_mid"]
            p_ref = bpos(ref_b, t_mid)
            p_obs = {ob: bpos(ob, t_mid) for ob in others}
            if p_ref is None or any(p is None for p in p_obs.values()):
                continue
            ob_list = list(others)

            def res_fn(X: np.ndarray) -> np.ndarray:
                r0 = float(np.linalg.norm(X - p_ref))
                return np.array(
                    [(float(np.linalg.norm(X - p_obs[ob])) - r0) / C_SND - tdoas[ob] for ob in ob_list],
                    dtype=np.float64,
                )

            best_sol = None
            lb = [p_ref[0] - 8000.0, p_ref[1] - 8000.0, -450.0]
            ub = [p_ref[0] + 8000.0, p_ref[1] + 8000.0, -5.0]
            for ang in np.linspace(0.0, 2.0 * math.pi, 12, endpoint=False):
                for r0 in (300.0, 1000.0, 2500.0):
                    x0 = np.array([p_ref[0] + r0 * math.cos(ang), p_ref[1] + r0 * math.sin(ang), -100.0], dtype=np.float64)
                    sol = least_squares(res_fn, x0, bounds=(lb, ub))
                    if best_sol is None or sol.cost < best_sol.cost:
                        best_sol = sol
            assert best_sol is not None
            fit_rms_ms = float(math.sqrt(float(np.mean(best_sol.fun ** 2))) * 1000.0)
            r_ref = float(np.linalg.norm(best_sol.x - p_ref))
            if fit_rms_ms <= 3.0 and r_ref <= 6000.0:
                track_range_m[w_id] = r_ref
                track_meta[w_id]["r_ref_m"] = r_ref
                track_meta[w_id]["z_m"] = float(best_sol.x[2])
                track_meta[w_id]["fit_rms_ms"] = fit_rms_ms

    return dict(
        date=dt,
        ref_buoy=ref_b,
        other_buoys=others,
        buoys=buoys,
        n_coh=n_coh,
        n_sw_tracks=len(spans),
        n_sw_clicks=len(sw_clicks),
        sw_clicks=sw_clicks,
        spans=spans,
        track_meta=track_meta,
        track_range_m=track_range_m,
        partner_matches=partner_matches,
        other_clicks=other_clicks,
        matched_partner_cs=matched_partner_cs,
        buoy_tracks=buoy_tracks,
    )


FEAT_SCALARS = ("pk16", "rms16", "cent16", "centwb", "hf_tilt", "sw_lf_hf", "ipi_2_9", "ipi_bull")
SP16_COLS = [f"sp16_{k}" for k in range(10)]
SPWB_COLS = [f"spwb_{k}" for k in range(16)]


def _fmt_f(v: float, nd: int = 8) -> str:
    return f"{float(v):.{nd}f}"


def _row_shard(dt: str) -> str:
    if dt <= "2023-12-14":
        return "2023a"
    if dt <= "2023-12-19":
        return "2023b"
    if dt <= "2023-12-31":
        return "2023c"
    return "2024"


def _unpack_feat_row(row: dict[str, str]) -> dict:
    sp16 = np.array([float(row[k]) for k in SP16_COLS], dtype=np.float64)
    spwb = np.array([float(row[k]) for k in SPWB_COLS], dtype=np.float64)
    sp_smooth = P_ABS @ spwb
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


def _open_det_gzip_text(path: pathlib.Path):
    """Open a deterministic gzip text writer (mtime=0, empty header filename)."""
    raw = path.open("wb")
    gz = gzip.GzipFile(filename="", mode="wb", fileobj=raw, compresslevel=9, mtime=0)

    class _Ctx:
        def __enter__(self):
            self.tw = io.TextIOWrapper(gz, encoding="utf-8", newline="")
            return self.tw

        def __exit__(self, exc_type, exc, tb):
            self.tw.close()
            gz.close()
            raw.close()

    return _Ctx()


def export_decisive_rows(records: dict[str, dict], out_dir: pathlib.Path) -> None:
    """Export compact, audio-free decisive click/track/buoy tables for offline replay."""
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out = {}
    for dt, rec in sorted(records.items()):
        meta_out[dt] = dict(
            date=dt,
            ref_buoy=rec["ref_buoy"],
            other_buoys=rec["other_buoys"],
            buoys={b: dict(array_depth_m=rec["buoys"][b]["array_depth_m"]) for b in rec["buoys"]},
            n_coh=rec["n_coh"],
            n_sw_tracks=rec["n_sw_tracks"],
            n_sw_clicks=rec["n_sw_clicks"],
        )
    (out_dir / "dates_meta.json").write_text(json.dumps(meta_out, indent=2) + "\n")

    # Split SW clicks and matched partner features into compact <= 1 MiB shards
    sw_hdr = ["date", "whale", "c", "t", "tau_1", "tau_2", "tau_3", *FEAT_SCALARS, *SP16_COLS, *SPWB_COLS]
    pf_hdr = ["date", "buoy", "c", "t", *FEAT_SCALARS, *SP16_COLS, *SPWB_COLS]
    shards = ("2023a", "2023b", "2023c", "2024")
    for sh in shards:
        with _open_det_gzip_text(out_dir / f"sw_clicks_{sh}.csv.gz") as fh:
            w = csv.writer(fh)
            w.writerow(sw_hdr)
            for dt, rec in sorted(records.items()):
                if _row_shard(dt) != sh:
                    continue
                for cl in rec["sw_clicks"]:
                    w.writerow(
                        [
                            dt,
                            cl["whale"],
                            cl["c"],
                            f"{cl['t']:.5f}",
                            f"{float(cl['tau'][0]):.17g}",
                            f"{float(cl['tau'][1]):.17g}",
                            f"{float(cl['tau'][2]):.17g}",
                            *[_fmt_f(cl[k], 2 if k.startswith("ipi_") else 8) for k in FEAT_SCALARS],
                            *[_fmt_f(v, 8) for v in cl["sp16"]],
                            *[_fmt_f(v, 8) for v in cl["spwb"]],
                        ]
                    )
        with _open_det_gzip_text(out_dir / f"partner_features_{sh}.csv.gz") as fh:
            w = csv.writer(fh)
            w.writerow(pf_hdr)
            for dt, rec in sorted(records.items()):
                if _row_shard(dt) != sh:
                    continue
                for ob in rec["other_buoys"]:
                    keep_cs = rec["matched_partner_cs"][ob]
                    for cl in rec["other_clicks"][ob]:
                        if int(cl["c"]) in keep_cs:
                            w.writerow(
                                [
                                    dt,
                                    ob,
                                    cl["c"],
                                    f"{cl['t']:.5f}",
                                    *[_fmt_f(cl[k], 2 if k.startswith("ipi_") else 8) for k in FEAT_SCALARS],
                                    *[_fmt_f(v, 8) for v in cl["sp16"]],
                                    *[_fmt_f(v, 8) for v in cl["spwb"]],
                                ]
                            )

    # All partner-buoy single-channel click sample indices (for from-scratch TDOA matching, 3D, S8 decoy, S9)
    with _open_det_gzip_text(out_dir / "partner_timestamps.csv.gz") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "buoy", "c"])
        for dt, rec in sorted(records.items()):
            for ob in rec["other_buoys"]:
                for cl in rec["other_clicks"][ob]:
                    w.writerow([dt, ob, cl["c"]])

    # 1 Hz buoy Cartesian tracks (x, y, z)
    with _open_det_gzip_text(out_dir / "buoy_tracks.csv.gz") as fh:
        w = csv.writer(fh)
        w.writerow(["date", "buoy", "sec", "x", "y", "z"])
        for dt, rec in sorted(records.items()):
            for b_name, trk in sorted(rec["buoy_tracks"].items()):
                xs, ys, zs = trk["x"], trk["y"], trk["z"]
                for sec in range(len(xs)):
                    w.writerow([dt, b_name, sec, _fmt_f(xs[sec], 4), _fmt_f(ys[sec], 4), _fmt_f(zs[sec], 4)])


def load_records_from_rows(rows_dir: pathlib.Path) -> dict[str, dict]:
    """Rebuild all 19 date records from committed decisive rows without raw audio (fail-closed)."""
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

    sw_by_date: dict[str, list[dict]] = {dt: [] for dt in meta_all}
    for p_sw in sw_paths:
        with gzip.open(p_sw, "rt", newline="") as fh:
            for row in csv.DictReader(fh):
                dt = row["date"]
                if dt not in sw_by_date:
                    raise ValueError(f"Unexpected date {dt!r} in {p_sw.name}")
                cl = _unpack_feat_row(row)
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
                cl = _unpack_feat_row(row)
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
    buoy_tracks_by_date: dict[str, dict[str, dict[str, np.ndarray]]] = {}
    for dt, bmap in bt_raw.items():
        buoy_tracks_by_date[dt] = {}
        for b_name, pts in bmap.items():
            pts.sort(key=lambda z: z[0])
            buoy_tracks_by_date[dt][b_name] = dict(
                x=np.array([p[1] for p in pts], dtype=np.float64),
                y=np.array([p[2] for p in pts], dtype=np.float64),
                z=np.array([p[3] for p in pts], dtype=np.float64),
            )

    records: dict[str, dict] = {}
    for dt in sorted(meta_all.keys()):
        m = meta_all[dt]
        sw_clicks = sorted(sw_by_date[dt], key=lambda z: z["t"])
        if len(sw_clicks) != int(m["n_sw_clicks"]):
            raise ValueError(f"{dt}: expected {m['n_sw_clicks']} sw_clicks, loaded {len(sw_clicks)}")
        by_w: dict[int, list[dict]] = defaultdict(list)
        for cl in sw_clicks:
            by_w[cl["whale"]].append(cl)
        if len(by_w) != int(m["n_sw_tracks"]):
            raise ValueError(f"{dt}: expected {m['n_sw_tracks']} sw_tracks, loaded {len(by_w)}")
        btracks = buoy_tracks_by_date.get(dt)
        expected_buoys = set(m["buoys"].keys())
        if btracks is None or set(btracks.keys()) != expected_buoys:
            raise ValueError(f"{dt}: buoy_tracks mismatch expected={sorted(expected_buoys)} got={sorted(btracks.keys()) if btracks else []}")
        for b_name, trk in btracks.items():
            if len(trk["x"]) == 0:
                raise ValueError(f"{dt}: empty buoy track for {b_name}")
        spans: dict[int, tuple[float, float]] = {}
        track_meta: dict[int, dict] = {}
        for wid in sorted(by_w.keys()):
            cs_w = by_w[wid]
            ts_w = np.array([c["t"] for c in cs_w], dtype=np.float64)
            icis = np.diff(ts_w)
            spans[wid] = (float(ts_w[0]), float(ts_w[-1]))
            track_meta[wid] = dict(
                n_clicks=len(cs_w),
                med_ici=float(np.median(icis)),
                reg_frac=float(np.mean((icis >= 0.20) & (icis <= 2.50))),
                med_lf_hf=float(np.median([c["sw_lf_hf"] for c in cs_w])),
                med_hf_tilt=float(np.median([c["hf_tilt"] for c in cs_w])),
                med_pk16=float(np.median([c["pk16"] for c in cs_w])),
                t_mid=float(np.median(ts_w)),
            )
        records[dt] = finalize_date_record(
            dt=dt,
            ref_b=m["ref_buoy"],
            others=m["other_buoys"],
            buoys=m["buoys"],
            n_coh=m["n_coh"],
            sw_clicks=sw_clicks,
            spans=spans,
            track_meta=track_meta,
            buoy_tracks=btracks,
            other_clicks=other_by_date[dt],
        )
    return records


def build_regime(records: dict[str, dict], dmin: float, dmax: float, bw: float) -> dict[str, dict]:
    rng = np.random.default_rng(SEED)
    dd = {}
    for dt, rec in sorted(records.items()):
        cs = rec["sw_clicks"]
        spans = rec["spans"]
        if rec["n_sw_tracks"] < 2 or len(cs) < 30:
            continue
        n = len(cs)
        ts = np.array([c["t"] for c in cs], dtype=np.float64)
        ws = np.array([c["whale"] for c in cs], dtype=np.int64)
        taus = np.stack([c["tau"] for c in cs], axis=0)
        # Fixed ±10s active-overlap gate
        ov = np.zeros(n, dtype=bool)
        for i in range(n):
            lo = int(np.searchsorted(ts, ts[i] - 10.0, "left"))
            hi = int(np.searchsorted(ts, ts[i] + 10.0, "right"))
            for j in range(lo, hi):
                if ws[j] != ws[i] and float(np.linalg.norm(taus[i] - taus[j])) >= 0.080:
                    ov[i] = True
                    break
        pi, ni = [], []
        for i in np.where(ov)[0]:
            lo = int(np.searchsorted(ts, ts[i] + dmin, "left"))
            hi = int(np.searchsorted(ts, ts[i] + dmax, "right"))
            for j in range(lo, hi):
                if not ov[j]:
                    continue
                if ws[j] == ws[i]:
                    pi.append((i, j))
                elif float(np.linalg.norm(taus[i] - taus[j])) >= 0.080:
                    sa, sb = spans[int(ws[i])], spans[int(ws[j])]
                    if min(sa[1], sb[1]) >= max(sa[0], sb[0]):
                        ni.append((i, j))
        if len(pi) < MIN_PAIRS_CLASS or len(ni) < MIN_PAIRS_CLASS:
            continue
        if len(pi) > FILE_PRECAP:
            pi = [pi[k] for k in rng.choice(len(pi), FILE_PRECAP, replace=False)]
        if len(ni) > FILE_PRECAP:
            ni = [ni[k] for k in rng.choice(len(ni), FILE_PRECAP, replace=False)]
        # 1:1 dt-bin matching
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
        if len(mpi) < MIN_PAIRS_CLASS:
            continue
        if len(mpi) > MAX_PAIRS_CLASS:
            sel = rng.choice(len(mpi), MAX_PAIRS_CLASS, replace=False)
            mpi = [mpi[k] for k in sel]
            mni = [mni[k] for k in sel]
        sel_p = [pi[k] for k in mpi]
        sel_n = [ni[k] for k in mni]
        pairs = sel_p + sel_n
        X = np.vstack([pair_feature_vec(cs[i], cs[j]) for i, j in pairs])
        y = np.array([1] * len(sel_p) + [0] * len(sel_n), dtype=np.int64)
        dt_arr = np.array([ts[j] - ts[i] for i, j in pairs], dtype=np.float64)
        wh_pairs = [(int(ws[i]), int(ws[j])) for i, j in pairs]
        dd[dt] = dict(X=X, y=y, dt=dt_arr, wh_pairs=wh_pairs, n1=len(sel_p), n0=len(sel_n))
    return dd


def run_lodo(dd: dict[str, dict], cols: list[int], dates: list[str]) -> tuple[dict[str, dict], dict[str, dict], dict[str, np.ndarray]]:
    if len(dates) < 2:
        raise ValueError(f"LODO requires >= 2 dates, got {len(dates)}")
    per_date = {}
    models = {}
    probs = {}
    for te in dates:
        tr_dates = [d for d in dates if d != te]
        Xtr = np.vstack([dd[d]["X"][:, cols] for d in tr_dates])
        ytr = np.concatenate([dd[d]["y"] for d in tr_dates])
        mod = fit_logistic_lbfgs(Xtr, ytr)
        p = pred_logistic(dd[te]["X"][:, cols], mod)
        y = dd[te]["y"]
        ber = 0.5 * (float(np.mean(p[y == 1] < 0.5)) + float(np.mean(p[y == 0] >= 0.5)))
        per_date[te] = dict(ber=ber, auc=roc_auc_exact(y, p), n1=dd[te]["n1"], n0=dd[te]["n0"])
        models[te] = mod
        probs[te] = p
    return per_date, models, probs


def summarize_paired_diff(vals: list[float], per_date_map: dict[str, float]) -> dict:
    p_val, p_meth = exact_sign_flip_p(vals)
    m = float(np.mean(vals))
    return dict(
        n_dates=len(vals),
        mean=m,
        ci95=ci95(vals) if len(vals) >= 2 else None,
        p_date=p_val,
        p_method=p_meth,
        n_pos=int(sum(v > 0 for v in vals)),
        n_neg=int(sum(v < 0 for v in vals)),
        per_date=per_date_map,
    )


def run_selftest() -> None:
    print("Running s09_wideband_hear.py --selftest ...")
    # 1) Orthogonal absorption projection
    rng = np.random.default_rng(7)
    raw = rng.normal(size=16)
    zm = raw - raw.mean()
    sm = P_ABS @ zm
    rs = zm - sm
    if not np.allclose(sm + rs, zm, atol=1e-12):
        raise RuntimeError("Absorption decomposition does not sum back")
    if abs(float(np.dot(sm, rs))) > 1e-11:
        raise RuntimeError("Absorption slope and residual not orthogonal")
    pure_abs = 2.0 - 0.4 * FC_WB_KHZ - 0.015 * (FC_WB_KHZ ** 2)
    pure_abs -= pure_abs.mean()
    if float(np.linalg.norm(pure_abs - P_ABS @ pure_abs)) > 1e-11:
        raise RuntimeError("Pure quadratic absorption not eliminated by detrending")
    print("  [PASS 1/3] Absorption projection orthogonality & exact [1,f,f^2] annihilation")

    # 2) Extreme synthetic outlier L-BFGS-B convergence
    x_pos = np.r_[np.zeros(3968), np.full(32, 50.0)]
    x_neg = np.full(4000, 2.0)
    X_ex = np.column_stack([np.r_[x_pos, x_neg], np.r_[x_pos, x_neg]])
    y_ex = np.r_[np.ones(4000, dtype=int), np.zeros(4000, dtype=int)]
    mod = fit_logistic_lbfgs(X_ex, y_ex)
    auc_ex = roc_auc_exact(y_ex, pred_logistic(X_ex, mod))
    if auc_ex < 0.98:
        raise RuntimeError(f"Extreme L-BFGS-B AUC too low: {auc_ex}")
    print(f"  [PASS 2/3] Scaled exact-gradient L-BFGS-B converged cleanly on extreme outliers (AUC={auc_ex:.3f})")

    # 3) Exact 2^N sign flip
    p6, meth6 = exact_sign_flip_p([0.1, 0.2, 0.15, 0.08, 0.12, 0.09])
    if abs(p6 - 2.0 / 64.0) > 1e-12 or meth6 != "exact_2^6":
        raise RuntimeError(f"Exact sign-flip mismatch: {p6}, {meth6}")
    print(f"  [PASS 3/3] Vectorized exact sign-flip verified ({meth6} -> p={p6:.6f})")
    print("ALL 3 SELFTESTS PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--s09-dir", type=pathlib.Path)
    ap.add_argument("--sha256", type=pathlib.Path)
    ap.add_argument("--from-rows", type=pathlib.Path)
    ap.add_argument("--export-rows", type=pathlib.Path)
    ap.add_argument("--out-json", type=pathlib.Path)
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return

    if args.from_rows:
        if args.s09_dir or args.sha256 or args.export_rows:
            raise SystemExit("--from-rows cannot be combined with --s09-dir, --sha256, or --export-rows.")
        if not args.out_json:
            raise SystemExit("Provide --from-rows and --out-json (or --selftest).")
    elif not (args.s09_dir and args.sha256 and args.out_json):
        raise SystemExit("Provide (--s09-dir and --sha256) or --from-rows, plus --out-json (or --selftest).")

    t0 = time.time()
    records: dict[str, dict] = {}
    date_summary = {}
    if args.from_rows:
        print(f"Loading 19 blind S09 dates from committed decisive rows in {args.from_rows}...", flush=True)
        records = load_records_from_rows(args.from_rows)
        for dt, rec in sorted(records.items()):
            date_summary[dt] = dict(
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
        expected_hashes = verify_sha256_manifest(args.s09_dir, args.sha256)
        pinned_dates = sorted({pathlib.Path(rel).parts[0] for rel in expected_hashes})
        sos_det = butter(4, [2000.0, 20000.0], btype="bandpass", fs=FS, output="sos")
        sos_16 = butter(4, [2000.0, 7500.0], btype="bandpass", fs=FS, output="sos")
        sos_wb = butter(4, [2000.0, 45000.0], btype="bandpass", fs=FS, output="sos")

        # Restrict strictly to directories pinned in the verified SHA-256 manifest and exclude 2023-12-15
        date_dirs = [args.s09_dir / dt for dt in pinned_dates if dt != "2023-12-15"]
        for d_dir in date_dirs:
            if not (d_dir / "meta.json").exists():
                raise FileNotFoundError(f"Missing meta.json for pinned date directory: {d_dir}")
        print(f"Processing {len(date_dirs)} blind S09 dates (2023-12-15 strictly excluded)...", flush=True)

        for d_dir in date_dirs:
            rec = process_date(d_dir, sos_det, sos_16, sos_wb)
            dt = rec["date"]
            if dt == "2023-12-15":
                raise RuntimeError(f"Development date 2023-12-15 found inside {d_dir}/meta.json")
            if dt != d_dir.name or dt in records:
                raise RuntimeError(f"Invalid or duplicate date {dt!r} in directory {d_dir.name!r}")
            records[dt] = rec
            date_summary[dt] = dict(
                ref_buoy=rec["ref_buoy"],
                other_buoys=rec["other_buoys"],
                ref_depth_m=rec["buoys"][rec["ref_buoy"]]["array_depth_m"],
                other_depths_m={b: rec["buoys"][b]["array_depth_m"] for b in rec["other_buoys"]},
                n_coh=rec["n_coh"],
                n_sw_tracks=rec["n_sw_tracks"],
                n_sw_clicks=rec["n_sw_clicks"],
                n_4buoy_localized_tracks=len(rec["track_range_m"]),
            )
            print(
                f"  {dt}: ref=Rec-{rec['ref_buoy']} ({date_summary[dt]['ref_depth_m']}m), "
                f"coh={rec['n_coh']}, SW_tracks={rec['n_sw_tracks']}, SW_clicks={rec['n_sw_clicks']}, "
                f"4buoy_3D={len(rec['track_range_m'])}",
                flush=True,
            )
        if args.export_rows:
            export_decisive_rows(records, args.export_rows)
            print(f"Exported decisive rows to {args.export_rows}", flush=True)

    # Build SHORT, MEDIUM, LONG regimes (all 1:1 dt-matched)
    dd_s = build_regime(records, 0.05, 2.50, 0.25)
    dd_m = build_regime(records, 5.0, 20.0, 2.0)
    dd_l = build_regime(records, 20.0, 60.0, 2.0)

    both_sl = sorted(set(dd_s) & set(dd_l))
    all_three = sorted(set(dd_s) & set(dd_m) & set(dd_l))
    print(f"\nEligible paired multi-whale dates: SHORT={len(dd_s)}, MEDIUM={len(dd_m)}, LONG={len(dd_l)}, S&L={len(both_sl)}, all3={len(all_three)}", flush=True)

    regimes_out = {}
    lodo_models = {}
    lodo_probs = {}
    for rname, dd in (("SHORT", dd_s), ("MEDIUM", dd_m), ("LONG", dd_l)):
        dates = sorted(dd.keys())
        dt_aucs = {d: roc_auc_exact(dd[d]["y"], dd[d]["dt"]) for d in dates}
        r_res = dict(
            n_dates=len(dates),
            dates=dates,
            dt_sanity_auc_mean=float(np.mean(list(dt_aucs.values()))) if dates else None,
            dt_sanity_per_date=dt_aucs,
            lodo={},
        )
        lodo_models[rname] = {}
        lodo_probs[rname] = {}
        if len(dates) >= 2:
            for mn, cols in MODEL_COLS.items():
                per_d, mods_d, probs_d = run_lodo(dd, cols, dates)
                bers = [per_d[d]["ber"] for d in dates]
                aucs = [per_d[d]["auc"] for d in dates]
                r_res["lodo"][mn] = dict(
                    mean_ber=float(np.mean(bers)),
                    ci95_ber=ci95(bers),
                    mean_auc=float(np.mean(aucs)),
                    ci95_auc=ci95(aucs),
                    per_date=per_d,
                )
                lodo_models[rname][mn] = mods_d
                lodo_probs[rname][mn] = probs_d
        regimes_out[rname] = r_res

    # H1_TRANSFER: SHORT -> LONG decay on paired S&L dates
    dt_s_ok = regimes_out["SHORT"]["dt_sanity_auc_mean"] is not None and DT_LO <= regimes_out["SHORT"]["dt_sanity_auc_mean"] <= DT_HI
    dt_l_ok = regimes_out["LONG"]["dt_sanity_auc_mean"] is not None and DT_LO <= regimes_out["LONG"]["dt_sanity_auc_mean"] <= DT_HI
    h1_decay = {}
    if len(both_sl) >= 2:
        for mn in MODEL_COLS:
            sh_pd = regimes_out["SHORT"]["lodo"][mn]["per_date"]
            lg_pd = regimes_out["LONG"]["lodo"][mn]["per_date"]
            drops_map = {d: sh_pd[d]["auc"] - lg_pd[d]["auc"] for d in both_sl}
            rises_map = {d: lg_pd[d]["ber"] - sh_pd[d]["ber"] for d in both_sl}
            drops = [drops_map[d] for d in both_sl]
            rises = [rises_map[d] for d in both_sl]
            p_a, pm = exact_sign_flip_p(drops)
            p_b, _ = exact_sign_flip_p(rises)
            m_drop = float(np.mean(drops))
            passed_mod = bool(len(both_sl) >= 8 and dt_s_ok and dt_l_ok and m_drop >= 0.08 and p_a < 0.05)
            h1_decay[mn] = dict(
                n_dates=len(both_sl),
                auc_short=float(np.mean([sh_pd[d]["auc"] for d in both_sl])),
                auc_long=float(np.mean([lg_pd[d]["auc"] for d in both_sl])),
                mean_auc_drop=m_drop,
                ci95_auc_drop=ci95(drops),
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
    h1_verdict = (
        "PASS_H1_TRANSFER"
        if (h1_decay.get("M_AMP16", {}).get("passed_model_gate") and h1_decay.get("M_SPEC16", {}).get("passed_model_gate"))
        else "FAIL_OR_UNDERPOWERED"
    )

    # H2_WIDEBAND_GAIN: SPEC_WB - SPEC16 on LONG (and also on SHORT for context)
    lg_dates = regimes_out["LONG"]["dates"]
    h2_out = {}
    if len(lg_dates) >= 2:
        wb_pd = regimes_out["LONG"]["lodo"]["M_SPEC_WB"]["per_date"]
        s16_pd = regimes_out["LONG"]["lodo"]["M_SPEC16"]["per_date"]
        sl_pd = regimes_out["LONG"]["lodo"]["M_SLOPE_WB"]["per_date"]
        rs_pd = regimes_out["LONG"]["lodo"]["M_RESID_WB"]["per_date"]
        diff_wb_16 = {d: wb_pd[d]["auc"] - s16_pd[d]["auc"] for d in lg_dates}
        diff_wb_sl = {d: wb_pd[d]["auc"] - sl_pd[d]["auc"] for d in lg_dates}
        diff_sl_rs = {d: sl_pd[d]["auc"] - rs_pd[d]["auc"] for d in lg_dates}
        sum_wb_16 = summarize_paired_diff([diff_wb_16[d] for d in lg_dates], diff_wb_16)
        sum_wb_sl = summarize_paired_diff([diff_wb_sl[d] for d in lg_dates], diff_wb_sl)
        sum_sl_rs = summarize_paired_diff([diff_sl_rs[d] for d in lg_dates], diff_sl_rs)
        h2_pass = bool(len(lg_dates) >= 8 and sum_wb_16["mean"] >= 0.05 and sum_wb_16["p_date"] < 0.05)
        h2_out = dict(
            wb_minus_spec16_LONG=sum_wb_16,
            wb_minus_slope_LONG=sum_wb_sl,
            slope_minus_resid_LONG=sum_sl_rs,
            verdict="PASS_H2_WIDEBAND_GAIN" if h2_pass else "FAIL_OR_UNDERPOWERED",
        )

    # H3a: Within-date Spearman(r_ref, HF_tilt) and Spearman(r_ref, pk16) across 4-buoy localized tracks
    h3a_tilt: dict[str, float] = {}
    h3a_pk: dict[str, float] = {}
    h3a_counts: dict[str, int] = {}
    for dt, rec in sorted(records.items()):
        rmap = rec["track_range_m"]
        if len(rmap) >= 4:
            wids = sorted(rmap.keys())
            rs = [rmap[w] for w in wids]
            tilts = [rec["track_meta"][w]["med_hf_tilt"] for w in wids]
            pks_w = [rec["track_meta"][w]["med_pk16"] for w in wids]
            rt = float(spearmanr(rs, tilts).statistic)
            rp = float(spearmanr(rs, pks_w).statistic)
            if math.isfinite(rt) and math.isfinite(rp):
                h3a_tilt[dt] = rt
                h3a_pk[dt] = rp
                h3a_counts[dt] = len(wids)
    h3a_tilt_sum = summarize_paired_diff(list(h3a_tilt.values()), h3a_tilt) if len(h3a_tilt) >= 2 else dict(n_dates=len(h3a_tilt), per_date=h3a_tilt)
    h3a_pk_sum = summarize_paired_diff(list(h3a_pk.values()), h3a_pk) if len(h3a_pk) >= 2 else dict(n_dates=len(h3a_pk), per_date=h3a_pk)
    h3a_pass = bool(h3a_tilt_sum.get("n_dates", 0) >= 2 and h3a_tilt_sum.get("mean", 1.0) < 0.0 and h3a_tilt_sum.get("p_date", 1.0) < 0.05)
    h3a_out = dict(
        n_dates=len(h3a_tilt),
        tracks_per_date=h3a_counts,
        spearman_r_vs_hf_tilt=h3a_tilt_sum,
        spearman_r_vs_pk16=h3a_pk_sum,
        verdict="PASS_H3a_RANGE_SLOPE_LINK" if h3a_pass else "FAIL_OR_UNDERPOWERED",
    )

    # H3b: 4-buoy range-matched (|Δr| <= 400 m) vs range-separated (|Δr| >= 800 m) LONG negative pairs (using held-out LODO probs!)
    h3b_range_ctrl = {}
    for mn in ("M_AMP16", "M_SPEC16", "M_SPEC_WB", "M_SLOPE_WB", "M_RESID_WB", "M_IPI_WB"):
        near_aucs, far_aucs = {}, {}
        near_dt, far_dt = {}, {}
        for dt in lg_dates:
            rmap = records[dt]["track_range_m"]
            if len(rmap) < 2:
                continue
            y_d = dd_l[dt]["y"]
            dt_d = dd_l[dt]["dt"]
            p_d = lodo_probs["LONG"][mn][dt]
            wp = dd_l[dt]["wh_pairs"]
            pos_idx = [k for k in range(len(y_d)) if y_d[k] == 1 and wp[k][0] in rmap]
            near_neg = [k for k in range(len(y_d)) if y_d[k] == 0 and wp[k][0] in rmap and wp[k][1] in rmap and abs(rmap[wp[k][0]] - rmap[wp[k][1]]) <= 400.0]
            far_neg = [k for k in range(len(y_d)) if y_d[k] == 0 and wp[k][0] in rmap and wp[k][1] in rmap and abs(rmap[wp[k][0]] - rmap[wp[k][1]]) >= 800.0]
            if len(pos_idx) >= 20 and len(near_neg) >= 20:
                sel = pos_idx + near_neg
                near_aucs[dt] = roc_auc_exact(y_d[sel], p_d[sel])
                near_dt[dt] = roc_auc_exact(y_d[sel], dt_d[sel])
            if len(pos_idx) >= 20 and len(far_neg) >= 20:
                sel = pos_idx + far_neg
                far_aucs[dt] = roc_auc_exact(y_d[sel], p_d[sel])
                far_dt[dt] = roc_auc_exact(y_d[sel], dt_d[sel])
        shared_nf = sorted(set(near_aucs) & set(far_aucs))
        h3b_range_ctrl[mn] = dict(
            near_le_400m=dict(
                n_dates=len(near_aucs),
                mean_auc=float(np.mean(list(near_aucs.values()))) if near_aucs else None,
                dt_sanity_mean=float(np.mean(list(near_dt.values()))) if near_dt else None,
                per_date=near_aucs,
            ),
            far_ge_800m=dict(
                n_dates=len(far_aucs),
                mean_auc=float(np.mean(list(far_aucs.values()))) if far_aucs else None,
                dt_sanity_mean=float(np.mean(list(far_dt.values()))) if far_dt else None,
                per_date=far_aucs,
            ),
            far_minus_near_paired=summarize_paired_diff([far_aucs[d] - near_aucs[d] for d in shared_nf], {d: far_aucs[d] - near_aucs[d] for d in shared_nf}) if len(shared_nf) >= 2 else dict(n_dates=len(shared_nf)),
        )

    # H3c & H4: Cross-buoy same-click correlation AND cross-buoy SHORT/LONG attribution (same-depth vs cross-depth partner!)
    same_depth_ipi, cross_depth_ipi = {}, {}
    same_depth_bull, cross_depth_bull = {}, {}
    same_depth_tilt, cross_depth_tilt = {}, {}
    cb_partner_info = {"same_depth": {}, "cross_depth": {}}
    cb_dt_sanity = {
        "same_depth": {"SHORT": {}, "LONG": {}},
        "cross_depth": {"SHORT": {}, "LONG": {}},
    }
    cb_eval = {
        "same_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)},
        "cross_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)},
    }
    sb_matched_eval = {
        "same_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)},
        "cross_depth": {"SHORT": defaultdict(dict), "LONG": defaultdict(dict)},
    }

    rng_cb = np.random.default_rng(SEED)
    for dt in sorted(records.keys()):
        rec = records[dt]
        ref_b = rec["ref_buoy"]
        d_ref = rec["buoys"][ref_b]["array_depth_m"]
        if d_ref is None:
            continue
        cs = rec["sw_clicks"]
        spans = rec["spans"]
        # Active-overlap mask on ref_buoy SW clicks (consistent with Section 2.3)
        n_cs = len(cs)
        ov_cs = np.zeros(n_cs, dtype=bool)
        if n_cs >= 2:
            ts_all = np.array([c["t"] for c in cs], dtype=np.float64)
            ws_all = np.array([c["whale"] for c in cs], dtype=np.int64)
            taus_all = np.stack([c["tau"] for c in cs], axis=0)
            for i in range(n_cs):
                lo = int(np.searchsorted(ts_all, ts_all[i] - 10.0, "left"))
                hi = int(np.searchsorted(ts_all, ts_all[i] + 10.0, "right"))
                for j in range(lo, hi):
                    if ws_all[j] != ws_all[i] and float(np.linalg.norm(taus_all[i] - taus_all[j])) >= 0.080:
                        ov_cs[i] = True
                        break
        # Pick best same-depth (|Δd| <= 3 m) and best cross-depth (|Δd| >= 5 m) partner by matched click count
        best_sd, best_cd = None, None
        for ob in rec["other_buoys"]:
            d_ob = rec["buoys"][ob]["array_depth_m"]
            if d_ob is None:
                continue
            pm = rec["partner_matches"][ob]
            if len(pm) < 30:
                continue
            dd_m = abs(d_ob - d_ref)
            if dd_m <= 3.0 and (best_sd is None or len(pm) > len(rec["partner_matches"][best_sd])):
                best_sd = ob
            if dd_m >= 5.0 and (best_cd is None or len(pm) > len(rec["partner_matches"][best_cd])):
                best_cd = ob

        for tag, ob in (("same_depth", best_sd), ("cross_depth", best_cd)):
            if ob is None:
                continue
            pm = rec["partner_matches"][ob]
            cb_partner_info[tag][dt] = dict(
                ref_buoy=ref_b,
                ref_depth_m=d_ref,
                partner_buoy=ob,
                partner_depth_m=rec["buoys"][ob]["array_depth_m"],
                n_matched_clicks=len(pm),
            )
            r_ipi = float(spearmanr([cs[i]["ipi_2_9"] for i, _ in pm], [po["ipi_2_9"] for _, po in pm]).statistic)
            r_bull = float(spearmanr([cs[i]["ipi_bull"] for i, _ in pm], [po["ipi_bull"] for _, po in pm]).statistic)
            r_tilt = float(spearmanr([cs[i]["hf_tilt"] for i, _ in pm], [po["hf_tilt"] for _, po in pm]).statistic)
            if tag == "same_depth":
                if math.isfinite(r_ipi): same_depth_ipi[dt] = r_ipi
                if math.isfinite(r_bull): same_depth_bull[dt] = r_bull
                if math.isfinite(r_tilt): same_depth_tilt[dt] = r_tilt
            else:
                if math.isfinite(r_ipi): cross_depth_ipi[dt] = r_ipi
                if math.isfinite(r_bull): cross_depth_bull[dt] = r_bull
                if math.isfinite(r_tilt): cross_depth_tilt[dt] = r_tilt

            # Evaluate held-out LODO models on exact active-overlap matched-click pairs (same-buoy vs cross-buoy)
            pm_s = sorted((z for z in pm if ov_cs[z[0]]), key=lambda z: cs[z[0]]["t"])
            if len(pm_s) < 20:
                continue
            ts_m = np.array([cs[i]["t"] for i, _ in pm_s], dtype=np.float64)
            ws_m = np.array([cs[i]["whale"] for i, _ in pm_s], dtype=np.int64)
            taus_m = np.stack([cs[i]["tau"] for i, _ in pm_s], axis=0)
            for rname, dmin, dmax, bw in (("SHORT", 0.05, 2.50, 0.25), ("LONG", 20.0, 60.0, 2.0)):
                if dt not in lodo_models[rname].get("M_AMP16", {}):
                    continue
                pi, ni = [], []
                for a_k in range(len(pm_s)):
                    lo = int(np.searchsorted(ts_m, ts_m[a_k] + dmin, "left"))
                    hi = int(np.searchsorted(ts_m, ts_m[a_k] + dmax, "right"))
                    for b_k in range(lo, hi):
                        if ws_m[b_k] == ws_m[a_k]:
                            pi.append((a_k, b_k))
                        elif float(np.linalg.norm(taus_m[a_k] - taus_m[b_k])) >= 0.080:
                            sa, sb = spans[int(ws_m[a_k])], spans[int(ws_m[b_k])]
                            if min(sa[1], sb[1]) >= max(sa[0], sb[0]):
                                ni.append((a_k, b_k))
                if len(pi) < MIN_PAIRS_CLASS or len(ni) < MIN_PAIRS_CLASS:
                    continue
                if len(pi) > FILE_PRECAP:
                    pi = [pi[k] for k in rng_cb.choice(len(pi), FILE_PRECAP, replace=False)]
                if len(ni) > FILE_PRECAP:
                    ni = [ni[k] for k in rng_cb.choice(len(ni), FILE_PRECAP, replace=False)]
                pb_m: dict[int, list[int]] = defaultdict(list)
                nb_m: dict[int, list[int]] = defaultdict(list)
                for k, (a_k, b_k) in enumerate(pi):
                    pb_m[int((ts_m[b_k] - ts_m[a_k]) // bw)].append(k)
                for k, (a_k, b_k) in enumerate(ni):
                    nb_m[int((ts_m[b_k] - ts_m[a_k]) // bw)].append(k)
                mpi, mni = [], []
                for bk in sorted(set(pb_m) & set(nb_m)):
                    cnt = min(len(pb_m[bk]), len(nb_m[bk]))
                    mpi.extend(rng_cb.choice(pb_m[bk], cnt, replace=False).tolist())
                    mni.extend(rng_cb.choice(nb_m[bk], cnt, replace=False).tolist())
                if len(mpi) < MIN_PAIRS_CLASS:
                    continue
                if len(mpi) > MAX_PAIRS_CLASS:
                    sel = rng_cb.choice(len(mpi), MAX_PAIRS_CLASS, replace=False)
                    mpi, mni = [mpi[k] for k in sel], [mni[k] for k in sel]
                pairs_m = [pi[k] for k in mpi] + [ni[k] for k in mni]
                y_m = np.array([1] * len(mpi) + [0] * len(mni), dtype=np.int64)
                dt_m = np.array([ts_m[b_k] - ts_m[a_k] for a_k, b_k in pairs_m], dtype=np.float64)
                cb_dt_sanity[tag][rname][dt] = roc_auc_exact(y_m, dt_m)
                X_sb = np.vstack([pair_feature_vec(cs[pm_s[a_k][0]], cs[pm_s[b_k][0]]) for a_k, b_k in pairs_m])
                X_cb = np.vstack([pair_feature_vec(cs[pm_s[a_k][0]], pm_s[b_k][1]) for a_k, b_k in pairs_m])
                for mn, cols in MODEL_COLS.items():
                    mod = lodo_models[rname][mn][dt]
                    sb_matched_eval[tag][rname][mn][dt] = roc_auc_exact(y_m, pred_logistic(X_sb[:, cols], mod))
                    cb_eval[tag][rname][mn][dt] = roc_auc_exact(y_m, pred_logistic(X_cb[:, cols], mod))

    # Summarize cross-buoy & H4
    shared_ipi_dates = sorted(set(same_depth_ipi) & set(cross_depth_ipi))
    h4_corr_diff = (
        summarize_paired_diff(
            [same_depth_ipi[d] - cross_depth_ipi[d] for d in shared_ipi_dates],
            {d: same_depth_ipi[d] - cross_depth_ipi[d] for d in shared_ipi_dates},
        )
        if len(shared_ipi_dates) >= 2
        else dict(n_dates=len(shared_ipi_dates))
    )
    cb_summary = {}
    for tag in ("same_depth", "cross_depth"):
        cb_summary[tag] = {"partner_info": cb_partner_info[tag]}
        for rname in ("SHORT", "LONG"):
            dts_r = cb_dt_sanity[tag][rname]
            cb_summary[tag][rname] = {
                "dt_sanity_auc_mean": float(np.mean(list(dts_r.values()))) if dts_r else None,
                "models": {},
            }
            for mn in MODEL_COLS:
                d_cb = cb_eval[tag][rname][mn]
                d_sb = sb_matched_eval[tag][rname][mn]
                ds = sorted(d_cb.keys())
                cb_summary[tag][rname]["models"][mn] = dict(
                    n_dates=len(ds),
                    same_buoy_mean_auc=float(np.mean([d_sb[d] for d in ds])) if ds else None,
                    cross_buoy_mean_auc=float(np.mean([d_cb[d] for d in ds])) if ds else None,
                    per_date_same_buoy=d_sb,
                    per_date_cross_buoy=d_cb,
                )

    # H4 cross-buoy LONG vs same-buoy SHORT drop on M_IPI_WB (cross_depth & same_depth)
    h4_ipi_drops = {}
    for tag in ("same_depth", "cross_depth"):
        sb_s = sb_matched_eval[tag]["SHORT"]["M_IPI_WB"]
        cb_l = cb_eval[tag]["LONG"]["M_IPI_WB"]
        ds = sorted(set(sb_s) & set(cb_l))
        h4_ipi_drops[tag] = (
            summarize_paired_diff([sb_s[d] - cb_l[d] for d in ds], {d: sb_s[d] - cb_l[d] for d in ds})
            if len(ds) >= 2
            else dict(n_dates=len(ds))
        )
    h4_pass = bool(
        h4_corr_diff.get("n_dates", 0) >= 2
        and h4_corr_diff.get("mean", -1.0) > 0.0
        and h4_corr_diff.get("p_date", 1.0) < 0.05
        and h4_ipi_drops["cross_depth"].get("n_dates", 0) >= 2
        and h4_ipi_drops["cross_depth"].get("mean", -1.0) >= 0.08
        and h4_ipi_drops["cross_depth"].get("p_date", 1.0) < 0.05
    )

    out = dict(
        source="S09 WhaleSonic (100 kHz, 19 blind dates; dev date 2023-12-15 strictly excluded)",
        plan_commit="304c3147b",
        date_summary=date_summary,
        regimes=regimes_out,
        H1_transfer=dict(models=h1_decay, verdict=h1_verdict),
        H2_wideband_gain=h2_out,
        H3_absorption_vs_voice=dict(
            H3a_range_vs_hf_tilt=h3a_out,
            H3b_range_matched_LONG=h3b_range_ctrl,
            H3c_cross_buoy_attribution=cb_summary,
        ),
        H4_ipi_depth_trap=dict(
            same_depth_ipi_corr=dict(n_dates=len(same_depth_ipi), mean=float(np.mean(list(same_depth_ipi.values()))) if same_depth_ipi else None, per_date=same_depth_ipi),
            cross_depth_ipi_corr=dict(n_dates=len(cross_depth_ipi), mean=float(np.mean(list(cross_depth_ipi.values()))) if cross_depth_ipi else None, per_date=cross_depth_ipi),
            same_minus_cross_depth_ipi_corr=h4_corr_diff,
            same_depth_bull_corr=dict(n_dates=len(same_depth_bull), mean=float(np.mean(list(same_depth_bull.values()))) if same_depth_bull else None, per_date=same_depth_bull),
            cross_depth_bull_corr=dict(n_dates=len(cross_depth_bull), mean=float(np.mean(list(cross_depth_bull.values()))) if cross_depth_bull else None, per_date=cross_depth_bull),
            same_depth_tilt_corr=dict(n_dates=len(same_depth_tilt), mean=float(np.mean(list(same_depth_tilt.values()))) if same_depth_tilt else None, per_date=same_depth_tilt),
            cross_depth_tilt_corr=dict(n_dates=len(cross_depth_tilt), mean=float(np.mean(list(cross_depth_tilt.values()))) if cross_depth_tilt else None, per_date=cross_depth_tilt),
            ipi_same_short_minus_cross_long=h4_ipi_drops,
            verdict="PASS_H4_IPI_DEPTH_TRAP" if h4_pass else "FAIL_OR_UNDERPOWERED",
        ),
        elapsed_s=round(time.time() - t0, 1),
    )
    if args.from_rows:
        out["input_mode"] = "committed_decisive_rows"
    args.out_json.write_text(json.dumps(out, indent=2) + "\n")
    print(f"\n=== COMPLETED S09 100 kHz BLIND EVALUATION in {out['elapsed_s']}s ===")
    print(f"H1_transfer: {h1_verdict} (n={len(both_sl)})")
    for mn, v in h1_decay.items():
        print(f"  {mn:11s}: S={v['auc_short']:.4f} -> L={v['auc_long']:.4f} (drop {v['mean_auc_drop']:+.4f}, {v['n_decayed']}/{v['n_dates']}, p={v['p_auc']:.6f})")
    if h2_out:
        w16 = h2_out["wb_minus_spec16_LONG"]
        wsl = h2_out["wb_minus_slope_LONG"]
        slr = h2_out["slope_minus_resid_LONG"]
        print(f"H2_wideband: {h2_out['verdict']} | SPEC_WB-SPEC16={w16['mean']:+.4f} ({w16['n_pos']}/{w16['n_dates']}, p={w16['p_date']:.6f}) | WB-SLOPE={wsl['mean']:+.4f} (p={wsl['p_date']:.6f}) | SLOPE-RESID={slr['mean']:+.4f} (p={slr['p_date']:.6f})")


if __name__ == "__main__":
    main()
