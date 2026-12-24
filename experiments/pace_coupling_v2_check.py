"""Independent second implementation for T-1030 Cycle 2 (Top-K 3D-closure tracker).

Shares no code with experiments/pace_coupling_v2.py. Uses independent implementations of:
  - chunked bandpass envelope extraction
  - explicit greedy local-peak detection (no scipy.signal.find_peaks)
  - FFT-based Pearson cross-correlation (no np.correlate)
  - L-BFGS-B 3D TDOA localization (no least_squares)
  - augmented SVD weighted ridge regression (no normal equations)
"""
import argparse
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
LAM = 20.0
WCAP = 10.0
CLIP_VAL = 0.5

CYCLE2_LIST = [
    ("2023-11-30", "2023-11-30--04-00-37--00-40-15.hdf5", 1200, 480),
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 2760, 480),
    ("2023-12-11", "2023-12-11--22-17-30--02-03-33.hdf5", 5400, 480),
    ("2023-12-19", "2023-12-19--21-55-13--01-42-19.hdf5", 2400, 480),
    ("2023-12-28", "2023-12-28--17-08-10--01-16-10.hdf5", 2100, 480),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 1200, 480),
    ("2024-01-04", "2024-01-04--20-55-35--00-56-36.hdf5", 1200, 480),
    ("2024-01-08", "2024-01-08--16-57-00--00-51-16.hdf5", 300, 480),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 3600, 480),
]


def bandpass_env(sig, f_lo, f_hi):
    sos = signal.butter(4, [f_lo, f_hi], btype="bandpass", fs=RATE, output="sos")
    zi = np.zeros((sos.shape[0], 2), dtype=np.float64)
    out = np.empty(len(sig) // BIN, dtype=np.float64)
    blk = 5 * RATE
    for i in range(0, len(sig), blk):
        y, zi = signal.sosfilt(sos, sig[i:i + blk].astype(np.float64), zi=zi)
        out[i // BIN:(i + len(y)) // BIN] = np.sqrt(np.mean(y.reshape(-1, BIN) ** 2, axis=1))
    return out


def find_peaks_ind(arr, height, min_dist):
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
        lo = idx_ord - 1
        while lo >= 0 and p0 - p_arr[lo] < min_dist:
            keep[lo] = False
            lo -= 1
        hi = idx_ord + 1
        while hi < len(p_arr) and p_arr[hi] - p0 < min_dist:
            keep[hi] = False
            hi += 1
    return p_arr[keep]


def fft_pearson_vec(x_ref, x_oth, t0, center, rad, h=12):
    tmpl = x_ref[t0 - h:t0 + h + 1]
    t_zm = tmpl - float(np.mean(tmpl))
    t_norm = math.sqrt(float(np.dot(t_zm, t_zm)))
    if t_norm < 1e-9:
        return None
    m = len(t_zm)
    seg = x_oth[center - rad - h:center + rad + h + 1]
    n_seg = len(seg)
    n_out = n_seg - m + 1
    n_fft = 1 << (n_seg + m - 1).bit_length()
    cc = np.fft.irfft(np.fft.rfft(seg, n=n_fft) * np.conj(np.fft.rfft(t_zm, n=n_fft)), n=n_fft)[:n_out]
    c1 = np.empty(n_seg + 1, dtype=np.float64)
    c2 = np.empty(n_seg + 1, dtype=np.float64)
    c1[0] = 0.0
    c2[0] = 0.0
    np.cumsum(seg, out=c1[1:])
    np.cumsum(seg * seg, out=c2[1:])
    s1 = c1[m:] - c1[:-m]
    s2 = c2[m:] - c2[:-m]
    denom = np.sqrt(np.maximum(s2 - (s1 * s1) / m, 1e-12)) * t_norm
    return cc / denom


def solve_3d_lbfgs(taus_ms, pos_dict, ref, others, sec_idx):
    pts = np.array([pos_dict[b][sec_idx] for b in [ref] + others], dtype=np.float64)
    rdiff = np.asarray(taus_ms, dtype=np.float64) * (SOUND_SPEED / 1000.0)
    u, _, _, _ = np.linalg.lstsq(pts[1:] - pts[0], -rdiff, rcond=None)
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


def check_shared(ra, rb, t_lo, t_hi):
    sa = ra[(ra[:, 0] >= t_lo) & (ra[:, 0] < t_hi)]
    sb = rb[(rb[:, 0] >= t_lo) & (rb[:, 0] < t_hi)]
    for x in sa:
        for y in sb:
            if abs(x[4] - y[4]) > 1000:
                continue
            if sum(abs(x[c_idx] - y[c_idx]) <= 6 for c_idx in (4, 5, 6, 7)) >= 2:
                return True
    return False


def analyze_date_v2_ind(root, spec, decoy=False):
    date_s, _, st, du = spec
    sigs, pos = {}, {}
    for b in BUOY_NAMES:
        stem = f"{date_s}_{st}_{du}_Rec-{b}"
        tp = root / f"{stem}_top.npy"
        pp = root / f"{stem}_pos.npy"
        if not (tp.exists() and pp.exists()):
            return {"date": date_s, "status": f"missing_{b}", "rows": [], "counts": {}}
        sigs[b] = np.load(tp, allow_pickle=False)
        pos[b] = np.load(pp, allow_pickle=False)
        if not (np.all(np.isfinite(sigs[b])) and np.all(np.isfinite(pos[b]))):
            return {"date": date_s, "status": f"nonfinite_{b}", "rows": [], "counts": {}}
        if len(sigs[b]) != du * RATE or pos[b].shape != (du, 3):
            return {"date": date_s, "status": f"bad_shape_{b}", "rows": [], "counts": {}}

    if decoy:
        sigs = dict(sigs)
        sigs["C"] = np.roll(sigs["C"], 3 * RATE)
        sigs["D"] = np.roll(sigs["D"], 7 * RATE)

    env_sw = {b: bandpass_env(sigs[b], 1500.0, 12000.0) for b in BUOY_NAMES}
    env_vh = {b: bandpass_env(sigs[b], 15000.0, 35000.0) for b in BUOY_NAMES}

    ref = min(BUOY_NAMES, key=lambda b: float(np.median(env_sw[b][:20 * FE])))
    others = [b for b in BUOY_NAMES if b != ref]

    snr, logs = {}, {}
    for b in BUOY_NAMES:
        sm = np.median(env_sw[b].reshape(-1, FE), axis=1)
        pm = np.empty_like(sm)
        pm[0] = sm[0]
        pm[1:] = sm[:-1]
        s = env_sw[b] / np.maximum(np.repeat(pm, FE), 1e-12)
        snr[b] = s
        logs[b] = np.log1p(s)

    bounds = {}
    for b1 in BUOY_NAMES:
        for b2 in BUOY_NAMES:
            if b1 != b2:
                d_max = float(np.max(np.sqrt(np.sum((pos[b1] - pos[b2]) ** 2, axis=1))))
                bounds[(b1, b2)] = int(math.ceil((d_max + 15.0) / 1450.0 * FE))

    raw_p = find_peaks_ind(snr[ref], 3.0, 50)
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
                exp_t = np.median(np.array([x[1:4] for x in tr[-7:]], dtype=np.float64), axis=0)
                rs, sn_o, t_obs, tbs = [], [], [], []
                for bi, b in enumerate(others):
                    ctr = t0 + int(round(exp_t[bi] * FE / 1000.0))
                    if ctr - 28 < 0 or ctr + 29 >= len(logs[b]):
                        rs.append(0.0); sn_o.append(0.0); t_obs.append(0.0); tbs.append(ctr)
                    else:
                        rv = fft_pearson_vec(logs[ref], logs[b], t0, ctr, 12, 12)
                        if rv is None:
                            rs.append(0.0); sn_o.append(0.0); t_obs.append(0.0); tbs.append(ctr)
                        else:
                            k = int(np.argmax(rv))
                            tb = ctr - 12 + k
                            rs.append(float(rv[k])); sn_o.append(float(snr[b][tb]))
                            t_obs.append((tb - t0) * 1000.0 / FE); tbs.append(tb)
                if min(rs) >= 0.45 and sum(r >= 0.65 and s >= 2.0 for r, s in zip(rs, sn_o)) >= 2:
                    ok = (abs(t_obs[0] - t_obs[1]) * FE / 1000.0 <= bounds[(others[0], others[1])] and
                          abs(t_obs[0] - t_obs[2]) * FE / 1000.0 <= bounds[(others[0], others[2])] and
                          abs(t_obs[1] - t_obs[2]) * FE / 1000.0 <= bounds[(others[1], others[2])])
                    if ok:
                        cands.append((sum(rs) / 3.0, ci, t_obs, tbs))
        if cands:
            cands.sort(reverse=True)
            if len(cands) == 1 or (cands[0][0] - cands[1][0] >= 0.06):
                _, ci, t_obs, tbs = cands[0]
                tracks[ci].append((t_sec, t_obs[0], t_obs[1], t_obs[2], t0, tbs[0], tbs[1], tbs[2], float(snr[ref][t0])))
                continue
            continue

        top_lists = []
        ok_all = True
        for b in others:
            rad = bounds[(ref, b)]
            rv = fft_pearson_vec(logs[ref], logs[b], t0, t0, rad, 12)
            if rv is None:
                ok_all = False
                break
            pks = find_peaks_ind(rv, 0.58, 30)
            c_b = []
            for k in pks:
                tb = t0 - rad + int(k)
                s = float(snr[b][tb])
                if s >= 2.0:
                    c_b.append((float(rv[k]), (tb - t0) * 1000.0 / FE, tb, s))
            if not c_b:
                ok_all = False
                break
            c_b.sort(reverse=True)
            top_lists.append(c_b[:5])
        if not ok_all:
            continue

        best_m = None
        best_sc = -1e9
        p_sec = min(int(t_sec), du - 1)
        for r0, tm0, tb0, s0 in top_lists[0]:
            for r1, tm1, tb1, s1 in top_lists[1]:
                if abs(tm0 - tm1) * FE / 1000.0 > bounds[(others[0], others[1])]:
                    continue
                for r2, tm2, tb2, s2 in top_lists[2]:
                    if (abs(tm0 - tm2) * FE / 1000.0 > bounds[(others[0], others[2])] or
                            abs(tm1 - tm2) * FE / 1000.0 > bounds[(others[1], others[2])]):
                        continue
                    if sum(r >= 0.68 and s >= 2.2 for r, s in ((r0, s0), (r1, s1), (r2, s2))) < 2:
                        continue
                    sc = r0 + r1 + r2
                    if sc > best_sc:
                        _, r3 = solve_3d_lbfgs((tm0, tm1, tm2), pos, ref, others, p_sec)
                        if r3 <= 2.0:
                            best_sc = sc
                            best_m = (tm0, tm1, tm2, tb0, tb1, tb2)
        if best_m is None:
            continue
        tm0, tm1, tm2, tb0, tb1, tb2 = best_m
        tv = np.array([tm0, tm1, tm2], dtype=np.float64)
        best_c, best_d = None, 1e9
        for ci, tr in enumerate(tracks):
            dt = t_sec - tr[-1][0]
            if 0.04 <= dt <= 45.0:
                dm = float(np.linalg.norm(tv - np.median(np.array([x[1:4] for x in tr[-7:]]), axis=0)))
                if dm <= 8.0 + 0.25 * dt and dm < best_d:
                    best_d, best_c = dm, ci
        rec = (t_sec, tm0, tm1, tm2, t0, tb0, tb1, tb2, float(snr[ref][t0]))
        if best_c is None:
            tracks.append([rec])
        else:
            tracks[best_c].append(rec)

    tr_list = [(ci, np.array(tr, dtype=np.float64)) for ci, tr in enumerate(tracks) if len(tr) >= 10]
    v20 = 0
    for _, arr in tr_list:
        if len(arr) >= 20:
            ps = int(np.clip(np.median(arr[:, 0]), 0, du - 1))
            _, res = solve_3d_lbfgs(np.median(arr[:, 1:4], axis=0), pos, ref, others, ps)
            if res <= 2.5:
                v20 += 1

    rows = []
    no_out = 0
    for bi, (tid_b, rb) in enumerate(tr_list):
        for t0 in range(2 * WIN_S, du - GUARD_S - WIN_S + 1, WIN_S):
            pb = rb[rb[:, 0] < t0]
            if len(pb) < 8:
                continue
            b1 = window_log_median(pb, t0 - 2 * WIN_S, t0 - WIN_S)
            b2 = window_log_median(pb, t0 - WIN_S, t0)
            if b1 is None or b2 is None:
                continue
            if not (0.30 <= float(np.median(np.diff(pb[:, 0]))) <= 1.80):
                continue
            tau_b = np.median(pb[-7:, 1:4], axis=0)
            xyz_b, res_b = solve_3d_lbfgs(tau_b, pos, ref, others, min(t0, du - 1))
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
                if not (0.30 <= float(np.median(np.diff(pa[:, 0]))) <= 1.80):
                    continue
                tau_a = np.median(pa[-7:, 1:4], axis=0)
                sep = float(np.linalg.norm(tau_a - tau_b))
                if sep < 35.0:
                    continue
                xyz_a, res_a = solve_3d_lbfgs(tau_a, pos, ref, others, min(t0, du - 1))
                if res_a > 2.5:
                    continue
                if check_shared(pa, pb, t0 - 2 * WIN_S, t0):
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
            r_ref = pos[ref][min(t0, du - 1)]
            dc = float((np.linalg.norm(xyz_a - xyz_b) +
                        np.linalg.norm(xyz_b - r_ref) -
                        np.linalg.norm(xyz_a - r_ref)) / SOUND_SPEED)
            af1 = window_log_median(ra_sel, t0 + GUARD_S + WIN_S, t0 + GUARD_S + 2 * WIN_S) if t0 + GUARD_S + 3 * WIN_S <= du else None
            af2 = window_log_median(ra_sel, t0 + GUARD_S + 2 * WIN_S, t0 + GUARD_S + 3 * WIN_S) if t0 + GUARD_S + 3 * WIN_S <= du else None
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


def ridge_svd_lodo_v2(rows, keys):
    dates = sorted({r["date"] for r in rows})
    if len(dates) < 2:
        return {}
    out = {}
    for te_d in dates:
        tr = [r for r in rows if r["date"] != te_d]
        te = [r for r in rows if r["date"] == te_d]
        cnt = {}
        for r in tr:
            cnt[r["date"]] = cnt.get(r["date"], 0) + 1
        w = np.array([min(cnt[r["date"]], WCAP) / cnt[r["date"]] for r in tr], dtype=np.float64)
        w *= len(tr) / float(np.sum(w))
        x_tr = np.array([[r[k] for k in keys] for r in tr], dtype=np.float64)
        y_tr = np.array([r["y"] for r in tr], dtype=np.float64)
        mu = np.sum(w[:, None] * x_tr, axis=0) / np.sum(w)
        sd = np.maximum(np.sqrt(np.sum(w[:, None] * (x_tr - mu) ** 2, axis=0) / np.sum(w)), 1e-8)
        z_tr = (x_tr - mu) / sd
        sw = np.sqrt(w)
        p = len(keys)
        a_top = np.column_stack([sw, z_tr * sw[:, None]])
        a_bot = np.zeros((p, p + 1), dtype=np.float64)
        for j in range(p):
            a_bot[j, j + 1] = math.sqrt(LAM)
        beta, _, _, _ = np.linalg.lstsq(np.vstack([a_top, a_bot]),
                                        np.concatenate([y_tr * sw, np.zeros(p)]), rcond=None)
        x_te = np.array([[r[k] for k in keys] for r in te], dtype=np.float64)
        y_te = np.array([r["y"] for r in te], dtype=np.float64)
        pred = beta[0] + ((x_te - mu) / sd) @ beta[1:]
        err = y_te - pred
        out[te_d] = {"n": len(te), "mse": float(np.mean(err ** 2)), "slope_last": float(beta[-1] / sd[-1])}
    return out


def agg_capped_ind(d_dict):
    ds = sorted(d_dict)
    ws = [min(d_dict[d]["n"], WCAP) for d in ds]
    return sum(w * d_dict[d]["mse"] for w, d in zip(ws, ds)) / sum(ws)


def score_v2_ind(rows):
    d0 = ridge_svd_lodo_v2(rows, ["b2", "db_prev"])
    d1 = ridge_svd_lodo_v2(rows, ["b2", "db_prev", "da"])
    ds = sorted(d0)
    if len(ds) < 2:
        return {"n_dates": len(ds), "n_rows": len(rows)}
    m0 = agg_capped_ind(d0)
    m1 = agg_capped_ind(d1)
    sav = m0 - m1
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
        p1 = ridge_svd_lodo_v2(prows, ["b2", "db_prev", "da"])
        if (m0 - agg_capped_ind(p1)) >= sav:
            ge += 1
    fut = [r for r in rows if r["da_fut"] is not None]
    plac = None
    if len({r["date"] for r in fut}) >= 2:
        f0 = ridge_svd_lodo_v2(fut, ["b2", "db_prev"])
        fp = ridge_svd_lodo_v2(fut, ["b2", "db_prev", "da"])
        ff = ridge_svd_lodo_v2(fut, ["b2", "db_prev", "da_fut"])
        plac = {
            "n_rows": len(fut),
            "saving_past": agg_capped_ind(f0) - agg_capped_ind(fp),
            "saving_future": agg_capped_ind(f0) - agg_capped_ind(ff),
        }
    return {
        "n_dates": len(ds),
        "n_rows": len(rows),
        "mse0": m0,
        "mse1": m1,
        "saving": sav,
        "wins_all": sum(d0[d]["mse"] > d1[d]["mse"] for d in ds),
        "p_shift": (1 + ge) / 1000.0,
        "placebo_future": plac,
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path)
    ap.add_argument("--decoy", action="store_true")
    ap.add_argument("--from-rows-json", type=Path)
    opts = ap.parse_args()
    if opts.from_rows_json:
        data = json.loads(opts.from_rows_json.read_text(encoding="utf-8"))
        print(json.dumps(score_v2_ind(data["rows"]), indent=2))
        return
    rows = []
    for spec in CYCLE2_LIST:
        rep = analyze_date_v2_ind(opts.folder, spec, decoy=False)
        rows.extend(rep["rows"])
        c = rep["counts"]
        print(f"v2-check {rep['date']} status={rep['status']} ref={rep.get('ref','-')} "
              f"sw={c.get('peaks_sw',0)} v20={c.get('verified_tracks_20',0)} scored={c.get('scored',0)}", flush=True)
        if opts.decoy and rep["status"] == "ok":
            drep = analyze_date_v2_ind(opts.folder, spec, decoy=True)
            dc = drep["counts"]
            print(f"  v2-check-decoy {drep['date']}: v20={dc.get('verified_tracks_20',0)} scored={dc.get('scored',0)}", flush=True)
    print(json.dumps(score_v2_ind(rows), indent=2))


if __name__ == "__main__":
    main()
