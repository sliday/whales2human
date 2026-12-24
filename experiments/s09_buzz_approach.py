"""Primary frozen analysis for S09 3D spatial approach toward neighbor feeding buzzes.

See experiments/s09-buzz-approach-plan.md. Streams Tetra-Top on Rec-A..D in 60 s chunks
over a single persistent HTTP/1.1 keep-alive connection, keeping peak disk usage tiny.
No raw audio or HDF5 files are saved to disk.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import http.client
import io
import json
import math
import time
from collections import defaultdict
from pathlib import Path

import h5py
import numpy as np
from scipy import ndimage, signal
from scipy.optimize import least_squares, minimize
from scipy.stats import theilslopes

HOST = "libdrive.ethz.ch"
BASE_PATH = "/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
FS = 100_000
CHUNK_S = 60
PAD_S = 1
BUOYS = ("A", "B", "C", "D")

DEV_SPEC = ("2024-01-01", "2024-01-01--17-01-42--00-25-39.hdf5", 0, 1539, None)
HELD_OUT_SPECS = [
    ("2023-12-07", "2023-12-07--08-22-00--01-15-10.hdf5", 0, 4500, None),
    ("2023-12-11", "2023-12-11--09-49-30--01-02-50.hdf5", 0, 2400, None),
    ("2023-12-14", "2023-12-14--10-49-51--00-47-34.hdf5", 0, 1800, None),
    ("2023-12-24", "2023-12-24--23-05-40--01-02-52.hdf5", 0, 3770, None),
    ("2023-12-29", "2023-12-29--17-12-53--01-55-12.hdf5", 0, 3600, None),
    ("2024-01-02", "2024-01-02--18-17-17--01-06-01.hdf5", 0, 3960, 1470.674),
    ("2024-01-04", "2024-01-04--20-55-35--00-56-36.hdf5", 0, 3396, 1467.9),
    ("2024-01-05", "2024-01-05--11-30-00--01-15-50.hdf5", 0, 1800, None),
    ("2024-01-08", "2024-01-08--16-57-00--00-51-16.hdf5", 0, 2700, None),
    ("2024-01-11", "2024-01-11--08-00-48--04-35-27.hdf5", 0, 5400, None),
]

SOS_BP = signal.butter(4, (3000, 22000), btype="bandpass", fs=FS, output="sos")
WIN_HANN = np.hanning(512).astype(np.float64)


class KeepAliveRange(io.RawIOBase):
    """Single persistent HTTP/1.1 keep-alive range reader for h5py."""

    def __init__(self, conn: http.client.HTTPSConnection, path: str, block: int = 131072):
        self.conn = conn
        self.path = path
        self.block = block
        self.pos = 0
        self.cache: dict[int, bytes] = {}
        self.audio: list[tuple[int, bytes]] = []
        self.bytes_fetched = 0
        data, total = self._fetch(0, block)
        self.size = total
        self.cache[0] = data

    def _fetch(self, start: int, length: int) -> tuple[bytes, int]:
        end = start + length - 1
        for attempt in range(7):
            try:
                self.conn.request(
                    "GET",
                    self.path,
                    headers={"Range": f"bytes={start}-{end}", "Connection": "keep-alive"},
                )
                r = self.conn.getresponse()
                body = r.read()
                if r.status != 206 or len(body) != length:
                    raise OSError(f"HTTP {r.status} got {len(body)}/{length}")
                total = int(r.getheader("Content-Range", "").split("/")[-1])
                self.bytes_fetched += len(body)
                return body, total
            except Exception as exc:
                print(f"  [http retry {attempt}] {exc}", flush=True)
                time.sleep(min(15.0, 1.5 * (attempt + 1)))
                try:
                    self.conn.close()
                except Exception:
                    pass
                self.conn = http.client.HTTPSConnection(HOST, timeout=90)
        raise RuntimeError(f"Failed range {start}-{end} on {self.path}")

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = 0) -> int:
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, buf) -> int:
        start = self.pos
        stop = min(start + len(buf), self.size)
        if start >= stop:
            return 0
        for off, data in self.audio:
            if off <= start and stop <= off + len(data):
                buf[: stop - start] = data[start - off : stop - off]
                self.pos = stop
                return stop - start
        while self.pos < stop:
            base = (self.pos // self.block) * self.block
            if base not in self.cache:
                if len(self.cache) > 128:
                    self.cache.pop(next(iter(self.cache)))
                self.cache[base], _ = self._fetch(base, min(self.block, self.size - base))
            piece = self.cache[base][self.pos - base : stop - base]
            i = self.pos - start
            buf[i : i + len(piece)] = piece
            self.pos += len(piece)
        return stop - start

    def read_span(self, ch, s0: int, s1: int) -> np.ndarray:
        infos = [ch.id.get_chunk_info_by_coord((j * FS,)) for j in range(s0, s1)]
        b_chunks = sorted((inf.byte_offset, inf.byte_offset + inf.size) for inf in infos)
        spans: list[list[int]] = []
        for l, r in b_chunks:
            if spans and l - spans[-1][1] <= 262144 and r - spans[-1][0] <= 24_000_000:
                spans[-1][1] = r
            else:
                spans.append([l, r])
        self.audio = [(l, self._fetch(l, r - l)[0]) for l, r in spans]
        arr = np.asarray(ch[s0 * FS : s1 * FS], dtype="<f4")
        self.audio.clear()
        return arr


def detect_clicks(x_raw: np.ndarray, t0_s: int, keep_lo: int, keep_hi: int) -> list[list[float]]:
    """Bandpass 3-22 kHz peak detector with raw 512-pt Hann spectral ratios."""
    y = signal.sosfiltfilt(SOS_BP, x_raw.astype(np.float64))
    env = np.sqrt(np.maximum(ndimage.uniform_filter1d(y * y, 15), 0.0))
    n_blk = len(env) // FS
    meds = np.array([np.median(env[i * FS : (i + 1) * FS]) for i in range(n_blk)])
    med_all = max(float(np.median(meds)), 1e-12)
    local_noise = np.maximum(meds, 0.5 * med_all)
    peaks, _ = signal.find_peaks(env, height=4.0 * 0.5 * med_all, distance=800)
    rows: list[list[float]] = []
    for k in peaks:
        if k < keep_lo or k >= keep_hi:
            continue
        blk = min(int(k) // FS, n_blk - 1)
        noise = max(float(local_noise[blk]), 1e-12)
        snr = float(env[k] / noise)
        if snr < 4.0 or k < 256 or k + 256 >= len(y):
            continue
        kp = int(k - 25 + np.argmax(np.abs(y[k - 25 : k + 26])))
        if kp < 200 or kp + 352 >= len(x_raw):
            continue
        seg = x_raw[kp - 160 : kp + 352].astype(np.float64)
        spec = np.abs(np.fft.rfft(seg * WIN_HANN)) ** 2 + 1e-30
        p_low = float(np.mean(spec[5:20]))
        p_mid1 = float(np.mean(spec[20:50]))
        p_mid2 = float(np.mean(spec[50:100]))
        p_hi = float(np.mean(spec[100:200]))
        db_m1_m2 = 10.0 * math.log10(p_mid1 / p_mid2)
        db_m_hi = 10.0 * math.log10(max(p_mid1, p_mid2) / p_hi)
        db_lo_m1 = 10.0 * math.log10(p_low / p_mid1)
        if db_m1_m2 > 2.0 and db_m_hi > 10.0 and db_lo_m1 < 3.0:
            rows.append([t0_s + kp / FS, snr, db_m1_m2, db_m_hi, db_lo_m1])
    return rows


def stream_date(
    cache_dir: Path,
    date: str,
    fn: str,
    s_start: int,
    s_end: int,
    c_override: float | None,
    conn: http.client.HTTPSConnection | None = None,
) -> tuple[Path, http.client.HTTPSConnection | None]:
    """Stream Tetra-Top on Rec-A..D into compact click+nav cache (<5 MB/date)."""
    out_dir = cache_dir / f"{date}__{fn[:-5]}"
    done_flag = out_dir / "done.json"
    if done_flag.exists():
        return out_dir, conn
    out_dir.mkdir(parents=True, exist_ok=True)
    own_conn = conn is None
    if conn is None:
        conn = http.client.HTTPSConnection(HOST, timeout=90)
    ka = KeepAliveRange(conn, BASE_PATH + fn)
    t0_wall = time.time()
    all_rows: dict[str, list[list[float]]] = {b: [] for b in BUOYS}
    chunk_hashes: list[str] = []
    with h5py.File(ka, "r") as f:
        L = min(int(f[f"recorders/Rec-{b}/channels/Tetra-Top"].shape[0]) // FS for b in BUOYS)
        s_end_use = min(s_end, L)
        tracks = {}
        for b in BUOYS:
            tr = f[f"recorders/Rec-{b}/track"]
            tracks[b] = {k: np.asarray(tr[k][:], dtype=np.float64) for k in ("x", "y", "z", "depth")}
        svps = list(f["depth_profiles"].keys()) if "depth_profiles" in f else []
        if svps:
            c_vals = np.asarray(f[f"depth_profiles/{svps[0]}/sound_velocity"][:], dtype=np.float64)
            c_med = float(np.nanmedian(c_vals))
            svp_src = svps[0]
        else:
            c_vals = np.array([], dtype=np.float64)
            c_med = float(c_override) if c_override is not None else 1470.0
            svp_src = "nearest_override"
        np.savez_compressed(
            out_dir / "nav.npz",
            **{f"{b}_{k}": tracks[b][k] for b in BUOYS for k in ("x", "y", "z", "depth")},
            c=c_vals,
            c_med=np.array([c_med]),
        )
        chs = {b: f[f"recorders/Rec-{b}/channels/Tetra-Top"] for b in BUOYS}
        for c0 in range(s_start, s_end_use, CHUNK_S):
            c1 = min(c0 + CHUNK_S, s_end_use)
            r0 = max(0, c0 - PAD_S)
            r1 = min(L, c1 + PAD_S)
            keep_lo = (c0 - r0) * FS
            keep_hi = (c1 - r0) * FS
            tc = time.time()
            cnts = {}
            for b in BUOYS:
                arr = ka.read_span(chs[b], r0, r1)
                h = hashlib.sha256(arr.tobytes()).hexdigest()
                chunk_hashes.append(f"{h}  {b}_{r0}_{r1}")
                rows = detect_clicks(arr, r0, keep_lo, keep_hi)
                all_rows[b].extend(rows)
                cnts[b] = len(rows)
            if (c0 - s_start) % 300 == 0 or c1 == s_end_use:
                print(
                    f"  [{date} {c0:4d}..{c1:4d}/{s_end_use}s] dt={time.time()-tc:.1f}s fetched={ka.bytes_fetched/1e6:.0f}MB sw={cnts}",
                    flush=True,
                )
    conn = ka.conn
    for b in BUOYS:
        np.save(out_dir / f"sw_{b}.npy", np.array(all_rows[b], dtype=np.float64).reshape(-1, 5))
    (out_dir / "chunks.sha256").write_text("\n".join(chunk_hashes) + "\n")
    meta = {
        "date": date,
        "file": fn,
        "s_start": s_start,
        "s_end": s_end_use,
        "L": L,
        "c_med": c_med,
        "svp_src": svp_src,
        "bytes_fetched": ka.bytes_fetched,
        "wall_s": round(time.time() - t0_wall, 1),
        "totals": {b: len(all_rows[b]) for b in BUOYS},
    }
    done_flag.write_text(json.dumps(meta, indent=2))
    if own_conn and conn is not None:
        conn.close()
        return out_dir, None
    return out_dir, conn


def load_recording(rec_dir: Path):
    nav = np.load(rec_dir / "nav.npz")
    c = float(nav["c_med"][0])
    t_len = min(len(nav[f"{b}_x"]) for b in BUOYS)
    org = np.mean([[nav[f"{b}_x"][0], nav[f"{b}_y"][0], 0.0] for b in BUOYS], axis=0)
    pos = {
        b: np.column_stack(
            [nav[f"{b}_x"][:t_len] - org[0], nav[f"{b}_y"][:t_len] - org[1], -nav[f"{b}_z"][:t_len]]
        )
        for b in BUOYS
    }
    sw = {b: np.load(rec_dir / f"sw_{b}.npy") for b in BUOYS}
    meta = json.loads((rec_dir / "done.json").read_text())
    return pos, t_len, c, sw, meta


def buoy_at(pos: dict[str, np.ndarray], t_len: int, b: str, t: float) -> np.ndarray:
    idx = float(np.clip(t, 0.0, t_len - 1.0))
    i0 = int(math.floor(idx))
    i1 = min(i0 + 1, t_len - 1)
    w = idx - i0
    return pos[b][i0] * (1.0 - w) + pos[b][i1] * w


def collapse_doublets(ts: np.ndarray, min_gap: float) -> np.ndarray:
    if len(ts) == 0:
        return ts
    ts = np.sort(ts)
    keep = [float(ts[0])]
    for x in ts[1:]:
        if x - keep[-1] >= min_gap:
            keep.append(float(x))
    return np.array(keep, dtype=np.float64)


def solve_tdoa(R: np.ndarray, dt: np.ndarray, c: float):
    """Dual-solver 3D TDOA: TRF vs L-BFGS-B from independent initializations + GDOP."""
    obs = dt[1:] * c

    def res(p):
        dd = np.linalg.norm(R - p, axis=1)
        return (dd[1:] - dd[0]) - obs

    def obj(p):
        r = res(p)
        return float(r @ r)

    cen = R.mean(axis=0)
    lb = np.array([cen[0] - 4000.0, cen[1] - 4000.0, 2.0])
    ub = np.array([cen[0] + 4000.0, cen[1] + 4000.0, 500.0])
    bounds_l = list(zip(lb, ub))
    inits1 = [
        cen + np.array([0.0, 0.0, 150.0]),
        cen + np.array([550.0, 550.0, 150.0]),
        cen + np.array([-550.0, 550.0, 150.0]),
        cen + np.array([550.0, -550.0, 150.0]),
        cen + np.array([-550.0, -550.0, 150.0]),
    ]
    inits2 = [
        cen + np.array([120.0, -120.0, 80.0]),
        cen + np.array([-450.0, -450.0, 220.0]),
        cen + np.array([450.0, -450.0, 220.0]),
        cen + np.array([450.0, 450.0, 220.0]),
        cen + np.array([-450.0, 450.0, 220.0]),
    ]
    s1 = min(
        (least_squares(res, x0, method="trf", bounds=(lb, ub), ftol=1e-11, xtol=1e-11, gtol=1e-11) for x0 in inits1),
        key=lambda s: s.cost,
    )
    s2 = min(
        (minimize(obj, x0, method="L-BFGS-B", bounds=bounds_l, options={"ftol": 1e-14, "gtol": 1e-11}) for x0 in inits2),
        key=lambda s: s.fun,
    )
    p1, p2 = s1.x, s2.x
    agree = float(np.linalg.norm(p1 - p2))
    resid_ms = float(max(np.max(np.abs(res(p1))), np.max(np.abs(res(p2)))) / c * 1000.0)
    dd = np.linalg.norm(R - p1, axis=1, keepdims=True)
    u = (p1 - R) / np.maximum(dd, 1e-6)
    J = u[1:] - u[0]
    try:
        cov = np.linalg.inv(J.T @ J)
        sig_xy = float(math.sqrt(max(0.0, cov[0, 0] + cov[1, 1])) * c * 1e-3)
        sig_z = float(math.sqrt(max(0.0, cov[2, 2])) * c * 1e-3)
    except np.linalg.LinAlgError:
        sig_xy = sig_z = float("inf")
    range_xy = float(np.linalg.norm(p1[:2] - cen[:2]))
    return p1, agree, resid_ms, sig_xy, sig_z, range_xy


def passes_stability(p, agree, resid_ms, sig_xy, sig_z, range_xy, strict_geom=False) -> bool:
    sxy_lim = 25.0 if strict_geom else 50.0
    sz_lim = 30.0 if strict_geom else 60.0
    return (
        agree <= 5.0
        and resid_ms <= 0.5
        and 10.0 <= float(p[2]) <= 450.0
        and sig_xy <= sxy_lim
        and sig_z <= sz_lim
        and range_xy <= 2500.0
    )


def build_tracks(pos, t_len, c, sw, s_start, s_end, shift_d=0.0):
    """Build stitched 4-buoy regular-click tracks with dual-solver stability verification."""
    t_trk = {b: collapse_doublets(sw[b][sw[b][:, 1] >= 6.0, 0], 0.025) for b in BUOYS}
    span = float(s_end - s_start)
    if shift_d != 0.0:
        t_trk["D"] = np.sort(s_start + np.mod(t_trk["D"] - s_start + shift_d, span))

    win, step, bin_s, min_pts, rms_max = 20, 10, 0.020, 6, 1.6
    wtracks = []
    for w0 in range(s_start, s_end - win + 1, step):
        w1 = w0 + win
        rad = {
            b: float(np.max(np.linalg.norm(pos[b][w0:w1] - pos["A"][w0:w1], axis=1))) / 1465.0 + 0.005
            for b in ("B", "C", "D")
        }
        bins: dict[tuple[int, int, int], list[tuple[float, float, float, float]]] = defaultdict(list)
        ta_sub = t_trk["A"][(t_trk["A"] >= w0) & (t_trk["A"] < w1)]
        for ta in ta_sub:
            tb = t_trk["B"][(t_trk["B"] >= ta - rad["B"]) & (t_trk["B"] <= ta + rad["B"])]
            tc = t_trk["C"][(t_trk["C"] >= ta - rad["C"]) & (t_trk["C"] <= ta + rad["C"])]
            td = t_trk["D"][(t_trk["D"] >= ta - rad["D"]) & (t_trk["D"] <= ta + rad["D"])]
            if len(tb) * len(tc) * len(td) > 2000:
                continue
            for xb in tb:
                ib = int(math.floor((xb - ta) / bin_s))
                for xc in tc:
                    ic = int(math.floor((xc - ta) / bin_s))
                    for xd in td:
                        bins[(ib, ic, int(math.floor((xd - ta) / bin_s)))].append(
                            (float(ta), float(xb), float(xc), float(xd))
                        )
        used_a: set[float] = set()
        for (ib, ic, id_), pts in sorted(bins.items(), key=lambda kv: len(kv[1]), reverse=True):
            if len(pts) < 4:
                break
            pool = []
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    for dk in (-1, 0, 1):
                        pool.extend(bins.get((ib + di, ic + dj, id_ + dk), []))
            if len(pool) < min_pts:
                continue
            arr = np.array(pool, dtype=np.float64)
            ts = arr[:, 0]
            D = arr[:, 1:] - arr[:, 0:1]
            t0 = float(ts.mean())
            rng = np.random.default_rng(0)
            seeds = [(np.median(D, axis=0), np.zeros(3))]
            n = len(arr)
            for _ in range(50):
                i, j = rng.integers(0, n, size=2)
                if abs(ts[j] - ts[i]) < 2.0:
                    continue
                sl = (D[j] - D[i]) / (ts[j] - ts[i])
                if np.max(np.abs(sl)) > 0.004:
                    continue
                seeds.append((D[i] - sl * (ts[i] - t0), sl))
            best = max(
                (np.max(np.abs(D - (it + sl * (ts - t0)[:, None])), axis=1) <= 0.0030 for it, sl in seeds),
                key=lambda m: int(m.sum()),
            )
            if int(best.sum()) < min_pts:
                continue
            Am = np.column_stack([np.ones(int(best.sum())), ts[best] - t0])
            cf, *_ = np.linalg.lstsq(Am, D[best], rcond=None)
            if np.max(np.abs(cf[1])) > 0.004:
                continue
            err = np.max(np.abs(D - (cf[0] + cf[1] * (ts - t0)[:, None])), axis=1)
            inl = err <= 0.0030
            kept = []
            seen_t: set[float] = set()
            for idx in np.argsort(err):
                if not inl[idx]:
                    break
                tv = float(arr[idx, 0])
                if tv in seen_t or tv in used_a:
                    continue
                seen_t.add(tv)
                kept.append(arr[idx])
            if len(kept) < min_pts:
                continue
            karr = np.array(kept, dtype=np.float64)
            karr = karr[np.argsort(karr[:, 0])]
            kt = karr[:, 0]
            if kt[-1] - kt[0] < 4.0:
                continue
            kD = karr[:, 1:] - karr[:, 0:1]
            Am = np.column_stack([np.ones(len(kt)), kt - kt.mean()])
            cf, *_ = np.linalg.lstsq(Am, kD, rcond=None)
            rms = float(np.sqrt(np.mean((kD - Am @ cf) ** 2)) * 1000.0)
            if rms > rms_max:
                continue
            tm = float(kt.mean())
            dm = cf[0]
            R = np.array([buoy_at(pos, t_len, b, tm + (0.0 if i == 0 else dm[i - 1])) for i, b in enumerate(BUOYS)])
            p1, ag, rm, sxy, sz, rxy = solve_tdoa(R, np.array([0.0, *dm]), c)
            if rm > 0.5 or ag > 5.0:
                continue
            for tv in kt:
                used_a.add(float(tv))
            wtracks.append(
                {
                    "t_mid": tm,
                    "t0": float(kt[0]),
                    "t1": float(kt[-1]),
                    "d": dm,
                    "sl": cf[1],
                    "p": p1,
                    "ag": ag,
                    "rm": rm,
                    "sxy": sxy,
                    "sz": sz,
                    "rxy": rxy,
                    "pts": karr,
                }
            )

    wtracks.sort(key=lambda x: x["t0"])
    groups = []
    for nd in wtracks:
        best_g, best_e = None, 0.030
        for gi, g in enumerate(groups):
            ref = g["last"]
            if nd["t0"] - g["t1"] > 90.0:
                continue
            dt = max(0.0, nd["t_mid"] - ref["t_mid"])
            if dt == 0.0:
                continue
            d_ext = ref["d"] + 0.5 * (ref["sl"] + nd["sl"]) * dt
            e_ext = float(np.max(np.abs(nd["d"] - d_ext)))
            e_raw = float(np.max(np.abs(nd["d"] - ref["d"])))
            if e_raw <= 0.008 + 0.0012 * dt and e_ext < best_e:
                best_e = e_ext
                best_g = gi
        if best_g is None:
            groups.append({"t0": nd["t0"], "t1": nd["t1"], "nodes": [nd], "last": nd})
        else:
            g = groups[best_g]
            g["t1"] = max(g["t1"], nd["t1"])
            g["nodes"].append(nd)
            if nd["t_mid"] > g["last"]["t_mid"]:
                g["last"] = nd

    # Deduplicate node delay curve per track
    for gi, g in enumerate(groups):
        g["id"] = gi
        g["nodes"].sort(key=lambda x: x["t_mid"])
        g["nt"] = np.array([nd["t_mid"] for nd in g["nodes"]], dtype=np.float64)
        g["nd"] = np.array([nd["d"] for nd in g["nodes"]], dtype=np.float64)
    return groups


def delay_at(g, t: float) -> np.ndarray:
    return np.array([np.interp(t, g["nt"], g["nd"][:, k]) for k in range(3)], dtype=np.float64)


def match_4buoy_regular(t_kin: dict[str, np.ndarray], g, t0: float, t1: float, tol: float = 0.005) -> np.ndarray:
    """Match all 4 buoys to track g's piecewise-linear delay curve inside [t0, t1] (by A time)."""
    ta_arr = t_kin["A"]
    i0, i1 = np.searchsorted(ta_arr, [t0, t1])
    rows = []
    for ta in ta_arr[i0:i1]:
        dp = delay_at(g, float(ta))
        row = [float(ta)]
        ok = True
        for k, b in enumerate(("B", "C", "D")):
            arr = t_kin[b]
            tgt = float(ta) + float(dp[k])
            idx = int(np.searchsorted(arr, tgt))
            best = None
            for j in (idx - 1, idx):
                if 0 <= j < len(arr) and abs(arr[j] - tgt) <= tol:
                    if best is None or abs(arr[j] - tgt) < abs(best - tgt):
                        best = float(arr[j])
            if best is None:
                ok = False
                break
            row.append(best)
        if ok:
            rows.append(row)
    return np.array(rows, dtype=np.float64).reshape(-1, 4)


def match_symmetric(
    t_buzz: dict[str, np.ndarray], g, t0: float, t1: float, off: np.ndarray, min_buoys: int = 3, tol: float = 0.005
) -> np.ndarray:
    """Symmetric >= min_buoys-of-4 matcher anchored in Rec-A equivalent time."""
    # Collect candidate A-equivalent times from all 4 buoys
    cands = []
    for bi, b in enumerate(BUOYS):
        arr = t_buzz[b]
        # Rough bound +/- 1.5 s
        lo_idx, hi_idx = np.searchsorted(arr, [t0 - 1.5, t1 + 1.5])
        for tb in arr[lo_idx:hi_idx]:
            dp = delay_at(g, float(tb)) + off
            ta_est = float(tb) if bi == 0 else float(tb) - float(dp[bi - 1])
            if t0 <= ta_est <= t1:
                cands.append(ta_est)
    if not cands:
        return np.empty(0, dtype=np.float64)
    cands.sort()
    # Cluster candidate A-equivalent times within 2 * tol to avoid double counting one click
    hits = []
    i = 0
    n = len(cands)
    while i < n:
        j = i + 1
        while j < n and cands[j] - cands[i] <= 0.010:
            j += 1
        ta_med = 0.5 * (cands[i] + cands[j - 1])
        dp = delay_at(g, ta_med) + off
        cnt = 0
        for bi, b in enumerate(BUOYS):
            arr = t_buzz[b]
            tgt = ta_med if bi == 0 else ta_med + float(dp[bi - 1])
            idx = int(np.searchsorted(arr, tgt))
            if (idx < len(arr) and abs(arr[idx] - tgt) <= tol) or (idx > 0 and abs(arr[idx - 1] - tgt) <= tol):
                cnt += 1
        if cnt >= min_buoys:
            hits.append(ta_med)
        i = j
    return np.array(hits, dtype=np.float64)


def buzz_runs(hits: np.ndarray, ici_thr: float = 0.20, min_gaps: int = 5) -> list[tuple[float, float, int, float, float]]:
    if len(hits) < min_gaps + 1:
        return []
    gs = np.diff(hits)
    out = []
    i = 0
    while i < len(gs):
        if gs[i] < ici_thr:
            j = i
            while j < len(gs) and gs[j] < ici_thr:
                j += 1
            if j - i >= min_gaps:
                seg = gs[i:j]
                out.append((float(hits[i]), float(hits[j]), int(j - i), float(np.median(seg)), float(np.min(seg))))
            i = j
        else:
            i += 1
    return out


OFF_SHIFTS = [
    np.array([sx, sy, sz], dtype=np.float64)
    for sx in (-0.04, 0.04)
    for sy in (-0.04, 0.04)
    for sz in (-0.04, 0.04)
]


def detect_track_buzzes(t_buzz: dict[str, np.ndarray], g, s_start: int, s_end: int):
    t_min = max(float(s_start), g["t0"] - 20.0)
    t_max = min(float(s_end), g["t1"] + 20.0)
    hits3 = match_symmetric(t_buzz, g, t_min, t_max, np.zeros(3), min_buoys=3)
    hits4 = match_symmetric(t_buzz, g, t_min, t_max, np.zeros(3), min_buoys=4)
    runs3 = buzz_runs(hits3, ici_thr=0.20, min_gaps=5)
    runs4 = buzz_runs(hits4, ici_thr=0.20, min_gaps=5)
    events = []
    last_ev = -1e9
    for t_b0, t_b1, n_gaps, med_ici, min_ici in runs3:
        if t_b0 - last_ev < 60.0:
            continue
        # Pre-onset quietness: <5 ICIs < 0.20 s in [t_b0 - 15, t_b0 - 1]
        pre_h = hits3[(hits3 >= t_b0 - 15.0) & (hits3 <= t_b0 - 1.0)]
        pre_fast = int(np.sum(np.diff(pre_h) < 0.20)) if len(pre_h) > 1 else 0
        if pre_fast >= 5:
            continue
        is_4of4 = any(not (r1 < t_b0 - 1.0 or r0 > t_b1 + 1.0) for r0, r1, _, _, _ in runs4)
        # 8-direction off-track crowd veto matched to detection tier (4/4 vs 4/4, 3/4 vs 3/4)
        check_buoys = 4 if is_4of4 else 3
        veto = False
        for off in OFF_SHIFTS:
            oh = match_symmetric(t_buzz, g, t_b0 - 2.0, t_b1 + 2.0, off, min_buoys=check_buoys)
            if buzz_runs(oh, ici_thr=0.20, min_gaps=4):
                veto = True
                break
        if veto:
            continue
        events.append(
            {
                "track_id": g["id"],
                "t_buzz": t_b0,
                "t_buzz_end": t_b1,
                "n_gaps": n_gaps,
                "med_ici": med_ici,
                "min_ici": min_ici,
                "is_4of4": is_4of4,
            }
        )
        last_ev = t_b0
    return events


def smooth_anchor(pos, t_len, c, pts: np.ndarray, t_query: float, min_n: int = 5, min_span: float = 0.0, strict_geom: bool = False):
    """Theil-Sen linear TDOA fit evaluated at t_query, solved with both TRF and L-BFGS-B."""
    if len(pts) < min_n:
        return None
    ts = pts[:, 0]
    if float(ts.max() - ts.min()) < min_span:
        return None
    ds = pts[:, 1:] - pts[:, 0:1]
    dq = np.empty(3, dtype=np.float64)
    for k in range(3):
        sl, inter, _, _ = theilslopes(ds[:, k], ts)
        dq[k] = sl * t_query + inter
    R = np.array([buoy_at(pos, t_len, b, t_query + (0.0 if i == 0 else float(dq[i - 1]))) for i, b in enumerate(BUOYS)])
    p1, ag, rm, sxy, sz, rxy = solve_tdoa(R, np.array([0.0, *dq]), c)
    if not passes_stability(p1, ag, rm, sxy, sz, rxy, strict_geom=strict_geom):
        return None
    return {
        "p": p1,
        "d": dq,
        "ag": ag,
        "rm": rm,
        "sxy": sxy,
        "sz": sz,
        "rxy": rxy,
        "n": len(pts),
        "span": float(ts.max() - ts.min()),
        "t_min": float(ts.min()),
        "t_max": float(ts.max()),
        "t_med": float(np.median(ts)),
    }


def evaluate_pair_window(pos, t_len, c, t_kin, g_a, g_b, t_buzz_a: float, strict_geom: bool = False):
    """Compute causal 3D buzz-approach kinematics for (A, B) at buzz onset t_buzz_a."""
    pts_a = match_4buoy_regular(t_kin, g_a, t_buzz_a - 30.0, t_buzz_a + 10.0)
    anc_a = smooth_anchor(pos, t_len, c, pts_a, t_buzz_a, min_n=4, min_span=0.0, strict_geom=strict_geom)
    if anc_a is None:
        return None, "a_unstable"
    p_a = anc_a["p"]
    t_emit_a = t_buzz_a - float(np.linalg.norm(p_a - buoy_at(pos, t_len, "A", t_buzz_a))) / c

    # Fixed-point causal sound arrival time at B
    t_arr_b = t_emit_a + 0.5
    p_b0 = None
    for _ in range(3):
        pts_pre = match_4buoy_regular(t_kin, g_b, t_arr_b - 40.0, t_arr_b)
        anc_b0 = smooth_anchor(pos, t_len, c, pts_pre, t_arr_b, min_n=5, min_span=15.0, strict_geom=strict_geom)
        if anc_b0 is None:
            return None, "b_pre_unstable"
        p_b0 = anc_b0["p"]
        t_arr_b = t_emit_a + float(np.linalg.norm(p_b0 - p_a)) / c

    pts_pre = match_4buoy_regular(t_kin, g_b, t_arr_b - 40.0, t_arr_b)
    anc_b0 = smooth_anchor(pos, t_len, c, pts_pre, t_arr_b, min_n=5, min_span=15.0, strict_geom=strict_geom)
    if anc_b0 is None:
        return None, "b_pre_unstable"
    anc_pre0 = smooth_anchor(pos, t_len, c, pts_pre, anc_b0["t_min"], min_n=5, min_span=15.0, strict_geom=strict_geom)
    if anc_pre0 is None:
        return None, "b_pre0_unstable"

    dist_ab = float(np.linalg.norm(anc_b0["p"] - p_a))
    if not (100.0 <= dist_ab <= 3000.0):
        return None, "range_ab"
    if float(np.max(np.abs(anc_a["d"] - anc_b0["d"]))) < 0.025:
        return None, "delay_close"

    pts_post = match_4buoy_regular(t_kin, g_b, t_arr_b + 20.0, t_arr_b + 60.0)
    if len(pts_post) < 5 or float(pts_post[:, 0].max() - pts_post[:, 0].min()) < 15.0:
        return None, "b_post_sparse"
    t_mid_post = float(np.median(pts_post[:, 0]))
    anc_post = smooth_anchor(pos, t_len, c, pts_post, t_mid_post, min_n=5, min_span=15.0, strict_geom=strict_geom)
    if anc_post is None:
        return None, "b_post_unstable"

    # Zero shared detections across buoys in [t_arr_b - 40, t_arr_b + 60]
    pts_a_ov = match_4buoy_regular(t_kin, g_a, t_arr_b - 40.0, t_arr_b + 60.0)
    if len(pts_a_ov):
        pts_b_ov = np.concatenate([pts_pre, pts_post], axis=0)
        for bi in range(4):
            a_col = np.sort(pts_a_ov[:, bi])
            b_col = pts_b_ov[:, bi]
            idx = np.searchsorted(a_col, b_col)
            close = ((idx < len(a_col)) & (np.abs(a_col[np.minimum(idx, len(a_col) - 1)] - b_col) < 0.005)) | (
                (idx > 0) & (np.abs(a_col[np.maximum(idx - 1, 0)] - b_col) < 0.005)
            )
            if np.any(close):
                return None, "shared_click"

    dt_pre = t_arr_b - anc_b0["t_min"]
    dt_post = t_mid_post - t_arr_b
    if dt_pre < 15.0 or not (20.0 <= dt_post <= 60.0):
        return None, "dt_bounds"

    v_pre = (anc_b0["p"] - anc_pre0["p"]) / dt_pre
    v_post = (anc_post["p"] - anc_b0["p"]) / dt_post
    spd_pre = float(np.linalg.norm(v_pre))
    spd_post = float(np.linalg.norm(v_post))
    if spd_pre > 4.5 or spd_post > 4.5:
        return None, "speed_outlier"

    u_ab = (p_a - anc_b0["p"]) / dist_ab
    v_close_pre = float(v_pre @ u_ab)
    v_close_post = float(v_post @ u_ab)
    dv_close = v_close_post - v_close_pre

    dxy = float(np.linalg.norm(p_a[:2] - anc_b0["p"][:2]))
    u_xy = (p_a[:2] - anc_b0["p"][:2]) / max(dxy, 1e-6)
    dv_close_xy = float((v_post[:2] - v_pre[:2]) @ u_xy)
    spxy_pre = float(np.linalg.norm(v_pre[:2]))
    spxy_post = float(np.linalg.norm(v_post[:2]))
    dcos_xy = (
        float(v_post[:2] @ u_xy / spxy_post - v_pre[:2] @ u_xy / spxy_pre)
        if spxy_pre >= 0.2 and spxy_post >= 0.2
        else float("nan")
    )

    p_inert = anc_b0["p"] + v_pre * dt_post
    dz_err = abs(float(anc_post["p"][2] - p_a[2])) - abs(float(p_inert[2] - p_a[2]))

    # Pre-buzz placebo: [t_arr_b - 40, t_arr_b] relative to [t_arr_b - 80, t_arr_b - 40]
    dv_close_placebo = float("nan")
    pts_p0 = match_4buoy_regular(t_kin, g_b, t_arr_b - 80.0, t_arr_b - 40.0)
    t_m40 = t_arr_b - 40.0
    anc_m40 = smooth_anchor(pos, t_len, c, pts_p0, t_m40, min_n=5, min_span=15.0, strict_geom=strict_geom)
    if anc_m40 is not None:
        anc_m80 = smooth_anchor(pos, t_len, c, pts_p0, anc_m40["t_min"], min_n=5, min_span=15.0, strict_geom=strict_geom)
        if anc_m80 is not None and (t_m40 - anc_m40["t_min"]) >= 15.0:
            v_p0 = (anc_m40["p"] - anc_m80["p"]) / (t_m40 - anc_m40["t_min"])
            v_p1 = (anc_b0["p"] - anc_m40["p"]) / 40.0
            if np.linalg.norm(v_p0) <= 4.5 and np.linalg.norm(v_p1) <= 4.5:
                dp_dist = float(np.linalg.norm(p_a - anc_m40["p"]))
                if dp_dist >= 100.0:
                    u_p = (p_a - anc_m40["p"]) / dp_dist
                    dv_close_placebo = float((v_p1 - v_p0) @ u_p)

    return {
        "track_a": g_a["id"],
        "track_b": g_b["id"],
        "t_buzz": t_buzz_a,
        "t_emit": t_emit_a,
        "t_arr_b": t_arr_b,
        "dt_pre": dt_pre,
        "dt_post": dt_post,
        "dist_ab": dist_ab,
        "dist_xy": dxy,
        "z_a": float(p_a[2]),
        "z_b0": float(anc_b0["p"][2]),
        "z_b_post": float(anc_post["p"][2]),
        "v_close_pre": v_close_pre,
        "v_close_post": v_close_post,
        "dv_close": dv_close,
        "dv_close_xy": dv_close_xy,
        "dcos_xy": dcos_xy,
        "dz_err": dz_err,
        "dv_close_placebo": dv_close_placebo,
        "spd_pre": spd_pre,
        "spd_post": spd_post,
        "ag_max": max(anc_a["ag"], anc_b0["ag"], anc_pre0["ag"], anc_post["ag"]),
        "rm_max": max(anc_a["rm"], anc_b0["rm"], anc_pre0["rm"], anc_post["rm"]),
        "sig_xy_max": max(anc_a["sxy"], anc_b0["sxy"], anc_pre0["sxy"], anc_post["sxy"]),
        "sig_z_max": max(anc_a["sz"], anc_b0["sz"], anc_pre0["sz"], anc_post["sz"]),
        "n_a": anc_a["n"],
        "n_pre": anc_b0["n"],
        "n_post": anc_post["n"],
        "err_inert_sq": float(np.sum((anc_post["p"] - p_inert) ** 2)),
        "p_a_rel": p_a.tolist(),
        "p_b0_rel": anc_b0["p"].tolist(),
        "p_b_post_rel": anc_post["p"].tolist(),
        "v_pre": v_pre.tolist(),
        "v_post": v_post.tolist(),
        "u_ab": u_ab.tolist(),
    }, "ok"


def analyze_recording(rec_dir: Path):
    pos, t_len, c, sw, meta = load_recording(rec_dir)
    s_start, s_end = int(meta["s_start"]), int(meta["s_end"])
    date = meta["date"]
    t_kin = {b: collapse_doublets(sw[b][:, 0], 0.020) for b in BUOYS}
    t_buzz = {b: collapse_doublets(sw[b][:, 0], 0.015) for b in BUOYS}

    groups = build_tracks(pos, t_len, c, sw, s_start, s_end, shift_d=0.0)
    # Decoy-buoy checks (full tracking + buzz detection)
    decoy_counts = {}
    for sd in (2.3, 7.1):
        dg = build_tracks(pos, t_len, c, sw, s_start, s_end, shift_d=sd)
        tb_d = dict(t_buzz)
        tb_d["D"] = np.sort(s_start + np.mod(tb_d["D"] - s_start + sd, float(s_end - s_start)))
        dbuzz = sum(len(detect_track_buzzes(tb_d, g, s_start, s_end)) for g in dg)
        decoy_counts[f"decoy_{sd}"] = {"tracks": len(dg), "buzzes": dbuzz}

    # Real buzzes
    all_buzzes = []
    for g in groups:
        all_buzzes.extend(detect_track_buzzes(t_buzz, g, s_start, s_end))

    exclusions: dict[str, int] = defaultdict(int)
    buzz_rows = []
    for bev in all_buzzes:
        g_a = groups[bev["track_id"]]
        for g_b in groups:
            if g_b["id"] == g_a["id"]:
                continue
            if g_b["t1"] < bev["t_buzz"] + 20.0 or g_b["t0"] > bev["t_buzz"] + 10.0:
                continue
            row, status = evaluate_pair_window(pos, t_len, c, t_kin, g_a, g_b, bev["t_buzz"])
            if row is None:
                exclusions[status] += 1
                continue
            row.update(
                {
                    "date": date,
                    "file": meta["file"],
                    "kind": "buzz",
                    "n_gaps": bev["n_gaps"],
                    "med_ici": bev["med_ici"],
                    "min_ici": bev["min_ici"],
                    "is_4of4": int(bev["is_4of4"]),
                    "strict_geom": int(row["sig_xy_max"] <= 25.0 and row["sig_z_max"] <= 30.0),
                }
            )
            buzz_rows.append(row)

    # Matched non-buzz controls: regular-click moments on tracks A spaced >= 60 s apart with no buzz in [t-30, t+10]
    buzz_times_by_track: dict[int, list[float]] = defaultdict(list)
    for bev in all_buzzes:
        buzz_times_by_track[bev["track_id"]].append(bev["t_buzz"])
    ctrl_rows = []
    for g_a in groups:
        if g_a["t1"] - g_a["t0"] < 60.0:
            continue
        t_c = g_a["t0"] + 40.0
        while t_c <= g_a["t1"] - 60.0:
            if all(not (tb - 10.0 <= t_c <= tb + 30.0) for tb in buzz_times_by_track[g_a["id"]]):
                for g_b in groups:
                    if g_b["id"] == g_a["id"]:
                        continue
                    if g_b["t1"] < t_c + 20.0 or g_b["t0"] > t_c + 10.0:
                        continue
                    row, status = evaluate_pair_window(pos, t_len, c, t_kin, g_a, g_b, t_c)
                    if row is not None:
                        row.update(
                            {
                                "date": date,
                                "file": meta["file"],
                                "kind": "nonbuzz",
                                "n_gaps": 0,
                                "med_ici": float("nan"),
                                "min_ici": float("nan"),
                                "is_4of4": 0,
                                "strict_geom": int(row["sig_xy_max"] <= 25.0 and row["sig_z_max"] <= 30.0),
                            }
                        )
                        ctrl_rows.append(row)
            t_c += 60.0

    # Shifted-time null positions (save candidate track_b non-overlapping windows at random offsets for offline replay!)
    rng = np.random.default_rng(int(date.replace("-", "")))
    shift_samples = []
    if buzz_rows:
        for br in buzz_rows:
            g_a = groups[br["track_a"]]
            g_b = groups[br["track_b"]]
            # Try circular shifts of buzz time on g_a's pair or shift of B window within recording
            vals = []
            for _ in range(100):
                off = float(rng.uniform(90.0, max(91.0, (s_end - s_start) - 90.0)))
                t_q = s_start + ((br["t_buzz"] - s_start + off) % (s_end - s_start))
                if abs(t_q - br["t_buzz"]) < 90.0:
                    continue
                if g_b["t0"] <= t_q <= g_b["t1"] - 60.0:
                    r_sh, _ = evaluate_pair_window(pos, t_len, c, t_kin, g_a, g_b, t_q)
                    if r_sh is not None:
                        vals.append(r_sh["dv_close"])
            if vals:
                shift_samples.append({"t_buzz": br["t_buzz"], "track_a": br["track_a"], "track_b": br["track_b"], "vals": vals})

    summary = {
        "date": date,
        "file": meta["file"],
        "s_start": s_start,
        "s_end": s_end,
        "c_med": c,
        "n_tracks": len(groups),
        "n_buzz_raw": len(all_buzzes),
        "n_buzz_4of4": sum(int(b["is_4of4"]) for b in all_buzzes),
        "n_buzz_scored": len(buzz_rows),
        "n_nonbuzz_scored": len(ctrl_rows),
        "exclusions": dict(exclusions),
        "decoys": decoy_counts,
        "shift_samples": shift_samples,
    }
    return summary, buzz_rows, ctrl_rows


TSV_COLS = [
    "date",
    "file",
    "kind",
    "track_a",
    "track_b",
    "t_buzz",
    "t_emit",
    "t_arr_b",
    "dt_pre",
    "dt_post",
    "dist_ab",
    "dist_xy",
    "z_a",
    "z_b0",
    "z_b_post",
    "v_close_pre",
    "v_close_post",
    "dv_close",
    "dv_close_xy",
    "dcos_xy",
    "dz_err",
    "dv_close_placebo",
    "spd_pre",
    "spd_post",
    "ag_max",
    "rm_max",
    "sig_xy_max",
    "sig_z_max",
    "n_a",
    "n_pre",
    "n_post",
    "n_gaps",
    "med_ici",
    "min_ici",
    "is_4of4",
    "strict_geom",
    "err_inert_sq",
    "dv_close_shift_mean",
    "n_shift",
    "dv_close_swap_mean",
    "n_swap",
]


def exact_sign_flip_p(vals: np.ndarray) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = float(np.mean(vals))
    if n <= 16:
        tot = 1 << n
        ge = 0
        for mask in range(tot):
            s = 0.0
            for i in range(n):
                s += vals[i] if (mask & (1 << i)) else -vals[i]
            if s / n >= obs - 1e-12:
                ge += 1
        return ge / tot
    rng = np.random.default_rng(20261222)
    signs = rng.choice([-1.0, 1.0], size=(20000, n))
    return float((1 + np.sum(np.mean(signs * vals, axis=1) >= obs - 1e-12)) / 20001)


def attach_shift_and_swap_controls(all_buzz: list[dict], summaries: list[dict]):
    """Attach per-event shifted-time mean and cross-date swapped p_A_buzz mean."""
    shift_map: dict[tuple[str, int, int, float], list[float]] = {}
    for s in summaries:
        for item in s.get("shift_samples", []):
            key = (s["date"], int(item["track_a"]), int(item["track_b"]), round(float(item["t_buzz"]), 3))
            shift_map[key] = [float(v) for v in item["vals"]]
    for r in all_buzz:
        key = (r["date"], int(r["track_a"]), int(r["track_b"]), round(float(r["t_buzz"]), 3))
        vals = shift_map.get(key, [])
        r["dv_close_shift_mean"] = float(np.mean(vals)) if vals else float("nan")
        r["n_shift"] = len(vals)
        # Swapped-date control: pair B's (p_b0, v_pre, v_post) with A's local-frame buzz location from OTHER dates
        other_pa = [np.array(o["p_a_rel"], dtype=np.float64) for o in all_buzz if o["date"] != r["date"]]
        sw_vals = []
        p_b0 = np.array(r["p_b0_rel"], dtype=np.float64)
        dv_vec = np.array(r["v_post"], dtype=np.float64) - np.array(r["v_pre"], dtype=np.float64)
        for opa in other_pa:
            dd = float(np.linalg.norm(opa - p_b0))
            if 100.0 <= dd <= 3000.0:
                u = (opa - p_b0) / dd
                sw_vals.append(float(dv_vec @ u))
        r["dv_close_swap_mean"] = float(np.mean(sw_vals)) if sw_vals else float("nan")
        r["n_swap"] = len(sw_vals)


def lodo_persistence_metrics(all_buzz: list[dict], all_ctrl: list[dict], qual_dates: list[str]):
    """Leave-one-date-out inertial vs damped persistence vs buzz-approach 3D forecast RMSE."""
    if len(qual_dates) < 2:
        return None
    sub_b = [r for r in all_buzz if r["date"] in qual_dates]
    sub_c = [r for r in all_ctrl]
    sq_inert, sq_damp, sq_buzz_i, sq_buzz_d = [], [], [], []
    for hd in qual_dates:
        tr_c = [r for r in sub_c if r["date"] != hd]
        tr_b = [r for r in sub_b if r["date"] != hd]
        te_b = [r for r in sub_b if r["date"] == hd]
        # Damped persistence alpha in [0, 1] predicting v_post . u_AB ~ alpha * v_pre . u_AB on training non-buzz controls
        if len(tr_c) >= 3:
            xp = np.array([r["v_close_pre"] for r in tr_c], dtype=np.float64)
            yp = np.array([r["v_close_post"] for r in tr_c], dtype=np.float64)
            denom = float(xp @ xp)
            alpha = float(np.clip((xp @ yp) / denom, 0.0, 1.0)) if denom > 1e-9 else 1.0
        else:
            alpha = 1.0
        # Buzz beta >= 0 in m/s extra closing velocity beyond inertial / damped persistence
        if len(tr_b) >= 2:
            beta_i = max(0.0, float(np.mean([r["dv_close"] for r in tr_b])))
            beta_d = max(0.0, float(np.mean([r["v_close_post"] - alpha * r["v_close_pre"] for r in tr_b])))
        else:
            beta_i = beta_d = 0.0
        for r in te_b:
            dt = float(r["dt_post"])
            p_b0 = np.array(r["p_b0_rel"], dtype=np.float64)
            p_post = np.array(r["p_b_post_rel"], dtype=np.float64)
            v_pre = np.array(r["v_pre"], dtype=np.float64)
            u = np.array(r["u_ab"], dtype=np.float64)
            # Damped along closing axis
            pred_i = p_b0 + v_pre * dt
            pred_d = p_b0 + (v_pre + (alpha - 1.0) * r["v_close_pre"] * u) * dt
            pred_bi = pred_i + beta_i * dt * u
            pred_bd = pred_d + beta_d * dt * u
            sq_inert.append(float(np.sum((p_post - pred_i) ** 2)))
            sq_damp.append(float(np.sum((p_post - pred_d) ** 2)))
            sq_buzz_i.append(float(np.sum((p_post - pred_bi) ** 2)))
            sq_buzz_d.append(float(np.sum((p_post - pred_bd) ** 2)))
    return {
        "rmse_inert": math.sqrt(float(np.mean(sq_inert))),
        "rmse_damp": math.sqrt(float(np.mean(sq_damp))),
        "rmse_buzz_over_inert": math.sqrt(float(np.mean(sq_buzz_i))),
        "rmse_buzz_over_damp": math.sqrt(float(np.mean(sq_buzz_d))),
    }


def score_and_report(all_buzz: list[dict], all_ctrl: list[dict], summaries: list[dict], out_tsv: Path):
    attach_shift_and_swap_controls(all_buzz, summaries)
    for r in all_ctrl:
        r.setdefault("dv_close_shift_mean", float("nan"))
        r.setdefault("n_shift", 0)
        r.setdefault("dv_close_swap_mean", float("nan"))
        r.setdefault("n_swap", 0)
    rows = all_buzz + all_ctrl
    with out_tsv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=TSV_COLS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for r in rows:
            out = {}
            for k in TSV_COLS:
                v = r.get(k, "")
                out[k] = f"{v:.6f}" if isinstance(v, float) and math.isfinite(v) else ("nan" if isinstance(v, float) else v)
            w.writerow(out)

    by_date_b: dict[str, list[dict]] = defaultdict(list)
    for r in all_buzz:
        by_date_b[r["date"]].append(r)
    by_date_c: dict[str, list[dict]] = defaultdict(list)
    for r in all_ctrl:
        by_date_c[r["date"]].append(r)

    qual_dates = sorted(d for d, rs in by_date_b.items() if len(rs) >= 2)
    n_events = len(all_buzz)
    print(f"\n=== HELD-OUT SUMMARY ===")
    print(f"Total dates scanned: {len(summaries)} | Scored buzz events: {n_events} | Qualifying dates (>=2 events): {len(qual_dates)}")
    print(f"Matched non-buzz events: {len(all_ctrl)} across {len(by_date_c)} dates")
    for s in summaries:
        print(
            f"  {s['date']} | tracks={s['n_tracks']:3d} buzz_raw={s['n_buzz_raw']:3d} (4/4={s['n_buzz_4of4']:2d}) scored={s['n_buzz_scored']:2d} nonbuzz={s['n_nonbuzz_scored']:3d} decoy2.3={s['decoys']['decoy_2.3']} decoy7.1={s['decoys']['decoy_7.1']}"
        )

    if len(qual_dates) > 0:
        dmeans = np.array([np.mean([r["dv_close"] for r in by_date_b[d]]) for d in qual_dates])
        eq_mean = float(np.mean(dmeans))
        pos_frac = float(np.mean(dmeans > 0))
        p_flip = exact_sign_flip_p(dmeans)
        rng = np.random.default_rng(20261222)
        boots = [float(np.mean(rng.choice(dmeans, size=len(dmeans), replace=True))) for _ in range(10000)]
        ci_lo, ci_hi = float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))
        print(f"Equal-date mean dv_close (qual dates): {eq_mean:+.4f} m/s (95% boot CI [{ci_lo:+.4f}, {ci_hi:+.4f}]), pos={pos_frac:.2%}, sign-flip p={p_flip:.4f}")
        print(f"  per-date means: { {d: round(float(m), 4) for d, m in zip(qual_dates, dmeans)} }")
    else:
        eq_mean, ci_hi, p_flip, pos_frac, dmeans = float("nan"), float("nan"), 1.0, 0.0, np.array([])

    # Secondary / all-event descriptive mean + controls
    lodo_res = lodo_persistence_metrics(all_buzz, all_ctrl, qual_dates)
    if lodo_res:
        print(f"LODO 3D RMSE (m): inert={lodo_res['rmse_inert']:.2f} damp={lodo_res['rmse_damp']:.2f} buzz+inert={lodo_res['rmse_buzz_over_inert']:.2f} buzz+damp={lodo_res['rmse_buzz_over_damp']:.2f}")
    p_shift = p_swap = 1.0
    if n_events > 0:
        all_d = sorted(by_date_b.keys())
        all_dm = np.array([np.mean([r["dv_close"] for r in by_date_b[d]]) for d in all_d])
        print(f"All-event pooled dv_close mean: {np.mean([r['dv_close'] for r in all_buzz]):+.4f} m/s | equal-date ({len(all_d)} dates): {np.mean(all_dm):+.4f} m/s")
        print(f"  secondary dv_close_xy: {np.mean([r['dv_close_xy'] for r in all_buzz]):+.4f} m/s | dz_err: {np.mean([r['dz_err'] for r in all_buzz]):+.2f} m")
        plac = [r["dv_close_placebo"] for r in all_buzz if math.isfinite(r["dv_close_placebo"])]
        if plac:
            print(f"  pre-buzz placebo (n={len(plac)}): {np.mean(plac):+.4f} m/s")
        sh_diff = [float(np.mean([r["dv_close"] - r["dv_close_shift_mean"] for r in by_date_b[d] if math.isfinite(r["dv_close_shift_mean"])])) for d in qual_dates if any(math.isfinite(r["dv_close_shift_mean"]) for r in by_date_b[d])]
        if sh_diff:
            p_shift = exact_sign_flip_p(np.array(sh_diff))
            print(f"  shifted-time diff eq-date ({len(sh_diff)} dates): {np.mean(sh_diff):+.4f} m/s, p={p_shift:.4f}")
        sw_diff = [float(np.mean([r["dv_close"] - r["dv_close_swap_mean"] for r in by_date_b[d] if math.isfinite(r["dv_close_swap_mean"])])) for d in qual_dates if any(math.isfinite(r["dv_close_swap_mean"]) for r in by_date_b[d])]
        if sw_diff:
            p_swap = exact_sign_flip_p(np.array(sw_diff))
            print(f"  swapped-date diff eq-date ({len(sw_diff)} dates): {np.mean(sw_diff):+.4f} m/s, p={p_swap:.4f}")
        if all_ctrl:
            c_dates = sorted(by_date_c.keys())
            c_dm = float(np.mean([np.mean([r["dv_close"] for r in by_date_c[d]]) for d in c_dates]))
            print(f"  matched non-buzz eq-date mean ({len(c_dates)} dates, {len(all_ctrl)} events): {c_dm:+.4f} m/s")

    # Frozen verdict check
    if n_events < 25 or len(qual_dates) < 4:
        verdict = "INCONCLUSIVE (underpowered)"
    else:
        c_eq = float(np.mean([np.mean([r["dv_close"] for r in by_date_c[d]]) for d in by_date_c])) if by_date_c else 0.0
        plac_vals = [float(np.mean([r["dv_close_placebo"] for r in by_date_b[d] if math.isfinite(r["dv_close_placebo"])])) for d in qual_dates if any(math.isfinite(r["dv_close_placebo"]) for r in by_date_b[d])]
        plac_eq = float(np.mean(plac_vals)) if plac_vals else 0.0
        lodo_min = min(float(np.mean(np.delete(dmeans, i))) for i in range(len(dmeans)))
        beats_rmse = lodo_res is not None and lodo_res["rmse_buzz_over_inert"] < lodo_res["rmse_inert"] and lodo_res["rmse_buzz_over_damp"] < lodo_res["rmse_damp"]
        if eq_mean <= 0.0 or ci_hi < 0.10 or eq_mean <= c_eq or not beats_rmse:
            verdict = "FAILED"
        elif eq_mean >= 0.10 and p_flip <= 0.05 and pos_frac >= 0.75 and eq_mean > plac_eq and p_shift <= 0.05 and p_swap <= 0.05 and lodo_min > 0.0 and beats_rmse:
            verdict = "SUPPORTED"
        else:
            verdict = "INCONCLUSIVE"
    print(f"VERDICT: {verdict}")
    return verdict


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache-dir", type=Path, required=True, help="External directory outside the git repo")
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory for derived outputs")
    parser.add_argument("--mode", choices=("dev", "heldout", "score-only"), default="heldout")
    args = parser.parse_args()
    args.cache_dir.mkdir(parents=True, exist_ok=True)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    specs = [DEV_SPEC] if args.mode == "dev" else HELD_OUT_SPECS
    summaries = []
    all_buzz = []
    all_ctrl = []
    conn = None
    try:
        for date, fn, s0, s1, c_ov in specs:
            print(f"\n=== Processing {date} ({fn}, {s0}..{s1}s) ===", flush=True)
            if args.mode == "score-only":
                rec_dir = args.cache_dir / f"{date}__{fn[:-5]}"
            else:
                rec_dir, conn = stream_date(args.cache_dir, date, fn, s0, s1, c_ov, conn=conn)
            summ, br, cr = analyze_recording(rec_dir)
            summaries.append(summ)
            all_buzz.extend(br)
            all_ctrl.extend(cr)
            print(
                f"  -> tracks={summ['n_tracks']} buzz_raw={summ['n_buzz_raw']} (4/4={summ['n_buzz_4of4']}) scored={summ['n_buzz_scored']} nonbuzz={summ['n_nonbuzz_scored']} excl={summ['exclusions']} decoys={summ['decoys']}",
                flush=True,
            )
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

    (args.out_dir / f"summaries_{args.mode}.json").write_text(json.dumps(summaries, indent=2))
    tsv_path = args.out_dir / ("s09-buzz-approach-dev-rows.tsv" if args.mode == "dev" else "s09-buzz-approach-rows.tsv")
    score_and_report(all_buzz, all_ctrl, summaries, tsv_path)


if __name__ == "__main__":
    main()
