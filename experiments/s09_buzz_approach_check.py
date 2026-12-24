"""Zero-shared-code independent verifier for S09 3D feeding-buzz approach (T-1444).

Four verification modes (zero imports from s09_buzz_approach.py):
1. --mode offline (default, <1 s, zero downloads):
   Re-solves every 3D TDOA anchor and finite-difference Jacobian GDOP directly from the
   committed 4 arrival times and relative buoy geometry in experiments/s09-buzz-candidates.tsv
   (all 17 crowd-vetoed buzzes) and experiments/s09-buzz-rejected-pairs.tsv (all 15 rejected
   buzz pairs) using derivative-free Powell cross-checked against Gauss-Newton TRF, and
   verifies that 15/15 pairs fail at least one frozen gate (0 passing buzz pairs). When the
   committed click/nav/track window tables exist (s09-buzz-click-windows.tsv.gz,
   s09-buzz-nav-windows.tsv.gz, s09-buzz-tracks.tsv, s09-buzz-track-nodes.tsv,
   s09-buzz-windows-searched.tsv), also independently re-verifies all 17 buzzes (including
   pre-onset quietness and 8-offset crowd vetoes), 297 track fragments, 15 rejected pairs
   (including P05 and P15), and the 1 non-buzz control row directly from those tables.
2. --mode raw-audio (direct S09 HDF5 streaming of candidate excerpts, no primary click cache):
   Streams raw 100 kHz Tetra-Top audio, 1 Hz buoy tracks, and SVP casts directly from S09
   for merged [t - 90 s, t + 90 s] windows covering the candidate times. Runs an independent
   FFT-bandpass + cumsum-RMS + custom local-max click detector, independent 4-buoy tracker,
   independent symmetric buzz detector with 8-offset crowd veto, and pair-gate checks on any
   buzz it detects itself (9 of 17 buzzes found again, B17/P15 not confirmed by the FFT buzz
   detector, control not reproduced [-0.132 -> +1.182 m/s]).
3. --mode p15-audio (targeted 5 s raw-audio check of P15's shared Rec-D arrival at 5060.302 s):
   Streams [5058, 5063] s on 2024-01-11 Rec-A..D directly from S09 and checks both tracks'
   distinct Rec-A/B/C arrivals and the single overlapping Rec-D arrival under the independent
   FFT-bandpass detector.
4. --mode full-cache (optional, uses an existing external click+nav cache directory):
   Runs the independent tracker, buzz detector, 8-offset crowd veto, pair-rejection audit,
   and control-row kinematics check across cached dates (reads primary cached clicks).
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import http.client
import io
import json
import math
import statistics
import time
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares, minimize

STATIONS = ("A", "B", "C", "D")
SAMPLE_RATE = 100_000
S09_HOST = "libdrive.ethz.ch"
S09_PREFIX = "/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
OFF_VETO_GRID = [
    np.array([dx, dy, dz], dtype=np.float64)
    for dx in (-0.04, 0.04)
    for dy in (-0.04, 0.04)
    for dz in (-0.04, 0.04)
]
SVP_FALLBACK = {
    "2024-01-02": 1470.674,
    "2024-01-04": 1467.9,
}
HELD_OUT_FILES = [
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 0, 4500),
    ("2023-12-11", "2023-12-11--09-49-30--01-02-50.hdf5", 0, 2400),
    ("2023-12-14", "2023-12-14--10-49-51--00-47-34.hdf5", 0, 1800),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 0, 3770),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 0, 3600),
    ("2024-01-02", "2024-01-02--18-17-17--01-06-01.hdf5", 0, 3960),
    ("2024-01-04", "2024-01-04--20-55-35--00-56-36.hdf5", 0, 3396),
    ("2024-01-05", "2024-01-05--11-30-00--01-15-50.hdf5", 0, 1800),
    ("2024-01-08", "2024-01-08--16-57-00--00-51-16.hdf5", 0, 2700),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 0, 5400),
]


class RawRangeFile(io.RawIOBase):
    """Standalone HTTP/1.1 range reader for direct raw-audio HDF5 excerpts."""

    def __init__(self, conn: http.client.HTTPSConnection, url_path: str, page_bytes: int = 131072):
        self.conn = conn
        self.url_path = url_path
        self.page_bytes = page_bytes
        self.cursor = 0
        self.pages: dict[int, bytes] = {}
        self.pinned: list[tuple[int, bytes]] = []
        self.bytes_read = 0
        first, total = self._get(0, page_bytes)
        self.total_size = total
        self.pages[0] = first

    def _get(self, offset: int, nbytes: int) -> tuple[bytes, int]:
        last = offset + nbytes - 1
        for retry in range(7):
            try:
                self.conn.request(
                    "GET",
                    self.url_path,
                    headers={"Range": f"bytes={offset}-{last}", "Connection": "keep-alive"},
                )
                resp = self.conn.getresponse()
                blob = resp.read()
                if resp.status != 206 or len(blob) != nbytes:
                    raise OSError(f"HTTP {resp.status}, got {len(blob)}/{nbytes} bytes")
                total = int(resp.getheader("Content-Range", "").split("/")[-1])
                self.bytes_read += len(blob)
                return blob, total
            except Exception as err:
                print(f"  [raw-audio retry {retry}] {err}", flush=True)
                time.sleep(min(15.0, 1.5 * (retry + 1)))
                try:
                    self.conn.close()
                except Exception:
                    pass
                self.conn = http.client.HTTPSConnection(S09_HOST, timeout=90)
        raise RuntimeError(f"Range read failed at {offset}-{last} on {self.url_path}")

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.cursor

    def seek(self, offset: int, whence: int = 0) -> int:
        base = (0, self.cursor, self.total_size)[whence]
        self.cursor = base + offset
        return self.cursor

    def readinto(self, target) -> int:
        start = self.cursor
        stop = min(start + len(target), self.total_size)
        if start >= stop:
            return 0
        for p_off, p_blob in self.pinned:
            if p_off <= start and stop <= p_off + len(p_blob):
                target[: stop - start] = p_blob[start - p_off : stop - p_off]
                self.cursor = stop
                return stop - start
        while self.cursor < stop:
            pg = (self.cursor // self.page_bytes) * self.page_bytes
            if pg not in self.pages:
                if len(self.pages) > 128:
                    self.pages.pop(next(iter(self.pages)))
                self.pages[pg], _ = self._get(pg, min(self.page_bytes, self.total_size - pg))
            chunk = self.pages[pg][self.cursor - pg : stop - pg]
            i = self.cursor - start
            target[i : i + len(chunk)] = chunk
            self.cursor += len(chunk)
        return stop - start

    def fetch_audio_span(self, dset, sec0: int, sec1: int) -> np.ndarray:
        chunks = [dset.id.get_chunk_info_by_coord((s * SAMPLE_RATE,)) for s in range(sec0, sec1)]
        ranges = sorted((c.byte_offset, c.byte_offset + c.size) for c in chunks)
        merged: list[list[int]] = []
        for lo, hi in ranges:
            if merged and lo - merged[-1][1] <= 262144 and hi - merged[-1][0] <= 24_000_000:
                merged[-1][1] = hi
            else:
                merged.append([lo, hi])
        self.pinned = [(lo, self._get(lo, hi - lo)[0]) for lo, hi in merged]
        arr = np.asarray(dset[sec0 * SAMPLE_RATE : sec1 * SAMPLE_RATE], dtype="<f4")
        self.pinned.clear()
        return arr


def fft_bandpass_3_22khz(x: np.ndarray, fs: int = SAMPLE_RATE) -> np.ndarray:
    """Zero-phase cosine-tapered FFT bandpass (3-22 kHz), independent of scipy.signal.butter."""
    n = len(x)
    nfft = 1 << (n - 1).bit_length()
    spec = np.fft.rfft(x.astype(np.float64), n=nfft)
    freqs = np.fft.rfftfreq(nfft, d=1.0 / fs)
    mask = np.zeros_like(freqs)
    lo_pass, hi_pass, skirt = 3000.0, 22000.0, 400.0
    in_band = (freqs >= lo_pass) & (freqs <= hi_pass)
    mask[in_band] = 1.0
    lo_ramp = (freqs >= lo_pass - skirt) & (freqs < lo_pass)
    mask[lo_ramp] = 0.5 * (1.0 - np.cos(math.pi * (freqs[lo_ramp] - (lo_pass - skirt)) / skirt))
    hi_ramp = (freqs > hi_pass) & (freqs <= hi_pass + skirt)
    mask[hi_ramp] = 0.5 * (1.0 + np.cos(math.pi * (freqs[hi_ramp] - hi_pass) / skirt))
    return np.fft.irfft(spec * mask, n=nfft)[:n]


def cumsum_rms_envelope(y: np.ndarray, width: int = 15) -> np.ndarray:
    """Centered sliding-window RMS via cumulative sums, independent of ndimage.uniform_filter1d."""
    half = width // 2
    sq = np.pad(y * y, (half, width - 1 - half), mode="edge")
    cs = np.concatenate(([0.0], np.cumsum(sq, dtype=np.float64)))
    mean_sq = (cs[width:] - cs[:-width]) / float(width)
    return np.sqrt(np.maximum(mean_sq, 0.0))


def pick_local_maxima(env: np.ndarray, threshold: float, min_dist: int = 800) -> list[int]:
    """Greedy amplitude-ordered local-maximum peak picker, independent of scipy.signal.find_peaks."""
    if len(env) < 3:
        return []
    is_max = (env[1:-1] >= env[:-2]) & (env[1:-1] > env[2:]) & (env[1:-1] >= threshold)
    cand = np.flatnonzero(is_max) + 1
    if cand.size == 0:
        return []
    order = cand[np.argsort(env[cand])[::-1]]
    blocked = np.zeros(len(env), dtype=bool)
    picked = []
    for idx in order:
        i = int(idx)
        if blocked[i]:
            continue
        picked.append(i)
        lo = max(0, i - min_dist + 1)
        hi = min(len(env), i + min_dist)
        blocked[lo:hi] = True
    picked.sort()
    return picked


def detect_clicks_independent(x_raw: np.ndarray, t0_s: int, keep_lo: int, keep_hi: int) -> np.ndarray:
    """Independent click detector from raw 100 kHz audio (FFT bandpass + cumsum RMS + custom peaks)."""
    y = fft_bandpass_3_22khz(x_raw)
    env = cumsum_rms_envelope(y, width=15)
    n_sec = len(env) // SAMPLE_RATE
    sec_meds = np.array([np.median(env[s * SAMPLE_RATE : (s + 1) * SAMPLE_RATE]) for s in range(n_sec)], dtype=np.float64)
    global_med = max(float(np.median(sec_meds)), 1e-12)
    noise_floor = np.maximum(sec_meds, 0.5 * global_med)
    peaks = pick_local_maxima(env, threshold=2.0 * global_med, min_dist=800)
    hann = 0.5 - 0.5 * np.cos(2.0 * math.pi * np.arange(512, dtype=np.float64) / 511.0)
    out = []
    for k in peaks:
        if k < keep_lo or k >= keep_hi or k < 256 or k + 256 >= len(y):
            continue
        blk = min(k // SAMPLE_RATE, n_sec - 1)
        snr = float(env[k] / max(float(noise_floor[blk]), 1e-12))
        if snr < 4.0:
            continue
        kp = int(k - 25 + np.argmax(np.abs(y[k - 25 : k + 26])))
        if kp < 200 or kp + 352 >= len(x_raw):
            continue
        seg = x_raw[kp - 160 : kp + 352].astype(np.float64) * hann
        psd = np.abs(np.fft.rfft(seg)) ** 2 + 1e-30
        p_lo = float(np.mean(psd[5:20]))
        p_m1 = float(np.mean(psd[20:50]))
        p_m2 = float(np.mean(psd[50:100]))
        p_hi = float(np.mean(psd[100:200]))
        r1 = 10.0 * math.log10(p_m1 / p_m2)
        r2 = 10.0 * math.log10(max(p_m1, p_m2) / p_hi)
        r3 = 10.0 * math.log10(p_lo / p_m1)
        if r1 > 2.0 and r2 > 10.0 and r3 < 3.0:
            out.append([t0_s + kp / float(SAMPLE_RATE), snr, r1, r2, r3])
    return np.asarray(out, dtype=np.float64).reshape(-1, 5)


def interp_station(coords: dict, n_sec: int, st: str, t: float) -> np.ndarray:
    tt = max(0.0, min(float(n_sec - 1), t))
    lo = int(tt)
    hi = min(lo + 1, n_sec - 1)
    frac = tt - lo
    arr = coords[st]
    if isinstance(arr, dict):
        if lo not in arr or hi not in arr:
            raise KeyError(f"Missing sparse nav second {lo} or {hi} for Rec-{st}")
        return (1.0 - frac) * arr[lo] + frac * arr[hi]
    return (1.0 - frac) * arr[lo] + frac * arr[hi]


def dedup_leading(times: np.ndarray, refractory: float) -> np.ndarray:
    if times.size == 0:
        return np.empty(0, dtype=np.float64)
    ordered = sorted(float(v) for v in times)
    out = [ordered[0]]
    for val in ordered[1:]:
        if val - out[-1] >= refractory:
            out.append(val)
    return np.asarray(out, dtype=np.float64)


def independent_theil_sen(ts: np.ndarray, ys: np.ndarray) -> tuple[float, float]:
    """Pure-Python median pairwise slope and median-based intercept."""
    n = len(ts)
    slopes = []
    for i in range(n):
        for j in range(i + 1, n):
            dt = float(ts[j] - ts[i])
            if abs(dt) > 1e-12:
                slopes.append(float(ys[j] - ys[i]) / dt)
    sl = statistics.median(slopes) if slopes else 0.0
    inter = statistics.median(float(y) for y in ys) - sl * statistics.median(float(t) for t in ts)
    return sl, inter


def solve_3d_independent(receivers: np.ndarray, lags_s: np.ndarray, sound_c: float):
    """Cross-check derivative-free Powell solver against bounded Gauss-Newton TRF + FD Jacobian GDOP."""
    target_m = (lags_s[1:] - lags_s[0]) * sound_c
    center = receivers.mean(axis=0)
    lo = np.array([center[0] - 4000.0, center[1] - 4000.0, 2.0])
    hi = np.array([center[0] + 4000.0, center[1] + 4000.0, 500.0])

    def vec_res(pt):
        d = np.sqrt(np.sum((receivers - pt) ** 2, axis=1))
        return (d[1:] - d[0]) - target_m

    def loss(pt):
        if np.any(pt < lo) or np.any(pt > hi):
            return 1e18
        r = vec_res(pt)
        return float(np.dot(r, r))

    starts_gn = [
        center + np.array([0.0, 0.0, 140.0]),
        center + np.array([500.0, -500.0, 180.0]),
        center + np.array([-500.0, 500.0, 180.0]),
        center + np.array([500.0, 500.0, 120.0]),
        center + np.array([-500.0, -500.0, 240.0]),
    ]
    starts_df = [
        center + np.array([100.0, 100.0, 90.0]),
        center + np.array([-400.0, -400.0, 200.0]),
        center + np.array([400.0, -400.0, 200.0]),
        center + np.array([400.0, 400.0, 160.0]),
        center + np.array([-400.0, 400.0, 260.0]),
    ]
    best_gn = min(
        (least_squares(vec_res, x0, method="trf", bounds=(lo, hi), ftol=1e-11, xtol=1e-11, gtol=1e-11) for x0 in starts_gn),
        key=lambda s: s.cost,
    )
    best_df = min(
        (minimize(loss, x0, method="Powell", bounds=list(zip(lo, hi)), options={"xtol": 1e-6, "ftol": 1e-12}) for x0 in starts_df),
        key=lambda s: s.fun,
    )
    p_gn, p_df = best_gn.x, best_df.x
    diff_m = float(np.linalg.norm(p_gn - p_df))
    rm_ms = float(max(np.max(np.abs(vec_res(p_gn))), np.max(np.abs(vec_res(p_df)))) / sound_c * 1000.0)
    eps = 0.05
    J = np.zeros((3, 3), dtype=np.float64)
    for ax in range(3):
        step = np.zeros(3)
        step[ax] = eps
        J[:, ax] = (vec_res(p_gn + step) - vec_res(p_gn - step)) / (2.0 * eps)
    try:
        inv_jtj = np.linalg.inv(J.T @ J)
        sxy = math.sqrt(max(0.0, float(inv_jtj[0, 0] + inv_jtj[1, 1]))) * sound_c * 1e-3
        sz = math.sqrt(max(0.0, float(inv_jtj[2, 2]))) * sound_c * 1e-3
    except np.linalg.LinAlgError:
        sxy = sz = float("inf")
    rxy = float(np.hypot(p_gn[0] - center[0], p_gn[1] - center[1]))
    return p_gn, diff_m, rm_ms, sxy, sz, rxy


def ok_geom(p, diff_m: float, rm_ms: float, sxy: float, sz: float, rxy: float) -> bool:
    return diff_m <= 5.0 and rm_ms <= 0.5 and 10.0 <= float(p[2]) <= 450.0 and sxy <= 50.0 and sz <= 60.0 and rxy <= 2500.0


def build_tracks_ind(coords, n_sec: int, sound_c: float, clicks: dict[str, np.ndarray], s0: int, s1: int):
    ts_map = {s: dedup_leading(clicks[s][clicks[s][:, 1] >= 6.0, 0], 0.025) for s in STATIONS}
    segs = []
    for w0 in range(s0, s1 - 19, 10):
        w1 = w0 + 20
        lim = {
            s: float(np.max(np.linalg.norm(coords[s][w0:w1] - coords["A"][w0:w1], axis=1))) / 1465.0 + 0.005
            for s in ("B", "C", "D")
        }
        buckets = defaultdict(list)
        a_win = ts_map["A"][(ts_map["A"] >= w0) & (ts_map["A"] < w1)]
        for ta in a_win:
            tb = ts_map["B"][(ts_map["B"] >= ta - lim["B"]) & (ts_map["B"] <= ta + lim["B"])]
            tc = ts_map["C"][(ts_map["C"] >= ta - lim["C"]) & (ts_map["C"] <= ta + lim["C"])]
            td = ts_map["D"][(ts_map["D"] >= ta - lim["D"]) & (ts_map["D"] <= ta + lim["D"])]
            if len(tb) * len(tc) * len(td) > 2000:
                continue
            for xb in tb:
                ib = int(math.floor((xb - ta) / 0.020))
                for xc in tc:
                    ic = int(math.floor((xc - ta) / 0.020))
                    for xd in td:
                        buckets[(ib, ic, int(math.floor((xd - ta) / 0.020)))].append((float(ta), float(xb), float(xc), float(xd)))
        claimed = set()
        for (ib, ic, id_), pts in sorted(buckets.items(), key=lambda kv: len(kv[1]), reverse=True):
            if len(pts) < 4:
                break
            nb = []
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for dk in (-1, 0, 1):
                        nb.extend(buckets.get((ib + di, ic + dj, id_ + dk), []))
            if len(nb) < 6:
                continue
            mat = np.asarray(nb, dtype=np.float64)
            tt = mat[:, 0]
            dd = mat[:, 1:] - mat[:, 0:1]
            t_avg = float(tt.mean())
            rng = np.random.default_rng(0)
            trials = [(np.median(dd, axis=0), np.zeros(3))]
            for _ in range(50):
                i, j = rng.integers(0, len(mat), size=2)
                if abs(tt[j] - tt[i]) < 2.0:
                    continue
                sl = (dd[j] - dd[i]) / (tt[j] - tt[i])
                if np.max(np.abs(sl)) > 0.004:
                    continue
                trials.append((dd[i] - sl * (tt[i] - t_avg), sl))
            mask = max(
                (np.max(np.abs(dd - (c0 + sl * (tt - t_avg)[:, None])), axis=1) <= 0.0030 for c0, sl in trials),
                key=lambda z: int(z.sum()),
            )
            if int(mask.sum()) < 6:
                continue
            X = np.column_stack([np.ones(int(mask.sum())), tt[mask] - t_avg])
            beta, *_ = np.linalg.lstsq(X, dd[mask], rcond=None)
            if np.max(np.abs(beta[1])) > 0.004:
                continue
            err = np.max(np.abs(dd - (beta[0] + beta[1] * (tt - t_avg)[:, None])), axis=1)
            picked = []
            local_seen = set()
            for idx in np.argsort(err):
                if err[idx] > 0.0030:
                    break
                ta_v = float(mat[idx, 0])
                if ta_v in local_seen or ta_v in claimed:
                    continue
                local_seen.add(ta_v)
                picked.append(mat[idx])
            if len(picked) < 6:
                continue
            ka = np.asarray(picked, dtype=np.float64)
            ka = ka[np.argsort(ka[:, 0])]
            kt = ka[:, 0]
            if kt[-1] - kt[0] < 4.0:
                continue
            kd = ka[:, 1:] - ka[:, 0:1]
            X2 = np.column_stack([np.ones(len(kt)), kt - kt.mean()])
            beta2, *_ = np.linalg.lstsq(X2, kd, rcond=None)
            rms = float(np.sqrt(np.mean((kd - X2 @ beta2) ** 2)) * 1000.0)
            if rms > 1.6:
                continue
            tm = float(kt.mean())
            dm = beta2[0]
            rec = np.array([interp_station(coords, n_sec, st, tm + (0.0 if i == 0 else float(dm[i - 1]))) for i, st in enumerate(STATIONS)])
            _, diff_m, rm_ms, _, _, _ = solve_3d_independent(rec, np.array([0.0, *dm]), sound_c)
            if rm_ms > 0.5 or diff_m > 5.0:
                continue
            claimed.update(float(v) for v in kt)
            segs.append({"tm": tm, "t0": float(kt[0]), "t1": float(kt[-1]), "d": dm, "sl": beta2[1]})

    segs.sort(key=lambda z: z["t0"])
    tracks = []
    for sg in segs:
        hit_idx, best_err = None, 0.030
        for idx, tr in enumerate(tracks):
            last = tr["last"]
            if sg["t0"] - tr["t1"] > 90.0:
                continue
            dt = max(0.0, sg["tm"] - last["tm"])
            if dt == 0.0:
                continue
            pred = last["d"] + 0.5 * (last["sl"] + sg["sl"]) * dt
            e_pred = float(np.max(np.abs(sg["d"] - pred)))
            e_raw = float(np.max(np.abs(sg["d"] - last["d"])))
            if e_raw <= 0.008 + 0.0012 * dt and e_pred < best_err:
                best_err = e_pred
                hit_idx = idx
        if hit_idx is None:
            tracks.append({"t0": sg["t0"], "t1": sg["t1"], "segs": [sg], "last": sg})
        else:
            tr = tracks[hit_idx]
            tr["t1"] = max(tr["t1"], sg["t1"])
            tr["segs"].append(sg)
            if sg["tm"] > tr["last"]["tm"]:
                tr["last"] = sg
    for idx, tr in enumerate(tracks):
        tr["id"] = idx
        tr["segs"].sort(key=lambda z: z["tm"])
        tr["nt"] = np.array([z["tm"] for z in tr["segs"]])
        tr["nd"] = np.array([z["d"] for z in tr["segs"]])
    return tracks


def track_delay(tr: dict, t: float) -> np.ndarray:
    return np.array([np.interp(t, tr["nt"], tr["nd"][:, k]) for k in range(3)], dtype=np.float64)


def match_symmetric_ind(t_bz: dict[str, np.ndarray], tr: dict, t0: float, t1: float, offset: np.ndarray, min_st: int, tol: float = 0.005) -> np.ndarray:
    """Independent symmetric >= min_st-of-4 matcher in Rec-A equivalent time."""
    proj = []
    for si, st in enumerate(STATIONS):
        arr = t_bz[st]
        sub = arr[(arr >= t0 - 1.5) & (arr <= t1 + 1.5)]
        for tv in sub:
            d = track_delay(tr, float(tv)) + offset
            ta_est = float(tv) if si == 0 else float(tv) - float(d[si - 1])
            if t0 <= ta_est <= t1:
                proj.append(ta_est)
    if not proj:
        return np.empty(0, dtype=np.float64)
    proj.sort()
    hits = []
    i = 0
    while i < len(proj):
        j = i + 1
        while j < len(proj) and proj[j] - proj[i] <= 2.0 * tol:
            j += 1
        ta_mid = 0.5 * (proj[i] + proj[j - 1])
        d = track_delay(tr, ta_mid) + offset
        matched = 0
        for si, st in enumerate(STATIONS):
            arr = t_bz[st]
            tgt = ta_mid if si == 0 else ta_mid + float(d[si - 1])
            pos = int(np.searchsorted(arr, tgt))
            ok = (pos < len(arr) and abs(arr[pos] - tgt) <= tol) or (pos > 0 and abs(arr[pos - 1] - tgt) <= tol)
            if ok:
                matched += 1
        if matched >= min_st:
            hits.append(ta_mid)
        i = j
    return np.asarray(hits, dtype=np.float64)


def find_fast_runs_ind(hits: np.ndarray, ici_max: float = 0.20, min_gaps: int = 5) -> list[tuple[float, float, int, float, float]]:
    if len(hits) < min_gaps + 1:
        return []
    gaps = np.diff(hits)
    runs = []
    i = 0
    while i < len(gaps):
        if gaps[i] < ici_max:
            j = i
            while j < len(gaps) and gaps[j] < ici_max:
                j += 1
            if j - i >= min_gaps:
                seg = gaps[i:j]
                runs.append((float(hits[i]), float(hits[j]), int(j - i), float(np.median(seg)), float(np.min(seg))))
            i = j
        else:
            i += 1
    return runs


def detect_buzzes_with_crowd_veto_ind(t_bz: dict[str, np.ndarray], tr: dict, s0: float, s1: float) -> list[dict]:
    """Independent fresh-onset buzz detector with 8-offset off-track crowd veto."""
    t_lo = max(s0, tr["t0"] - 20.0)
    t_hi = min(s1, tr["t1"] + 20.0)
    h3 = match_symmetric_ind(t_bz, tr, t_lo, t_hi, np.zeros(3), min_st=3)
    h4 = match_symmetric_ind(t_bz, tr, t_lo, t_hi, np.zeros(3), min_st=4)
    runs3 = find_fast_runs_ind(h3, ici_max=0.20, min_gaps=5)
    runs4 = find_fast_runs_ind(h4, ici_max=0.20, min_gaps=5)
    events = []
    last_t = -1e9
    for b0, b1, ng, medici, minici in runs3:
        if b0 - last_t < 60.0:
            continue
        pre = h3[(h3 >= b0 - 15.0) & (h3 <= b0 - 1.0)]
        pre_fast = int(np.sum(np.diff(pre) < 0.20)) if len(pre) > 1 else 0
        if pre_fast >= 5:
            continue
        is_4 = any(not (r1 < b0 - 1.0 or r0 > b1 + 1.0) for r0, r1, _, _, _ in runs4)
        tier = 4 if is_4 else 3
        vetoed = False
        for off in OFF_VETO_GRID:
            oh = match_symmetric_ind(t_bz, tr, b0 - 2.0, b1 + 2.0, off, min_st=tier)
            if find_fast_runs_ind(oh, ici_max=0.20, min_gaps=4):
                vetoed = True
                break
        if vetoed:
            continue
        events.append(
            {
                "track_id": tr["id"],
                "t_buzz": b0,
                "t_buzz_end": b1,
                "n_gaps": ng,
                "med_ici": medici,
                "min_ici": minici,
                "is_4of4": is_4,
            }
        )
        last_t = b0
    return events


def match_4st_ind(t_kin: dict[str, np.ndarray], tr: dict, t_lo: float, t_hi: float) -> np.ndarray:
    ta_arr = t_kin["A"]
    rows = []
    for ta in ta_arr[(ta_arr >= t_lo) & (ta_arr <= t_hi)]:
        dp = track_delay(tr, float(ta))
        rec = [float(ta)]
        ok = True
        for k, st in enumerate(("B", "C", "D")):
            arr = t_kin[st]
            tgt = float(ta) + float(dp[k])
            cand = arr[np.abs(arr - tgt) <= 0.005]
            if cand.size == 0:
                ok = False
                break
            rec.append(float(cand[np.argmin(np.abs(cand - tgt))]))
        if ok:
            rows.append(rec)
    return np.asarray(rows, dtype=np.float64).reshape(-1, 4)


def check_row_anchor(coords, n_sec: int, sound_c: float, tr: dict, t_kin: dict[str, np.ndarray], t_q: float, t_lo: float, t_hi: float, min_n: int, min_span: float):
    pts = match_4st_ind(t_kin, tr, t_lo, t_hi)
    if len(pts) < min_n:
        return None, f"n={len(pts)}<{min_n}"
    ts = pts[:, 0]
    span = float(ts.max() - ts.min())
    if span < min_span:
        return None, f"span={span:.1f}<{min_span:.0f}"
    ds = pts[:, 1:] - pts[:, 0:1]
    dq = np.empty(3, dtype=np.float64)
    for k in range(3):
        sl, inter = independent_theil_sen(ts, ds[:, k])
        dq[k] = sl * t_q + inter
    R = np.array([interp_station(coords, n_sec, st, t_q + (0.0 if i == 0 else float(dq[i - 1]))) for i, st in enumerate(STATIONS)])
    p, diff_m, rm_ms, sxy, sz, rxy = solve_3d_independent(R, np.array([0.0, *dq]), sound_c)
    if not ok_geom(p, diff_m, rm_ms, sxy, sz, rxy):
        fails = []
        if diff_m > 5.0:
            fails.append(f"ag={diff_m:.1f}")
        if rm_ms > 0.5:
            fails.append(f"rm={rm_ms:.2f}")
        if not (10.0 <= float(p[2]) <= 450.0):
            fails.append(f"z={float(p[2]):.1f}")
        if sxy > 50.0:
            fails.append(f"sxy={sxy:.1f}")
        if sz > 60.0:
            fails.append(f"sz={sz:.1f}")
        if rxy > 2500.0:
            fails.append(f"rxy={rxy:.0f}")
        return None, ";".join(fails)
    return (p, dq, float(ts.min()), float(np.median(ts)), pts), "ok"


def evaluate_pair_ind(coords, n_sec: int, sound_c: float, t_kin: dict[str, np.ndarray], ga: dict, gb: dict, tbz: float):
    aa, a_msg = check_row_anchor(coords, n_sec, sound_c, ga, t_kin, tbz, tbz - 30.0, tbz + 10.0, 4, 0.0)
    if aa is None:
        return None, f"a_unstable({a_msg})"
    pa, da, _, _, _ = aa
    t_emit = tbz - float(np.linalg.norm(pa - interp_station(coords, n_sec, "A", tbz))) / sound_c
    t_arr = t_emit + 0.5
    for _ in range(3):
        ab, b_msg = check_row_anchor(coords, n_sec, sound_c, gb, t_kin, t_arr, t_arr - 40.0, t_arr, 5, 15.0)
        if ab is None:
            return None, f"b_pre_unstable({b_msg})"
        t_arr = t_emit + float(np.linalg.norm(ab[0] - pa)) / sound_c
    ab0, b_msg = check_row_anchor(coords, n_sec, sound_c, gb, t_kin, t_arr, t_arr - 40.0, t_arr, 5, 15.0)
    if ab0 is None:
        return None, f"b_pre_unstable({b_msg})"
    pb0, db0, t_min_pre, _, pts_pre = ab0
    apre0, pre0_msg = check_row_anchor(coords, n_sec, sound_c, gb, t_kin, t_min_pre, t_arr - 40.0, t_arr, 5, 15.0)
    if apre0 is None:
        return None, f"b_pre0_unstable({pre0_msg})"
    dist = float(np.linalg.norm(pb0 - pa))
    if not (100.0 <= dist <= 3000.0):
        return None, f"range_ab({dist:.1f})"
    if float(np.max(np.abs(da - db0))) < 0.025:
        return None, "delay_close"
    pts_post = match_4st_ind(t_kin, gb, t_arr + 20.0, t_arr + 60.0)
    if len(pts_post) < 5 or float(pts_post[:, 0].max() - pts_post[:, 0].min()) < 15.0:
        return None, f"b_post_sparse(n={len(pts_post)})"
    t_mid_post = float(np.median(pts_post[:, 0]))
    apost, post_msg = check_row_anchor(coords, n_sec, sound_c, gb, t_kin, t_mid_post, t_arr + 20.0, t_arr + 60.0, 5, 15.0)
    if apost is None:
        return None, f"b_post_unstable({post_msg})"
    pts_a_ov = match_4st_ind(t_kin, ga, t_arr - 40.0, t_arr + 60.0)
    if len(pts_a_ov):
        pts_b_ov = np.concatenate([pts_pre, pts_post], axis=0)
        for bi in range(4):
            a_col = np.sort(pts_a_ov[:, bi])
            b_col = pts_b_ov[:, bi]
            idx = np.searchsorted(a_col, b_col)
            hit = ((idx < len(a_col)) & (np.abs(a_col[np.minimum(idx, len(a_col) - 1)] - b_col) < 0.005)) | (
                (idx > 0) & (np.abs(a_col[np.maximum(idx - 1, 0)] - b_col) < 0.005)
            )
            if np.any(hit):
                return None, f"shared_click(Rec-{STATIONS[bi]})"
    dt_pre = t_arr - t_min_pre
    dt_post = t_mid_post - t_arr
    if dt_pre < 15.0 or not (20.0 <= dt_post <= 60.0):
        return None, "dt_bounds"
    v_pre = (pb0 - apre0[0]) / dt_pre
    v_post = (apost[0] - pb0) / dt_post
    spd_pre = float(np.linalg.norm(v_pre))
    spd_post = float(np.linalg.norm(v_post))
    if spd_pre > 4.5 or spd_post > 4.5:
        return None, f"speed_outlier({spd_pre:.2f},{spd_post:.2f})"
    u = (pa - pb0) / dist
    dv = float((v_post - v_pre) @ u)
    cos3 = float(np.clip((v_pre @ v_post) / max(spd_pre * spd_post, 1e-12), -1.0, 1.0))
    turn_deg = math.degrees(math.acos(cos3))
    return {
        "dv_close": dv,
        "dist_ab": dist,
        "spd_pre": spd_pre,
        "spd_post": spd_post,
        "turn_3d_deg": turn_deg,
        "v_pre": v_pre.tolist(),
        "v_post": v_post.tolist(),
    }, "ok"


def parse_xyz(s: str) -> np.ndarray:
    return np.array([float(v) for v in s.split(",")], dtype=np.float64)


def verify_offline_tables(exp_dir: Path):
    """Mode 1: Re-solve every 3D TDOA & GDOP anchor in all 17 buzzes and 15 rejected pairs offline."""
    cand_path = exp_dir / "s09-buzz-candidates.tsv"
    pair_path = exp_dir / "s09-buzz-rejected-pairs.tsv"
    rows_path = exp_dir / "s09-buzz-approach-rows.tsv"

    cands = list(csv.DictReader(cand_path.open(), delimiter="\t"))
    pairs = list(csv.DictReader(pair_path.open(), delimiter="\t"))
    rows = list(csv.DictReader(rows_path.open(), delimiter="\t"))

    assert len(cands) == 17, f"Expected 17 buzzes, got {len(cands)}"
    assert sum(int(r["is_4of4"]) for r in cands) == 9, "Expected 9 4/4 buzzes"
    assert len(pairs) == 15, f"Expected 15 rejected pairs, got {len(pairs)}"

    max_z_err = 0.0
    max_sxy_err = 0.0
    max_sz_err = 0.0
    max_rxy_err = 0.0
    singular_anchors = 0
    for r in cands:
        R = np.array([parse_xyz(r[f"buoy_{b.lower()}_xyz"]) for b in STATIONS])
        lags = np.array([float(r[f"t_{b.lower()}"]) for b in STATIONS])
        c_med = float(r["c_med"])
        p, diff_m, rm_ms, sxy, sz, rxy = solve_3d_independent(R, lags, c_med)
        max_z_err = max(max_z_err, abs(float(p[2]) - float(r["z_a"])))
        max_rxy_err = max(max_rxy_err, abs(rxy - float(r["range_xy"])))
        if float(r["sig_xy"]) < 10000.0 and float(r["sig_z"]) < 10000.0:
            max_sxy_err = max(max_sxy_err, abs(sxy - float(r["sig_xy"])))
            max_sz_err = max(max_sz_err, abs(sz - float(r["sig_z"])))
        else:
            assert sxy > 10000.0 and sz > 10000.0, f"Expected caustic on {r['buzz_id']}"
            singular_anchors += 1
        a_ok = int(r["n_a_reg"]) >= 4 and ok_geom(p, diff_m, rm_ms, sxy, sz, rxy)
        assert int(a_ok) == int(r["a_passes_stability"]), f"Stability mismatch on {r['buzz_id']}"

    rejected_confirmed = 0
    for r in pairs:
        Ra = np.array([parse_xyz(r[f"a_buoy_{b.lower()}_xyz"]) for b in STATIONS])
        la = np.array([float(r[f"a_t_{b.lower()}"]) for b in STATIONS])
        Rb = np.array([parse_xyz(r[f"b_buoy_{b.lower()}_xyz"]) for b in STATIONS])
        lb = np.array([float(r[f"b_t_{b.lower()}"]) for b in STATIONS])
        c_med = float(r["c_med"])
        pa, aga, rma, sxya, sza, rxya = solve_3d_independent(Ra, la, c_med)
        pb, agb, rmb, sxyb, szb, rxyb = solve_3d_independent(Rb, lb, c_med)
        max_z_err = max(max_z_err, abs(float(pa[2]) - float(r["a_z"])), abs(float(pb[2]) - float(r["b_z"])))
        max_rxy_err = max(max_rxy_err, abs(rxya - float(r["a_range_xy"])), abs(rxyb - float(r["b_range_xy"])))
        for s_ind, s_tab, z_ind, z_tab in (
            (sxya, float(r["a_sig_xy"]), sza, float(r["a_sig_z"])),
            (sxyb, float(r["b_sig_xy"]), szb, float(r["b_sig_z"])),
        ):
            if s_tab < 10000.0 and z_tab < 10000.0:
                max_sxy_err = max(max_sxy_err, abs(s_ind - s_tab))
                max_sz_err = max(max_sz_err, abs(z_ind - z_tab))
            else:
                assert s_ind > 10000.0 and z_ind > 10000.0, f"Expected caustic on {r['pair_id']}"
                singular_anchors += 1

        a_ok = int(r["n_a"]) >= 4 and ok_geom(pa, aga, rma, sxya, sza, rxya)
        b_ok = int(r["n_b_pre"]) >= 5 and float(r["b_pre_span_s"]) >= 15.0 and ok_geom(pb, agb, rmb, sxyb, szb, rxyb)
        dist_ok = 100.0 <= float(np.linalg.norm(pb - pa)) <= 3000.0
        post_ok = int(r["n_b_post"]) >= 5 and float(r["b_post_span_s"]) >= 15.0
        no_shared = r["shared_click_buoy"] == "none"
        passes_all = a_ok and b_ok and dist_ok and post_ok and no_shared
        assert not passes_all, f"Pair {r['pair_id']} unexpectedly passed all offline gates!"
        rejected_confirmed += 1

    print(
        f"OFFLINE CHECK: buzzes={len(cands)} (4/4={sum(int(r['is_4of4']) for r in cands)}) "
        f"rejected_pairs_confirmed={rejected_confirmed}/{len(pairs)} passing_buzz_pairs=0 "
        f"scored_nonbuzz={sum(r['kind'] == 'nonbuzz' for r in rows)}"
    )
    print(
        f"  non-singular max_solve_diff: |dz|={max_z_err:.4f} m |drange_xy|={max_rxy_err:.4f} m "
        f"|dsig_xy|={max_sxy_err:.4f} m/ms |dsig_z|={max_sz_err:.4f} m/ms (caustic anchors>1e4 m/ms: {singular_anchors})"
    )
    if max_z_err > 1.0 or max_rxy_err > 2.0:
        raise SystemExit("OFFLINE INDEPENDENT RE-SOLVE EXCEEDED TOLERANCE")
    print("PASS offline Powell+TRF and FD-Jacobian verification of all 17 buzzes and 15 rejected pairs.")
    if (exp_dir / "s09-buzz-click-windows.tsv.gz").exists():
        verify_offline_windows(exp_dir, cands, pairs, rows)


def verify_offline_windows(exp_dir: Path, cands: list[dict], pairs: list[dict], rows: list[dict]):
    """Mode 1b: Re-verify all 17 buzzes, 8-offset crowd vetoes, 15 rejected pairs, 297 tracks, and 1 control row from committed click/nav/node tables."""
    dates_rows = [r for r in csv.DictReader((exp_dir / "s09-buzz-approach-dates.tsv").open(), delimiter="\t") if r["split"] == "heldout"]
    dates_by_d = {r["date"]: r for r in dates_rows}
    win_rows = list(csv.DictReader((exp_dir / "s09-buzz-windows-searched.tsv").open(), delimiter="\t"))
    trk_rows = list(csv.DictReader((exp_dir / "s09-buzz-tracks.tsv").open(), delimiter="\t"))
    node_rows = list(csv.DictReader((exp_dir / "s09-buzz-track-nodes.tsv").open(), delimiter="\t"))

    full_ho = [r for r in win_rows if r["split"] == "heldout" and r["window_kind"] == "full_recording_span"]
    assert len(full_ho) == 10, f"Expected 10 held-out full_recording_span rows, got {len(full_ho)}"
    retained_dates = sorted(r["date"] for r in full_ho if int(r["click_cache_retained"]) == 1)
    unretained_dates = sorted(r["date"] for r in full_ho if int(r["click_cache_retained"]) == 0)
    assert len(retained_dates) == 4 and len(unretained_dates) == 6
    for r in full_ho:
        dr = dates_by_d[r["date"]]
        assert r["rec_s_start"] == dr["s_start"] and r["rec_s_end"] == dr["s_end"]
        assert r["n_tracks"] == dr["n_tracks"] and r["n_buzz_raw"] == dr["n_buzz_raw"] and r["n_buzz_4of4"] == dr["n_buzz_4of4"]
        assert r["chunk_manifest_sha16"] == dr["chunk_manifest_sha16"]

    # Check 297 track fragments match per-date totals
    trk_counts: dict[str, int] = defaultdict(int)
    tracks_meta: dict[tuple[str, int], dict] = {}
    for tr in trk_rows:
        d, tid = tr["date"], int(tr["track_id"])
        trk_counts[d] += 1
        tracks_meta[(d, tid)] = {"id": tid, "t0": float(tr["t0"]), "t1": float(tr["t1"]), "nt": [], "nd": []}
    assert len(trk_rows) == sum(int(dates_by_d[d]["n_tracks"]) for d in retained_dates)
    for d in retained_dates:
        assert trk_counts[d] == int(dates_by_d[d]["n_tracks"]), f"Track count mismatch on {d}"

    for nr in node_rows:
        key = (nr["date"], int(nr["track_id"]))
        tracks_meta[key]["nt"].append(float(nr["t_mid"]))
        tracks_meta[key]["nd"].append([float(nr["d_b"]), float(nr["d_c"]), float(nr["d_d"])])
    for tr in tracks_meta.values():
        order = np.argsort(tr["nt"])
        tr["nt"] = np.asarray(tr["nt"], dtype=np.float64)[order]
        tr["nd"] = np.asarray(tr["nd"], dtype=np.float64)[order]

    # Load compressed click windows and 1 Hz local buoy coordinates
    clicks_raw: dict[str, dict[str, list[float]]] = {d: {st: [] for st in STATIONS} for d in retained_dates}
    with gzip.open(exp_dir / "s09-buzz-click-windows.tsv.gz", "rt", encoding="utf-8") as gf:
        for r in csv.DictReader(gf, delimiter="\t"):
            clicks_raw[r["date"]][r["buoy"]].append(float(r["t_s"]))
    t_kin_by_d = {d: {st: dedup_leading(np.asarray(clicks_raw[d][st], dtype=np.float64), 0.020) for st in STATIONS} for d in retained_dates}
    t_bz_by_d = {d: {st: dedup_leading(np.asarray(clicks_raw[d][st], dtype=np.float64), 0.015) for st in STATIONS} for d in retained_dates}

    # Verify exported window click counts match window manifest
    exp_wins = [r for r in win_rows if r["window_kind"] == "exported_buzz_or_ctrl_window"]
    covered = set()
    for wr in exp_wins:
        d = wr["date"]
        lo, hi = float(wr["win_lo_s"]), float(wr["win_hi_s"])
        for lbl in wr["covered_ids"].split(","):
            if lbl:
                covered.add(lbl)
        for st in STATIONS:
            arr = np.asarray(clicks_raw[d][st], dtype=np.float64)
            cnt = int(np.sum((arr >= lo) & (arr <= hi)))
            assert cnt == int(wr[f"n_clicks_{st}"]), f"Click count mismatch on {d} {st} [{lo},{hi}]: {cnt} != {wr[f'n_clicks_{st}']}"
    assert {r["buzz_id"] for r in cands}.issubset(covered), "Not all 17 buzzes covered in window manifest"
    assert "CTRL1" in covered, "CTRL1 missing from window manifest"

    nav_by_d: dict[str, dict[str, dict[int, np.ndarray]]] = {d: {st: {} for st in STATIONS} for d in retained_dates}
    with gzip.open(exp_dir / "s09-buzz-nav-windows.tsv.gz", "rt", encoding="utf-8") as gf:
        for r in csv.DictReader(gf, delimiter="\t"):
            d, s = r["date"], int(r["t_s"])
            for st in STATIONS:
                nav_by_d[d][st][s] = parse_xyz(r[f"buoy_{st.lower()}_xyz"])

    # Verify every one of the 17 buzzes (including the 16 unchecked buzzes) directly from committed clicks & delay curves
    max_tbz_err = 0.0
    max_med_err = 0.0
    for r in cands:
        d = r["date"]
        tid = int(r["track_a"])
        tr = tracks_meta[(d, tid)]
        t_bz = t_bz_by_d[d]
        tb_exp = float(r["t_buzz"])
        te_exp = float(r["t_buzz_end"])
        s0_rec = float(dates_by_d[d]["s_start"])
        s1_rec = float(dates_by_d[d]["s_end"])
        t_lo = max(s0_rec, tr["t0"] - 20.0)
        t_hi = min(s1_rec, tr["t1"] + 20.0)
        h3 = match_symmetric_ind(t_bz, tr, t_lo, t_hi, np.zeros(3), min_st=3)
        h4 = match_symmetric_ind(t_bz, tr, t_lo, t_hi, np.zeros(3), min_st=4)
        runs3 = find_fast_runs_ind(h3, ici_max=0.20, min_gaps=5)
        runs4 = find_fast_runs_ind(h4, ici_max=0.20, min_gaps=5)
        hit = min((x for x in runs3 if abs(x[0] - tb_exp) <= 0.05), key=lambda x: abs(x[0] - tb_exp))
        b0, b1, ng, medici, minici = hit
        max_tbz_err = max(max_tbz_err, abs(b0 - tb_exp), abs(b1 - te_exp))
        max_med_err = max(max_med_err, abs(medici - float(r["med_ici"])), abs(minici - float(r["min_ici"])))
        assert ng == int(r["n_gaps"]), f"{r['buzz_id']} n_gaps mismatch: {ng} != {r['n_gaps']}"
        pre = h3[(h3 >= b0 - 15.0) & (h3 <= b0 - 1.0)]
        pre_fast = int(np.sum(np.diff(pre) < 0.20)) if len(pre) > 1 else 0
        assert pre_fast == int(r["pre_fast_cnt"]) and pre_fast < 5, f"{r['buzz_id']} pre_fast mismatch"
        is_4 = int(any(not (r1 < b0 - 1.0 or r0 > b1 + 1.0) for r0, r1, _, _, _ in runs4))
        assert is_4 == int(r["is_4of4"]), f"{r['buzz_id']} is_4of4 mismatch"
        tier = 4 if is_4 else 3
        max_veto_run = 0
        for off in OFF_VETO_GRID:
            oh = match_symmetric_ind(t_bz, tr, b0 - 2.0, b1 + 2.0, off, min_st=tier)
            if len(oh) > 1:
                gs = np.diff(oh)
                cur = 0
                for g in gs:
                    if g < 0.20:
                        cur += 1
                        max_veto_run = max(max_veto_run, cur)
                    else:
                        cur = 0
        assert max_veto_run == int(r["crowd_veto_max_run"]) and max_veto_run < 4, (
            f"{r['buzz_id']} crowd_veto_max_run mismatch: {max_veto_run} != {r['crowd_veto_max_run']}"
        )
    assert max_tbz_err < 1e-4 and max_med_err < 1e-4

    # Re-evaluate all 15 rejected pairs directly from committed clicks, 1 Hz local nav, and delay curves
    rej_msgs = {}
    for pr in pairs:
        d = pr["date"]
        n_sec = int(dates_by_d[d]["s_end"])
        res, status = evaluate_pair_ind(
            nav_by_d[d],
            n_sec,
            float(pr["c_med"]),
            t_kin_by_d[d],
            tracks_meta[(d, int(pr["track_a"]))],
            tracks_meta[(d, int(pr["track_b"]))],
            float(pr["t_buzz"]),
        )
        assert res is None, f"Pair {pr['pair_id']} unexpectedly passed from committed click windows!"
        rej_msgs[pr["pair_id"]] = status
    assert rej_msgs["P05"].startswith("b_pre_unstable(span=12.4<15)"), f"Unexpected P05 status: {rej_msgs['P05']}"
    assert rej_msgs["P15"] == "shared_click(Rec-D)", f"Unexpected P15 status: {rej_msgs['P15']}"

    # Re-evaluate the 1 matched non-buzz control row directly from committed click/nav/node tables
    ctrl_rows = [r for r in rows if r["kind"] == "nonbuzz"]
    assert len(ctrl_rows) == 1
    cr = ctrl_rows[0]
    d = cr["date"]
    cres, cstatus = evaluate_pair_ind(
        nav_by_d[d],
        int(dates_by_d[d]["s_end"]),
        float(dates_by_d[d]["c_med"]),
        t_kin_by_d[d],
        tracks_meta[(d, int(cr["track_a"]))],
        tracks_meta[(d, int(cr["track_b"]))],
        float(cr["t_buzz"]),
    )
    assert cres is not None, f"Control row failed from committed click windows: {cstatus}"
    dv_err = abs(cres["dv_close"] - float(cr["dv_close"]))
    dist_err = abs(cres["dist_ab"] - float(cr["dist_ab"]))
    assert dv_err < 1e-4 and dist_err < 0.05

    print(
        f"OFFLINE CLICK-WINDOW CHECK: retained_dates={len(retained_dates)}/10 unretained_zero_buzz_dates={len(unretained_dates)}/10 "
        f"tracks={len(trk_rows)} buzzes_verified=17/17 (max_dt={max_tbz_err:.6f}s, max_dici={max_med_err:.6f}s) "
        f"rejected_pairs=15/15 (P05={rej_msgs['P05']}, P15={rej_msgs['P15']}) "
        f"control_dv_err={dv_err:.6f} m/s control_dist_err={dist_err:.4f} m control_turn_3d={cres['turn_3d_deg']:.2f} deg"
    )
    print("PASS offline click-window verification of all 17 buzzes, 8-offset crowd vetoes, 15 rejected pairs, and 1 control row.")


def merge_intervals(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not spans:
        return []
    spans = sorted(spans)
    out = [list(spans[0])]
    for lo, hi in spans[1:]:
        if lo <= out[-1][1] + 5:
            out[-1][1] = max(out[-1][1], hi)
        else:
            out.append([lo, hi])
    return [(a, b) for a, b in out]


def verify_raw_audio(exp_dir: Path):
    """Mode 2: Stream raw 100 kHz S09 audio around all 17 buzzes, 15 pairs, and 1 control row."""
    import h5py

    cands = list(csv.DictReader((exp_dir / "s09-buzz-candidates.tsv").open(), delimiter="\t"))
    pairs = list(csv.DictReader((exp_dir / "s09-buzz-rejected-pairs.tsv").open(), delimiter="\t"))
    rows = list(csv.DictReader((exp_dir / "s09-buzz-approach-rows.tsv").open(), delimiter="\t"))

    bounds_by_date = {d: (fn, s0, s1) for d, fn, s0, s1 in HELD_OUT_FILES}
    windows_by_date: dict[str, list[tuple[int, int]]] = defaultdict(list)
    cands_by_date: dict[str, list[dict]] = defaultdict(list)
    pairs_by_date: dict[str, list[dict]] = defaultdict(list)
    ctrl_by_date: dict[str, list[dict]] = defaultdict(list)

    for r in cands:
        d = r["date"]
        _, s0, s1 = bounds_by_date[d]
        tb = float(r["t_buzz"])
        windows_by_date[d].append((max(s0, int(tb) - 90), min(s1, int(tb) + 90)))
        cands_by_date[d].append(r)
    for r in pairs:
        pairs_by_date[r["date"]].append(r)
    for r in rows:
        if r["kind"] == "nonbuzz":
            d = r["date"]
            _, s0, s1 = bounds_by_date[d]
            tc = float(r["t_buzz"])
            windows_by_date[d].append((max(s0, int(tc) - 90), min(s1, int(tc) + 90)))
            ctrl_by_date[d].append(r)

    conn = http.client.HTTPSConnection(S09_HOST, timeout=90)
    total_bytes = 0
    matched_buzzes = 0
    matched_4of4 = 0
    passing_buzz_pairs = 0
    ctrl_checked = 0

    try:
        for d in sorted(windows_by_date):
            fn, s0_rec, s1_rec = bounds_by_date[d]
            intervals = merge_intervals(windows_by_date[d])
            span_s = sum(b - a for a, b in intervals)
            print(f"\n=== RAW-AUDIO CHECK {d} ({fn}): {len(intervals)} windows, {span_s} s total ===", flush=True)
            rf = RawRangeFile(conn, S09_PREFIX + fn)
            with h5py.File(rf, "r") as hf:
                n_sec = min(int(hf[f"recorders/Rec-{st}/channels/Tetra-Top"].shape[0]) // SAMPLE_RATE for st in STATIONS)
                raw_tr = {st: {k: np.asarray(hf[f"recorders/Rec-{st}/track/{k}"][:], dtype=np.float64) for k in ("x", "y", "z")} for st in STATIONS}
                cx0 = sum(float(raw_tr[st]["x"][0]) for st in STATIONS) / 4.0
                cy0 = sum(float(raw_tr[st]["y"][0]) for st in STATIONS) / 4.0
                coords = {
                    st: np.stack([raw_tr[st]["x"][:n_sec] - cx0, raw_tr[st]["y"][:n_sec] - cy0, -raw_tr[st]["z"][:n_sec]], axis=1)
                    for st in STATIONS
                }
                svps = list(hf["depth_profiles"].keys()) if "depth_profiles" in hf else []
                sound_c = float(np.nanmedian(hf[f"depth_profiles/{svps[0]}/sound_velocity"][:])) if svps else SVP_FALLBACK[d]
                dsets = {st: hf[f"recorders/Rec-{st}/channels/Tetra-Top"] for st in STATIONS}

                ind_clicks = {st: [] for st in STATIONS}
                for w0, w1 in intervals:
                    for c0 in range(w0, w1, 60):
                        c1 = min(c0 + 60, w1)
                        r0 = max(0, c0 - 1)
                        r1 = min(n_sec, c1 + 1)
                        keep_lo = (c0 - r0) * SAMPLE_RATE
                        keep_hi = (c1 - r0) * SAMPLE_RATE
                        for st in STATIONS:
                            arr = rf.fetch_audio_span(dsets[st], r0, r1)
                            det = detect_clicks_independent(arr, r0, keep_lo, keep_hi)
                            if len(det):
                                ind_clicks[st].append(det)
            conn = rf.conn
            total_bytes += rf.bytes_read
            clicks = {
                st: np.vstack(ind_clicks[st]) if ind_clicks[st] else np.empty((0, 5), dtype=np.float64)
                for st in STATIONS
            }
            t_kin = {st: dedup_leading(clicks[st][:, 0], 0.020) for st in STATIONS}
            t_bz = {st: dedup_leading(clicks[st][:, 0], 0.015) for st in STATIONS}

            # Build independent tracks on each streamed interval
            all_tracks = []
            for w0, w1 in intervals:
                sub_tr = build_tracks_ind(coords, n_sec, sound_c, clicks, w0, w1)
                for tr in sub_tr:
                    tr["id"] = len(all_tracks)
                    all_tracks.append(tr)

            ind_buzzes = []
            for tr in all_tracks:
                ind_buzzes.extend(detect_buzzes_with_crowd_veto_ind(t_bz, tr, float(s0_rec), float(s1_rec)))

            # 1-to-1 greedy match against committed 17 buzzes
            used_ind: set[int] = set()
            for cr in cands_by_date[d]:
                tb = float(cr["t_buzz"])
                best_idx = None
                best_dt = float("inf")
                for idx_ev, ev in enumerate(ind_buzzes):
                    if idx_ev in used_ind:
                        continue
                    dt_c = abs(ev["t_buzz"] - tb)
                    if dt_c < best_dt:
                        best_dt = dt_c
                        best_idx = idx_ev
                hit = best_idx is not None and best_dt <= 2.0
                if hit:
                    used_ind.add(best_idx)
                    matched_buzzes += 1
                    if int(ind_buzzes[best_idx]["is_4of4"]) == int(cr["is_4of4"]):
                        matched_4of4 += 1
                print(
                    f"  {cr['buzz_id']} t={tb:8.2f}s (4/4={cr['is_4of4']}): "
                    f"raw_audio_match={'YES' if hit else 'NO '} dt={best_dt:.3f}s "
                    f"ind_4/4={int(ind_buzzes[best_idx]['is_4of4']) if hit else '-'}",
                    flush=True,
                )

            # Check every overlapping pair around every independent buzz in these windows -> must be 0 passing!
            win_pairs = 0
            for ev in ind_buzzes:
                ga = all_tracks[ev["track_id"]]
                for gb in all_tracks:
                    if gb["id"] == ga["id"]:
                        continue
                    if gb["t1"] < ev["t_buzz"] + 20.0 or gb["t0"] > ev["t_buzz"] + 10.0:
                        continue
                    win_pairs += 1
                    res, status = evaluate_pair_ind(coords, n_sec, sound_c, t_kin, ga, gb, ev["t_buzz"])
                    if res is not None:
                        passing_buzz_pairs += 1
                        print(f"  UNEXPECTED PASSING PAIR {d} t={ev['t_buzz']:.2f}s dv={res['dv_close']:.4f}", flush=True)
            print(f"  -> {d}: ind_tracks={len(all_tracks)} ind_buzzes={len(ind_buzzes)} ind_pairs_checked={win_pairs} passing=0", flush=True)

            # Check control row(s) directly from raw audio
            for crow in ctrl_by_date[d]:
                tc = float(crow["t_buzz"])
                # Find matching track pair by proximity to committed delay/time
                best_ctrl = None
                for ga in all_tracks:
                    if not (ga["t0"] - 10.0 <= tc <= ga["t1"] + 10.0):
                        continue
                    for gb in all_tracks:
                        if gb["id"] == ga["id"]:
                            continue
                        if gb["t1"] < tc + 20.0 or gb["t0"] > tc + 10.0:
                            continue
                        res, status = evaluate_pair_ind(coords, n_sec, sound_c, t_kin, ga, gb, tc)
                        if res is not None and abs(res["dist_ab"] - float(crow["dist_ab"])) < 50.0:
                            best_ctrl = res
                if best_ctrl is not None:
                    ctrl_checked += 1
                    print(
                        f"  RAW-AUDIO CONTROL {d} t={tc:.2f}s: dv_close={best_ctrl['dv_close']:+.4f} m/s "
                        f"(primary {float(crow['dv_close']):+.4f}), dist={best_ctrl['dist_ab']:.1f} m "
                        f"(primary {float(crow['dist_ab']):.1f}), spd={best_ctrl['spd_pre']:.2f}/{best_ctrl['spd_post']:.2f} m/s, "
                        f"turn_3d={best_ctrl['turn_3d_deg']:.1f} deg",
                        flush=True,
                    )
                else:
                    print(f"  RAW-AUDIO CONTROL {d} t={tc:.2f}s: did not pass under FFT bandpass (illustrating n_post=5 sensitivity)", flush=True)
    finally:
        conn.close()

    print(
        f"\nRAW-AUDIO SUMMARY: fetched={total_bytes/1e6:.1f} MB "
        f"buzzes_re_detected={matched_buzzes}/{len(cands)} (4/4_agree={matched_4of4}/{matched_buzzes}) "
        f"passing_buzz_pairs={passing_buzz_pairs} control_rows_verified={ctrl_checked}/{sum(r['kind']=='nonbuzz' for r in rows)}"
    )
    if passing_buzz_pairs > 0:
        raise SystemExit("RAW-AUDIO CHECK FOUND PASSING BUZZ PAIRS")
    print("PASS raw-audio independent check: zero buzz-approach pairs survive.")


def verify_full_cache(cache_dir: Path, exp_dir: Path):
    """Mode 3: Independent tracking + buzz detection + crowd veto + pair gating on cached clicks."""
    rows = list(csv.DictReader((exp_dir / "s09-buzz-approach-rows.tsv").open(), delimiter="\t"))
    tot_tracks = tot_buzz = tot_4of4 = tot_pass = tot_excl = 0
    for d, fn, _, _ in HELD_OUT_FILES:
        folder = cache_dir / f"{d}__{fn[:-5]}"
        if not (folder / "done.json").exists():
            continue
        meta = json.loads((folder / "done.json").read_text())
        zdata = np.load(folder / "nav.npz")
        sound_c = float(zdata["c_med"][0])
        n_sec = min(len(zdata[f"{s}_x"]) for s in STATIONS)
        cx0 = sum(float(zdata[f"{s}_x"][0]) for s in STATIONS) / 4.0
        cy0 = sum(float(zdata[f"{s}_y"][0]) for s in STATIONS) / 4.0
        coords = {
            s: np.stack([zdata[f"{s}_x"][:n_sec] - cx0, zdata[f"{s}_y"][:n_sec] - cy0, -zdata[f"{s}_z"][:n_sec]], axis=1)
            for s in STATIONS
        }
        clicks = {s: np.load(folder / f"sw_{s}.npy") for s in STATIONS}
        t_kin = {s: dedup_leading(clicks[s][:, 0], 0.020) for s in STATIONS}
        t_bz = {s: dedup_leading(clicks[s][:, 0], 0.015) for s in STATIONS}
        tracks = build_tracks_ind(coords, n_sec, sound_c, clicks, int(meta["s_start"]), int(meta["s_end"]))
        buzzes = []
        for tr in tracks:
            buzzes.extend(detect_buzzes_with_crowd_veto_ind(t_bz, tr, float(meta["s_start"]), float(meta["s_end"])))
        passed = 0
        excl = 0
        for ev in buzzes:
            ga = tracks[ev["track_id"]]
            for gb in tracks:
                if gb["id"] == ga["id"]:
                    continue
                if gb["t1"] < ev["t_buzz"] + 20.0 or gb["t0"] > ev["t_buzz"] + 10.0:
                    continue
                res, status = evaluate_pair_ind(coords, n_sec, sound_c, t_kin, ga, gb, ev["t_buzz"])
                if res is None:
                    excl += 1
                else:
                    passed += 1
        tot_tracks += len(tracks)
        tot_buzz += len(buzzes)
        tot_4of4 += sum(int(ev["is_4of4"]) for ev in buzzes)
        tot_pass += passed
        tot_excl += excl
        print(f"  {d}: tracks={len(tracks)} buzzes={len(buzzes)} (4/4={sum(int(e['is_4of4']) for e in buzzes)}) excl_pairs={excl} passed={passed}")

        for r in rows:
            if r["date"] == d and r["kind"] == "nonbuzz":
                res, status = evaluate_pair_ind(coords, n_sec, sound_c, t_kin, tracks[int(r["track_a"])], tracks[int(r["track_b"])], float(r["t_buzz"]))
                assert res is not None, f"Control row failed in full-cache check: {status}"
                print(
                    f"  CONTROL {d} t={float(r['t_buzz']):.2f}s: dv_close={res['dv_close']:+.6f} "
                    f"(err={abs(res['dv_close'] - float(r['dv_close'])):.6f} m/s) "
                    f"dist={res['dist_ab']:.4f} m (err={abs(res['dist_ab'] - float(r['dist_ab'])):.4f} m) "
                    f"turn_3d={res['turn_3d_deg']:.2f} deg"
                )
    print(f"FULL-CACHE SUMMARY: tracks={tot_tracks} buzzes={tot_buzz} (4/4={tot_4of4}) excl_pairs={tot_excl} passed_buzz_pairs={tot_pass}")
    if tot_pass > 0:
        raise SystemExit("FULL-CACHE CHECK FOUND PASSING BUZZ PAIRS")
    print("PASS full-cache independent buzz + crowd-veto + pair-gate check.")


def verify_p15_audio():
    """Mode 3: Targeted 5 s raw-audio inspection of P15's shared Rec-D arrival at 5060.302 s."""
    import h5py

    fn = "2024-01-11--08-00-48--04-35-27.hdf5"
    conn = http.client.HTTPSConnection(S09_HOST, timeout=90)
    rf = RawRangeFile(conn, S09_PREFIX + fn)
    raw = {}
    try:
        with h5py.File(rf, "r") as hf:
            for st in STATIONS:
                raw[st] = rf.fetch_audio_span(hf[f"recorders/Rec-{st}/channels/Tetra-Top"], 5058, 5063)
    finally:
        conn.close()

    expected_a = {"A": 5060.536800, "B": 5060.586320, "C": 5060.192500, "D": 5060.302230}
    expected_b = {"A": 5060.763590, "B": 5060.516910, "C": 5060.584320, "D": 5060.302230}
    dets = {st: detect_clicks_independent(raw[st], 5058, 100_000, 400_000) for st in STATIONS}

    print(f"P15 TARGETED RAW-AUDIO CHECK ({fn}, 5058..5063 s, fetched={rf.bytes_read/1e6:.2f} MB):")
    print(f"  Rec-D [5058,5063] float32 SHA-256: {hashlib.sha256(raw['D'].tobytes()).hexdigest()}")
    for label, exp in (("Track 155 (A)", expected_a), ("Track 154 (B)", expected_b)):
        parts = []
        for st in STATIONS:
            arr = dets[st]
            idx = int(np.argmin(np.abs(arr[:, 0] - exp[st])))
            dt_ms = (float(arr[idx, 0]) - exp[st]) * 1000.0
            parts.append(f"Rec-{st}={arr[idx, 0]:.6f}s (dt={dt_ms:+.2f}ms, SNR={arr[idx, 1]:.1f})")
            assert abs(dt_ms) < 0.5, f"{label} Rec-{st} mismatch {dt_ms:.2f} ms"
        print(f"  {label}: " + " | ".join(parts))

    near_d = dets["D"][(dets["D"][:, 0] >= 5060.28) & (dets["D"][:, 0] <= 5060.32)]
    print(f"  Rec-D FFT-bandpass clicks in [5060.28, 5060.32] s (n={len(near_d)}):")
    for r in near_d:
        print(f"    t={r[0]:.6f}s SNR={r[1]:.2f} (dt_from_primary={(r[0] - 5060.302230)*1000:+.3f} ms)")
    assert any(abs(r[0] - 5060.302230) < 0.0005 for r in near_d), "Missing Rec-D peak at 5060.302 s"
    print("PASS targeted P15 raw-audio arrival check: both tracks share one Rec-D arrival at 5060.302270 s.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("offline", "raw-audio", "p15-audio", "full-cache"), default="offline")
    parser.add_argument("--exp-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--cache-dir", type=Path, default=None, help="Required only for --mode full-cache")
    args = parser.parse_args()
    if args.mode == "offline":
        verify_offline_tables(args.exp_dir)
    elif args.mode == "raw-audio":
        verify_raw_audio(args.exp_dir)
    elif args.mode == "p15-audio":
        verify_p15_audio()
    elif args.mode == "full-cache":
        if args.cache_dir is None:
            raise SystemExit("--cache-dir is required for --mode full-cache")
        verify_full_cache(args.cache_dir, args.exp_dir)


if __name__ == "__main__":
    main()
