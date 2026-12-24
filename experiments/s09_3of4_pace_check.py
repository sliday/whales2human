"""Independent zero-shared-code verifier for S09 multi-hour 3-of-4 continuation pace coupling.

Re-implements every stage independently of experiments/s09_3of4_pace.py:
  - keep-alive HTTPS byte-range HDF5 reader (or --local-dir) + 5-second block float64
    Butterworth envelope extraction (extract_env_indep, writing *_c.npz)
  - custom greedy local-peak detection (no scipy.signal.find_peaks)
  - FFT-based Pearson cross-correlation (no np.correlate)
  - pure-NumPy analytical damped Gauss-Newton + scipy L-BFGS-B 3D TDOA solver (no least_squares)
  - augmented SVD capped-date-weighted ridge regression (no normal equations)
  - independent decoy controls (C+3/D+7, B+5, and alternate non-ref A+5 when ref == B),
    within-date circular-shift permutation (999 draws), and reverse-time future-A placebo
  - fast offline --replay-tsv mode verifying experiments/s09-3of4-pace-check-rows.tsv (212 rows)
    and experiments/s09-3of4-pace-rows.tsv (202 primary rows) without downloading audio
"""
import argparse
import csv
import hashlib
import http.client
import io
import json
import math
import time
from pathlib import Path

import h5py
import numpy as np
from scipy import optimize, signal

HOST = "libdrive.ethz.ch"
BASE = "/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
BLK_BYTES = 262144
FS = 100000
HOP = 50
FE = 2000
V_SOUND = 1469.1
B_NAMES = ("A", "B", "C", "D")
W_LEN = 10
GUARD = 4
RIDGE_PEN = 20.0
CAP_W = 10.0
DA_MAX = 0.5
MAX_C3 = 4
L4_TRACK_S = 12.0
L4_WIN_S = 15.0
MIN_F4 = 0.40
MIN_PC = 10
MIN_P4 = 6
DC_LIMIT = 4.0
AGREE_LIMIT = 0.5

CALIB_LIST = [("2024-01-01", "2024-01-01--17-01-42--00-25-39.hdf5", 240, 480)]
WAVE1_LIST = [
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 180, 1320),
    ("2023-12-11", "2023-12-11--09-49-30--01-02-50.hdf5", 840, 1500),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 480, 1800),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 1800, 1800),
    ("2024-01-02", "2024-01-02--18-17-17--01-06-01.hdf5", 1740, 1800),
    ("2024-01-04", "2024-01-04--20-55-35--00-56-36.hdf5", 1740, 1620),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 4200, 2400),
]
WAVE2_LIST = [
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 3240, 600),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 2940, 780),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 3600, 1800),
    ("2024-01-04", "2024-01-04--17-32-53--01-15-57.hdf5", 240, 1800),
    ("2024-01-08", "2024-01-08--16-57-00--00-51-16.hdf5", 840, 1200),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 7500, 3600),
]


class IndepHTTPSConn:
    """Single keep-alive HTTPS byte-range transport for independent envelope extraction."""

    def __init__(self, host=HOST):
        self.host = host
        self._conn = None
        self.bytes_rx = 0

    def close(self):
        if self._conn is not None:
            try:
                self._conn.close()
            except Exception:
                pass
            self._conn = None

    def get_range(self, url_path, start, length):
        stop = start + length - 1
        err = None
        for attempt in range(8):
            try:
                if self._conn is None:
                    self._conn = http.client.HTTPSConnection(self.host, timeout=120)
                self._conn.request(
                    "GET", url_path,
                    headers={"Range": f"bytes={start}-{stop}", "Connection": "keep-alive"},
                )
                resp = self._conn.getresponse()
                blob = resp.read()
                if resp.status != 206 or len(blob) != length:
                    raise OSError(f"HTTP {resp.status}, got {len(blob)} bytes (want {length})")
                cr = resp.getheader("Content-Range") or ""
                pfx = f"bytes {start}-{stop}/"
                if not cr.startswith(pfx):
                    raise OSError(f"Unexpected Content-Range: {cr}")
                total = int(cr[len(pfx):])
                self.bytes_rx += len(blob)
                if (resp.getheader("Connection") or "").lower() == "close":
                    self.close()
                return blob, total
            except Exception as exc:
                err = exc
                self.close()
                time.sleep(min(30.0, 2.0 * (attempt + 1)))
        raise OSError(f"Range read {start}-{stop} failed: {err}")


class IndepRangeHDF5(io.RawIOBase):
    """Minimal seekable file-like adapter over IndepHTTPSConn for h5py."""

    def __init__(self, transport, filename):
        self.tr = transport
        self.url = BASE + filename
        self.cursor = 0
        self.pages = {}
        self.spans = []
        first, total = self.tr.get_range(self.url, 0, BLK_BYTES)
        self.size = total
        self.pages[0] = first

    def tell(self):
        return self.cursor

    def seek(self, offset, whence=0):
        self.cursor = (0, self.cursor, self.size)[whence] + offset
        return self.cursor

    def readinto(self, buf):
        lo = self.cursor
        hi = min(lo + len(buf), self.size)
        if lo >= hi:
            return 0
        for off, data in self.spans:
            if off <= lo and hi <= off + len(data):
                buf[:hi - lo] = data[lo - off:hi - off]
                self.cursor = hi
                return hi - lo
        while self.cursor < hi:
            page = (self.cursor // BLK_BYTES) * BLK_BYTES
            if page not in self.pages:
                blob, _ = self.tr.get_range(self.url, page, min(BLK_BYTES, self.size - page))
                self.pages[page] = blob
            chunk = self.pages[page][self.cursor - page:hi - page]
            k = self.cursor - lo
            buf[k:k + len(chunk)] = chunk
            self.cursor += len(chunk)
        return hi - lo

    def read_window(self, dset, start_s, dur_s):
        raw_spans = []
        for sec in range(start_s, start_s + dur_s):
            ci = dset.id.get_chunk_info_by_coord((sec * FS,))
            raw_spans.append((ci.byte_offset, ci.byte_offset + ci.size))
        merged = []
        for a, b in sorted(raw_spans):
            if merged and a - merged[-1][1] <= 100000 and b - merged[-1][0] <= 32000000:
                merged[-1][1] = b
            else:
                merged.append([a, b])
        self.spans = [(a, self.tr.get_range(self.url, a, b - a)[0]) for a, b in merged]
        arr = dset[start_s * FS:(start_s + dur_s) * FS]
        self.spans.clear()
        return arr


def bandpass_env_indep(sig, f_lo, f_hi, zi=None):
    sos = signal.butter(4, [f_lo, f_hi], btype="bandpass", fs=FS, output="sos")
    if zi is None:
        zi = np.zeros((sos.shape[0], 2), dtype=np.float64)
    out = np.empty(len(sig) // HOP, dtype=np.float64)
    step = 5 * FS
    for i in range(0, len(sig), step):
        seg = np.asarray(sig[i:i + step], dtype=np.float64)
        y, zi = signal.sosfilt(sos, seg, zi=zi)
        out[i // HOP:(i + len(y)) // HOP] = np.sqrt(np.mean(y.reshape(-1, HOP) ** 2, axis=1))
    return out, zi


def extract_env_indep(transport, spec, out_npz, local_dir=None, chunk_sec=120):
    """Extract independent 5 s block float64 envelopes and save to *_c.npz."""
    _, fn, st, du = spec
    local_h5 = (local_dir / fn) if (local_dir is not None and (local_dir / fn).exists()) else None
    src = local_h5 if local_h5 is not None else IndepRangeHDF5(transport, fn)
    save = {}
    t_beg = time.time()
    rx0 = transport.bytes_rx if transport is not None else 0
    with h5py.File(src, "r") as hf:
        for b in B_NAMES:
            rk = f"recorders/Rec-{b}"
            if rk not in hf or "channels/Tetra-Top" not in hf[rk] or "track" not in hf[rk]:
                return None, f"missing_{b}"
            grp = hf[rk]
            ch = grp["channels/Tetra-Top"]
            if ch.shape[0] < (st + du) * FS:
                return None, f"too_short_{b}"
            pos = np.column_stack([grp["track"][ax][st:st + du] for ax in "xyz"]).astype("<f8")
            if pos.shape != (du, 3) or not np.all(np.isfinite(pos)):
                return None, f"bad_track_{b}"
            save[f"pos_{b}"] = pos
            esw = np.empty(du * FE, dtype="<f4")
            evh = np.empty(du * FE, dtype="<f4")
            zi_sw = None
            zi_vh = None
            for off in range(0, du, chunk_sec):
                d = min(chunk_sec, du - off)
                raw = (ch[(st + off) * FS:(st + off + d) * FS]
                       if local_h5 is not None else src.read_window(ch, st + off, d))
                arr = np.asarray(raw, dtype="<f4")
                if not np.all(np.isfinite(arr)):
                    return None, f"nonfinite_{b}"
                sw_c, zi_sw = bandpass_env_indep(arr, 1500, 12000, zi=zi_sw)
                vh_c, zi_vh = bandpass_env_indep(arr, 15000, 35000, zi=zi_vh)
                esw[off * FE:(off + d) * FE] = sw_c.astype("<f4")
                evh[off * FE:(off + d) * FE] = vh_c.astype("<f4")
            save[f"sw_{b}"] = esw
            save[f"vh_{b}"] = evh
    out_npz.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_npz, **save)
    dt = time.time() - t_beg
    rx_mb = ((transport.bytes_rx - rx0) / 1e6) if transport is not None else 0.0
    print(f"  extracted {out_npz.name} in {dt:.1f}s ({rx_mb:.1f} MB)", flush=True)
    return out_npz, "ok"


def find_peaks_greedy(arr, height, min_dist):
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
    for k_ord in order:
        if not keep[k_ord]:
            continue
        p0 = p_arr[k_ord]
        lo = k_ord - 1
        while lo >= 0 and p0 - p_arr[lo] < min_dist:
            keep[lo] = False
            lo -= 1
        hi = k_ord + 1
        while hi < len(p_arr) and p_arr[hi] - p0 < min_dist:
            keep[hi] = False
            hi += 1
    return p_arr[keep]


def fft_pearson(x_ref, x_oth, t0, center, rad, h=12):
    tmpl = x_ref[t0 - h:t0 + h + 1]
    tz = tmpl - float(np.mean(tmpl))
    tn = math.sqrt(float(np.dot(tz, tz)))
    if tn < 1e-9:
        return None
    m = len(tz)
    seg = x_oth[center - rad - h:center + rad + h + 1]
    ns = len(seg)
    no = ns - m + 1
    nf = 1 << (ns + m - 1).bit_length()
    cc = np.fft.irfft(np.fft.rfft(seg, n=nf) * np.conj(np.fft.rfft(tz, n=nf)), n=nf)[:no]
    c1 = np.empty(ns + 1, dtype=np.float64)
    c2 = np.empty(ns + 1, dtype=np.float64)
    c1[0] = 0.0
    c2[0] = 0.0
    np.cumsum(seg, out=c1[1:])
    np.cumsum(seg * seg, out=c2[1:])
    s1 = c1[m:] - c1[:-m]
    s2 = c2[m:] - c2[:-m]
    den = np.sqrt(np.maximum(s2 - (s1 * s1) / m, 1e-12)) * tn
    return cc / den


def solve_lbfgs(taus_ms, pts, pinv, mean_p):
    td = np.asarray(taus_ms, dtype=np.float64) * (V_SOUND / 1000.0)
    u = pinv @ (-td)
    un = math.sqrt(float(np.dot(u, u)))
    u = (u / un) if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    x0 = mean_p + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    x0[2] = float(np.clip(x0[2], -500.0, -5.0))
    p0 = pts[0]
    pi = pts[1:]

    def obj(x):
        d0 = x - p0
        r0 = math.sqrt(float(np.dot(d0, d0))) + 1e-9
        di = x[None, :] - pi
        ri = np.sqrt(np.sum(di * di, axis=1)) + 1e-9
        diff = (ri - r0) - td
        grad = 2.0 * np.sum(diff[:, None] * ((di / ri[:, None]) - (d0 / r0)[None, :]), axis=0)
        return float(np.dot(diff, diff)), grad

    sol = optimize.minimize(
        obj, x0, jac=True, method="L-BFGS-B",
        bounds=[(mean_p[0] - 25000.0, mean_p[0] + 25000.0),
                (mean_p[1] - 25000.0, mean_p[1] + 25000.0),
                (-600.0, -1.0)],
        options={"ftol": 1e-13, "gtol": 1e-10},
    )
    return sol.x, math.sqrt(max(sol.fun, 0.0)) / V_SOUND * 1000.0


def solve_fast_check(taus_ms, pts, pinv, mean_p):
    td = np.asarray(taus_ms, dtype=np.float64) * (V_SOUND / 1000.0)
    u = pinv @ (-td)
    un = math.sqrt(float(np.dot(u, u)))
    u = (u / un) if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    x = mean_p + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    x[2] = float(np.clip(x[2], -500.0, -5.0))
    lb = np.array([mean_p[0] - 25000.0, mean_p[1] - 25000.0, -600.0])
    ub = np.array([mean_p[0] + 25000.0, mean_p[1] + 25000.0, -1.0])
    p0 = pts[0]
    pi = pts[1:]
    eye = np.eye(3)
    mu = 1.0
    d0 = x - p0
    r0 = math.sqrt(float(np.dot(d0, d0))) + 1e-9
    di = x[None, :] - pi
    ri = np.sqrt(np.sum(di * di, axis=1)) + 1e-9
    err = (ri - r0) - td
    ss = float(np.dot(err, err))
    for _ in range(18):
        if ss < 1e-6:
            break
        J = (di / ri[:, None]) - (d0 / r0)[None, :]
        H = J.T @ J
        g = J.T @ err
        ok = False
        delta = 0.0
        for _ in range(4):
            try:
                dx = -np.linalg.solve(H + mu * eye, g)
            except np.linalg.LinAlgError:
                mu *= 10.0
                continue
            xn = np.clip(x + dx, lb, ub)
            dn0 = xn - p0
            rn0 = math.sqrt(float(np.dot(dn0, dn0))) + 1e-9
            dni = xn[None, :] - pi
            rni = np.sqrt(np.sum(dni * dni, axis=1)) + 1e-9
            en = (rni - rn0) - td
            ssn = float(np.dot(en, en))
            if ssn < ss:
                delta = ss - ssn
                x, d0, r0, di, ri, err, ss = xn, dn0, rn0, dni, rni, en, ssn
                mu = max(mu * 0.25, 1e-7)
                ok = True
                break
            mu = min(mu * 8.0, 1e8)
        if not ok or delta < 1e-6:
            break
    rm = math.sqrt(max(ss, 0.0)) / V_SOUND * 1000.0
    if rm <= 5.0:
        return solve_lbfgs(taus_ms, pts, pinv, mean_p)
    return x, rm


def median_log_gap(arr, t0, t1, need=3):
    ts = arr[:, 0]
    gaps = np.diff(ts)
    sel = (ts[1:] >= t0) & (ts[1:] < t1) & (ts[:-1] >= t0 - 2.0) & (gaps >= 0.25) & (gaps <= 2.0)
    k = int(np.sum(sel))
    if k < need:
        return None
    return math.log(float(np.median(gaps[sel]))), k


def f4_ratio(arr, t0, t1):
    sub = arr[(arr[:, 0] >= t0) & (arr[:, 0] < t1)]
    if len(sub) == 0:
        return 0.0, 0, 0
    n4 = int(np.sum(sub[:, 9] == 4))
    return n4 / len(sub), n4, len(sub)


def shared_hits(aa, bb, lo, hi, tol=6):
    sa = aa[(aa[:, 0] >= lo) & (aa[:, 0] < hi)]
    sb = bb[(bb[:, 0] >= lo) & (bb[:, 0] < hi)]
    for ra in sa:
        for rb in sb:
            if abs(ra[4] - rb[4]) > 1000:
                continue
            ov = 0
            for c in (4, 5, 6, 7):
                if ra[c] >= 0 and rb[c] >= 0 and abs(ra[c] - rb[c]) <= tol:
                    ov += 1
            if ov >= 2:
                return True
    return False


def check_env(npz_path, spec, decoy_shifts=None):
    date_s, fn, st, du = spec
    d = np.load(npz_path)
    pos = {b: d[f"pos_{b}"].astype(np.float64) for b in B_NAMES}
    esw = {b: d[f"sw_{b}"].astype(np.float64) for b in B_NAMES}
    evh = {b: d[f"vh_{b}"].astype(np.float64) for b in B_NAMES}
    if decoy_shifts:
        for b, sh in decoy_shifts.items():
            esw[b] = np.roll(esw[b], sh * FE)
            evh[b] = np.roll(evh[b], sh * FE)

    ref = min(B_NAMES, key=lambda b: float(np.median(esw[b][:20 * FE])))
    oth = [b for b in B_NAMES if b != ref]

    snr = {}
    for b in B_NAMES:
        sec_m = np.median(esw[b].reshape(-1, FE), axis=1)
        prev_m = np.concatenate([[sec_m[0]], sec_m[:-1]])
        snr[b] = esw[b] / np.maximum(np.repeat(prev_m, FE), 1e-12)
    lg = {b: np.log1p(snr[b]) for b in B_NAMES}

    rad_lim = {
        (b1, b2): int(math.ceil((float(np.linalg.norm(pos[b1] - pos[b2], axis=1).max()) + 15.0) / 1450.0 * FE))
        for b1 in B_NAMES for b2 in B_NAMES if b1 != b2
    }
    pad = max(rad_lim.values()) + 40
    pts_all = np.array([[pos[b][t] for b in [ref] + oth] for t in range(du)], dtype=np.float64)
    pinv_all = np.array([np.linalg.pinv(pts_all[t, 1:] - pts_all[t, 0]) for t in range(du)], dtype=np.float64)
    mean_all = pts_all.mean(axis=1)

    pks = find_peaks_greedy(snr[ref], 3.0, int(0.025 * FE))
    pks = pks[(pks >= pad) & (pks < len(snr[ref]) - pad)]
    offs = np.arange(-10, 11)
    if len(pks):
        ratio = 10.0 * np.log10(
            (np.sum(esw[ref][pks[:, None] + offs] ** 2, axis=1) + 1e-12) /
            (np.sum(evh[ref][pks[:, None] + offs] ** 2, axis=1) + 1e-12)
        )
        pks = pks[ratio >= 6.0]

    tracks, meta, act, sact = [], [], [], []
    n_c3 = n_amb = 0
    for ei, t0 in enumerate(pks):
        t0 = int(t0)
        ts = t0 / FE
        if (ei & 63) == 0:
            act[:] = [c for c in act if ts - meta[c][3] <= 45.0]
            sact[:] = [c for c in sact if len(tracks[c]) < 3 and ts - meta[c][3] <= 45.0]
        cands = []
        for ci in act + sact:
            m = meta[ci]
            dt = ts - m[3]
            if not (0.04 <= dt <= 45.0):
                continue
            exp = [float(np.median(m[2][bi])) for bi in range(3)]
            last = tracks[ci][-1]
            rs, sns, tms, tbs = [], [], [], []
            for bi, b in enumerate(oth):
                ctr = t0 + int(round(exp[bi] * FE / 1000.0))
                if ctr - 28 < 0 or ctr + 29 >= len(lg[b]):
                    rs.append(0.0); sns.append(0.0); tms.append(np.nan); tbs.append(-1)
                    continue
                nv = fft_pearson(lg[ref], lg[b], t0, ctr, 12, h=12)
                if nv is None:
                    rs.append(0.0); sns.append(0.0); tms.append(np.nan); tbs.append(-1)
                    continue
                k = int(np.argmax(nv))
                tb = ctr - 12 + k
                rs.append(float(nv[k])); sns.append(float(snr[b][tb])); tms.append((tb - t0) * 1000.0 / FE); tbs.append(tb)
            ok4 = (min(rs) >= 0.45 and sum((r >= 0.65 and s >= 2.0) for r, s in zip(rs, sns)) >= 2
                   and all(abs(tms[bi] - exp[bi]) <= 6.0 for bi in range(3)))
            if ok4:
                if any(abs(last[4 + k] - ([t0] + tbs)[k]) <= 2 for k in range(4) if last[4 + k] >= 0):
                    continue
                err = sum(abs(tms[bi] - exp[bi]) for bi in range(3)) / 3.0
                if err <= 8.0 + 0.25 * dt:
                    cands.append((4, sum(rs) / 3.0 - 0.02 * err, ci, tms, tbs, min(rs)))
                continue
            if len(tracks[ci]) >= 3 and m[0] >= 3 and m[4] < MAX_C3 and ts - m[1] <= L4_TRACK_S:
                g = [bi for bi in range(3) if rs[bi] >= 0.62 and sns[bi] >= 2.2 and abs(tms[bi] - exp[bi]) <= 5.5]
                if len(g) == 2:
                    i1, i2 = g
                    if abs(tbs[i1] - tbs[i2]) > rad_lim[(oth[i1], oth[i2])]:
                        continue
                    e2 = (abs(tms[i1] - exp[i1]) + abs(tms[i2] - exp[i2])) / 2.0
                    if e2 <= 6.0 + 0.20 * dt:
                        ta = [tms[bi] if bi in g else np.nan for bi in range(3)]
                        ba = [tbs[bi] if bi in g else -1 for bi in range(3)]
                        cands.append((3, (rs[i1] + rs[i2]) / 2.0 - 0.02 * e2, ci, ta, ba, min(rs[i1], rs[i2])))
        c4 = [c for c in cands if c[0] == 4]
        use = c4 if c4 else cands
        if use:
            use.sort(key=lambda z: z[1], reverse=True)
            if len(use) > 1 and use[0][1] - use[1][1] < 0.06:
                n_amb += 1
                continue
            nb, _, ci, ta, ba, mr = use[0]
            tracks[ci].append((ts, ta[0], ta[1], ta[2], t0, ba[0], ba[1], ba[2], mr, nb))
            m = meta[ci]
            m[3] = ts
            if nb == 4:
                m[0] += 1; m[1] = ts; m[4] = 0
            else:
                m[4] += 1; n_c3 += 1
            for bi in range(3):
                if np.isfinite(ta[bi]):
                    m[2][bi].append(ta[bi])
                    if len(m[2][bi]) > 7:
                        del m[2][bi][0]
            if len(tracks[ci]) == 3:
                act.append(ci)
                if ci in sact:
                    sact.remove(ci)
            continue

        cb = []
        empty = False
        for b in oth:
            rad = rad_lim[(ref, b)]
            nv = fft_pearson(lg[ref], lg[b], t0, t0, rad, h=12)
            if nv is None:
                empty = True; break
            lp = find_peaks_greedy(nv, 0.58, 30)
            items = []
            for k in lp:
                tb = t0 - rad + int(k)
                s = float(snr[b][tb])
                if s >= 2.0:
                    items.append((float(nv[k]), (tb - t0) * 1000.0 / FE, tb, s))
            items.sort(reverse=True)
            items = items[:5]
            if not items:
                empty = True; break
            cb.append(items)
        if empty:
            continue
        ps = min(int(ts), du - 1)
        best = None
        for r0, tm0, tb0, s0 in cb[0]:
            for r1, tm1, tb1, s1 in cb[1]:
                if abs(tb0 - tb1) > rad_lim[(oth[0], oth[1])]:
                    continue
                for r2, tm2, tb2, s2 in cb[2]:
                    if abs(tb0 - tb2) > rad_lim[(oth[0], oth[2])] or abs(tb1 - tb2) > rad_lim[(oth[1], oth[2])]:
                        continue
                    if sum((r >= 0.68 and s >= 2.2) for r, s in ((r0, s0), (r1, s1), (r2, s2))) < 2:
                        continue
                    _, rm = solve_fast_check([tm0, tm1, tm2], pts_all[ps], pinv_all[ps], mean_all[ps])
                    if rm > 2.0:
                        continue
                    sc = (r0 + r1 + r2) / 3.0 - 0.05 * rm
                    if best is None or sc > best[0]:
                        best = (sc, [tm0, tm1, tm2], [tb0, tb1, tb2], min(r0, r1, r2))
        if best is not None:
            _, ta, ba, mr = best
            tracks.append([(ts, ta[0], ta[1], ta[2], t0, ba[0], ba[1], ba[2], mr, 4)])
            meta.append([1, ts, [[ta[0]], [ta[1]], [ta[2]]], ts, 0])
            sact.append(len(tracks) - 1)

    tarrs = [(i, np.array(tr, dtype=np.float64)) for i, tr in enumerate(tracks)
             if len(tr) >= MIN_PC and sum(1 for x in tr if x[9] == 4) >= MIN_P4]
    rows = []
    for t0 in range(20, du - GUARD - W_LEN + 1, 10):
        ps = min(t0, du - 1)
        rr = pts_all[ps, 0]
        for bi, (tid_b, rb) in enumerate(tarrs):
            pb = rb[rb[:, 0] < t0]
            if len(pb) < MIN_PC:
                continue
            p4b = pb[pb[:, 9] == 4]
            if len(p4b) < MIN_P4 or t0 - p4b[-1, 0] > L4_WIN_S:
                continue
            b1 = median_log_gap(pb, t0 - 20, t0 - 10)
            b2 = median_log_gap(pb, t0 - 10, t0)
            if b1 is None or b2 is None:
                continue
            if f4_ratio(pb, t0 - 20, t0 - 10)[0] < MIN_F4 or f4_ratio(pb, t0 - 10, t0)[0] < MIN_F4:
                continue
            mtb = np.median(p4b[-7:, 1:4], axis=0)
            ib = np.diff(pb[:, 0]); ib = ib[(ib >= 0.25) & (ib <= 2.0)]
            if len(ib) < 5 or not (0.30 <= float(np.median(ib)) <= 1.80):
                continue
            xb, rb_ms = solve_lbfgs(mtb, pts_all[ps], pinv_all[ps], mean_all[ps])
            if rb_ms > 2.5:
                continue
            ca = []
            for ai, (tid_a, ra) in enumerate(tarrs):
                if ai == bi:
                    continue
                pa = ra[ra[:, 0] < t0]
                if len(pa) < MIN_PC:
                    continue
                p4a = pa[pa[:, 9] == 4]
                if len(p4a) < MIN_P4 or t0 - p4a[-1, 0] > L4_WIN_S:
                    continue
                a1 = median_log_gap(pa, t0 - 20, t0 - 10)
                a2 = median_log_gap(pa, t0 - 10, t0)
                if a1 is None or a2 is None:
                    continue
                if f4_ratio(pa, t0 - 20, t0 - 10)[0] < MIN_F4 or f4_ratio(pa, t0 - 10, t0)[0] < MIN_F4:
                    continue
                mta = np.median(p4a[-7:, 1:4], axis=0)
                sep = float(np.linalg.norm(mta - mtb))
                if sep < 35.0:
                    continue
                ia = np.diff(pa[:, 0]); ia = ia[(ia >= 0.25) & (ia <= 2.0)]
                if len(ia) < 5 or not (0.30 <= float(np.median(ia)) <= 1.80):
                    continue
                xa, ra_ms = solve_lbfgs(mta, pts_all[ps], pinv_all[ps], mean_all[ps])
                if ra_ms > 2.5:
                    continue
                if shared_hits(pa, pb, t0 - 20, t0):
                    continue
                ina = pa[pa[:, 0] >= t0 - 20]
                ca.append((float(np.median(ina[:, 8])), len(ina), -tid_a, ai, a1[0], a2[0], sep, xa))
            if not ca:
                continue
            ca.sort(reverse=True)
            _, _, _, ai_s, a1v, a2v, sep, xa = ca[0]
            tid_a_s, ra_s = tarrs[ai_s]
            b3 = median_log_gap(rb, t0 + 4, t0 + 14)
            if b3 is None or f4_ratio(rb, t0 + 4, t0 + 14)[0] < MIN_F4:
                continue
            da_fut = None
            af1 = median_log_gap(ra_s, t0 + 14, t0 + 24)
            af2 = median_log_gap(ra_s, t0 + 24, t0 + 34)
            if (af1 is not None and af2 is not None
                    and f4_ratio(ra_s, t0 + 14, t0 + 24)[0] >= MIN_F4
                    and f4_ratio(ra_s, t0 + 24, t0 + 34)[0] >= MIN_F4):
                da_fut = float(np.clip(af2[0] - af1[0], -DA_MAX, DA_MAX))
            dc_lb = float((np.linalg.norm(xa - xb) + np.linalg.norm(xb - rr) - np.linalg.norm(xa - rr)) / V_SOUND)
            rows.append({
                "date": date_s, "file": fn, "t0_abs": int(st + t0), "tid_a": int(tid_a_s), "tid_b": int(tid_b),
                "b1": b1[0], "b2": b2[0], "b3": b3[0], "db_prev": b2[0] - b1[0],
                "a1": a1v, "a2": a2v, "da": float(np.clip(a2v - a1v, -DA_MAX, DA_MAX)),
                "da_fut": da_fut,
                "y": b3[0] - b2[0], "dc_lbfgs": dc_lb,
            })
    rows.sort(key=lambda r: (r["t0_abs"], r["tid_b"]))
    return {"date": date_s, "ref": ref, "n_peaks": len(pks), "n_c3": n_c3, "n_amb": n_amb,
            "qual_tracks": len(tarrs), "rows": rows}


def fit_svd_ridge(x_tr, y_tr, d_tr):
    uniq, cnts = np.unique(d_tr, return_counts=True)
    cmap = dict(zip(uniq, cnts))
    w = np.array([min(cmap[d], CAP_W) / cmap[d] for d in d_tr], dtype=np.float64)
    w = w * (len(y_tr) / np.sum(w))
    ws = np.sum(w)
    mu = np.sum(w[:, None] * x_tr, axis=0) / ws
    sd = np.maximum(np.sqrt(np.sum(w[:, None] * (x_tr - mu) ** 2, axis=0) / ws), 1e-8)
    z = (x_tr - mu) / sd
    D = np.column_stack([np.ones(len(y_tr)), z])
    sw = np.sqrt(w)
    p = x_tr.shape[1]
    pen = np.zeros((p, p + 1), dtype=np.float64)
    for j in range(p):
        pen[j, j + 1] = math.sqrt(RIDGE_PEN)
    A = np.vstack([D * sw[:, None], pen])
    b = np.concatenate([y_tr * sw, np.zeros(p)])
    u, s, vt = np.linalg.svd(A, full_matrices=False)
    beta = vt.T @ ((u.T @ b) / s)
    return mu, sd, beta


def lodo_svd(rows, keys):
    dates = np.array([r["date"] for r in rows])
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    x = np.column_stack([[r[k] for r in rows] for k in keys]).astype(np.float64)
    uniq = sorted(set(dates))
    per_d = {}
    for d in uniq:
        te = dates == d
        mu, sd, beta = fit_svd_ridge(x[~te], y[~te], dates[~te])
        pred = beta[0] + ((x[te] - mu) / sd) @ beta[1:]
        slope_last = float(beta[-1] / sd[-1])
        per_d[d] = (int(te.sum()), float(np.mean((y[te] - pred) ** 2)), slope_last)
    ws = np.array([min(per_d[d][0], CAP_W) for d in uniq], dtype=np.float64)
    vs = np.array([per_d[d][1] for d in uniq], dtype=np.float64)
    return float(np.sum(ws * vs) / np.sum(ws)), per_d


def persistence_mse(rows):
    dates = np.array([r["date"] for r in rows])
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    uniq = sorted(set(dates))
    ws = np.array([min(int(np.sum(dates == d)), CAP_W) for d in uniq], dtype=np.float64)
    vs = np.array([float(np.mean(y[dates == d] ** 2)) for d in uniq], dtype=np.float64)
    return float(np.sum(ws * vs) / np.sum(ws))


def shift_perm_svd(rows, n_perm=999, seed=20261221):
    """Independent within-date circular-shift permutation test using augmented SVD."""
    dates = np.array([r["date"] for r in rows])
    da = np.array([r["da"] for r in rows], dtype=np.float64)
    uniq = sorted(set(dates))
    if len(uniq) < 2:
        return None
    m0, _ = lodo_svd(rows, ["b2", "db_prev"])
    m1, _ = lodo_svd(rows, ["b2", "db_prev", "da"])
    obs = m0 - m1
    by_d = {d: np.flatnonzero(dates == d) for d in uniq}
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(n_perm):
        perm = [dict(r) for r in rows]
        for inds in by_d.values():
            shifted = np.roll(da[inds], int(rng.integers(0, len(inds))))
            for ii, val in zip(inds, shifted):
                perm[ii]["da"] = float(val)
        pm1, _ = lodo_svd(perm, ["b2", "db_prev", "da"])
        if (m0 - pm1) >= obs:
            ge += 1
    return (1 + ge) / (n_perm + 1.0)


def placebo_future_svd(rows):
    """Independent reverse-time future-A placebo using augmented SVD."""
    fut = [r for r in rows if r.get("da_fut") is not None]
    ds = sorted({r["date"] for r in fut})
    if len(ds) < 2:
        return None
    f0, _ = lodo_svd(fut, ["b2", "db_prev"])
    fp, _ = lodo_svd(fut, ["b2", "db_prev", "da"])
    ff, _ = lodo_svd(fut, ["b2", "db_prev", "da_fut"])
    return {"n_dates": len(ds), "n_rows": len(fut), "saving_past": f0 - fp, "saving_future": f0 - ff}


def load_tsv_rows(tsv_path, is_primary=False):
    rows = []
    with tsv_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            row = {
                "wave": r.get("wave", ""),
                "date": r["date"],
                "file": r["file"],
                "t0_abs": int(r["t0_abs"]),
                "tid_a": int(r["tid_a"]),
                "tid_b": int(r["tid_b"]),
                "b1": float(r["b1"]),
                "b2": float(r["b2"]),
                "b3": float(r["b3"]),
                "db_prev": float(r["db_prev"]),
                "a1": float(r["a1"]),
                "a2": float(r["a2"]),
                "da": float(r["da"]),
                "y": float(r["y"]),
            }
            if is_primary:
                row["dcausal_lbfgs_s"] = float(r["dcausal_lbfgs_s"])
                row["causal_verified"] = int(r["causal_verified"])
                dfut = r.get("da_fut", "").strip()
                row["da_fut"] = None if not dfut else float(dfut)
            else:
                row["dc_lbfgs"] = float(r["dc_lbfgs"])
                dfut = r.get("da_fut", "").strip()
                row["da_fut"] = None if not dfut else float(dfut)
            rows.append(row)
    return rows


def verify_row_arith(rows):
    seen = set()
    max_err = 0.0
    for r in rows:
        key = (r["date"], r["file"], r["t0_abs"], r["tid_b"])
        if key in seen:
            raise ValueError(f"Duplicate row key: {key}")
        seen.add(key)
        max_err = max(
            max_err,
            abs((r["b2"] - r["b1"]) - r["db_prev"]),
            abs((r["b3"] - r["b2"]) - r["y"]),
            abs(max(-DA_MAX, min(DA_MAX, r["a2"] - r["a1"])) - r["da"]),
        )
    if max_err > 1e-12:
        raise ValueError(f"Row arithmetic mismatch: max_err={max_err}")
    return max_err


def match_against_primary(checker_rows, primary_rows):
    p_by_t = {}
    for r in primary_rows:
        p_by_t.setdefault((r["date"], r["file"], r["t0_abs"]), []).append(r)
    matched = 0
    max_dy = max_dda = max_ddc = 0.0
    for r in checker_rows:
        cands = p_by_t.get((r["date"], r["file"], r["t0_abs"]), [])
        if cands:
            best = min(cands, key=lambda q: abs(q["b2"] - r["b2"]) + abs(q["a2"] - r["a2"]))
            if abs(best["b2"] - r["b2"]) < 1e-3 and abs(best["a2"] - r["a2"]) < 1e-3:
                matched += 1
                max_dy = max(max_dy, abs(best["y"] - r["y"]))
                max_dda = max(max_dda, abs(best["da"] - r["da"]))
                max_ddc = max(max_ddc, abs(best["dcausal_lbfgs_s"] - r["dc_lbfgs"]))
    return {"matched": matched, "n_checker": len(checker_rows), "n_primary": len(primary_rows),
            "max_dy": max_dy, "max_dda": max_dda, "max_ddc_lb": max_ddc}


def summarize_svd_subset(rows, label, run_perm=True):
    ds = sorted({r["date"] for r in rows})
    if len(ds) < 2:
        return {"label": label, "n_rows": len(rows), "n_dates": len(ds)}
    m0, pd0 = lodo_svd(rows, ["b2", "db_prev"])
    m1, pd1 = lodo_svd(rows, ["b2", "db_prev", "da"])
    slopes = [pd1[d][2] for d in ds]
    out = {
        "label": label,
        "n_rows": len(rows),
        "n_dates": len(ds),
        "mse_pers": persistence_mse(rows),
        "mse0_svd": m0,
        "mse1_svd": m1,
        "saving_svd": m0 - m1,
        "pos_folds": sum(s > 0 for s in slopes),
        "median_slope": float(np.median(slopes)),
        "p_shift_svd": shift_perm_svd(rows) if run_perm else None,
        "placebo_future_svd": placebo_future_svd(rows),
        "per_date": {d: {"n": pd0[d][0], "mse0": pd0[d][1], "mse1": pd1[d][1],
                         "saving": pd0[d][1] - pd1[d][1], "slope": pd1[d][2]} for d in ds},
    }
    return out


def run_offline_replay(checker_tsv, primary_tsv, json_out=None):
    c_sha = hashlib.sha256(checker_tsv.read_bytes()).hexdigest()
    crows = load_tsv_rows(checker_tsv, is_primary=False)
    c_err = verify_row_arith(crows)
    c148 = [r for r in crows if r["dc_lbfgs"] <= DC_LIMIT]

    print(f"Checker table: {checker_tsv.name} | SHA-256: {c_sha}")
    print(f"Checker rows: {len(crows)} eligible, {len(c148)} with dc_lbfgs <= {DC_LIMIT:.1f} s "
          f"across {len({r['date'] for r in c148})} dates | max_arith_err={c_err:.2e}")

    res_c148 = summarize_svd_subset(c148, "checker_dc_le4", run_perm=True)
    res_call = summarize_svd_subset(crows, "checker_all_elig", run_perm=True)
    print(f"CHECKER SVD (dc<=4, n={res_c148['n_rows']}): M0={res_c148['mse0_svd']:.6f} "
          f"M1={res_c148['mse1_svd']:.6f} saving={res_c148['saving_svd']:+.6f} "
          f"pers={res_c148['mse_pers']:.6f} pos_folds={res_c148['pos_folds']}/{res_c148['n_dates']} "
          f"p_shift={res_c148['p_shift_svd']:.3f}")
    print(f"CHECKER SVD (all,   n={res_call['n_rows']}): M0={res_call['mse0_svd']:.6f} "
          f"M1={res_call['mse1_svd']:.6f} saving={res_call['saving_svd']:+.6f} "
          f"p_shift={res_call['p_shift_svd']:.3f}")

    out = {"checker_tsv_sha256": c_sha, "checker_dc_le4": res_c148, "checker_all_elig": res_call}
    if primary_tsv is not None and primary_tsv.exists():
        p_sha = hashlib.sha256(primary_tsv.read_bytes()).hexdigest()
        prows = load_tsv_rows(primary_tsv, is_primary=True)
        verify_row_arith(prows)
        ms = match_against_primary(crows, prows)
        print(f"MATCH vs primary ({primary_tsv.name}, SHA-256 {p_sha[:12]}...): "
              f"{ms['matched']}/{ms['n_checker']} checker, {ms['n_primary']} primary, "
              f"max|dy|={ms['max_dy']:.3f} max|dda|={ms['max_dda']:.3f} max|ddc_lb|={ms['max_ddc_lb']:.3f}")
        pcausal = [r for r in prows if r["causal_verified"] == 1]
        res_pc = summarize_svd_subset(pcausal, "primary_causal_svd", run_perm=True)
        plc = res_pc["placebo_future_svd"]
        print(f"SVD ON PRIMARY CAUSAL (n={res_pc['n_rows']}): M0={res_pc['mse0_svd']:.9f} "
              f"M1={res_pc['mse1_svd']:.9f} saving={res_pc['saving_svd']:+.9f} "
              f"p_shift={res_pc['p_shift_svd']:.3f} "
              f"placebo_past={plc['saving_past']:+.6f} placebo_fut={plc['saving_future']:+.6f} (n={plc['n_rows']})")
        out["match_summary"] = ms
        out["svd_on_primary_causal"] = res_pc
    if json_out:
        json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("env_dir", nargs="?", type=Path, default=None,
                    help="External folder for temporary *_c.npz independent envelopes (live mode)")
    ap.add_argument("--wave", choices=("calib", "wave1", "wave2", "both"), default="wave1")
    ap.add_argument("--local-dir", type=Path, default=None,
                    help="Optional folder with full local HDF5 files (otherwise streams via HTTPS)")
    ap.add_argument("--keep-env", action="store_true",
                    help="Keep newly extracted *_c.npz envelope files")
    ap.add_argument("--no-score", action="store_true",
                    help="Live mode: print tracking and decoy counts only without coupling scores")
    ap.add_argument("--replay-tsv", type=Path, nargs="?",
                    const=Path(__file__).with_name("s09-3of4-pace-check-rows.tsv"), default=None,
                    help="Offline mode: verify committed checker TSV (default s09-3of4-pace-check-rows.tsv)")
    ap.add_argument("--primary-tsv", type=Path,
                    default=Path(__file__).with_name("s09-3of4-pace-rows.tsv"),
                    help="Primary TSV for row-match and SVD replay in --replay-tsv mode")
    ap.add_argument("--compare-json", type=Path, default=None, help="Primary JSON to compare against (live mode)")
    ap.add_argument("--json-out", type=Path, default=None)
    opts = ap.parse_args()

    if opts.replay_tsv is not None:
        run_offline_replay(opts.replay_tsv, opts.primary_tsv, json_out=opts.json_out)
        return

    if opts.env_dir is None:
        ap.error("Provide env_dir for live extraction/verification, or --replay-tsv for offline replay.")

    specs = (CALIB_LIST if opts.wave == "calib"
             else WAVE1_LIST if opts.wave == "wave1"
             else WAVE2_LIST if opts.wave == "wave2"
             else WAVE1_LIST + WAVE2_LIST)

    transport = None if opts.local_dir is not None else IndepHTTPSConn()
    all_rows = []
    reps = []
    try:
        for spec in specs:
            tag = f"{spec[0]}_{spec[1][:20]}_{spec[2]}_{spec[3]}"
            ep = opts.env_dir / f"{tag}_c.npz"
            created_here = False
            if not ep.exists():
                ep_res, status = extract_env_indep(transport, spec, ep, local_dir=opts.local_dir)
                if ep_res is None:
                    print(f"SKIP {tag}: {status}", flush=True)
                    reps.append({"date": spec[0], "file": spec[1], "status": status})
                    continue
                created_here = True
            r = check_env(ep, spec, decoy_shifts=None)
            d_cd = check_env(ep, spec, decoy_shifts={"C": 3, "D": 7})
            d_b1 = check_env(ep, spec, decoy_shifts={"B": 5})
            alt_b = "A" if r["ref"] == "B" else "B"
            d_alt = check_env(ep, spec, decoy_shifts={alt_b: 5}) if alt_b != "B" else d_b1
            print(f"CHECK {spec[0]} ({spec[1][:20]}): ref={r['ref']} pks={r['n_peaks']} qt={r['qual_tracks']} "
                  f"elig={len(r['rows'])} dCD={len(d_cd['rows'])} dB5={len(d_b1['rows'])} "
                  f"dNonRef({alt_b}+5)={len(d_alt['rows'])}", flush=True)
            reps.append({
                "date": spec[0], "file": spec[1], "ref": r["ref"], "status": "ok",
                "n_peaks": r["n_peaks"], "elig": len(r["rows"]),
                "decoy_cd": len(d_cd["rows"]), "decoy_b5": len(d_b1["rows"]),
                "decoy_nonref_buoy": alt_b, "decoy_nonref": len(d_alt["rows"]),
            })
            all_rows.extend(r["rows"])
            if created_here and not opts.keep_env and ep.exists():
                ep.unlink()
    finally:
        if transport is not None:
            transport.close()

    out = {"dates": reps, "rows": all_rows}
    if not opts.no_score and len({r["date"] for r in all_rows}) >= 2:
        c148 = [r for r in all_rows if r["dc_lbfgs"] <= DC_LIMIT]
        out["checker_dc_le4"] = summarize_svd_subset(c148, "checker_dc_le4", run_perm=True)
        out["checker_all_elig"] = summarize_svd_subset(all_rows, "checker_all_elig", run_perm=True)
        print("CHECKER SVD (dc<=4):", json.dumps(out["checker_dc_le4"], indent=2))
    if opts.compare_json and opts.compare_json.exists():
        prim = json.loads(opts.compare_json.read_text(encoding="utf-8"))
        ms = match_against_primary(all_rows, prim.get("rows", []))
        print(f"MATCH vs primary: {ms['matched']}/{ms['n_checker']} checker, {ms['n_primary']} primary, "
              f"max|dy|={ms['max_dy']:.2e} max|dda|={ms['max_dda']:.2e} max|ddc_lb|={ms['max_ddc_lb']:.2e}")
        out["match_summary"] = ms
        pcausal = [r for r in prim.get("rows", []) if r["causal_verified"] == 1]
        if not opts.no_score and len({r["date"] for r in pcausal}) >= 2:
            res_pc = summarize_svd_subset(pcausal, "primary_causal_svd", run_perm=True)
            pm0 = prim["eval_causal"]["mse0"]
            pm1 = prim["eval_causal"]["mse1"]
            print(f"SVD LODO on primary causal ({len(pcausal)} rows): "
                  f"M0={res_pc['mse0_svd']:.9f} (diff={abs(res_pc['mse0_svd']-pm0):.2e}) "
                  f"M1={res_pc['mse1_svd']:.9f} (diff={abs(res_pc['mse1_svd']-pm1):.2e}) "
                  f"saving={res_pc['saving_svd']:.9f} p_shift={res_pc['p_shift_svd']:.3f}")
            out["svd_on_primary_causal"] = res_pc
    if opts.json_out:
        opts.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
