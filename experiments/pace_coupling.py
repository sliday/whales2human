"""Pre-registered 4-buoy test of 10-second sperm whale pace coupling in S09 WhaleSonic.

Streams or reads synchronized 100 kHz Tetra-Top channels and 1 Hz GPS tracks from
four WhaleSonic buoys (Rec-A, Rec-B, Rec-C, Rec-D) kept outside the repository tree.
See experiments/pace-coupling-plan.md for the frozen protocol and decision criteria.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
import subprocess
from pathlib import Path

import h5py
import numpy as np
from scipy import optimize, signal

URL = "https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
BLOCK = 262144
RATE = 100000
DS = 50
FS_E = RATE // DS  # 2000 Hz (0.5 ms envelope bins)
C_SOUND = 1469.1   # m/s from WhaleSonic bottom_hydrophones.yaml
BUOYS = ("A", "B", "C", "D")
W_SEC = 10
G_SEC = 4
RIDGE_LAMBDA = 5.0
CLIP_DA = 0.5

DEV_EXCERPTS = [
    ("2023-12-15", "2023-12-15--21-24-43--00-50-34.hdf5", 300, 360),
]

RESERVED_EXCERPTS = [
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

SOS_SW = signal.butter(4, (1500, 12000), "bandpass", fs=RATE, output="sos")
SOS_VH = signal.butter(4, (15000, 35000), "bandpass", fs=RATE, output="sos")


class RangeArchive(io.RawIOBase):
    """Seekable HTTP byte-range reader for remote WhaleSonic HDF5 files."""

    def __init__(self, filename):
        self.url = URL + filename
        self.pos = self.size = 0
        self.cache = {0: self.fetch(0, BLOCK)}
        self.audio = []

    def fetch(self, pos, size):
        end = pos + size - 1
        raw = subprocess.check_output([
            "curl", "-fsSL", "--retry", "4", "--retry-delay", "2",
            "--max-time", "240", "--max-filesize", str(size),
            "--range", f"{pos}-{end}", "--dump-header", "-", self.url,
        ])
        headers, data = raw[:-size].lower().splitlines(), raw[-size:]
        prefix = f"content-range: bytes {pos}-{end}/".encode()
        matches = [line for line in headers if line.startswith(prefix)]
        if len(matches) != 1 or len(data) != size:
            raise OSError(f"Archive range read failed for {self.url}")
        self.size = int(matches[0][len(prefix):])
        return data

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
            if spans and left - spans[-1][1] <= 100000 and right - spans[-1][0] <= 16000000:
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


def load_manifest(manifest_path):
    if not manifest_path.exists():
        return {}
    out = {}
    for line in manifest_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, name = line.split(None, 1)
        out[name.strip()] = digest.strip()
    return out


def download_buoy(root, date_s, filename, start_sec, dur_sec, buoy, local=False):
    stem = slice_stem(date_s, start_sec, dur_sec, buoy)
    top_path = root / f"{stem}_top.npy"
    pos_path = root / f"{stem}_pos.npy"
    if top_path.exists() and pos_path.exists():
        return buoy, "cached"
    arc = (root / filename) if local else RangeArchive(filename)
    with h5py.File(arc, "r") as f:
        rec_key = f"recorders/Rec-{buoy}"
        if rec_key not in f:
            return buoy, "missing_recorder"
        g = f[rec_key]
        if "channels/Tetra-Top" not in g or "track" not in g:
            return buoy, "missing_channel"
        ch = g["channels/Tetra-Top"]
        if ch.shape[0] < (start_sec + dur_sec) * RATE:
            return buoy, "too_short"
        pos = np.column_stack([g["track"][k][start_sec:start_sec + dur_sec] for k in "xyz"]).astype("<f8")
        if pos.shape != (dur_sec, 3):
            return buoy, "track_short"
        raw = (ch[start_sec * RATE:(start_sec + dur_sec) * RATE] if local
               else arc.piece(ch, start_sec, dur_sec))
        sig = np.asarray(raw, dtype="<f4")
    tmp_p = pos_path.with_suffix(".tmp.npy")
    tmp_s = top_path.with_suffix(".tmp.npy")
    np.save(tmp_p, pos, allow_pickle=False)
    np.save(tmp_s, sig, allow_pickle=False)
    tmp_p.replace(pos_path)
    tmp_s.replace(top_path)
    return buoy, "downloaded"


def download_excerpt(root, spec, local=False, workers=4):
    date_s, filename, start_sec, dur_sec = spec
    root.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(download_buoy, root, date_s, filename, start_sec, dur_sec, b, local)
                for b in BUOYS]
        res = [f.result() for f in futs]
    return res


def xcorr_peak(log_ref, log_oth, t0, center, rad, h=12):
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


def has_multibuoy_shared_click(arr_a, arr_b, t_lo, t_hi, tol_bins=6):
    sub_a = arr_a[(arr_a[:, 0] >= t_lo) & (arr_a[:, 0] < t_hi)]
    sub_b = arr_b[(arr_b[:, 0] >= t_lo) & (arr_b[:, 0] < t_hi)]
    for ra in sub_a:
        for rb in sub_b:
            if abs(ra[4] - rb[4]) > 1000:
                continue
            if sum(abs(ra[col] - rb[col]) <= tol_bins for col in (4, 5, 6, 7)) >= 2:
                return True
    return False


def analyze_excerpt(root, spec, hashes=None, decoy=False):
    date_s, filename, start_sec, dur_sec = spec
    sigs, pos = {}, {}
    for b in BUOYS:
        stem = slice_stem(date_s, start_sec, dur_sec, b)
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
        if len(sigs[b]) != dur_sec * RATE or pos[b].shape != (dur_sec, 3):
            return {"date": date_s, "status": f"bad_shape_{b}", "rows": [], "counts": {}}

    if decoy:
        sigs = dict(sigs)
        sigs["C"] = np.roll(sigs["C"], 3 * RATE)
        sigs["D"] = np.roll(sigs["D"], 7 * RATE)

    env_sw = {b: np.sqrt(np.mean(signal.sosfilt(SOS_SW, sigs[b]).reshape(-1, DS) ** 2, axis=1))
              for b in BUOYS}
    env_vh = {b: np.sqrt(np.mean(signal.sosfilt(SOS_VH, sigs[b]).reshape(-1, DS) ** 2, axis=1))
              for b in BUOYS}

    # Strictly causal reference buoy selection from first 20 s only
    ref = min(BUOYS, key=lambda b: float(np.median(env_sw[b][:20 * FS_E])))
    others = [b for b in BUOYS if b != ref]

    snr_sw = {}
    for b in BUOYS:
        bg_sec = np.median(env_sw[b].reshape(-1, FS_E), axis=1)
        bg_prev = np.concatenate([[bg_sec[0]], bg_sec[:-1]])
        snr_sw[b] = env_sw[b] / np.maximum(np.repeat(bg_prev, FS_E), 1e-12)
    log_s = {b: np.log1p(snr_sw[b]) for b in BUOYS}

    lim = {(b1, b2): int(np.ceil((np.linalg.norm(pos[b1] - pos[b2], axis=1).max() + 15.0) / 1450.0 * FS_E))
           for b1 in BUOYS for b2 in BUOYS if b1 != b2}

    idx, _ = signal.find_peaks(snr_sw[ref], height=3.0, distance=int(0.025 * FS_E))
    max_lim = max(lim.values()) + 40
    idx = idx[(idx >= max_lim) & (idx < len(snr_sw[ref]) - max_lim)]
    n_peaks_raw = len(idx)
    offs = np.arange(-10, 11)
    if len(idx):
        sw_vh = 10.0 * np.log10(
            (np.sum(env_sw[ref][idx[:, None] + offs] ** 2, axis=1) + 1e-12) /
            (np.sum(env_vh[ref][idx[:, None] + offs] ** 2, axis=1) + 1e-12)
        )
        idx = idx[sw_vh >= 6.0]
    n_peaks_sw = len(idx)

    tracks = []
    n_ambiguous_clicks = 0
    for t0 in idx:
        t_sec = t0 / FS_E
        cands = []
        for ci, tr in enumerate(tracks):
            dt = t_sec - tr[-1][0]
            if len(tr) >= 3 and 0.04 <= dt <= 45.0:
                exp_tau = np.median([x[1:4] for x in tr[-7:]], axis=0)
                rs, sn_o, taus_obs, tbs = [], [], [], []
                for bi, b in enumerate(others):
                    center = t0 + int(round(exp_tau[bi] * FS_E / 1000.0))
                    if center - 24 < 0 or center + 25 >= len(log_s[b]):
                        rs.append(0.0); sn_o.append(0.0); taus_obs.append(0.0); tbs.append(center)
                        continue
                    r, tau_ms, tb = xcorr_peak(log_s[ref], log_s[b], t0, center, 10, h=12)
                    rs.append(r); sn_o.append(float(snr_sw[b][tb])); taus_obs.append(tau_ms); tbs.append(tb)
                if min(rs) >= 0.55 and sum(r >= 0.68 and s >= 2.0 for r, s in zip(rs, sn_o)) >= 2:
                    ok = (abs(taus_obs[0] - taus_obs[1]) * FS_E / 1000.0 <= lim[(others[0], others[1])] and
                          abs(taus_obs[0] - taus_obs[2]) * FS_E / 1000.0 <= lim[(others[0], others[2])] and
                          abs(taus_obs[1] - taus_obs[2]) * FS_E / 1000.0 <= lim[(others[1], others[2])])
                    if ok:
                        cands.append((float(np.mean(rs)), ci, taus_obs, tbs))
        if cands:
            cands.sort(reverse=True)
            if len(cands) == 1 or (cands[0][0] - cands[1][0] >= 0.08):
                _, ci, taus_obs, tbs = cands[0]
                tracks[ci].append((t_sec, *taus_obs, int(t0), *tbs, float(snr_sw[ref][t0])))
                continue
            n_ambiguous_clicks += 1
            continue

        taus, rs, sn_o, tbs = [], [], [], []
        for b in others:
            r, tau_ms, tb = xcorr_peak(log_s[ref], log_s[b], t0, t0, lim[(ref, b)], h=12)
            taus.append(tau_ms); rs.append(r); sn_o.append(float(snr_sw[b][tb])); tbs.append(tb)
        ok = (abs(taus[0] - taus[1]) * FS_E / 1000.0 <= lim[(others[0], others[1])] and
              abs(taus[0] - taus[2]) * FS_E / 1000.0 <= lim[(others[0], others[2])] and
              abs(taus[1] - taus[2]) * FS_E / 1000.0 <= lim[(others[1], others[2])])
        if ok and min(rs) >= 0.58 and sum(r >= 0.68 and s >= 2.2 for r, s in zip(rs, sn_o)) >= 2:
            tv = np.array(taus)
            best_c, best_d = None, 1e9
            for ci, tr in enumerate(tracks):
                dt = t_sec - tr[-1][0]
                if 0.04 <= dt <= 45.0:
                    dm = float(np.linalg.norm(tv - np.median([x[1:4] for x in tr[-7:]], axis=0)))
                    if dm <= 7.0 + 0.2 * dt and dm < best_d:
                        best_d, best_c = dm, ci
            if best_c is None:
                tracks.append([(t_sec, *taus, int(t0), *tbs, float(snr_sw[ref][t0]))])
            else:
                tracks[best_c].append((t_sec, *taus, int(t0), *tbs, float(snr_sw[ref][t0])))

    track_arrs = [(ci, np.array(tr, dtype=np.float64)) for ci, tr in enumerate(tracks) if len(tr) >= 10]
    n_verified_20 = 0
    for _, arr in track_arrs:
        if len(arr) >= 20:
            p_sec = int(np.clip(np.median(arr[:, 0]), 0, dur_sec - 1))
            _, res = loc3d(np.median(arr[:, 1:4], axis=0), pos, ref, others, p_sec)
            if res <= 2.5:
                n_verified_20 += 1

    rows = []
    abstained_no_outcome = 0
    abstained_shared = 0
    abstained_no_neighbor = 0
    for bi_idx, (tid_b, rb) in enumerate(track_arrs):
        for t0 in range(2 * W_SEC, dur_sec - G_SEC - W_SEC + 1, W_SEC):
            past_b = rb[rb[:, 0] < t0]
            if len(past_b) < 8:
                continue
            b1 = win_stats(past_b, t0 - 2 * W_SEC, t0 - W_SEC)
            b2 = win_stats(past_b, t0 - W_SEC, t0)
            if b1 is None or b2 is None:
                continue
            med_b_past = float(np.median(np.diff(past_b[:, 0])))
            if not (0.30 <= med_b_past <= 1.80):
                continue
            tau_b = np.median(past_b[-7:, 1:4], axis=0)
            xyz_b, res_b = loc3d(tau_b, pos, ref, others, min(t0, dur_sec - 1))
            if res_b > 2.5:
                continue

            cands_a = []
            for ai_idx, (tid_a, ra) in enumerate(track_arrs):
                if ai_idx == bi_idx:
                    continue
                past_a = ra[ra[:, 0] < t0]
                if len(past_a) < 8:
                    continue
                a1 = win_stats(past_a, t0 - 2 * W_SEC, t0 - W_SEC)
                a2 = win_stats(past_a, t0 - W_SEC, t0)
                if a1 is None or a2 is None:
                    continue
                med_a_past = float(np.median(np.diff(past_a[:, 0])))
                if not (0.30 <= med_a_past <= 1.80):
                    continue
                tau_a = np.median(past_a[-7:, 1:4], axis=0)
                sep_ms = float(np.linalg.norm(tau_a - tau_b))
                if sep_ms < 35.0:
                    continue
                xyz_a, res_a = loc3d(tau_a, pos, ref, others, min(t0, dur_sec - 1))
                if res_a > 2.5:
                    continue
                if has_multibuoy_shared_click(past_a, past_b, t0 - 2 * W_SEC, t0):
                    abstained_shared += 1
                    continue
                in_a = past_a[past_a[:, 0] >= t0 - 2 * W_SEC]
                cands_a.append((float(np.median(in_a[:, 8])), len(in_a), -tid_a,
                                ai_idx, a1[0], a2[0], sep_ms, xyz_a, res_a))
            if not cands_a:
                abstained_no_neighbor += 1
                continue
            cands_a.sort(reverse=True)
            _, _, _, ai_idx, a1v, a2v, sep_ms, xyz_a, res_a = cands_a[0]
            tid_a_sel, ra_sel = track_arrs[ai_idx]

            b3 = win_stats(rb, t0 + G_SEC, t0 + G_SEC + W_SEC)
            if b3 is None:
                abstained_no_outcome += 1
                continue
            r_ref = pos[ref][min(t0, dur_sec - 1)]
            dcausal = float((np.linalg.norm(xyz_a - xyz_b) +
                             np.linalg.norm(xyz_b - r_ref) -
                             np.linalg.norm(xyz_a - r_ref)) / C_SOUND)
            af1 = (win_stats(ra_sel, t0 + G_SEC + W_SEC, t0 + G_SEC + 2 * W_SEC)
                   if t0 + G_SEC + 3 * W_SEC <= dur_sec else None)
            af2 = (win_stats(ra_sel, t0 + G_SEC + 2 * W_SEC, t0 + G_SEC + 3 * W_SEC)
                   if t0 + G_SEC + 3 * W_SEC <= dur_sec else None)
            d_a_fut = (af2[0] - af1[0]) if (af1 is not None and af2 is not None) else None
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
                "da_fut_raw": d_a_fut,
                "da_fut": None if d_a_fut is None else float(np.clip(d_a_fut, -CLIP_DA, CLIP_DA)),
                "sep_ms": sep_ms,
                "dcausal_s": dcausal,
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
            "peaks_raw": n_peaks_raw,
            "peaks_sw": n_peaks_sw,
            "ambiguous_clicks": n_ambiguous_clicks,
            "raw_tracks": len(tracks),
            "verified_tracks_20": n_verified_20,
            "abstained_no_neighbor": abstained_no_neighbor,
            "abstained_shared": abstained_shared,
            "abstained_no_outcome": abstained_no_outcome,
            "scored": len(rows),
        },
    }


def fit_weighted_ridge(x_tr, y_tr, dates_tr, lam=RIDGE_LAMBDA):
    uniq, counts = np.unique(dates_tr, return_counts=True)
    cmap = dict(zip(uniq, counts))
    w = np.array([1.0 / cmap[d] for d in dates_tr], dtype=np.float64)
    w = w * (len(y_tr) / np.sum(w))
    w_sum = np.sum(w)
    mu = np.sum(w[:, None] * x_tr, axis=0) / w_sum
    var = np.sum(w[:, None] * (x_tr - mu) ** 2, axis=0) / w_sum
    sd = np.maximum(np.sqrt(var), 1e-8)
    z = (x_tr - mu) / sd
    design = np.column_stack([np.ones(len(y_tr)), z])
    zw = design * w[:, None]
    gram = design.T @ zw
    pen = np.diag([0.0] + [lam] * x_tr.shape[1])
    beta = np.linalg.solve(gram + pen, zw.T @ y_tr)
    return mu, sd, beta


def lodo_eval(rows, feature_keys):
    if not rows:
        return {}, [], []
    dates = np.array([r["date"] for r in rows])
    y = np.array([r["y"] for r in rows], dtype=np.float64)
    x = np.column_stack([[r[k] for r in rows] for k in feature_keys]).astype(np.float64)
    uniq_dates = sorted(set(dates))
    if len(uniq_dates) < 2:
        return {}, [], []
    preds = np.zeros(len(rows), dtype=np.float64)
    per_date = {}
    slopes = []
    for d in uniq_dates:
        te = dates == d
        tr = ~te
        mu, sd, beta = fit_weighted_ridge(x[tr], y[tr], dates[tr])
        z_te = (x[te] - mu) / sd
        p_te = beta[0] + z_te @ beta[1:]
        preds[te] = p_te
        err = y[te] - p_te
        per_date[d] = {
            "n": int(te.sum()),
            "mse": float(np.mean(err ** 2)),
            "mae": float(np.mean(np.abs(err))),
            "beta_last": float(beta[-1] / sd[-1]),
        }
        slopes.append(float(beta[-1] / sd[-1]))
    return per_date, preds, slopes


def evaluate_suite(rows, run_perm=True):
    dates_elig = sorted({r["date"] for r in rows})
    if len(dates_elig) < 2:
        return {"n_dates": len(dates_elig), "n_rows": len(rows)}

    pd0, p0, _ = lodo_eval(rows, ["b2", "db_prev"])
    pd1, p1, slopes = lodo_eval(rows, ["b2", "db_prev", "da"])

    y = np.array([r["y"] for r in rows], dtype=np.float64)
    da = np.array([r["da"] for r in rows], dtype=np.float64)
    dates = np.array([r["date"] for r in rows])

    mse0 = float(np.mean([pd0[d]["mse"] for d in dates_elig]))
    mse1 = float(np.mean([pd1[d]["mse"] for d in dates_elig]))
    mae0 = float(np.mean([pd0[d]["mae"] for d in dates_elig]))
    mae1 = float(np.mean([pd1[d]["mae"] for d in dates_elig]))
    saving = mse0 - mse1

    # Persistence and fixed-weight rules
    def eq_mse(pred_vec):
        return float(np.mean([np.mean((y[dates == d] - pred_vec[dates == d]) ** 2) for d in dates_elig]))

    mse_pers = eq_mse(np.zeros_like(y))
    mse_m0_pos = eq_mse(p0 + 0.10 * da)
    mse_m0_neg = eq_mse(p0 - 0.10 * da)
    mse_pers_pos = eq_mse(0.10 * da)
    mse_pers_neg = eq_mse(-0.10 * da)

    date_savings = {d: pd0[d]["mse"] - pd1[d]["mse"] for d in dates_elig}
    wins = sum(v > 0 for v in date_savings.values())

    # Leave-one-date-out sensitivity of equal-date saving
    lodo_drop = {}
    for drop_d in dates_elig:
        sub = [r for r in rows if r["date"] != drop_d]
        if len({r["date"] for r in sub}) >= 2:
            s0, _, _ = lodo_eval(sub, ["b2", "db_prev"])
            s1, _, _ = lodo_eval(sub, ["b2", "db_prev", "da"])
            ds_sub = sorted(s0)
            lodo_drop[drop_d] = float(np.mean([s0[d]["mse"] - s1[d]["mse"] for d in ds_sub]))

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
        s0, _, _ = lodo_eval(kept_no_dom, ["b2", "db_prev"])
        s1, _, _ = lodo_eval(kept_no_dom, ["b2", "db_prev", "da"])
        ds_sub = sorted(s0)
        dom_res = {
            "n_dates": len(ds_sub),
            "n_rows": len(kept_no_dom),
            "saving": float(np.mean([s0[d]["mse"] - s1[d]["mse"] for d in ds_sub])),
        }

    # Date bootstrap 95% CI (2000 draws, seed 20261222)
    rng_b = np.random.default_rng(20261222)
    d_sav_vec = np.array([date_savings[d] for d in dates_elig], dtype=np.float64)
    d_m0_vec = np.array([pd0[d]["mse"] for d in dates_elig], dtype=np.float64)
    idx_b = rng_b.integers(0, len(dates_elig), size=(2000, len(dates_elig)))
    boot_s = d_sav_vec[idx_b].mean(axis=1)
    boot_rel = boot_s / np.maximum(d_m0_vec[idx_b].mean(axis=1), 1e-12)
    ci_s = [float(np.quantile(boot_s, 0.025)), float(np.quantile(boot_s, 0.975))]
    ci_rel = [float(np.quantile(boot_rel, 0.025)), float(np.quantile(boot_rel, 0.975))]

    # Within-date circular shift permutation (999 draws, seed 20261221)
    p_shift = None
    if run_perm:
        rng_p = np.random.default_rng(20261221)
        by_date_idx = {d: np.flatnonzero(dates == d) for d in dates_elig}
        ge = 0
        for _ in range(999):
            perm_rows = [dict(r) for r in rows]
            for d, inds in by_date_idx.items():
                shift = int(rng_p.integers(0, len(inds)))
                shifted = np.roll(da[inds], shift)
                for ii, val in zip(inds, shifted):
                    perm_rows[ii]["da"] = float(val)
            _, _, _ = None, None, None
            ps1, _, _ = lodo_eval(perm_rows, ["b2", "db_prev", "da"])
            s_perm = float(np.mean([pd0[d]["mse"] - ps1[d]["mse"] for d in dates_elig]))
            if s_perm >= saving:
                ge += 1
        p_shift = (1 + ge) / 1000.0

    # Reverse-time future-A placebo on matched subset
    fut_rows = [r for r in rows if r["da_fut"] is not None]
    placebo = None
    if len({r["date"] for r in fut_rows}) >= 2:
        f0, _, _ = lodo_eval(fut_rows, ["b2", "db_prev"])
        f_past, _, sl_past = lodo_eval(fut_rows, ["b2", "db_prev", "da"])
        f_fut, _, sl_fut = lodo_eval(fut_rows, ["b2", "db_prev", "da_fut"])
        fds = sorted(f0)
        placebo = {
            "n_dates": len(fds),
            "n_rows": len(fut_rows),
            "mse0": float(np.mean([f0[d]["mse"] for d in fds])),
            "saving_past": float(np.mean([f0[d]["mse"] - f_past[d]["mse"] for d in fds])),
            "saving_future": float(np.mean([f0[d]["mse"] - f_fut[d]["mse"] for d in fds])),
            "median_slope_past": float(np.median(sl_past)),
            "median_slope_future": float(np.median(sl_fut)),
        }

    # Strict causal subsets (dcausal <= 4.0s and <= 3.0s)
    causal_sub = {}
    for cut in (4.0, 3.0):
        crows = [r for r in rows if r["dcausal_s"] <= cut]
        if len({r["date"] for r in crows}) >= 2:
            c0, _, _ = lodo_eval(crows, ["b2", "db_prev"])
            c1, _, sl_c = lodo_eval(crows, ["b2", "db_prev", "da"])
            cds = sorted(c0)
            causal_sub[str(cut)] = {
                "n_dates": len(cds),
                "n_rows": len(crows),
                "saving": float(np.mean([c0[d]["mse"] - c1[d]["mse"] for d in cds])),
                "median_slope": float(np.median(sl_c)),
            }

    return {
        "n_dates": len(dates_elig),
        "n_dates_ge10": sum(pd0[d]["n"] >= 10 for d in dates_elig),
        "n_rows": len(rows),
        "mse_pers": mse_pers,
        "mse0": mse0,
        "mse1": mse1,
        "saving": saving,
        "rel_saving": saving / max(mse0, 1e-12),
        "mae0": mae0,
        "mae1": mae1,
        "mae_saving": mae0 - mae1,
        "mse_m0_pos": mse_m0_pos,
        "mse_m0_neg": mse_m0_neg,
        "mse_pers_pos": mse_pers_pos,
        "mse_pers_neg": mse_pers_neg,
        "wins": wins,
        "slopes": slopes,
        "median_slope": float(np.median(slopes)),
        "pos_folds": sum(s > 0 for s in slopes),
        "ci_saving_95": ci_s,
        "ci_rel_95": ci_rel,
        "p_shift": p_shift,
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
                "slope": pd1[d]["beta_last"],
            }
            for d in dates_elig
        },
        "preds0": p0.tolist(),
        "preds1": p1.tolist(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="External S09 directory outside the checkout")
    parser.add_argument("--download", action="store_true", help="Stream missing excerpts via HTTP range")
    parser.add_argument("--local", action="store_true", help="Read full local HDF5 files instead of HTTP")
    parser.add_argument("--dev-only", action="store_true", help="Run only on the 2023-12-15 development excerpt")
    parser.add_argument("--decoy", action="store_true", help="Also run shifted-buoy decoy tracker control")
    parser.add_argument("--manifest", type=Path, default=Path(__file__).with_name("pace-coupling.sha256"))
    parser.add_argument("--write-manifest", action="store_true", help="Write SHA-256 manifest for present .npy slices")
    parser.add_argument("--json-out", type=Path, help="Optional path outside checkout for JSON summary")
    parser.add_argument("--details", action="store_true", help="Print every scored window")
    opts = parser.parse_args()

    specs = DEV_EXCERPTS if opts.dev_only else RESERVED_EXCERPTS
    if opts.download:
        for spec in specs:
            res = download_excerpt(opts.folder, spec, local=opts.local)
            print("download", spec[0], res, flush=True)

    if opts.write_manifest:
        lines = []
        for spec in DEV_EXCERPTS + RESERVED_EXCERPTS:
            date_s, _, start_sec, dur_sec = spec
            for b in BUOYS:
                stem = slice_stem(date_s, start_sec, dur_sec, b)
                for suf in ("pos.npy", "top.npy"):
                    p = opts.folder / f"{stem}_{suf}"
                    if p.exists():
                        lines.append(f"{sha256_file(p)}  {p.name}")
        opts.manifest.write_text("\n".join(sorted(lines)) + "\n", encoding="utf-8")
        print(f"Wrote {len(lines)} checksums to {opts.manifest}")

    hashes = load_manifest(opts.manifest) if opts.manifest.exists() else None
    all_rows = []
    date_reports = []
    decoy_reports = []
    for spec in specs:
        rep = analyze_excerpt(opts.folder, spec, hashes=hashes, decoy=False)
        date_reports.append({k: v for k, v in rep.items() if k != "rows"})
        all_rows.extend(rep["rows"])
        c = rep["counts"]
        print(f"date {rep['date']} status={rep['status']} ref={rep.get('ref','-')} "
              f"sw_peaks={c.get('peaks_sw',0)} vtracks20={c.get('verified_tracks_20',0)} "
              f"scored={c.get('scored',0)} no_out={c.get('abstained_no_outcome',0)} "
              f"shared={c.get('abstained_shared',0)}", flush=True)
        if opts.decoy and rep["status"] == "ok":
            drep = analyze_excerpt(opts.folder, spec, hashes=hashes, decoy=True)
            dc = drep["counts"]
            decoy_reports.append({"date": drep["date"], "counts": dc})
            print(f"  decoy {drep['date']}: vtracks20={dc.get('verified_tracks_20',0)} scored={dc.get('scored',0)}", flush=True)

    summary = {"dates": date_reports, "decoy": decoy_reports}
    if opts.dev_only:
        y = np.array([r["y"] for r in all_rows], dtype=np.float64)
        da = np.array([r["da"] for r in all_rows], dtype=np.float64)
        summary["dev"] = {
            "n_rows": len(all_rows),
            "mse_pers": float(np.mean(y ** 2)) if len(y) else None,
            "mse_pers_pos": float(np.mean((y - 0.10 * da) ** 2)) if len(y) else None,
            "mse_pers_neg": float(np.mean((y + 0.10 * da) ** 2)) if len(y) else None,
        }
        print("DEV SUMMARY:", json.dumps(summary["dev"], indent=2))
    else:
        ev = evaluate_suite(all_rows, run_perm=True)
        summary["evaluation"] = {k: v for k, v in ev.items() if k not in ("preds0", "preds1")}
        print("\n=== HELD-OUT EVALUATION SUMMARY ===")
        print(json.dumps(summary["evaluation"], indent=2))
        if opts.details and all_rows:
            print("\n=== SCORED WINDOWS ===")
            for r, p0, p1 in zip(all_rows, ev["preds0"], ev["preds1"]):
                print(f"{r['date']} t0={r['t0']:3d} A={r['tid_a']:3d} B={r['tid_b']:3d} "
                      f"y={r['y']:+.4f} dA={r['da']:+.4f} p0={p0:+.4f} p1={p1:+.4f} "
                      f"sep={r['sep_ms']:5.1f}ms dc={r['dcausal_s']:.2f}s")

    if opts.json_out:
        opts.json_out.write_text(json.dumps({"summary": summary, "rows": all_rows}, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
