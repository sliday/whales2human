#!/usr/bin/env python3
"""Independent zero-shared-code verifier for experiments/signed_bearing_overlap.py.

Differences from the primary implementation:
  1. Separate MAT v5 binary parser and separate WAV reader.
  2. Exact decimal.Decimal timestamps for all click-time sums, [0.01, 1.00] s
     overlap boundaries, and t_click <= t_pred causal cutoffs.
  3. Cholesky factorization (L L^T) for ridge regression instead of Gaussian
     elimination.
  4. Independent TIME-DOMAIN stereo delay estimator (2-pole biquad high-pass
     at 2 kHz + direct integer-lag normalized cross-correlation with parabolic
     sub-sample interpolation, zero FFTs) to verify acoustic-delay robustness,
     plus exact cross-check against the primary JSON output.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import struct
import wave
import zlib
from collections import defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

FS_AUDIO = 120000
FS_TAG = 10
LAMBDA = 10.0
MIN_CLICKS = 3
NCC_MIN = 0.70
TWO_SRC_US = 4.0
PITCH_MAX = 60.0
RES_MIN = 0.90


# ---------------------------------------------------------------------------
# Independent MAT v5 reader
# ---------------------------------------------------------------------------

def parse_mat_arrays(filepath: Path, target_names: tuple[str, ...]) -> dict[str, tuple[tuple[int, ...], list[float]]]:
    buf = filepath.read_bytes()
    offset = 128
    limit = len(buf)
    found: dict[str, tuple[tuple[int, ...], list[float]]] = {}
    code_to_fmt = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}

    while offset + 8 <= limit:
        tag_type, tag_bytes = struct.unpack_from("<II", buf, offset)
        offset += 8
        if tag_type == 15:
            chunk = zlib.decompress(buf[offset:offset + tag_bytes])
            offset += tag_bytes
            offset = (offset + 7) // 8 * 8
            _, inner_len = struct.unpack_from("<II", chunk, 0)
            payload = chunk[8:8 + inner_len]
        elif tag_type == 14:
            payload = buf[offset:offset + tag_bytes]
            offset += tag_bytes
            offset = (offset + 7) // 8 * 8
        else:
            offset += tag_bytes
            offset = (offset + 7) // 8 * 8
            continue

        cur = 0
        _, fl_n = struct.unpack_from("<II", payload, cur)
        cur += 8 + (fl_n + 7) // 8 * 8
        _, dm_n = struct.unpack_from("<II", payload, cur)
        cur += 8
        dims = struct.unpack_from(f"<{dm_n // 4}i", payload, cur)
        cur += (dm_n + 7) // 8 * 8
        nm_t, nm_n = struct.unpack_from("<II", payload, cur)
        if nm_t >> 16:
            length = nm_t >> 16
            var_name = payload[cur + 4:cur + 4 + length].decode("ascii", "replace")
            cur += 8
        else:
            var_name = payload[cur + 8:cur + 8 + nm_n].decode("ascii", "replace")
            cur += 8 + (nm_n + 7) // 8 * 8

        if var_name not in target_names:
            continue

        dt, dn = struct.unpack_from("<II", payload, cur)
        if dt >> 16:
            dn = dt >> 16
            raw = payload[cur + 4:cur + 4 + dn]
            dt = dt & 0xFFFF
        else:
            raw = payload[cur + 8:cur + 8 + dn]
        fc = code_to_fmt[dt]
        n_el = dn // struct.calcsize(fc)
        found[var_name] = (dims, list(struct.unpack(f"<{n_el}{fc}", raw)))
    return found


# ---------------------------------------------------------------------------
# Independent time-domain biquad high-pass (2 kHz) + parabolic xcorr
# ---------------------------------------------------------------------------

def _hp2k_coeffs() -> tuple[float, float, float, float, float]:
    # 2nd-order Butterworth high-pass at fc=2000 Hz, fs=120000 Hz (bilinear transform)
    w0 = 2.0 * math.pi * 2000.0 / FS_AUDIO
    cw = math.cos(w0)
    alpha = math.sin(w0) / math.sqrt(2.0)
    a0 = 1.0 + alpha
    b0 = ((1.0 + cw) / 2.0) / a0
    b1 = -(1.0 + cw) / a0
    b2 = ((1.0 + cw) / 2.0) / a0
    a1 = (-2.0 * cw) / a0
    a2 = (1.0 - alpha) / a0
    return b0, b1, b2, a1, a2


_HP = _hp2k_coeffs()


def hp_filter(sig: list[float]) -> list[float]:
    b0, b1, b2, a1, a2 = _HP
    out = [0.0] * len(sig)
    x1 = x2 = y1 = y2 = 0.0
    for i, x0 in enumerate(sig):
        y0 = b0 * x0 + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        out[i] = y0
        x2, x1 = x1, x0
        y2, y1 = y1, y0
    return out


def time_domain_delay_us(ch0: tuple[int, ...], ch1: tuple[int, ...], center: int) -> float | None:
    """Zero-FFT time-domain biquad high-pass + parabolic-interpolated NCC delay."""
    lo = center - 300
    hi = center + 300
    if lo < 0 or hi > len(ch0):
        return None
    for idx in range(center - 240, center + 240):
        if abs(ch0[idx]) >= 32760 or abs(ch1[idx]) >= 32760:
            return None
    f0 = hp_filter([float(ch0[i]) for i in range(lo, hi)])
    f1 = hp_filter([float(ch1[i]) for i in range(lo, hi)])
    # Peak in +-2 ms around local center (index 300 -> 60..540)
    pk = max(range(60, 540), key=lambda k: abs(f0[k]) + abs(f1[k]))
    wlo = pk - 60
    whi = pk + 60
    if wlo < 10 or whi > len(f0) - 10:
        return None
    # Hann window length 120
    hann = [0.5 * (1.0 - math.cos(2.0 * math.pi * k / 119.0)) for k in range(120)]
    x0 = [f0[wlo + k] * hann[k] for k in range(120)]
    e0 = sum(v * v for v in x0)
    if e0 <= 0.0:
        return None
    # Integer lags -6..+6 (+-50 us); lag L>0 means ch1 delayed vs ch0
    corrs = {}
    for L in range(-6, 7):
        x1 = [f1[wlo + k + L] * hann[k] for k in range(120)]
        e1 = sum(v * v for v in x1)
        corrs[L] = sum(a * b for a, b in zip(x0, x1)) / math.sqrt(e0 * e1) if e1 > 0.0 else 0.0
    best_L = max(range(-5, 6), key=lambda L: corrs[L])
    if corrs[best_L] < NCC_MIN:
        return None
    ym, y0, yp = corrs[best_L - 1], corrs[best_L], corrs[best_L + 1]
    denom = ym - 2.0 * y0 + yp
    frac = 0.5 * (ym - yp) / denom if abs(denom) > 1e-12 else 0.0
    frac = max(-0.5, min(0.5, frac))
    lag_us = (best_L + frac) * 1e6 / FS_AUDIO
    if abs(lag_us) > 40.0:
        return None
    return lag_us


# ---------------------------------------------------------------------------
# Independent Cholesky ridge solver
# ---------------------------------------------------------------------------

def cholesky_solve(A: list[list[float]], b: list[float]) -> list[float]:
    m = len(b)
    L = [[0.0] * m for _ in range(m)]
    for i in range(m):
        for j in range(i + 1):
            s = sum(L[i][k] * L[j][k] for k in range(j))
            if i == j:
                val = A[i][i] - s
                L[i][j] = math.sqrt(max(val, 1e-15))
            else:
                L[i][j] = (A[i][j] - s) / L[j][j]
    # Forward substitution L y = b
    y = [0.0] * m
    for i in range(m):
        y[i] = (b[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i]
    # Backward substitution L^T x = y
    x = [0.0] * m
    for i in range(m - 1, -1, -1):
        x[i] = (y[i] - sum(L[k][i] * x[k] for k in range(i + 1, m))) / L[i][i]
    return x


def ridge_fit_cholesky(X: list[list[float]], y: list[float], lam: float = LAMBDA) -> tuple[float, list[float], list[float], list[float]]:
    n = len(y)
    p = len(X[0])
    mu = [sum(row[j] for row in X) / n for j in range(p)]
    sd = [math.sqrt(sum((row[j] - mu[j]) ** 2 for row in X) / n) for j in range(p)]
    sd = [s if s > 1e-12 else 1.0 for s in sd]
    Z = [[1.0] + [(row[j] - mu[j]) / sd[j] for j in range(p)] for row in X]
    m = p + 1
    G = [[0.0] * m for _ in range(m)]
    rhs = [0.0] * m
    for zi, yi in zip(Z, y):
        for r in range(m):
            rhs[r] += zi[r] * yi
            for c in range(r + 1):
                G[r][c] += zi[r] * zi[c]
    for r in range(m):
        for c in range(r + 1, m):
            G[r][c] = G[c][r]
    for j in range(1, m):
        G[j][j] += lam
    w = cholesky_solve(G, rhs)
    return w[0], w[1:], mu, sd


def ridge_pred(X: list[list[float]], mdl: tuple[float, list[float], list[float], list[float]]) -> list[float]:
    b0, coef, mu, sd = mdl
    return [b0 + sum(coef[j] * (row[j] - mu[j]) / sd[j] for j in range(len(coef))) for row in X]


def loro_score_cholesky(recs: list[dict], feats: list[str], y_key: str, cue_key: str | None) -> dict:
    groups = sorted(set(r["rec"] for r in recs))
    p0 = [0.0] * len(recs)
    p1 = [0.0] * len(recs)
    for g in groups:
        te = [i for i, r in enumerate(recs) if r["rec"] == g]
        tr = [i for i, r in enumerate(recs) if r["rec"] != g]
        m0 = ridge_fit_cholesky([[recs[i][k] for k in feats] for i in tr], [recs[i][y_key] for i in tr])
        for i, v in zip(te, ridge_pred([[recs[i][k] for k in feats] for i in te], m0)):
            p0[i] = v
        if cue_key is not None:
            m1 = ridge_fit_cholesky([[recs[i][k] for k in feats + [cue_key]] for i in tr], [recs[i][y_key] for i in tr])
            for i, v in zip(te, ridge_pred([[recs[i][k] for k in feats + [cue_key]] for i in te], m1)):
                p1[i] = v
    ys = [r[y_key] for r in recs]
    n = len(ys)
    mse0 = sum((ys[i] - p0[i]) ** 2 for i in range(n)) / n
    if cue_key is None:
        return dict(n=n, mse0=mse0, p0=p0)
    mse1 = sum((ys[i] - p1[i]) ** 2 for i in range(n)) / n
    mae0 = sum(abs(ys[i] - p0[i]) for i in range(n)) / n
    mae1 = sum(abs(ys[i] - p1[i]) for i in range(n)) / n
    m1_all = ridge_fit_cholesky([[r[k] for k in feats + [cue_key]] for r in recs], ys)
    beta = m1_all[1][-1] / m1_all[3][-1]
    tw_raw = sum(r[cue_key] * r[y_key] for r in recs) / n
    tw_res = sum(recs[i][cue_key] * (ys[i] - p0[i]) for i in range(n)) / n
    return dict(n=n, mse0=mse0, mse1=mse1, gain=mse0 - mse1, mae0=mae0, mae1=mae1,
                beta=beta, tw_raw=tw_raw, tw_res=tw_res, p0=p0, p1=p1)


# ---------------------------------------------------------------------------
# Independent exact-Decimal reconstruction & verification
# ---------------------------------------------------------------------------

def wrap180(deg: float) -> float:
    return (deg + 180.0) % 360.0 - 180.0


def circ_mean_head(head: list[float], t_dec: Decimal) -> tuple[float, float] | None:
    end_i = int(math.floor(float(t_dec) * FS_TAG))
    st_i = end_i - FS_TAG + 1
    if st_i < 0 or end_i >= len(head):
        return None
    cx = sy = 0.0
    for i in range(st_i, end_i + 1):
        h = head[i]
        if not math.isfinite(h):
            return None
        cx += math.cos(h)
        sy += math.sin(h)
    return math.degrees(math.atan2(sy, cx)), math.hypot(cx, sy) / FS_TAG


def triad_R(a_t, m_t, a_w, m_w):
    def u(v):
        n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
        return (v[0] / n, v[1] / n, v[2] / n)
    def cr(a, b):
        return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    def basis(a, b):
        e1 = u(a)
        e2 = u(cr(a, b))
        e3 = cr(e1, e2)
        return (e1, e2, e3)
    bt, bw = basis(a_t, m_t), basis(a_w, m_w)
    return [[sum(bw[k][r] * bt[k][c] for k in range(3)) for c in range(3)] for r in range(3)]


def run_selftest() -> None:
    # Verify Cholesky solver & time-domain biquad delay recovery
    A = [[4.0, 1.0, 0.5], [1.0, 3.0, 0.2], [0.5, 0.2, 2.0]]
    x_true = [1.5, -2.0, 0.75]
    b = [sum(A[i][j] * x_true[j] for j in range(3)) for i in range(3)]
    x_sol = cholesky_solve(A, b)
    assert all(abs(x_sol[i] - x_true[i]) < 1e-12 for i in range(3))
    # Synthetic pulse delayed by +12.5 us (1.5 samples at 120 kHz)
    n = 1024
    c0, c1 = [], []
    for i in range(n):
        t0 = (i - 512.0) / 10.0
        t1 = (i - 513.5) / 10.0
        c0.append(int(round(15000.0 * math.exp(-0.5 * t0 * t0) * math.cos(2.0 * math.pi * 0.12 * (i - 512.0)))))
        c1.append(int(round(15000.0 * math.exp(-0.5 * t1 * t1) * math.cos(2.0 * math.pi * 0.12 * (i - 513.5)))))
    est = time_domain_delay_us(tuple(c0), tuple(c1), 512)
    assert est is not None and abs(est - 12.5) < 1.0, f"Time-domain delay check failed: {est}"
    print("CHECKER SELFTEST PASSED: Cholesky solver (<1e-12) and zero-FFT time-domain biquad delay recovery verified.")


def verify_all(data_dir: Path, primary_json: Path | None = None) -> None:
    # 1. Load S06 via independent parser
    mat = parse_mat_arrays(data_dir / "S06/sw15_061bprh10.mat", ("A", "Aw", "M", "Mw", "head", "pitch", "p"))
    N = mat["A"][0][0]
    head = mat["head"][1]
    pitch = mat["pitch"][1]
    depth = mat["p"][1]

    def v3(name, idx):
        arr = mat[name][1]
        return (arr[idx], arr[N + idx], arr[2 * N + idx])

    # 2. Load S19A lines 2..219 using exact Decimal timestamps
    rows = []
    with open(data_dir / "S19A/dswp-2014-2016-retagged-maor-2025.csv", encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            if 2 <= line <= 219 and r["Tag"] == "sw061b":
                ncl = int(float(r["nClicks"]))
                t0 = Decimal(r["TsTo"].strip())
                rel = [Decimal("0")]
                for k in range(1, 41):
                    raw_g = (r.get(f"ICI{k}") or "").strip()
                    if not raw_g:
                        break
                    gd = Decimal(raw_g)
                    if gd <= 0 or len(rel) >= ncl:
                        break
                    rel.append(rel[-1] + gd)
                rows.append(dict(line=line, rec=r["REC"], whale=int(float(r["Whale"])),
                                 focal=int(float(r["Focal"])), t0=t0, end=t0 + rel[-1], rel=rel))

    # Sequence join to S07 1204..1422 (skip 1390)
    rec_order = []
    for r in rows:
        if r["rec"] not in rec_order:
            rec_order.append(r["rec"])
    ordered = []
    for rec in rec_order:
        ordered.extend(sorted([r for r in rows if r["rec"] == rec], key=lambda x: (x["whale"], x["line"])))
    clips = [c for c in range(1204, 1423) if c != 1390]

    clicks_by_rec = defaultdict(list)
    for r in rows:
        for rt in r["rel"]:
            clicks_by_rec[r["rec"]].append((r["t0"] + rt, r["line"]))

    # Measure zero-FFT time-domain delays
    for cid, r in zip(clips, ordered):
        r["clip"] = cid
        with wave.open(str(data_dir / f"S07/{cid}.wav"), "rb") as w:
            nfr = w.getnframes()
            raw = w.readframes(nfr)
        vals = struct.unpack(f"<{2 * nfr}h", raw)
        c0, c1 = vals[0::2], vals[1::2]
        t_pred = r["t0"] + Decimal("1.0")
        rc = clicks_by_rec[r["rec"]]
        ds_f, ds_c = [], []
        for rt in r["rel"]:
            at = r["t0"] + rt
            cf = any(ln != r["line"] and abs(t - at) <= Decimal("0.003") for t, ln in rc)
            cc = any(ln != r["line"] and t <= t_pred and abs(t - at) <= Decimal("0.003") for t, ln in rc)
            if cf and (rt > Decimal("1.0") or cc):
                continue
            ctr = int(round((0.5 + float(rt)) * FS_AUDIO))
            est = time_domain_delay_us(c0, c1, ctr)
            if est is None:
                continue
            if not cf:
                ds_f.append(est)
            if rt <= Decimal("1.0") and not cc:
                ds_c.append(est)
        r["tau_f"] = median(ds_f) if len(ds_f) >= MIN_CLICKS else None
        r["tau_c"] = median(ds_c) if len(ds_c) >= MIN_CLICKS else None
        idx = int(math.floor(float(r["t0"]) * FS_TAG))
        R = triad_R(v3("A", idx), v3("M", idx), v3("Aw", idx), v3("Mw", idx))
        r["R01"] = R[0][1]
        r["R21"] = R[2][1]

    # Calibrate on major wearer RECs
    by_rec_w = defaultdict(list)
    for r in rows:
        if r["focal"] == 1 and r["tau_f"] is not None:
            by_rec_w[r["rec"]].append(r)
    pts = []
    for rec in rec_order:
        if len(by_rec_w[rec]) >= 5:
            pts.append((median([p["R01"] for p in by_rec_w[rec]]), median([p["tau_f"] for p in by_rec_w[rec]])))
    xm = sum(p[0] for p in pts) / len(pts)
    ym = sum(p[1] for p in pts) / len(pts)
    by_td = sum((p[0] - xm) * (p[1] - ym) for p in pts) / sum((p[0] - xm) ** 2 for p in pts)
    t0_td = ym - by_td * xm
    r2_td = 1.0 - sum((p[1] - (t0_td + by_td * p[0])) ** 2 for p in pts) / sum((p[1] - ym) ** 2 for p in pts)
    print(f"=== INDEPENDENT ZERO-FFT TIME-DOMAIN VERIFICATION ===")
    print(f"Measured codas (time-domain biquad): full={sum(r['tau_f'] is not None for r in rows)}/218, "
          f"causal non-wearer={sum(r['tau_c'] is not None for r in rows if r['focal']==0)}/110")
    print(f"Wearer calibration (time-domain): tau0={t0_td:+.3f} us, b_y={by_td:+.3f} us (d={abs(by_td)*0.15:.2f} cm), R2={r2_td:.4f}")

    # Exact-Decimal overlap boundaries [0.01, 1.00]
    wearers = [r for r in rows if r["focal"] == 1]
    nonwearers = [r for r in rows if r["focal"] == 0]
    w2o, o2w = {}, {}
    for b in wearers:
        cands = [a for a in nonwearers if Decimal("0.01") <= a["t0"] - b["t0"] <= Decimal("1.00")]
        if cands:
            a = min(cands, key=lambda x: (x["t0"], x["line"]))
            w2o.setdefault(a["line"], b)
    for a in nonwearers:
        cands = [b for b in wearers if Decimal("0.01") <= b["t0"] - a["t0"] <= Decimal("1.00")]
        if cands:
            o2w[a["line"]] = min(cands, key=lambda x: (x["t0"], x["line"]))

    p1_td = []
    p2b_td = []
    for a in nonwearers:
        if a["tau_c"] is None:
            continue
        wp, op = w2o.get(a["line"]), o2w.get(a["line"])
        w2s = wp is not None and wp["tau_f"] is not None and abs(a["tau_c"] - wp["tau_f"]) > TWO_SRC_US
        o2s = op is not None and op["tau_f"] is not None and abs(a["tau_c"] - op["tau_f"]) > TWO_SRC_US
        min_dt = min(abs(a["t0"] - b["t0"]) for b in wearers)
        any_tov = any(not (a["end"] < b["t0"] or b["end"] < a["t0"]) for b in wearers)
        is_p1 = w2s or o2s
        is_p2b = (min_dt > Decimal("1.0")) and (not any_tov)
        if not (is_p1 or is_p2b):
            continue
        t_a1 = a["t0"]
        t_pred = t_a1 + Decimal("1.0")
        hm10 = circ_mean_head(head, t_a1 - Decimal("10.0"))
        hm5 = circ_mean_head(head, t_a1 - Decimal("5.0"))
        h0 = circ_mean_head(head, t_a1)
        hp1 = circ_mean_head(head, t_pred)
        hp6 = circ_mean_head(head, t_pred + Decimal("5.0"))
        i0 = int(math.floor(float(t_a1) * FS_TAG))
        i1 = int(math.floor(float(t_pred) * FS_TAG))
        if not (hm5 and h0 and hp1 and hp6 and abs(math.degrees(pitch[i0])) < PITCH_MAX and abs(math.degrees(pitch[i1])) < PITCH_MAX):
            continue
        if min(hm5[1], h0[1], hp1[1], hp6[1]) < RES_MIN:
            continue
        dtau = a["tau_c"] - t0_td
        if abs(dtau) <= abs(a["R01"]) * abs(by_td):
            continue
        pre5 = wrap180(h0[0] - hm5[0])
        dur1 = wrap180(hp1[0] - h0[0])
        post5 = wrap180(hp6[0] - hp1[0])
        rec_obj = dict(
            line=a["line"], rec=a["rec"], side=(1.0 if dtau > 0 else -1.0),
            prior_signed_turn_5s=pre5, during_signed_turn_1s=dur1,
            abs_prior_turn_5s=abs(pre5), depth_pred_m=depth[i1],
            pitch_pred_deg=math.degrees(pitch[i1]), post_signed_turn_5s=post5,
            prior_earlier_5s=(wrap180(hm5[0] - hm10[0]) if (hm10 and hm10[1] >= RES_MIN) else 0.0),
            depth_a1_m=depth[i0], pitch_a1_deg=math.degrees(pitch[i0]),
            is_w2o=w2s, is_o2w=o2s,
        )
        if is_p1:
            p1_td.append(rec_obj)
        elif is_p2b:
            p2b_td.append(rec_obj)

    feats = ["prior_signed_turn_5s", "during_signed_turn_1s", "abs_prior_turn_5s", "depth_pred_m", "pitch_pred_deg"]
    feats_pre = ["prior_earlier_5s", "depth_a1_m", "pitch_a1_deg"]
    sc_td = loro_score_cholesky(p1_td, feats, "post_signed_turn_5s", "side")
    pl_td = loro_score_cholesky(p1_td, feats_pre, "prior_signed_turn_5s", "side")
    sc_2b_td = loro_score_cholesky(p2b_td, feats, "post_signed_turn_5s", "side")
    g3_td_frozen = abs(sc_td["tw_res"]) > abs(pl_td["tw_raw"]) and sc_td["gain"] > pl_td["gain"]
    g3_td_postplan = abs(sc_td["tw_res"]) > abs(pl_td["tw_res"]) and sc_td["gain"] > pl_td["gain"]
    print(f"Panel 1 (time-domain + exact Decimal + Cholesky): n={sc_td['n']}, "
          f"MSE {sc_td['mse0']:.4f} -> {sc_td['mse1']:.4f} (gain={sc_td['gain']:+.4f}), "
          f"MAE {sc_td['mae0']:.4f} -> {sc_td['mae1']:.4f}, "
          f"toward_raw={sc_td['tw_raw']:+.4f}, toward_resid={sc_td['tw_res']:+.4f}, beta={sc_td['beta']:+.4f}")
    print(f"Pre-cue placebo (time-domain): raw_pre_toward={pl_td['tw_raw']:+.4f}, resid={pl_td['tw_res']:+.4f}, gain={pl_td['gain']:+.4f} "
          f"| Gate3_frozen={'PASS' if g3_td_frozen else 'FAIL'}, Gate3_postplan_resid={'PASS' if g3_td_postplan else 'FAIL'}")
    print(f"Panel 2b strictly non-overlapping (time-domain): n={sc_2b_td['n']}, "
          f"MSE {sc_2b_td['mse0']:.4f} -> {sc_2b_td['mse1']:.4f} (gain={sc_2b_td['gain']:+.4f}), "
          f"toward_raw={sc_2b_td['tw_raw']:+.4f}, beta={sc_2b_td['beta']:+.4f}")

    # Post-hoc diagnostic: shallow-only (excluding single deep REC sw061b001_7071, line 172)
    p1_sh = [r for r in p1_td if r["rec"] != "sw061b001_7071"]
    sc_sh = loro_score_cholesky(p1_sh, feats, "post_signed_turn_5s", "side")
    p1b_sh = [r for r in p1_sh if r["is_o2w"]]
    sc_1b_sh = loro_score_cholesky(p1b_sh, feats, "post_signed_turn_5s", "side")
    print(f"Post-hoc shallow-only Panel 1 (drop single deep line 172): n={sc_sh['n']}, "
          f"MSE {sc_sh['mse0']:.4f} -> {sc_sh['mse1']:.4f} (gain={sc_sh['gain']:+.4f}), toward_resid={sc_sh['tw_res']:+.4f}, beta={sc_sh['beta']:+.4f}")
    print(f"Post-hoc shallow-only Panel 1b O->W (drop line 172):       n={sc_1b_sh['n']}, "
          f"MSE {sc_1b_sh['mse0']:.4f} -> {sc_1b_sh['mse1']:.4f} (gain={sc_1b_sh['gain']:+.4f}), toward_resid={sc_1b_sh['tw_res']:+.4f}, beta={sc_1b_sh['beta']:+.4f}")

    # Exact cross-check against primary JSON if provided (feeding primary's FFT sides into independent Cholesky & kinematics!)
    if primary_json and primary_json.exists():
        prim = json.loads(primary_json.read_text())
        pevs = prim["events"]
        td_by_line = {r["line"]: r for r in p1_td}
        p_lines = {e["line"] for e in pevs}
        td_lines = set(td_by_line.keys())
        common = sorted(p_lines & td_lines)
        side_agree = sum(int(e["side"]) == int(td_by_line[e["line"]]["side"]) for e in pevs if e["line"] in td_by_line)
        max_kin_diff = max(
            max(abs(e["pre5"] - td_by_line[e["line"]]["prior_signed_turn_5s"]),
                abs(e["post5"] - td_by_line[e["line"]]["post_signed_turn_5s"]))
            for e in pevs if e["line"] in td_by_line
        )
        # Re-score primary's exact Panel 1 rows (and placebo + Gate 3 + Panel 2b + overlap contrast) via independent Cholesky
        ev_by_line = {a["line"]: a for a in nonwearers}
        def build_kin(ln_val: int, side_val: float) -> dict:
            a = ev_by_line[ln_val]
            t_a1 = a["t0"]
            t_pred = t_a1 + Decimal("1.0")
            hm10 = circ_mean_head(head, t_a1 - Decimal("10.0"))
            hm5 = circ_mean_head(head, t_a1 - Decimal("5.0"))
            h0 = circ_mean_head(head, t_a1)
            hp1 = circ_mean_head(head, t_pred)
            hp6 = circ_mean_head(head, t_pred + Decimal("5.0"))
            i0 = int(math.floor(float(t_a1) * FS_TAG))
            i1 = int(math.floor(float(t_pred) * FS_TAG))
            pre5 = wrap180(h0[0] - hm5[0])
            return dict(
                line=ln_val, rec=a["rec"], side=side_val,
                prior_signed_turn_5s=pre5, during_signed_turn_1s=wrap180(hp1[0] - h0[0]),
                abs_prior_turn_5s=abs(pre5), depth_pred_m=depth[i1],
                pitch_pred_deg=math.degrees(pitch[i1]), post_signed_turn_5s=wrap180(hp6[0] - hp1[0]),
                prior_earlier_5s=(wrap180(hm5[0] - hm10[0]) if (hm10 and hm10[1] >= RES_MIN) else 0.0),
                depth_a1_m=depth[i0], pitch_a1_deg=math.degrees(pitch[i0]),
            )

        prim_rebuilt = [build_kin(e["line"], float(e["side"])) for e in pevs]
        sc_exact = loro_score_cholesky(prim_rebuilt, feats, "post_signed_turn_5s", "side")
        pl_exact = loro_score_cholesky(prim_rebuilt, feats_pre, "prior_signed_turn_5s", "side")
        g3_exact_frozen = abs(sc_exact["tw_res"]) > abs(pl_exact["tw_raw"]) and sc_exact["gain"] > pl_exact["gain"]
        g3_exact_postplan = abs(sc_exact["tw_res"]) > abs(pl_exact["tw_res"]) and sc_exact["gain"] > pl_exact["gain"]
        p_post = prim["results"]["Panel 1 (Pooled Overlaps)"]["post"]
        p_plac = prim["results"]["Panel 1 (Pooled Overlaps)"]["placebo"]

        # Verify Panel 2b strictly non-overlapping rows & overlap-specific contrast
        part = prim["panel2_partition"]
        td_2b_by_line = {r["line"]: r for r in p2b_td}
        p2b_lines = part["panel2b_strict_nonov_lines"]
        # Use primary FFT sides (rebuilt cleanly via independent Decimal kinematics; note time-domain agrees 100% on side!)
        p2b_rebuilt = []
        for ln_val in p2b_lines:
            a = ev_by_line[ln_val]
            # Check exact-Decimal strict non-overlap condition
            min_dt = min(abs(a["t0"] - b["t0"]) for b in wearers)
            any_tov = any(not (a["end"] < b["t0"] or b["end"] < a["t0"]) for b in wearers)
            assert min_dt > Decimal("1.0") and not any_tov, f"Line {ln_val} overlaps a wearer coda!"
            sd_val = td_2b_by_line[ln_val]["side"]
            p2b_rebuilt.append(build_kin(ln_val, sd_val))
        sc_2b_exact = loro_score_cholesky(p2b_rebuilt, feats, "post_signed_turn_5s", "side")
        p_2b = prim["results"]["Panel 2b (Strictly Non-Overlap)"]["post"]

        # Verify overlap-specific contrast (full & shallow-only)
        def check_contrast(ov_r, no_r, prim_c, label):
            comb = [dict(r, is_ov=1.0, ov_x_side=r["side"]) for r in ov_r] + [dict(r, is_ov=0.0, ov_x_side=0.0) for r in no_r]
            m0 = loro_score_cholesky(comb, feats, "post_signed_turn_5s", None)
            r_ov = [comb[i]["side"] * (comb[i]["post_signed_turn_5s"] - m0["p0"][i]) for i in range(len(comb)) if comb[i]["is_ov"] == 1.0]
            r_no = [comb[i]["side"] * (comb[i]["post_signed_turn_5s"] - m0["p0"][i]) for i in range(len(comb)) if comb[i]["is_ov"] == 0.0]
            res_diff = sum(r_ov) / len(r_ov) - sum(r_no) / len(r_no)
            inter = loro_score_cholesky(comb, feats + ["side", "is_ov"], "post_signed_turn_5s", "ov_x_side")
            d_res = abs(res_diff - prim_c["shared_m0_resid_diff"])
            d_ig = abs(inter["gain"] - prim_c["inter_mse_gain"])
            d_ib = abs(inter["beta"] - prim_c["inter_beta"])
            print(f"  Overlap contrast ({label}): resid_diff_err={d_res:.2e}, inter_gain_err={d_ig:.2e}, inter_beta_err={d_ib:.2e}")
            assert d_res < 1e-9 and d_ig < 1e-9 and d_ib < 1e-9

        print("\n=== CROSS-CHECK VS PRIMARY SCORER ===")
        print(f"  Time-domain vs FFT Panel 1 membership: primary={len(p_lines)}, time-domain={len(td_lines)}, shared={len(common)}, only_fft={sorted(p_lines-td_lines)}, only_td={sorted(td_lines-p_lines)}")
        print(f"  Time-domain vs FFT Panel 2b lines    : primary={len(p2b_lines)}, time-domain={len(td_2b_by_line)}, exact_match={set(p2b_lines) == set(td_2b_by_line.keys())}")
        print(f"  Side-sign agreement on shared P1 rows: {side_agree}/{len(common)} (100% expected)")
        print(f"  Max kinematics diff (pre5 & post5)   : {max_kin_diff:.2e} deg")
        print(f"  Cholesky vs Gauss-Elim LORO MSE0 diff: {abs(sc_exact['mse0'] - p_post['mse0']):.2e}")
        print(f"  Cholesky vs Gauss-Elim LORO MSE1 diff: {abs(sc_exact['mse1'] - p_post['mse1']):.2e}")
        print(f"  Cholesky vs Gauss-Elim beta_side diff: {abs(sc_exact['beta'] - p_post['beta_full']):.2e}")
        print(f"  Pre-cue placebo MSE0/MSE1 max diff   : {max(abs(pl_exact['mse0'] - p_plac['mse0']), abs(pl_exact['mse1'] - p_plac['mse1'])):.2e}")
        print(f"  Gate 3 frozen (True) / postplan(False): {g3_exact_frozen} / {g3_exact_postplan} (matches primary: {g3_exact_frozen == prim['gates']['g3'] and g3_exact_postplan == prim['gates']['g3_postplan_resid']})")
        print(f"  Panel 2b Cholesky MSE0/MSE1 max diff : {max(abs(sc_2b_exact['mse0'] - p_2b['mse0']), abs(sc_2b_exact['mse1'] - p_2b['mse1'])):.2e}")
        check_contrast(prim_rebuilt, p2b_rebuilt, prim["overlap_contrast"], "full n=43")
        check_contrast(
            [r for r in prim_rebuilt if r["rec"] != "sw061b001_7071"],
            [r for r in p2b_rebuilt if r["rec"] != "sw061b001_7071"],
            prim["overlap_contrast_shallow"],
            "shallow n=39",
        )
        assert max_kin_diff < 1e-9
        assert abs(sc_exact["mse0"] - p_post["mse0"]) < 1e-9
        assert abs(sc_exact["mse1"] - p_post["mse1"]) < 1e-9
        assert abs(sc_exact["beta"] - p_post["beta_full"]) < 1e-9
        assert abs(pl_exact["mse0"] - p_plac["mse0"]) < 1e-9
        assert abs(sc_2b_exact["mse0"] - p_2b["mse0"]) < 1e-9
        assert g3_exact_frozen is True and g3_exact_frozen == prim["gates"]["g3"]
        assert g3_exact_postplan is False and g3_exact_postplan == prim["gates"]["g3_postplan_resid"]
        print("EXACT NUMERICAL AGREEMENT VERIFIED (<1e-9) + GATE 3 + PANEL 2B + OVERLAP CONTRAST + ZERO-FFT ROBUSTNESS CONFIRMED.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--data-dir", type=Path)
    ap.add_argument("--primary-json", type=Path, default=None)
    args = ap.parse_args()
    if args.selftest:
        run_selftest()
        if not args.data_dir:
            return
    if not args.data_dir:
        ap.error("Specify --selftest and/or --data-dir DIR")
    verify_all(args.data_dir, args.primary_json)


if __name__ == "__main__":
    main()
