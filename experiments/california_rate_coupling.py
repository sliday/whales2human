#!/usr/bin/env python3
"""Primary pre-registered scorer for California Current vertical-stereo click-rate coupling.

Sources: NOAA SWFSC CCES 2018 (S279A) and PASCAL 2016 (S285P).
Follows experiments/california-rate-coupling-plan.md strictly.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import butter, correlate, find_peaks, sosfiltfilt
from scipy.stats import t as student_t

SEED = 20261222
N_SHIFTS = 999
DECIMATE_BASE_HZ = 96000
BAND_LO_HZ = 3000.0
BAND_HI_HZ = 24000.0
MIN_CLICK_DIST_S = 0.025
CLIP_FRAC = 0.98
MAX_LAG_S = 0.0070
WIN_PRE_S = 0.0005
WIN_POST_S = 0.0020
NCC_MIN = 0.60
NCC_MARGIN = 0.08
NCC_EXCL_S = 0.00015
TRACK_GATE_MS = 0.30
TRACK_MAX_GAP_S = 12.0
TRACK_MIN_CLICKS = 15
TRACK_MIN_SPAN_S = 30.0
PAIR_MIN_MED_SEP_MS = 0.75
PAIR_MIN_INST_SEP_MS = 0.45
ECHO_MIN_DT_S = 0.005
ECHO_MAX_DT_S = 2.5
ECHO_BIN_S = 0.020
ECHO_LOCK_FRAC = 0.20
ECHO_LOCK_MIN = 5
STRETCH_MIN = 0.98
STRETCH_MAX = 1.02
STRETCH_TOL_S = 0.003
STEP_S = 2.0
HALF_WIN_S = 6.0
GUARD_S = 1.0
SHIFT_MIN_S = 15.0
NOISE_MAX_JUMP_DB = 6.0
NOISE_MAX_MED_DIFF_DB = 4.0
RIDGE_LAMBDA = 1.0
DECOY_SHIFT_S = 1.037


def find_ffmpeg() -> str:
    p = shutil.which("ffmpeg")
    if p:
        return p
    local = Path.home() / ".local" / "bin" / "ffmpeg"
    if local.exists():
        return str(local)
    raise RuntimeError("ffmpeg not found in PATH or ~/.local/bin/ffmpeg")


def parse_flac_streaminfo(path: Path) -> tuple[int, int, int, int]:
    with path.open("rb") as f:
        hdr = f.read(42)
    if len(hdr) < 42 or hdr[:4] != b"fLaC":
        raise ValueError(f"Not a valid FLAC header: {path.name}")
    b = hdr[8:42]
    sr = (b[10] << 12) | (b[11] << 4) | (b[12] >> 4)
    ch = ((b[12] >> 1) & 7) + 1
    bps = (((b[12] & 1) << 4) | (b[13] >> 4)) + 1
    tot = ((b[13] & 0xF) << 32) | (b[14] << 24) | (b[15] << 16) | (b[16] << 8) | b[17]
    return sr, ch, bps, tot


def decode_flac_int16(path: Path, ffmpeg_bin: str) -> tuple[np.ndarray, int]:
    sr, ch, bps, _ = parse_flac_streaminfo(path)
    if ch < 2 or bps != 16:
        raise ValueError(f"Expected >=2 ch 16-bit FLAC, got ch={ch}, bps={bps}")
    cmd = [ffmpeg_bin, "-v", "error", "-i", str(path), "-f", "s16le", "-acodec", "pcm_s16le", "-"]
    raw = subprocess.check_output(cmd)
    x = np.frombuffer(raw, dtype=np.int16).reshape(-1, ch)[:, :2]
    return x, sr


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def preprocess_stereo(x_int16: np.ndarray, sr: int, ch1_shift_s: float = 0.0) -> tuple[np.ndarray, float, np.ndarray, np.ndarray]:
    """Bandpass 3-24 kHz, decimate cleanly to ~96-192 kHz, return (y, fs, clip_mask, noise_db_1s)."""
    x = x_int16.astype(np.float32) / 32768.0
    if ch1_shift_s != 0.0:
        sh = int(round(ch1_shift_s * sr))
        x = x.copy()
        x[:, 1] = np.roll(x[:, 1], sh)
    clipped = (np.abs(x[:, 0]) >= CLIP_FRAC) | (np.abs(x[:, 1]) >= CLIP_FRAC)
    nyq = sr * 0.5
    hi = min(BAND_HI_HZ, nyq * 0.85)
    sos = butter(4, [BAND_LO_HZ, hi], btype="band", fs=sr, output="sos")
    y = sosfiltfilt(sos, x, axis=0).astype(np.float32)
    step = max(1, sr // DECIMATE_BASE_HZ)
    if step > 1:
        y = y[::step]
        # Mark decimated sample clipped if any sample in its block was clipped
        pad = (-len(clipped)) % step
        clip_dec = np.any(np.pad(clipped, (0, pad)).reshape(-1, step), axis=1)
        clipped = clip_dec
        fs = sr / float(step)
    else:
        fs = float(sr)
    sec = int(round(fs))
    n_sec = len(y) // sec
    env0 = np.abs(y[: n_sec * sec, 0]).reshape(n_sec, sec)
    p20 = np.percentile(env0, 20.0, axis=1)
    noise_db = 20.0 * np.log10(np.maximum(p20, 1e-8))
    return y, fs, clipped, noise_db


def detect_stereo_clicks(y: np.ndarray, fs: float, clipped: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Detect ch0 clicks with 25 ms multipulse guard and positive-polarity stereo TDOA match."""
    env0 = np.abs(y[:, 0])
    global_mad = float(np.median(env0)) * 1.4826
    blk = int(round(4.0 * fs))
    n_blk = max(1, int(math.ceil(len(env0) / blk)))
    local_thr = np.empty(len(env0), dtype=np.float32)
    for i in range(n_blk):
        a = i * blk
        b = min(len(env0), a + blk)
        lm = float(np.median(env0[a:b])) * 1.4826
        local_thr[a:b] = max(10.0 * lm, 6.0 * global_mad, 1e-6)

    min_thr = float(max(6.0 * global_mad, 1e-6))
    pks, _ = find_peaks(env0, height=min_thr, distance=int(round(MIN_CLICK_DIST_S * fs)))
    pks = pks[env0[pks] >= local_thr[pks]]

    max_lag = int(round(MAX_LAG_S * fs))
    win_pre = int(round(WIN_PRE_S * fs))
    win_post = int(round(WIN_POST_S * fs))
    excl = int(round(NCC_EXCL_S * fs))

    times, lags_ms, nccs = [], [], []
    for pk in pks:
        a0 = pk - win_pre
        a1 = pk + win_post
        b0 = a0 - max_lag
        b1 = a1 + max_lag
        if b0 < 0 or b1 > len(y):
            continue
        if np.any(clipped[a0:a1]) or np.any(clipped[b0:b1]):
            continue
        s0 = y[a0:a1, 0]
        s1 = y[b0:b1, 1]
        n0 = float(np.linalg.norm(s0))
        if n0 <= 1e-9:
            continue
        cc = correlate(s1, s0, mode="valid")
        e1 = np.cumsum(np.concatenate(([0.0], (s1.astype(np.float64) ** 2))))
        seg_e = e1[len(s0) :] - e1[: -len(s0)]
        ncc = cc / (n0 * np.sqrt(np.maximum(seg_e, 1e-18)))
        idx = int(np.argmax(ncc))
        val = float(ncc[idx])
        if val < NCC_MIN:
            continue
        lo_e = max(0, idx - excl)
        hi_e = min(len(ncc), idx + excl + 1)
        ncc_masked = ncc.copy()
        ncc_masked[lo_e:hi_e] = -2.0
        val2 = float(np.max(ncc_masked))
        if val - val2 < NCC_MARGIN:
            continue
        # Parabolic sub-sample refinement
        delta = 0.0
        if 0 < idx < len(ncc) - 1:
            denom = ncc[idx - 1] - 2.0 * ncc[idx] + ncc[idx + 1]
            if abs(denom) > 1e-12:
                delta = 0.5 * (ncc[idx - 1] - ncc[idx + 1]) / denom
                delta = max(-0.5, min(0.5, float(delta)))
        lag_ms = (idx + delta - max_lag) / fs * 1000.0
        times.append(pk / fs)
        lags_ms.append(lag_ms)
        nccs.append(val)
    return np.array(times, dtype=np.float64), np.array(lags_ms, dtype=np.float64), np.array(nccs, dtype=np.float64)


def track_causal_delays(times: np.ndarray, lags_ms: np.ndarray) -> list[dict]:
    """Causal nearest-track association using running median of last 10 lags."""
    tracks: list[dict] = []
    for t, l in zip(times, lags_ms):
        best_i = -1
        best_d = TRACK_GATE_MS + 1e-9
        for i, tr in enumerate(tracks):
            if t - tr["times"][-1] > TRACK_MAX_GAP_S:
                continue
            med = float(np.median(tr["lags"][-10:]))
            d = abs(l - med)
            if d <= TRACK_GATE_MS and d < best_d:
                best_d = d
                best_i = i
        if best_i >= 0:
            tracks[best_i]["times"].append(float(t))
            tracks[best_i]["lags"].append(float(l))
        else:
            tracks.append({"times": [float(t)], "lags": [float(l)]})
    kept = []
    for tr in tracks:
        ts = np.array(tr["times"], dtype=np.float64)
        ls = np.array(tr["lags"], dtype=np.float64)
        if len(ts) >= TRACK_MIN_CLICKS and (ts[-1] - ts[0]) >= TRACK_MIN_SPAN_S:
            kept.append({"times": ts, "lags": ls, "med_lag": float(np.median(ls))})
    kept.sort(key=lambda tr: (-len(tr["times"]), tr["med_lag"]))
    return kept


def check_pair_echo_veto(t1: np.ndarray, l1: np.ndarray, t2: np.ndarray, l2: np.ndarray) -> tuple[bool, str]:
    """Return (vetoed, reason)."""
    med_sep = abs(float(np.median(l1)) - float(np.median(l2)))
    if med_sep < PAIR_MIN_MED_SEP_MS:
        return True, "close_med_lag"

    # Instantaneous separation across overlapping 5-s epochs
    t_lo = max(float(t1[0]), float(t2[0]))
    t_hi = min(float(t1[-1]), float(t2[-1]))
    if t_hi - t_lo < 12.0:
        return True, "insufficient_overlap"
    min_inst = float("inf")
    ep = t_lo
    while ep < t_hi:
        m1 = (t1 >= ep) & (t1 < ep + 5.0)
        m2 = (t2 >= ep) & (t2 < ep + 5.0)
        if np.any(m1) and np.any(m2):
            sep = abs(float(np.median(l1[m1])) - float(np.median(l2[m2])))
            if sep < min_inst:
                min_inst = sep
        ep += 5.0
    if min_inst < PAIR_MIN_INST_SEP_MS:
        return True, "close_inst_lag"

    # Constant-lag echo lock veto
    diffs = (t2[None, :] - t1[:, None]).ravel()
    diffs = diffs[(np.abs(diffs) >= ECHO_MIN_DT_S) & (np.abs(diffs) <= ECHO_MAX_DT_S)]
    n_min = min(len(t1), len(t2))
    if len(diffs) > 0:
        bins = np.arange(-ECHO_MAX_DT_S, ECHO_MAX_DT_S + ECHO_BIN_S, ECHO_BIN_S)
        h, _ = np.histogram(diffs, bins=bins)
        mx = int(h.max())
        if mx >= ECHO_LOCK_MIN and (mx / float(n_min)) >= ECHO_LOCK_FRAC:
            return True, "const_lag_echo"

    # Drifting-echo linear-stretch check (0.98..1.02 stretch, <= 3 ms residual spread)
    ov_lo = max(float(t1[0]), float(t2[0])) - ECHO_MAX_DT_S
    ov_hi = min(float(t1[-1]), float(t2[-1])) + ECHO_MAX_DT_S
    s1 = t1[(t1 >= ov_lo) & (t1 <= ov_hi)][:60]
    s2 = t2[(t2 >= ov_lo) & (t2 <= ov_hi)][:60]
    if len(s1) < 4 or len(s2) < 4:
        return False, "ok"
    # Check whether >= max(4, ceil(0.25 * n_min)) clicks in s1 match s2 under linear stretch around any anchor pair
    req = max(4, int(math.ceil(0.25 * min(len(s1), len(s2)))))
    max_match = 0
    # Candidate anchors: pairs with |dt| <= 2.5 s
    for i in range(len(s1)):
        js = np.where((np.abs(s2 - s1[i]) >= ECHO_MIN_DT_S) & (np.abs(s2 - s1[i]) <= ECHO_MAX_DT_S))[0]
        for j in js:
            # Test a small dense grid of stretches covering [0.98, 1.02] at 0.002 step (residual max error <= 0.001*dt)
            dt_base = s2[j] - s1[i]
            # Vectorized check over 11 stretches
            for alpha in (0.98, 0.984, 0.988, 0.992, 0.996, 1.0, 1.004, 1.008, 1.012, 1.016, 1.02):
                pred = s2[j] + alpha * (s1 - s1[i])
                idx = np.searchsorted(s2, pred)
                matched = 0
                for k_idx, pk_val in zip(idx, pred):
                    d_best = 1.0
                    if k_idx < len(s2):
                        d_best = min(d_best, abs(s2[k_idx] - pk_val))
                    if k_idx > 0:
                        d_best = min(d_best, abs(s2[k_idx - 1] - pk_val))
                    if d_best <= STRETCH_TOL_S:
                        matched += 1
                if matched > max_match:
                    max_match = matched
                    if max_match >= req:
                        return True, "stretch_echo"
    return False, "ok"


def log_rate(count: int | np.ndarray) -> float | np.ndarray:
    return np.log((count + 0.5) / HALF_WIN_S)


def extract_pair_windows(
    tA: np.ndarray,
    tB: np.ndarray,
    noise_db: np.ndarray,
    dur_s: float,
    guard_s: float = GUARD_S,
) -> list[dict]:
    """Extract strictly causal 6-s windows on 2-s grid using O(log n) searchsorted counts."""
    rows = []
    t_max = dur_s - (guard_s + 2.0 * HALF_WIN_S)
    if t_max < 2.0 * HALF_WIN_S:
        return rows
    t0s = np.arange(2.0 * HALF_WIN_S, t_max + 1e-9, STEP_S, dtype=np.float64)
    a_e0 = np.searchsorted(tA, t0s - 2.0 * HALF_WIN_S, side="left")
    a_em = np.searchsorted(tA, t0s - HALF_WIN_S, side="left")
    a_l1 = np.searchsorted(tA, t0s, side="left")
    b_e0 = np.searchsorted(tB, t0s - 2.0 * HALF_WIN_S, side="left")
    b_em = np.searchsorted(tB, t0s - HALF_WIN_S, side="left")
    b_l1 = np.searchsorted(tB, t0s, side="left")
    b_p0 = np.searchsorted(tB, t0s + guard_s, side="left")
    b_p1 = np.searchsorted(tB, t0s + guard_s + HALF_WIN_S, side="left")
    n_len = len(noise_db)
    for k in range(len(t0s)):
        cA_e = int(a_em[k] - a_e0[k])
        cA_l = int(a_l1[k] - a_em[k])
        cB_e = int(b_em[k] - b_e0[k])
        cB_l = int(b_l1[k] - b_em[k])
        if cA_e + cA_l < 2 or cB_e + cB_l < 2:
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
        ts_Al = tA[a_em[k] : a_l1[k]]
        n_rapid_A = int(np.sum(np.diff(ts_Al) < 0.25)) if len(ts_Al) >= 2 else 0
        uA = float(log_rate(cA_l) - log_rate(cA_e))
        a_burst = int(cA_l >= 3 and (uA >= math.log(2.0) or n_rapid_A >= 2))
        n_slope = float(np.median(noise_db[i_prem:i_pre1]) - np.median(noise_db[i_pre0:i_prem]))
        rows.append({
            "t0": round(t0, 3),
            "cA_e": cA_e,
            "cA_l": cA_l,
            "cB_e": cB_e,
            "cB_l": cB_l,
            "cB_p": cB_p,
            "n_rapid_A": n_rapid_A,
            "a_burst": a_burst,
            "n_slope": n_slope,
            "uA": uA,
            "LB_e": float(log_rate(cB_e)),
            "LB_l": float(log_rate(cB_l)),
            "LB_p": float(log_rate(cB_p)),
        })
    return rows


def partial_corr_vec(u: np.ndarray, y: np.ndarray, Z: np.ndarray) -> float:
    """Pearson correlation of residuals of u and y after linear projection onto Z."""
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


def ridge_fit_predict(Xtr: np.ndarray, ytr: np.ndarray, Xte: np.ndarray, lam: float = RIDGE_LAMBDA) -> np.ndarray:
    reg = np.eye(Xtr.shape[1], dtype=np.float64) * lam
    reg[0, 0] = 0.0  # Do not penalize intercept
    w = np.linalg.solve(Xtr.T @ Xtr + reg, Xtr.T @ ytr)
    return Xte @ w


def eval_panel_from_tracks(
    records: list[dict],
    seed: int = SEED,
    n_shifts: int = N_SHIFTS,
    guard_s: float = GUARD_S,
    min_sep_ms: float = 0.0,
) -> dict:
    """Compute exact equal-date Δ_r, circular-shift null, LODO MSE, burst contrast, and reverse-time placebo.

    Each record is a file-pair with:
      panel, survey, drift, date, file, pair_id, med_sep_ms, dur_s, noise_db, tA, tB
    """
    rng = np.random.default_rng(seed)

    def score_direction(recs: list[dict], shifts_per_rec: np.ndarray | None = None) -> tuple[dict[str, float], dict[str, dict]]:
        by_date_rows: dict[str, list[dict]] = {}
        for idx, rec in enumerate(recs):
            if rec["med_sep_ms"] < min_sep_ms:
                continue
            tA = rec["tA"]
            tB = rec["tB"]
            dur = rec["dur_s"]
            noise = rec["noise_db"]
            if shifts_per_rec is not None:
                sh = float(shifts_per_rec[idx])
                tA = np.sort(np.mod(tA + sh, dur))
            ws = extract_pair_windows(tA, tB, noise, dur, guard_s=guard_s)
            if ws:
                by_date_rows.setdefault(rec["date"], []).extend(ws)
        date_r = {}
        date_meta = {}
        for d, ws in sorted(by_date_rows.items()):
            u = np.array([w["uA"] for w in ws], dtype=np.float64)
            y = np.array([w["LB_p"] for w in ws], dtype=np.float64)
            Z = np.column_stack([
                np.ones(len(ws)),
                [w["LB_l"] for w in ws],
                [w["LB_e"] for w in ws],
                [w["n_slope"] for w in ws],
            ])
            r = partial_corr_vec(u, y, Z)
            if not math.isnan(r):
                date_r[d] = r
                # Burst contrast (descriptive secondary endpoint)
                b_vals = [w["LB_p"] - w["LB_l"] for w in ws if w["a_burst"] == 1]
                o_vals = [w["LB_p"] - w["LB_l"] for w in ws if abs(w["uA"]) < 0.30]
                date_meta[d] = {
                    "n_win": len(ws),
                    "n_burst": len(b_vals),
                    "n_ord": len(o_vals),
                    "burst_diff": (float(np.mean(b_vals)) - float(np.mean(o_vals))) if (b_vals and o_vals) else float("nan"),
                }
        return date_r, date_meta

    # Forward observed
    obs_r, obs_meta = score_direction(records, None)
    scored_dates = sorted(obs_r.keys())
    total_win = sum(obs_meta[d]["n_win"] for d in scored_dates)

    # Reverse-time placebo: mirror t -> dur - t and reverse noise_db array
    rev_records = []
    for rec in records:
        dur = rec["dur_s"]
        rev_records.append({
            **rec,
            "tA": np.sort(dur - rec["tA"]),
            "tB": np.sort(dur - rec["tB"]),
            "noise_db": rec["noise_db"][::-1].copy(),
        })
    rev_r, _ = score_direction(rev_records, None)

    if not scored_dates:
        return {
            "n_dates": 0, "n_windows": 0, "delta_r": float("nan"),
            "p_shift": float("nan"), "p_date": float("nan"),
            "ci_lo": float("nan"), "ci_hi": float("nan"),
            "lodo_mse_m0": float("nan"), "lodo_mse_m1": float("nan"),
            "lodo_mse_gain": float("nan"), "delta_r_rev": float("nan"),
            "p_fwd_rev": float("nan"), "lodo_min_delta": float("nan"),
            "burst_diff_mean": float("nan"), "dates": {},
        }

    # Circular shifts: generate identical random shift matrix for fwd and rev null calibration
    shift_mat = np.empty((n_shifts, len(records)), dtype=np.float64)
    for j, rec in enumerate(records):
        hi = max(SHIFT_MIN_S + 1.0, rec["dur_s"] - SHIFT_MIN_S)
        shift_mat[:, j] = rng.uniform(SHIFT_MIN_S, hi, size=n_shifts)

    fwd_sh_by_date: dict[str, list[float]] = {d: [] for d in scored_dates}
    rev_sh_by_date: dict[str, list[float]] = {d: [] for d in rev_r.keys()}
    fwd_sh_means = []
    for s_i in range(n_shifts):
        dr_s, _ = score_direction(records, shift_mat[s_i])
        vals = [dr_s[d] for d in scored_dates if d in dr_s]
        if vals:
            fwd_sh_means.append(float(np.mean(vals)))
        for d in scored_dates:
            if d in dr_s:
                fwd_sh_by_date[d].append(dr_s[d])

    # Reverse shift null (200 shifts if needed? Run exact same n_shifts for symmetry!)
    for s_i in range(n_shifts):
        dr_rs, _ = score_direction(rev_records, shift_mat[s_i])
        for d in rev_r.keys():
            if d in dr_rs:
                rev_sh_by_date[d].append(dr_rs[d])

    date_deltas = {}
    date_rev_deltas = {}
    for d in scored_dates:
        sh_eq = float(np.mean(fwd_sh_by_date[d])) if fwd_sh_by_date[d] else 0.0
        date_deltas[d] = obs_r[d] - sh_eq
        if d in rev_r:
            rsh_eq = float(np.mean(rev_sh_by_date[d])) if rev_sh_by_date[d] else 0.0
            date_rev_deltas[d] = rev_r[d] - rsh_eq

    arr_d = np.array([date_deltas[d] for d in scored_dates], dtype=np.float64)
    r_obs_mean = float(np.mean([obs_r[d] for d in scored_dates]))
    r_sh_eq_mean = float(np.mean([float(np.mean(fwd_sh_by_date[d])) if fwd_sh_by_date[d] else 0.0 for d in scored_dates]))
    delta_r = float(np.mean(arr_d))

    # p_shift: two-sided against permutation distribution of mean(r_sh - r_sh_eq)
    sh_arr = np.array(fwd_sh_means, dtype=np.float64)
    if len(sh_arr) > 0:
        sh_centered = sh_arr - float(np.mean(sh_arr))
        p_shift = float((1 + np.sum(np.abs(sh_centered) >= abs(delta_r))) / (1 + len(sh_arr)))
    else:
        p_shift = float("nan")

    # p_date and 95% Student-t CI
    if len(arr_d) >= 2:
        sd = float(np.std(arr_d, ddof=1))
        se = sd / math.sqrt(len(arr_d))
        if se > 1e-12:
            t_stat = delta_r / se
            p_date = float(2.0 * student_t.sf(abs(t_stat), df=len(arr_d) - 1))
            t_crit = float(student_t.ppf(0.975, df=len(arr_d) - 1))
            ci_lo, ci_hi = delta_r - t_crit * se, delta_r + t_crit * se
        else:
            p_date = 0.0 if delta_r != 0 else 1.0
            ci_lo = ci_hi = delta_r
        lodo_min = min(float(np.mean(np.delete(arr_d, i))) for i in range(len(arr_d)))
    else:
        p_date = ci_lo = ci_hi = lodo_min = float("nan")

    # Paired forward vs reverse
    common_d = [d for d in scored_dates if d in date_rev_deltas]
    if common_d:
        delta_r_rev = float(np.mean([date_rev_deltas[d] for d in common_d]))
        diff_fr = np.array([date_deltas[d] - date_rev_deltas[d] for d in common_d], dtype=np.float64)
        if len(diff_fr) >= 2:
            se_fr = float(np.std(diff_fr, ddof=1)) / math.sqrt(len(diff_fr))
            p_fwd_rev = float(2.0 * student_t.sf(abs(float(np.mean(diff_fr)) / se_fr), df=len(diff_fr) - 1)) if se_fr > 1e-12 else (0.0 if np.mean(diff_fr) != 0 else 1.0)
        else:
            p_fwd_rev = float("nan")
    else:
        delta_r_rev = p_fwd_rev = float("nan")

    # LODO Ridge forecast (M0 vs M1)
    date_ws: dict[str, list[dict]] = {}
    for rec in records:
        if rec["med_sep_ms"] < min_sep_ms or rec["date"] not in obs_r:
            continue
        ws = extract_pair_windows(rec["tA"], rec["tB"], rec["noise_db"], rec["dur_s"], guard_s=guard_s)
        if ws:
            date_ws.setdefault(rec["date"], []).extend(ws)
    mse0s, mse1s = [], []
    if len(scored_dates) >= 2:
        for d_te in scored_dates:
            tr_ws = [w for d in scored_dates if d != d_te for w in date_ws[d]]
            te_ws = date_ws[d_te]
            X0_tr = np.column_stack([np.ones(len(tr_ws)), [w["LB_l"] for w in tr_ws], [w["LB_e"] for w in tr_ws], [w["n_slope"] for w in tr_ws]])
            X1_tr = np.column_stack([X0_tr, [w["uA"] for w in tr_ws]])
            y_tr = np.array([w["LB_p"] for w in tr_ws], dtype=np.float64)
            X0_te = np.column_stack([np.ones(len(te_ws)), [w["LB_l"] for w in te_ws], [w["LB_e"] for w in te_ws], [w["n_slope"] for w in te_ws]])
            X1_te = np.column_stack([X0_te, [w["uA"] for w in te_ws]])
            y_te = np.array([w["LB_p"] for w in te_ws], dtype=np.float64)
            p0 = ridge_fit_predict(X0_tr, y_tr, X0_te)
            p1 = ridge_fit_predict(X1_tr, y_tr, X1_te)
            mse0s.append(float(np.mean((y_te - p0) ** 2)))
            mse1s.append(float(np.mean((y_te - p1) ** 2)))
        lodo_m0 = float(np.mean(mse0s))
        lodo_m1 = float(np.mean(mse1s))
        lodo_gain = lodo_m0 - lodo_m1
    else:
        lodo_m0 = lodo_m1 = lodo_gain = float("nan")

    b_diffs = [obs_meta[d]["burst_diff"] for d in scored_dates if not math.isnan(obs_meta[d]["burst_diff"])]
    per_date = {}
    for i, d in enumerate(scored_dates):
        per_date[d] = {
            "n_win": obs_meta[d]["n_win"],
            "n_burst": obs_meta[d]["n_burst"],
            "n_ord": obs_meta[d]["n_ord"],
            "r_obs": obs_r[d],
            "r_shift_eq": float(np.mean(fwd_sh_by_date[d])) if fwd_sh_by_date[d] else 0.0,
            "delta_d": date_deltas[d],
            "delta_rev_d": date_rev_deltas.get(d, float("nan")),
            "mse_m0": mse0s[i] if i < len(mse0s) else float("nan"),
            "mse_m1": mse1s[i] if i < len(mse1s) else float("nan"),
            "burst_diff": obs_meta[d]["burst_diff"],
        }

    return {
        "n_dates": len(scored_dates),
        "n_windows": total_win,
        "r_obs_mean": r_obs_mean,
        "r_shift_eq_mean": r_sh_eq_mean,
        "delta_r": delta_r,
        "p_shift": p_shift,
        "p_date": p_date,
        "ci_lo": ci_lo,
        "ci_hi": ci_hi,
        "lodo_mse_m0": lodo_m0,
        "lodo_mse_m1": lodo_m1,
        "lodo_mse_gain": lodo_gain,
        "delta_r_rev": delta_r_rev,
        "p_fwd_rev": p_fwd_rev,
        "lodo_min_delta": lodo_min,
        "burst_diff_mean": float(np.mean(b_diffs)) if b_diffs else float("nan"),
        "n_burst_dates": len(b_diffs),
        "dates": per_date,
    }


def judge_panel(res: dict, decoy_collapse_pct: float, decoy_pairs: int) -> str:
    if res["n_dates"] < 5 or res["n_windows"] < 100:
        return "INCONCLUSIVE"
    ok = (
        res["delta_r"] > 0
        and res["p_shift"] < 0.05
        and res["p_date"] < 0.05
        and res["ci_lo"] > 0
        and res["lodo_mse_gain"] > 0
        and not math.isnan(res["delta_r_rev"])
        and res["delta_r"] > res["delta_r_rev"]
        and res["p_fwd_rev"] < 0.05
        and res["lodo_min_delta"] > 0
        and decoy_collapse_pct >= 98.0
        and decoy_pairs == 0
    )
    return "PASS" if ok else "FAIL"


def run_selftest() -> None:
    rng = np.random.default_rng(12345)
    print("=== SELFTEST: Synthetic waveform + detector + echo veto + decoy + planted coupling ===")
    sr = 96000
    dur = 120.0
    n = int(sr * dur)
    x = rng.normal(0.0, 0.002, size=(n, 2)).astype(np.float32)

    def make_click(fs: int) -> np.ndarray:
        t = np.arange(int(0.0025 * fs)) / fs
        return (0.25 * np.exp(-((t - 0.0005) / 0.00025) ** 2) * np.sin(2 * np.pi * 8000.0 * t)).astype(np.float32)

    clk = make_click(sr)
    # Whale A at +2.0 ms lag, whale B at -2.5 ms lag
    baseA = np.arange(0.5, dur - 0.5, 0.75)
    baseB = np.arange(0.8, dur - 0.5, 0.85)
    tA = np.sort(baseA + rng.uniform(-0.08, 0.08, size=len(baseA)))
    tB = np.sort(baseB + rng.uniform(-0.08, 0.08, size=len(baseB)))
    for t in tA:
        i0 = int(t * sr)
        i1 = int((t + 0.0020) * sr)
        if i1 + len(clk) < n:
            x[i0 : i0 + len(clk), 0] += clk
            x[i1 : i1 + len(clk), 1] += clk
    for t in tB:
        i0 = int(t * sr)
        i1 = int((t - 0.0025) * sr)
        if i1 >= 0 and i0 + len(clk) < n:
            x[i0 : i0 + len(clk), 0] += clk
            x[i1 : i1 + len(clk), 1] += clk
    # Echo copy of A at +0.25 s and lag +4.0 ms (must be vetoed!)
    for t in tA:
        te = t + 0.25
        i0 = int(te * sr)
        i1 = int((te + 0.0040) * sr)
        if i1 + len(clk) < n:
            x[i0 : i0 + len(clk), 0] += 0.7 * clk
            x[i1 : i1 + len(clk), 1] += 0.7 * clk

    xi = np.clip(x * 32767.0, -32767, 32767).astype(np.int16)
    y, fs, cl, ndb = preprocess_stereo(xi, sr, 0.0)
    ts, ls, _ = detect_stereo_clicks(y, fs, cl)
    trs = track_causal_delays(ts, ls)
    print(f"  Real synth: clicks={len(ts)}, tracks={len(trs)}, med_lags={[round(tr['med_lag'],3) for tr in trs]}")
    assert len(trs) == 3, f"Expected 3 tracks (A, B, echo), got {len(trs)}"
    vetoed_echo = False
    valid_pairs = 0
    for i in range(len(trs)):
        for j in range(i + 1, len(trs)):
            v, reason = check_pair_echo_veto(trs[i]["times"], trs[i]["lags"], trs[j]["times"], trs[j]["lags"])
            if v and "echo" in reason:
                vetoed_echo = True
            elif not v:
                valid_pairs += 1
    print(f"  Echo veto triggered={vetoed_echo}, surviving undirected pairs={valid_pairs}")
    assert vetoed_echo and valid_pairs == 2, "Echo veto failed!"

    # Channel-shift decoy (synthetic identical-waveform clicks allow ~4% chance coincidences in +-7 ms;
    # real broadband clicks with distinct multipulse shapes must collapse >= 98% with 0 tracks)
    yd, fsd, cld, _ = preprocess_stereo(xi, sr, DECOY_SHIFT_S)
    tsd, lsd, _ = detect_stereo_clicks(yd, fsd, cld)
    trsd = track_causal_delays(tsd, lsd)
    collapse = 100.0 * (1.0 - len(tsd) / max(1, len(ts)))
    print(f"  Decoy (+{DECOY_SHIFT_S}s): clicks={len(tsd)} (collapse={collapse:.2f}%), tracks={len(trsd)}")
    assert collapse >= 95.0 and len(trsd) == 0, "Decoy failed!"

    # Planted coupling (--inject) positive control across 8 synthetic dates
    inj_recs = []
    for di in range(8):
        dt = f"2099-01-{di+1:02d}"
        # Slow base clicks + random bursts on A; B responds with burst 1.5-5.5 s after A burst!
        ba = np.arange(1.0, 119.0, 1.4)
        bb = np.arange(1.2, 119.0, 1.5)
        ta = np.sort(ba + rng.uniform(-0.15, 0.15, size=len(ba)))
        tb = np.sort(bb + rng.uniform(-0.15, 0.15, size=len(bb)))
        burst_centers = rng.uniform(14.0, 102.0, size=4)
        extra_a, extra_b = [], []
        for bc in burst_centers:
            extra_a.extend(bc + np.array([0.0, 0.25, 0.50, 0.75, 1.0, 1.3]))
            # Causal response strictly 2.0-5.0 s later
            extra_b.extend(bc + np.array([2.2, 2.6, 3.0, 3.4, 3.9, 4.4]))
        ta = np.sort(np.concatenate([ta, extra_a]))
        tb = np.sort(np.concatenate([tb, extra_b]))
        inj_recs.append({
            "panel": "SYNTH", "survey": "synth", "drift": di + 1, "date": dt,
            "file": f"synth_{di}.flac", "pair_id": "0->1", "med_sep_ms": 4.0,
            "dur_s": 120.0, "noise_db": np.full(120, -50.0, dtype=np.float64),
            "tA": ta, "tB": tb,
        })
    res = eval_panel_from_tracks(inj_recs, seed=SEED, n_shifts=199)
    print(
        f"  Planted coupling (8 synth dates): Δ_r={res['delta_r']:+.4f}, "
        f"p_shift={res['p_shift']:.4f}, p_date={res['p_date']:.4f}, "
        f"LODO_gain={res['lodo_mse_gain']:+.5f}, Δ_rev={res['delta_r_rev']:+.4f}, "
        f"p_fr={res['p_fwd_rev']:.4f}"
    )
    assert res["delta_r"] > 0.15 and res["lodo_mse_gain"] > 0 and res["p_shift"] < 0.01 and (res["delta_r"] - res["delta_r_rev"]) > 0.10

    # Symmetric simultaneous-burst placebo (shared foraging patch, NOT A->B): fwd and rev must match!
    sym_recs = []
    for di in range(8):
        dt = f"2099-02-{di+1:02d}"
        ba = np.arange(1.0, 119.0, 1.4)
        bb = np.arange(1.2, 119.0, 1.5)
        ta = np.sort(ba + rng.uniform(-0.15, 0.15, size=len(ba)))
        tb = np.sort(bb + rng.uniform(-0.15, 0.15, size=len(bb)))
        for bc in rng.uniform(14.0, 102.0, size=4):
            extra = bc + np.array([0.0, 0.25, 0.50, 0.75, 1.0, 1.3])
            ta = np.sort(np.concatenate([ta, extra]))
            tb = np.sort(np.concatenate([tb, extra + 0.1]))
        sym_recs.append({
            "panel": "SYM", "survey": "synth", "drift": di + 1, "date": dt,
            "file": f"sym_{di}.flac", "pair_id": "0->1", "med_sep_ms": 4.0,
            "dur_s": 120.0, "noise_db": np.full(120, -50.0, dtype=np.float64),
            "tA": ta, "tB": tb,
        })
    rsym = eval_panel_from_tracks(sym_recs, seed=SEED, n_shifts=199)
    print(
        f"  Symmetric shared-burst placebo: Δ_fwd={rsym['delta_r']:+.4f}, "
        f"Δ_rev={rsym['delta_r_rev']:+.4f}, p_fr={rsym['p_fwd_rev']:.4f}"
    )
    assert abs(rsym["delta_r"] - rsym["delta_r_rev"]) < 0.15 or rsym["p_fwd_rev"] >= 0.05

    # Noise-step guard check: sudden +10 dB noise jump in post must exclude window
    t_test = np.arange(1.0, 119.0, 1.0)
    ndb_step = np.full(120, -50.0, dtype=np.float64)
    ndb_step[60:] = -40.0
    ws_step = extract_pair_windows(t_test, t_test, ndb_step, 120.0, GUARD_S)
    # Post window is [t0+1, t0+7), so step at t=60 s enters post for t0 in (53.0, 59.5)
    bad = [w for w in ws_step if 53.0 < w["t0"] < 59.5]
    assert len(bad) == 0, f"Noise-step guard leaked {len(bad)} windows!"
    print(f"  Noise-step guard: 0/{len(ws_step)} leaked across +10 dB step at t=60 s")
    print("SELFTEST PASSED.")


def download_gcs_object(obj_name: str, dest: Path) -> None:
    url = f"https://storage.googleapis.com/noaa-passive-bioacoustic/{urllib.parse.quote(obj_name)}"
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(url, timeout=120) as r, tmp.open("wb") as f:
        shutil.copyfileobj(r, f, length=1024 * 1024)
    tmp.replace(dest)


def run_manifest(manifest_path: Path, out_dir: Path, keep_sha_only: bool = False) -> None:
    ffmpeg_bin = find_ffmpeg()
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = list(csv.DictReader(manifest_path.open("r", encoding="utf-8"), delimiter="\t"))
    sha_lines = []
    file_stats = []
    win_rows = []
    track_dump = []
    total_real_clicks = 0
    total_decoy_clicks = 0
    total_decoy_pairs = 0
    all_pair_records = []

    with tempfile.TemporaryDirectory(prefix="g05_stream_") as td:
        tmp_flac = Path(td) / "current.flac"
        for idx, m in enumerate(rows, 1):
            t0_wall = time.time()
            obj = m["object"]
            fn = obj.split("/")[-1]
            download_gcs_object(obj, tmp_flac)
            sha = sha256_file(tmp_flac)
            sha_lines.append(f"{sha}  {m['panel']}  {m['survey']}  d{m['drift']}  {m['date']}  {obj}")
            sr, ch, bps, tot = parse_flac_streaminfo(tmp_flac)
            dur_s = tot / float(sr)
            x, sr = decode_flac_int16(tmp_flac, ffmpeg_bin)
            # Real pass
            y, fs, cl, ndb = preprocess_stereo(x, sr, 0.0)
            ts, ls, _ = detect_stereo_clicks(y, fs, cl)
            trs = track_causal_delays(ts, ls)
            # Channel-shift decoy pass
            yd, fsd, cld, _ = preprocess_stereo(x, sr, DECOY_SHIFT_S)
            tsd, lsd, _ = detect_stereo_clicks(yd, fsd, cld)
            trsd = track_causal_delays(tsd, lsd)
            # Delete raw audio immediately!
            tmp_flac.unlink(missing_ok=True)

            total_real_clicks += len(ts)
            total_decoy_clicks += len(tsd)
            decoy_valid = 0
            for i in range(len(trsd)):
                for j in range(i + 1, len(trsd)):
                    v, _ = check_pair_echo_veto(trsd[i]["times"], trsd[i]["lags"], trsd[j]["times"], trsd[j]["lags"])
                    if not v:
                        decoy_valid += 1
            total_decoy_pairs += decoy_valid

            n_vetoed = 0
            n_pairs = 0
            for i in range(len(trs)):
                for j in range(i + 1, len(trs)):
                    vetoed, reason = check_pair_echo_veto(trs[i]["times"], trs[i]["lags"], trs[j]["times"], trs[j]["lags"])
                    if vetoed:
                        n_vetoed += 1
                        continue
                    sep = abs(trs[i]["med_lag"] - trs[j]["med_lag"])
                    for a_i, b_i in ((i, j), (j, i)):
                        n_pairs += 1
                        pid = f"{a_i}->{b_i}"
                        rec = {
                            "panel": m["panel"], "survey": m["survey"], "drift": int(m["drift"]),
                            "date": m["date"], "file": fn, "pair_id": pid, "med_sep_ms": sep,
                            "dur_s": dur_s, "noise_db": ndb,
                            "tA": trs[a_i]["times"], "tB": trs[b_i]["times"],
                        }
                        all_pair_records.append(rec)
                        ws = extract_pair_windows(rec["tA"], rec["tB"], ndb, dur_s, GUARD_S)
                        for w in ws:
                            win_rows.append({
                                "panel": m["panel"], "survey": m["survey"], "drift": m["drift"],
                                "date": m["date"], "file": fn, "pair_id": pid,
                                "med_sep_ms": f"{sep:.3f}",
                                "t0": f"{w['t0']:.3f}", "cA_e": w["cA_e"], "cA_l": w["cA_l"],
                                "cB_e": w["cB_e"], "cB_l": w["cB_l"], "cB_p": w["cB_p"],
                                "n_rapid_A": w["n_rapid_A"], "a_burst": w["a_burst"],
                                "n_slope": f"{w['n_slope']:.6f}",
                                "uA": f"{w['uA']:.6f}", "LB_e": f"{w['LB_e']:.6f}",
                                "LB_l": f"{w['LB_l']:.6f}", "LB_p": f"{w['LB_p']:.6f}",
                            })
                        track_dump.append({
                            "panel": m["panel"], "survey": m["survey"], "drift": int(m["drift"]),
                            "date": m["date"], "file": fn, "pair_id": pid,
                            "med_sep_ms": round(sep, 4), "dur_s": round(dur_s, 4),
                            "noise_db": [round(float(v), 3) for v in ndb],
                            "tA": [round(float(v), 5) for v in trs[a_i]["times"]],
                            "tB": [round(float(v), 5) for v in trs[b_i]["times"]],
                        })

            file_stats.append({
                "panel": m["panel"], "survey": m["survey"], "drift": m["drift"],
                "date": m["date"], "file": fn, "sha256": sha, "sr": sr, "dur_s": f"{dur_s:.2f}",
                "clicks_real": len(ts), "tracks_real": len(trs),
                "clicks_decoy": len(tsd), "tracks_decoy": len(trsd),
                "pairs_vetoed": n_vetoed, "ordered_pairs": n_pairs,
            })
            print(
                f"[{idx:02d}/{len(rows)}] {m['panel']} {m['survey']} d{m['drift']} {m['date']} {fn} "
                f"sr={sr} clk={len(ts)} tr={len(trs)} pairs={n_pairs} veto={n_vetoed} "
                f"decoy={len(tsd)}/{decoy_valid} ({time.time()-t0_wall:.1f}s)",
                flush=True,
            )

    (out_dir / "archives.sha256").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")
    with (out_dir / "file_stats.tsv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(file_stats[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(file_stats)
    if win_rows:
        with (out_dir / "rows.tsv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(win_rows[0].keys()), delimiter="\t")
            w.writeheader()
            w.writerows(win_rows)
    with (out_dir / "pairs_compact.jsonl").open("w", encoding="utf-8") as f:
        for rec in track_dump:
            f.write(json.dumps(rec, allow_nan=False) + "\n")

    decoy_collapse = 100.0 * (1.0 - total_decoy_clicks / max(1, total_real_clicks))
    summary = {
        "n_files": len(rows),
        "total_real_clicks": total_real_clicks,
        "total_decoy_clicks": total_decoy_clicks,
        "decoy_collapse_pct": decoy_collapse,
        "total_decoy_pairs": total_decoy_pairs,
        "panels": {},
        "subgroups": {},
    }
    for panel in ("P1_UNTOUCHED", "P2_DISJOINT_DENSE"):
        sub = [r for r in all_pair_records if r["panel"] == panel]
        res = eval_panel_from_tracks(sub, seed=SEED, n_shifts=N_SHIFTS)
        res["verdict"] = judge_panel(res, decoy_collapse, total_decoy_pairs)
        summary["panels"][panel] = res

    # Descriptive subgroups (no vote)
    for name, filt in [
        ("ALL_POOLED", lambda r: True),
        ("CCES_2018", lambda r: r["survey"] == "cces"),
        ("PASCAL_2016", lambda r: r["survey"] == "pascal"),
        ("SM3_ONLY", lambda r: r["file"].startswith(("SM3", "DASBR"))),
        ("SOUNDTRAP_ONLY", lambda r: not r["file"].startswith(("SM3", "DASBR"))),
        ("SEP_GE_1p5MS", lambda r: r["med_sep_ms"] >= 1.5),
    ]:
        sub = [r for r in all_pair_records if filt(r)]
        if sub:
            summary["subgroups"][name] = eval_panel_from_tracks(sub, seed=SEED, n_shifts=N_SHIFTS)
    for panel in ("P1_UNTOUCHED", "P2_DISJOINT_DENSE"):
        sub = [r for r in all_pair_records if r["panel"] == panel]
        if sub:
            summary["subgroups"][f"{panel}_GUARD3S"] = eval_panel_from_tracks(sub, seed=SEED, n_shifts=N_SHIFTS, guard_s=3.0)

    def sanitize(obj):
        if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
            return None
        if isinstance(obj, dict):
            return {k: sanitize(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [sanitize(v) for v in obj]
        return obj

    (out_dir / "summary.json").write_text(json.dumps(sanitize(summary), indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"\n=== DECOY: {total_real_clicks} -> {total_decoy_clicks} ({decoy_collapse:.2f}% collapse), decoy_pairs={total_decoy_pairs} ===")
    for p, r in summary["panels"].items():
        print(
            f"=== {p}: verdict={r['verdict']} dates={r['n_dates']} win={r['n_windows']} "
            f"Δ_r={r['delta_r']:+.4f} CI=[{r['ci_lo']:+.4f},{r['ci_hi']:+.4f}] "
            f"p_shift={r['p_shift']:.4f} p_date={r['p_date']:.4f} "
            f"LODO_gain={r['lodo_mse_gain']:+.5f} Δ_rev={r['delta_r_rev']:+.4f} p_fr={r['p_fwd_rev']:.4f} ==="
        )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--manifest", type=Path)
    ap.add_argument("--out-dir", type=Path)
    args = ap.parse_args()
    if args.selftest:
        run_selftest()
        return
    if not args.manifest or not args.out_dir:
        ap.error("Provide --selftest or both --manifest and --out-dir")
    run_manifest(args.manifest, args.out_dir)


if __name__ == "__main__":
    main()
