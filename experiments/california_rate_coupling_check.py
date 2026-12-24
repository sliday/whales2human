#!/usr/bin/env python3
"""Independent zero-shared-code verification script for california-rate-coupling-plan.md.

Uses a completely separate DSP and statistical implementation from
california_rate_coupling.py:
  - FFT raised-cosine bandpass (vs Butterworth sosfiltfilt)
  - FFT cross-correlation (vs scipy.signal.correlate)
  - Greedy amplitude-sorted non-maximum suppression peak finder (vs find_peaks)
  - Pure-NumPy normal-equations partial correlation and ridge solver (zero scipy imports)

Supports:
  --selftest
  --manifest <tsv> --out-dir <dir>   (streams one FLAC at a time, deletes immediately)
  --verify-stats <pairs_compact.jsonl> --compare-summary <summary.json>
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import shutil
import statistics
import subprocess
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np


def _ffmpeg() -> str:
    p = shutil.which("ffmpeg")
    if p:
        return p
    alt = Path.home() / ".local" / "bin" / "ffmpeg"
    if alt.exists():
        return str(alt)
    raise RuntimeError("ffmpeg missing")


def _flac_info(p: Path) -> tuple[int, int, int, int]:
    raw = p.read_bytes()[:42]
    if raw[:4] != b"fLaC":
        raise ValueError("Invalid FLAC")
    b = raw[8:42]
    sr = (b[10] << 12) | (b[11] << 4) | (b[12] >> 4)
    ch = ((b[12] >> 1) & 7) + 1
    bps = (((b[12] & 1) << 4) | (b[13] >> 4)) + 1
    tot = ((b[13] & 0xF) << 32) | (b[14] << 24) | (b[15] << 16) | (b[16] << 8) | b[17]
    return sr, ch, bps, tot


def _decode(p: Path, ff: str) -> tuple[np.ndarray, int]:
    sr, ch, bps, _ = _flac_info(p)
    buf = subprocess.check_output([ff, "-v", "error", "-i", str(p), "-f", "s16le", "-acodec", "pcm_s16le", "-"])
    return np.frombuffer(buf, dtype=np.int16).reshape(-1, ch)[:, :2], sr


def fft_bandpass(x: np.ndarray, sr: int, lo: float = 3000.0, hi: float = 24000.0, taper: float = 500.0) -> np.ndarray:
    n = x.shape[0]
    hi = min(hi, sr * 0.425)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    H = np.zeros_like(freqs, dtype=np.float64)
    mid = (freqs >= lo) & (freqs <= hi)
    H[mid] = 1.0
    m_lo = (freqs >= max(0.0, lo - taper)) & (freqs < lo)
    H[m_lo] = 0.5 * (1.0 - np.cos(np.pi * (freqs[m_lo] - (lo - taper)) / taper))
    m_hi = (freqs > hi) & (freqs <= hi + taper)
    H[m_hi] = 0.5 * (1.0 + np.cos(np.pi * (freqs[m_hi] - hi) / taper))
    out = np.empty_like(x, dtype=np.float32)
    for c in range(2):
        sp = np.fft.rfft(x[:, c].astype(np.float64))
        out[:, c] = np.fft.irfft(sp * H, n=n).astype(np.float32)
    return out


def nms_peaks(env: np.ndarray, thr_arr: np.ndarray, min_dist: int) -> np.ndarray:
    if len(env) < 3:
        return np.array([], dtype=np.int64)
    cand = np.where((env[1:-1] > env[:-2]) & (env[1:-1] >= env[2:]) & (env[1:-1] >= thr_arr[1:-1]))[0] + 1
    if len(cand) == 0:
        return np.array([], dtype=np.int64)
    order = cand[np.argsort(env[cand])[::-1]]
    taken = np.zeros(len(env), dtype=bool)
    kept = []
    n = len(env)
    for idx in order:
        if taken[idx]:
            continue
        kept.append(int(idx))
        taken[max(0, idx - min_dist) : min(n, idx + min_dist + 1)] = True
    kept.sort()
    return np.array(kept, dtype=np.int64)


def detect_clicks_independent(x_i16: np.ndarray, sr: int, shift_ch1_s: float = 0.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    x = x_i16.astype(np.float32) / 32768.0
    if shift_ch1_s != 0.0:
        x = x.copy()
        x[:, 1] = np.roll(x[:, 1], int(round(shift_ch1_s * sr)))
    clip = (np.abs(x[:, 0]) >= 0.98) | (np.abs(x[:, 1]) >= 0.98)
    y = fft_bandpass(x, sr)
    step = max(1, sr // 96000)
    if step > 1:
        y = y[::step]
        pad = (-len(clip)) % step
        clip = np.any(np.pad(clip, (0, pad)).reshape(-1, step), axis=1)
        fs = sr / float(step)
    else:
        fs = float(sr)

    env = np.abs(y[:, 0])
    g_mad = float(np.median(env)) * 1.4826
    blk = int(round(4.0 * fs))
    thr = np.empty(len(env), dtype=np.float32)
    for s in range(0, len(env), blk):
        e = min(len(env), s + blk)
        lm = float(np.median(env[s:e])) * 1.4826
        thr[s:e] = max(10.0 * lm, 6.0 * g_mad, 1e-6)
    pks = nms_peaks(env, thr, int(round(0.025 * fs)))

    max_lag = int(round(0.0070 * fs))
    wp = int(round(0.0005 * fs))
    wq = int(round(0.0020 * fs))
    excl = int(round(0.00015 * fs))
    win_len = wp + wq
    n_cc = 2 * max_lag + 1
    fft_n = 1 << int(math.ceil(math.log2(n_cc + 2 * win_len)))

    ts, ls = [], []
    for pk in pks:
        a0, a1 = pk - wp, pk + wq
        b0, b1 = a0 - max_lag, a1 + max_lag
        if b0 < 0 or b1 > len(y):
            continue
        if np.any(clip[a0:a1]) or np.any(clip[b0:b1]):
            continue
        s0 = y[a0:a1, 0].astype(np.float64)
        s1 = y[b0:b1, 1].astype(np.float64)
        n0 = math.sqrt(float(np.sum(s0 * s0)))
        if n0 <= 1e-9:
            continue
        # FFT valid cross-correlation: cc[k] = sum_m s1[k+m] * s0[m]
        cc_full = np.fft.irfft(np.fft.rfft(s1, fft_n) * np.conj(np.fft.rfft(s0, fft_n)), fft_n)
        cc = cc_full[:n_cc]
        sq = s1 * s1
        cs = np.concatenate(([0.0], np.cumsum(sq)))
        e1 = cs[win_len:] - cs[:-win_len]
        ncc = cc / (n0 * np.sqrt(np.maximum(e1, 1e-18)))
        i_pk = int(np.argmax(ncc))
        v_pk = float(ncc[i_pk])
        if v_pk < 0.60:
            continue
        mask = np.ones(len(ncc), dtype=bool)
        mask[max(0, i_pk - excl) : min(len(ncc), i_pk + excl + 1)] = False
        if v_pk - float(np.max(ncc[mask])) < 0.08:
            continue
        off = 0.0
        if 0 < i_pk < len(ncc) - 1:
            d = ncc[i_pk - 1] - 2.0 * ncc[i_pk] + ncc[i_pk + 1]
            if abs(d) > 1e-12:
                off = max(-0.5, min(0.5, float(0.5 * (ncc[i_pk - 1] - ncc[i_pk + 1]) / d)))
        ts.append(pk / fs)
        ls.append((i_pk + off - max_lag) / fs * 1000.0)

    sec = int(round(fs))
    ns = len(y) // sec
    ndb = 20.0 * np.log10(np.maximum(np.percentile(np.abs(y[: ns * sec, 0]).reshape(ns, sec), 20.0, axis=1), 1e-8))
    return np.array(ts, dtype=np.float64), np.array(ls, dtype=np.float64), ndb


def cluster_tracks(ts: np.ndarray, ls: np.ndarray) -> list[dict]:
    trs: list[dict] = []
    for t, l in zip(ts, ls):
        pick = -1
        best = 0.300001
        for k, tr in enumerate(trs):
            if t - tr["t"][-1] > 12.0:
                continue
            med = statistics.median(tr["l"][-10:])
            diff = abs(l - med)
            if diff <= 0.30 and diff < best:
                best = diff
                pick = k
        if pick >= 0:
            trs[pick]["t"].append(float(t))
            trs[pick]["l"].append(float(l))
        else:
            trs.append({"t": [float(t)], "l": [float(l)]})
    out = []
    for tr in trs:
        if len(tr["t"]) >= 15 and (tr["t"][-1] - tr["t"][0]) >= 30.0:
            out.append({"t": np.array(tr["t"]), "l": np.array(tr["l"]), "med": float(statistics.median(tr["l"]))})
    out.sort(key=lambda r: (-len(r["t"]), r["med"]))
    return out


def echo_blocked(t1: np.ndarray, l1: np.ndarray, t2: np.ndarray, l2: np.ndarray) -> bool:
    if abs(float(np.median(l1)) - float(np.median(l2))) < 0.75:
        return True
    lo, hi = max(float(t1[0]), float(t2[0])), min(float(t1[-1]), float(t2[-1]))
    if hi - lo < 12.0:
        return True
    ep = lo
    while ep < hi:
        m1 = (t1 >= ep) & (t1 < ep + 5.0)
        m2 = (t2 >= ep) & (t2 < ep + 5.0)
        if np.any(m1) and np.any(m2) and abs(float(np.median(l1[m1])) - float(np.median(l2[m2]))) < 0.45:
            return True
        ep += 5.0
    # Histogram lock
    counts: dict[int, int] = {}
    for a in t1:
        for b in t2:
            dt = b - a
            if 0.005 <= abs(dt) <= 2.5:
                bi = int(math.floor((dt + 2.5) / 0.020))
                counts[bi] = counts.get(bi, 0) + 1
    if counts and max(counts.values()) >= 5 and max(counts.values()) / min(len(t1), len(t2)) >= 0.20:
        return True
    # Stretch check
    s1 = t1[(t1 >= lo - 2.5) & (t1 <= hi + 2.5)][:60]
    s2 = t2[(t2 >= lo - 2.5) & (t2 <= hi + 2.5)][:60]
    if len(s1) >= 4 and len(s2) >= 4:
        req = max(4, math.ceil(0.25 * min(len(s1), len(s2))))
        for a0 in s1:
            for b0 in s2:
                if not (0.005 <= abs(b0 - a0) <= 2.5):
                    continue
                for sc in np.linspace(0.98, 1.02, 11):
                    preds = b0 + sc * (s1 - a0)
                    # Count nearest within 3 ms
                    dmin = np.min(np.abs(preds[:, None] - s2[None, :]), axis=1)
                    if int(np.sum(dmin <= 0.003)) >= req:
                        return True
    return False


def build_windows(tA: np.ndarray, tB: np.ndarray, ndb: np.ndarray, dur: float, guard: float = 1.0) -> list[tuple[float, float, float, float, float]]:
    out = []
    t_max = dur - (guard + 12.0)
    if t_max < 12.0:
        return out
    t0s = np.arange(12.0, t_max + 1e-9, 2.0, dtype=np.float64)
    ae0 = np.searchsorted(tA, t0s - 12.0, side="left")
    aem = np.searchsorted(tA, t0s - 6.0, side="left")
    al1 = np.searchsorted(tA, t0s, side="left")
    be0 = np.searchsorted(tB, t0s - 12.0, side="left")
    bem = np.searchsorted(tB, t0s - 6.0, side="left")
    bl1 = np.searchsorted(tB, t0s, side="left")
    bp0 = np.searchsorted(tB, t0s + guard, side="left")
    bp1 = np.searchsorted(tB, t0s + guard + 6.0, side="left")
    nl = len(ndb)
    for k in range(len(t0s)):
        cAe = int(aem[k] - ae0[k])
        cAl = int(al1[k] - aem[k])
        cBe = int(bem[k] - be0[k])
        cBl = int(bl1[k] - bem[k])
        if cAe + cAl < 2 or cBe + cBl < 2:
            continue
        t0 = float(t0s[k])
        i0, im, i1 = max(0, int(round(t0 - 12))), max(0, int(round(t0 - 6))), min(nl, int(round(t0)))
        j0, j1 = min(nl, int(round(t0 + guard))), min(nl, int(round(t0 + guard + 6)))
        if i1 > im > i0 and j1 > j0:
            mp = float(np.median(ndb[i0:i1]))
            mq = float(np.median(ndb[j0:j1]))
            xp = float(np.max(ndb[j0:j1]))
            if xp - mp <= 6.0 and abs(mq - mp) <= 4.0:
                cBp = int(bp1[k] - bp0[k])
                nsl = float(np.median(ndb[im:i1]) - np.median(ndb[i0:im]))
                uA = math.log((cAl + 0.5) / 6.0) - math.log((cAe + 0.5) / 6.0)
                out.append((uA, math.log((cBe + 0.5) / 6.0), math.log((cBl + 0.5) / 6.0), math.log((cBp + 0.5) / 6.0), nsl))
    return out


def ols_pcorr(rows: list[tuple[float, float, float, float, float]]) -> float:
    if len(rows) < 10:
        return float("nan")
    A = np.array(rows, dtype=np.float64)
    u = A[:, 0]
    y = A[:, 3]
    Z = np.column_stack([np.ones(len(A)), A[:, 2], A[:, 1], A[:, 4]])
    # Normal equations via 4x4 Cholesky/pinv (fast & independent of lstsq)
    XtX_inv = np.linalg.pinv(Z.T @ Z)
    ru = u - Z @ (XtX_inv @ (Z.T @ u))
    ry = y - Z @ (XtX_inv @ (Z.T @ y))
    du = float(np.linalg.norm(ru))
    dy = float(np.linalg.norm(ry))
    if du < 1e-12 or dy < 1e-12:
        return float("nan")
    return float(np.dot(ru, ry) / (du * dy))


def verify_stats(pairs_jsonl: Path, summary_json: Path, n_shifts: int = 999, seed: int = 20261222) -> None:
    recs = [json.loads(line) for line in pairs_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    summ = json.loads(summary_json.read_text(encoding="utf-8"))
    for panel in ("P1_UNTOUCHED", "P2_DISJOINT_DENSE"):
        sub = [r for r in recs if r["panel"] == panel]
        ref = summ["panels"][panel]
        if not sub:
            print(f"[CHECK] {panel}: 0 records (ref n_dates={ref['n_dates']})")
            assert ref["n_dates"] == 0
            continue
        by_d: dict[str, list] = {}
        for r in sub:
            ws = build_windows(np.array(r["tA"]), np.array(r["tB"]), np.array(r["noise_db"]), float(r["dur_s"]))
            if ws:
                by_d.setdefault(r["date"], []).extend(ws)
        obs = {d: ols_pcorr(ws) for d, ws in sorted(by_d.items()) if not math.isnan(ols_pcorr(ws))}
        dates = sorted(obs.keys())
        tot_w = sum(len(by_d[d]) for d in dates)
        # Check LODO ridge via direct solve
        ms0, ms1 = [], []
        if len(dates) >= 2:
            for dt in dates:
                tr = [w for d in dates if d != dt for w in by_d[d]]
                te = by_d[dt]
                Tr = np.array(tr, dtype=np.float64)
                Te = np.array(te, dtype=np.float64)
                X0_tr = np.column_stack([np.ones(len(Tr)), Tr[:, 2], Tr[:, 1], Tr[:, 4]])
                X1_tr = np.column_stack([X0_tr, Tr[:, 0]])
                X0_te = np.column_stack([np.ones(len(Te)), Te[:, 2], Te[:, 1], Te[:, 4]])
                X1_te = np.column_stack([X0_te, Te[:, 0]])
                R0 = np.diag([0.0, 1.0, 1.0, 1.0])
                R1 = np.diag([0.0, 1.0, 1.0, 1.0, 1.0])
                w0 = np.linalg.solve(X0_tr.T @ X0_tr + R0, X0_tr.T @ Tr[:, 3])
                w1 = np.linalg.solve(X1_tr.T @ X1_tr + R1, X1_tr.T @ Tr[:, 3])
                ms0.append(float(np.mean((Te[:, 3] - X0_te @ w0) ** 2)))
                ms1.append(float(np.mean((Te[:, 3] - X1_te @ w1) ** 2)))
        # Circular-shift check (same seed, independent shift generation check)
        rng = np.random.default_rng(seed)
        smat = np.empty((n_shifts, len(sub)), dtype=np.float64)
        for j, r in enumerate(sub):
            hi = max(16.0, float(r["dur_s"]) - 15.0)
            smat[:, j] = rng.uniform(15.0, hi, size=n_shifts)
        sh_d: dict[str, list[float]] = {d: [] for d in dates}
        for si in range(n_shifts):
            bd: dict[str, list] = {}
            for j, r in enumerate(sub):
                tAs = np.sort(np.mod(np.array(r["tA"]) + smat[si, j], float(r["dur_s"])))
                ws = build_windows(tAs, np.array(r["tB"]), np.array(r["noise_db"]), float(r["dur_s"]))
                if ws:
                    bd.setdefault(r["date"], []).extend(ws)
            for d in dates:
                if d in bd:
                    rv = ols_pcorr(bd[d])
                    if not math.isnan(rv):
                        sh_d[d].append(rv)
        delta_r = float(np.mean([obs[d] - (float(np.mean(sh_d[d])) if sh_d[d] else 0.0) for d in dates]))
        # Reverse-time check
        r_obs: dict[str, float] = {}
        rbd: dict[str, list] = {}
        for r in sub:
            dur = float(r["dur_s"])
            ws = build_windows(np.sort(dur - np.array(r["tA"])), np.sort(dur - np.array(r["tB"])), np.array(r["noise_db"])[::-1], dur)
            if ws:
                rbd.setdefault(r["date"], []).extend(ws)
        for d, ws in rbd.items():
            rv = ols_pcorr(ws)
            if not math.isnan(rv):
                r_obs[d] = rv
        rsh_d: dict[str, list[float]] = {d: [] for d in r_obs}
        for si in range(n_shifts):
            bd = {}
            for j, r in enumerate(sub):
                dur = float(r["dur_s"])
                tAs = np.sort(np.mod((dur - np.array(r["tA"])) + smat[si, j], dur))
                ws = build_windows(tAs, np.sort(dur - np.array(r["tB"])), np.array(r["noise_db"])[::-1], dur)
                if ws:
                    bd.setdefault(r["date"], []).extend(ws)
            for d in r_obs:
                if d in bd:
                    rv = ols_pcorr(bd[d])
                    if not math.isnan(rv):
                        rsh_d[d].append(rv)
        common = [d for d in dates if d in r_obs]
        delta_rev = float(np.mean([r_obs[d] - (float(np.mean(rsh_d[d])) if rsh_d[d] else 0.0) for d in common])) if common else float("nan")
        r_obs_m = float(np.mean([obs[d] for d in dates]))
        gain = float(np.mean(ms0) - np.mean(ms1)) if ms0 else float("nan")
        print(
            f"[CHECK] {panel}: dates={len(dates)} (ref {ref['n_dates']}), win={tot_w} (ref {ref['n_windows']}), "
            f"r_obs={r_obs_m:+.6f} (ref {ref['r_obs_mean']:+.6f}), "
            f"Δ_r={delta_r:+.6f} (ref {ref['delta_r']:+.6f}), "
            f"LODO_gain={gain:+.6f} (ref {ref['lodo_mse_gain']:+.6f}), "
            f"Δ_rev={delta_rev:+.6f} (ref {ref['delta_r_rev']:+.6f})"
        )
        assert len(dates) == ref["n_dates"]
        assert tot_w == ref["n_windows"]
        # pairs_compact.jsonl rounds noise_db to 3 decimals and click times to 5 decimals
        tol = 1e-4
        assert abs(r_obs_m - ref["r_obs_mean"]) < tol
        assert abs(delta_r - ref["delta_r"]) < tol
        if ms0:
            assert abs(gain - ref["lodo_mse_gain"]) < tol
        if common and ref["delta_r_rev"] is not None:
            assert abs(delta_rev - ref["delta_r_rev"]) < tol
    print("[CHECK] ALL STATISTICAL REPLAYS MATCH TO < 1e-4 (JSONL rounding tolerance).")


def check_raw_subset(manifest_path: Path, ref_stats_tsv: Path, max_files: int = 8) -> None:
    """Stream a deterministic subset (every 8th file) through the completely independent FFT detector."""
    ff = _ffmpeg()
    rows = list(csv.DictReader(manifest_path.open("r", encoding="utf-8"), delimiter="\t"))
    refs = {r["file"]: r for r in csv.DictReader(ref_stats_tsv.open("r", encoding="utf-8"), delimiter="\t")}
    pick = rows[:: max(1, len(rows) // max_files)][:max_files]
    print(f"[CHECK] Independent FFT-detector audit on {len(pick)} streamed files:")
    with tempfile.TemporaryDirectory(prefix="g05_chk_") as td:
        p = Path(td) / "chk.flac"
        for m in pick:
            fn = m["object"].split("/")[-1]
            url = f"https://storage.googleapis.com/noaa-passive-bioacoustic/{urllib.parse.quote(m['object'])}"
            with urllib.request.urlopen(url, timeout=120) as r, p.open("wb") as f:
                shutil.copyfileobj(r, f, length=1024 * 1024)
            sha = hashlib.sha256(p.read_bytes()).hexdigest()
            assert sha == refs[fn]["sha256"], f"SHA mismatch on {fn}"
            x, sr = _decode(p, ff)
            p.unlink(missing_ok=True)
            ts, ls, ndb = detect_clicks_independent(x, sr, 0.0)
            trs = cluster_tracks(ts, ls)
            npairs = 0
            for i in range(len(trs)):
                for j in range(i + 1, len(trs)):
                    if not echo_blocked(trs[i]["t"], trs[i]["l"], trs[j]["t"], trs[j]["l"]):
                        npairs += 2
            tsd, lsd, _ = detect_clicks_independent(x, sr, 1.037)
            trsd = cluster_tracks(tsd, lsd)
            print(
                f"  {fn}: sha=OK | clicks={len(ts)} (ref {refs[fn]['clicks_real']}), "
                f"tracks={len(trs)} (ref {refs[fn]['tracks_real']}), "
                f"pairs={npairs} (ref {refs[fn]['ordered_pairs']}), "
                f"decoy={len(tsd)}/{len(trsd)} (ref {refs[fn]['clicks_decoy']}/{refs[fn]['tracks_decoy']})"
            )


def selftest() -> None:
    rng = np.random.default_rng(7)
    sr = 96000
    dur = 120.0
    x = rng.normal(0.0, 0.002, size=(int(sr * dur), 2)).astype(np.float32)
    t = np.arange(int(0.0025 * sr)) / sr
    clk = (0.25 * np.exp(-((t - 0.0005) / 0.00025) ** 2) * np.sin(2 * np.pi * 8000.0 * t)).astype(np.float32)
    for lag, offset, step_s in ((0.002, 0.5, 0.77), (-0.0025, 0.9, 0.89)):
        for tk in np.arange(offset, dur - 0.5, step_s):
            i0 = int(tk * sr)
            i1 = int((tk + lag) * sr)
            if i1 >= 0 and max(i0, i1) + len(clk) < len(x):
                x[i0 : i0 + len(clk), 0] += clk
                x[i1 : i1 + len(clk), 1] += clk
    xi = np.clip(x * 32767.0, -32767, 32767).astype(np.int16)
    ts, ls, _ = detect_clicks_independent(xi, sr, 0.0)
    trs = cluster_tracks(ts, ls)
    tsd, lsd, _ = detect_clicks_independent(xi, sr, 1.037)
    print(f"[CHECK SELFTEST] clicks={len(ts)} tracks={len(trs)} lags={[round(r['med'],3) for r in trs]} decoy={len(tsd)}")
    assert len(trs) == 2 and not echo_blocked(trs[0]["t"], trs[0]["l"], trs[1]["t"], trs[1]["l"])
    print("[CHECK SELFTEST] PASSED.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--verify-stats", type=Path)
    ap.add_argument("--compare-summary", type=Path)
    ap.add_argument("--check-raw", type=Path)
    ap.add_argument("--ref-stats", type=Path)
    ap.add_argument("--max-files", type=int, default=8)
    args = ap.parse_args()
    if args.selftest:
        selftest()
    if args.verify_stats and args.compare_summary:
        verify_stats(args.verify_stats, args.compare_summary)
    if args.check_raw and args.ref_stats:
        check_raw_subset(args.check_raw, args.ref_stats, args.max_files)


if __name__ == "__main__":
    main()
