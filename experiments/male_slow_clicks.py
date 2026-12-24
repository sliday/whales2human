"""Frozen primary extractor and scorer for male sperm whale slow clicks on S09.

Streams Tetra-Top (100 kHz, Pa) from ETH WebDAV over a single persistent
HTTP/1.1 keep-alive connection using byte-range reads. Writes zero raw audio
to disk; saves only compact derived click/event summaries and scores.

Usage:
  python -m experiments.male_slow_clicks --mode extract --out-dir <EXT_DIR>
  python -m experiments.male_slow_clicks --mode score --events <EXT_DIR>/events.json --rows-out experiments/male-slow-clicks-rows.tsv --report-out <EXT_DIR>/report.json
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import http.client
import io
import json
import math
import threading
import time
from pathlib import Path
from typing import Any

import h5py
import numpy as np
from scipy.optimize import least_squares
from scipy.signal import butter, find_peaks, sosfiltfilt

HOST = "libdrive.ethz.ch"
DAV_PREFIX = "/public.php/dav/files/teraP2NGnZWWSAi/Recordings/"
FS_RAW = 100000
FS = 50000  # decimated by 2 after anti-alias filter (Nyquist 25 kHz)
BLOCK = 262144
CHUNK_SEC = 150
ANCHOR = "Rec-B"
DECOY_SHIFT_S = 1.37

# Frozen split: 1 dev date (excluded from holdout scoring) + 8 holdout dates.
# Windows chosen strictly from metadata/prior-PR overlap audit before holdout audio access.
SPECS: list[dict[str, Any]] = [
    {"role": "dev", "date": "2023-12-15", "tier": "dev",
     "file": "2023-12-15--21-24-43--00-50-34.hdf5", "s0": 240, "s1": 1140},
    {"role": "holdout", "date": "2023-12-01", "tier": "T1_clang",
     "file": "2023-12-01--01-20-59--02-08-58.hdf5", "s0": 3600, "s1": 7200},
    {"role": "holdout", "date": "2023-12-19", "tier": "T1_clang",
     "file": "2023-12-19--10-45-27--00-20-48.hdf5", "s0": 0, "s1": 1248},
    {"role": "holdout", "date": "2023-12-28", "tier": "T1_clang",
     "file": "2023-12-28--17-08-10--01-16-10.hdf5", "s0": 300, "s1": 2700},
    {"role": "holdout", "date": "2024-01-12", "tier": "T1_clang",
     "file": "2024-01-12--07-45-06--01-33-37.hdf5", "s0": 3800, "s1": 5600},
    {"role": "holdout", "date": "2023-12-07", "tier": "T2_sw",
     "file": "2023-12-07--08-22-00--01-15-10.hdf5", "s0": 300, "s1": 1500},
    {"role": "holdout", "date": "2023-12-24", "tier": "T2_sw",
     "file": "2023-12-24--23-05-40--01-02-52.hdf5", "s0": 300, "s1": 1500},
    {"role": "holdout", "date": "2023-12-29", "tier": "T2_sw",
     "file": "2023-12-29--17-12-53--01-55-12.hdf5", "s0": 300, "s1": 1500},
    {"role": "holdout", "date": "2024-01-11", "tier": "T2_sw",
     "file": "2024-01-11--08-00-48--04-35-27.hdf5", "s0": 300, "s1": 1500},
]

# Precomputed filters at 50 kHz
SOS_AA = butter(6, 21000, btype="lowpass", fs=FS_RAW, output="sos")
SOS_HP200 = butter(4, 200, btype="highpass", fs=FS, output="sos")
SOS_ALL = butter(4, [1500, 18000], btype="bandpass", fs=FS, output="sos")
SOS_LOW = butter(4, [1500, 5500], btype="bandpass", fs=FS, output="sos")
SOS_HI = butter(4, [5500, 18000], btype="bandpass", fs=FS, output="sos")


def adiff(a: float, b: float) -> float:
    return abs(((a - b + 180.0) % 360.0) - 180.0)


def parse_iso_utc(s: str) -> dt.datetime:
    s = s.strip()
    if s.endswith("Z"):
        s = s[:-1]
    if "." in s:
        s = s.split(".")[0]
    return dt.datetime.fromisoformat(s)


def parse_emission_key(k: str) -> dt.datetime:
    # format: 2023-12-28--17-15-27
    d_part, t_part = k.split("--")
    return dt.datetime.fromisoformat(f"{d_part}T{t_part.replace('-', ':')}")


def load_sha256_manifest(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        h, rel = line.split(None, 1)
        out[Path(rel.strip()).name] = h.strip()
    return out


class KeepAliveRangeReader(io.RawIOBase):
    """Seekable HDF5 byte-range reader over a single persistent HTTPSConnection."""

    def __init__(self, host: str, path: str) -> None:
        self.host = host
        self.path = path
        self.conn = http.client.HTTPSConnection(host, timeout=90)
        self.pos = 0
        self.size = 0
        self.bytes_fetched = 0
        self.requests = 0
        self.cache: dict[int, bytes] = {}
        self.audio: list[tuple[int, bytes]] = []
        self.cache[0] = self._fetch(0, BLOCK)

    def _fetch(self, pos: int, size: int) -> bytes:
        end = pos + size - 1
        for attempt in range(6):
            try:
                self.conn.request(
                    "GET",
                    self.path,
                    headers={"Range": f"bytes={pos}-{end}", "Connection": "keep-alive"},
                )
                resp = self.conn.getresponse()
                data = resp.read()
                if resp.status != 206 or len(data) != size:
                    raise OSError(f"HTTP {resp.status}, got {len(data)} != {size}")
                cr = resp.getheader("Content-Range", "")
                if "/" in cr:
                    self.size = int(cr.split("/")[-1])
                self.bytes_fetched += len(data)
                self.requests += 1
                return data
            except Exception:
                try:
                    self.conn.close()
                except Exception:
                    pass
                if attempt == 5:
                    raise
                time.sleep(2.0 * (attempt + 1))
                self.conn = http.client.HTTPSConnection(self.host, timeout=90)
        raise RuntimeError("Unreachable")

    def readable(self) -> bool:
        return True

    def seekable(self) -> bool:
        return True

    def tell(self) -> int:
        return self.pos

    def seek(self, offset: int, whence: int = 0) -> int:
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, buf: Any) -> int:
        start, stop = self.pos, min(self.pos + len(buf), self.size)
        if start >= stop:
            return 0
        for offset, data in self.audio:
            if offset <= start and stop <= offset + len(data):
                buf[: stop - start] = data[start - offset : stop - offset]
                self.pos = stop
                return stop - start
        while self.pos < stop:
            base = (self.pos // BLOCK) * BLOCK
            if base not in self.cache:
                self.cache[base] = self._fetch(base, min(BLOCK, self.size - base))
            piece = self.cache[base][self.pos - base : stop - base]
            i = self.pos - start
            buf[i : i + len(piece)] = piece
            self.pos += len(piece)
        return stop - start

    def fetch_span(self, dset: h5py.Dataset, s0: int, s1: int) -> np.ndarray:
        cs = int(dset.chunks[0])
        c0 = (s0 * FS_RAW) // cs
        c1 = ((s1 * FS_RAW) - 1) // cs
        chunks = []
        for c in range(c0, c1 + 1):
            info = dset.id.get_chunk_info_by_coord((c * cs,))
            chunks.append((int(info.byte_offset), int(info.byte_offset + info.size)))
        spans: list[list[int]] = []
        for left, right in sorted(chunks):
            if spans and left - spans[-1][1] <= 262144 and right - spans[-1][0] <= 24000000:
                spans[-1][1] = right
            else:
                spans.append([left, right])
        self.audio = [(p, self._fetch(p, q - p)) for p, q in spans]
        arr = np.asarray(dset[s0 * FS_RAW : s1 * FS_RAW], dtype=np.float32)
        self.audio.clear()
        return arr

    def close(self) -> None:
        try:
            self.conn.close()
        except Exception:
            pass
        super().close()


def decimate_50k(raw: np.ndarray) -> np.ndarray:
    filt = sosfiltfilt(SOS_AA, raw.astype(np.float32))
    return filt[::2].astype(np.float32)


def detect_peaks(x50: np.ndarray, t0: float, is_anchor: bool) -> list[dict[str, Any]]:
    hop = 25  # 0.5 ms at 50 kHz
    xf = sosfiltfilt(SOS_ALL, x50.astype(np.float64))
    xl = sosfiltfilt(SOS_LOW, x50.astype(np.float64))
    xh = sosfiltfilt(SOS_HI, x50.astype(np.float64))
    n = len(xf) // hop
    ea = np.sqrt(np.mean(xf[: n * hop].reshape(n, hop) ** 2, axis=1))
    el = np.sqrt(np.mean(xl[: n * hop].reshape(n, hop) ** 2, axis=1))
    eh = np.sqrt(np.mean(xh[: n * hop].reshape(n, hop) ** 2, axis=1))
    med_a = float(np.median(ea)) + 1e-18
    med_l = float(np.median(el)) + 1e-18

    pks_a, _ = find_peaks(ea, height=med_a * 7.0, distance=100)
    pks_l, _ = find_peaks(el, height=med_l * 8.0, distance=100)
    all_p = sorted(set(pks_a.tolist()) | set(pks_l.tolist()))
    merged: list[int] = []
    for p in all_p:
        if merged and p - merged[-1] < 50:
            if ea[p] > ea[merged[-1]]:
                merged[-1] = p
        else:
            merged.append(p)

    xhp = sosfiltfilt(SOS_HP200, x50.astype(np.float64)) if (is_anchor and len(merged) > 0) else None
    out: list[dict[str, Any]] = []
    for p in merged:
        w0 = max(0, p - 50)
        e_l20 = float(np.sum(el[max(0, p - 10) : min(n, p + 30)] ** 2))
        e_h20 = float(np.sum(eh[max(0, p - 10) : min(n, p + 30)] ** 2))
        fL = e_l20 / (e_l20 + e_h20 + 1e-18)
        dom = el if fL >= 0.5 else eh
        dp = w0 + int(np.argmax(dom[w0 : min(n, p + 10)]))
        sub_start = max(0, dp - 50)
        sub = dom[sub_start : dp + 1]
        ci = np.where(sub >= 0.35 * dom[dp])[0]
        on = sub_start + int(ci[0]) if len(ci) else dp
        snr_a = float(ea[p] / med_a)
        snr_l = float(el[dp] / med_l)
        pre_slice = dom[max(0, on - 80) : max(1, on - 20)]
        sig_slice = dom[on : min(n, on + 40)]
        pre_e = float(np.mean(pre_slice ** 2)) if len(pre_slice) else 1e-18
        sig_e = float(np.mean(sig_slice ** 2)) if len(sig_slice) else 0.0
        imp = sig_e / (pre_e + 1e-18)

        rec: dict[str, Any] = {
            "t": t0 + on * 0.0005,
            "snr": max(snr_a, snr_l),
            "fL": fL,
            "imp": imp,
            "amp": float(ea[p]),
        }
        if is_anchor and xhp is not None:
            on_s = on * hop
            i0 = on_s - int(0.015 * FS)
            i1 = on_s + int(0.045 * FS)
            if i0 >= 0 and i1 <= len(xhp):
                seg = xhp[i0:i1]
                win = seg * np.hanning(len(seg))
                sp = np.abs(np.fft.rfft(win)) ** 2
                freqs = np.fft.rfftfreq(len(win), 1.0 / FS)
                tot_m = (freqs >= 500) & (freqs <= 20000)
                tot = float(np.sum(sp[tot_m])) + 1e-18
                f_vl = float(np.sum(sp[(freqs >= 500) & (freqs < 1500)]) / tot)
                f_c = float(np.sum(sp[(freqs >= 1500) & (freqs < 6000)]) / tot)
                f_vh = float(np.sum(sp[(freqs >= 10000) & (freqs <= 20000)]) / tot)
                f_pk = float(freqs[tot_m][int(np.argmax(sp[tot_m]))])
                env1 = np.sqrt(np.mean(seg[: (len(seg) // 50) * 50].reshape(-1, 50) ** 2, axis=1))
                pre_rms = float(np.median(env1[:13])) + 1e-18
                pk_rms = float(np.max(env1[13:35]))
                dur25 = int(np.sum(env1[13:55] > 0.25 * pk_rms))
                rec.update({
                    "f_vl": f_vl, "f_c": f_c, "f_vh": f_vh,
                    "f_pk": f_pk, "dur25": dur25, "pk_pre": pk_rms / pre_rms,
                })
            else:
                rec.update({
                    "f_vl": 1.0, "f_c": 0.0, "f_vh": 1.0,
                    "f_pk": 0.0, "dur25": 99, "pk_pre": 0.0,
                })
        out.append(rec)
    return out


def solve_tdoa(pts: list[np.ndarray], obs_tdoas: list[float], c: float) -> tuple[float, float, float, float, float] | None:
    """obs_tdoas[i] = t_{i+1} - t_0 for pts[1:] relative to pts[0]."""
    ref = pts[0]
    B = np.array([p[:2] - ref[:2] for p in pts[1:]], dtype=np.float64)
    rhs = -c * np.asarray(obs_tdoas, dtype=np.float64)
    u, _, _, _ = np.linalg.lstsq(B, rhs, rcond=None)
    un = float(np.linalg.norm(u))
    if not np.isfinite(un):
        return None
    az_pw = float(np.degrees(np.arctan2(u[1], u[0])))
    if len(pts) < 4:
        if un > 1.02:
            return None
        return (az_pw, float("nan"), float("nan"), 0.0, un)
    if un > 1.15:
        return None
    cen = np.mean(pts, axis=0)
    ux, uy = float(u[0] / max(un, 1e-6)), float(u[1] / max(un, 1e-6))
    obs_arr = np.asarray(obs_tdoas, dtype=np.float64)
    pts_arr = np.asarray(pts, dtype=np.float64)

    def res(p: np.ndarray) -> np.ndarray:
        d0 = np.linalg.norm(p - pts_arr[0])
        return np.array([(np.linalg.norm(p - pts_arr[i + 1]) - d0) / c - obs_arr[i] for i in range(len(pts_arr) - 1)])

    best_cost = 999.0
    best_x = cen
    for R in (250.0, 600.0, 1500.0, 4000.0):
        x0 = cen + np.array([R * ux, R * uy, -150.0])
        sol = least_squares(
            res, x0,
            bounds=([cen[0] - 8000.0, cen[1] - 8000.0, -600.0], [cen[0] + 8000.0, cen[1] + 8000.0, -5.0]),
            max_nfev=80,
        )
        cost = float(np.sqrt(np.mean((sol.fun * 1000.0) ** 2)))
        if cost < best_cost:
            best_cost = cost
            best_x = sol.x
    if best_cost > 2.0 or un > 1.05:
        return None
    v = best_x - cen
    return (float(np.degrees(np.arctan2(v[1], v[0]))), float(np.linalg.norm(v)), float(best_x[2]), best_cost, un)


def associate(
    peaks_by_rec: dict[str, list[dict[str, Any]]],
    buoys: list[str],
    tracks: dict[str, np.ndarray],
    c: float,
    shift_last: float = 0.0,
) -> list[dict[str, Any]]:
    others = [b for b in buoys if b != ANCHOR]
    p_lists: dict[str, list[dict[str, Any]]] = {}
    for b in buoys:
        if shift_last != 0.0 and b == others[-1]:
            p_lists[b] = [{**p, "t": p["t"] + shift_last} for p in peaks_by_rec[b]]
        else:
            p_lists[b] = peaks_by_rec[b]
    times = {b: np.array([p["t"] for p in p_lists[b]], dtype=np.float64) for b in buoys}
    idx_map = [ANCHOR] + others
    events: list[dict[str, Any]] = []

    for pa in p_lists[ANCHOR]:
        if pa["snr"] < 10.0 or pa["imp"] < 4.0:
            continue
        tB = pa["t"]
        ti = int(np.clip(round(tB), 0, len(tracks[ANCHOR]) - 1))
        pts = [tracks[b][ti] for b in idx_map]
        cap = 8 if pa["fL"] >= 0.60 else 6
        cands: list[list[dict[str, Any]]] = []
        ok = True
        for k, b in enumerate(others, 1):
            max_dt = float(np.linalg.norm(pts[k] - pts[0]) / (c - 15.0) + 0.005)
            lo = int(np.searchsorted(times[b], tB - max_dt))
            hi = int(np.searchsorted(times[b], tB + max_dt))
            cl = [
                p_lists[b][j]
                for j in range(lo, hi)
                if p_lists[b][j]["snr"] >= 8.0
                and p_lists[b][j]["imp"] >= 3.0
                and abs(p_lists[b][j]["fL"] - pa["fL"]) <= 0.35
            ]
            if not cl:
                ok = False
                break
            cl.sort(key=lambda x: -x["snr"])
            cands.append(cl[:cap])
        if not ok:
            continue

        pair_max: dict[tuple[int, int], float] = {}
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                pair_max[(i, j)] = float(np.linalg.norm(pts[i] - pts[j]) / (c - 15.0) + 0.005)

        best: tuple[float, dict[str, Any]] | None = None
        if len(others) == 2:
            for p1 in cands[0]:
                for p2 in cands[1]:
                    if abs(p1["t"] - p2["t"]) > pair_max[(1, 2)]:
                        continue
                    sol = solve_tdoa(pts, [p1["t"] - tB, p2["t"] - tB], c)
                    if sol is None:
                        continue
                    az, rng, z, rms, un = sol
                    # 3-buoy rank by closeness to anchor spectral fraction + un
                    score = abs(p1["fL"] - pa["fL"]) + abs(p2["fL"] - pa["fL"])
                    if best is None or score < best[0]:
                        best = (score, {
                            "t": round(tB, 5), "az": round(az, 3), "rng": rng, "z": z,
                            "rms": round(rms, 4), "un": round(un, 4),
                            "fL": round(float(np.mean([pa["fL"], p1["fL"], p2["fL"]])), 4),
                            "snr": round(float(np.mean([pa["snr"], p1["snr"], p2["snr"]])), 2),
                            "amp": round(pa["amp"], 5),
                            "f_vl": round(pa["f_vl"], 4), "f_c": round(pa["f_c"], 4),
                            "f_vh": round(pa["f_vh"], 4), "f_pk": round(pa["f_pk"], 1),
                            "dur25": int(pa["dur25"]), "pk_pre": round(pa["pk_pre"], 2),
                        })
        else:
            for p1 in cands[0]:
                for p2 in cands[1]:
                    if abs(p1["t"] - p2["t"]) > pair_max[(1, 2)]:
                        continue
                    for p3 in cands[2]:
                        if abs(p1["t"] - p3["t"]) > pair_max[(1, 3)]:
                            continue
                        if abs(p2["t"] - p3["t"]) > pair_max[(2, 3)]:
                            continue
                        sol = solve_tdoa(pts, [p1["t"] - tB, p2["t"] - tB, p3["t"] - tB], c)
                        if sol is None:
                            continue
                        az, rng, z, rms, un = sol
                        if best is None or rms < best[0]:
                            best = (rms, {
                                "t": round(tB, 5), "az": round(az, 3),
                                "rng": round(rng, 1), "z": round(z, 1),
                                "rms": round(rms, 4), "un": round(un, 4),
                                "fL": round(float(np.mean([pa["fL"], p1["fL"], p2["fL"], p3["fL"]])), 4),
                                "snr": round(float(np.mean([pa["snr"], p1["snr"], p2["snr"], p3["snr"]])), 2),
                                "amp": round(pa["amp"], 5),
                                "f_vl": round(pa["f_vl"], 4), "f_c": round(pa["f_c"], 4),
                                "f_vh": round(pa["f_vh"], 4), "f_pk": round(pa["f_pk"], 1),
                                "dur25": int(pa["dur25"]), "pk_pre": round(pa["pk_pre"], 2),
                            })
        if best is not None:
            events.append(best[1])
    return events


def extract_one(spec: dict[str, Any], manifest: dict[str, str]) -> dict[str, Any]:
    fn = spec["file"]
    t_start = time.time()
    reader = KeepAliveRangeReader(HOST, DAV_PREFIX + fn)
    events: list[dict[str, Any]] = []
    decoy_events: list[dict[str, Any]] = []
    em_windows: list[list[float]] = []
    buoys: list[str] = []
    c_svp = 1474.0

    with h5py.File(reader, "r") as f:
        buoys = sorted(b for b in f["recorders"].keys() if "channels/Tetra-Top" in f["recorders"][b])
        if ANCHOR not in buoys or len(buoys) < 3:
            raise RuntimeError(f"{fn}: insufficient buoys {buoys}")
        start_str = f[f"recorders/{ANCHOR}/channels/Tetra-Top"].attrs["start_time"]
        if isinstance(start_str, bytes):
            start_str = start_str.decode()
        t_rec0 = parse_iso_utc(str(start_str))
        if "emissions" in f:
            for k in f["emissions"].keys():
                em_s = (parse_emission_key(k) - t_rec0).total_seconds()
                em_windows.append([em_s - 10.0, em_s + 70.0])
        if "depth_profiles" in f and len(f["depth_profiles"].keys()) > 0:
            dpk = sorted(f["depth_profiles"].keys())[0]
            if "sound_velocity" in f["depth_profiles"][dpk]:
                c_svp = float(np.median(f["depth_profiles"][dpk]["sound_velocity"][:]))
        tracks = {b: np.column_stack([f[f"recorders/{b}/track/{ax}"][:] for ax in "xyz"]).astype(np.float64) for b in buoys}
        dur_s = int(f[f"recorders/{ANCHOR}/channels/Tetra-Top"].shape[0]) // FS_RAW
        s0_all = max(0, int(spec["s0"]))
        s1_all = min(dur_s, int(spec["s1"]))

        # Build list of non-emission 150 s chunks (skip chunks wholly inside emission window)
        spans: list[tuple[int, int]] = []
        for s0 in range(s0_all, s1_all, CHUNK_SEC):
            s1 = min(s1_all, s0 + CHUNK_SEC)
            if s1 - s0 < 20:
                continue
            if any(w[0] <= s0 and s1 <= w[1] for w in em_windows):
                continue
            spans.append((s0, s1))

        def fetch_chunk(s0: int, s1: int) -> dict[str, np.ndarray]:
            return {b: reader.fetch_span(f[f"recorders/{b}/channels/Tetra-Top"], s0, s1) for b in buoys}

        # Double-buffer: fetch next chunk on main HTTP thread while worker processes current
        prev_thread: threading.Thread | None = None
        proc_err: list[BaseException] = []

        def process_chunk(s0: int, raw_map: dict[str, np.ndarray]) -> None:
            try:
                pbr = {b: detect_peaks(decimate_50k(raw_map[b]), float(s0), b == ANCHOR) for b in buoys}
                ev = associate(pbr, buoys, tracks, c_svp, shift_last=0.0)
                dc = associate(pbr, buoys, tracks, c_svp, shift_last=DECOY_SHIFT_S)
                events.extend(ev)
                decoy_events.extend(dc)
            except BaseException as e:  # noqa: BLE001
                proc_err.append(e)

        for idx, (s0, s1) in enumerate(spans):
            raw_map = fetch_chunk(s0, s1)
            if prev_thread is not None:
                prev_thread.join()
                if proc_err:
                    raise proc_err[0]
            prev_thread = threading.Thread(target=process_chunk, args=(s0, raw_map))
            prev_thread.start()
            print(f"  [{spec['date']}] fetched {idx+1}/{len(spans)} [{s0}..{s1}s] total_MB={reader.bytes_fetched/1e6:.1f}", flush=True)
        if prev_thread is not None:
            prev_thread.join()
            if proc_err:
                raise proc_err[0]

    reader.close()
    events.sort(key=lambda x: x["t"])
    decoy_events.sort(key=lambda x: x["t"])
    # Drop any event inside emission mask
    events = [e for e in events if not any(w[0] <= e["t"] <= w[1] for w in em_windows)]
    decoy_events = [e for e in decoy_events if not any(w[0] <= e["t"] <= w[1] for w in em_windows)]
    elapsed = time.time() - t_start
    print(
        f"DONE {spec['date']} ({spec['role']}, {len(buoys)} buoys, c={c_svp:.2f}): "
        f"events={len(events)} decoy={len(decoy_events)} in {elapsed:.1f}s ({reader.bytes_fetched/1e6:.1f} MB)",
        flush=True,
    )
    return {
        "role": spec["role"], "date": spec["date"], "tier": spec["tier"],
        "file": fn, "sha256_manifest": manifest.get(fn, ""),
        "s0": s0_all, "s1": s1_all, "buoys": buoys, "c_svp": c_svp,
        "em_windows": em_windows, "bytes_fetched": reader.bytes_fetched,
        "elapsed_s": round(elapsed, 1),
        "events": events, "decoy_events": decoy_events,
    }


def classify_slow_clicks(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not events:
        return []
    ts = np.array([e["t"] for e in events], dtype=np.float64)
    azs = np.array([e["az"] for e in events], dtype=np.float64)
    amps = np.array([e["amp"] for e in events], dtype=np.float64)
    out = []
    for i, e in enumerate(events):
        if not (1800.0 <= e["f_pk"] <= 5500.0):
            continue
        if e["f_c"] < 0.55 or e["f_vl"] > 0.25 or e["f_vh"] > 0.15:
            continue
        if e["dur25"] > 18 or e["pk_pre"] < 8.0:
            continue
        t = e["t"]
        # Multipath echo veto: reject if preceded within [t - 0.30, t - 0.02] by
        # a comparable/louder clang-band arrival (f_c >= 0.50, amp >= 0.7 * amp_i)
        # or any same-azimuth click (|daz| <= 15 deg).
        # Avoids falsely vetoing real slow clicks when an unrelated whale clicks nearby.
        lo_e = int(np.searchsorted(ts, t - 0.30))
        hi_e = int(np.searchsorted(ts, t - 0.02))
        if any(
            (events[j]["f_c"] >= 0.50 and amps[j] >= 0.7 * amps[i])
            or adiff(azs[j], e["az"]) <= 15.0
            for j in range(lo_e, hi_e)
        ):
            continue
        # Regular-neighbor veto: no comparable-amplitude same-az click within +/- 2.2 s
        lo_n = int(np.searchsorted(ts, t - 2.2))
        hi_n = int(np.searchsorted(ts, t + 2.2))
        blocked = False
        for j in range(lo_n, hi_n):
            if j == i:
                continue
            if adiff(azs[j], e["az"]) <= 5.0 and amps[j] >= 0.4 * amps[i]:
                blocked = True
                break
        if not blocked:
            out.append(e)
    return out


def build_slow_bouts(slow_clicks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    bouts_raw: list[list[dict[str, Any]]] = []
    for e in slow_clicks:
        placed = False
        for b in bouts_raw:
            dt_s = e["t"] - b[-1]["t"]
            if 2.8 <= dt_s <= 12.0 and adiff(e["az"], b[-1]["az"]) <= 5.0:
                b.append(e)
                placed = True
                break
        if not placed:
            bouts_raw.append([e])
    bouts = []
    for b in bouts_raw:
        if len(b) >= 2:
            bouts.append({
                "t0": b[0]["t"], "t1": b[1]["t"], "t_end": b[-1]["t"],
                "n_clicks": len(b),
                "az": float(np.median([x["az"] for x in b])),
                "med_ici": float(np.median(np.diff([x["t"] for x in b]))),
                "snr": float(np.median([x["snr"] for x in b])),
                "f_c": float(np.median([x["f_c"] for x in b])),
                "f_pk": float(np.median([x["f_pk"] for x in b])),
                "clicks": [x["t"] for x in b],
            })
    return bouts


def build_reg_onsets(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Regular-click burst onsets (acoustic-distinction control)."""
    ts = np.array([e["t"] for e in events], dtype=np.float64)
    azs = np.array([e["az"] for e in events], dtype=np.float64)
    reg_ev = [e for e in events if e["f_vh"] > 0.15 or e["f_pk"] > 5500.0]
    chains: list[list[dict[str, Any]]] = []
    for e in reg_ev:
        best_i, best_d = None, 4.0
        for ci, ch in enumerate(chains):
            dt_s = e["t"] - ch[-1]["t"]
            if 0.25 <= dt_s <= 2.2:
                d = adiff(e["az"], ch[-1]["az"])
                if d < best_d:
                    best_d, best_i = d, ci
        if best_i is None:
            chains.append([e])
        else:
            chains[best_i].append(e)
    onsets = []
    for ch in chains:
        if len(ch) < 4:
            continue
        t0 = ch[0]["t"]
        az0 = float(np.median([x["az"] for x in ch[:4]]))
        # Require >= 20 s preceding silence at that azimuth (all localized clicks)
        lo = int(np.searchsorted(ts, t0 - 20.0))
        hi = int(np.searchsorted(ts, t0 - 0.01))
        if any(adiff(azs[j], az0) <= 6.0 for j in range(lo, hi)):
            continue
        onsets.append({"t0": t0, "t1": ch[1]["t"], "t_end": ch[-1]["t"], "az": az0, "n_clicks": len(ch)})
    return onsets


def window_clear(t_lo: float, t_hi: float, s0: float, s1: float, em_windows: list[list[float]]) -> bool:
    if t_lo < s0 or t_hi > s1:
        return False
    return not any(max(t_lo, w[0]) < min(t_hi, w[1]) for w in em_windows)


def active_b_recipients(
    events: list[dict[str, Any]],
    ts: np.ndarray,
    t_q: float,
    caller_az: float | None,
    s0: float,
    s1: float,
    em_windows: list[list[float]],
    check_lo: float | None = None,
) -> list[dict[str, Any]]:
    lo_bound = t_q - 20.0 if check_lo is None else min(t_q - 20.0, check_lo)
    if not window_clear(lo_bound, t_q + 20.0, s0, s1, em_windows):
        return []
    lo = int(np.searchsorted(ts, t_q - 20.0))
    hi = int(np.searchsorted(ts, t_q, side="right"))
    pre = events[lo:hi]
    if len(pre) < 4:
        return []
    # Cluster pre-cue clicks strictly causal (<= t_q)
    clusters: list[list[dict[str, Any]]] = []
    for e in pre:
        best_i, best_d = None, 4.0
        for ci, cl in enumerate(clusters):
            if e["t"] - cl[-1]["t"] <= 4.5:
                d = adiff(e["az"], cl[-1]["az"])
                if d < best_d:
                    best_d, best_i = d, ci
        if best_i is None:
            clusters.append([e])
        else:
            clusters[best_i].append(e)

    # Post-cue slice (only used to measure outcome after az_B_pre is frozen)
    p_lo = int(np.searchsorted(ts, t_q, side="right"))
    p_hi = int(np.searchsorted(ts, t_q + 20.0, side="right"))
    post_all = events[p_lo:p_hi]

    out = []
    for cl in clusters:
        if len(cl) < 4:
            continue
        t_last = cl[-1]["t"]
        if t_q - t_last > 5.0:
            continue
        az_b = float(np.median([x["az"] for x in cl]))
        if caller_az is not None and adiff(az_b, caller_az) < 15.0:
            continue
        pre_ts = np.array([x["t"] for x in cl], dtype=np.float64)
        icis = np.diff(pre_ts)
        reg_icis = icis[(icis >= 0.25) & (icis <= 2.2)]
        med_ici = float(np.median(reg_icis)) if len(reg_icis) else 2.2
        r_pre20 = len(cl) / 20.0
        n_first10 = int(np.sum(pre_ts < t_q - 10.0))
        n_last10 = len(cl) - n_first10
        r_pre10 = n_last10 / 10.0
        r_diff = r_pre10 - n_first10 / 10.0
        post_cl = [x for x in post_all if adiff(x["az"], az_b) <= 6.0]
        r_post = len(post_cl) / 20.0
        # Azimuth drift rate (secondary)
        az_rate_pre = 0.0
        if pre_ts[-1] - pre_ts[0] >= 3.0:
            az_u = np.unwrap(np.radians([x["az"] for x in cl]))
            az_rate_pre = abs(float(np.degrees(np.polyfit(pre_ts - t_q, az_u, 1)[0])))
        az_rate_post = float("nan")
        if len(post_cl) >= 3 and post_cl[-1]["t"] - post_cl[0]["t"] >= 3.0:
            pts = np.array([x["t"] for x in post_cl], dtype=np.float64)
            azu = np.unwrap(np.radians([x["az"] for x in post_cl]))
            az_rate_post = abs(float(np.degrees(np.polyfit(pts - t_q, azu, 1)[0])))

        out.append({
            "t_q": round(t_q, 4), "az_b": round(az_b, 3),
            "r_pre20": round(r_pre20, 5), "r_pre10": round(r_pre10, 5),
            "r_diff": round(r_diff, 5), "med_ici": round(med_ici, 5),
            "t_since_last": round(t_q - t_last, 4),
            "log_snr_pre": round(float(math.log1p(np.median([x["snr"] for x in cl]))), 5),
            "fL_pre": round(float(np.median([x["fL"] for x in cl])), 5),
            "r_post": round(r_post, 5), "n_post": len(post_cl),
            "stop_20s": 1 if len(post_cl) == 0 else 0,
            "az_rate_pre": round(az_rate_pre, 5),
            "az_rate_post": round(az_rate_post, 5) if math.isfinite(az_rate_post) else "",
        })
    return out


def collect_rows_for_file(rec: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    events = rec["events"]
    ts = np.array([e["t"] for e in events], dtype=np.float64)
    slow = classify_slow_clicks(events)
    bouts = build_slow_bouts(slow)
    decoy_slow = classify_slow_clicks(rec["decoy_events"])
    decoy_bouts = build_slow_bouts(decoy_slow)
    reg_onsets = build_reg_onsets(events)
    s0, s1, em = float(rec["s0"]), float(rec["s1"]), rec["em_windows"]

    def apply_cooldown(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
        kept: list[dict[str, Any]] = []
        for row in sorted(candidates, key=lambda x: x["t_q"]):
            if any(row["t_q"] - k["t_q"] < 20.0 and adiff(row["az_b"], k["az_b"]) <= 10.0 for k in kept):
                continue
            kept.append(row)
        return kept

    # Primary cue rows: t_issue = t1 + 0.5
    slow_ts = np.array([e["t"] for e in slow], dtype=np.float64)
    cue_raw = []
    cue_t0_raw = []
    future_raw = []
    for b in bouts:
        t_issue = b["t1"] + 0.5
        if not window_clear(b["t0"] - 20.0, t_issue + 20.0, s0, s1, em):
            continue
        for r in active_b_recipients(events, ts, t_issue, b["az"], s0, s1, em, check_lo=b["t0"] - 20.0):
            # Secondary slow-click reply check in [t0, t0 + 45] at az_b +/- 6 deg
            lo_s = int(np.searchsorted(slow_ts, b["t0"]))
            hi_s = int(np.searchsorted(slow_ts, b["t0"] + 45.0, side="right"))
            reply = 1 if any(adiff(slow[j]["az"], r["az_b"]) <= 6.0 for j in range(lo_s, hi_s)) else 0
            cue_raw.append({
                **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                "n_buoys": len(rec["buoys"]), "kind": "cue",
                "t0": round(b["t0"], 4), "az_a": round(b["az"], 3),
                "n_slow": b["n_clicks"], "med_slow_ici": round(b["med_ici"], 3),
                "slow_reply_45s": reply,
            })
        # Secondary t0-anchored
        for r in active_b_recipients(events, ts, b["t0"] + 0.5, b["az"], s0, s1, em):
            cue_t0_raw.append({
                **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                "n_buoys": len(rec["buoys"]), "kind": "cue_t0",
                "t0": round(b["t0"], 4), "az_a": round(b["az"], 3),
                "n_slow": b["n_clicks"], "med_slow_ici": round(b["med_ici"], 3),
                "slow_reply_45s": 0,
            })
        # Future-cue placebo: t_future = t0 - 30.0
        t_fut = b["t0"] - 30.0
        for r in active_b_recipients(events, ts, t_fut, b["az"], s0, s1, em):
            future_raw.append({
                **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                "n_buoys": len(rec["buoys"]), "kind": "future_placebo",
                "t0": round(b["t0"], 4), "az_a": round(b["az"], 3),
                "n_slow": b["n_clicks"], "med_slow_ici": round(b["med_ici"], 3),
                "slow_reply_45s": 0,
            })

    # Acoustic-distinction regular-onset control
    reg_raw = []
    for ro in reg_onsets:
        t_iss = ro["t1"] + 0.5
        if any(b["t0"] - 30.0 <= t_iss <= b["t_end"] + 30.0 for b in bouts):
            continue
        for r in active_b_recipients(events, ts, t_iss, ro["az"], s0, s1, em, check_lo=ro["t0"] - 20.0):
            reg_raw.append({
                **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                "n_buoys": len(rec["buoys"]), "kind": "reg_onset",
                "t0": round(ro["t0"], 4), "az_a": round(ro["az"], 3),
                "n_slow": ro["n_clicks"], "med_slow_ici": "",
                "slow_reply_45s": 0,
            })

    # Control 5 s grid (strictly >= 30 s from any slow bout)
    ctrl_raw = []
    g = s0 + 25.0
    while g <= s1 - 25.0:
        if not any(b["t0"] - 30.0 <= g <= b["t_end"] + 30.0 for b in bouts):
            for r in active_b_recipients(events, ts, g, None, s0, s1, em):
                ctrl_raw.append({
                    **r, "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
                    "n_buoys": len(rec["buoys"]), "kind": "ctrl",
                    "t0": "", "az_a": "", "n_slow": "", "med_slow_ici": "", "slow_reply_45s": 0,
                })
        g += 5.0

    rows = (
        apply_cooldown(cue_raw)
        + apply_cooldown(cue_t0_raw)
        + apply_cooldown(future_raw)
        + apply_cooldown(reg_raw)
        + apply_cooldown(ctrl_raw)
    )
    summary = {
        "date": rec["date"], "role": rec["role"], "tier": rec["tier"],
        "n_buoys": len(rec["buoys"]), "n_events": len(events),
        "n_decoy_events": len(rec["decoy_events"]),
        "n_slow_clicks": len(slow), "n_slow_bouts": len(bouts),
        "n_slow_bouts_ge3": sum(1 for b in bouts if b["n_clicks"] >= 3),
        "n_decoy_slow_clicks": len(decoy_slow), "n_decoy_slow_bouts": len(decoy_bouts),
        "n_reg_onsets": len(reg_onsets),
        "n_cue_pairs": sum(1 for r in rows if r["kind"] == "cue"),
        "n_ctrl_rows": sum(1 for r in rows if r["kind"] == "ctrl"),
        "n_future_rows": sum(1 for r in rows if r["kind"] == "future_placebo"),
        "n_reg_onset_rows": sum(1 for r in rows if r["kind"] == "reg_onset"),
        "bouts": [{"t0": b["t0"], "t1": b["t1"], "t_end": b["t_end"], "az": b["az"]} for b in bouts],
        "s0": s0, "s1": s1, "em_windows": em,
    }
    return rows, summary


FEATS = ["r_pre20", "r_pre10", "r_diff", "med_ici", "t_since_last", "log_snr_pre", "fL_pre"]


def feat_mat(rows: list[dict[str, Any]]) -> np.ndarray:
    return np.array([[float(r[k]) for k in FEATS] for r in rows], dtype=np.float64)


def fit_ridge(X: np.ndarray, y: np.ndarray, alpha: float = 1.0) -> tuple[np.ndarray, np.ndarray, np.ndarray, float]:
    mu = X.mean(axis=0)
    sd = np.where(X.std(axis=0) > 1e-9, X.std(axis=0), 1.0)
    Xs = (X - mu) / sd
    ym = float(y.mean())
    A = Xs.T @ Xs + alpha * np.eye(Xs.shape[1])
    w = np.linalg.solve(A, Xs.T @ (y - ym))
    return mu, sd, w, ym


def pred_ridge(model: tuple[np.ndarray, np.ndarray, np.ndarray, float], X: np.ndarray) -> np.ndarray:
    mu, sd, w, ym = model
    return np.clip(((X - mu) / sd) @ w + ym, 0.0, None)


def score_dataset(all_rows: list[dict[str, Any]], file_summaries: list[dict[str, Any]], recs_by_date: dict[str, dict[str, Any]] | None = None) -> dict[str, Any]:
    rows = [r for r in all_rows if r["role"] == "holdout"]
    dates = sorted({r["date"] for r in rows if r["kind"] == "ctrl"} | {s["date"] for s in file_summaries if s["role"] == "holdout"})
    ctrls = [r for r in rows if r["kind"] == "ctrl"]
    cues = [r for r in rows if r["kind"] == "cue"]

    # LODO ridge predictions on ALL holdout rows (trained strictly on other dates' ctrl rows)
    preds: dict[tuple[str, str, float, float], float] = {}
    for d in dates:
        tr = [r for r in ctrls if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        if not tr or not te:
            continue
        model = fit_ridge(feat_mat(tr), np.array([r["r_post"] for r in tr], dtype=np.float64), alpha=1.0)
        yp = pred_ridge(model, feat_mat(te))
        for r, p in zip(te, yp):
            preds[(r["date"], r["kind"], float(r["t_q"]), float(r["az_b"]))] = float(p)

    def resid(r: dict[str, Any]) -> float:
        return float(r["r_post"]) - preds[(r["date"], r["kind"], float(r["t_q"]), float(r["az_b"]))]

    def matched_ctrl_res(sub_rows: list[dict[str, Any]], date: str) -> float:
        dc = [r for r in ctrls if r["date"] == date]
        if not dc:
            return 0.0
        mc = np.array([[r["r_pre20"], r["t_since_last"], r["log_snr_pre"]] for r in dc], dtype=np.float64)
        mu = mc.mean(axis=0)
        sd = np.where(mc.std(axis=0) > 1e-9, mc.std(axis=0), 1.0)
        mcs = (mc - mu) / sd
        rc = np.array([resid(r) for r in dc], dtype=np.float64)
        vals = []
        for q in sub_rows:
            qv = (np.array([q["r_pre20"], q["t_since_last"], q["log_snr_pre"]], dtype=np.float64) - mu) / sd
            dists = np.linalg.norm(mcs - qv, axis=1)
            k = min(5, len(dc))
            nn = np.argsort(dists)[:k]
            vals.append(float(np.mean(rc[nn])))
        return float(np.mean(vals))

    # Per-date summary for primary cue, future_placebo, reg_onset, cue_t0
    def eval_kind(kind: str, extra_filter=None) -> dict[str, Any]:
        sub = [r for r in rows if r["kind"] == kind and (extra_filter is None or extra_filter(r))]
        elig_dates = sorted({r["date"] for r in sub})
        per_date = {}
        diffs = []
        cue_means = []
        ctrl_means = []
        mse_h_list, mse_c_list = [], []
        for d in elig_dates:
            ds = [r for r in sub if r["date"] == d]
            c_res = float(np.mean([resid(r) for r in ds]))
            k_res = matched_ctrl_res(ds, d)
            diffs.append(c_res - k_res)
            cue_means.append(c_res)
            ctrl_means.append(k_res)
            # LODO constant cue shift delta trained on other dates' cue residuals
            others_cue = [r for r in sub if r["date"] != d]
            delta_tr = float(np.mean([resid(r) for r in others_cue])) if others_cue else 0.0
            mse_h = float(np.mean([resid(r) ** 2 for r in ds]))
            mse_c = float(np.mean([(resid(r) - delta_tr) ** 2 for r in ds]))
            mse_h_list.append(mse_h)
            mse_c_list.append(mse_c)
            per_date[d] = {
                "n": len(ds), "cue_res": round(c_res, 5), "ctrl_res": round(k_res, 5),
                "diff": round(c_res - k_res, 5),
                "mse_hist": round(mse_h, 6), "mse_cue": round(mse_c, 6),
                "persist_mae": round(float(np.mean([abs(r["r_post"] - r["r_pre20"]) for r in ds])), 5),
                "hist_mae": round(float(np.mean([abs(resid(r)) for r in ds])), 5),
                "stop_frac": round(float(np.mean([r["stop_20s"] for r in ds])), 4),
            }
        delta_rate = float(np.mean(diffs)) if diffs else float("nan")
        delta_mse = float(np.mean(np.array(mse_h_list) - np.array(mse_c_list))) if mse_h_list else float("nan")
        lodo_drops = [float(np.mean([v for j, v in enumerate(diffs) if j != i])) for i in range(len(diffs))] if len(diffs) > 1 else []
        return {
            "n_pairs": len(sub), "n_dates": len(elig_dates),
            "delta_rate": round(delta_rate, 6) if math.isfinite(delta_rate) else None,
            "cue_res_mean": round(float(np.mean(cue_means)), 6) if cue_means else None,
            "ctrl_res_mean": round(float(np.mean(ctrl_means)), 6) if ctrl_means else None,
            "delta_mse": round(delta_mse, 6) if math.isfinite(delta_mse) else None,
            "frac_neg_dates": round(float(np.mean([x < 0 for x in diffs])), 4) if diffs else None,
            "lodo_drop_min": round(min(lodo_drops), 6) if lodo_drops else None,
            "lodo_drop_max": round(max(lodo_drops), 6) if lodo_drops else None,
            "per_date": per_date,
        }

    prim = eval_kind("cue")
    fut = eval_kind("future_placebo")
    reg_o = eval_kind("reg_onset")
    t0_k = eval_kind("cue_t0")
    four_b = eval_kind("cue", lambda r: int(r["n_buoys"]) >= 4)
    ge3 = eval_kind("cue", lambda r: int(r["n_slow"]) >= 3)

    # Secondary endpoints summary
    sec = {
        "cue_stop_20s_rate": round(float(np.mean([r["stop_20s"] for r in cues])), 4) if cues else None,
        "ctrl_stop_20s_rate": round(float(np.mean([r["stop_20s"] for r in ctrls])), 4) if ctrls else None,
        "cue_slow_reply_45s": round(float(np.mean([r["slow_reply_45s"] for r in cues])), 4) if cues else None,
        "cue_slow_reply_count": sum(int(r["slow_reply_45s"]) for r in cues),
        "cue_az_rate_delta": None,
        "cue_az_rate_n": 0,
    }
    az_deltas = [float(r["az_rate_post"]) - float(r["az_rate_pre"]) for r in cues if r["az_rate_post"] != ""]
    if az_deltas:
        sec["cue_az_rate_delta"] = round(float(np.mean(az_deltas)), 4)
        sec["cue_az_rate_n"] = len(az_deltas)

    # Decoy check totals on holdout
    ho_sum = [s for s in file_summaries if s["role"] == "holdout"]
    tot_bouts = sum(s["n_slow_bouts"] for s in ho_sum)
    tot_decoy_bouts = sum(s["n_decoy_slow_bouts"] for s in ho_sum)
    decoy_ratio = (tot_decoy_bouts / tot_bouts) if tot_bouts > 0 else 0.0

    # Within-recording circular shift null (999 shifts, seed 20261222, min shift 45 s)
    # Uses the extracted ctrl pool's exact timestamps/residuals per date for fast deterministic replay!
    rng = np.random.default_rng(20261222)
    sim_diffs = []
    if recs_by_date is not None:
        # Full re-scoring against raw events (exact plan)
        date_models = {}
        for d in dates:
            tr = [r for r in ctrls if r["date"] != d]
            if tr:
                date_models[d] = fit_ridge(feat_mat(tr), np.array([r["r_post"] for r in tr], dtype=np.float64), alpha=1.0)
        ev_ts_by_date = {d: np.array([e["t"] for e in recs_by_date[d]["events"]], dtype=np.float64) for d in dates if d in recs_by_date}
        ctrl_res_by_date = {d: np.array([resid(r) for r in ctrls if r["date"] == d], dtype=np.float64) for d in dates}
        ctrl_mean_by_date = {d: float(np.mean(ctrl_res_by_date[d])) if len(ctrl_res_by_date[d]) else 0.0 for d in dates}
        bouts_by_date = {s["date"]: s for s in ho_sum}
        for _ in range(999):
            dvals = []
            for d in dates:
                sm = bouts_by_date.get(d)
                if not sm or not sm["bouts"] or d not in date_models or d not in ev_ts_by_date:
                    continue
                span = sm["s1"] - sm["s0"]
                if span < 120:
                    continue
                sh = float(rng.uniform(45.0, span - 45.0))
                ev = recs_by_date[d]["events"]
                ts_d = ev_ts_by_date[d]
                rows_s = []
                for b in sm["bouts"]:
                    t_iss = sm["s0"] + ((b["t1"] + 0.5 - sm["s0"] + sh) % span)
                    t0_s = sm["s0"] + ((b["t0"] - sm["s0"] + sh) % span)
                    if not window_clear(t_iss - 20.0, t_iss + 20.0, sm["s0"], sm["s1"], sm["em_windows"]):
                        continue
                    rows_s.extend(active_b_recipients(ev, ts_d, t_iss, b["az"], sm["s0"], sm["s1"], sm["em_windows"]))
                if rows_s:
                    # Cooldown
                    kept = []
                    for row in sorted(rows_s, key=lambda x: x["t_q"]):
                        if not any(row["t_q"] - k["t_q"] < 20.0 and adiff(row["az_b"], k["az_b"]) <= 10.0 for k in kept):
                            kept.append(row)
                    yp = pred_ridge(date_models[d], feat_mat(kept))
                    yr = np.array([r["r_post"] for r in kept], dtype=np.float64) - yp
                    dvals.append(float(np.mean(yr)) - ctrl_mean_by_date[d])
            if dvals:
                sim_diffs.append(float(np.mean(dvals)))
    obs_dr = prim["delta_rate"]
    p_shift = None
    if sim_diffs and obs_dr is not None:
        sim_arr = np.asarray(sim_diffs, dtype=np.float64)
        p_shift = round(float((1 + np.sum(sim_arr <= obs_dr)) / (1 + len(sim_arr))), 4)

    # Synthetic planted-effect power calibration (200 replicates per effect size).
    # Threshold p05 is calibrated on the pure control-pool null (eff = 0.0) so a
    # genuine large cue effect cannot inflate the shift tail and mask power.
    power = {}
    if cues:
        rng_p = np.random.default_rng(7777)
        elig_dates = sorted({r["date"] for r in cues})
        date_cues = {d: [r for r in cues if r["date"] == d] for d in elig_dates}
        date_ctrl_res = {d: np.array([resid(r) for r in ctrls if r["date"] == d], dtype=np.float64) for d in elig_dates}
        def draw_eff(eff: float) -> tuple[list[float], list[float]]:
            drs, dms = [], []
            for _ in range(200):
                diffs_p = []
                mh_p, mc_p = [], []
                date_means_p = []
                for d in elig_dates:
                    pool = date_ctrl_res[d]
                    if len(pool) == 0:
                        continue
                    n_d = len(date_cues[d])
                    draw_res = rng_p.choice(pool, size=n_d, replace=True)
                    base_pred = np.array([preds[(r["date"], "cue", float(r["t_q"]), float(r["az_b"]))] for r in date_cues[d]])
                    y_real = np.clip(base_pred + draw_res + eff, 0.0, None)
                    r_sim = y_real - base_pred
                    diffs_p.append(float(np.mean(r_sim)) - float(np.mean(pool)))
                    date_means_p.append(r_sim)
                if len(diffs_p) < 2:
                    continue
                dr_p = float(np.mean(diffs_p))
                for i in range(len(date_means_p)):
                    others_m = float(np.mean(np.concatenate([date_means_p[j] for j in range(len(date_means_p)) if j != i])))
                    mh_p.append(float(np.mean(date_means_p[i] ** 2)))
                    mc_p.append(float(np.mean((date_means_p[i] - others_m) ** 2)))
                drs.append(dr_p)
                dms.append(float(np.mean(np.array(mh_p) - np.array(mc_p))))
            return drs, dms
        null_drs, null_dms = draw_eff(0.0)
        if null_drs:
            p95_thr = float(np.percentile(null_drs, 5.0))
            power["+0.00"] = round(float(np.mean([(dr <= -0.05 and dm > 0.0 and dr <= p95_thr) for dr, dm in zip(null_drs, null_dms)])), 3)
            for eff in (-0.10, -0.20, -0.30):
                drs_e, dms_e = draw_eff(eff)
                power[f"{eff:+.2f}"] = round(float(np.mean([(dr <= -0.05 and dm > 0.0 and dr <= p95_thr) for dr, dm in zip(drs_e, dms_e)])), 3) if drs_e else 0.0

    # Determine frozen verdict
    pw20 = power.get("-0.20", 0.0)
    support_ok = (prim["n_pairs"] >= 20) and (prim["n_dates"] >= 4) and (pw20 >= 0.70)
    gates = {
        "support_ge20_pairs": prim["n_pairs"] >= 20,
        "support_ge4_dates": prim["n_dates"] >= 4,
        "power_ge70_at_m020": pw20 >= 0.70,
        "g1_delta_rate_le_m005": (obs_dr is not None and obs_dr <= -0.05),
        "g2_delta_mse_gt_0": (prim["delta_mse"] is not None and prim["delta_mse"] > 0.0),
        "g3_p_shift_lt_005": (p_shift is not None and p_shift < 0.05),
        "g4_lodo_and_75pct_dates": (
            prim["lodo_drop_max"] is not None and prim["lodo_drop_max"] < 0.0
            and prim["frac_neg_dates"] is not None and prim["frac_neg_dates"] >= 0.75
        ),
        "g5_beats_future_placebo": (
            obs_dr is not None and (
                fut["delta_rate"] is None
                or (obs_dr < fut["delta_rate"] and (fut["delta_rate"] >= 0.0 or abs(fut["delta_rate"]) < 0.5 * abs(obs_dr)))
            )
        ),
        "g6_beats_reg_onset": (
            obs_dr is not None and (reg_o["delta_rate"] is None or obs_dr < reg_o["delta_rate"])
        ),
        "g7_decoy_le_10pct": decoy_ratio <= 0.10,
    }
    if not support_ok:
        verdict = "INCONCLUSIVE_UNDERPOWERED"
    elif all(gates[k] for k in gates if k.startswith("g")):
        verdict = "SUPPORTED"
    else:
        verdict = "FAILED_RETIRE"

    return {
        "verdict": verdict,
        "gates": gates,
        "primary": prim,
        "p_shift_999": p_shift,
        "shift_summary": {
            "n_sims": len(sim_diffs),
            "median": round(float(np.median(sim_diffs)), 6) if sim_diffs else None,
            "p05": round(float(np.percentile(sim_diffs, 5.0)), 6) if sim_diffs else None,
            "p95": round(float(np.percentile(sim_diffs, 95.0)), 6) if sim_diffs else None,
        },
        "power_calibration": power,
        "future_placebo": fut,
        "reg_onset_control": reg_o,
        "cue_t0_sensitivity": t0_k,
        "four_buoy_only": four_b,
        "ge3_slow_clicks": ge3,
        "secondary": sec,
        "decoy": {
            "holdout_slow_bouts": tot_bouts,
            "holdout_decoy_bouts": tot_decoy_bouts,
            "ratio": round(decoy_ratio, 4),
        },
        "files": file_summaries,
    }


ROW_COLS = [
    "role", "date", "tier", "n_buoys", "kind", "t_q", "t0", "az_a", "az_b",
    "n_slow", "med_slow_ici", "r_pre20", "r_pre10", "r_diff", "med_ici",
    "t_since_last", "log_snr_pre", "fL_pre", "r_post", "n_post", "stop_20s",
    "slow_reply_45s", "az_rate_pre", "az_rate_post",
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["extract", "score"], required=True)
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--manifest", type=Path, default=Path("experiments/male-slow-clicks-archives.sha256"))
    ap.add_argument("--events", type=Path, default=None)
    ap.add_argument("--rows-out", type=Path, default=Path("experiments/male-slow-clicks-rows.tsv"))
    ap.add_argument("--report-out", type=Path, default=None)
    args = ap.parse_args()

    if args.mode == "extract":
        assert args.out_dir is not None
        args.out_dir.mkdir(parents=True, exist_ok=True)
        manifest = load_sha256_manifest(args.manifest)
        recs = []
        for spec in SPECS:
            out_file = args.out_dir / f"ev_{spec['date']}.json"
            if out_file.exists():
                print(f"Skipping cached {out_file.name}", flush=True)
                recs.append(json.loads(out_file.read_text(encoding="utf-8")))
                continue
            rec = extract_one(spec, manifest)
            out_file.write_text(json.dumps(rec), encoding="utf-8")
            recs.append(rec)
        bundle = args.out_dir / "events.json"
        bundle.write_text(json.dumps({"records": recs}), encoding="utf-8")
        print(f"Wrote {bundle} ({bundle.stat().st_size/1e6:.2f} MB)", flush=True)
        return

    assert args.events is not None
    raw = json.loads(args.events.read_text(encoding="utf-8"))
    recs = raw["records"]
    all_rows: list[dict[str, Any]] = []
    summaries: list[dict[str, Any]] = []
    recs_by_date: dict[str, dict[str, Any]] = {}
    for rec in recs:
        rows, sm = collect_rows_for_file(rec)
        all_rows.extend(rows)
        summaries.append(sm)
        if rec["role"] == "holdout":
            recs_by_date[rec["date"]] = rec

    args.rows_out.parent.mkdir(parents=True, exist_ok=True)
    with args.rows_out.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ROW_COLS, delimiter="\t", extrasaction="ignore")
        w.writeheader()
        for r in all_rows:
            w.writerow(r)

    report = score_dataset(all_rows, summaries, recs_by_date=recs_by_date)
    txt = json.dumps(report, indent=2)
    if args.report_out is not None:
        args.report_out.write_text(txt + "\n", encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
