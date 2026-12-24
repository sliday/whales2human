#!/usr/bin/env python3
"""Option B: Directed (signed-bearing) turn response to overlapping calls.

Pure Python standard-library implementation of the frozen plan in
experiments/signed-bearing-overlap-plan.md.

Capabilities:
  --selftest        Run unit, synthetic-recovery, causality-truncation, and
                    channel-flip tests without needing external data.
  --data-dir DIR    Run the full sw061b stereo-calibration + signed-bearing
                    overlap pilot (S19A + S06 sw15_061bprh10.mat + S07 120 kHz
                    stereo WAVs 1204..1422), controls, sensitivities, and
                    empirical power/MDE analysis.
  --audit-archives  Additionally verify and summarize downloaded candidate
                    archives under DIR (S05, S987A, S185B, S09) plus local S08.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import struct
import sys
import wave
import zlib
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

FS_AUDIO = 120000
FS_TAG = 10.0
SEED = 20261222
RIDGE_LAMBDA = 10.0
MIN_CLICKS = 3
NCC_MIN = 0.7
MAX_LAG_US = 40.0
TWO_SRC_US = 4.0
COLLISION_S = 0.003
PITCH_LIMIT_DEG = 60.0
RESULTANT_MIN = 0.90

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06_061B_SHA = "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"
STEREO_LINES = range(2, 220)
CLIPS = [c for c in range(1204, 1423) if c != 1390]

# Precomputed FFT constants for 2-45 kHz bandpass & x16 upsampled xcorr
NFFT = 512
BP_MASK = [
    1.0 if (2000.0 <= (k if k <= NFFT // 2 else NFFT - k) * FS_AUDIO / NFFT <= 45000.0) else 0.0
    for k in range(NFFT)
]
HANN128 = [0.5 * (1.0 - math.cos(2.0 * math.pi * k / 127.0)) for k in range(128)]
UP = 16
NUP = 256 * UP


# ---------------------------------------------------------------------------
# Pure-stdlib FFT & signal processing
# ---------------------------------------------------------------------------

def fft_radix2(seq: list[complex]) -> list[complex]:
    n = len(seq)
    if n <= 1:
        return list(seq)
    a = list(seq)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    length = 2
    while length <= n:
        ang = -2.0 * math.pi / length
        wlen = complex(math.cos(ang), math.sin(ang))
        half = length >> 1
        for i in range(0, n, length):
            w = 1.0 + 0.0j
            for k in range(half):
                u = a[i + k]
                v = a[i + k + half] * w
                a[i + k] = u + v
                a[i + k + half] = u - v
                w *= wlen
        length <<= 1
    return a


def ifft_radix2(spec: list[complex]) -> list[complex]:
    n = len(spec)
    return [c.conjugate() / n for c in fft_radix2([c.conjugate() for c in spec])]


def estimate_click_delay_us(c0: list[int] | tuple[int, ...],
                            c1: list[int] | tuple[int, ...],
                            center: int) -> tuple[float, float] | None:
    """Estimate inter-channel delay (t_ch2 - t_ch1) in us around center sample."""
    nfr = len(c0)
    lo = center - 256
    if lo < 0 or lo + NFFT > nfr:
        return None
    if center - 240 < 0 or center + 240 > nfr:
        return None
    # Clipping screen in +-2 ms
    for i in range(center - 240, center + 240):
        if abs(c0[i]) >= 32760 or abs(c1[i]) >= 32760:
            return None
    f0 = fft_radix2([complex(c0[lo + k], 0.0) for k in range(NFFT)])
    f1 = fft_radix2([complex(c1[lo + k], 0.0) for k in range(NFFT)])
    b0 = [z.real for z in ifft_radix2([f0[k] * BP_MASK[k] for k in range(NFFT)])]
    b1 = [z.real for z in ifft_radix2([f1[k] * BP_MASK[k] for k in range(NFFT)])]
    pk = max(range(64, 448), key=lambda k: abs(b0[k]) + abs(b1[k]))
    wlo = pk - 64
    if wlo < 0 or wlo + 128 > NFFT:
        return None
    x0 = [b0[wlo + k] * HANN128[k] for k in range(128)]
    x1 = [b1[wlo + k] * HANN128[k] for k in range(128)]
    e0 = sum(v * v for v in x0)
    e1 = sum(v * v for v in x1)
    if e0 <= 0.0 or e1 <= 0.0:
        return None
    X0 = fft_radix2([complex(v, 0.0) for v in x0] + [0j] * 128)
    X1 = fft_radix2([complex(v, 0.0) for v in x1] + [0j] * 128)
    S = [X0[k].conjugate() * X1[k] for k in range(256)]
    Z = [0j] * NUP
    for k in range(128):
        Z[k] = S[k]
    Z[128] = 0.5 * S[128]
    Z[NUP - 128] = 0.5 * S[128]
    for k in range(129, 256):
        Z[NUP - 256 + k] = S[k]
    denom = math.sqrt(e0 * e1)
    cc = [c.real * UP / denom for c in ifft_radix2(Z)]
    max_b = int(round(MAX_LAG_US * FS_AUDIO / 1e6 * UP))
    best_lag = 0
    best_val = -2.0
    for b in range(-max_b, max_b + 1):
        val = cc[b % NUP]
        if val > best_val:
            best_val = val
            best_lag = b
    if best_val < NCC_MIN:
        return None
    return best_lag * 1e6 / (FS_AUDIO * UP), best_val


# ---------------------------------------------------------------------------
# Pure-stdlib MAT v5 reader & 3D orientation utilities
# ---------------------------------------------------------------------------

def read_mat_v5(path: Path, want: set[str]) -> dict[str, tuple[tuple[int, ...], tuple[float, ...]]]:
    data = path.read_bytes()
    pos, end = 128, len(data)
    out = {}
    fmt_map = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}
    while pos + 8 <= end:
        dtype, nbytes = struct.unpack_from("<II", data, pos)
        pos += 8
        if dtype == 15:
            raw = zlib.decompress(data[pos:pos + nbytes])
            pos += nbytes
            pos = (pos + 7) & ~7
            _, sub_n = struct.unpack_from("<II", raw, 0)
            body = raw[8:8 + sub_n]
        elif dtype == 14:
            body = data[pos:pos + nbytes]
            pos += nbytes
            pos = (pos + 7) & ~7
        else:
            pos += nbytes
            pos = (pos + 7) & ~7
            continue
        p = 0
        _, fn = struct.unpack_from("<II", body, p)
        p += 8 + ((fn + 7) & ~7)
        _, dn = struct.unpack_from("<II", body, p)
        p += 8
        dims = struct.unpack_from(f"<{dn // 4}i", body, p)
        p += (dn + 7) & ~7
        nt, nn = struct.unpack_from("<II", body, p)
        if nt >> 16:
            nn = nt >> 16
            name = body[p + 4:p + 4 + nn].decode("ascii", "replace")
            p += 8
        else:
            name = body[p + 8:p + 8 + nn].decode("ascii", "replace")
            p += 8 + ((nn + 7) & ~7)
        if name not in want:
            continue
        et, en = struct.unpack_from("<II", body, p)
        if et >> 16:
            en = et >> 16
            raw_vals = body[p + 4:p + 4 + en]
            et = et & 0xFFFF
        else:
            raw_vals = body[p + 8:p + 8 + en]
        fmt = fmt_map[et]
        cnt = en // struct.calcsize(fmt)
        out[name] = (dims, struct.unpack(f"<{cnt}{fmt}", raw_vals))
    return out


def cross3(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[float, float, float]:
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def unit3(a: tuple[float, float, float]) -> tuple[float, float, float]:
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / l, a[1] / l, a[2] / l) if l > 0.0 else (0.0, 0.0, 0.0)


def triad(a: tuple[float, float, float], b: tuple[float, float, float]) -> tuple[tuple[float, float, float], ...]:
    u1 = unit3(a)
    u2 = unit3(cross3(a, b))
    u3 = cross3(u1, u2)
    return (u1, u2, u3)


def rotation_tag_to_whale(a_tag: tuple[float, float, float], m_tag: tuple[float, float, float],
                          a_wh: tuple[float, float, float], m_wh: tuple[float, float, float]) -> list[list[float]]:
    ut = triad(a_tag, m_tag)
    uw = triad(a_wh, m_wh)
    return [[sum(uw[k][r] * ut[k][c] for k in range(3)) for c in range(3)] for r in range(3)]


def wrap_deg(angle: float) -> float:
    x = (angle + 180.0) % 360.0 - 180.0
    return x


def trailing_circular_mean_head(head_rad: tuple[float, ...], t_s: float, fs: float = FS_TAG) -> tuple[float, float] | None:
    """Strictly causal 1.0 s trailing circular mean of heading over (t_s - 1.0, t_s]."""
    end_idx = int(math.floor(t_s * fs))
    n_win = int(round(fs))
    start_idx = end_idx - n_win + 1
    if start_idx < 0 or end_idx >= len(head_rad):
        return None
    sc = 0.0
    ss = 0.0
    for i in range(start_idx, end_idx + 1):
        h = head_rad[i]
        if not math.isfinite(h):
            return None
        sc += math.cos(h)
        ss += math.sin(h)
    r = math.hypot(sc, ss) / n_win
    return math.degrees(math.atan2(ss, sc)), r


# ---------------------------------------------------------------------------
# Pure-stdlib ridge regression (Gaussian elimination) & LORO CV
# ---------------------------------------------------------------------------

def solve_linear_system(A: list[list[float]], b: list[float]) -> list[float]:
    m = len(b)
    M = [row[:] for row in A]
    rhs = b[:]
    for k in range(m):
        piv = max(range(k, m), key=lambda r: abs(M[r][k]))
        M[k], M[piv] = M[piv], M[k]
        rhs[k], rhs[piv] = rhs[piv], rhs[k]
        diag = M[k][k]
        if abs(diag) < 1e-15:
            diag = 1e-15
        for r in range(k + 1, m):
            f = M[r][k] / diag
            for c in range(k, m):
                M[r][c] -= f * M[k][c]
            rhs[r] -= f * rhs[k]
    x = [0.0] * m
    for k in range(m - 1, -1, -1):
        diag = M[k][k] if abs(M[k][k]) > 1e-15 else 1e-15
        x[k] = (rhs[k] - sum(M[k][c] * x[c] for c in range(k + 1, m))) / diag
    return x


def fit_ridge_std(X_tr: list[list[float]], y_tr: list[float], lam: float = RIDGE_LAMBDA) -> tuple[float, list[float], list[float], list[float]]:
    """Standardize features on training fold only; unpenalized intercept + L2 penalty lam on standardized slopes."""
    n = len(y_tr)
    p = len(X_tr[0])
    means = [sum(X_tr[i][j] for i in range(n)) / n for j in range(p)]
    stds = []
    for j in range(p):
        var = sum((X_tr[i][j] - means[j]) ** 2 for i in range(n)) / n
        stds.append(math.sqrt(var) if var > 1e-12 else 1.0)
    Z = [[1.0] + [(X_tr[i][j] - means[j]) / stds[j] for j in range(p)] for i in range(n)]
    m = p + 1
    A = [[0.0] * m for _ in range(m)]
    b = [0.0] * m
    for i in range(n):
        zi = Z[i]
        yi = y_tr[i]
        for r in range(m):
            b[r] += zi[r] * yi
            for c in range(m):
                A[r][c] += zi[r] * zi[c]
    for j in range(1, m):
        A[j][j] += lam
    w = solve_linear_system(A, b)
    return w[0], w[1:], means, stds


def predict_ridge_std(X_te: list[list[float]], model: tuple[float, list[float], list[float], list[float]]) -> list[float]:
    intercept, coefs, means, stds = model
    preds = []
    for row in X_te:
        val = intercept
        for j, xj in enumerate(row):
            val += coefs[j] * ((xj - means[j]) / stds[j])
        preds.append(val)
    return preds


def loro_cv_score(records: list[dict], feat_keys: list[str], target_key: str,
                  cue_key: str | None = None, lam: float = RIDGE_LAMBDA) -> dict:
    """Leave-one-REC-out cross-validation (falls back to LOO if only 1 REC present)."""
    recs = sorted(set(r["rec"] for r in records))
    use_loo = len(recs) < 2
    preds0 = [0.0] * len(records)
    preds1 = [0.0] * len(records)
    fold_betas = {}
    keys1 = feat_keys + ([cue_key] if cue_key else [])

    if use_loo:
        groups = [[i] for i in range(len(records))]
        gnames = [str(i) for i in range(len(records))]
    else:
        groups = [[i for i, r in enumerate(records) if r["rec"] == rec] for rec in recs]
        gnames = recs

    for gname, te_idx in zip(gnames, groups):
        te_set = set(te_idx)
        tr_idx = [i for i in range(len(records)) if i not in te_set]
        if len(tr_idx) < 2:
            continue
        X0_tr = [[records[i][k] for k in feat_keys] for i in tr_idx]
        y_tr = [records[i][target_key] for i in tr_idx]
        m0 = fit_ridge_std(X0_tr, y_tr, lam=lam)
        X0_te = [[records[i][k] for k in feat_keys] for i in te_idx]
        p0 = predict_ridge_std(X0_te, m0)
        for i, val in zip(te_idx, p0):
            preds0[i] = val
        if cue_key is not None:
            X1_tr = [[records[i][k] for k in keys1] for i in tr_idx]
            m1 = fit_ridge_std(X1_tr, y_tr, lam=lam)
            X1_te = [[records[i][k] for k in keys1] for i in te_idx]
            p1 = predict_ridge_std(X1_te, m1)
            for i, val in zip(te_idx, p1):
                preds1[i] = val
            # Unstandardized slope on cue_key
            fold_betas[gname] = m1[1][-1] / m1[3][-1]

    ys = [r[target_key] for r in records]
    n = len(ys)
    mse0 = sum((ys[i] - preds0[i]) ** 2 for i in range(n)) / n
    mae0 = sum(abs(ys[i] - preds0[i]) for i in range(n)) / n
    if cue_key is None:
        return dict(n=n, mse0=mse0, mae0=mae0, preds0=preds0)
    mse1 = sum((ys[i] - preds1[i]) ** 2 for i in range(n)) / n
    mae1 = sum(abs(ys[i] - preds1[i]) for i in range(n)) / n
    # Full-sample slope
    X1_all = [[r[k] for k in keys1] for r in records]
    m1_all = fit_ridge_std(X1_all, ys, lam=lam)
    beta_full = m1_all[1][-1] / m1_all[3][-1]
    resids0 = [ys[i] - preds0[i] for i in range(n)]
    cues = [r[cue_key] for r in records]
    # Mean raw and residualized signed turn toward caller (using sign of cue)
    signs = [1.0 if c > 0 else (-1.0 if c < 0 else 0.0) for c in cues]
    toward_raw = sum(signs[i] * ys[i] for i in range(n)) / n
    toward_resid = sum(signs[i] * resids0[i] for i in range(n)) / n
    return dict(
        n=n, n_recs=len(recs), mse0=mse0, mse1=mse1,
        mse_gain=mse0 - mse1, mae0=mae0, mae1=mae1, mae_gain=mae0 - mae1,
        rmse0=math.sqrt(mse0), rmse1=math.sqrt(mse1),
        beta_full=beta_full, fold_betas=fold_betas,
        toward_raw=toward_raw, toward_resid=toward_resid,
        preds0=preds0, preds1=preds1, resids0=resids0,
    )


def within_rec_permutation_null(records: list[dict], feat_keys: list[str], target_key: str,
                                cue_key: str, n_draws: int = 1000, seed: int = SEED,
                                lam: float = RIDGE_LAMBDA) -> dict:
    obs = loro_cv_score(records, feat_keys, target_key, cue_key, lam=lam)
    rng = random.Random(seed)
    by_rec = defaultdict(list)
    for idx, r in enumerate(records):
        by_rec[r["rec"]].append(idx)

    ge_mse = 0
    ge_abs_tw = 0
    perm_gains = []
    perm_tws = []
    # Precompute M0 residuals (invariant to permuting cue_key!)
    resids0 = obs["resids0"]
    n = len(records)
    # Copy records shallowly for cue swapping
    work = [dict(r) for r in records]
    orig_cues = [r[cue_key] for r in records]

    for _ in range(n_draws):
        for rec, idxs in by_rec.items():
            vals = [orig_cues[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                work[i][cue_key] = v
        # Fast residualized toward check
        tw = sum((1.0 if work[i][cue_key] > 0 else -1.0) * resids0[i] for i in range(n)) / n
        res = loro_cv_score(work, feat_keys, target_key, cue_key, lam=lam)
        g = res["mse_gain"]
        perm_gains.append(g)
        perm_tws.append(tw)
        if g >= obs["mse_gain"] - 1e-12:
            ge_mse += 1
        if abs(tw) >= abs(obs["toward_resid"]) - 1e-12:
            ge_abs_tw += 1

    perm_gains.sort()
    p_mse = (ge_mse + 1) / (n_draws + 1)
    p_tw = (ge_abs_tw + 1) / (n_draws + 1)
    return dict(
        p_mse=p_mse, p_toward_two_sided=p_tw,
        perm_gain_mean=sum(perm_gains) / n_draws,
        perm_gain_p95=perm_gains[int(0.95 * n_draws)],
        perm_tw_sd=math.sqrt(sum(x * x for x in perm_tws) / n_draws),
    )


def empirical_power_simulation(records: list[dict], feat_keys: list[str], target_key: str,
                               cue_key: str, deltas: tuple[float, ...] = (2.0, 3.0, 5.0, 8.0, 10.0, 15.0),
                               n_trials: int = 200, seed: int = SEED + 1) -> list[dict]:
    """Plant signed turn delta*s_A on within-REC permuted sides and measure detection rate (p_toward < 0.05 & gain > 0)."""
    rng = random.Random(seed)
    by_rec = defaultdict(list)
    for idx, r in enumerate(records):
        by_rec[r["rec"]].append(idx)
    orig_cues = [r[cue_key] for r in records]
    obs_base = loro_cv_score(records, feat_keys, target_key, cue_key)
    resids0 = obs_base["resids0"]
    n = len(records)
    # Estimate null SD of toward_resid once via 500 draws
    null_tws = []
    for _ in range(500):
        c_shuf = list(orig_cues)
        for idxs in by_rec.values():
            vals = [orig_cues[i] for i in idxs]
            rng.shuffle(vals)
            for i, v in zip(idxs, vals):
                c_shuf[i] = v
        tw = sum((1.0 if c_shuf[i] > 0 else -1.0) * resids0[i] for i in range(n)) / n
        null_tws.append(tw)
    null_sd = math.sqrt(sum(x * x for x in null_tws) / len(null_tws))
    crit_tw = 1.96 * null_sd

    out = []
    for delta in deltas:
        hits_tw = 0
        hits_both = 0
        mean_gain = 0.0
        for _ in range(n_trials):
            work = [dict(r) for r in records]
            for idxs in by_rec.values():
                vals = [orig_cues[i] for i in idxs]
                rng.shuffle(vals)
                for i, v in zip(idxs, vals):
                    work[i][cue_key] = v
            for i in range(n):
                s = 1.0 if work[i][cue_key] > 0 else -1.0
                work[i][target_key] = wrap_deg(work[i][target_key] + s * delta)
            res = loro_cv_score(work, feat_keys, target_key, cue_key)
            mean_gain += res["mse_gain"]
            if res["toward_resid"] > crit_tw:
                hits_tw += 1
                if res["mse_gain"] > 0:
                    hits_both += 1
        out.append(dict(
            delta_deg=delta,
            null_tw_sd=null_sd,
            power_toward=hits_tw / n_trials,
            power_both=hits_both / n_trials,
            mean_mse_gain=mean_gain / n_trials,
        ))
    return out


# ---------------------------------------------------------------------------
# Data loading & causal feature extraction on sw061b (S19A + S06 + S07)
# ---------------------------------------------------------------------------

def verify_sha256(path: Path, expected: str) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Missing required input: {path}")
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}: got {got}, expected {expected}")


def load_sw061b_data(data_dir: Path, verify: bool = True) -> tuple[list[dict], dict]:
    s19_path = data_dir / "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    s06_path = data_dir / "S06/sw15_061bprh10.mat"
    if verify:
        verify_sha256(s19_path, S19A_SHA)
        verify_sha256(s06_path, S06_061B_SHA)
        man_path = Path(__file__).with_name("stereo-caller-label.sha256")
        for ln in man_path.read_text().splitlines():
            h, name = ln.split(maxsplit=1)
            if name.startswith("S07/"):
                verify_sha256(data_dir / name, h)

    # Load S06 sensor arrays
    mat = read_mat_v5(s06_path, {"A", "Aw", "M", "Mw", "head", "pitch", "roll", "p", "fs"})
    n_samp = mat["A"][0][0]
    fs = float(mat["fs"][1][0])
    assert abs(fs - FS_TAG) < 1e-6, f"Unexpected fs={fs}"

    def gv(name: str, idx: int) -> tuple[float, float, float]:
        v = mat[name][1]
        return (v[idx], v[n_samp + idx], v[2 * n_samp + idx])

    def R_at(t_s: float) -> list[list[float]]:
        idx = max(0, min(n_samp - 1, int(math.floor(t_s * fs))))
        return rotation_tag_to_whale(gv("A", idx), gv("M", idx), gv("Aw", idx), gv("Mw", idx))

    # Load S19A lines 2..219
    rows = []
    with open(s19_path, encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            if line in STEREO_LINES and r["Tag"] == "sw061b":
                n_cl = int(float(r["nClicks"]))
                t0 = float(r["TsTo"])
                rel_t = [0.0]
                for k in range(1, 41):
                    g = float(r.get(f"ICI{k}", 0) or 0)
                    if g <= 0 or len(rel_t) >= n_cl:
                        break
                    rel_t.append(rel_t[-1] + g)
                rows.append(dict(
                    line=line, rec=r["REC"], whale=int(float(r["Whale"])),
                    focal=int(float(r["Focal"])), t0=t0, end=t0 + rel_t[-1],
                    rel_t=rel_t, n_clicks=n_cl, coda_type=r.get("CodaType", ""),
                ))

    # Sequence join S19A lines 2..219 -> S07 clips 1204..1422 (skip 1390)
    recs_order = []
    for r in rows:
        if r["rec"] not in recs_order:
            recs_order.append(r["rec"])
    ordered = []
    for rec in recs_order:
        ordered.extend(sorted([r for r in rows if r["rec"] == rec], key=lambda x: (x["whale"], x["line"])))
    assert len(ordered) == len(CLIPS) == 218

    # All click times per REC for collision check
    all_clicks_by_rec = defaultdict(list)
    for r in rows:
        for rt in r["rel_t"]:
            all_clicks_by_rec[r["rec"]].append((r["t0"] + rt, r["line"]))

    # Measure full-coda tau (for wearer calibration & wearer B comparison) AND strictly causal tau (t_click <= t0 + 1.0)
    for cid, r in zip(CLIPS, ordered):
        r["clip"] = cid
        with wave.open(str(data_dir / f"S07/{cid}.wav"), "rb") as w:
            assert w.getnchannels() == 2 and w.getframerate() == FS_AUDIO and w.getsampwidth() == 2
            nfr = w.getnframes()
            raw = w.readframes(nfr)
        vals = struct.unpack(f"<{2 * nfr}h", raw)
        c0, c1 = vals[0::2], vals[1::2]
        rec_cl = all_clicks_by_rec[r["rec"]]

        t_pred = r["t0"] + 1.0
        ds_full = []
        ds_causal = []
        for rt in r["rel_t"]:
            abs_t = r["t0"] + rt
            ctr = int(round((0.5 + rt) * FS_AUDIO))
            # Full-coda collision mask
            coll_full = any(ln != r["line"] and abs(t - abs_t) <= COLLISION_S for t, ln in rec_cl)
            # Strictly causal collision mask (only clicks <= t_pred)
            coll_causal = any(ln != r["line"] and t <= t_pred and abs(t - abs_t) <= COLLISION_S for t, ln in rec_cl)
            if coll_full and (rt > 1.0 or coll_causal):
                continue
            est = estimate_click_delay_us(c0, c1, ctr)
            if est is None:
                continue
            lag_us, _ = est
            if not coll_full:
                ds_full.append(lag_us)
            if rt <= 1.0 and not coll_causal:
                ds_causal.append(lag_us)

        r["nacc_full"] = len(ds_full)
        r["tau_full"] = median(ds_full) if len(ds_full) >= MIN_CLICKS else None
        r["nacc_causal"] = len(ds_causal)
        r["tau_causal"] = median(ds_causal) if len(ds_causal) >= MIN_CLICKS else None
        r["mad_causal"] = median([abs(x - r["tau_causal"]) for x in ds_causal]) if r["tau_causal"] is not None else None
        R = R_at(r["t0"])
        r["R01"] = R[0][1]
        r["R11"] = R[1][1]
        r["R21"] = R[2][1]

    # Calibrate (tau_0, b_y) strictly on wearer codas (Focal == 1), REC medians with n >= 5
    by_rec_w = defaultdict(list)
    for r in rows:
        if r["focal"] == 1 and r["tau_full"] is not None:
            by_rec_w[r["rec"]].append(r)

    def fit_line(pts: list[tuple[float, float]]) -> tuple[float, float, float, float]:
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        xm = sum(xs) / len(xs)
        ym = sum(ys) / len(ys)
        num = sum((x - xm) * (y - ym) for x, y in zip(xs, ys))
        den = sum((x - xm) ** 2 for x in xs)
        b = num / den
        a = ym - b * xm
        ss_res = sum((y - (a + b * x)) ** 2 for x, y in zip(xs, ys))
        ss_tot = sum((y - ym) ** 2 for y in ys)
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
        rmse = math.sqrt(ss_res / len(xs))
        return a, b, r2, rmse

    major_recs = []
    rec_cal_summary = []
    for rec in recs_order:
        pts = by_rec_w.get(rec, [])
        if not pts:
            continue
        tmed = median([p["tau_full"] for p in pts])
        tmad = median([abs(p["tau_full"] - tmed) for p in pts])
        r01_med = median([p["R01"] for p in pts])
        rec_cal_summary.append((rec, len(pts), tmed, tmad, r01_med))
        if len(pts) >= 5:
            major_recs.append((rec, r01_med, tmed))

    tau0_all, by_all, r2_all, rmse_all = fit_line([(p[1], p[2]) for p in major_recs])
    # Leave-one-REC-out hardware calibrations
    loro_cal = {}
    for rec in recs_order:
        others = [(p[1], p[2]) for p in major_recs if p[0] != rec]
        if len(others) >= 2:
            a_l, b_l, _, _ = fit_line(others)
            loro_cal[rec] = (a_l, b_l)
        else:
            loro_cal[rec] = (tau0_all, by_all)

    # Extract strictly causal kinematics for every non-wearer coda
    head = mat["head"][1]
    pitch = mat["pitch"][1]
    depth = mat["p"][1]

    def sample_at(arr: tuple[float, ...], t_s: float) -> float | None:
        idx = int(math.floor(t_s * fs))
        if idx < 0 or idx >= len(arr):
            return None
        v = arr[idx]
        return v if math.isfinite(v) else None

    for r in rows:
        t_a1 = r["t0"]
        t_pred = t_a1 + 1.0
        h_m10 = trailing_circular_mean_head(head, t_a1 - 10.0, fs)
        h_m5 = trailing_circular_mean_head(head, t_a1 - 5.0, fs)
        h_0 = trailing_circular_mean_head(head, t_a1, fs)
        h_p1 = trailing_circular_mean_head(head, t_pred, fs)
        h_p3 = trailing_circular_mean_head(head, t_pred + 2.0, fs)
        h_p6 = trailing_circular_mean_head(head, t_pred + 5.0, fs)
        h_p11 = trailing_circular_mean_head(head, t_pred + 10.0, fs)
        pt_0 = sample_at(pitch, t_a1)
        pt_1 = sample_at(pitch, t_pred)
        dp_1 = sample_at(depth, t_pred)
        dp_0 = sample_at(depth, t_a1)

        r["pitch_a1_deg"] = math.degrees(pt_0) if pt_0 is not None else None
        r["pitch_pred_deg"] = math.degrees(pt_1) if pt_1 is not None else None
        r["depth_pred_m"] = dp_1
        r["depth_a1_m"] = dp_0

        pre_ok = (
            h_m5 is not None and h_0 is not None and h_p1 is not None
            and pt_0 is not None and pt_1 is not None and dp_1 is not None
            and abs(math.degrees(pt_0)) < PITCH_LIMIT_DEG
            and abs(math.degrees(pt_1)) < PITCH_LIMIT_DEG
            and h_m5[1] >= RESULTANT_MIN and h_0[1] >= RESULTANT_MIN and h_p1[1] >= RESULTANT_MIN
        )
        post_ok = pre_ok and (h_p6 is not None and h_p6[1] >= RESULTANT_MIN)
        r["pre_elig"] = pre_ok
        r["post_elig"] = post_ok
        if post_ok:
            prior5 = wrap_deg(h_0[0] - h_m5[0])
            dur1 = wrap_deg(h_p1[0] - h_0[0])
            post5 = wrap_deg(h_p6[0] - h_p1[0])
            r["prior_signed_turn_5s"] = prior5
            r["during_signed_turn_1s"] = dur1
            r["abs_prior_turn_5s"] = abs(prior5)
            r["post_signed_turn_5s"] = post5
            r["post_signed_turn_2s"] = wrap_deg(h_p3[0] - h_p1[0]) if (h_p3 and h_p3[1] >= RESULTANT_MIN) else None
            r["post_signed_turn_10s"] = wrap_deg(h_p11[0] - h_p1[0]) if (h_p11 and h_p11[1] >= RESULTANT_MIN) else None
            r["prior_earlier_5s"] = wrap_deg(h_m5[0] - h_m10[0]) if (h_m10 and h_m10[1] >= RESULTANT_MIN) else 0.0

    # Tag overlap relationships (Wearer->Other and Other->Wearer in [0.01, 1.00] s)
    wearers = [r for r in rows if r["focal"] == 1]
    nonwearers = [r for r in rows if r["focal"] == 0]
    w2o_map = {}  # nonwearer line -> wearer anchor
    for b in wearers:
        cands = [a for a in nonwearers if 0.01 <= a["t0"] - b["t0"] <= 1.00]
        if cands:
            a = min(cands, key=lambda x: (x["t0"], x["line"]))
            if a["line"] not in w2o_map:
                w2o_map[a["line"]] = b
    o2w_map = {}  # nonwearer line -> wearer joiner
    for a in nonwearers:
        cands = [b for b in wearers if 0.01 <= b["t0"] - a["t0"] <= 1.00]
        if cands:
            b = min(cands, key=lambda x: (x["t0"], x["line"]))
            o2w_map[a["line"]] = b

    for a in nonwearers:
        a["w2o_partner"] = w2o_map.get(a["line"])
        a["o2w_partner"] = o2w_map.get(a["line"])
        a["min_wearer_onset_gap_s"] = min(abs(a["t0"] - b["t0"]) for b in wearers) if wearers else float("inf")
        a["any_wearer_time_overlap"] = any(not (a["end"] < b["t0"] or b["end"] < a["t0"]) for b in wearers)
        # Two-source verification against overlap partner(s)
        a["w2o_2src"] = (
            a["w2o_partner"] is not None
            and a["tau_causal"] is not None
            and a["w2o_partner"]["tau_full"] is not None
            and abs(a["tau_causal"] - a["w2o_partner"]["tau_full"]) > TWO_SRC_US
        )
        a["o2w_2src"] = (
            a["o2w_partner"] is not None
            and a["tau_causal"] is not None
            and a["o2w_partner"]["tau_full"] is not None
            and abs(a["tau_causal"] - a["o2w_partner"]["tau_full"]) > TWO_SRC_US
        )
        if a["tau_causal"] is not None:
            dtau = a["tau_causal"] - tau0_all
            dead_h = abs(a["R01"]) * abs(by_all)
            dead_3d = (abs(a["R01"]) + abs(a["R21"])) * abs(by_all)
            a["dtau"] = dtau
            a["unambig_h"] = abs(dtau) > dead_h
            a["unambig_3d"] = abs(dtau) > dead_3d
            a["side"] = 1.0 if dtau > 0.0 else -1.0
            a["u_wy"] = max(-1.0, min(1.0, dtau / by_all))
            # LORO hardware calibration
            a_l, b_l = loro_cal[a["rec"]]
            dtau_l = a["tau_causal"] - a_l
            a["unambig_h_loro"] = abs(dtau_l) > abs(a["R01"]) * abs(b_l)
            a["side_loro"] = 1.0 if (dtau_l * (1.0 if b_l > 0 else -1.0)) > 0.0 else -1.0
        else:
            a["dtau"] = None
            a["unambig_h"] = False
            a["unambig_3d"] = False
            a["side"] = 0.0
            a["u_wy"] = 0.0
            a["unambig_h_loro"] = False
            a["side_loro"] = 0.0

    cal_info = dict(
        tau0=tau0_all, b_y=by_all, d_cm=abs(by_all) * 0.15,
        r2=r2_all, rmse=rmse_all, major_recs=len(major_recs),
        rec_summary=rec_cal_summary, loro_cal=loro_cal,
        measured_full=sum(r["tau_full"] is not None for r in rows),
        measured_causal_nw=sum(a["tau_causal"] is not None for a in nonwearers),
    )
    return nonwearers, cal_info


def space_records(records: list[dict], min_gap_s: float = 5.0) -> list[dict]:
    kept = []
    last_t = -1e18
    for r in sorted(records, key=lambda x: (x["t0"], x["line"])):
        if r["t0"] - last_t >= min_gap_s:
            kept.append(r)
            last_t = r["t0"]
    return kept


def audit_external_archives(data_dir: Path) -> dict:
    """Verify downloaded candidate archives quantitatively (S05, S987A, S185B, S09, local S08)."""
    summary = {}
    # Local S08
    s08_p = Path(__file__).with_name("far-groups-codas.csv")
    if s08_p.exists():
        rows = list(csv.DictReader(s08_p.open()))
        codas = [r for r in rows if r["kind"] == "coda"]
        ov, ov1 = 0, 0
        for i in range(len(codas)):
            si, ei = float(codas[i]["start"]), float(codas[i]["end"])
            for j in range(i + 1, len(codas)):
                sj = float(codas[j]["start"])
                if sj > ei and sj - si > 1.0:
                    break
                if si < sj <= ei:
                    ov += 1
                if 0.01 <= sj - si <= 1.0:
                    ov1 += 1
        summary["S08"] = dict(rows=len(rows), codas=len(codas), overlaps=ov, within_1s=ov1, listener_headings=0)

    # S987A
    s987 = data_dir / "S987A"
    if s987.exists():
        aoa_n, gt_n = 0, 0
        for d in ("2024-02-29", "2024-03-01", "2024-03-02", "2024-03-04"):
            aoa_n += sum(1 for _ in (s987 / f"{d}aoa.csv").open())
            gt_n += sum(1 for _ in (s987 / f"{d}ground_truth.csv").open())
        summary["S987A"] = dict(aoa_rows=aoa_n, gt_fixes=gt_n, codas=0, listener_headings=0)

    # S185B
    s185 = data_dir / "S185B"
    if s185.exists():
        tot, n_int, n_lin = 0, 0, 0
        for k in range(1, 6):
            lines = [ln.strip() for ln in (s185 / f"autec{k}.txt").read_text().splitlines() if ln.strip()]
            pts = [tuple(map(float, ln.split())) for ln in lines]
            tot += len(pts)
            n_int += max(0, len(pts) - 2)
            for i in range(1, len(pts) - 1):
                d1 = [pts[i][j] - pts[i - 1][j] for j in range(1, 4)]
                d2 = [pts[i + 1][j] - pts[i][j] for j in range(1, 4)]
                if math.sqrt(sum((d2[j] - d1[j]) ** 2 for j in range(3))) <= 0.01:
                    n_lin += 1
        summary["S185B"] = dict(track_rows=tot, interior=n_int, linear_1cm=n_lin, linear_pct=round(100.0 * n_lin / max(1, n_int), 2), codas=0)

    return summary


# ---------------------------------------------------------------------------
# Self-test (--selftest)
# ---------------------------------------------------------------------------

def run_selftest() -> None:
    # 1. FFT / IFFT & sub-sample delay recovery
    rng = random.Random(42)
    for true_lag_us in (14.583, -9.375, 0.0):
        n = 1024
        # Synthetic broadband click pulse centered at 512 (3-30 kHz)
        c0 = [0.0] * n
        c1 = [0.0] * n
        lag_samp = true_lag_us * FS_AUDIO / 1e6
        for i in range(n):
            t0 = (i - 512.0) / 10.0
            t1 = (i - 512.0 - lag_samp) / 10.0
            c0[i] = 15000.0 * math.exp(-0.5 * t0 * t0) * math.cos(2.0 * math.pi * 0.12 * (i - 512.0))
            c1[i] = 15000.0 * math.exp(-0.5 * t1 * t1) * math.cos(2.0 * math.pi * 0.12 * (i - 512.0 - lag_samp))
        est = estimate_click_delay_us([int(round(x)) for x in c0], [int(round(x)) for x in c1], 512)
        assert est is not None, f"Failed delay recovery at {true_lag_us}"
        assert abs(est[0] - true_lag_us) < 0.65, f"Delay error too high: got {est[0]}, expected {true_lag_us}"

    # 2. Rotation recovery & circular wraparound
    assert abs(wrap_deg(179.0 - (-179.0)) - (-2.0)) < 1e-12
    assert abs(wrap_deg(-179.0 - 179.0) - 2.0) < 1e-12
    th = math.radians(25.0)
    R_true = [[math.cos(th), -math.sin(th), 0.0], [math.sin(th), math.cos(th), 0.0], [0.0, 0.0, 1.0]]
    a_t = (0.2, -0.3, 0.9)
    m_t = (12.0, 5.0, -18.0)
    a_w = tuple(sum(R_true[r][c] * a_t[c] for c in range(3)) for r in range(3))
    m_w = tuple(sum(R_true[r][c] * m_t[c] for c in range(3)) for r in range(3))
    R_est = rotation_tag_to_whale(a_t, m_t, a_w, m_w)
    for r in range(3):
        for c in range(3):
            assert abs(R_est[r][c] - R_true[r][c]) < 1e-12

    # 3. Synthetic signed-turn recovery + channel-polarity flip invariance
    synth = []
    for i in range(60):
        rec = f"R{i % 6}"
        side = 1.0 if (i % 2 == 0) else -1.0
        prior = rng.gauss(0.0, 6.0)
        dur = rng.gauss(0.0, 2.0)
        post = 0.25 * prior + 8.0 * side + rng.gauss(0.0, 4.0)
        synth.append(dict(
            rec=rec, side=side, side_flip=-side,
            prior_signed_turn_5s=prior, during_signed_turn_1s=dur,
            abs_prior_turn_5s=abs(prior), depth_pred_m=15.0, pitch_pred_deg=0.0,
            post_signed_turn_5s=post,
        ))
    feats = ["prior_signed_turn_5s", "during_signed_turn_1s", "abs_prior_turn_5s", "depth_pred_m", "pitch_pred_deg"]
    res = loro_cv_score(synth, feats, "post_signed_turn_5s", "side")
    res_flip = loro_cv_score(synth, feats, "post_signed_turn_5s", "side_flip")
    assert res["mse_gain"] > 30.0, f"Synthetic signal not recovered: {res}"
    assert abs(res["toward_resid"] - 8.0) < 2.0
    assert abs(res["toward_raw"] + res_flip["toward_raw"]) < 1e-12
    assert abs(res["beta_full"] + res_flip["beta_full"]) < 1e-12
    assert abs(res["mse_gain"] - res_flip["mse_gain"]) < 1e-12

    # 4. Strict causality truncation check on trailing_circular_mean_head
    head_a = tuple(0.1 * math.sin(i * 0.05) for i in range(300))
    head_b = head_a[:151] + tuple(2.5 for _ in range(149))  # corrupt everything strictly after t=15.0s
    m_a = trailing_circular_mean_head(head_a, 15.0, 10.0)
    m_b = trailing_circular_mean_head(head_b, 15.0, 10.0)
    assert m_a == m_b, f"Causality leak detected: {m_a} vs {m_b}"

    print("SELFTEST PASSED: FFT delay recovery (<0.65 us), 3D triad rotation, wraparound, synthetic +8 deg recovery, polarity-flip invariance, and strict causality truncation verified.")


# ---------------------------------------------------------------------------
# Main analysis report
# ---------------------------------------------------------------------------

def run_analysis(data_dir: Path, n_perms: int = 1000, run_audit: bool = False, json_out: Path | None = None) -> dict:
    nonwearers, cal = load_sw061b_data(data_dir, verify=True)

    feats_m0 = ["prior_signed_turn_5s", "during_signed_turn_1s", "abs_prior_turn_5s", "depth_pred_m", "pitch_pred_deg"]
    feats_m0_pre = ["prior_earlier_5s", "depth_a1_m", "pitch_a1_deg"]
    feats_m0_nodur = ["prior_signed_turn_5s", "abs_prior_turn_5s", "depth_pred_m", "pitch_pred_deg"]

    # Build pre-specified panels
    p1a = [a for a in nonwearers if a["w2o_2src"] and a["post_elig"] and a["unambig_h"]]
    p1b = [a for a in nonwearers if a["o2w_2src"] and a["post_elig"] and a["unambig_h"]]
    p1_union = [a for a in nonwearers if (a["w2o_2src"] or a["o2w_2src"]) and a["post_elig"] and a["unambig_h"]]
    p2_all = [a for a in nonwearers if a["post_elig"] and a["unambig_h"]]
    # Strictly non-overlapping incoming codas: no wearer onset within 1.0 s AND no temporal overlap with any wearer coda
    p2_nonov = [a for a in p2_all if a["min_wearer_onset_gap_s"] > 1.0 and not a["any_wearer_time_overlap"]]
    p1_lines = {a["line"] for a in p1_union}
    p2_nonov_lines = {a["line"] for a in p2_nonov}
    p2_excl_ov = [a for a in p2_all if a["line"] not in p1_lines and a["line"] not in p2_nonov_lines]

    # Exclusion accounting for Panel 1 (union of W->O and O->W)
    raw_ov = [a for a in nonwearers if (a["w2o_partner"] is not None or a["o2w_partner"] is not None)]
    excl_ov = dict(
        raw_unique_ov_companions=len(raw_ov),
        causal_tau_missing=sum(a["tau_causal"] is None for a in raw_ov),
        partner_tau_missing=sum(a["tau_causal"] is not None and not (a["w2o_2src"] or a["o2w_2src"]) and (
            (a["w2o_partner"] is not None and a["w2o_partner"]["tau_full"] is None) or
            (a["o2w_partner"] is not None and a["o2w_partner"]["tau_full"] is None)
        ) for a in raw_ov),
        two_source_pass=sum(a["w2o_2src"] or a["o2w_2src"] for a in raw_ov),
        pre_orient_pass=sum((a["w2o_2src"] or a["o2w_2src"]) and a["pre_elig"] for a in raw_ov),
        post_orient_pass=sum((a["w2o_2src"] or a["o2w_2src"]) and a["post_elig"] for a in raw_ov),
        unambig_h_pass=len(p1_union),
        unambig_3d_pass=sum((a["w2o_2src"] or a["o2w_2src"]) and a["post_elig"] and a["unambig_3d"] for a in raw_ov),
    )

    print("=== 1. INPUT & ACOUSTIC CALIBRATION (sw061b, 2015-03-02, 1 tag / 1 date) ===")
    print(f"Verified S19A + S06 sw15_061bprh10.mat + 219 S07 stereo WAVs.")
    print(f"Measured codas: full={cal['measured_full']}/218, causal non-wearer={cal['measured_causal_nw']}/110")
    print(f"Wearer-only lateral baseline calibration (k={cal['major_recs']} RECs): "
          f"tau0={cal['tau0']:+.3f} us, b_y={cal['b_y']:+.3f} us (d={cal['d_cm']:.2f} cm), "
          f"R2={cal['r2']:.4f}, RMSE={cal['rmse']:.3f} us")
    for rec, cnt, tmed, tmad, r01 in cal["rec_summary"]:
        print(f"  {rec:14s} wearer_n={cnt:2d} tau={tmed:+6.2f} (MAD={tmad:4.2f}) us R01={r01:+.3f}")

    print("\n=== 2. EXCLUSION LEDGER (Panel 1: Overlapping Two-Source Companions) ===")
    for k, v in excl_ov.items():
        print(f"  {k:28s}: {v}")

    # Score all panels + controls
    results = {}
    print("\n=== 3. PRIMARY & SECONDARY PANELS (Post-Cue 5 s Signed Turn) ===")
    for name, panel in [
        ("Panel 1 (Pooled Overlaps)", p1_union),
        ("Panel 1a (Wearer->Other)", p1a),
        ("Panel 1b (Other->Wearer)", p1b),
        ("Panel 2 (All Incoming)", p2_all),
        ("Panel 2b (Strictly Non-Overlap)", p2_nonov),
    ]:
        if len(panel) < 3:
            print(f"  {name}: n={len(panel)} (too small)")
            continue
        sc = loro_cv_score(panel, feats_m0, "post_signed_turn_5s", "side")
        perm = within_rec_permutation_null(panel, feats_m0, "post_signed_turn_5s", "side", n_draws=n_perms)
        plac = loro_cv_score(panel, feats_m0_pre, "prior_signed_turn_5s", "side")
        n_pos = sum(r["side"] > 0 for r in panel)
        n_neg = sum(r["side"] < 0 for r in panel)
        print(f"\n[{name}] n={sc['n']} (+{n_pos}/-{n_neg}) across {sc['n_recs']} RECs:")
        print(f"  Post-cue LORO MSE : M0={sc['mse0']:.4f} -> M1={sc['mse1']:.4f} (gain={sc['mse_gain']:+.4f} deg^2; MAE {sc['mae0']:.4f} -> {sc['mae1']:.4f}, gain={sc['mae_gain']:+.4f} deg)")
        print(f"  Signed toward     : raw={sc['toward_raw']:+.4f} deg, M0-resid={sc['toward_resid']:+.4f} deg, beta_side={sc['beta_full']:+.4f} deg")
        print(f"  Within-REC null   : p_mse={perm['p_mse']:.4f} (null mean={perm['perm_gain_mean']:+.4f}, p95={perm['perm_gain_p95']:+.4f}), p_toward(2s)={perm['p_toward_two_sided']:.4f} (null SD={perm['perm_tw_sd']:.4f} deg)")
        print(f"  Pre-cue placebo   : raw_pre_toward={plac['toward_raw']:+.4f} deg, M0_pre-resid={plac['toward_resid']:+.4f} deg, LORO MSE {plac['mse0']:.4f} -> {plac['mse1']:.4f} (gain={plac['mse_gain']:+.4f} deg^2, beta={plac['beta_full']:+.4f})")
        results[name] = dict(post=sc, perm=perm, placebo=plac, n_pos=n_pos, n_neg=n_neg)

    # Overlap-specific contrast (Plan Section 4.2: Panel 1 vs Panel 2b strictly non-overlapping)
    print("\n=== 3b. OVERLAP-SPECIFIC CONTRAST (Panel 1 vs Panel 2b Strictly Non-Overlap) ===")
    excl_unresolved = [a["line"] for a in p2_excl_ov if (a["w2o_partner"] is not None or a["o2w_partner"] is not None)]
    excl_simul = [a["line"] for a in p2_excl_ov if a["line"] not in excl_unresolved and a["min_wearer_onset_gap_s"] <= 1.0]
    excl_dur = [a["line"] for a in p2_excl_ov if a["line"] not in excl_unresolved and a["line"] not in excl_simul]
    print(f"  Panel 2 partition (n={len(p2_all)}): Panel 1 two-source overlaps={len(p1_union)}, "
          f"Panel 2b strictly non-overlapping={len(p2_nonov)}, excluded overlap-adjacent={len(p2_excl_ov)} "
          f"(unresolved [0.01,1.0s]={excl_unresolved}, simultaneous <0.01s={excl_simul}, duration-overlap >1.0s={excl_dur})")

    def compute_overlap_contrast(ov_rows: list[dict], nonov_rows: list[dict], perm_seed: int) -> dict:
        comb = []
        for a in ov_rows:
            d = dict(a)
            d["is_ov"] = 1.0
            d["ov_x_side"] = d["side"]
            comb.append(d)
        for a in nonov_rows:
            d = dict(a)
            d["is_ov"] = 0.0
            d["ov_x_side"] = 0.0
            comb.append(d)
        raw_ov = sum(a["side"] * a["post_signed_turn_5s"] for a in ov_rows) / len(ov_rows)
        raw_no = sum(a["side"] * a["post_signed_turn_5s"] for a in nonov_rows) / len(nonov_rows)
        sc_m0 = loro_cv_score(comb, feats_m0, "post_signed_turn_5s", None)
        res_ov = [comb[i]["side"] * (comb[i]["post_signed_turn_5s"] - sc_m0["preds0"][i])
                  for i in range(len(comb)) if comb[i]["is_ov"] == 1.0]
        res_no = [comb[i]["side"] * (comb[i]["post_signed_turn_5s"] - sc_m0["preds0"][i])
                  for i in range(len(comb)) if comb[i]["is_ov"] == 0.0]
        mean_res_ov = sum(res_ov) / len(res_ov)
        mean_res_no = sum(res_no) / len(res_no)
        sc_inter = loro_cv_score(comb, feats_m0 + ["side", "is_ov"], "post_signed_turn_5s", "ov_x_side")
        # Within-REC permutation of side (updating ov_x_side consistently) for interaction gain & residual diff
        rng_c = random.Random(perm_seed)
        by_rec_c = defaultdict(list)
        for idx, r in enumerate(comb):
            by_rec_c[r["rec"]].append(idx)
        orig_sides = [r["side"] for r in comb]
        work_c = [dict(r) for r in comb]
        obs_diff = mean_res_ov - mean_res_no
        ge_diff = 0
        ge_igain = 0
        for _ in range(n_perms):
            for idxs in by_rec_c.values():
                vals = [orig_sides[i] for i in idxs]
                rng_c.shuffle(vals)
                for i, v in zip(idxs, vals):
                    work_c[i]["side"] = v
                    work_c[i]["ov_x_side"] = v * work_c[i]["is_ov"]
            r_ov_p = [work_c[i]["side"] * (work_c[i]["post_signed_turn_5s"] - sc_m0["preds0"][i])
                      for i in range(len(work_c)) if work_c[i]["is_ov"] == 1.0]
            r_no_p = [work_c[i]["side"] * (work_c[i]["post_signed_turn_5s"] - sc_m0["preds0"][i])
                      for i in range(len(work_c)) if work_c[i]["is_ov"] == 0.0]
            if abs((sum(r_ov_p) / len(r_ov_p)) - (sum(r_no_p) / len(r_no_p))) >= abs(obs_diff) - 1e-12:
                ge_diff += 1
            sc_p = loro_cv_score(work_c, feats_m0 + ["side", "is_ov"], "post_signed_turn_5s", "ov_x_side")
            if sc_p["mse_gain"] >= sc_inter["mse_gain"] - 1e-12:
                ge_igain += 1
        return dict(
            n_ov=len(ov_rows), n_nonov=len(nonov_rows),
            raw_ov=raw_ov, raw_nonov=raw_no, raw_diff=raw_ov - raw_no,
            shared_m0_resid_ov=mean_res_ov, shared_m0_resid_nonov=mean_res_no,
            shared_m0_resid_diff=obs_diff,
            inter_mse0=sc_inter["mse0"], inter_mse1=sc_inter["mse1"],
            inter_mse_gain=sc_inter["mse_gain"], inter_beta=sc_inter["beta_full"],
            p_resid_diff_two_sided=(ge_diff + 1) / (n_perms + 1),
            p_inter_mse=(ge_igain + 1) / (n_perms + 1),
        )

    ov_contrast = compute_overlap_contrast(p1_union, p2_nonov, SEED + 2)
    ov_contrast_sh = compute_overlap_contrast(
        [a for a in p1_union if a["rec"] != "sw061b001_7071"],
        [a for a in p2_nonov if a["rec"] != "sw061b001_7071"],
        SEED + 3,
    )
    print(f"  Full (n={ov_contrast['n_ov']} ov vs {ov_contrast['n_nonov']} non-ov): "
          f"raw_toward diff={ov_contrast['raw_diff']:+.4f} deg ({ov_contrast['raw_ov']:+.4f} vs {ov_contrast['raw_nonov']:+.4f}); "
          f"shared-M0 resid diff={ov_contrast['shared_m0_resid_diff']:+.4f} deg (p_2s={ov_contrast['p_resid_diff_two_sided']:.4f}); "
          f"interaction (+ov*side) MSE {ov_contrast['inter_mse0']:.4f} -> {ov_contrast['inter_mse1']:.4f} "
          f"(gain={ov_contrast['inter_mse_gain']:+.4f}, beta={ov_contrast['inter_beta']:+.4f}, p_mse={ov_contrast['p_inter_mse']:.4f})")
    print(f"  Post-hoc shallow-only (drop 7071; n={ov_contrast_sh['n_ov']} vs {ov_contrast_sh['n_nonov']}): "
          f"raw_toward diff={ov_contrast_sh['raw_diff']:+.4f} deg ({ov_contrast_sh['raw_ov']:+.4f} vs {ov_contrast_sh['raw_nonov']:+.4f}); "
          f"shared-M0 resid diff={ov_contrast_sh['shared_m0_resid_diff']:+.4f} deg (p_2s={ov_contrast_sh['p_resid_diff_two_sided']:.4f}); "
          f"interaction (+ov*side) MSE {ov_contrast_sh['inter_mse0']:.4f} -> {ov_contrast_sh['inter_mse1']:.4f} "
          f"(gain={ov_contrast_sh['inter_mse_gain']:+.4f}, beta={ov_contrast_sh['inter_beta']:+.4f}, p_mse={ov_contrast_sh['p_inter_mse']:.4f})")

    # Channel-polarity flip check on Panel 1
    p1_flip = [dict(r, side_flip=-r["side"]) for r in p1_union]
    sc_p1 = results["Panel 1 (Pooled Overlaps)"]["post"]
    sc_flip = loro_cv_score(p1_flip, feats_m0, "post_signed_turn_5s", "side_flip")
    print(f"\n=== 4. CHANNEL-POLARITY FLIP CHECK (Panel 1) ===")
    print(f"  toward_raw: {sc_p1['toward_raw']:+.6f} vs flipped {sc_flip['toward_raw']:+.6f} (sum={sc_p1['toward_raw'] + sc_flip['toward_raw']:+.2e})")
    print(f"  beta_full : {sc_p1['beta_full']:+.6f} vs flipped {sc_flip['beta_full']:+.6f} (sum={sc_p1['beta_full'] + sc_flip['beta_full']:+.2e})")
    print(f"  mse_gain  : {sc_p1['mse_gain']:+.6f} vs flipped {sc_flip['mse_gain']:+.6f} (diff={sc_p1['mse_gain'] - sc_flip['mse_gain']:+.2e})")

    # Planned sensitivities on Panel 1
    print("\n=== 5. PLANNED SENSITIVITIES (Panel 1) ===")
    sens_list = []
    # 1. 3D yaw+roll dead zone
    s_3d = [a for a in p1_union if a["unambig_3d"]]
    sens_list.append(("3D yaw+roll dead zone", s_3d, feats_m0, "post_signed_turn_5s", "side"))
    # 2. 5 s spacing
    s_sp = space_records(p1_union, 5.0)
    sens_list.append(("5 s spaced anchors", s_sp, feats_m0, "post_signed_turn_5s", "side"))
    # 3. Continuous lateral cue u_wy
    sens_list.append(("Continuous cue u_wy", p1_union, feats_m0, "post_signed_turn_5s", "u_wy"))
    # 4. 2 s horizon
    s_2s = [a for a in p1_union if a.get("post_signed_turn_2s") is not None]
    sens_list.append(("2 s horizon", s_2s, feats_m0, "post_signed_turn_2s", "side"))
    # 5. 10 s horizon
    s_10s = [a for a in p1_union if a.get("post_signed_turn_10s") is not None]
    sens_list.append(("10 s horizon", s_10s, feats_m0, "post_signed_turn_10s", "side"))
    # 6. Pre-t_A1 baseline (drop during_signed_turn_1s)
    sens_list.append(("Drop during_signed_turn_1s", p1_union, feats_m0_nodur, "post_signed_turn_5s", "side"))
    # 7. LORO hardware calibration
    s_loro = [a for a in nonwearers if (a["w2o_2src"] or a["o2w_2src"]) and a["post_elig"] and a["unambig_h_loro"]]
    sens_list.append(("LORO hardware calibration", s_loro, feats_m0, "post_signed_turn_5s", "side_loro"))

    sens_out = {}
    for label, subset, fk, tk, ck in sens_list:
        sc = loro_cv_score(subset, fk, tk, ck)
        sens_out[label] = sc
        print(f"  {label:28s}: n={sc['n']:2d} MSE {sc['mse0']:7.3f} -> {sc['mse1']:7.3f} (gain={sc['mse_gain']:+7.3f}) | toward_resid={sc['toward_resid']:+6.3f} deg | beta={sc['beta_full']:+6.3f}")

    # Leave-one-REC-out influence on Panel 1
    print("\n=== 6. LEAVE-ONE-REC-OUT INFLUENCE (Panel 1) ===")
    recs_p1 = sorted(set(r["rec"] for r in p1_union))
    loro_inf = {}
    for rec in recs_p1:
        sub = [r for r in p1_union if r["rec"] != rec]
        n_rec = len(p1_union) - len(sub)
        sc = loro_cv_score(sub, feats_m0, "post_signed_turn_5s", "side")
        loro_inf[rec] = dict(dropped=n_rec, gain=sc["mse_gain"], toward_resid=sc["toward_resid"], beta=sc["beta_full"])
        print(f"  Drop {rec:14s} (n_drop={n_rec:2d}, left={sc['n']:2d}): gain={sc['mse_gain']:+8.4f}, toward_resid={sc['toward_resid']:+7.4f} deg, beta={sc['beta_full']:+7.4f}")

    # Fold betas
    print("  Fold betas on Panel 1:", {k: round(v, 4) for k, v in sc_p1["fold_betas"].items()})

    # Individual event table / counterexamples (Panel 1)
    print("\n=== 7. PANEL 1 EVENT TABLE & COUNTEREXAMPLES ===")
    print("  line clip REC             t_A1   kind  tau_A   side  pre5    post5   toward  M0_p    M1_p    dSE")
    event_rows = []
    for idx, r in enumerate(p1_union):
        kind = "BOTH" if (r["w2o_2src"] and r["o2w_2src"]) else ("W->O" if r["w2o_2src"] else "O->W")
        p0 = sc_p1["preds0"][idx]
        p1 = sc_p1["preds1"][idx]
        y = r["post_signed_turn_5s"]
        dse = (y - p0) ** 2 - (y - p1) ** 2
        tw = r["side"] * y
        event_rows.append(dict(line=r["line"], clip=r["clip"], rec=r["rec"], t0=r["t0"], kind=kind,
                               tau=r["tau_causal"], side=r["side"], pre5=r["prior_signed_turn_5s"],
                               post5=y, toward=tw, p0=p0, p1=p1, dse=dse))
        print(f"  {r['line']:4d} {r['clip']:4d} {r['rec']:14s} {r['t0']:6.1f} {kind:4s} {r['tau_causal']:+6.2f} {int(r['side']):+2d} "
              f"{r['prior_signed_turn_5s']:+6.2f} {y:+7.2f} {tw:+7.2f} {p0:+6.2f} {p1:+6.2f} {dse:+8.2f}")

    # Empirical power / MDE simulation on Panel 1 and Panel 2
    print("\n=== 8. EMPIRICAL POWER & MULTI-DATE SIZING ===")
    pwr1 = empirical_power_simulation(p1_union, feats_m0, "post_signed_turn_5s", "side")
    pwr2 = empirical_power_simulation(p2_all, feats_m0, "post_signed_turn_5s", "side")
    print("  Panel 1 (n={}) empirical power:".format(len(p1_union)))
    for row in pwr1:
        print(f"    delta={row['delta_deg']:4.1f} deg: power(toward p<0.05)={100*row['power_toward']:5.1f}%, power(both)={100*row['power_both']:5.1f}%, mean_gain={row['mean_mse_gain']:+7.3f}")
    print("  Panel 2 (n={}) empirical power:".format(len(p2_all)))
    for row in pwr2:
        print(f"    delta={row['delta_deg']:4.1f} deg: power(toward p<0.05)={100*row['power_toward']:5.1f}%, power(both)={100*row['power_both']:5.1f}%, mean_gain={row['mean_mse_gain']:+7.3f}")

    # Analytic multi-date cluster power sizing from observed residual SD on Panel 1
    resid_sd = sc_p1["rmse0"]
    print(f"  Observed Panel 1 M0 residual SD = {resid_sd:.3f} deg.")
    # Two-sided alpha=0.05, 80% power -> z_alpha + z_beta = 1.96 + 0.8416 = 2.8016
    # With cluster design effect DEFF = 1 + (m - 1)*rho (assuming m=15 events/date, ICC rho=0.10 -> DEFF=2.4)
    z_sum = 1.95996 + 0.84162
    for delta in (5.0, 3.0):
        n_iid = math.ceil((z_sum * resid_sd / delta) ** 2)
        deff = 1.0 + 14.0 * 0.10
        n_clust = math.ceil(n_iid * deff)
        n_dates = math.ceil(n_clust / 15.0)
        print(f"  Required for 80% power at +-{delta:.0f} deg: N_iid={n_iid} events; with m=15/date & ICC=0.10 (DEFF=2.4): N={n_clust} events across >= {n_dates} independent dates.")

    # Gate evaluation (strictly following frozen plan Section 4.4)
    p1_perm = results["Panel 1 (Pooled Overlaps)"]["perm"]
    p1_plac = results["Panel 1 (Pooled Overlaps)"]["placebo"]
    g1 = sc_p1["mse_gain"] > 0.0 and sc_p1["mae_gain"] >= 0.25
    g2 = p1_perm["p_mse"] < 0.05 and p1_perm["p_toward_two_sided"] < 0.05
    # Frozen Gate 3 (plan lines 114 & 131): |post toward_resid| > |raw pre_toward| AND post MSE gain > pre MSE gain
    g3 = abs(sc_p1["toward_resid"]) > abs(p1_plac["toward_raw"]) and sc_p1["mse_gain"] > p1_plac["mse_gain"]
    # Later post-plan diagnostic: compare |post toward_resid| against |M0_pre-residualized pre_toward|
    g3_postplan_resid = abs(sc_p1["toward_resid"]) > abs(p1_plac["toward_resid"]) and sc_p1["mse_gain"] > p1_plac["mse_gain"]
    betas_f = list(sc_p1["fold_betas"].values())
    same_sign = all(b > 0 for b in betas_f) or all(b < 0 for b in betas_f)
    largest_rec = max(recs_p1, key=lambda r: sum(x["rec"] == r for x in p1_union))
    g4 = same_sign and loro_inf[largest_rec]["gain"] > 0.0
    g5 = False  # structurally data-blocked (1 tag, 1 reused date)
    n_passed = sum((g1, g2, g3, g4, g5))
    print("\n=== 9. FROZEN GATE VERDICT ===")
    print(f"  Gate 1 (LORO gain>0 & MAE>=0.25)        : {'PASS' if g1 else 'FAIL'}")
    print(f"  Gate 2 (Within-REC perm p<0.05)         : {'PASS' if g2 else 'FAIL'}")
    print(f"  Gate 3 (Frozen: |resid|>|pre_raw| & MSE): {'PASS' if g3 else 'FAIL'} "
          f"(|{sc_p1['toward_resid']:+.4f}| > |{p1_plac['toward_raw']:+.4f}| & {sc_p1['mse_gain']:+.4f} > {p1_plac['mse_gain']:+.4f})")
    print(f"  Gate 3b (Post-plan resid placebo check) : {'PASS' if g3_postplan_resid else 'FAIL'} "
          f"(|{sc_p1['toward_resid']:+.4f}| vs |{p1_plac['toward_resid']:+.4f}|)")
    print(f"  Gate 4 (LORO stability)                 : {'PASS' if g4 else 'FAIL'}")
    print(f"  Gate 5 (>=5 independent dates)          : FAIL (n_dates=1, reused sw061b)")
    print(f"  Frozen gates passed                     : {n_passed} / 5 (verdict: PILOT NOT SUPPORTED / DATA-BLOCKED)")

    arch_audit = audit_external_archives(data_dir) if run_audit else {}
    if arch_audit:
        print("\n=== 10. CANDIDATE ARCHIVE AUDIT SUMMARY ===")
        for k, v in arch_audit.items():
            print(f"  {k}: {v}")

    payload = dict(
        calibration=cal, exclusions=excl_ov,
        results={k: {sk: sv for sk, sv in v.items()} for k, v in results.items()},
        panel2_partition=dict(
            panel1_lines=sorted(p1_lines),
            panel2b_strict_nonov_lines=sorted(p2_nonov_lines),
            excluded_unresolved_lines=excl_unresolved,
            excluded_simultaneous_lines=excl_simul,
            excluded_duration_overlap_lines=excl_dur,
        ),
        overlap_contrast=ov_contrast,
        overlap_contrast_shallow=ov_contrast_sh,
        sensitivities={k: {kk: vv for kk, vv in v.items() if kk not in ("preds0", "preds1", "resids0")} for k, v in sens_out.items()},
        loro_influence=loro_inf, events=event_rows,
        power_p1=pwr1, power_p2=pwr2,
        gates=dict(g1=g1, g2=g2, g3=g3, g3_postplan_resid=g3_postplan_resid, g4=g4, g5=g5, n_frozen_passed=n_passed),
        archive_audit=arch_audit,
    )
    if json_out is not None:
        json_out.write_text(json.dumps(payload, indent=2))
    return payload


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true", help="Run built-in unit, synthetic, and causality checks")
    ap.add_argument("--data-dir", type=Path, help="External data directory containing S19A/, S06/, S07/")
    ap.add_argument("--perms", type=int, default=1000, help="Number of within-REC permutation draws")
    ap.add_argument("--audit-archives", action="store_true", help="Also run quantitative checks on S08/S987A/S185B")
    ap.add_argument("--json-out", type=Path, default=None, help="Optional path to dump JSON results (keep outside repo)")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        if not args.data_dir:
            return
    if not args.data_dir:
        ap.error("Specify --selftest and/or --data-dir DIR")
    run_analysis(args.data_dir, n_perms=args.perms, run_audit=args.audit_archives, json_out=args.json_out)


if __name__ == "__main__":
    main()
