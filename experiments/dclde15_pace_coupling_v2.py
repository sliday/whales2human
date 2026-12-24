#!/usr/bin/env python3
"""Pre-EVAL amended v2 scorer for DCLDE 2015 (SDCLDE15) multi-train click-pace coupling.

Only change vs frozen v1 (commit 0d03d6334): MIN_CONCURRENT_FRAC 0.60 -> 0.20.

Streams one .x.flac file at a time from NOAA NCEI public GCS storage, records its full
64-char SHA-256, decodes only annotated Pm segments via ffmpeg stdout pipe (never writes
uncompressed WAV to disk), immediately deletes the raw .x.flac, and evaluates frozen
leave-one-date-out ridge forecasts of 10-s log-ICI changes.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import ssl
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

GCS_BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic"
USER_AGENT = "whales2human-open-data-scout/1.0"
MIN_FREE_BYTES = int(1.5 * 1024**3)
MAX_FILE_BYTES = int(500 * 1024**2)

# Frozen pre-registered thresholds
MIN_SEG_S = 60.0
MIN_CLICKS_SEG = 60
MIN_CLICKS_STREAM = 25
MIN_SEP_LOG10 = 0.25
MIN_CONCURRENT_FRAC = 0.20  # pre-EVAL amendment (v2); v1 was 0.60
MIN_BIN_ICIS = 3
BIN_S = 10.0
REFRACTORY_S = 0.015
MIN_AMP_ABS = 0.002
SNR_THRESH = 6.0
HF_RATIO_MAX_DB = 3.0
ICI_MIN_S = 0.25
ICI_MAX_S = 2.00
ECHO_LAG_MIN_S = 0.03
ECHO_LAG_MAX_S = 3.00
ECHO_BIN_S = 0.01
ECHO_Z_PRIMARY = 6.0
ECHO_Z_STRICT = 4.0
ECHO_FRAC_MIN = 0.15
RIDGE_LAMBDA = 1.0
MIN_ROWS_PER_DATE = 10
N_SHIFTS = 500
MIN_SHIFT_BINS = 6
SEED = 20261222
N_BOOT = 2000


def parse_segs(spec: str) -> list[tuple[float, float]]:
    out = []
    for part in spec.split(";"):
        part = part.strip()
        if not part:
            continue
        a, b = part.split("-")
        ta, tb = float(a), float(b)
        if tb > ta:
            out.append((ta, tb))
    return out


def download_and_hash(gcs_key: str, dest: Path, expected_bytes: int) -> tuple[str, int]:
    if expected_bytes > MAX_FILE_BYTES:
        raise RuntimeError(f"Refusing download >500 MB: {gcs_key} ({expected_bytes} B)")
    free = shutil.disk_usage(dest.parent).free
    if free < MIN_FREE_BYTES:
        raise RuntimeError(f"Insufficient free disk ({free / 1e9:.2f} GB < 1.5 GB)")
    url = f"{GCS_BASE}/{gcs_key}"
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    h = hashlib.sha256()
    n = 0
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        with urllib.request.urlopen(req, timeout=180, context=ctx) as r, open(tmp, "wb") as f:
            while True:
                buf = r.read(1024 * 1024)
                if not buf:
                    break
                h.update(buf)
                f.write(buf)
                n += len(buf)
        tmp.replace(dest)
    except Exception:
        if tmp.exists():
            tmp.unlink()
        raise
    return h.hexdigest(), n


def probe_flac(ffmpeg: str, path: Path) -> tuple[int, float]:
    """Read actual sample rate and duration from ffmpeg stderr (no ffprobe dependency)."""
    p = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    txt = p.stderr
    m_sr = re.search(r"(\d+)\s*Hz", txt)
    if not m_sr:
        raise RuntimeError(f"Could not parse sample rate for {path.name}: {txt[:400]}")
    sr = int(m_sr.group(1))
    m_dur = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", txt)
    if m_dur:
        dur = int(m_dur.group(1)) * 3600 + int(m_dur.group(2)) * 60 + float(m_dur.group(3))
    else:
        dur = 0.0
    return sr, dur


def decode_segment(ffmpeg: str, path: Path, sr: int, start_s: float, dur_s: float) -> np.ndarray:
    """Decode one segment as mono float32 PCM directly into memory via stdout pipe."""
    cmd = [
        ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-ss",
        f"{start_s:.3f}",
        "-t",
        f"{dur_s:.3f}",
        "-i",
        str(path),
        "-ac",
        "1",
        "-f",
        "f32le",
        "-",
    ]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32)


def otsu_threshold_1d(vals: np.ndarray) -> tuple[float, float, float]:
    """1-D Otsu threshold on continuous log10 amplitudes using 64 histogram bins."""
    lo, hi = float(np.min(vals)), float(np.max(vals))
    if hi - lo < 1e-9:
        return lo, lo, lo
    hist, edges = np.histogram(vals, bins=64, range=(lo, hi))
    centers = 0.5 * (edges[:-1] + edges[1:])
    w0 = np.cumsum(hist).astype(np.float64)
    w1 = w0[-1] - w0
    sum0 = np.cumsum(hist * centers)
    sum_tot = sum0[-1]
    best_var = -1.0
    best_t = 0.5 * (lo + hi)
    best_m0, best_m1 = lo, hi
    for i in range(len(hist) - 1):
        if w0[i] <= 0 or w1[i] <= 0:
            continue
        m0 = sum0[i] / w0[i]
        m1 = (sum_tot - sum0[i]) / w1[i]
        var = w0[i] * w1[i] * (m0 - m1) ** 2
        if var > best_var:
            best_var = var
            best_t = float(edges[i + 1])
            best_m0, best_m1 = float(m0), float(m1)
    return best_t, best_m0, best_m1


def estimate_ipi_ms(seg: np.ndarray, sr: int) -> float:
    """Envelope autocorrelation peak in [1.8, 9.0] ms."""
    if len(seg) < int(0.011 * sr):
        return float("nan")
    env = np.abs(seg)
    env = env - np.mean(env)
    denom = float(np.dot(env, env))
    if denom <= 1e-12:
        return float("nan")
    lo = max(1, int(round(0.0018 * sr)))
    hi = min(len(env) - 1, int(round(0.0090 * sr)))
    if hi <= lo:
        return float("nan")
    # Fast FFT autocorrelation
    nfft = 1 << (2 * len(env) - 1).bit_length()
    spec = np.fft.rfft(env, n=nfft)
    ac = np.fft.irfft(spec * np.conj(spec), n=nfft)[: hi + 1] / denom
    sl = ac[lo : hi + 1]
    idx = int(np.argmax(sl))
    if float(sl[idx]) < 0.25:
        return float("nan")
    return 1000.0 * (lo + idx) / sr


def detect_clicks_in_file_segment(ffmpeg: str, path: Path, sr: int, seg_start_s: float, seg_dur_s: float) -> dict[str, np.ndarray]:
    """Stream-decode and detect sperm whale clicks in 60-s chunks (low RAM footprint)."""
    nyq = 0.5 * sr
    sos_main = butter(4, [2000.0 / nyq, min(15000.0 / nyq, 0.99)], btype="bandpass", output="sos")
    sos_lo = butter(4, [2000.0 / nyq, min(12000.0 / nyq, 0.99)], btype="bandpass", output="sos")
    hi_top = min(45000.0 / nyq, 0.99)
    sos_hi = butter(4, [18000.0 / nyq, hi_top], btype="bandpass", output="sos")

    t_list, amp_list, snr_list, hf_list, ipi_list = [], [], [], [], []
    chunk_s = 60.0
    blk_n = int(BIN_S * sr)
    ref_n = max(1, int(round(REFRACTORY_S * sr)))
    win_pre = int(round(0.001 * sr))
    win_post_hf = int(round(0.004 * sr))
    win_post_ipi = int(round(0.014 * sr))

    off_s = 0.0
    while off_s < seg_dur_s:
        cur_s = min(chunk_s, seg_dur_s - off_s)
        if cur_s < 1.0:
            break
        xc = decode_segment(ffmpeg, path, sr, seg_start_s + off_s, cur_s)
        if len(xc) < int(1.0 * sr):
            off_s += cur_s
            continue
        xm = sosfiltfilt(sos_main, xc)
        xl = sosfiltfilt(sos_lo, xc)
        xh = sosfiltfilt(sos_hi, xc)
        abs_m = np.abs(xm)
        # Per-10-s robust noise floor
        for b0 in range(0, len(xc), blk_n):
            b1 = min(len(xc), b0 + blk_n)
            if b1 - b0 < sr:
                continue
            sub = abs_m[b0:b1]
            sigma = float(1.4826 * np.median(sub))
            thr = max(SNR_THRESH * sigma, MIN_AMP_ABS)
            peaks, _ = find_peaks(sub, height=thr, distance=ref_n)
            for p in peaks:
                g = b0 + int(p)
                a0 = max(0, g - win_pre)
                a1 = min(len(xc), g + win_post_hf)
                rms_lo = float(np.sqrt(np.mean(xl[a0:a1] ** 2))) + 1e-12
                rms_hi = float(np.sqrt(np.mean(xh[a0:a1] ** 2))) + 1e-12
                hf_db = 20.0 * math.log10(rms_hi / rms_lo)
                if hf_db > HF_RATIO_MAX_DB:
                    continue
                i1 = min(len(xc), g + win_post_ipi)
                ipi = estimate_ipi_ms(xm[a0:i1], sr)
                t_list.append(seg_start_s + off_s + g / sr)
                amp_list.append(float(sub[p]))
                snr_list.append(float(sub[p] / max(sigma, 1e-12)))
                hf_list.append(hf_db)
                ipi_list.append(ipi)
        off_s += cur_s

    return {
        "t": np.asarray(t_list, dtype=np.float64),
        "amp": np.asarray(amp_list, dtype=np.float64),
        "snr": np.asarray(snr_list, dtype=np.float64),
        "hf_db": np.asarray(hf_list, dtype=np.float64),
        "ipi_ms": np.asarray(ipi_list, dtype=np.float64),
    }


def echo_crosscorr(t_a: np.ndarray, t_b: np.ndarray) -> tuple[float, float, float]:
    """Compute cross-correlogram echo peak stats in |dt| in [0.03, 3.00] s (10 ms bins)."""
    if len(t_a) == 0 or len(t_b) == 0:
        return 0.0, 0.0, 0.0
    n_half = int(round(ECHO_LAG_MAX_S / ECHO_BIN_S))
    n_bins = 2 * n_half + 1
    hist = np.zeros(n_bins, dtype=np.int64)
    j0 = 0
    nb = len(t_b)
    for ta in t_a:
        while j0 < nb and t_b[j0] < ta - ECHO_LAG_MAX_S:
            j0 += 1
        j = j0
        while j < nb and t_b[j] <= ta + ECHO_LAG_MAX_S:
            dt = t_b[j] - ta
            if abs(dt) >= ECHO_LAG_MIN_S:
                bi = int(round(dt / ECHO_BIN_S)) + n_half
                if 0 <= bi < n_bins:
                    hist[bi] += 1
            j += 1

    z_max = -1e9
    lag_max = 0.0
    frac_max = 0.0
    denom_min = max(1, min(len(t_a), len(t_b)))
    for bi in range(n_bins):
        lag = (bi - n_half) * ECHO_BIN_S
        if abs(lag) < ECHO_LAG_MIN_S:
            continue
        nbrs = []
        for dj in range(-10, 11):
            if abs(dj) <= 1:
                continue
            bj = bi + dj
            if 0 <= bj < n_bins and abs((bj - n_half) * ECHO_BIN_S) >= ECHO_LAG_MIN_S:
                nbrs.append(hist[bj])
        if len(nbrs) < 5:
            continue
        arr = np.asarray(nbrs, dtype=np.float64)
        med = float(np.median(arr))
        mad = float(1.4826 * np.median(np.abs(arr - med)))
        z = (float(hist[bi]) - med) / max(1.0, mad)
        if z > z_max:
            z_max = z
            lag_max = lag
            frac_max = float(hist[bi]) / denom_min
    if z_max < -1e8:
        return 0.0, 0.0, 0.0
    return float(z_max), float(frac_max), float(lag_max)


def bin_stream_log_ici(t_stream: np.ndarray, t0: float, n_bins: int) -> np.ndarray:
    vals: list[list[float]] = [[] for _ in range(n_bins)]
    if len(t_stream) >= 2:
        icis = np.diff(t_stream)
        starts = t_stream[:-1]
        for ts, ici in zip(starts, icis):
            if ICI_MIN_S <= ici <= ICI_MAX_S:
                k = int((ts - t0) // BIN_S)
                if 0 <= k < n_bins:
                    vals[k].append(math.log(ici))
    out = np.full(n_bins, np.nan, dtype=np.float64)
    for k, vs in enumerate(vals):
        if len(vs) >= MIN_BIN_ICIS:
            out[k] = float(np.median(vs))
    return out


def fit_ridge_std(X_tr: np.ndarray, y_tr: np.ndarray, X_te: np.ndarray, lam: float = RIDGE_LAMBDA) -> tuple[np.ndarray, np.ndarray]:
    """Standardize features on training set only, fit ridge with unpenalized intercept."""
    mu_y = float(np.mean(y_tr))
    if X_tr.shape[1] == 0:
        return np.full(len(X_te), mu_y), np.zeros(0)
    mu_x = np.mean(X_tr, axis=0)
    sd_x = np.std(X_tr, axis=0)
    sd_x = np.where(sd_x < 1e-12, 1.0, sd_x)
    Xs = (X_tr - mu_x) / sd_x
    Xt = (X_te - mu_x) / sd_x
    A = Xs.T @ Xs + lam * np.eye(Xs.shape[1])
    w = np.linalg.solve(A, Xs.T @ (y_tr - mu_y))
    return mu_y + Xt @ w, w


def score_lodo(rows: list[dict], cue_col: str, y_col: str = "dlog_ici_B_next", hist_cols: tuple[str, str] = ("dlog_ici_B_prev", "log_ici_B_prev")) -> dict:
    """Leave-one-date-out ridge evaluation (equal-date mean MSE)."""
    by_date: dict[str, list[dict]] = {}
    for r in rows:
        by_date.setdefault(r["date_utc"], []).append(r)
    dates = sorted(d for d, rs in by_date.items() if len(rs) >= MIN_ROWS_PER_DATE)
    if len(dates) < 2:
        return {"dates": len(dates), "rows": 0, "mse_base": float("nan"), "mse_full": float("nan"), "dmse": float("nan"), "rel": float("nan"), "pos_beta_dates": 0, "by_date": {}}

    per_date = {}
    pos_beta = 0
    total_rows = 0
    for td in dates:
        tr = [r for d in dates if d != td for r in by_date[d]]
        te = by_date[td]
        Xb_tr = np.array([[r[hist_cols[0]], r[hist_cols[1]]] for r in tr], dtype=np.float64)
        Xb_te = np.array([[r[hist_cols[0]], r[hist_cols[1]]] for r in te], dtype=np.float64)
        Xf_tr = np.array([[r[hist_cols[0]], r[hist_cols[1]], r[cue_col]] for r in tr], dtype=np.float64)
        Xf_te = np.array([[r[hist_cols[0]], r[hist_cols[1]], r[cue_col]] for r in te], dtype=np.float64)
        y_tr = np.array([r[y_col] for r in tr], dtype=np.float64)
        y_te = np.array([r[y_col] for r in te], dtype=np.float64)
        pb, _ = fit_ridge_std(Xb_tr, y_tr, Xb_te)
        pf, wf = fit_ridge_std(Xf_tr, y_tr, Xf_te)
        mb = float(np.mean((y_te - pb) ** 2))
        mf = float(np.mean((y_te - pf) ** 2))
        if wf[2] > 0:
            pos_beta += 1
        per_date[td] = {"n": len(te), "mse_base": mb, "mse_full": mf, "dmse": mb - mf, "beta_cue": float(wf[2]), "site": te[0]["site"]}
        total_rows += len(te)

    mse_b = float(np.mean([v["mse_base"] for v in per_date.values()]))
    mse_f = float(np.mean([v["mse_full"] for v in per_date.values()]))
    dmse = mse_b - mse_f
    return {
        "dates": len(dates),
        "rows": total_rows,
        "mse_base": mse_b,
        "mse_full": mse_f,
        "dmse": dmse,
        "rel": dmse / mse_b if mse_b > 0 else float("nan"),
        "pos_beta_dates": pos_beta,
        "by_date": per_date,
    }


def extract_rows_from_series(seg_meta: dict, r_a: np.ndarray, r_b: np.ndarray, prefix_swap: bool = False) -> list[dict]:
    """Build 10-s forecasting rows from binned log-ICI series r_a (cue) and r_b (target)."""
    n_bins = len(r_a)
    out = []
    for k in range(2, n_bins):
        if not (np.isfinite(r_b[k]) and np.isfinite(r_b[k - 1]) and np.isfinite(r_b[k - 2]) and np.isfinite(r_a[k - 1]) and np.isfinite(r_a[k - 2])):
            continue
        has_fut = (k + 1 < n_bins) and np.isfinite(r_a[k + 1]) and np.isfinite(r_a[k])
        fut_val = float(r_a[k + 1] - r_a[k]) if has_fut else float("nan")
        row = dict(seg_meta)
        row.update({
            "direction": "B_to_A" if prefix_swap else "A_to_B",
            "bin_k": k,
            "t_bin_s": round(seg_meta["seg_start_s"] + k * BIN_S, 1),
            "log_ici_B_prev": float(r_b[k - 1]),
            "dlog_ici_B_prev": float(r_b[k - 1] - r_b[k - 2]),
            "dlog_ici_B_next": float(r_b[k] - r_b[k - 1]),
            "log_ici_A_prev": float(r_a[k - 1]),
            "dlog_ici_A_prev": float(r_a[k - 1] - r_a[k - 2]),
            "has_future_cue": int(has_fut),
            "dlog_ici_A_future": fut_val,
        })
        out.append(row)
    return out


def circular_shift_null(seg_series: list[tuple[dict, np.ndarray, np.ndarray]], seed: int = SEED, n_shifts: int = N_SHIFTS) -> dict:
    rng = np.random.default_rng(seed)
    shiftable = [(m, ra, rb) for m, ra, rb in seg_series if len(ra) >= 2 * MIN_SHIFT_BINS + 1]
    if not shiftable:
        return {"n_shifts": 0, "null_dmse": [], "p_shift": float("nan")}
    dmse_vals = []
    for _ in range(n_shifts):
        rows_s = []
        for m, ra, rb in shiftable:
            T = len(ra)
            off = int(rng.integers(MIN_SHIFT_BINS, T - MIN_SHIFT_BINS + 1))
            ra_s = np.roll(ra, off)
            rows_s.extend(extract_rows_from_series(m, ra_s, rb, prefix_swap=False))
        sc = score_lodo(rows_s, "dlog_ici_A_prev")
        if math.isfinite(sc["dmse"]):
            dmse_vals.append(sc["dmse"])
    return {"n_shifts": len(dmse_vals), "null_dmse": dmse_vals}


def evaluate_split(seg_series: list[tuple[dict, np.ndarray, np.ndarray]], label: str) -> dict:
    all_rows_ab = []
    all_rows_ba = []
    for m, ra, rb in seg_series:
        all_rows_ab.extend(extract_rows_from_series(m, ra, rb, prefix_swap=False))
        all_rows_ba.extend(extract_rows_from_series(m, rb, ra, prefix_swap=True))

    primary_rows = [r for r in all_rows_ab if r["echo_veto_6"] == 0]
    strict_rows = [r for r in all_rows_ab if r["echo_veto_4"] == 0]
    ipi_rows = [r for r in primary_rows if math.isfinite(r["delta_ipi_ms"]) and r["delta_ipi_ms"] >= 0.3]
    ba_rows = [r for r in all_rows_ba if r["echo_veto_6"] == 0]

    sc_prim = score_lodo(primary_rows, "dlog_ici_A_prev")
    sc_noveto = score_lodo(all_rows_ab, "dlog_ici_A_prev")
    sc_strict = score_lodo(strict_rows, "dlog_ici_A_prev")
    sc_ipi = score_lodo(ipi_rows, "dlog_ici_A_prev")
    sc_ba = score_lodo(ba_rows, "dlog_ici_A_prev")

    # Matched future placebo
    matched = [r for r in primary_rows if r["has_future_cue"] == 1]
    sc_fwd_m = score_lodo(matched, "dlog_ici_A_prev")
    sc_fut_m = score_lodo(matched, "dlog_ici_A_future")

    # Circular shift null (primary non-vetoed segments)
    seg_nv = [(m, ra, rb) for m, ra, rb in seg_series if m["echo_veto_6"] == 0]
    # Also compute observed on exact same shiftable segments
    seg_sh = [(m, ra, rb) for m, ra, rb in seg_nv if len(ra) >= 2 * MIN_SHIFT_BINS + 1]
    rows_sh_obs = [r for m, ra, rb in seg_sh for r in extract_rows_from_series(m, ra, rb, prefix_swap=False)]
    sc_sh_obs = score_lodo(rows_sh_obs, "dlog_ici_A_prev")
    null_res = circular_shift_null(seg_sh, SEED, N_SHIFTS)
    if null_res["null_dmse"] and math.isfinite(sc_sh_obs["dmse"]):
        p_shift = float((1 + sum(1 for v in null_res["null_dmse"] if v >= sc_sh_obs["dmse"])) / (1 + len(null_res["null_dmse"])))
        null_med = float(np.median(null_res["null_dmse"]))
        null_p95 = float(np.percentile(null_res["null_dmse"], 95))
    else:
        p_shift, null_med, null_p95 = float("nan"), float("nan"), float("nan")

    # Dominant-date drop + date bootstrap 95% CI
    dom_drop_dmse = float("nan")
    dom_date = ""
    ci_lo, ci_hi = float("nan"), float("nan")
    if sc_prim["by_date"]:
        dom_date = max(sc_prim["by_date"], key=lambda d: sc_prim["by_date"][d]["n"])
        rem = [v["dmse"] for d, v in sc_prim["by_date"].items() if d != dom_date]
        if rem:
            dom_drop_dmse = float(np.mean(rem))
        rng = np.random.default_rng(SEED)
        vals = np.array([v["dmse"] for v in sc_prim["by_date"].values()], dtype=np.float64)
        boots = np.mean(vals[rng.integers(0, len(vals), size=(N_BOOT, len(vals)))], axis=1)
        ci_lo, ci_hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))

    sites_q = sorted(set(v["site"] for v in sc_prim["by_date"].values()))
    # Verdict
    g_cov = (sc_prim["dates"] >= 5) and (sc_prim["rows"] >= 100) and (len(sites_q) >= 2)
    g_skill = math.isfinite(sc_prim["dmse"]) and (sc_prim["dmse"] > 0) and (sc_prim["rel"] >= 0.01) and (sc_prim["pos_beta_dates"] > sc_prim["dates"] / 2.0)
    g_shift = math.isfinite(p_shift) and (p_shift < 0.05)
    g_fut = math.isfinite(sc_fwd_m["dmse"]) and math.isfinite(sc_fut_m["dmse"]) and (sc_fwd_m["dmse"] > sc_fut_m["dmse"])
    g_dom = math.isfinite(dom_drop_dmse) and (dom_drop_dmse > 0)

    if not g_cov:
        verdict = "inconclusive"
    elif g_skill and g_shift and g_fut and g_dom:
        verdict = "supported"
    elif g_skill and g_shift and g_fut and (not g_dom):
        verdict = "inconclusive"
    else:
        verdict = "failed"

    return {
        "split": label,
        "verdict": verdict,
        "gates": {"coverage": g_cov, "skill": g_skill, "shift": g_shift, "future": g_fut, "dominant_drop": g_dom},
        "sites_qualifying": sites_q,
        "primary": sc_prim,
        "matched_fwd": sc_fwd_m,
        "matched_future": sc_fut_m,
        "shift_obs_dmse": sc_sh_obs["dmse"],
        "shift_n": null_res["n_shifts"],
        "shift_null_median": null_med,
        "shift_null_p95": null_p95,
        "p_shift": p_shift,
        "dom_date": dom_date,
        "dom_drop_dmse": dom_drop_dmse,
        "boot_ci95": [ci_lo, ci_hi],
        "no_veto": {"dates": sc_noveto["dates"], "rows": sc_noveto["rows"], "dmse": sc_noveto["dmse"], "rel": sc_noveto["rel"]},
        "strict_veto_4": {"dates": sc_strict["dates"], "rows": sc_strict["rows"], "dmse": sc_strict["dmse"], "rel": sc_strict["rel"]},
        "ipi_sep_03ms": {"dates": sc_ipi["dates"], "rows": sc_ipi["rows"], "dmse": sc_ipi["dmse"], "rel": sc_ipi["rel"]},
        "reverse_B_to_A": {"dates": sc_ba["dates"], "rows": sc_ba["rows"], "dmse": sc_ba["dmse"], "rel": sc_ba["rel"]},
        "rows_ab": all_rows_ab,
        "rows_ba": all_rows_ba,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--workdir", required=True)
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--splits", default="DEV,EVAL")
    ap.add_argument("--out-rows", required=True)
    ap.add_argument("--out-files", required=True)
    ap.add_argument("--out-sha", required=True)
    ap.add_argument("--out-json", required=True)
    args = ap.parse_args()

    allowed = set(s.strip().upper() for s in args.splits.split(",") if s.strip())
    workdir = Path(args.workdir)
    raw_dir = workdir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    with open(args.manifest, newline="") as f:
        manifest = [r for r in csv.DictReader(f, delimiter="\t") if r["split"] in allowed]

    # Seed archive SHA file if ann_sha256.tsv exists in workdir
    sha_entries: dict[str, tuple[int, str]] = {}
    if Path(args.out_sha).exists():
        for line in Path(args.out_sha).read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 3:
                sha_entries[parts[2]] = (int(parts[1]), parts[0])
    ann_seed = workdir / "ann_sha256.tsv"
    if ann_seed.exists():
        for line in ann_seed.read_text().splitlines():
            parts = line.strip().split("\t")
            if len(parts) >= 3:
                sha_entries[parts[2]] = (int(parts[1]), parts[0])

    # Load cached per-file extracted series if re-running only EVAL after DEV
    cache_dir = workdir / "seg_cache"
    cache_dir.mkdir(parents=True, exist_ok=True)

    file_summaries = []
    seg_series_by_split: dict[str, list[tuple[dict, np.ndarray, np.ndarray]]] = {"DEV": [], "EVAL": []}

    for rec in manifest:
        split = rec["split"]
        site = rec["site"]
        date_utc = rec["date_utc"]
        gcs_key = rec["gcs_key"]
        fname = gcs_key.split("/")[-1]
        ov_s = float(rec["pm_overlap_s"])
        fbytes = int(rec["file_bytes"])

        if ov_s < MIN_SEG_S:
            file_summaries.append({
                "split": split, "site": site, "date_utc": date_utc, "file": fname,
                "sha256": "", "sr_hz": 0, "file_dur_s": 0.0, "pm_overlap_s": ov_s,
                "status": "abstain_short_span", "n_segs_total": 0, "n_segs_qual": 0,
                "n_clicks_clean": 0, "n_A": 0, "n_B": 0, "sep_log10": "",
                "conc_frac": "", "echo_z_max": "", "echo_frac_max": "", "delta_ipi_ms": "",
                "n_rows_ab": 0,
            })
            print(f"[{split} {site} {date_utc}] abstain_short_span ({ov_s:.1f}s)", flush=True)
            continue

        cache_path = cache_dir / f"{fname}.json"
        if cache_path.exists():
            cached = json.loads(cache_path.read_text())
            file_summaries.append(cached["summary"])
            sha_entries[gcs_key] = (int(cached["summary_bytes"]), cached["summary"]["sha256"])
            for item in cached["segments"]:
                seg_series_by_split[split].append((
                    item["meta"],
                    np.asarray(item["r_a"], dtype=np.float64),
                    np.asarray(item["r_b"], dtype=np.float64),
                ))
            print(f"[{split} {site} {date_utc}] cached {fname}: {cached['summary']['status']} rows_ab={cached['summary']['n_rows_ab']}", flush=True)
            continue

        dest = raw_dir / fname
        try:
            print(f"[{split} {site} {date_utc}] downloading {fname} ({fbytes / 1e6:.1f} MB)...", flush=True)
            sha256, nbytes = download_and_hash(gcs_key, dest, fbytes)
            sha_entries[gcs_key] = (nbytes, sha256)
            sr, file_dur = probe_flac(args.ffmpeg, dest)
            segs = parse_segs(rec["rel_pm_segs_s"])
            n_segs_qual = 0
            tot_clicks = 0
            tot_a = 0
            tot_b = 0
            best_sep = float("nan")
            best_conc = float("nan")
            best_ez = float("nan")
            best_ef = float("nan")
            best_dipi = float("nan")
            file_rows_ab = 0
            cached_segs = []
            statuses = []

            for si, (sa, sb) in enumerate(segs):
                if file_dur > 0:
                    sb = min(sb, file_dur)
                dur = sb - sa
                if dur < MIN_SEG_S:
                    statuses.append("seg_short")
                    continue
                det = detect_clicks_in_file_segment(args.ffmpeg, dest, sr, sa, dur)
                nc = len(det["t"])
                tot_clicks += nc
                if nc < MIN_CLICKS_SEG:
                    statuses.append(f"low_clicks({nc})")
                    continue
                log_amp = np.log10(np.maximum(det["amp"], 1e-12))
                thr, m_lo, m_hi = otsu_threshold_1d(log_amp)
                sep = m_hi - m_lo
                mask_a = log_amp >= thr
                mask_b = ~mask_a
                t_a = det["t"][mask_a]
                t_b = det["t"][mask_b]
                na, nb = len(t_a), len(t_b)
                tot_a += na
                tot_b += nb
                if not math.isfinite(best_sep) or sep > best_sep:
                    best_sep = sep
                if sep < MIN_SEP_LOG10 or na < MIN_CLICKS_STREAM or nb < MIN_CLICKS_STREAM:
                    statuses.append(f"poor_sep(sep={sep:.2f},nA={na},nB={nb})")
                    continue

                n_bins = int(dur // BIN_S)
                if n_bins < 4:
                    statuses.append("too_few_bins")
                    continue
                ca = np.zeros(n_bins, dtype=np.int64)
                cb = np.zeros(n_bins, dtype=np.int64)
                for ts in t_a:
                    k = int((ts - sa) // BIN_S)
                    if 0 <= k < n_bins:
                        ca[k] += 1
                for ts in t_b:
                    k = int((ts - sa) // BIN_S)
                    if 0 <= k < n_bins:
                        cb[k] += 1
                active = (ca >= 1) | (cb >= 1)
                n_act = int(np.sum(active))
                conc = float(np.sum((ca >= 2) & (cb >= 2)) / n_act) if n_act > 0 else 0.0
                if not math.isfinite(best_conc) or conc > best_conc:
                    best_conc = conc
                if conc < MIN_CONCURRENT_FRAC:
                    statuses.append(f"low_conc({conc:.2f})")
                    continue

                ez, ef, elag = echo_crosscorr(t_a, t_b)
                veto6 = int(ez > ECHO_Z_PRIMARY and ef >= ECHO_FRAC_MIN)
                veto4 = int(ez > ECHO_Z_STRICT and ef >= ECHO_FRAC_MIN)
                ipi_a = det["ipi_ms"][mask_a]
                ipi_b = det["ipi_ms"][mask_b]
                fa = ipi_a[np.isfinite(ipi_a)]
                fb = ipi_b[np.isfinite(ipi_b)]
                dipi = float(abs(np.median(fa) - np.median(fb))) if len(fa) >= 5 and len(fb) >= 5 else float("nan")
                if not math.isfinite(best_ez) or ez > best_ez:
                    best_ez, best_ef = ez, ef
                if math.isfinite(dipi) and (not math.isfinite(best_dipi) or dipi > best_dipi):
                    best_dipi = dipi

                r_a = bin_stream_log_ici(t_a, sa, n_bins)
                r_b = bin_stream_log_ici(t_b, sa, n_bins)
                meta = {
                    "split": split, "site": site, "date_utc": date_utc,
                    "file": fname, "seg_idx": si, "seg_start_s": round(sa, 1),
                    "seg_dur_s": round(dur, 1), "sr_hz": sr,
                    "n_clicks_clean": nc, "n_A": na, "n_B": nb,
                    "sep_log10": round(sep, 4), "conc_frac": round(conc, 4),
                    "echo_z_max": round(ez, 4), "echo_frac_max": round(ef, 4),
                    "echo_lag_s": round(elag, 3),
                    "echo_veto_6": veto6, "echo_veto_4": veto4,
                    "delta_ipi_ms": round(dipi, 4) if math.isfinite(dipi) else float("nan"),
                }
                n_segs_qual += 1
                n_r = len(extract_rows_from_series(meta, r_a, r_b, prefix_swap=False))
                file_rows_ab += n_r
                statuses.append("echo_vetoed" if veto6 else f"ok({n_r})")
                seg_series_by_split[split].append((meta, r_a, r_b))
                cached_segs.append({
                    "meta": meta,
                    "r_a": [None if not math.isfinite(v) else float(v) for v in r_a],
                    "r_b": [None if not math.isfinite(v) else float(v) for v in r_b],
                })

            summary = {
                "split": split, "site": site, "date_utc": date_utc, "file": fname,
                "sha256": sha256, "sr_hz": sr, "file_dur_s": round(file_dur, 1), "pm_overlap_s": ov_s,
                "status": ";".join(statuses) if statuses else "no_segs",
                "n_segs_total": len(segs), "n_segs_qual": n_segs_qual,
                "n_clicks_clean": tot_clicks, "n_A": tot_a, "n_B": tot_b,
                "sep_log10": f"{best_sep:.4f}" if math.isfinite(best_sep) else "",
                "conc_frac": f"{best_conc:.4f}" if math.isfinite(best_conc) else "",
                "echo_z_max": f"{best_ez:.4f}" if math.isfinite(best_ez) else "",
                "echo_frac_max": f"{best_ef:.4f}" if math.isfinite(best_ef) else "",
                "delta_ipi_ms": f"{best_dipi:.4f}" if math.isfinite(best_dipi) else "",
                "n_rows_ab": file_rows_ab,
            }
            file_summaries.append(summary)
            # Replace None back to nan handled on reload
            cache_path.write_text(json.dumps({"summary": summary, "summary_bytes": nbytes, "segments": cached_segs}))
            print(f"[{split} {site} {date_utc}] done {fname}: sr={sr} clicks={tot_clicks} status={summary['status']} rows_ab={file_rows_ab}", flush=True)
        finally:
            if dest.exists():
                dest.unlink()

    # Convert None -> nan for cached segments loaded above
    for sp in ("DEV", "EVAL"):
        fixed = []
        for m, ra, rb in seg_series_by_split[sp]:
            ra_arr = np.array([np.nan if v is None else float(v) for v in ra], dtype=np.float64)
            rb_arr = np.array([np.nan if v is None else float(v) for v in rb], dtype=np.float64)
            fixed.append((m, ra_arr, rb_arr))
        seg_series_by_split[sp] = fixed

    # Write archive SHA-256s sorted by key
    with open(args.out_sha, "w") as f:
        for key in sorted(sha_entries):
            sz, sha = sha_entries[key]
            f.write(f"{sha}\t{sz}\t{key}\n")

    # Write per-file summary TSV
    fcols = [
        "split","site","date_utc","file","sha256","sr_hz","file_dur_s","pm_overlap_s",
        "status","n_segs_total","n_segs_qual","n_clicks_clean","n_A","n_B",
        "sep_log10","conc_frac","echo_z_max","echo_frac_max","delta_ipi_ms","n_rows_ab",
    ]
    with open(args.out_files, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fcols, delimiter="\t")
        w.writeheader()
        w.writerows(file_summaries)

    # Evaluate requested splits
    out_summary = {}
    all_out_rows = []
    for sp in ("DEV", "EVAL"):
        if sp not in allowed:
            continue
        res = evaluate_split(seg_series_by_split[sp], sp)
        all_out_rows.extend(res.pop("rows_ab"))
        all_out_rows.extend(res.pop("rows_ba"))
        out_summary[sp] = res
        print(f"\n=== {sp} VERDICT: {res['verdict']} ===")
        print("  gates:", res["gates"])
        print("  primary:", {k: v for k, v in res["primary"].items() if k != "by_date"})
        print("  matched_fwd:", {k: v for k, v in res["matched_fwd"].items() if k != "by_date"})
        print("  matched_future:", {k: v for k, v in res["matched_future"].items() if k != "by_date"})
        print(f"  shift_null: obs={res['shift_obs_dmse']:.6f} med={res['shift_null_median']:.6f} p95={res['shift_null_p95']:.6f} p={res['p_shift']:.4f} (n={res['shift_n']})")
        print(f"  dom_drop ({res['dom_date']}): {res['dom_drop_dmse']:.6f} | boot_ci95={res['boot_ci95']}")
        print("  no_veto:", res["no_veto"])
        print("  strict_veto_4:", res["strict_veto_4"])
        print("  ipi_sep_03ms:", res["ipi_sep_03ms"])
        print("  reverse_B_to_A:", res["reverse_B_to_A"])

    rcols = [
        "split","site","date_utc","file","seg_idx","seg_start_s","seg_dur_s","sr_hz",
        "direction","bin_k","t_bin_s","n_clicks_clean","n_A","n_B","sep_log10","conc_frac",
        "echo_z_max","echo_frac_max","echo_lag_s","echo_veto_6","echo_veto_4","delta_ipi_ms",
        "log_ici_B_prev","dlog_ici_B_prev","dlog_ici_B_next","log_ici_A_prev","dlog_ici_A_prev",
        "has_future_cue","dlog_ici_A_future",
    ]
    with open(args.out_rows, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rcols, delimiter="\t")
        w.writeheader()
        for r in all_out_rows:
            row_fmt = dict(r)
            for col in ("delta_ipi_ms","log_ici_B_prev","dlog_ici_B_prev","dlog_ici_B_next","log_ici_A_prev","dlog_ici_A_prev","dlog_ici_A_future"):
                v = row_fmt[col]
                row_fmt[col] = f"{v:.8f}" if isinstance(v, (int, float)) and math.isfinite(v) else ""
            w.writerow(row_fmt)

    Path(args.out_json).write_text(json.dumps(out_summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
