"""Primary pre-registered script for S09 multi-hour 3-of-4 continuation pace coupling.

Initializes sperm-whale click tracks ONLY on strict 4-buoy 3D TDOA closure (<= 2.0 ms),
then permits bounded ref+2-of-3 continuation during temporary single-buoy dropouts
(max_consec_3of4 = 4, last4_max = 12.0 s, min_frac4_win = 0.40) across wide-baseline
multi-hour S09 WhaleSonic HDF5 recordings strictly disjoint from T-1030 and earlier PRs.

Streams via a single persistent HTTP/1.1 keep-alive connection with byte-range reads and
stores zero raw audio on disk (only temporary compressed 2 kHz envelopes, cleaned after
each date). See experiments/s09-3of4-pace-plan.md for the frozen protocol.
"""
import argparse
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
BASE_PATH = "/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
BLOCK = 262144
RATE = 100000
DS = 50
FS_E = RATE // DS  # 2000 Hz (0.5 ms bins)
C_SOUND = 1469.1   # m/s from WhaleSonic bottom_hydrophones.yaml
BUOYS = ("A", "B", "C", "D")
W_SEC = 10
G_SEC = 4
RIDGE_LAMBDA = 20.0
WEIGHT_CAP = 10.0
CLIP_DA = 0.5

# Frozen 3-of-4 continuation parameters (calibrated exclusively on spent 2024-01-01 [240, 720))
MAX_CONSEC_3OF4 = 4
LAST4_CONT_MAX_S = 12.0
LAST4_WIN_MAX_S = 15.0
MIN_FRAC4_WIN = 0.40
MIN_PAST_CLICKS = 10
MIN_PAST_N4 = 6
CAUSAL_MAX_S = 4.0
SOLVER_AGREE_S = 0.5

# Calibration slice (already spent in T-1030; excluded from held-out scoring)
CALIB_SPEC = [("2024-01-01", "2024-01-01--17-01-42--00-25-39.hdf5", 240, 480)]

# Frozen Wave 1 held-out wide-baseline segments (7 independent dates, 12,240 s = 3.40 h)
WAVE1_SPECS = [
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 180, 1320),
    ("2023-12-11", "2023-12-11--09-49-30--01-02-50.hdf5", 840, 1500),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 480, 1800),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 1800, 1800),
    ("2024-01-02", "2024-01-02--18-17-17--01-06-01.hdf5", 1740, 1800),
    ("2024-01-04", "2024-01-04--20-55-35--00-56-36.hdf5", 1740, 1620),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 4200, 2400),
]

# Frozen Wave 2 reserve (executed ONLY if Wave 1 < 100 causally verified windows or < 5 dates)
WAVE2_SPECS = [
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 3240, 600),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 2940, 780),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 3600, 1800),
    ("2024-01-04", "2024-01-04--17-32-53--01-15-57.hdf5", 240, 1800),
    ("2024-01-08", "2024-01-08--16-57-00--00-51-16.hdf5", 840, 1200),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 7500, 3600),
]

SOS_SW = signal.butter(4, (1500, 12000), "bandpass", fs=RATE, output="sos")
SOS_VH = signal.butter(4, (15000, 35000), "bandpass", fs=RATE, output="sos")


class KeepAliveConn:
    """Single persistent HTTP/1.1 keep-alive connection shared across range reads."""

    def __init__(self, host=HOST):
        self.host = host
        self.conn = None
        self.bytes_rx = 0

    def close(self):
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def fetch(self, path, pos, size):
        end = pos + size - 1
        last_err = None
        for attempt in range(8):
            try:
                if self.conn is None:
                    self.conn = http.client.HTTPSConnection(self.host, timeout=120)
                self.conn.request(
                    "GET", path,
                    headers={"Range": f"bytes={pos}-{end}", "Connection": "keep-alive"},
                )
                resp = self.conn.getresponse()
                data = resp.read()
                if resp.status != 206 or len(data) != size:
                    raise OSError(f"HTTP status={resp.status} len={len(data)} want={size}")
                cr = resp.getheader("Content-Range") or ""
                prefix = f"bytes {pos}-{end}/"
                if not cr.startswith(prefix):
                    raise OSError(f"Bad Content-Range: {cr}")
                tot = int(cr[len(prefix):])
                self.bytes_rx += len(data)
                if (resp.getheader("Connection") or "").lower() == "close":
                    self.close()
                return data, tot
            except Exception as e:
                last_err = e
                self.close()
                time.sleep(min(30.0, 2.0 * (attempt + 1)))
        raise OSError(f"Range fetch failed {pos}-{end}: {last_err}")


class KeepAliveHDF5(io.RawIOBase):
    """Byte-range HDF5 reader backed by KeepAliveConn."""

    def __init__(self, kconn, filename):
        self.kc = kconn
        self.path = BASE_PATH + filename
        self.pos = 0
        self.cache = {}
        self.audio = []
        d, tot = self.kc.fetch(self.path, 0, BLOCK)
        self.size = tot
        self.cache[0] = d

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, buf):
        start, stop = self.pos, min(self.pos + len(buf), self.size)
        if start >= stop:
            return 0
        for offset, data in self.audio:
            if offset <= start and stop <= offset + len(data):
                buf[:stop - start] = data[start - offset:stop - offset]
                self.pos = stop
                return stop - start
        while self.pos < stop:
            base = self.pos // BLOCK * BLOCK
            if base not in self.cache:
                d, _ = self.kc.fetch(self.path, base, min(BLOCK, self.size - base))
                self.cache[base] = d
            piece = self.cache[base][self.pos - base:stop - base]
            i = self.pos - start
            buf[i:i + len(piece)] = piece
            self.pos += len(piece)
        return stop - start

    def piece(self, channel, start_sec, dur_sec):
        chunks = []
        for j in range(start_sec, start_sec + dur_sec):
            info = channel.id.get_chunk_info_by_coord((j * RATE,))
            p = info.byte_offset
            chunks.append((p, p + info.size))
        spans = []
        for left, right in sorted(chunks):
            if spans and left - spans[-1][1] <= 100000 and right - spans[-1][0] <= 32000000:
                spans[-1][1] = right
            else:
                spans.append([left, right])
        self.audio = [(p, self.kc.fetch(self.path, p, q - p)[0]) for p, q in spans]
        samples = channel[start_sec * RATE:(start_sec + dur_sec) * RATE]
        self.audio.clear()
        return samples


def spec_tag(spec):
    date_s, fn, st, du = spec
    return f"{date_s}_{fn[:20]}_{st}_{du}"


def env_from_raw_chunk(raw_f32, zi_sw, zi_vh):
    x = np.asarray(raw_f32, dtype=np.float64)
    ysw, zi_sw = signal.sosfilt(SOS_SW, x, zi=zi_sw)
    yvh, zi_vh = signal.sosfilt(SOS_VH, x, zi=zi_vh)
    esw = np.sqrt(np.mean(ysw.reshape(-1, DS) ** 2, axis=1)).astype("<f4")
    evh = np.sqrt(np.mean(yvh.reshape(-1, DS) ** 2, axis=1)).astype("<f4")
    return esw, evh, zi_sw, zi_vh


def stream_spec_to_env(kconn, spec, out_npz, local_dir=None, chunk_sec=120):
    """Stream one segment into compressed 2 kHz envelopes without writing raw audio to disk."""
    date_s, fn, st, du = spec
    local_path = (local_dir / fn) if (local_dir is not None and (local_dir / fn).exists()) else None
    src = local_path if local_path is not None else KeepAliveHDF5(kconn, fn)
    save = {}
    raw_hashes = {}
    t_start = time.time()
    rx0 = kconn.bytes_rx if kconn is not None else 0
    with h5py.File(src, "r") as f:
        for b in BUOYS:
            rk = f"recorders/Rec-{b}"
            if rk not in f or "channels/Tetra-Top" not in f[rk] or "track" not in f[rk]:
                return None, raw_hashes, f"missing_{b}"
            g = f[rk]
            ch = g["channels/Tetra-Top"]
            if ch.shape[0] < (st + du) * RATE:
                return None, raw_hashes, f"too_short_{b}"
            pos = np.column_stack([g["track"][k][st:st + du] for k in "xyz"]).astype("<f8")
            if pos.shape != (du, 3) or not np.all(np.isfinite(pos)):
                return None, raw_hashes, f"bad_track_{b}"
            save[f"pos_{b}"] = pos
            esw = np.empty(du * FS_E, dtype="<f4")
            evh = np.empty(du * FS_E, dtype="<f4")
            zi_sw = np.zeros((SOS_SW.shape[0], 2), dtype=np.float64)
            zi_vh = np.zeros((SOS_VH.shape[0], 2), dtype=np.float64)
            h = hashlib.sha256()
            for off in range(0, du, chunk_sec):
                d = min(chunk_sec, du - off)
                raw = (ch[(st + off) * RATE:(st + off + d) * RATE]
                       if local_path is not None else src.piece(ch, st + off, d))
                arr = np.asarray(raw, dtype="<f4")
                if not np.all(np.isfinite(arr)):
                    return None, raw_hashes, f"nonfinite_{b}"
                h.update(arr.tobytes())
                sw_c, vh_c, zi_sw, zi_vh = env_from_raw_chunk(arr, zi_sw, zi_vh)
                esw[off * FS_E:(off + d) * FS_E] = sw_c
                evh[off * FS_E:(off + d) * FS_E] = vh_c
            save[f"sw_{b}"] = esw
            save[f"vh_{b}"] = evh
            raw_hashes[b] = h.hexdigest()
    out_npz.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out_npz, **save)
    dt = time.time() - t_start
    rx_mb = ((kconn.bytes_rx - rx0) / 1e6) if kconn is not None else 0.0
    print(f"  streamed {spec_tag(spec)} in {dt:.1f}s ({rx_mb:.1f} MB)", flush=True)
    return out_npz, raw_hashes, "ok"


def xcorr_local(log_ref, log_oth, t0, center, rad, h=12):
    tm = log_ref[t0 - h:t0 + h + 1]
    tm = tm - tm.mean()
    tn = float(np.linalg.norm(tm))
    if tn < 1e-9:
        return 0.0, 0.0, center
    seg = log_oth[center - rad - h:center + rad + h + 1]
    cc = np.correlate(seg - seg.mean(), tm, mode="valid")
    cs1 = np.concatenate([[0.0], np.cumsum(seg)])
    cs2 = np.concatenate([[0.0], np.cumsum(seg * seg)])
    n = len(tm)
    var = np.maximum((cs2[n:] - cs2[:-n]) - (cs1[n:] - cs1[:-n]) ** 2 / n, 1e-12)
    ncc = cc / (np.sqrt(var) * tn)
    k = int(np.argmax(ncc))
    tb = center - rad + k
    return float(ncc[k]), (tb - t0) * 1000.0 / FS_E, tb


def topk_xcorr(log_ref, log_oth, snr_oth, t0, rad, h=12, kmax=5, rmin=0.58, smin=2.0):
    tm = log_ref[t0 - h:t0 + h + 1]
    tm = tm - tm.mean()
    tn = float(np.linalg.norm(tm))
    if tn < 1e-9:
        return []
    seg = log_oth[t0 - rad - h:t0 + rad + h + 1]
    cc = np.correlate(seg - seg.mean(), tm, mode="valid")
    cs1 = np.concatenate([[0.0], np.cumsum(seg)])
    cs2 = np.concatenate([[0.0], np.cumsum(seg * seg)])
    n = len(tm)
    var = np.maximum((cs2[n:] - cs2[:-n]) - (cs1[n:] - cs1[:-n]) ** 2 / n, 1e-12)
    ncc = cc / (np.sqrt(var) * tn)
    pks, _ = signal.find_peaks(ncc, height=rmin, distance=30)
    out = []
    for k in pks:
        tb = t0 - rad + int(k)
        s = float(snr_oth[tb])
        if s >= smin:
            out.append((float(ncc[k]), (tb - t0) * 1000.0 / FS_E, tb, s))
    out.sort(reverse=True)
    return out[:kmax]


def precompute_geom(pos, ref, others, du):
    pbs = np.array([[pos[b][t] for b in [ref] + others] for t in range(du)], dtype=np.float64)
    pinvs = np.empty((du, 3, 3), dtype=np.float64)
    means = pbs.mean(axis=1)
    for t in range(du):
        pinvs[t] = np.linalg.pinv(pbs[t, 1:] - pbs[t, 0])
    return pbs, pinvs, means


def loc3d_trf(taus_ms, pb, pinv, mean_p):
    td = np.asarray(taus_ms, dtype=np.float64) * (C_SOUND / 1000.0)
    u = pinv @ (-td)
    un = float(np.linalg.norm(u))
    u = (u / un) if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    x0 = mean_p + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    x0[2] = float(np.clip(x0[2], -500.0, -5.0))
    p0 = pb[0]
    pi = pb[1:]

    def fun(x):
        return (np.linalg.norm(pi - x, axis=1) - np.linalg.norm(p0 - x)) - td

    def jac(x):
        d0 = x - p0
        r0 = float(np.linalg.norm(d0)) + 1e-9
        di = x[None, :] - pi
        ri = np.linalg.norm(di, axis=1)[:, None] + 1e-9
        return (di / ri) - (d0 / r0)[None, :]

    lb = np.array([mean_p[0] - 25000.0, mean_p[1] - 25000.0, -600.0])
    ub = np.array([mean_p[0] + 25000.0, mean_p[1] + 25000.0, -1.0])
    sol = optimize.least_squares(
        fun, x0, jac=jac,
        bounds=(lb, ub),
        max_nfev=40,
    )
    return sol.x, float(np.linalg.norm(sol.fun) / C_SOUND * 1000.0)


def loc3d_fast(taus_ms, pb, pinv, mean_p):
    td = np.asarray(taus_ms, dtype=np.float64) * (C_SOUND / 1000.0)
    u = pinv @ (-td)
    un = float(np.linalg.norm(u))
    u = (u / un) if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    x = mean_p + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    x[2] = float(np.clip(x[2], -500.0, -5.0))
    lb = np.array([mean_p[0] - 25000.0, mean_p[1] - 25000.0, -600.0])
    ub = np.array([mean_p[0] + 25000.0, mean_p[1] + 25000.0, -1.0])
    p0 = pb[0]
    pi = pb[1:]
    eye3 = np.eye(3)
    lam = 1.0
    d0 = x - p0
    r0 = math.sqrt(d0[0] * d0[0] + d0[1] * d0[1] + d0[2] * d0[2]) + 1e-9
    di = pi - x
    ri = np.sqrt(np.sum(di * di, axis=1)) + 1e-9
    res = (ri - r0) - td
    cost = float(np.dot(res, res))
    for _ in range(18):
        if cost < 1e-6:
            break
        J = (-di / ri[:, None]) - (d0 / r0)[None, :]
        jtj = J.T @ J
        jtr = J.T @ res
        accepted = False
        for _ in range(4):
            try:
                step = -np.linalg.solve(jtj + lam * eye3, jtr)
            except np.linalg.LinAlgError:
                lam *= 10.0
                continue
            xn = np.clip(x + step, lb, ub)
            dn0 = xn - p0
            rn0 = math.sqrt(dn0[0] * dn0[0] + dn0[1] * dn0[1] + dn0[2] * dn0[2]) + 1e-9
            dni = pi - xn
            rni = np.sqrt(np.sum(dni * dni, axis=1)) + 1e-9
            res_n = (rni - rn0) - td
            cost_n = float(np.dot(res_n, res_n))
            if cost_n < cost:
                x, d0, r0, di, ri, res = xn, dn0, rn0, dni, rni, res_n
                moved = cost - cost_n
                cost = cost_n
                lam = max(lam * 0.25, 1e-7)
                accepted = True
                break
            lam = min(lam * 8.0, 1e8)
        if not accepted or moved < 1e-6:
            break
    res_ms = math.sqrt(max(cost, 0.0)) / C_SOUND * 1000.0
    if res_ms <= 5.0:
        return loc3d_trf(taus_ms, pb, pinv, mean_p)
    return x, res_ms


def loc3d_lbfgs(taus_ms, pb, pinv, mean_p):
    td = np.asarray(taus_ms, dtype=np.float64) * (C_SOUND / 1000.0)
    u = pinv @ (-td)
    un = float(np.linalg.norm(u))
    u = (u / un) if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    x0 = mean_p + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    x0[2] = float(np.clip(x0[2], -500.0, -5.0))
    p0 = pb[0]
    pi = pb[1:]

    def obj(x):
        d0 = x - p0
        r0 = float(np.linalg.norm(d0)) + 1e-9
        di = x[None, :] - pi
        ri = np.linalg.norm(di, axis=1) + 1e-9
        diff = (ri - r0) - td
        J = (di / ri[:, None]) - (d0 / r0)[None, :]
        return float(np.dot(diff, diff)), 2.0 * (J.T @ diff)

    res = optimize.minimize(
        obj, x0, jac=True, method="L-BFGS-B",
        bounds=[(mean_p[0] - 25000.0, mean_p[0] + 25000.0),
                (mean_p[1] - 25000.0, mean_p[1] + 25000.0),
                (-600.0, -1.0)],
        options={"ftol": 1e-13, "gtol": 1e-10},
    )
    return res.x, float(math.sqrt(max(res.fun, 0.0)) / C_SOUND * 1000.0)


def win_stats(arr, t_start, t_end, min_n=3):
    ts = arr[:, 0]
    dts = np.diff(ts)
    m = ((ts[1:] >= t_start) & (ts[1:] < t_end) &
         (ts[:-1] >= t_start - 2.0) & (dts >= 0.25) & (dts <= 2.0))
    n_ok = int(m.sum())
    if n_ok < min_n:
        return None
    return float(np.log(np.median(dts[m]))), n_ok


def win_frac4(arr, t_start, t_end):
    sub = arr[(arr[:, 0] >= t_start) & (arr[:, 0] < t_end)]
    if len(sub) == 0:
        return 0.0, 0, 0
    n4 = int(np.sum(sub[:, 9] == 4))
    return n4 / len(sub), n4, len(sub)


def has_multibuoy_shared(arr_a, arr_b, t_lo, t_hi, tol_bins=6):
    sa = arr_a[(arr_a[:, 0] >= t_lo) & (arr_a[:, 0] < t_hi)]
    sb = arr_b[(arr_b[:, 0] >= t_lo) & (arr_b[:, 0] < t_hi)]
    for ra in sa:
        for rb in sb:
            if abs(ra[4] - rb[4]) > 1000:
                continue
            if sum((ra[col] >= 0 and rb[col] >= 0 and abs(ra[col] - rb[col]) <= tol_bins)
                   for col in (4, 5, 6, 7)) >= 2:
                return True
    return False


def analyze_env(env_npz, spec, decoy_shifts=None, mode="3of4"):
    """Track and extract eligible paired windows from a 2 kHz envelope archive."""
    date_s, fn, st, du = spec
    data = np.load(env_npz)
    pos = {b: data[f"pos_{b}"].astype(np.float64) for b in BUOYS}
    env_sw = {b: data[f"sw_{b}"].astype(np.float64) for b in BUOYS}
    env_vh = {b: data[f"vh_{b}"].astype(np.float64) for b in BUOYS}
    if decoy_shifts:
        for b, sh in decoy_shifts.items():
            env_sw[b] = np.roll(env_sw[b], sh * FS_E)
            env_vh[b] = np.roll(env_vh[b], sh * FS_E)

    ref = min(BUOYS, key=lambda b: float(np.median(env_sw[b][:20 * FS_E])))
    others = [b for b in BUOYS if b != ref]

    snr = {}
    for b in BUOYS:
        bs = np.median(env_sw[b].reshape(-1, FS_E), axis=1)
        bp = np.concatenate([[bs[0]], bs[:-1]])
        snr[b] = env_sw[b] / np.maximum(np.repeat(bp, FS_E), 1e-12)
    logs = {b: np.log1p(snr[b]) for b in BUOYS}

    lim = {(b1, b2): int(np.ceil((np.linalg.norm(pos[b1] - pos[b2], axis=1).max() + 15.0) / 1450.0 * FS_E))
           for b1 in BUOYS for b2 in BUOYS if b1 != b2}
    ml = max(lim.values()) + 40
    pbs, pinvs, means = precompute_geom(pos, ref, others, du)

    idx, _ = signal.find_peaks(snr[ref], height=3.0, distance=int(0.025 * FS_E))
    idx = idx[(idx >= ml) & (idx < len(snr[ref]) - ml)]
    n_raw = len(idx)
    offs = np.arange(-10, 11)
    if len(idx):
        sv = 10.0 * np.log10(
            (np.sum(env_sw[ref][idx[:, None] + offs] ** 2, axis=1) + 1e-12) /
            (np.sum(env_vh[ref][idx[:, None] + offs] ** 2, axis=1) + 1e-12)
        )
        idx = idx[sv >= 6.0]
    n_sw = len(idx)

    tracks = []
    # tmeta: [n4_total, last4_t, [last7_tau_0, last7_tau_1, last7_tau_2], last_t, consec3]
    tmeta = []
    active = []
    short_active = []
    n_3of4_cont = 0
    n_ambig = 0
    allow_3of4 = (mode == "3of4")

    for ev_i, t0 in enumerate(idx):
        t0 = int(t0)
        t_sec = t0 / FS_E
        if (ev_i & 63) == 0:
            active[:] = [ci for ci in active if t_sec - tmeta[ci][3] <= 45.0]
            short_active[:] = [ci for ci in short_active if len(tracks[ci]) < 3 and t_sec - tmeta[ci][3] <= 45.0]
        cands = []
        for ci in active + short_active:
            m = tmeta[ci]
            dt = t_sec - m[3]
            if not (0.04 <= dt <= 45.0):
                continue
            exp_t = [float(np.median(m[2][bi])) for bi in range(3)]
            tr_last = tracks[ci][-1]
            rs, sn_o, t_obs, tbs = [], [], [], []
            for bi, b in enumerate(others):
                ctr = t0 + int(round(exp_t[bi] * FS_E / 1000.0))
                if ctr - 28 < 0 or ctr + 29 >= len(logs[b]):
                    rs.append(0.0); sn_o.append(0.0); t_obs.append(np.nan); tbs.append(-1)
                    continue
                r, tm, tb = xcorr_local(logs[ref], logs[b], t0, ctr, 12, h=12)
                rs.append(r); sn_o.append(float(snr[b][tb])); t_obs.append(tm); tbs.append(tb)
            ok4 = (min(rs) >= 0.45 and
                   sum((r >= 0.65 and s >= 2.0) for r, s in zip(rs, sn_o)) >= 2 and
                   all(abs(t_obs[bi] - exp_t[bi]) <= 6.0 for bi in range(3)))
            if ok4:
                if any(abs(tr_last[4 + k] - ([t0] + tbs)[k]) <= 2 for k in range(4) if tr_last[4 + k] >= 0):
                    continue
                err = float(np.mean([abs(t_obs[bi] - exp_t[bi]) for bi in range(3)]))
                if err <= 8.0 + 0.25 * dt:
                    cands.append((4, float(np.mean(rs)) - 0.02 * err, err, ci, t_obs, tbs, float(min(rs))))
                continue
            if (allow_3of4 and len(tracks[ci]) >= 3 and m[0] >= 3 and
                    m[4] < MAX_CONSEC_3OF4 and (t_sec - m[1] <= LAST4_CONT_MAX_S)):
                good_bi = [bi for bi in range(3)
                           if rs[bi] >= 0.62 and sn_o[bi] >= 2.2 and abs(t_obs[bi] - exp_t[bi]) <= 5.5]
                if len(good_bi) == 2:
                    bi1, bi2 = good_bi
                    if abs(tbs[bi1] - tbs[bi2]) > lim[(others[bi1], others[bi2])]:
                        continue
                    err2 = float(np.mean([abs(t_obs[bi] - exp_t[bi]) for bi in good_bi]))
                    if err2 <= 6.0 + 0.20 * dt:
                        tau_arr = [t_obs[bi] if bi in good_bi else np.nan for bi in range(3)]
                        tb_arr = [tbs[bi] if bi in good_bi else -1 for bi in range(3)]
                        mr = min(rs[bi] for bi in good_bi)
                        cands.append((3, float(np.mean([rs[bi] for bi in good_bi])) - 0.02 * err2, err2, ci, tau_arr, tb_arr, mr))
        c4 = [c for c in cands if c[0] == 4]
        use = c4 if c4 else cands
        if use:
            use.sort(key=lambda z: z[1], reverse=True)
            if len(use) > 1 and use[0][1] - use[1][1] < 0.06:
                n_ambig += 1
                continue
            nb, _, _, ci, tau_arr, tb_arr, mr = use[0]
            tracks[ci].append((t_sec, tau_arr[0], tau_arr[1], tau_arr[2], t0, tb_arr[0], tb_arr[1], tb_arr[2], mr, nb))
            m = tmeta[ci]
            m[3] = t_sec
            if nb == 4:
                m[0] += 1
                m[1] = t_sec
                m[4] = 0
            else:
                m[4] += 1
                n_3of4_cont += 1
            for bi in range(3):
                if np.isfinite(tau_arr[bi]):
                    m[2][bi].append(tau_arr[bi])
                    if len(m[2][bi]) > 7:
                        del m[2][bi][0]
            if len(tracks[ci]) == 3:
                active.append(ci)
                if ci in short_active:
                    short_active.remove(ci)
            continue

        # New track seeding: strictly 4-buoy 3D closure <= 2.0 ms
        cand_b = [topk_xcorr(logs[ref], logs[b], snr[b], t0, lim[(ref, b)],
                             h=12, kmax=5, rmin=0.58, smin=2.0) for b in others]
        if any(len(cb) == 0 for cb in cand_b):
            continue
        p_sec = min(int(t_sec), du - 1)
        best = None
        for r0, tm0, tb0, s0 in cand_b[0]:
            for r1, tm1, tb1, s1 in cand_b[1]:
                if abs(tb0 - tb1) > lim[(others[0], others[1])]:
                    continue
                for r2, tm2, tb2, s2 in cand_b[2]:
                    if abs(tb0 - tb2) > lim[(others[0], others[2])]:
                        continue
                    if abs(tb1 - tb2) > lim[(others[1], others[2])]:
                        continue
                    if sum((r >= 0.68 and s >= 2.2) for r, s in ((r0, s0), (r1, s1), (r2, s2))) < 2:
                        continue
                    _, res_ms = loc3d_fast([tm0, tm1, tm2], pbs[p_sec], pinvs[p_sec], means[p_sec])
                    if res_ms > 2.0:
                        continue
                    sc = (r0 + r1 + r2) / 3.0 - 0.05 * res_ms
                    if best is None or sc > best[0]:
                        best = (sc, [tm0, tm1, tm2], [tb0, tb1, tb2], min(r0, r1, r2))
        if best is not None:
            _, t_obs, tbs, mr = best
            tracks.append([(t_sec, t_obs[0], t_obs[1], t_obs[2], t0, tbs[0], tbs[1], tbs[2], mr, 4)])
            tmeta.append([1, t_sec, [[t_obs[0]], [t_obs[1]], [t_obs[2]]], t_sec, 0])
            short_active.append(len(tracks) - 1)

    tr_arrs = [(i, np.array(tr, dtype=np.float64)) for i, tr in enumerate(tracks)
               if len(tr) >= MIN_PAST_CLICKS and sum(1 for x in tr if x[9] == 4) >= MIN_PAST_N4]

    min_f4 = 1.0 if mode == "4of4" else MIN_FRAC4_WIN
    rows = []
    no_nb = shared = no_out = 0
    for t0 in range(20, du - G_SEC - W_SEC + 1, 10):
        p_sec = min(t0, du - 1)
        r_ref = pbs[p_sec, 0]
        for bi, (tid_b, rb) in enumerate(tr_arrs):
            pb = rb[rb[:, 0] < t0]
            if len(pb) < MIN_PAST_CLICKS:
                continue
            p4b = pb[pb[:, 9] == 4]
            if len(p4b) < MIN_PAST_N4 or (t0 - p4b[-1, 0]) > LAST4_WIN_MAX_S:
                continue
            b1 = win_stats(pb, t0 - 2 * W_SEC, t0 - W_SEC)
            b2 = win_stats(pb, t0 - W_SEC, t0)
            if b1 is None or b2 is None:
                continue
            f4_b1, n4_b1, nb1 = win_frac4(pb, t0 - 2 * W_SEC, t0 - W_SEC)
            f4_b2, n4_b2, nb2 = win_frac4(pb, t0 - W_SEC, t0)
            if f4_b1 < min_f4 or f4_b2 < min_f4:
                continue
            med_tb = np.median(p4b[-7:, 1:4], axis=0)
            ici_b = np.diff(pb[:, 0])
            ici_b = ici_b[(ici_b >= 0.25) & (ici_b <= 2.0)]
            if len(ici_b) < 5 or not (0.30 <= float(np.median(ici_b)) <= 1.80):
                continue
            xyz_b, res_b = loc3d_trf(med_tb, pbs[p_sec], pinvs[p_sec], means[p_sec])
            if res_b > 2.5:
                continue
            xyz_b_lb, _ = loc3d_lbfgs(med_tb, pbs[p_sec], pinvs[p_sec], means[p_sec])

            cands_a = []
            for ai, (tid_a, ra) in enumerate(tr_arrs):
                if ai == bi:
                    continue
                pa = ra[ra[:, 0] < t0]
                if len(pa) < MIN_PAST_CLICKS:
                    continue
                p4a = pa[pa[:, 9] == 4]
                if len(p4a) < MIN_PAST_N4 or (t0 - p4a[-1, 0]) > LAST4_WIN_MAX_S:
                    continue
                a1 = win_stats(pa, t0 - 2 * W_SEC, t0 - W_SEC)
                a2 = win_stats(pa, t0 - W_SEC, t0)
                if a1 is None or a2 is None:
                    continue
                f4_a1, n4_a1, na1 = win_frac4(pa, t0 - 2 * W_SEC, t0 - W_SEC)
                f4_a2, n4_a2, na2 = win_frac4(pa, t0 - W_SEC, t0)
                if f4_a1 < min_f4 or f4_a2 < min_f4:
                    continue
                med_ta = np.median(p4a[-7:, 1:4], axis=0)
                sep = float(np.linalg.norm(med_ta - med_tb))
                if sep < 35.0:
                    continue
                ici_a = np.diff(pa[:, 0])
                ici_a = ici_a[(ici_a >= 0.25) & (ici_a <= 2.0)]
                if len(ici_a) < 5 or not (0.30 <= float(np.median(ici_a)) <= 1.80):
                    continue
                xyz_a, res_a = loc3d_trf(med_ta, pbs[p_sec], pinvs[p_sec], means[p_sec])
                if res_a > 2.5:
                    continue
                if has_multibuoy_shared(pa, pb, t0 - 2 * W_SEC, t0):
                    shared += 1
                    continue
                xyz_a_lb, _ = loc3d_lbfgs(med_ta, pbs[p_sec], pinvs[p_sec], means[p_sec])
                ina = pa[pa[:, 0] >= t0 - 2 * W_SEC]
                cands_a.append((float(np.median(ina[:, 8])), len(ina), -tid_a,
                                ai, a1[0], a2[0], sep, xyz_a, xyz_a_lb, res_a,
                                n4_a1 + n4_a2, na1 + na2, min(f4_a1, f4_a2)))
            if not cands_a:
                no_nb += 1
                continue
            cands_a.sort(reverse=True)
            (_, _, _, ai_sel, a1v, a2v, sep, xyz_a, xyz_a_lb, res_a,
             n4_a_win, na_win, f4_a_min) = cands_a[0]
            tid_a_sel, ra_sel = tr_arrs[ai_sel]

            b3 = win_stats(rb, t0 + G_SEC, t0 + G_SEC + W_SEC)
            if b3 is None:
                no_out += 1
                continue
            f4_b3, n4_b3, nb3 = win_frac4(rb, t0 + G_SEC, t0 + G_SEC + W_SEC)
            if f4_b3 < min_f4:
                no_out += 1
                continue

            d_ab_trf = float(np.linalg.norm(xyz_a - xyz_b))
            dc_trf = float((d_ab_trf + np.linalg.norm(xyz_b - r_ref) - np.linalg.norm(xyz_a - r_ref)) / C_SOUND)
            d_ab_lb = float(np.linalg.norm(xyz_a_lb - xyz_b_lb))
            dc_lb = float((d_ab_lb + np.linalg.norm(xyz_b_lb - r_ref) - np.linalg.norm(xyz_a_lb - r_ref)) / C_SOUND)
            causal_ok = int(max(dc_trf, dc_lb) <= CAUSAL_MAX_S and abs(dc_trf - dc_lb) <= SOLVER_AGREE_S)

            af1 = (win_stats(ra_sel, t0 + G_SEC + W_SEC, t0 + G_SEC + 2 * W_SEC)
                   if t0 + G_SEC + 3 * W_SEC <= du else None)
            af2 = (win_stats(ra_sel, t0 + G_SEC + 2 * W_SEC, t0 + G_SEC + 3 * W_SEC)
                   if t0 + G_SEC + 3 * W_SEC <= du else None)
            daf = (af2[0] - af1[0]) if (af1 is not None and af2 is not None) else None

            n4_b_win = n4_b1 + n4_b2 + n4_b3
            nb_win = nb1 + nb2 + nb3
            strict4 = int(n4_a_win == na_win and n4_b_win == nb_win)
            a_tail_s = float(ra_sel[-1, 0] - t0)
            b_tail_s = float(rb[-1, 0] - (t0 + G_SEC + W_SEC))

            rows.append({
                "date": date_s,
                "file": fn,
                "seg_start": st,
                "t0_rel": int(t0),
                "t0_abs": int(st + t0),
                "ref": ref,
                "tid_a": int(tid_a_sel),
                "tid_b": int(tid_b),
                "b1": b1[0],
                "b2": b2[0],
                "b3": b3[0],
                "db_prev": b2[0] - b1[0],
                "a1": a1v,
                "a2": a2v,
                "da_raw": a2v - a1v,
                "da": float(np.clip(a2v - a1v, -CLIP_DA, CLIP_DA)),
                "y": b3[0] - b2[0],
                "da_fut_raw": daf,
                "da_fut": None if daf is None else float(np.clip(daf, -CLIP_DA, CLIP_DA)),
                "sep_ms": sep,
                "res_a_ms": res_a,
                "res_b_ms": res_b,
                "d_ab_m": d_ab_trf,
                "dcausal_trf_s": dc_trf,
                "dcausal_lbfgs_s": dc_lb,
                "causal_verified": causal_ok,
                "n4_a_win": n4_a_win,
                "n_a_win": na_win,
                "n4_b_win": n4_b_win,
                "n_b_win": nb_win,
                "frac4_min": float(min(f4_a_min, f4_b1, f4_b2, f4_b3)),
                "strict_4of4": strict4,
                "a_tail_s": a_tail_s,
                "b_tail_s": b_tail_s,
            })

    rows.sort(key=lambda r: (r["t0_abs"], r["tid_b"]))
    return {
        "date": date_s,
        "file": fn,
        "seg_start": st,
        "dur": du,
        "ref": ref,
        "rows": rows,
        "counts": {
            "peaks_raw": n_raw,
            "peaks_sw": n_sw,
            "ambiguous_clicks": n_ambig,
            "n_3of4_cont": n_3of4_cont,
            "raw_tracks": len(tracks),
            "qual_tracks": len(tr_arrs),
            "abstained_no_neighbor": no_nb,
            "abstained_shared": shared,
            "abstained_no_outcome": no_out,
            "eligible": len(rows),
            "causal_verified": sum(r["causal_verified"] for r in rows),
            "strict_4of4_causal": sum(r["causal_verified"] and r["strict_4of4"] for r in rows),
        },
    }


def capped_date_weights(dates_arr, cap=WEIGHT_CAP):
    uniq, cnts = np.unique(dates_arr, return_counts=True)
    cmap = dict(zip(uniq, cnts))
    return np.array([min(cmap[d], cap) / cmap[d] for d in dates_arr], dtype=np.float64)


def fit_capped_ridge(x_tr, y_tr, dates_tr, lam=RIDGE_LAMBDA):
    w = capped_date_weights(dates_tr)
    w = w * (len(y_tr) / np.sum(w))
    ws = np.sum(w)
    mu = np.sum(w[:, None] * x_tr, axis=0) / ws
    var = np.sum(w[:, None] * (x_tr - mu) ** 2, axis=0) / ws
    sd = np.maximum(np.sqrt(var), 1e-8)
    z = (x_tr - mu) / sd
    design = np.column_stack([np.ones(len(y_tr)), z])
    zw = design * w[:, None]
    pen = np.diag([0.0] + [lam] * x_tr.shape[1])
    beta = np.linalg.solve(design.T @ zw + pen, zw.T @ y_tr)
    return mu, sd, beta


def lodo_eval(rows, keys):
    if not rows:
        return {}, np.array([]), []
    dates = np.array([r["date"] for r in rows])
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    x = np.column_stack([[r[k] for r in rows] for k in keys]).astype(np.float64)
    uniq = sorted(set(dates))
    if len(uniq) < 2:
        return {}, np.array([]), []
    preds = np.zeros(len(rows), dtype=np.float64)
    per_date = {}
    slopes = []
    for d in uniq:
        te = dates == d
        tr = ~te
        mu, sd, beta = fit_capped_ridge(x[tr], y[tr], dates[tr])
        p_te = beta[0] + ((x[te] - mu) / sd) @ beta[1:]
        preds[te] = p_te
        err = y[te] - p_te
        sl = float(beta[-1] / sd[-1])
        per_date[d] = {
            "n": int(te.sum()),
            "mse": float(np.mean(err ** 2)),
            "mae": float(np.mean(np.abs(err))),
            "slope_last": sl,
        }
        slopes.append(sl)
    return per_date, preds, slopes


def agg_capped(per_date_dict, key="mse"):
    ds = sorted(per_date_dict)
    ws = np.array([min(per_date_dict[d]["n"], WEIGHT_CAP) for d in ds], dtype=np.float64)
    vs = np.array([per_date_dict[d][key] for d in ds], dtype=np.float64)
    return float(np.sum(ws * vs) / np.sum(ws))


def cluster_ols_beta_a(rows):
    """Unpenalized capped-date-weighted OLS slope beta_A with date-cluster SE."""
    dates = np.array([r["date"] for r in rows])
    uniq = sorted(set(dates))
    if len(uniq) < 3:
        return None
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    X = np.column_stack([
        np.ones(len(rows)),
        [r["b2"] for r in rows],
        [r["db_prev"] for r in rows],
        [r["da"] for r in rows],
    ]).astype(np.float64)
    w = capped_date_weights(dates)
    Xw = X * w[:, None]
    bread = np.linalg.inv(Xw.T @ X)
    beta = bread @ (Xw.T @ y)
    resid = y - X @ beta
    meat = np.zeros((4, 4), dtype=np.float64)
    for d in uniq:
        m = dates == d
        g = Xw[m].T @ resid[m]
        meat += np.outer(g, g)
    n_c = len(uniq)
    n = len(rows)
    scale = (n_c / (n_c - 1.0)) * ((n - 1.0) / max(n - 4.0, 1.0))
    cov = scale * (bread @ meat @ bread)
    se = float(math.sqrt(max(cov[3, 3], 0.0)))
    b_a = float(beta[3])
    # Normal/t approx with df = n_c - 1 (report both normal and conservative df-based multiplier)
    from scipy.stats import t as student_t
    t_crit = float(student_t.ppf(0.975, df=n_c - 1))
    return {
        "beta_a": b_a,
        "se_cluster": se,
        "ci95_t": [b_a - t_crit * se, b_a + t_crit * se],
        "upper95_1sided_t": b_a + float(student_t.ppf(0.95, df=n_c - 1)) * se,
        "df_dates": n_c - 1,
    }


def evaluate_suite(rows, run_perm=True, run_power=True):
    dates_elig = sorted({r["date"] for r in rows})
    if len(dates_elig) < 2:
        return {"n_dates": len(dates_elig), "n_rows": len(rows)}

    pd0, p0, _ = lodo_eval(rows, ["b2", "db_prev"])
    pd1, p1, slopes = lodo_eval(rows, ["b2", "db_prev", "da"])
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    da = np.array([r["da"] for r in rows], dtype=np.float64)
    dates = np.array([r["date"] for r in rows])

    mse0 = agg_capped(pd0, "mse")
    mse1 = agg_capped(pd1, "mse")
    mae0 = agg_capped(pd0, "mae")
    mae1 = agg_capped(pd1, "mae")
    saving = mse0 - mse1

    def capped_mse_pred(pvec):
        tmp = {d: {"n": int(np.sum(dates == d)),
                   "mse": float(np.mean((y[dates == d] - pvec[dates == d]) ** 2))}
               for d in dates_elig}
        return agg_capped(tmp, "mse")

    mse_pers = capped_mse_pred(np.zeros_like(y))
    mse_pers_p05 = capped_mse_pred(0.05 * da)
    mse_pers_p10 = capped_mse_pred(0.10 * da)
    mse_pers_n10 = capped_mse_pred(-0.10 * da)
    mse_m0_p10 = capped_mse_pred(p0 + 0.10 * da)
    mse_m0_n10 = capped_mse_pred(p0 - 0.10 * da)
    pooled_mse0 = float(np.mean((y - p0) ** 2))
    pooled_mse1 = float(np.mean((y - p1) ** 2))
    pooled_pers = float(np.mean(y ** 2))

    d_ge5 = [d for d in dates_elig if pd0[d]["n"] >= 5]
    d_ge10 = [d for d in dates_elig if pd0[d]["n"] >= 10]
    eq_ge10_saving = (float(np.mean([pd0[d]["mse"] - pd1[d]["mse"] for d in d_ge10]))
                      if d_ge10 else None)

    date_savings = {d: pd0[d]["mse"] - pd1[d]["mse"] for d in dates_elig}
    wins_all = sum(v > 0 for v in date_savings.values())
    wins_ge5 = sum(date_savings[d] > 0 for d in d_ge5)

    lodo_drop = {}
    for drop_d in dates_elig:
        sub = [r for r in rows if r["date"] != drop_d]
        if len({r["date"] for r in sub}) >= 2:
            s0, _, _ = lodo_eval(sub, ["b2", "db_prev"])
            s1, _, _ = lodo_eval(sub, ["b2", "db_prev", "da"])
            lodo_drop[drop_d] = agg_capped(s0, "mse") - agg_capped(s1, "mse")

    kept_no_dom = []
    for d in dates_elig:
        drows = [r for r in rows if r["date"] == d]
        counts = {}
        for r in drows:
            k = (r["file"], r["tid_a"], r["tid_b"])
            counts[k] = counts.get(k, 0) + 1
        dom_pair = max(sorted(counts), key=lambda k: counts[k])
        kept_no_dom.extend([r for r in drows if (r["file"], r["tid_a"], r["tid_b"]) != dom_pair])
    dom_res = None
    if len({r["date"] for r in kept_no_dom}) >= 2:
        s0, _, _ = lodo_eval(kept_no_dom, ["b2", "db_prev"])
        s1, _, _ = lodo_eval(kept_no_dom, ["b2", "db_prev", "da"])
        dom_res = {"n_dates": len(s0), "n_rows": len(kept_no_dom),
                   "saving": agg_capped(s0, "mse") - agg_capped(s1, "mse")}

    trim_rows = [r for r in rows if r["a_tail_s"] >= 10.0 and r["b_tail_s"] >= 10.0]
    trim_res = None
    if len({r["date"] for r in trim_rows}) >= 2:
        s0, _, _ = lodo_eval(trim_rows, ["b2", "db_prev"])
        s1, _, _ = lodo_eval(trim_rows, ["b2", "db_prev", "da"])
        trim_res = {"n_dates": len(s0), "n_rows": len(trim_rows),
                    "saving": agg_capped(s0, "mse") - agg_capped(s1, "mse")}

    s4_rows = [r for r in rows if r["strict_4of4"] == 1]
    r3_rows = [r for r in rows if r["strict_4of4"] == 0]
    split_res = {}
    for lbl, sub in (("strict_4of4", s4_rows), ("rescued_3of4", r3_rows)):
        if len({r["date"] for r in sub}) >= 2:
            s0, _, _ = lodo_eval(sub, ["b2", "db_prev"])
            s1, _, sls = lodo_eval(sub, ["b2", "db_prev", "da"])
            split_res[lbl] = {"n_dates": len(s0), "n_rows": len(sub),
                              "saving": agg_capped(s0, "mse") - agg_capped(s1, "mse"),
                              "median_slope": float(np.median(sls))}
        else:
            split_res[lbl] = {"n_dates": len({r["date"] for r in sub}), "n_rows": len(sub), "saving": None}

    rng_b = np.random.default_rng(20261222)
    d_w = np.array([min(pd0[d]["n"], WEIGHT_CAP) for d in dates_elig], dtype=np.float64)
    d_s = np.array([date_savings[d] for d in dates_elig], dtype=np.float64)
    d_m0 = np.array([pd0[d]["mse"] for d in dates_elig], dtype=np.float64)
    idx_b = rng_b.integers(0, len(dates_elig), size=(2000, len(dates_elig)))
    wb = d_w[idx_b]
    bs = np.sum(wb * d_s[idx_b], axis=1) / np.sum(wb, axis=1)
    bm0 = np.sum(wb * d_m0[idx_b], axis=1) / np.sum(wb, axis=1)
    brel = bs / np.maximum(bm0, 1e-12)
    ci_s = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
    ci_rel = [float(np.quantile(brel, 0.025)), float(np.quantile(brel, 0.975))]

    p_shift = p_shift_p10 = p_shift_p05 = None
    if run_perm:
        rng_p = np.random.default_rng(20261221)
        by_d = {d: np.flatnonzero(dates == d) for d in dates_elig}
        ge_ridge = ge_p10 = ge_p05 = 0
        obs_p10 = mse_pers - mse_pers_p10
        obs_p05 = mse_pers - mse_pers_p05
        for _ in range(999):
            perm_rows = [dict(r) for r in rows]
            da_perm = da.copy()
            for d, inds in by_d.items():
                sh = int(rng_p.integers(0, len(inds)))
                vals = np.roll(da[inds], sh)
                da_perm[inds] = vals
                for ii, val in zip(inds, vals):
                    perm_rows[ii]["da"] = float(val)
            ps1, _, _ = lodo_eval(perm_rows, ["b2", "db_prev", "da"])
            if (mse0 - agg_capped(ps1, "mse")) >= saving:
                ge_ridge += 1
            if (mse_pers - capped_mse_pred(0.10 * da_perm)) >= obs_p10:
                ge_p10 += 1
            if (mse_pers - capped_mse_pred(0.05 * da_perm)) >= obs_p05:
                ge_p05 += 1
        p_shift = (1 + ge_ridge) / 1000.0
        p_shift_p10 = (1 + ge_p10) / 1000.0
        p_shift_p05 = (1 + ge_p05) / 1000.0

    fut = [r for r in rows if r["da_fut"] is not None]
    placebo = None
    if len({r["date"] for r in fut}) >= 2:
        f0, _, _ = lodo_eval(fut, ["b2", "db_prev"])
        fp, _, _ = lodo_eval(fut, ["b2", "db_prev", "da"])
        ff, _, _ = lodo_eval(fut, ["b2", "db_prev", "da_fut"])
        placebo = {
            "n_dates": len(f0),
            "n_rows": len(fut),
            "saving_past": agg_capped(f0, "mse") - agg_capped(fp, "mse"),
            "saving_future": agg_capped(f0, "mse") - agg_capped(ff, "mse"),
        }

    power = None
    if run_power and len(dates_elig) >= 3:
        rng_pw = np.random.default_rng(20261223)
        by_d = {d: np.flatnonzero(dates == d) for d in dates_elig}
        base_res = y - p0
        power = {}
        for beta_true in (0.05, 0.10, 0.20, 0.30, 0.50):
            pass_cnt = 0
            fail_cnt = 0
            n_tr = 500
            for _ in range(n_tr):
                y_syn = y.copy()
                for d, inds in by_d.items():
                    sh = int(rng_pw.integers(0, len(inds)))
                    y_syn[inds] = p0[inds] + np.roll(base_res[inds], sh) + beta_true * da[inds]
                s_rows = []
                for idx_r, r in enumerate(rows):
                    rr = dict(r)
                    rr["y"] = float(y_syn[idx_r])
                    s_rows.append(rr)
                sd0, _, _ = lodo_eval(s_rows, ["b2", "db_prev"])
                sd1, _, s_sls = lodo_eval(s_rows, ["b2", "db_prev", "da"])
                sm0 = agg_capped(sd0, "mse")
                sm1 = agg_capped(sd1, "mse")
                ssav = sm0 - sm1
                spers = float(np.sum(np.array([min(sd0[d]["n"], WEIGHT_CAP) for d in dates_elig]) *
                                     np.array([np.mean(y_syn[dates == d] ** 2) for d in dates_elig])) /
                              np.sum([min(sd0[d]["n"], WEIGHT_CAP) for d in dates_elig]))
                ds_syn = {d: sd0[d]["mse"] - sd1[d]["mse"] for d in dates_elig}
                w_ge5 = sum(ds_syn[d] > 0 for d in d_ge5)
                # Fast proxy check for pass vs fail (no nested 999 perm inside 500*5 loops; note:
                # uses exact saving >= 0.0005, beats persistence, majority folds > 0, wins>=70% ge5,
                # date-bootstrap 95% CI > 0)
                dw = np.array([min(sd0[d]["n"], WEIGHT_CAP) for d in dates_elig])
                dsv = np.array([ds_syn[d] for d in dates_elig])
                bi = rng_pw.integers(0, len(dates_elig), size=(200, len(dates_elig)))
                bs_s = np.sum(dw[bi] * dsv[bi], axis=1) / np.sum(dw[bi], axis=1)
                ci_lo = float(np.quantile(bs_s, 0.025))
                if (ssav >= 0.0005 and sm1 < spers and sum(v > 0 for v in s_sls) > len(s_sls) / 2
                        and (not d_ge5 or w_ge5 / len(d_ge5) >= 0.70) and ci_lo > 0):
                    pass_cnt += 1
                if ssav <= 0 or sm1 >= spers:
                    fail_cnt += 1
            power[f"{beta_true:.2f}"] = {
                "pass_rate_no_perm": pass_cnt / n_tr,
                "fail_rate": fail_cnt / n_tr,
            }

    return {
        "n_dates": len(dates_elig),
        "n_dates_ge5": len(d_ge5),
        "n_dates_ge10": len(d_ge10),
        "n_rows": len(rows),
        "mse_pers": mse_pers,
        "mse_pers_p05": mse_pers_p05,
        "mse_pers_p10": mse_pers_p10,
        "mse_pers_n10": mse_pers_n10,
        "mse_m0_p10": mse_m0_p10,
        "mse_m0_n10": mse_m0_n10,
        "mse0": mse0,
        "mse1": mse1,
        "saving": saving,
        "rel_saving": saving / max(mse0, 1e-12),
        "eq_ge10_saving": eq_ge10_saving,
        "pooled_mse0": pooled_mse0,
        "pooled_mse1": pooled_mse1,
        "pooled_pers": pooled_pers,
        "mae0": mae0,
        "mae1": mae1,
        "mae_saving": mae0 - mae1,
        "wins_all": wins_all,
        "wins_ge5": wins_ge5,
        "pos_folds": sum(s > 0 for s in slopes),
        "median_slope": float(np.median(slopes)),
        "ci_saving_95": ci_s,
        "ci_rel_95": ci_rel,
        "p_shift": p_shift,
        "p_shift_p10": p_shift_p10,
        "p_shift_p05": p_shift_p05,
        "lodo_drop": lodo_drop,
        "dom_pair_drop": dom_res,
        "trimmed_tail": trim_res,
        "split_4of4_vs_3of4": split_res,
        "placebo_future": placebo,
        "cluster_ols": cluster_ols_beta_a(rows),
        "power_calibration": power,
        "per_date": {
            d: {
                "n": pd0[d]["n"],
                "mse0": pd0[d]["mse"],
                "mse1": pd1[d]["mse"],
                "saving": date_savings[d],
                "slope": pd1[d]["slope_last"],
            }
            for d in dates_elig
        },
    }


def classify_verdict(ev, decoy_cd_n, decoy_b1_n):
    n_c = ev.get("n_rows", 0)
    n_d = ev.get("n_dates", 0)
    n_d10 = ev.get("n_dates_ge10", 0)
    if n_d < 5 or n_c < 100 or n_d10 < 3:
        return "inconclusive_underpowered"
    if decoy_cd_n >= 0.05 * n_c or decoy_b1_n >= 0.05 * n_c:
        return "inconclusive_decoy_gate_failed"
    s = ev["saving"]
    m1_lt_pers = ev["mse1"] < ev["mse_pers"]
    plc = ev.get("placebo_future")
    fut_beats = plc is not None and plc["saving_future"] >= plc["saving_past"]
    p_sh = ev["p_shift"]
    ci_rel_hi = ev["ci_rel_95"][1]
    if s <= 0 or (not m1_lt_pers) or (p_sh is not None and p_sh > 0.10 and ci_rel_hi < 0.02) or fut_beats:
        return "fail_retired_on_s09"
    d_ge5 = ev["n_dates_ge5"]
    trim_ok = ev.get("trimmed_tail") is not None and ev["trimmed_tail"]["saving"] > 0
    if (s >= 0.0005 and m1_lt_pers and ev["pos_folds"] > n_d / 2
            and ev["ci_saving_95"][0] > 0
            and all(v > 0 for v in ev["lodo_drop"].values())
            and (d_ge5 == 0 or ev["wins_ge5"] / d_ge5 >= 0.70)
            and p_sh is not None and p_sh <= 0.05
            and plc is not None and plc["saving_past"] > plc["saving_future"] and plc["saving_past"] > 0
            and trim_ok):
        return "pass_supported_on_s09"
    return "inconclusive_mixed"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workdir", type=Path, help="External directory for temporary envelopes/JSON")
    ap.add_argument("--wave", choices=("calib", "wave1", "wave2", "both"), default="wave1")
    ap.add_argument("--local-dir", type=Path, default=None, help="Optional folder with full HDF5 files")
    ap.add_argument("--keep-env", action="store_true", help="Keep temporary .npz envelopes")
    ap.add_argument("--no-score", action="store_true", help="Report counts/decoys only (no coupling scores)")
    ap.add_argument("--json-out", type=Path, default=None)
    opts = ap.parse_args()

    specs = (CALIB_SPEC if opts.wave == "calib"
             else WAVE1_SPECS if opts.wave == "wave1"
             else WAVE2_SPECS if opts.wave == "wave2"
             else WAVE1_SPECS + WAVE2_SPECS)

    kconn = None if opts.local_dir is not None else KeepAliveConn()
    all_rows = []
    date_reps = []
    raw_hashes = {}
    decoy_cd_tot = decoy_b1_tot = 0
    try:
        for spec in specs:
            tag = spec_tag(spec)
            epath = opts.workdir / "env_tmp" / f"{tag}_p.npz"
            if not epath.exists():
                res_p, rh, st = stream_spec_to_env(kconn, spec, epath, local_dir=opts.local_dir)
                raw_hashes[tag] = rh
                if res_p is None:
                    print(f"SKIP {tag}: {st}", flush=True)
                    date_reps.append({"date": spec[0], "file": spec[1], "status": st, "counts": {}})
                    continue
            rep = analyze_env(epath, spec, decoy_shifts=None, mode="3of4")
            dc_cd = analyze_env(epath, spec, decoy_shifts={"C": 3, "D": 7}, mode="3of4")
            dc_b1 = analyze_env(epath, spec, decoy_shifts={"B": 5}, mode="3of4")
            c = rep["counts"]
            cd_c = dc_cd["counts"]["causal_verified"]
            b1_c = dc_b1["counts"]["causal_verified"]
            decoy_cd_tot += cd_c
            decoy_b1_tot += b1_c
            print(f"{spec[0]} ({spec[1][:20]} [{spec[2]},{spec[2]+spec[3]})): ref={rep['ref']} "
                  f"sw={c['peaks_sw']} qual_tr={c['qual_tracks']} 3of4_clicks={c['n_3of4_cont']} "
                  f"elig={c['eligible']} causal={c['causal_verified']} strict4={c['strict_4of4_causal']} "
                  f"decoy_CD={cd_c} decoy_B5={b1_c}", flush=True)
            date_reps.append({
                "date": spec[0], "file": spec[1], "seg_start": spec[2], "dur": spec[3],
                "ref": rep["ref"], "status": "ok", "counts": c,
                "decoy_cd_counts": dc_cd["counts"], "decoy_b1_counts": dc_b1["counts"],
            })
            all_rows.extend(rep["rows"])
            if not opts.keep_env and epath.exists():
                epath.unlink()
    finally:
        if kconn is not None:
            kconn.close()

    causal_rows = [r for r in all_rows if r["causal_verified"] == 1]
    out = {
        "wave": opts.wave,
        "dates": date_reps,
        "raw_hashes": raw_hashes,
        "decoy_cd_causal_total": decoy_cd_tot,
        "decoy_b1_causal_total": decoy_b1_tot,
        "n_eligible": len(all_rows),
        "n_causal_verified": len(causal_rows),
        "n_dates_causal": len({r["date"] for r in causal_rows}),
    }
    if not opts.no_score:
        ev_c = evaluate_suite(causal_rows, run_perm=True, run_power=True)
        ev_a = evaluate_suite(all_rows, run_perm=True, run_power=False)
        out["eval_causal"] = ev_c
        out["eval_all_eligible"] = ev_a
        out["verdict"] = classify_verdict(ev_c, decoy_cd_tot, decoy_b1_tot)
        print("\n=== PRIMARY CAUSALLY VERIFIED EVALUATION ===")
        print(json.dumps(ev_c, indent=2))
        print("VERDICT:", out["verdict"])
    if opts.json_out:
        out["rows"] = all_rows
        opts.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
