"""Independent second implementation for T-1030 (S09 4-buoy 10-second pace coupling).

Shares no code with experiments/pace_coupling.py. Uses independent implementations of:
  - envelope binning (explicit stride accumulation)
  - local peak detection (explicit refractory greedy scan, no scipy.signal.find_peaks)
  - cross-correlation (FFT-based Pearson correlation, no np.correlate)
  - 3D TDOA localization (L-BFGS-B objective minimization, no least_squares)
  - ridge regression (augmented SVD least squares, no normal equations)
"""
import argparse
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import optimize, signal

RATE = 100000
BIN = 50
FE = 2000
SOUND_SPEED = 1469.1
BUOY_NAMES = ("A", "B", "C", "D")
WIN_S = 10
GUARD_S = 4
LAM = 5.0
CLIP_VAL = 0.5

DEV_LIST = [
    ("2023-12-15", "2023-12-15--21-24-43--00-50-34.hdf5", 300, 360),
]

HELD_OUT_LIST = [
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 2760, 480),
    ("2023-12-11", "2023-12-11--22-17-30--02-03-33.hdf5", 5400, 480),
    ("2023-12-18", "2023-12-18--23-53-51--00-15-28.hdf5", 180, 480),
    ("2023-12-19", "2023-12-19--21-55-13--01-42-19.hdf5", 2400, 480),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 2400, 480),
    ("2023-12-28", "2023-12-28--17-08-10--01-16-10.hdf5", 2100, 480),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 1200, 480),
    ("2024-01-01", "2024-01-01--17-01-42--00-25-39.hdf5", 240, 480),
    ("2024-01-02", "2024-01-02--18-17-17--01-06-01.hdf5", 1200, 480),
    ("2024-01-04", "2024-01-04--20-55-35--00-56-36.hdf5", 1200, 480),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 3600, 480),
    ("2024-01-12", "2024-01-12--09-40-29--01-18-54.hdf5", 3900, 480),
]


def file_sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            b = f.read(1 << 20)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def bandpass_env(sig, f_lo, f_hi):
    sos = signal.butter(4, [f_lo, f_hi], btype="bandpass", fs=RATE, output="sos")
    # Independent chunked filtering (5 s blocks with carried state)
    zi = np.zeros((sos.shape[0], 2), dtype=np.float64)
    n_bins = len(sig) // BIN
    out = np.empty(n_bins, dtype=np.float64)
    blk = 5 * RATE
    for i in range(0, len(sig), blk):
        y, zi = signal.sosfilt(sos, sig[i:i + blk].astype(np.float64), zi=zi)
        b0 = i // BIN
        b1 = (i + len(y)) // BIN
        out[b0:b1] = np.sqrt(np.mean(y.reshape(-1, BIN) ** 2, axis=1))
    return out


def find_local_peaks_independent(arr, height, min_dist):
    """Independent peak finder matching scipy.signal.find_peaks greedy priority rule."""
    # Strict local maxima (handling flat plateaus by midpoint as scipy does)
    n = len(arr)
    peaks = []
    i = 1
    while i < n - 1:
        if arr[i] >= height and arr[i] > arr[i - 1]:
            j = i
            while j + 1 < n - 1 and arr[j + 1] == arr[i]:
                j += 1
            if arr[j] > arr[j + 1]:
                peaks.append((i + j) // 2)
            i = j + 1
        else:
            i += 1
    if not peaks:
        return np.array([], dtype=np.int64)
    p_arr = np.array(peaks, dtype=np.int64)
    order = np.argsort(-arr[p_arr], kind="mergesort")
    keep = np.ones(len(p_arr), dtype=bool)
    for idx_ord in order:
        if not keep[idx_ord]:
            continue
        p0 = p_arr[idx_ord]
        # Suppress neighbors within min_dist
        lo = idx_ord - 1
        while lo >= 0 and p0 - p_arr[lo] < min_dist:
            keep[lo] = False
            lo -= 1
        hi = idx_ord + 1
        while hi < len(p_arr) and p_arr[hi] - p0 < min_dist:
            keep[hi] = False
            hi += 1
    return p_arr[keep]


def fft_pearson_peak(x_ref, x_oth, t0, center, rad, h=12):
    tmpl = x_ref[t0 - h:t0 + h + 1]
    t_zm = tmpl - float(np.mean(tmpl))
    t_norm = math.sqrt(float(np.dot(t_zm, t_zm)))
    if t_norm < 1e-9:
        return 0.0, 0.0, center
    m = len(t_zm)
    seg = x_oth[center - rad - h:center + rad + h + 1]
    n_seg = len(seg)
    n_out = n_seg - m + 1
    n_fft = 1 << (n_seg + m - 1).bit_length()
    # Cross-correlation via FFT: corr(seg, t_zm) = irfft(rfft(seg) * conj(rfft(t_zm)))
    f_seg = np.fft.rfft(seg, n=n_fft)
    f_tm = np.fft.rfft(t_zm, n=n_fft)
    cc = np.fft.irfft(f_seg * np.conj(f_tm), n=n_fft)[:n_out]
    # Sliding variance of seg over length m
    c1 = np.empty(n_seg + 1, dtype=np.float64)
    c2 = np.empty(n_seg + 1, dtype=np.float64)
    c1[0] = 0.0
    c2[0] = 0.0
    np.cumsum(seg, out=c1[1:])
    np.cumsum(seg * seg, out=c2[1:])
    s1 = c1[m:] - c1[:-m]
    s2 = c2[m:] - c2[:-m]
    denom = np.sqrt(np.maximum(s2 - (s1 * s1) / m, 1e-12)) * t_norm
    r_vec = cc / denom
    best = int(np.argmax(r_vec))
    tb = center - rad + best
    return float(r_vec[best]), (tb - t0) * 1000.0 / FE, tb


def solve_3d_lbfgs(taus_ms, pos_dict, ref, others, sec_idx):
    pts = np.array([pos_dict[b][sec_idx] for b in [ref] + others], dtype=np.float64)
    rdiff = np.asarray(taus_ms, dtype=np.float64) * (SOUND_SPEED / 1000.0)
    # Direction-cosine plane-wave start
    mat = pts[1:] - pts[0]
    u, _, _, _ = np.linalg.lstsq(mat, -rdiff, rcond=None)
    un = math.sqrt(float(np.dot(u, u)))
    u = u / un if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    start = pts.mean(axis=0) + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    start[2] = float(np.clip(start[2], -500.0, -5.0))

    def obj(xyz):
        d = np.sqrt(np.sum((pts - xyz) ** 2, axis=1))
        e = (d[1:] - d[0]) - rdiff
        return 0.5 * float(np.dot(e, e))

    res = optimize.minimize(
        obj, start, method="L-BFGS-B",
        bounds=[(-25000.0, 25000.0), (-25000.0, 25000.0), (-600.0, -1.0)],
    )
    d_fin = np.sqrt(np.sum((pts - res.x) ** 2, axis=1))
    err = (d_fin[1:] - d_fin[0]) - rdiff
    return res.x, math.sqrt(float(np.dot(err, err))) / SOUND_SPEED * 1000.0


def window_log_median(tr_arr, a, b):
    t = tr_arr[:, 0]
    if len(t) < 2:
        return None
    dt = t[1:] - t[:-1]
    sel = (t[1:] >= a) & (t[1:] < b) & (t[:-1] >= a - 2.0) & (dt >= 0.25) & (dt <= 2.0)
    if int(np.sum(sel)) < 3:
        return None
    return math.log(float(np.median(dt[sel])))


def check_shared_multibuoy(ra, rb, t_lo, t_hi):
    sa = ra[(ra[:, 0] >= t_lo) & (ra[:, 0] < t_hi)]
    sb = rb[(rb[:, 0] >= t_lo) & (rb[:, 0] < t_hi)]
    for x in sa:
        for y in sb:
            if abs(x[4] - y[4]) > 1000:
                continue
            cnt = 0
            for c_idx in (4, 5, 6, 7):
                if abs(x[c_idx] - y[c_idx]) <= 6:
                    cnt += 1
            if cnt >= 2:
                return True
    return False


def analyze_date_independent(root, spec, decoy=False):
    date_s, _, start_sec, dur_sec = spec
    sigs, pos = {}, {}
    for b in BUOY_NAMES:
        stem = f"{date_s}_{start_sec}_{dur_sec}_Rec-{b}"
        tp = root / f"{stem}_top.npy"
        pp = root / f"{stem}_pos.npy"
        if not (tp.exists() and pp.exists()):
            return {"date": date_s, "status": f"missing_{b}", "rows": [], "counts": {}}
        sigs[b] = np.load(tp, allow_pickle=False)
        pos[b] = np.load(pp, allow_pickle=False)
        if not (np.all(np.isfinite(sigs[b])) and np.all(np.isfinite(pos[b]))):
            return {"date": date_s, "status": f"nonfinite_{b}", "rows": [], "counts": {}}
        if len(sigs[b]) != dur_sec * RATE or pos[b].shape != (dur_sec, 3):
            return {"date": date_s, "status": f"bad_shape_{b}", "rows": [], "counts": {}}

    if decoy:
        sigs = dict(sigs)
        sigs["C"] = np.roll(sigs["C"], 3 * RATE)
        sigs["D"] = np.roll(sigs["D"], 7 * RATE)

    env_sw = {b: bandpass_env(sigs[b], 1500.0, 12000.0) for b in BUOY_NAMES}
    env_vh = {b: bandpass_env(sigs[b], 15000.0, 35000.0) for b in BUOY_NAMES}

    ref = min(BUOY_NAMES, key=lambda b: float(np.median(env_sw[b][:20 * FE])))
    others = [b for b in BUOY_NAMES if b != ref]

    snr = {}
    logs = {}
    for b in BUOY_NAMES:
        sec_med = np.median(env_sw[b].reshape(-1, FE), axis=1)
        prev_med = np.empty_like(sec_med)
        prev_med[0] = sec_med[0]
        prev_med[1:] = sec_med[:-1]
        s = env_sw[b] / np.maximum(np.repeat(prev_med, FE), 1e-12)
        snr[b] = s
        logs[b] = np.log1p(s)

    bounds = {}
    for b1 in BUOY_NAMES:
        for b2 in BUOY_NAMES:
            if b1 != b2:
                d_max = float(np.max(np.sqrt(np.sum((pos[b1] - pos[b2]) ** 2, axis=1))))
                bounds[(b1, b2)] = int(math.ceil((d_max + 15.0) / 1450.0 * FE))

    raw_p = find_local_peaks_independent(snr[ref], 3.0, 50)
    margin = max(bounds.values()) + 40
    raw_p = raw_p[(raw_p >= margin) & (raw_p < len(snr[ref]) - margin)]
    sw_p = []
    for p in raw_p:
        e1 = float(np.sum(env_sw[ref][p - 10:p + 11] ** 2))
        e2 = float(np.sum(env_vh[ref][p - 10:p + 11] ** 2))
        if 10.0 * math.log10((e1 + 1e-12) / (e2 + 1e-12)) >= 6.0:
            sw_p.append(int(p))

    tracks = []
    for t0 in sw_p:
        t_sec = t0 / FE
        cands = []
        for ci, tr in enumerate(tracks):
            dt = t_sec - tr[-1][0]
            if len(tr) >= 3 and 0.04 <= dt <= 45.0:
                tail = np.array([x[1:4] for x in tr[-7:]], dtype=np.float64)
                exp_t = np.median(tail, axis=0)
                rs, sn_o, t_obs, tbs = [], [], [], []
                for bi, b in enumerate(others):
                    ctr = t0 + int(round(exp_t[bi] * FE / 1000.0))
                    if ctr - 24 < 0 or ctr + 25 >= len(logs[b]):
                        rs.append(0.0); sn_o.append(0.0); t_obs.append(0.0); tbs.append(ctr)
                    else:
                        r, tm, tb = fft_pearson_peak(logs[ref], logs[b], t0, ctr, 10, 12)
                        rs.append(r); sn_o.append(float(snr[b][tb])); t_obs.append(tm); tbs.append(tb)
                if min(rs) >= 0.55 and sum(r >= 0.68 and s >= 2.0 for r, s in zip(rs, sn_o)) >= 2:
                    ok = (abs(t_obs[0] - t_obs[1]) * FE / 1000.0 <= bounds[(others[0], others[1])] and
                          abs(t_obs[0] - t_obs[2]) * FE / 1000.0 <= bounds[(others[0], others[2])] and
                          abs(t_obs[1] - t_obs[2]) * FE / 1000.0 <= bounds[(others[1], others[2])])
                    if ok:
                        cands.append((sum(rs) / 3.0, ci, t_obs, tbs))
        if cands:
            cands.sort(reverse=True)
            if len(cands) == 1 or (cands[0][0] - cands[1][0] >= 0.08):
                _, ci, t_obs, tbs = cands[0]
                tracks[ci].append((t_sec, t_obs[0], t_obs[1], t_obs[2], t0, tbs[0], tbs[1], tbs[2], float(snr[ref][t0])))
                continue
            continue

        t_obs, rs, sn_o, tbs = [], [], [], []
        for b in others:
            r, tm, tb = fft_pearson_peak(logs[ref], logs[b], t0, t0, bounds[(ref, b)], 12)
            t_obs.append(tm); rs.append(r); sn_o.append(float(snr[b][tb])); tbs.append(tb)
        ok = (abs(t_obs[0] - t_obs[1]) * FE / 1000.0 <= bounds[(others[0], others[1])] and
              abs(t_obs[0] - t_obs[2]) * FE / 1000.0 <= bounds[(others[0], others[2])] and
              abs(t_obs[1] - t_obs[2]) * FE / 1000.0 <= bounds[(others[1], others[2])])
        if ok and min(rs) >= 0.58 and sum(r >= 0.68 and s >= 2.2 for r, s in zip(rs, sn_o)) >= 2:
            tv = np.array(t_obs, dtype=np.float64)
            best_c, best_d = None, 1e9
            for ci, tr in enumerate(tracks):
                dt = t_sec - tr[-1][0]
                if 0.04 <= dt <= 45.0:
                    tail = np.array([x[1:4] for x in tr[-7:]], dtype=np.float64)
                    dm = float(np.linalg.norm(tv - np.median(tail, axis=0)))
                    if dm <= 7.0 + 0.2 * dt and dm < best_d:
                        best_d, best_c = dm, ci
            rec = (t_sec, t_obs[0], t_obs[1], t_obs[2], t0, tbs[0], tbs[1], tbs[2], float(snr[ref][t0]))
            if best_c is None:
                tracks.append([rec])
            else:
                tracks[best_c].append(rec)

    tr_list = [(ci, np.array(tr, dtype=np.float64)) for ci, tr in enumerate(tracks) if len(tr) >= 10]
    v20 = 0
    for _, arr in tr_list:
        if len(arr) >= 20:
            ps = int(np.clip(np.median(arr[:, 0]), 0, dur_sec - 1))
            _, res = solve_3d_lbfgs(np.median(arr[:, 1:4], axis=0), pos, ref, others, ps)
            if res <= 2.5:
                v20 += 1

    rows = []
    no_out = 0
    for bi, (tid_b, rb) in enumerate(tr_list):
        for t0 in range(2 * WIN_S, dur_sec - GUARD_S - WIN_S + 1, WIN_S):
            pb = rb[rb[:, 0] < t0]
            if len(pb) < 8:
                continue
            b1 = window_log_median(pb, t0 - 2 * WIN_S, t0 - WIN_S)
            b2 = window_log_median(pb, t0 - WIN_S, t0)
            if b1 is None or b2 is None:
                continue
            med_b = float(np.median(np.diff(pb[:, 0])))
            if not (0.30 <= med_b <= 1.80):
                continue
            tau_b = np.median(pb[-7:, 1:4], axis=0)
            xyz_b, res_b = solve_3d_lbfgs(tau_b, pos, ref, others, min(t0, dur_sec - 1))
            if res_b > 2.5:
                continue
            cands = []
            for ai, (tid_a, ra) in enumerate(tr_list):
                if ai == bi:
                    continue
                pa = ra[ra[:, 0] < t0]
                if len(pa) < 8:
                    continue
                a1 = window_log_median(pa, t0 - 2 * WIN_S, t0 - WIN_S)
                a2 = window_log_median(pa, t0 - WIN_S, t0)
                if a1 is None or a2 is None:
                    continue
                med_a = float(np.median(np.diff(pa[:, 0])))
                if not (0.30 <= med_a <= 1.80):
                    continue
                tau_a = np.median(pa[-7:, 1:4], axis=0)
                sep = float(np.linalg.norm(tau_a - tau_b))
                if sep < 35.0:
                    continue
                xyz_a, res_a = solve_3d_lbfgs(tau_a, pos, ref, others, min(t0, dur_sec - 1))
                if res_a > 2.5:
                    continue
                if check_shared_multibuoy(pa, pb, t0 - 2 * WIN_S, t0):
                    continue
                ina = pa[pa[:, 0] >= t0 - 2 * WIN_S]
                cands.append((float(np.median(ina[:, 8])), len(ina), -tid_a, ai, a1, a2, sep, xyz_a))
            if not cands:
                continue
            cands.sort(reverse=True)
            _, _, _, ai_sel, a1v, a2v, sep, xyz_a = cands[0]
            tid_a_sel, ra_sel = tr_list[ai_sel]
            b3 = window_log_median(rb, t0 + GUARD_S, t0 + GUARD_S + WIN_S)
            if b3 is None:
                no_out += 1
                continue
            r_ref = pos[ref][min(t0, dur_sec - 1)]
            dc = float((np.linalg.norm(xyz_a - xyz_b) + np.linalg.norm(xyz_b - r_ref) - np.linalg.norm(xyz_a - r_ref)) / SOUND_SPEED)
            af1 = window_log_median(ra_sel, t0 + GUARD_S + WIN_S, t0 + GUARD_S + 2 * WIN_S) if t0 + GUARD_S + 3 * WIN_S <= dur_sec else None
            af2 = window_log_median(ra_sel, t0 + GUARD_S + 2 * WIN_S, t0 + GUARD_S + 3 * WIN_S) if t0 + GUARD_S + 3 * WIN_S <= dur_sec else None
            daf = None if (af1 is None or af2 is None) else float(np.clip(af2 - af1, -CLIP_VAL, CLIP_VAL))
            rows.append({
                "date": date_s,
                "t0": t0,
                "tid_a": tid_a_sel,
                "tid_b": tid_b,
                "b1": b1,
                "b2": b2,
                "b3": b3,
                "y": b3 - b2,
                "db_prev": b2 - b1,
                "da": float(np.clip(a2v - a1v, -CLIP_VAL, CLIP_VAL)),
                "da_fut": daf,
                "sep_ms": sep,
                "dcausal_s": dc,
            })
    rows.sort(key=lambda r: (r["t0"], r["tid_b"]))
    return {
        "date": date_s,
        "status": "ok",
        "ref": ref,
        "rows": rows,
        "counts": {"peaks_sw": len(sw_p), "verified_tracks_20": v20, "scored": len(rows), "no_out": no_out},
    }


def ridge_svd_lodo(rows, keys):
    dates = sorted({r["date"] for r in rows})
    if len(dates) < 2:
        return {}
    out = {}
    for te_d in dates:
        tr = [r for r in rows if r["date"] != te_d]
        te = [r for r in rows if r["date"] == te_d]
        tr_dates = [r["date"] for r in tr]
        cnt = {}
        for d in tr_dates:
            cnt[d] = cnt.get(d, 0) + 1
        w = np.array([1.0 / cnt[d] for d in tr_dates], dtype=np.float64)
        w *= len(tr) / float(np.sum(w))
        x_tr = np.array([[r[k] for k in keys] for r in tr], dtype=np.float64)
        y_tr = np.array([r["y"] for r in tr], dtype=np.float64)
        mu = np.sum(w[:, None] * x_tr, axis=0) / np.sum(w)
        sd = np.maximum(np.sqrt(np.sum(w[:, None] * (x_tr - mu) ** 2, axis=0) / np.sum(w)), 1e-8)
        z_tr = (x_tr - mu) / sd
        sw = np.sqrt(w)
        # Augmented least squares via SVD (no normal equations)
        p = len(keys)
        a_top = np.column_stack([sw, z_tr * sw[:, None]])
        a_bot = np.zeros((p, p + 1), dtype=np.float64)
        for j in range(p):
            a_bot[j, j + 1] = math.sqrt(LAM)
        a_aug = np.vstack([a_top, a_bot])
        y_aug = np.concatenate([y_tr * sw, np.zeros(p, dtype=np.float64)])
        beta, _, _, _ = np.linalg.lstsq(a_aug, y_aug, rcond=None)
        x_te = np.array([[r[k] for k in keys] for r in te], dtype=np.float64)
        y_te = np.array([r["y"] for r in te], dtype=np.float64)
        pred = beta[0] + ((x_te - mu) / sd) @ beta[1:]
        err = y_te - pred
        out[te_d] = {
            "n": len(te),
            "mse": float(np.mean(err ** 2)),
            "mae": float(np.mean(np.abs(err))),
            "slope_last": float(beta[-1] / sd[-1]),
        }
    return out


def score_independent(rows):
    d0 = ridge_svd_lodo(rows, ["b2", "db_prev"])
    d1 = ridge_svd_lodo(rows, ["b2", "db_prev", "da"])
    ds = sorted(d0)
    if len(ds) < 2:
        return {"n_dates": len(ds), "n_rows": len(rows)}
    mse0 = float(np.mean([d0[d]["mse"] for d in ds]))
    mse1 = float(np.mean([d1[d]["mse"] for d in ds]))
    saving = mse0 - mse1
    # Circular shift permutation (exact same seed 20261221)
    rng = np.random.default_rng(20261221)
    by_d = {d: [i for i, r in enumerate(rows) if r["date"] == d] for d in ds}
    da_orig = np.array([r["da"] for r in rows], dtype=np.float64)
    ge = 0
    for _ in range(999):
        prows = [dict(r) for r in rows]
        for d in ds:
            inds = by_d[d]
            sh = int(rng.integers(0, len(inds)))
            vals = np.roll(da_orig[inds], sh)
            for idx_r, v in zip(inds, vals):
                prows[idx_r]["da"] = float(v)
        p1 = ridge_svd_lodo(prows, ["b2", "db_prev", "da"])
        sp = float(np.mean([d0[d]["mse"] - p1[d]["mse"] for d in ds]))
        if sp >= saving:
            ge += 1
    fut = [r for r in rows if r["da_fut"] is not None]
    placebo = None
    if len({r["date"] for r in fut}) >= 2:
        f0 = ridge_svd_lodo(fut, ["b2", "db_prev"])
        fp = ridge_svd_lodo(fut, ["b2", "db_prev", "da"])
        ff = ridge_svd_lodo(fut, ["b2", "db_prev", "da_fut"])
        fds = sorted(f0)
        placebo = {
            "n_rows": len(fut),
            "saving_past": float(np.mean([f0[d]["mse"] - fp[d]["mse"] for d in fds])),
            "saving_future": float(np.mean([f0[d]["mse"] - ff[d]["mse"] for d in fds])),
        }
    return {
        "n_dates": len(ds),
        "n_rows": len(rows),
        "mse0": mse0,
        "mse1": mse1,
        "saving": saving,
        "wins": sum(d0[d]["mse"] > d1[d]["mse"] for d in ds),
        "p_shift": (1 + ge) / 1000.0,
        "placebo_future": placebo,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="External S09 directory")
    ap.add_argument("--dev-only", action="store_true")
    ap.add_argument("--decoy", action="store_true")
    ap.add_argument("--from-rows-json", type=Path, help="Score directly from saved rows JSON")
    opts = ap.parse_args()

    if opts.from_rows_json:
        data = json.loads(opts.from_rows_json.read_text(encoding="utf-8"))
        print(json.dumps(score_independent(data["rows"]), indent=2))
        return

    specs = DEV_LIST if opts.dev_only else HELD_OUT_LIST
    all_rows = []
    for spec in specs:
        rep = analyze_date_independent(opts.folder, spec, decoy=False)
        all_rows.extend(rep["rows"])
        c = rep["counts"]
        print(f"check {rep['date']} status={rep['status']} ref={rep.get('ref','-')} "
              f"sw_peaks={c.get('peaks_sw',0)} vtracks20={c.get('verified_tracks_20',0)} "
              f"scored={c.get('scored',0)} no_out={c.get('no_out',0)}", flush=True)
        if opts.decoy and rep["status"] == "ok":
            drep = analyze_date_independent(opts.folder, spec, decoy=True)
            dc = drep["counts"]
            print(f"  check-decoy {drep['date']}: vtracks20={dc.get('verified_tracks_20',0)} scored={dc.get('scored',0)}", flush=True)
    if not opts.dev_only:
        print(json.dumps(score_independent(all_rows), indent=2))


if __name__ == "__main__":
    main()
