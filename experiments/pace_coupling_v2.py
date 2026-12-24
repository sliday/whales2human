"""Cycle-2 pre-registered 4-buoy test of 10-second sperm whale pace coupling in S09.

Upgrades the Cycle-1 global-argmax tracker (experiments/pace_coupling.py) to Top-K
3D-closure seeding (k<=5 peaks per buoy, exact 4-buoy 3D closure residual <= 2.0 ms)
to resolve wide-baseline (500-1,131 m) fragmentation diagnosed in Cycle 1, while
preserving 0 false tracks on shifted-buoy decoys. Uses persistent HTTP/1.1 keep-alive
range streaming so all 9 unscored dates reproduce with <1 GB peak disk space.

See experiments/pace-coupling-plan.md (Cycle 2) for the frozen protocol and rules.
"""
import argparse
import hashlib
import http.client
import io
import json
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
FS_E = RATE // DS  # 2000 Hz (0.5 ms envelope bins)
C_SOUND = 1469.1   # m/s from WhaleSonic bottom_hydrophones.yaml
BUOYS = ("A", "B", "C", "D")
W_SEC = 10
G_SEC = 4
RIDGE_LAMBDA = 20.0
WEIGHT_CAP = 10.0
CLIP_DA = 0.5

# Nine S09 dates that had ZERO scored windows in Cycle 1 (7 zero-scored + 2 untouched files).
CYCLE2_UNSCORED = [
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

SOS_SW = signal.butter(4, (1500, 12000), "bandpass", fs=RATE, output="sos")
SOS_VH = signal.butter(4, (15000, 35000), "bandpass", fs=RATE, output="sos")


class KeepAliveArchive(io.RawIOBase):
    """Persistent HTTP/1.1 keep-alive range reader for remote WhaleSonic HDF5 files."""

    def __init__(self, filename):
        self.path = BASE_PATH + filename
        self.pos = self.size = 0
        self.conn = None
        self.cache = {}
        self.audio = []
        self.cache[0] = self.fetch(0, BLOCK)

    def _connect(self):
        self.close_conn()
        self.conn = http.client.HTTPSConnection(HOST, timeout=90)

    def close_conn(self):
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def fetch(self, pos, size):
        end = pos + size - 1
        last_err = None
        for attempt in range(6):
            try:
                if self.conn is None:
                    self._connect()
                self.conn.request(
                    "GET", self.path,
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
                self.size = int(cr[len(prefix):])
                if (resp.getheader("Connection") or "").lower() == "close":
                    self.close_conn()
                return data
            except Exception as e:
                last_err = e
                self.close_conn()
                time.sleep(min(30.0, 2.0 * (attempt + 1)))
        raise OSError(f"Range fetch failed {pos}-{end}: {last_err}")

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
                self.cache[base] = self.fetch(base, min(BLOCK, self.size - base))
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
        self.audio = [(p, self.fetch(p, q - p)) for p, q in spans]
        samples = channel[start_sec * RATE:(start_sec + dur_sec) * RATE]
        self.audio.clear()
        return samples


def slice_stem(date_s, start_sec, dur_sec, buoy):
    return f"{date_s}_{start_sec}_{dur_sec}_Rec-{buoy}"


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_manifest(path):
    if not path.exists():
        return {}
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, name = line.split(None, 1)
        out[name.strip()] = digest.strip()
    return out


def fetch_excerpt(root, spec, local=False):
    date_s, fn, st, du = spec
    root.mkdir(parents=True, exist_ok=True)
    if all((root / f"{slice_stem(date_s, st, du, b)}_top.npy").exists() and
           (root / f"{slice_stem(date_s, st, du, b)}_pos.npy").exists() for b in BUOYS):
        return [(b, "cached") for b in BUOYS]
    arc = (root / fn) if local else KeepAliveArchive(fn)
    statuses = []
    try:
        with h5py.File(arc, "r") as f:
            for b in BUOYS:
                stem = slice_stem(date_s, st, du, b)
                tp = root / f"{stem}_top.npy"
                pp = root / f"{stem}_pos.npy"
                if tp.exists() and pp.exists():
                    statuses.append((b, "cached"))
                    continue
                rk = f"recorders/Rec-{b}"
                if rk not in f:
                    statuses.append((b, "missing_recorder"))
                    continue
                g = f[rk]
                if "channels/Tetra-Top" not in g or "track" not in g:
                    statuses.append((b, "missing_channel"))
                    continue
                ch = g["channels/Tetra-Top"]
                if ch.shape[0] < (st + du) * RATE:
                    statuses.append((b, "too_short"))
                    continue
                pos = np.column_stack([g["track"][k][st:st + du] for k in "xyz"]).astype("<f8")
                if pos.shape != (du, 3):
                    statuses.append((b, "track_short"))
                    continue
                raw = (ch[st * RATE:(st + du) * RATE] if local else arc.piece(ch, st, du))
                sig = np.asarray(raw, dtype="<f4")
                np.save(pp, pos, allow_pickle=False)
                np.save(tp, sig, allow_pickle=False)
                statuses.append((b, "ok"))
    finally:
        if hasattr(arc, "close_conn"):
            arc.close_conn()
    return statuses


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
    if len(pks) == 0:
        return []
    out = []
    for k in pks:
        tb = t0 - rad + int(k)
        s = float(snr_oth[tb])
        if s >= smin:
            out.append((float(ncc[k]), (tb - t0) * 1000.0 / FS_E, tb, s))
    out.sort(reverse=True)
    return out[:kmax]


def loc3d(taus_ms, pos, ref, others, p_sec):
    pb = np.array([pos[b][p_sec] for b in [ref] + others], dtype=np.float64)
    td = np.asarray(taus_ms, dtype=np.float64) / 1000.0 * C_SOUND
    a_mat = pb[1:] - pb[0]
    u, _, _, _ = np.linalg.lstsq(a_mat, -td, rcond=None)
    un = float(np.linalg.norm(u))
    u = (u / un) if un > 1e-6 else np.array([1.0, 0.0, 0.0])
    x0 = pb.mean(axis=0) + 1500.0 * np.array([u[0], u[1], -abs(u[2]) - 0.1])
    x0[2] = float(np.clip(x0[2], -500.0, -5.0))
    sol = optimize.least_squares(
        lambda x: (np.linalg.norm(pb[1:] - x, axis=1) - np.linalg.norm(pb[0] - x)) - td,
        x0,
        bounds=([-25000.0, -25000.0, -600.0], [25000.0, 25000.0, -1.0]),
        max_nfev=60,
    )
    return sol.x, float(np.linalg.norm(sol.fun) / C_SOUND * 1000.0)


def win_stats(arr, t_start, t_end, min_n=3):
    ts = arr[:, 0]
    dts = np.diff(ts)
    m = ((ts[1:] >= t_start) & (ts[1:] < t_end) &
         (ts[:-1] >= t_start - 2.0) & (dts >= 0.25) & (dts <= 2.0))
    n_ok = int(m.sum())
    if n_ok < min_n:
        return None
    return float(np.log(np.median(dts[m]))), n_ok


def has_multibuoy_shared(arr_a, arr_b, t_lo, t_hi, tol_bins=6):
    sa = arr_a[(arr_a[:, 0] >= t_lo) & (arr_a[:, 0] < t_hi)]
    sb = arr_b[(arr_b[:, 0] >= t_lo) & (arr_b[:, 0] < t_hi)]
    for ra in sa:
        for rb in sb:
            if abs(ra[4] - rb[4]) > 1000:
                continue
            if sum(abs(ra[col] - rb[col]) <= tol_bins for col in (4, 5, 6, 7)) >= 2:
                return True
    return False


def analyze_excerpt_v2(root, spec, hashes=None, decoy=False):
    date_s, _, st, du = spec
    sigs, pos = {}, {}
    for b in BUOYS:
        stem = slice_stem(date_s, st, du, b)
        tp = root / f"{stem}_top.npy"
        pp = root / f"{stem}_pos.npy"
        if not (tp.exists() and pp.exists()):
            return {"date": date_s, "status": f"missing_{b}", "rows": [], "counts": {}}
        if hashes is not None:
            for p in (tp, pp):
                if p.name in hashes and sha256_file(p) != hashes[p.name]:
                    raise ValueError(f"SHA-256 mismatch for {p.name}")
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

    env_sw = {b: np.sqrt(np.mean(signal.sosfilt(SOS_SW, sigs[b]).reshape(-1, DS) ** 2, axis=1))
              for b in BUOYS}
    env_vh = {b: np.sqrt(np.mean(signal.sosfilt(SOS_VH, sigs[b]).reshape(-1, DS) ** 2, axis=1))
              for b in BUOYS}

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

    idx, _ = signal.find_peaks(snr[ref], height=3.0, distance=int(0.025 * FS_E))
    ml = max(lim.values()) + 40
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
    n_ambig = 0
    for t0 in idx:
        t_sec = t0 / FS_E
        cands = []
        for ci, tr in enumerate(tracks):
            dt = t_sec - tr[-1][0]
            if len(tr) >= 3 and 0.04 <= dt <= 45.0:
                exp_t = np.median([x[1:4] for x in tr[-7:]], axis=0)
                rs, sn_o, t_obs, tbs = [], [], [], []
                for bi, b in enumerate(others):
                    ctr = t0 + int(round(exp_t[bi] * FS_E / 1000.0))
                    if ctr - 28 < 0 or ctr + 29 >= len(logs[b]):
                        rs.append(0.0); sn_o.append(0.0); t_obs.append(0.0); tbs.append(ctr)
                        continue
                    r, tm, tb = xcorr_local(logs[ref], logs[b], t0, ctr, 12, h=12)
                    rs.append(r); sn_o.append(float(snr[b][tb])); t_obs.append(tm); tbs.append(tb)
                if min(rs) >= 0.45 and sum(r >= 0.65 and s >= 2.0 for r, s in zip(rs, sn_o)) >= 2:
                    ok = (abs(t_obs[0] - t_obs[1]) * FS_E / 1000.0 <= lim[(others[0], others[1])] and
                          abs(t_obs[0] - t_obs[2]) * FS_E / 1000.0 <= lim[(others[0], others[2])] and
                          abs(t_obs[1] - t_obs[2]) * FS_E / 1000.0 <= lim[(others[1], others[2])])
                    if ok:
                        cands.append((float(np.mean(rs)), ci, t_obs, tbs))
        if cands:
            cands.sort(reverse=True)
            if len(cands) == 1 or (cands[0][0] - cands[1][0] >= 0.06):
                _, ci, t_obs, tbs = cands[0]
                tracks[ci].append((t_sec, *t_obs, int(t0), *tbs, float(snr[ref][t0])))
                continue
            n_ambig += 1
            continue

        # Top-K global 4-buoy search with exact 3D closure <= 2.0 ms
        c0 = topk_xcorr(logs[ref], logs[others[0]], snr[others[0]], t0, lim[(ref, others[0])])
        if not c0:
            continue
        c1 = topk_xcorr(logs[ref], logs[others[1]], snr[others[1]], t0, lim[(ref, others[1])])
        if not c1:
            continue
        c2 = topk_xcorr(logs[ref], logs[others[2]], snr[others[2]], t0, lim[(ref, others[2])])
        if not c2:
            continue

        best_match = None
        best_sc = -1e9
        p_sec = min(int(t_sec), du - 1)
        for r0, tm0, tb0, s0 in c0:
            for r1, tm1, tb1, s1 in c1:
                if abs(tm0 - tm1) * FS_E / 1000.0 > lim[(others[0], others[1])]:
                    continue
                for r2, tm2, tb2, s2 in c2:
                    if (abs(tm0 - tm2) * FS_E / 1000.0 > lim[(others[0], others[2])] or
                            abs(tm1 - tm2) * FS_E / 1000.0 > lim[(others[1], others[2])]):
                        continue
                    if sum(r >= 0.68 and s >= 2.2 for r, s in ((r0, s0), (r1, s1), (r2, s2))) < 2:
                        continue
                    sc = r0 + r1 + r2
                    if sc > best_sc:
                        _, res3d = loc3d((tm0, tm1, tm2), pos, ref, others, p_sec)
                        if res3d <= 2.0:
                            best_sc = sc
                            best_match = (tm0, tm1, tm2, tb0, tb1, tb2)
        if best_match is None:
            continue
        tm0, tm1, tm2, tb0, tb1, tb2 = best_match
        tv = np.array([tm0, tm1, tm2], dtype=np.float64)
        best_c, best_d = None, 1e9
        for ci, tr in enumerate(tracks):
            dt = t_sec - tr[-1][0]
            if 0.04 <= dt <= 45.0:
                dm = float(np.linalg.norm(tv - np.median([x[1:4] for x in tr[-7:]], axis=0)))
                if dm <= 8.0 + 0.25 * dt and dm < best_d:
                    best_d, best_c = dm, ci
        rec = (t_sec, tm0, tm1, tm2, int(t0), tb0, tb1, tb2, float(snr[ref][t0]))
        if best_c is None:
            tracks.append([rec])
        else:
            tracks[best_c].append(rec)

    tr_arrs = [(ci, np.array(tr, dtype=np.float64)) for ci, tr in enumerate(tracks) if len(tr) >= 10]
    v20 = 0
    for _, arr in tr_arrs:
        if len(arr) >= 20:
            ps = int(np.clip(np.median(arr[:, 0]), 0, du - 1))
            _, res = loc3d(np.median(arr[:, 1:4], axis=0), pos, ref, others, ps)
            if res <= 2.5:
                v20 += 1

    rows = []
    no_nb = no_out = shared = 0
    for bi, (tid_b, rb) in enumerate(tr_arrs):
        for t0 in range(2 * W_SEC, du - G_SEC - W_SEC + 1, W_SEC):
            pb = rb[rb[:, 0] < t0]
            if len(pb) < 8:
                continue
            b1 = win_stats(pb, t0 - 2 * W_SEC, t0 - W_SEC)
            b2 = win_stats(pb, t0 - W_SEC, t0)
            if b1 is None or b2 is None:
                continue
            med_b = float(np.median(np.diff(pb[:, 0])))
            if not (0.30 <= med_b <= 1.80):
                continue
            tau_b = np.median(pb[-7:, 1:4], axis=0)
            xyz_b, res_b = loc3d(tau_b, pos, ref, others, min(t0, du - 1))
            if res_b > 2.5:
                continue

            cands_a = []
            for ai, (tid_a, ra) in enumerate(tr_arrs):
                if ai == bi:
                    continue
                pa = ra[ra[:, 0] < t0]
                if len(pa) < 8:
                    continue
                a1 = win_stats(pa, t0 - 2 * W_SEC, t0 - W_SEC)
                a2 = win_stats(pa, t0 - W_SEC, t0)
                if a1 is None or a2 is None:
                    continue
                med_a = float(np.median(np.diff(pa[:, 0])))
                if not (0.30 <= med_a <= 1.80):
                    continue
                tau_a = np.median(pa[-7:, 1:4], axis=0)
                sep = float(np.linalg.norm(tau_a - tau_b))
                if sep < 35.0:
                    continue
                xyz_a, res_a = loc3d(tau_a, pos, ref, others, min(t0, du - 1))
                if res_a > 2.5:
                    continue
                if has_multibuoy_shared(pa, pb, t0 - 2 * W_SEC, t0):
                    shared += 1
                    continue
                ina = pa[pa[:, 0] >= t0 - 2 * W_SEC]
                cands_a.append((float(np.median(ina[:, 8])), len(ina), -tid_a,
                                ai, a1[0], a2[0], sep, xyz_a, res_a))
            if not cands_a:
                no_nb += 1
                continue
            cands_a.sort(reverse=True)
            _, _, _, ai_sel, a1v, a2v, sep, xyz_a, res_a = cands_a[0]
            tid_a_sel, ra_sel = tr_arrs[ai_sel]

            b3 = win_stats(rb, t0 + G_SEC, t0 + G_SEC + W_SEC)
            if b3 is None:
                no_out += 1
                continue
            r_ref = pos[ref][min(t0, du - 1)]
            dc = float((np.linalg.norm(xyz_a - xyz_b) +
                        np.linalg.norm(xyz_b - r_ref) -
                        np.linalg.norm(xyz_a - r_ref)) / C_SOUND)
            af1 = (win_stats(ra_sel, t0 + G_SEC + W_SEC, t0 + G_SEC + 2 * W_SEC)
                   if t0 + G_SEC + 3 * W_SEC <= du else None)
            af2 = (win_stats(ra_sel, t0 + G_SEC + 2 * W_SEC, t0 + G_SEC + 3 * W_SEC)
                   if t0 + G_SEC + 3 * W_SEC <= du else None)
            daf = (af2[0] - af1[0]) if (af1 is not None and af2 is not None) else None
            rows.append({
                "date": date_s,
                "ref": ref,
                "t0": int(t0),
                "tid_a": int(tid_a_sel),
                "tid_b": int(tid_b),
                "b1": b1[0],
                "b2": b2[0],
                "b3": b3[0],
                "y": b3[0] - b2[0],
                "db_prev": b2[0] - b1[0],
                "a1": a1v,
                "a2": a2v,
                "da_raw": a2v - a1v,
                "da": float(np.clip(a2v - a1v, -CLIP_DA, CLIP_DA)),
                "da_fut_raw": daf,
                "da_fut": None if daf is None else float(np.clip(daf, -CLIP_DA, CLIP_DA)),
                "sep_ms": sep,
                "dcausal_s": dc,
                "res_a_ms": res_a,
                "res_b_ms": res_b,
            })

    rows.sort(key=lambda r: (r["t0"], r["tid_b"]))
    return {
        "date": date_s,
        "status": "ok",
        "ref": ref,
        "rows": rows,
        "counts": {
            "peaks_raw": n_raw,
            "peaks_sw": n_sw,
            "ambiguous_clicks": n_ambig,
            "raw_tracks": len(tracks),
            "verified_tracks_20": v20,
            "abstained_no_neighbor": no_nb,
            "abstained_shared": shared,
            "abstained_no_outcome": no_out,
            "scored": len(rows),
        },
    }


def capped_date_weights(dates_arr, cap=WEIGHT_CAP):
    uniq, cnts = np.unique(dates_arr, return_counts=True)
    cmap = dict(zip(uniq, cnts))
    w = np.array([min(cmap[d], cap) / cmap[d] for d in dates_arr], dtype=np.float64)
    return w


def fit_capped_ridge(x_tr, y_tr, dates_tr, lam=RIDGE_LAMBDA):
    w = capped_date_weights(dates_tr)
    w = w * (len(y_tr) / np.sum(w))
    w_sum = np.sum(w)
    mu = np.sum(w[:, None] * x_tr, axis=0) / w_sum
    var = np.sum(w[:, None] * (x_tr - mu) ** 2, axis=0) / w_sum
    sd = np.maximum(np.sqrt(var), 1e-8)
    z = (x_tr - mu) / sd
    design = np.column_stack([np.ones(len(y_tr)), z])
    zw = design * w[:, None]
    pen = np.diag([0.0] + [lam] * x_tr.shape[1])
    beta = np.linalg.solve(design.T @ zw + pen, zw.T @ y_tr)
    return mu, sd, beta


def lodo_eval_v2(rows, keys):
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
        per_date[d] = {
            "n": int(te.sum()),
            "mse": float(np.mean(err ** 2)),
            "mae": float(np.mean(np.abs(err))),
            "slope_last": float(beta[-1] / sd[-1]),
        }
        slopes.append(float(beta[-1] / sd[-1]))
    return per_date, preds, slopes


def agg_capped(per_date_dict, key="mse"):
    ds = sorted(per_date_dict)
    ws = np.array([min(per_date_dict[d]["n"], WEIGHT_CAP) for d in ds], dtype=np.float64)
    vs = np.array([per_date_dict[d][key] for d in ds], dtype=np.float64)
    return float(np.sum(ws * vs) / np.sum(ws))


def evaluate_suite_v2(rows, run_perm=True):
    dates_elig = sorted({r["date"] for r in rows})
    if len(dates_elig) < 2:
        return {"n_dates": len(dates_elig), "n_rows": len(rows)}

    pd0, p0, _ = lodo_eval_v2(rows, ["b2", "db_prev"])
    pd1, p1, slopes = lodo_eval_v2(rows, ["b2", "db_prev", "da"])

    y = np.array([r["y"] for r in rows], dtype=np.float64)
    da = np.array([r["da"] for r in rows], dtype=np.float64)
    dates = np.array([r["date"] for r in rows])

    mse0 = agg_capped(pd0, "mse")
    mse1 = agg_capped(pd1, "mse")
    mae0 = agg_capped(pd0, "mae")
    mae1 = agg_capped(pd1, "mae")
    saving = mse0 - mse1

    # Also strict unweighted equal-date on dates with n>=5, and pooled across all rows
    d_ge5 = [d for d in dates_elig if pd0[d]["n"] >= 5]
    eq_ge5_saving = (float(np.mean([pd0[d]["mse"] - pd1[d]["mse"] for d in d_ge5]))
                     if d_ge5 else None)
    pooled_mse0 = float(np.mean((y - p0) ** 2))
    pooled_mse1 = float(np.mean((y - p1) ** 2))

    def capped_mse_pred(pvec):
        tmp = {d: {"n": int(np.sum(dates == d)),
                   "mse": float(np.mean((y[dates == d] - pvec[dates == d]) ** 2))}
               for d in dates_elig}
        return agg_capped(tmp, "mse")

    mse_pers = capped_mse_pred(np.zeros_like(y))
    mse_pers_pos = capped_mse_pred(0.10 * da)
    mse_pers_neg = capped_mse_pred(-0.10 * da)
    mse_m0_pos = capped_mse_pred(p0 + 0.10 * da)
    mse_m0_neg = capped_mse_pred(p0 - 0.10 * da)
    pooled_pers = float(np.mean(y ** 2))
    pooled_pers_pos = float(np.mean((y - 0.10 * da) ** 2))
    pooled_pers_neg = float(np.mean((y + 0.10 * da) ** 2))

    date_savings = {d: pd0[d]["mse"] - pd1[d]["mse"] for d in dates_elig}
    wins_all = sum(v > 0 for v in date_savings.values())
    wins_ge5 = sum(date_savings[d] > 0 for d in d_ge5)

    # Leave-one-date-out sensitivity
    lodo_drop = {}
    for drop_d in dates_elig:
        sub = [r for r in rows if r["date"] != drop_d]
        if len({r["date"] for r in sub}) >= 2:
            s0, _, _ = lodo_eval_v2(sub, ["b2", "db_prev"])
            s1, _, _ = lodo_eval_v2(sub, ["b2", "db_prev", "da"])
            lodo_drop[drop_d] = agg_capped(s0, "mse") - agg_capped(s1, "mse")

    # Largest-pair-per-date deletion
    kept_no_dom = []
    for d in dates_elig:
        drows = [r for r in rows if r["date"] == d]
        counts = {}
        for r in drows:
            k = (r["tid_a"], r["tid_b"])
            counts[k] = counts.get(k, 0) + 1
        dom_pair = max(sorted(counts), key=lambda k: counts[k])
        kept_no_dom.extend([r for r in drows if (r["tid_a"], r["tid_b"]) != dom_pair])
    dom_res = None
    if len({r["date"] for r in kept_no_dom}) >= 2:
        s0, _, _ = lodo_eval_v2(kept_no_dom, ["b2", "db_prev"])
        s1, _, _ = lodo_eval_v2(kept_no_dom, ["b2", "db_prev", "da"])
        dom_res = {
            "n_dates": len(s0),
            "n_rows": len(kept_no_dom),
            "saving": agg_capped(s0, "mse") - agg_capped(s1, "mse"),
        }

    # Date bootstrap 95% CI (2000 draws, seed 20261222)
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

    # Within-date circular shift permutation (999 draws, seed 20261221)
    p_shift = p_shift_pers_pos = None
    if run_perm:
        rng_p = np.random.default_rng(20261221)
        by_d = {d: np.flatnonzero(dates == d) for d in dates_elig}
        ge_ridge = 0
        ge_ppos = 0
        obs_ppos = mse_pers - mse_pers_pos
        for _ in range(999):
            perm_rows = [dict(r) for r in rows]
            da_perm = da.copy()
            for d, inds in by_d.items():
                sh = int(rng_p.integers(0, len(inds)))
                vals = np.roll(da[inds], sh)
                da_perm[inds] = vals
                for ii, val in zip(inds, vals):
                    perm_rows[ii]["da"] = float(val)
            ps1, _, _ = lodo_eval_v2(perm_rows, ["b2", "db_prev", "da"])
            if (mse0 - agg_capped(ps1, "mse")) >= saving:
                ge_ridge += 1
            if (mse_pers - capped_mse_pred(0.10 * da_perm)) >= obs_ppos:
                ge_ppos += 1
        p_shift = (1 + ge_ridge) / 1000.0
        p_shift_pers_pos = (1 + ge_ppos) / 1000.0

    # Reverse-time future-A placebo
    fut = [r for r in rows if r["da_fut"] is not None]
    placebo = None
    if len({r["date"] for r in fut}) >= 2:
        f0, _, _ = lodo_eval_v2(fut, ["b2", "db_prev"])
        fp, _, slp = lodo_eval_v2(fut, ["b2", "db_prev", "da"])
        ff, _, slf = lodo_eval_v2(fut, ["b2", "db_prev", "da_fut"])
        placebo = {
            "n_dates": len(f0),
            "n_rows": len(fut),
            "mse0": agg_capped(f0, "mse"),
            "saving_past": agg_capped(f0, "mse") - agg_capped(fp, "mse"),
            "saving_future": agg_capped(f0, "mse") - agg_capped(ff, "mse"),
            "median_slope_past": float(np.median(slp)),
            "median_slope_future": float(np.median(slf)),
        }

    # Causal travel-time subsets
    causal_sub = {}
    for cut in (4.0, 3.0):
        crows = [r for r in rows if r["dcausal_s"] <= cut]
        if len({r["date"] for r in crows}) >= 2:
            c0, _, _ = lodo_eval_v2(crows, ["b2", "db_prev"])
            c1, _, slc = lodo_eval_v2(crows, ["b2", "db_prev", "da"])
            causal_sub[str(cut)] = {
                "n_dates": len(c0),
                "n_rows": len(crows),
                "saving": agg_capped(c0, "mse") - agg_capped(c1, "mse"),
                "median_slope": float(np.median(slc)),
            }

    return {
        "n_dates": len(dates_elig),
        "n_dates_ge5": len(d_ge5),
        "n_dates_ge10": sum(pd0[d]["n"] >= 10 for d in dates_elig),
        "n_rows": len(rows),
        "mse_pers": mse_pers,
        "mse_pers_pos": mse_pers_pos,
        "mse_pers_neg": mse_pers_neg,
        "mse0": mse0,
        "mse1": mse1,
        "saving": saving,
        "rel_saving": saving / max(mse0, 1e-12),
        "eq_ge5_saving": eq_ge5_saving,
        "pooled_mse0": pooled_mse0,
        "pooled_mse1": pooled_mse1,
        "pooled_saving": pooled_mse0 - pooled_mse1,
        "pooled_pers": pooled_pers,
        "pooled_pers_pos": pooled_pers_pos,
        "pooled_pers_neg": pooled_pers_neg,
        "mae0": mae0,
        "mae1": mae1,
        "mae_saving": mae0 - mae1,
        "mse_m0_pos": mse_m0_pos,
        "mse_m0_neg": mse_m0_neg,
        "wins_all": wins_all,
        "wins_ge5": wins_ge5,
        "slopes": slopes,
        "median_slope": float(np.median(slopes)),
        "pos_folds": sum(s > 0 for s in slopes),
        "ci_saving_95": ci_s,
        "ci_rel_95": ci_rel,
        "p_shift": p_shift,
        "p_shift_pers_pos": p_shift_pers_pos,
        "lodo_drop": lodo_drop,
        "dom_pair_drop": dom_res,
        "placebo_future": placebo,
        "causal_subsets": causal_sub,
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
        "preds0": p0.tolist(),
        "preds1": p1.tolist(),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="External S09 directory")
    ap.add_argument("--download", action="store_true", help="Stream missing excerpts via keep-alive HTTP")
    ap.add_argument("--stream-clean", action="store_true", help="Stream one date at a time and delete raw *_top.npy after scoring")
    ap.add_argument("--local", action="store_true", help="Read full local HDF5 files")
    ap.add_argument("--decoy", action="store_true", help="Also run shifted-buoy decoy tracker control")
    ap.add_argument("--manifest", type=Path, default=Path(__file__).with_name("pace-coupling.sha256"))
    ap.add_argument("--json-out", type=Path, help="Optional JSON output outside checkout")
    opts = ap.parse_args()

    hashes = load_manifest(opts.manifest) if opts.manifest.exists() else None
    all_rows = []
    date_reps = []
    decoy_reps = []
    for spec in CYCLE2_UNSCORED:
        if opts.download or opts.stream_clean:
            dl = fetch_excerpt(opts.folder, spec, local=opts.local)
            print("fetch", spec[0], dl, flush=True)
        rep = analyze_excerpt_v2(opts.folder, spec, hashes=hashes, decoy=False)
        date_reps.append({k: v for k, v in rep.items() if k != "rows"})
        all_rows.extend(rep["rows"])
        c = rep["counts"]
        print(f"v2 {rep['date']} status={rep['status']} ref={rep.get('ref','-')} "
              f"sw={c.get('peaks_sw',0)} v20={c.get('verified_tracks_20',0)} "
              f"scored={c.get('scored',0)} no_out={c.get('abstained_no_outcome',0)}", flush=True)
        if opts.decoy and rep["status"] == "ok":
            drep = analyze_excerpt_v2(opts.folder, spec, hashes=hashes, decoy=True)
            dc = drep["counts"]
            decoy_reps.append({"date": drep["date"], "counts": dc})
            print(f"  v2-decoy {drep['date']}: v20={dc.get('verified_tracks_20',0)} scored={dc.get('scored',0)}", flush=True)
        if opts.stream_clean:
            for b in BUOYS:
                tp = opts.folder / f"{slice_stem(spec[0], spec[2], spec[3], b)}_top.npy"
                if tp.exists():
                    tp.unlink()

    ev = evaluate_suite_v2(all_rows, run_perm=True)
    out = {
        "dates": date_reps,
        "decoy": decoy_reps,
        "evaluation": {k: v for k, v in ev.items() if k not in ("preds0", "preds1")},
    }
    print("\n=== CYCLE-2 HELD-OUT EVALUATION ===")
    print(json.dumps(out["evaluation"], indent=2))
    if opts.json_out:
        out["rows"] = all_rows
        opts.json_out.write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
