#!/usr/bin/env python3
"""Test sub-second fluke-stroke phase gating at transit click-pause onset and
compare short (5.0, 8.0] s vs. long > 8.0 s transit pauses on Dominica S06
(+ unexposed 24th tag sw16_134ad) and out-of-archive Azores sw17_196a.

Implements experiments/pause-phase-and-duration/plan.md verbatim.
Strictly compass-free (Aw, pitch, and p only).
"""
from __future__ import annotations

import argparse
import cmath
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io as sio
from scipy.signal import butter, hilbert, sosfiltfilt

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_SW17_DATA = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
SHA_SW17_DIVE = "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"
EXCLUDED = {"sw16_134a", "sw15_078b"}
SEED = 20261226


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ma_edge(x: np.ndarray, width: int) -> np.ndarray:
    """Centered odd-length boxcar moving average using np.convolve (no cumsum cancellation)."""
    if width < 1 or width % 2 == 0:
        raise ValueError(f"width must be positive odd integer, got {width}")
    kernel = np.full(width, 1.0 / float(width), dtype=np.float64)
    if x.ndim == 1:
        half = width // 2
        pad = np.pad(x.astype(np.float64, copy=False), (half, half), mode="edge")
        return np.convolve(pad, kernel, mode="valid")
    return np.column_stack([ma_edge(x[:, j], width) for j in range(x.shape[1])])


def ma2_width(fs: float) -> int:
    half = int(round(1.0 * fs))
    return 2 * half + 1


def compute_signals(pitch: np.ndarray, p_arr: np.ndarray, fs: float, aw: np.ndarray | None = None) -> dict[str, np.ndarray]:
    w = ma2_width(fs)
    p64 = np.asarray(pitch, dtype=np.float64).ravel()
    dp64 = np.asarray(p_arr, dtype=np.float64).ravel()
    dpitch = p64 - ma_edge(p64, w)
    dpitch_raw = np.abs(np.diff(p64, prepend=p64[0])) * float(fs)
    k1 = max(1, int(round(fs)))
    pad_p = np.pad(dp64, (k1, k1), mode="edge")
    v_abs = np.abs(pad_p[2 * k1 :] - pad_p[:-2 * k1]) / (2.0 * k1 / fs)
    out = {"pitch": p64, "p": dp64, "dpitch": dpitch, "dpitch_raw": dpitch_raw, "v_abs": v_abs}
    if aw is not None:
        a64 = np.asarray(aw, dtype=np.float64)
        out["odba"] = np.sum(np.abs(a64 - ma_edge(a64, w)), axis=1)
        d_aw = np.diff(a64, axis=0, prepend=a64[:1])
        out["jerk"] = np.sum(np.abs(d_aw), axis=1) * float(fs)
    return out


def window_slice(n: int, a: float, b: float, fs: float, offset: float = 0.0) -> tuple[int, int] | None:
    i0 = max(0, int(math.ceil((a - offset) * fs)))
    i1 = min(n - 1, int(math.floor((b - offset) * fs)))
    if i1 < i0:
        return None
    return i0, i1


def window_stat(sig: np.ndarray, a: float, b: float, fs: float, offset: float = 0.0, mode: str = "mean") -> float | None:
    sl = window_slice(len(sig), a, b, fs, offset=offset)
    if sl is None:
        return None
    seg = sig[sl[0] : sl[1] + 1]
    if seg.size == 0 or not np.all(np.isfinite(seg)):
        return None
    if mode == "rms":
        val = math.sqrt(float(np.mean(seg * seg)))
    elif mode == "abs_mean":
        val = float(np.mean(np.abs(seg)))
    else:
        val = float(np.mean(seg))
    return val if math.isfinite(val) else None


def estimate_stroke_freq(
    pitch: np.ndarray,
    fs: float,
    active_segments: list[tuple[float, float]],
    offset: float = 0.0,
) -> float:
    """Peak active-clicking stroke frequency in [0.08, 0.30] Hz (Hann + zero-padded FFT)."""
    nfft = 16384
    freqs = np.fft.rfftfreq(nfft, d=1.0 / fs)
    band = (freqs >= 0.08) & (freqs <= 0.30)
    psd_acc = np.zeros(int(np.sum(band)), dtype=np.float64)
    w_tot = 0.0
    for a, b in active_segments:
        if b - a < 30.0:
            continue
        sl = window_slice(len(pitch), a, b, fs, offset=offset)
        if sl is None:
            continue
        seg = pitch[sl[0] : sl[1] + 1]
        if seg.size < int(round(25.0 * fs)) or not np.all(np.isfinite(seg)):
            continue
        t_ax = np.arange(seg.size, dtype=np.float64)
        slope, intercept = np.polyfit(t_ax, seg, 1)
        det = seg - (slope * t_ax + intercept)
        win = np.hanning(seg.size)
        spec = np.fft.rfft(det * win, n=nfft)
        psd_acc += (np.abs(spec[band]) ** 2) * (seg.size / float(np.sum(win * win)))
        w_tot += float(seg.size)
    if w_tot == 0.0 or not np.any(psd_acc > 0.0):
        return 0.16  # fallback ~6.25 s period if no >=30 s active segment
    f_band = freqs[band]
    return float(f_band[int(np.argmax(psd_acc))])


def causal_stroke_phase(
    pitch: np.ndarray,
    t0: float,
    f_s: float,
    fs: float,
    offset: float = 0.0,
    min_amp: float = 0.005,
) -> float | None:
    """Strictly causal harmonic phase at t0 fitted ONLY on [t0 - 15.0, t0].

    Convention (matches T-1793):
      0 rad   = nose-up peak
      pi/2    = nose falling fastest
      pi      = nose-down trough
      3*pi/2  = nose rising fastest
    """
    sl = window_slice(len(pitch), t0 - 15.0, t0, fs, offset=offset)
    if sl is None:
        return None
    i0, i1 = sl
    seg = pitch[i0 : i1 + 1]
    if seg.size < max(10, int(round(12.0 * fs))) or not np.all(np.isfinite(seg)):
        return None
    tau = (np.arange(i0, i1 + 1, dtype=np.float64) / fs + offset) - t0
    omega = 2.0 * math.pi * f_s
    x_mat = np.column_stack([np.ones_like(tau), tau, np.cos(omega * tau), np.sin(omega * tau)])
    beta, *_ = np.linalg.lstsq(x_mat, seg, rcond=None)
    c_cos, c_sin = float(beta[2]), float(beta[3])
    amp = math.hypot(c_cos, c_sin)
    if not math.isfinite(amp) or amp <= min_amp:
        return None
    phi = math.atan2(-c_sin, c_cos) % (2.0 * math.pi)
    return phi


def hilbert_stroke_phase_series(pitch: np.ndarray, fs: float) -> np.ndarray:
    """Non-causal T-1793 sensitivity: 0.08-0.30 Hz 3rd-order Butterworth sosfiltfilt + Hilbert."""
    sos = butter(3, [0.08, 0.30], btype="bandpass", fs=fs, output="sos")
    # Replace non-finite samples only if needed (all S06/sw17 aligned are finite)
    filt = sosfiltfilt(sos, np.asarray(pitch, dtype=np.float64))
    analytic = hilbert(filt)
    # analytic = A * exp(i * (omega*t + phi)), matches cos = peak at 0, falling at +pi/2
    return np.angle(analytic) % (2.0 * math.pi)


def collect_leg_events(
    tl: np.ndarray,
    zl: np.ndarray,
    hi_z: float,
    pre_win: float = 15.0,
    pause_thr: float = 5.00,
    active_thr: float = 2.50,
    exclude_intervals: list[tuple[float, float]] | None = None,
    t_min_bound: float | None = None,
    t_max_bound: float | None = None,
) -> tuple[list[tuple[float, float]], list[float], list[tuple[float, float]]]:
    """Return (onset_pauses, ctrl_times, active_segments_ge30s) for one transit leg."""
    ml = np.isfinite(zl) & (zl <= hi_z)
    if int(np.sum(ml)) < 20:
        return [], [], []
    dt = np.diff(tl)
    v = ml[:-1] & ml[1:]
    if float(np.sum(dt[v])) < 60.0:
        return [], [], []

    # Contiguous active segments (dt <= 2.50 s and both endpoints in mask)
    segs: list[tuple[float, float]] = []
    cur_start: float | None = None
    for j in range(len(dt)):
        if v[j] and dt[j] <= active_thr:
            if cur_start is None:
                cur_start = float(tl[j])
        else:
            if cur_start is not None:
                if float(tl[j]) - cur_start >= 30.0:
                    segs.append((cur_start, float(tl[j])))
                cur_start = None
    if cur_start is not None and float(tl[-1]) - cur_start >= 30.0:
        segs.append((cur_start, float(tl[-1])))

    t0_leg = float(tl[0])
    onsets: list[tuple[float, float]] = []
    for k in np.flatnonzero(v & (dt > pause_thr)):
        tk, tk1 = float(tl[k]), float(tl[k + 1])
        if exclude_intervals and any(b + 1.0 >= tk and a - 1.0 <= tk1 for a, b in exclude_intervals):
            continue
        if tk - pre_win < t0_leg:
            continue
        if (t_min_bound is not None and tk - pre_win < t_min_bound) or (
            t_max_bound is not None and tk + 5.0 > t_max_bound
        ):
            continue
        j0 = int(np.searchsorted(tl, tk - pre_win, side="right")) - 1
        if j0 >= 0 and all(dt[j] <= active_thr and ml[j] and ml[j + 1] for j in range(j0, k)):
            onsets.append((tk, tk1))

    ctrls: list[float] = []
    last_c = -1e18
    for k in np.flatnonzero(v & (dt <= active_thr)):
        tk = float(tl[k])
        if tk - last_c < 2.0:
            continue
        if tk - pre_win < t0_leg:
            continue
        if (t_min_bound is not None and tk - pre_win < t_min_bound) or (
            t_max_bound is not None and tk > t_max_bound
        ):
            continue
        j0 = int(np.searchsorted(tl, tk - pre_win, side="right")) - 1
        if j0 >= 0 and all(dt[j] <= active_thr and ml[j] and ml[j + 1] for j in range(j0, k)):
            ctrls.append(tk)
            last_c = tk
    return onsets, ctrls, segs


def loto_projected_coherence(dz_list: list[complex]) -> tuple[list[float], float, float]:
    """Leave-one-tag-out projection of each tag's complex vector onto the others' mean direction."""
    n = len(dz_list)
    if n < 2:
        return [], math.nan, math.nan
    total = sum(dz_list)
    projs: list[float] = []
    for z in dz_list:
        loo = total - z
        mag = abs(loo)
        if mag == 0.0:
            projs.append(0.0)
        else:
            u = loo / mag
            projs.append(z.real * u.real + z.imag * u.imag)
    mean_z = total / float(n)
    angle_deg = (math.degrees(cmath.phase(mean_z))) % 360.0
    return projs, float(np.mean(projs)), angle_deg


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator, n_mc: int = 10000) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    if n <= 16:
        cnt = 0
        total = 1 << n
        for mask in range(total):
            s = 0.0
            for i in range(n):
                s += vals[i] if ((mask >> i) & 1) else -vals[i]
            if abs(s / n) >= obs - 1e-15:
                cnt += 1
        return cnt / total
    signs = rng.choice([-1.0, 1.0], size=(n_mc, n))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_mc + 1))


def boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> list[float]:
    if len(vals) == 0:
        return [math.nan, math.nan]
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return [float(lo), float(hi)]


def summarize(vals: list[float], rng: np.random.Generator) -> dict:
    a = np.asarray([x for x in vals if math.isfinite(x)], dtype=np.float64)
    return {
        "n": int(len(a)),
        "mean": float(np.mean(a)) if len(a) else math.nan,
        "neg": int(np.sum(a < 0.0)),
        "pos": int(np.sum(a > 0.0)),
        "p": sign_flip_p(a, rng),
        "ci95": boot_ci(a, rng),
    }


def load_clall_subset(path: Path, tag_set: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            ps = line.split()
            if len(ps) < 4:
                continue
            tg = ps[2].strip('"')
            if tg not in tag_set or ps[1] == "NA" or ps[3] == "NA":
                continue
            try:
                tv, zv = float(ps[1]), float(ps[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw_t[tg].append(tv)
                raw_z[tg].append(zv)
    out = {}
    for tg in sorted(raw_t):
        t = np.asarray(raw_t[tg], dtype=np.float64)
        z = np.asarray(raw_z[tg], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tg] = (t[order], z[order])
    return out


def load_s06_tag(path: Path) -> dict:
    m = sio.loadmat(path, simplify_cells=True)
    fs = float(np.asarray(m["fs"]).flat[0])
    aw = np.asarray(m["Aw"], dtype=np.float64)
    pitch = np.asarray(m["pitch"], dtype=np.float64).ravel()
    pp = np.asarray(m["p"], dtype=np.float64).ravel()
    sigs = compute_signals(pitch, pp, fs, aw=aw)
    sigs["fs"] = fs
    sigs["hilb_phase"] = hilbert_stroke_phase_series(pitch, fs)
    return sigs


def event_metrics(sigs: dict, tk: float, fs: float, offset: float = 0.0, has_odba: bool = True) -> dict | None:
    s_b_dp = window_stat(sigs["dpitch"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="rms")
    s_i_dp = window_stat(sigs["dpitch"], tk + 1.2, tk + 5.0, fs, offset=offset, mode="rms")
    s_b_dr = window_stat(sigs["dpitch_raw"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="mean")
    s_i_dr = window_stat(sigs["dpitch_raw"], tk + 1.2, tk + 5.0, fs, offset=offset, mode="mean")
    p_b = window_stat(sigs["p"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="mean")
    absp_b = window_stat(sigs["pitch"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="abs_mean")
    v_b = window_stat(sigs["v_abs"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="mean")
    if None in (s_b_dp, s_i_dp, s_b_dr, s_i_dr, p_b, absp_b, v_b):
        return None
    if min(s_b_dp, s_i_dp, s_b_dr, s_i_dr) <= 0.0:
        return None
    out = {
        "in_dpitch": math.log(s_i_dp / s_b_dp),
        "in_raw": math.log(s_i_dr / s_b_dr),
        "p_base": p_b,
        "abs_pitch_deg": math.degrees(absp_b),
        "v_abs": v_b,
    }
    if has_odba:
        s_b_od = window_stat(sigs["odba"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="mean")
        s_i_od = window_stat(sigs["odba"], tk + 1.2, tk + 5.0, fs, offset=offset, mode="mean")
        if s_b_od is None or s_i_od is None or min(s_b_od, s_i_od) <= 0.0:
            return None
        out["in_odba"] = math.log(s_i_od / s_b_od)
        out["base_odba"] = s_b_od
    return out


def fine_profile_02s(sigs: dict, tk: float, fs: float, offset: float = 0.0, has_jerk: bool = True) -> tuple[list[float], list[float]] | None:
    """20 x 0.2 s unsmoothed bins on [-2.0, +2.0) s relative to [-15.0, -6.0] s baseline."""
    s_ref_r = window_stat(sigs["dpitch_raw"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="mean")
    if s_ref_r is None or s_ref_r <= 0.0:
        return None
    s_ref_j = window_stat(sigs["jerk"], tk - 15.0, tk - 6.0, fs, offset=offset, mode="mean") if has_jerk else 1.0
    if has_jerk and (s_ref_j is None or s_ref_j <= 0.0):
        return None
    prof_r, prof_j = [], []
    for k in range(-10, 10):
        a = tk + 0.2 * k
        b = tk + 0.2 * (k + 1) - 1e-9
        vr = window_stat(sigs["dpitch_raw"], a, b, fs, offset=offset, mode="mean")
        if vr is None or vr <= 0.0:
            return None
        prof_r.append(math.log(vr / s_ref_r))
        if has_jerk:
            vj = window_stat(sigs["jerk"], a, b, fs, offset=offset, mode="mean")
            if vj is None or vj <= 0.0:
                return None
            prof_j.append(math.log(vj / s_ref_j))
    return prof_r, prof_j


def analyze_s06(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    s06_map: dict[str, dict],
    leg_mode: str = "pooled",
    seed: int = SEED,
) -> dict:
    rng = np.random.default_rng(seed)
    tags = sorted(tg for tg in s06_map if tg in clall)
    per_tag: dict[str, dict] = {}
    dz_causal_list: list[complex] = []
    dz_hilb_list: list[complex] = []
    z_on_causal_list: list[complex] = []
    z_ct_causal_list: list[complex] = []
    d_R_causal: list[float] = []
    d_R_hilb: list[float] = []
    fs_vals: list[float] = []

    n_short_tot = n_long_tot = 0
    for tg in tags:
        t, z = clall[tg]
        sigs = s06_map[tg]
        fs = sigs["fs"]
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        starts, ends = np.r_[0, splits], np.r_[splits, len(t)]

        # First pass: collect active segments (>=30s) to estimate tag stroke frequency
        all_segs: list[tuple[float, float]] = []
        leg_records = []
        for s, e in zip(starts, ends):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            mz = float(np.max(zd))
            if mz < 200.0:
                continue
            im = int(np.argmax(zd))
            hi_z = 0.75 * mz
            for li, (tl, zl) in enumerate([(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]):
                on_ev, ct_ev, segs = collect_leg_events(tl, zl, hi_z)
                all_segs.extend(segs)
                if (leg_mode == "asc" and li == 0) or (leg_mode == "desc" and li == 1):
                    continue
                leg_records.append((li, on_ev, ct_ev))
        f_s = estimate_stroke_freq(sigs["pitch"], fs, all_segs)
        fs_vals.append(f_s)

        ph_on_c, ph_ct_c, ph_on_h, ph_ct_h = [], [], [], []
        ev_s, ev_l = [], []
        pr_s, pr_l, pj_s, pj_l = [], [], [], []
        asc_s = asc_l = 0
        for li, on_ev, ct_ev in leg_records:
            for tk, tk1 in on_ev:
                phi_c = causal_stroke_phase(sigs["pitch"], tk, f_s, fs)
                if phi_c is not None:
                    ph_on_c.append(phi_c)
                si = min(len(sigs["hilb_phase"]) - 1, max(0, int(round(tk * fs))))
                ph_on_h.append(float(sigs["hilb_phase"][si]))
                em = event_metrics(sigs, tk, fs, has_odba=True)
                if em is None:
                    continue
                fp = fine_profile_02s(sigs, tk, fs, has_jerk=True)
                if tk1 - tk <= 8.0:
                    ev_s.append(em)
                    asc_s += li
                    if fp is not None:
                        pr_s.append(fp[0]); pj_s.append(fp[1])
                else:
                    ev_l.append(em)
                    asc_l += li
                    if fp is not None:
                        pr_l.append(fp[0]); pj_l.append(fp[1])
            for tc in ct_ev:
                phi_c = causal_stroke_phase(sigs["pitch"], tc, f_s, fs)
                if phi_c is not None:
                    ph_ct_c.append(phi_c)
                si = min(len(sigs["hilb_phase"]) - 1, max(0, int(round(tc * fs))))
                ph_ct_h.append(float(sigs["hilb_phase"][si]))

        rec: dict = {"f_s": f_s, "n_short": len(ev_s), "n_long": len(ev_l), "n_ph_on": len(ph_on_c), "n_ph_ct": len(ph_ct_c)}
        if ph_on_c and ph_ct_c:
            z_on = sum(cmath.exp(1j * p) for p in ph_on_c) / len(ph_on_c)
            z_ct = sum(cmath.exp(1j * p) for p in ph_ct_c) / len(ph_ct_c)
            z_on_causal_list.append(z_on)
            z_ct_causal_list.append(z_ct)
            dz_causal_list.append(z_on - z_ct)
            d_R_causal.append(abs(z_on) - abs(z_ct))
            rec["R_on_causal"] = abs(z_on)
            rec["R_ct_causal"] = abs(z_ct)
            rec["ang_on_causal_deg"] = math.degrees(cmath.phase(z_on)) % 360.0
        if ph_on_h and ph_ct_h:
            zh_on = sum(cmath.exp(1j * p) for p in ph_on_h) / len(ph_on_h)
            zh_ct = sum(cmath.exp(1j * p) for p in ph_ct_h) / len(ph_ct_h)
            dz_hilb_list.append(zh_on - zh_ct)
            d_R_hilb.append(abs(zh_on) - abs(zh_ct))
            rec["R_on_hilb"] = abs(zh_on)
            rec["R_ct_hilb"] = abs(zh_ct)
            rec["ang_on_hilb_deg"] = math.degrees(cmath.phase(zh_on)) % 360.0

        n_short_tot += len(ev_s)
        n_long_tot += len(ev_l)
        if ev_s and ev_l:
            for key in ("in_odba", "in_dpitch", "in_raw", "p_base", "abs_pitch_deg", "v_abs"):
                ms = float(np.mean([e[key] for e in ev_s]))
                ml = float(np.mean([e[key] for e in ev_l]))
                rec[f"s_{key}"] = ms
                rec[f"l_{key}"] = ml
                rec[f"d_{key}"] = ml - ms
            rec["d_base_odba"] = math.log(
                float(np.mean([e["base_odba"] for e in ev_l])) / float(np.mean([e["base_odba"] for e in ev_s]))
            )
            rec["d_asc_frac"] = (asc_l / len(ev_l)) - (asc_s / len(ev_s))
        if pr_s:
            rec["prof_r_s"] = np.mean(np.asarray(pr_s), axis=0).tolist()
            rec["prof_j_s"] = np.mean(np.asarray(pj_s), axis=0).tolist()
        if pr_l:
            rec["prof_r_l"] = np.mean(np.asarray(pr_l), axis=0).tolist()
            rec["prof_j_l"] = np.mean(np.asarray(pj_l), axis=0).tolist()
        per_tag[tg] = rec

    projs_c, r_loto_c, ang_c = loto_projected_coherence(dz_causal_list)
    projs_h, r_loto_h, ang_h = loto_projected_coherence(dz_hilb_list)
    paired_tags = [t for t in tags if "d_in_odba" in per_tag[t]]
    by_date: dict[str, list[dict]] = defaultdict(list)
    for t in paired_tags:
        by_date[t[:8]].append(per_tag[t])
    dates = sorted(by_date)

    res: dict = {
        "leg_mode": leg_mode,
        "n_tags": len(tags),
        "n_paired_tags": len(paired_tags),
        "n_dates": len(dates),
        "n_short": n_short_tot,
        "n_long": n_long_tot,
        "median_stroke_freq_hz": float(np.median(fs_vals)) if fs_vals else math.nan,
        "phase_causal": {
            "n_tags": len(dz_causal_list),
            "R_loto": summarize(projs_c, rng),
            "mean_dz_mag": float(abs(sum(dz_causal_list) / len(dz_causal_list))) if dz_causal_list else math.nan,
            "mean_dz_angle_deg": ang_c,
            "raw_mean_z_on_mag": float(abs(sum(z_on_causal_list) / len(z_on_causal_list))) if z_on_causal_list else math.nan,
            "raw_mean_z_ct_mag": float(abs(sum(z_ct_causal_list) / len(z_ct_causal_list))) if z_ct_causal_list else math.nan,
            "d_R_per_tag": summarize(d_R_causal, rng),
        },
        "phase_hilbert_noncausal": {
            "n_tags": len(dz_hilb_list),
            "R_loto": summarize(projs_h, rng),
            "mean_dz_mag": float(abs(sum(dz_hilb_list) / len(dz_hilb_list))) if dz_hilb_list else math.nan,
            "mean_dz_angle_deg": ang_h,
            "d_R_per_tag": summarize(d_R_hilb, rng),
        },
    }
    for k in ("in_odba", "in_dpitch", "in_raw", "p_base", "abs_pitch_deg", "v_abs"):
        res[f"s_{k}"] = summarize([per_tag[t][f"s_{k}"] for t in paired_tags], rng)
        res[f"l_{k}"] = summarize([per_tag[t][f"l_{k}"] for t in paired_tags], rng)
        res[f"d_{k}"] = summarize([per_tag[t][f"d_{k}"] for t in paired_tags], rng)
        res[f"date_d_{k}"] = summarize(
            [float(np.mean([x[f"d_{k}"] for x in by_date[dt]])) for dt in dates], rng
        )
    for k in ("d_base_odba", "d_asc_frac"):
        res[k] = summarize([per_tag[t][k] for t in paired_tags], rng)

    for pk in ("prof_r_s", "prof_r_l", "prof_j_s", "prof_j_l"):
        rows = [per_tag[t][pk] for t in tags if pk in per_tag[t]]
        res[pk] = np.mean(np.asarray(rows, dtype=np.float64), axis=0).tolist() if rows else []

    res["per_tag"] = {
        t: {k: v for k, v in per_tag[t].items() if not k.startswith("prof_")} for t in tags
    }
    return res


def analyze_sw17(sw17_dir: Path, seed: int = SEED) -> dict:
    p_data = sw17_dir / "sw17_196a_data.mat"
    p_dive = sw17_dir / "sw17_196a_dive.mat"
    if sha256_file(p_data) != SHA_SW17_DATA or sha256_file(p_dive) != SHA_SW17_DIVE:
        raise ValueError("SHA-256 mismatch for sw17_196a inputs")
    wh = sio.loadmat(p_data, simplify_cells=True)["whale"]
    dv = sio.loadmat(p_dive, simplify_cells=True)["diving"]
    rng = np.random.default_rng(seed)
    ev_s, ev_l = [], []
    ph_on, ph_ct = [], []
    dv_s: dict[int, list[dict]] = defaultdict(list)
    dv_l: dict[int, list[dict]] = defaultdict(list)

    for di, (w, d) in enumerate(zip(wh, dv)):
        tt = np.asarray(w["CLreg"], dtype=np.float64).ravel()
        zz = np.asarray(w["CLreg_depth"], dtype=np.float64).ravel()
        bs = np.asarray(w["buzz_start"], dtype=np.float64).ravel()
        be = np.asarray(w["buzz_end"], dtype=np.float64).ravel()
        bz = [(float(a), float(b)) for a, b in zip(bs, be) if math.isfinite(a) and math.isfinite(b)]
        pitch = np.asarray(d["pitch_data"], dtype=np.float64).ravel()
        pp = np.asarray(d["depth_data"], dtype=np.float64).ravel()
        fs = float(np.asarray(d["depth_fs"]).flat[0])
        ds = float(np.asarray(d["dive_start"]).flat[0])
        de = ds + (len(pitch) - 1) / fs
        if len(tt) < 2 or not np.any(np.isfinite(zz)) or float(np.nanmax(zz)) < 200.0 or not np.all(np.isfinite(pitch)):
            continue
        sigs = compute_signals(pitch, pp, fs, aw=None)
        im = int(np.nanargmax(zz))
        hi_z = 0.75 * float(np.nanmax(zz))
        segs_dive = []
        recs = []
        for tl, zl in [(tt[: im + 1], zz[: im + 1]), (tt[im:], zz[im:])]:
            on_ev, ct_ev, segs = collect_leg_events(tl, zl, hi_z, exclude_intervals=bz, t_min_bound=ds, t_max_bound=de)
            segs_dive.extend(segs)
            recs.append((on_ev, ct_ev))
        f_s = estimate_stroke_freq(pitch, fs, segs_dive, offset=ds)
        for on_ev, ct_ev in recs:
            for tk, tk1 in on_ev:
                pc = causal_stroke_phase(pitch, tk, f_s, fs, offset=ds)
                if pc is not None:
                    ph_on.append(pc)
                em = event_metrics(sigs, tk, fs, offset=ds, has_odba=False)
                if em is None:
                    continue
                if tk1 - tk <= 8.0:
                    ev_s.append(em); dv_s[di].append(em)
                else:
                    ev_l.append(em); dv_l[di].append(em)
            for tc in ct_ev:
                pc = causal_stroke_phase(pitch, tc, f_s, fs, offset=ds)
                if pc is not None:
                    ph_ct.append(pc)

    z_on = sum(cmath.exp(1j * p) for p in ph_on) / len(ph_on) if ph_on else 0j
    z_ct = sum(cmath.exp(1j * p) for p in ph_ct) / len(ph_ct) if ph_ct else 0j
    return {
        "n_short": len(ev_s),
        "n_long": len(ev_l),
        "n_dives_short": len(dv_s),
        "n_dives_long": len(dv_l),
        "s_in_dpitch": summarize([e["in_dpitch"] for e in ev_s], rng),
        "l_in_dpitch": summarize([e["in_dpitch"] for e in ev_l], rng),
        "s_in_raw": summarize([e["in_raw"] for e in ev_s], rng),
        "l_in_raw": summarize([e["in_raw"] for e in ev_l], rng),
        "diff_ev_in_dpitch": float(np.mean([e["in_dpitch"] for e in ev_l]) - np.mean([e["in_dpitch"] for e in ev_s])),
        "diff_ev_in_raw": float(np.mean([e["in_raw"] for e in ev_l]) - np.mean([e["in_raw"] for e in ev_s])),
        "diff_dive_in_dpitch": float(
            np.mean([np.mean([x["in_dpitch"] for x in dv_l[k]]) for k in dv_l])
            - np.mean([np.mean([x["in_dpitch"] for x in dv_s[k]]) for k in dv_s])
        ),
        "s_p_base": float(np.mean([e["p_base"] for e in ev_s])),
        "l_p_base": float(np.mean([e["p_base"] for e in ev_l])),
        "s_abs_pitch_deg": float(np.mean([e["abs_pitch_deg"] for e in ev_s])),
        "l_abs_pitch_deg": float(np.mean([e["abs_pitch_deg"] for e in ev_l])),
        "phase_on_R": abs(z_on),
        "phase_ct_R": abs(z_ct),
        "phase_dz_mag": abs(z_on - z_ct),
        "phase_dz_angle_deg": (math.degrees(cmath.phase(z_on - z_ct))) % 360.0 if (z_on - z_ct) != 0 else math.nan,
    }


def classify(primary: dict) -> tuple[str, str]:
    pc = primary["phase_causal"]
    rl = pc["R_loto"]
    dr = pc["d_R_per_tag"]
    if rl["mean"] >= 0.10 and rl["p"] <= 0.01 and dr["mean"] > 0.0 and dr["p"] <= 0.05:
        v_phase = "STROKE_PHASE_GATED"
    elif abs(rl["mean"]) < 0.08 and rl["p"] > 0.05 and rl["ci95"][1] < 0.15:
        v_phase = "PHASE_INDEPENDENT_STOP"
    else:
        v_phase = "INCONCLUSIVE"

    do = primary["d_in_odba"]
    dd = primary["d_in_dpitch"]
    if do["mean"] >= 0.15 and do["p"] <= 0.01 and dd["mean"] >= 0.15 and dd["p"] <= 0.01:
        v_dur = "LONG_LESS_GLIDE"
    elif (abs(do["mean"]) < 0.10 or do["p"] > 0.05) and (abs(dd["mean"]) < 0.10 or dd["p"] > 0.05):
        v_dur = "SAME_GLIDE_DEPTH"
    else:
        v_dur = "INCONCLUSIVE"
    return v_phase, v_dur


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s06-dir", type=Path, required=True)
    ap.add_argument("--sw17-dir", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    s06_files = {p.name.split("prh")[0]: p for p in sorted(args.s06_dir.glob("*.mat"))}
    keep23 = set(s06_files) - EXCLUDED
    clall23 = load_clall_subset(args.clall, keep23)
    s06_23 = {tg: load_s06_tag(s06_files[tg]) for tg in sorted(clall23)}

    primary = analyze_s06(clall23, s06_23, leg_mode="pooled")
    g1_asc = analyze_s06(clall23, s06_23, leg_mode="asc")
    g1_desc = analyze_s06(clall23, s06_23, leg_mode="desc")

    # G3: unexposed 24th tag sw16_134ad matched to sw16_134aprh13.mat
    clall_134 = load_clall_subset(args.clall, {"sw16_134ad"})
    s06_134 = {"sw16_134ad": load_s06_tag(s06_files["sw16_134a"])}
    g3_134 = analyze_s06(clall_134, s06_134, leg_mode="pooled")

    g4_az = analyze_sw17(args.sw17_dir)
    v_phase, v_dur = classify(primary)

    payload = {
        "verdict_phase": v_phase,
        "verdict_duration": v_dur,
        "primary": primary,
        "g1_asc": g1_asc,
        "g1_desc": g1_desc,
        "g3_sw16_134ad": g3_134,
        "g4_sw17_196a": g4_az,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    pc = primary["phase_causal"]
    ph = primary["phase_hilbert_noncausal"]
    print(f"VERDICT_PHASE: {v_phase} | VERDICT_DURATION: {v_dur}")
    print(
        f"PHASE CAUSAL (n={pc['n_tags']}t): R_loto={pc['R_loto']['mean']:+.4f} "
        f"[{pc['R_loto']['ci95'][0]:+.4f},{pc['R_loto']['ci95'][1]:+.4f}] p={pc['R_loto']['p']:.4f} | "
        f"|dz|={pc['mean_dz_mag']:.4f} ang={pc['mean_dz_angle_deg']:.1f}deg | "
        f"dR_tag={pc['d_R_per_tag']['mean']:+.4f} (p={pc['d_R_per_tag']['p']:.4f})"
    )
    print(
        f"PHASE HILB   (n={ph['n_tags']}t): R_loto={ph['R_loto']['mean']:+.4f} p={ph['R_loto']['p']:.4f} | "
        f"|dz|={ph['mean_dz_mag']:.4f} ang={ph['mean_dz_angle_deg']:.1f}deg | "
        f"dR_tag={ph['d_R_per_tag']['mean']:+.4f} (p={ph['d_R_per_tag']['p']:.4f})"
    )
    print(
        f"DURATION S06 (short={primary['n_short']}, long={primary['n_long']}, paired={primary['n_paired_tags']}t/{primary['n_dates']}d):"
    )
    for k in ("in_odba", "in_dpitch", "in_raw", "p_base", "abs_pitch_deg", "v_abs"):
        s, l, d = primary[f"s_{k}"], primary[f"l_{k}"], primary[f"d_{k}"]
        print(f"  {k:13s}: short={s['mean']:+.4f} long={l['mean']:+.4f} diff={d['mean']:+.4f} [{d['ci95'][0]:+.4f},{d['ci95'][1]:+.4f}] p={d['p']:.4f} (pos={d['pos']}/{d['n']})")
    print(f"  d_base_odba  : {primary['d_base_odba']['mean']:+.4f} (p={primary['d_base_odba']['p']:.4f})")
    print(f"  d_asc_frac   : {primary['d_asc_frac']['mean']:+.4f} (p={primary['d_asc_frac']['p']:.4f})")
    print(
        f"G3 sw16_134ad: short={g3_134['n_short']} long={g3_134['n_long']} | "
        f"per_tag={g3_134['per_tag'].get('sw16_134ad', {})}"
    )
    print(
        f"G4 sw17_196a : short={g4_az['n_short']} long={g4_az['n_long']} | "
        f"dp short={g4_az['s_in_dpitch']['mean']:+.4f} long={g4_az['l_in_dpitch']['mean']:+.4f} diff_ev={g4_az['diff_ev_in_dpitch']:+.4f} diff_dv={g4_az['diff_dive_in_dpitch']:+.4f} | "
        f"raw diff_ev={g4_az['diff_ev_in_raw']:+.4f} | phase |dz|={g4_az['phase_dz_mag']:.4f} ang={g4_az['phase_dz_angle_deg']:.1f}deg"
    )


if __name__ == "__main__":
    main()
