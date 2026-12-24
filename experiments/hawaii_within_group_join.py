#!/usr/bin/env python3
"""Pure-stdlib scorer for Hawaii within-group onset joining and lead-placebo test.

Implements experiments/hawaii-within-group-join-plan.md (frozen before leg 2-5c IPI
extraction or any pair-lag / lead-placebo scoring). Zero third-party Python dependencies.
Audio IPI extraction uses ctypes + system libsndfile.so.1 to seek directly to coda click
windows in the 64 SHA-256-verified NOAA HICEAS 2017 6-channel FLAC files.

Usage:
  python3 -I experiments/hawaii_within_group_join.py --selftest
  python3 -I experiments/hawaii_within_group_join.py --extract-ipi "$D/S08_FLAC" --out experiments/hawaii-within-group-ipis.csv
  python3 -I experiments/hawaii_within_group_join.py --ipi-csv experiments/hawaii-within-group-ipis.csv [--shifts 2000]
"""

import argparse
import csv
import ctypes
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "hawaii-within-group-join.sha256"
CODAS_CSV = HERE / "far-groups-codas.csv"
SHIP_CSV = HERE / "far-groups-ship.csv"

# Array & #1090 constants (matching experiments/far-groups-plan.md)
ARM_M = 36.56
SOUND_M_PER_MS = 1.538
CABLE_M = (350.31, 386.87)
CLEAN_STRAY = 8
END_MS = 0.4
KEPT_FACTOR = 0.938
KEPT_SE = 0.024
TAG_BENCHMARK = 1.424727
TAG_BENCHMARK_LOG_SE = 0.072317

LEGS = {
    "1": (37.6, 44.2, -1),
    "2": (46.0, 51.0, -1),
    "3": (52.0, 56.0, -1),
    "4": (59.0, 68.0, 1),
    "5a": (86.0, 96.0, -1),
    "5b": (96.0, 106.0, -1),
    "5c": (106.0, 117.0, -1),
}
LEG_ORDER = ("1", "2", "3", "4", "5a", "5b", "5c")
GROUPS = {
    "A": {"1": (239, 256), "2": (235, 247), "3": (238, 248), "4": (227, 234), "5a": (223, 231), "5b": (217, 228), "5c": (206, 211)},
    "C": {"1": (207, 210), "2": (204, 208), "3": (201, 203), "4": (199, 203), "5a": (199, 206), "5b": (195, 200)},
    "D": {"1": (264, 270), "2": (259, 264), "4": (252, 259), "5a": (241, 245), "5c": (232, 235)},
}

# Frozen acoustic / pairing / statistical constants
IPI_Z34_MIN = 3.5
IPI_ZCH_MIN = 2.5
IPI_CH_AGREE_MS = 0.20
IPI_DIFF_MIN_MS = 0.25
IPI_BRG_NO_CONFLICT_MS = 0.15
BRG_DIFF_MIN_DEG = 1.5
DELAY_DIFF_MIN_MS = 0.40
SPLIT_DELAY_MS = 0.20
SPLIT_DT_S = 0.05
SHARED_CLICK_MS = 2.0
ECHO_ICI_MS = 10.0
ECHO_DT_S = 2.0
NEAR_05 = (0.05, 1.00)
NEAR_15 = (0.15, 1.00)
LOCAL_WIN = (3.00, 10.00)
BLOCK_S = 120.0
TRACK_BRG_DEG = 1.2
TRACK_IPI_MS = 0.20
TRACK_MIN_CODAS = 4
COX_CAP_S = 60.0
LEVEL_DIFF_MIN_DB = 3.0
SEED = 20261222


# ---------------------------------------------------------------------------
# Manifest & pure-stdlib ship / array geometry
# ---------------------------------------------------------------------------


def load_manifest():
    entries = {}
    for line in MANIFEST.read_text().splitlines():
        line = line.strip()
        if not line:
            continue
        sha, rel = line.split(maxsplit=1)
        entries[rel] = sha
    return entries


def verify_sha256(path, expected):
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    got = h.hexdigest()
    if got != expected:
        raise SystemExit(f"SHA-256 mismatch for {path}: expected {expected}, got {got}")
    return got


def wrap_deg(d):
    return (d + 180.0) % 360.0 - 180.0


def interp1(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    frac = (x - xs[lo]) / (xs[hi] - xs[lo])
    return ys[lo] + frac * (ys[hi] - ys[lo])


class TowedArray:
    """Pure-stdlib reproduction of #1090's SAMOS ship-track and towed-array heading model."""

    def __init__(self, ship_path):
        rows = list(csv.DictReader(ship_path.open(newline="")))
        mins = [float(r["minute"]) for r in rows]
        spd = [float(r["speed_ms"]) for r in rows]
        crs = [math.radians(float(r["course"])) for r in rows]
        hdg = [math.radians(float(r["heading"])) for r in rows]

        uh = [hdg[0]]
        for h in hdg[1:]:
            d = (h - uh[-1] + math.pi) % (2.0 * math.pi) - math.pi
            uh.append(uh[-1] + d)
        grad = [uh[1] - uh[0]] + [(uh[i + 1] - uh[i - 1]) / 2.0 for i in range(1, len(uh) - 1)] + [uh[-1] - uh[-2]]
        gx = [s * math.sin(c) for s, c in zip(spd, crs)]
        gy = [s * math.cos(c) for s, c in zip(spd, crs)]

        use = [i for i in range(len(mins)) if 0.0 <= mins[i] < 125.0 and abs(grad[i]) <= math.radians(4.0)]
        sx = [math.cos(hdg[i]) for i in use]
        sy = [-math.sin(hdg[i]) for i in use]
        acr = [gx[i] * math.cos(hdg[i]) - gy[i] * math.sin(hdg[i]) for i in use]
        w = [1.0] * len(use)
        cx, cy = 0.0, 0.0
        for _ in range(25):
            a00 = sum(wi * xi * xi for wi, xi in zip(w, sx))
            a01 = sum(wi * xi * yi for wi, xi, yi in zip(w, sx, sy))
            a11 = sum(wi * yi * yi for wi, yi in zip(w, sy))
            b0 = sum(wi * xi * ai for wi, xi, ai in zip(w, sx, acr))
            b1 = sum(wi * yi * ai for wi, yi, ai in zip(w, sy, acr))
            det = a00 * a11 - a01 * a01
            cx = (a11 * b0 - a01 * b1) / det
            cy = (-a01 * b0 + a00 * b1) / det
            w = [1.0 / math.sqrt(1.0 + ((ai - (xi * cx + yi * cy)) / 0.15) ** 2) for xi, yi, ai in zip(sx, sy, acr)]
        self.current = (cx, cy)

        xs_half = [m + 0.5 for m in mins]
        self.T = []
        t = mins[0]
        while t < mins[-1] - 1e-9:
            self.T.append(t)
            t += 1.0 / 30.0
        px, py, arc = [0.0], [0.0], [0.0]
        for tk in self.T:
            wx = interp1(tk, xs_half, gx) - cx
            wy = interp1(tk, xs_half, gy) - cy
            px.append(px[-1] + wx * 2.0)
            py.append(py[-1] + wy * 2.0)
            arc.append(arc[-1] + math.hypot(wx * 2.0, wy * 2.0))
        self.Px, self.Py, self.arc = px[1:], py[1:], arc[:-1]

    def heading_at(self, minute):
        s = interp1(minute, self.T, self.arc)
        fx = interp1(s - CABLE_M[0], self.arc, self.Px)
        fy = interp1(s - CABLE_M[0], self.arc, self.Py)
        rx = interp1(s - CABLE_M[1], self.arc, self.Px)
        ry = interp1(s - CABLE_M[1], self.arc, self.Py)
        return math.degrees(math.atan2(fx - rx, fy - ry)) % 360.0

    def turning_at(self, minute):
        return abs(wrap_deg(self.heading_at(minute + 0.4) - self.heading_at(minute - 0.4))) / 0.8


def load_acd_codas(codas_path, array):
    """Return list of dicts for the 507 kept codas inside Groups A, C, and D across legs 1-5c."""
    raw = list(csv.DictReader(codas_path.open(newline="")))
    reach = max(abs(float(r["delay_ms"])) for r in raw)
    out = []
    for row_idx, r in enumerate(raw):
        if r["kind"] not in ("coda", "three"):
            continue
        stray = int(r["stray"])
        delay = float(r["delay_ms"])
        if stray > CLEAN_STRAY or abs(delay) >= reach - END_MS:
            continue
        start = float(r["start"])
        end = float(r["end"])
        m = start / 60.0
        ang = math.degrees(math.acos(max(-1.0, min(1.0, -delay * SOUND_M_PER_MS / ARM_M))))
        hdg = array.heading_at(m)
        matched = None
        for leg in LEG_ORDER:
            lo, hi, side = LEGS[leg]
            if lo <= m <= hi:
                brg = (hdg + side * ang) % 360.0
                for grp, glegs in GROUPS.items():
                    if leg in glegs:
                        blo, bhi = glegs[leg]
                        if blo <= brg <= bhi:
                            matched = (grp, leg, brg)
                            break
                break
        if matched is None:
            continue
        grp, leg, brg = matched
        gaps_ms = [float(x) for x in r["gaps_ms"].split()] if r["gaps_ms"].strip() else []
        click_times = [start]
        for g in gaps_ms:
            click_times.append(click_times[-1] + g / 1000.0)
        out.append({
            "row_idx": row_idx,
            "start": start,
            "end": end,
            "clicks": int(r["clicks"]),
            "delay_ms": delay,
            "level_db": float(r["level_db"]),
            "kind": r["kind"],
            "stray": stray,
            "gaps_ms": gaps_ms,
            "click_times": click_times,
            "group": grp,
            "leg": leg,
            "bearing": brg,
            "angle": ang,
            "heading": hdg,
            "ipi_34": None,
            "z_34": 0.0,
            "ipi_ch3": None,
            "z_ch3": 0.0,
            "ipi_ch4": None,
            "z_ch4": 0.0,
            "ipi_ch2": None,
            "z_ch2": 0.0,
            "reliable": False,
        })
    return out


# ---------------------------------------------------------------------------
# Pure-stdlib DSP + libsndfile.so.1 per-coda IPI extraction
# ---------------------------------------------------------------------------


class SF_INFO(ctypes.Structure):
    _fields_ = [
        ("frames", ctypes.c_int64),
        ("samplerate", ctypes.c_int),
        ("channels", ctypes.c_int),
        ("format", ctypes.c_int),
        ("sections", ctypes.c_int),
        ("seekable", ctypes.c_int),
    ]


def _biquad_hp(fc, fs, q=0.7071067811865476):
    w0 = 2.0 * math.pi * fc / fs
    c, a = math.cos(w0), math.sin(w0) / (2.0 * q)
    a0 = 1.0 + a
    return ((1.0 + c) / (2.0 * a0), -(1.0 + c) / a0, (1.0 + c) / (2.0 * a0), -2.0 * c / a0, (1.0 - a) / a0)


def _biquad_lp(fc, fs, q=0.7071067811865476):
    w0 = 2.0 * math.pi * fc / fs
    c, a = math.cos(w0), math.sin(w0) / (2.0 * q)
    a0 = 1.0 + a
    return ((1.0 - c) / (2.0 * a0), (1.0 - c) / a0, (1.0 - c) / (2.0 * a0), -2.0 * c / a0, (1.0 - a) / a0)


def _filt1(x, coef):
    b0, b1, b2, a1, a2 = coef
    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    for i, xi in enumerate(x):
        yi = b0 * xi + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        y[i] = yi
        x2, x1 = x1, xi
        y2, y1 = y1, yi
    return y


_HP50 = _biquad_hp(2500.0, 50000.0)
_LP50 = _biquad_lp(12000.0, 50000.0)


def bandpass_50k(x):
    y = _filt1(x, _HP50)
    y = _filt1(y[::-1], _HP50)[::-1]
    y = _filt1(y, _LP50)
    y = _filt1(y[::-1], _LP50)[::-1]
    return y


def fft_radix2(a, inv=False):
    n = len(a)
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
        ang = (2.0 * math.pi / length) * (1 if inv else -1)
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
    if inv:
        for i in range(n):
            a[i] /= n
    return a


def autocorr_norm(w, n_lags=600, n_fft=4096):
    z = [complex(v, 0.0) for v in w] + [0j] * (n_fft - len(w))
    fft_radix2(z, False)
    ps = [complex(v.real * v.real + v.imag * v.imag, 0.0) for v in z]
    fft_radix2(ps, True)
    e0 = abs(ps[0].real)
    if e0 <= 1e-9:
        return None
    return [abs(ps[k].real) / e0 for k in range(n_lags)]


def peak_ipi_from_rep(rep, fs=50000):
    n = len(rep)
    sm = [sum(rep[max(0, i - 3) : min(n, i + 4)]) / (min(n, i + 4) - max(0, i - 3)) for i in range(n)]
    q = list(range(int(0.002 * fs), int(0.007 * fs)))
    both = [sm[k] + (0.5 * sm[2 * k] if 2 * k < n else 0.0) for k in q]
    sb = sorted(both)
    med = sb[len(sb) // 2]
    mad = sorted(abs(v - med) for v in both)[len(both) // 2]
    bi = max(range(len(both)), key=lambda i: both[i])
    lag_ms = q[bi] / fs * 1000.0
    z = (both[bi] - med) / max(1.4826 * mad, 1e-12)
    return lag_ms, z


def stem_start_s(stem):
    """Integer-second start after 19 July 2017 00:00:00 UTC, matching array_codas.py when()."""
    parts = stem.split("_")
    day = int(parts[1][6:8])
    hh, mm, ss = int(parts[2][:2]), int(parts[2][2:4]), int(parts[2][4:6])
    return (day - 19) * 86400.0 + hh * 3600.0 + mm * 60.0 + ss


def extract_all_ipis(flac_dir, out_csv):
    manifest = load_manifest()
    verify_sha256(CODAS_CSV, manifest["experiments/far-groups-codas.csv"])
    verify_sha256(SHIP_CSV, manifest["experiments/far-groups-ship.csv"])
    flac_entries = sorted(
        [(stem_start_s(Path(k).stem), Path(k).name, sha) for k, sha in manifest.items() if k.endswith(".flac")]
    )
    print(f"Verifying SHA-256 of {len(flac_entries)} FLAC files in {flac_dir}...", flush=True)
    for _, fname, sha in flac_entries:
        verify_sha256(flac_dir / fname, sha)
    print("All 64 FLAC SHA-256 digests verified.", flush=True)

    array = TowedArray(SHIP_CSV)
    codas = load_acd_codas(CODAS_CSV, array)
    print(f"Loaded {len(codas)} kept codas in Groups A, C, D across legs 1-5c.", flush=True)

    sf = ctypes.CDLL("libsndfile.so.1")
    sf.sf_open.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(SF_INFO)]
    sf.sf_open.restype = ctypes.c_void_p
    sf.sf_seek.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_int]
    sf.sf_seek.restype = ctypes.c_int64
    sf.sf_readf_short.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int16), ctypes.c_int64]
    sf.sf_readf_short.restype = ctypes.c_int64
    sf.sf_close.argtypes = [ctypes.c_void_p]

    # Map each click to its covering FLAC file
    fstarts = [fs for fs, _, _ in flac_entries]

    def file_for_time(t):
        lo, hi = 0, len(fstarts) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if fstarts[mid] <= t:
                lo = mid + 1
            else:
                hi = mid - 1
        return hi if hi >= 0 and t < fstarts[hi] + 60.0 else None

    # Group click reads by file index so each FLAC is opened once
    clicks_by_file = defaultdict(list)
    for ci, c in enumerate(codas):
        for tc in c["click_times"]:
            fi = file_for_time(tc)
            if fi is not None:
                clicks_by_file[fi].append((ci, tc, 0.0, (3, 4)))
            fi2 = file_for_time(tc + c["delay_ms"] / 1000.0)
            if fi2 is not None:
                clicks_by_file[fi2].append((ci, tc + c["delay_ms"] / 1000.0, c["delay_ms"], (2,)))

    rep_ch3 = [[0.0] * 600 for _ in codas]
    rep_ch4 = [[0.0] * 600 for _ in codas]
    rep_ch2 = [[0.0] * 600 for _ in codas]
    cnt_ch3 = [0] * len(codas)
    cnt_ch4 = [0] * len(codas)
    cnt_ch2 = [0] * len(codas)

    win_pre, win_post = 600, 1000
    n50 = win_pre + win_post
    dec = 10
    n_frames = n50 * dec
    buf = (ctypes.c_int16 * (n_frames * 6))()

    for fi, items in sorted(clicks_by_file.items()):
        fstart, fname, _ = flac_entries[fi]
        info = SF_INFO()
        h = sf.sf_open(str(flac_dir / fname).encode(), 0x10, ctypes.byref(info))
        if not h:
            raise SystemExit(f"Failed to open {fname}")
        sr = info.samplerate
        if sr != 500000 or info.channels != 6:
            sf.sf_close(h)
            raise SystemExit(f"Unexpected format in {fname}: sr={sr}, ch={info.channels}")
        for ci, tc, _, chs in items:
            rel = tc - fstart
            idx = int(rel * sr) - win_pre * dec
            if idx < 0 or idx + n_frames > info.frames:
                continue
            sf.sf_seek(h, idx, 0)
            if sf.sf_readf_short(h, buf, n_frames) < n_frames:
                continue
            for ch in chs:
                s50 = [sum(buf[(i * dec + k) * 6 + ch] for k in range(dec)) / dec for i in range(n50)]
                ac = autocorr_norm(bandpass_50k(s50))
                if ac is None:
                    continue
                if ch == 3:
                    for k in range(600):
                        rep_ch3[ci][k] += ac[k]
                    cnt_ch3[ci] += 1
                elif ch == 4:
                    for k in range(600):
                        rep_ch4[ci][k] += ac[k]
                    cnt_ch4[ci] += 1
                elif ch == 2:
                    for k in range(600):
                        rep_ch2[ci][k] += ac[k]
                    cnt_ch2[ci] += 1
        sf.sf_close(h)

    fieldnames = [
        "row_idx", "group", "leg", "bearing_deg",
        "n_ch3", "ipi_ch3_ms", "z_ch3",
        "n_ch4", "ipi_ch4_ms", "z_ch4",
        "ipi_34_ms", "z_34",
        "n_ch2", "ipi_ch2_ms", "z_ch2",
        "reliable",
    ]
    n_rel = 0
    with out_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        for ci, c in enumerate(codas):
            n3, n4, n2 = cnt_ch3[ci], cnt_ch4[ci], cnt_ch2[ci]
            if n3 > 0:
                i3, z3 = peak_ipi_from_rep([v / n3 for v in rep_ch3[ci]])
            else:
                i3, z3 = float("nan"), 0.0
            if n4 > 0:
                i4, z4 = peak_ipi_from_rep([v / n4 for v in rep_ch4[ci]])
            else:
                i4, z4 = float("nan"), 0.0
            if n3 + n4 > 0:
                comb = [(rep_ch3[ci][k] + rep_ch4[ci][k]) / (n3 + n4) for k in range(600)]
                i34, z34 = peak_ipi_from_rep(comb)
            else:
                i34, z34 = float("nan"), 0.0
            if n2 > 0:
                i2, z2 = peak_ipi_from_rep([v / n2 for v in rep_ch2[ci]])
            else:
                i2, z2 = float("nan"), 0.0
            rel = (
                n3 > 0 and n4 > 0
                and z34 >= IPI_Z34_MIN
                and z3 >= IPI_ZCH_MIN
                and z4 >= IPI_ZCH_MIN
                and abs(i3 - i4) <= IPI_CH_AGREE_MS
            )
            if rel:
                n_rel += 1
            w.writerow({
                "row_idx": c["row_idx"],
                "group": c["group"],
                "leg": c["leg"],
                "bearing_deg": f"{c['bearing']:.3f}",
                "n_ch3": n3,
                "ipi_ch3_ms": f"{i3:.3f}" if not math.isnan(i3) else "",
                "z_ch3": f"{z3:.3f}",
                "n_ch4": n4,
                "ipi_ch4_ms": f"{i4:.3f}" if not math.isnan(i4) else "",
                "z_ch4": f"{z4:.3f}",
                "ipi_34_ms": f"{i34:.3f}" if not math.isnan(i34) else "",
                "z_34": f"{z34:.3f}",
                "n_ch2": n2,
                "ipi_ch2_ms": f"{i2:.3f}" if not math.isnan(i2) else "",
                "z_ch2": f"{z2:.3f}",
                "reliable": "1" if rel else "0",
            })
    print(f"Wrote {out_csv}: {n_rel}/{len(codas)} codas passed reliable cross-hydrophone IPI gate.", flush=True)


def attach_ipis(codas, ipi_csv):
    by_idx = {}
    with ipi_csv.open(newline="") as f:
        for r in csv.DictReader(f):
            by_idx[int(r["row_idx"])] = r
    if len(by_idx) != len(codas):
        raise SystemExit(f"IPI CSV count {len(by_idx)} != coda count {len(codas)}")
    for c in codas:
        r = by_idx[c["row_idx"]]
        if r["group"] != c["group"] or r["leg"] != c["leg"]:
            raise SystemExit(f"Mismatch at row_idx {c['row_idx']}")
        c["ipi_34"] = float(r["ipi_34_ms"]) if r["ipi_34_ms"] else None
        c["z_34"] = float(r["z_34"])
        c["ipi_ch3"] = float(r["ipi_ch3_ms"]) if r["ipi_ch3_ms"] else None
        c["z_ch3"] = float(r["z_ch3"])
        c["ipi_ch4"] = float(r["ipi_ch4_ms"]) if r["ipi_ch4_ms"] else None
        c["z_ch4"] = float(r["z_ch4"])
        c["ipi_ch2"] = float(r["ipi_ch2_ms"]) if r["ipi_ch2_ms"] else None
        c["z_ch2"] = float(r["z_ch2"])
        c["reliable"] = (r["reliable"] == "1")


# ---------------------------------------------------------------------------
# Screens, caller clustering, pair building, and statistics
# ---------------------------------------------------------------------------


def has_shared_click(a, b, tol_ms=SHARED_CLICK_MS):
    tol_s = tol_ms / 1000.0
    i = j = 0
    ta, tb = a["click_times"], b["click_times"]
    while i < len(ta) and j < len(tb):
        d = ta[i] - tb[j]
        if abs(d) <= tol_s:
            return True
        if d < 0:
            i += 1
        else:
            j += 1
    return False


def is_echo_copy(a, b):
    if a["clicks"] != b["clicks"] or a["clicks"] < 3:
        return False
    if abs(a["start"] - b["start"]) > ECHO_DT_S:
        return False
    return all(abs(ga - gb) <= ECHO_ICI_MS for ga, gb in zip(a["gaps_ms"], b["gaps_ms"]))


def is_same_train_split(a, b):
    return abs(a["delay_ms"] - b["delay_ms"]) < SPLIT_DELAY_MS and abs(a["start"] - b["start"]) < SPLIT_DT_S


def screen_pair(a, b, shared_tol_ms=SHARED_CLICK_MS):
    if is_same_train_split(a, b):
        return "split"
    if has_shared_click(a, b, shared_tol_ms):
        return "shared_click"
    if is_echo_copy(a, b):
        return "echo_copy"
    return None


def classify_within_group_pair(a, b):
    """Return dict of membership flags for two codas in the same (group, leg)."""
    d_brg = abs(wrap_deg(a["bearing"] - b["bearing"]))
    d_del = abs(a["delay_ms"] - b["delay_ms"])
    both_rel = a["reliable"] and b["reliable"]
    d_ipi = abs(a["ipi_34"] - b["ipi_34"]) if both_rel else None

    ipi_sep = both_rel and (d_ipi >= IPI_DIFF_MIN_MS)
    brg_sep = (d_brg >= BRG_DIFF_MIN_DEG) and (d_del >= DELAY_DIFF_MIN_MS) and (not both_rel or d_ipi >= IPI_BRG_NO_CONFLICT_MS)
    return {
        "d_brg": d_brg,
        "d_ipi": d_ipi,
        "distinct_combined": ipi_sep or brg_sep,
        "distinct_ipi": ipi_sep,
        "tight_ipi": ipi_sep and (d_brg < BRG_DIFF_MIN_DEG),
        "bearing_only": brg_sep,
    }


def cluster_tracks(codas):
    """Pure spatial/acoustic greedy clustering within each (group, leg) — zero timing used!
    Order deterministically by (bearing, ipi) before assigning clusters."""
    by_gl = defaultdict(list)
    for idx, c in enumerate(codas):
        by_gl[(c["group"], c["leg"])].append(idx)

    track_id = {}
    for (grp, leg), idxs in sorted(by_gl.items()):
        # Sort purely by (bearing, ipi_34 or 0, row_idx) — strictly no timing!
        idxs_sorted = sorted(idxs, key=lambda k: (codas[k]["bearing"], codas[k]["ipi_34"] or 0.0, codas[k]["row_idx"]))
        clusters = []  # each: list of idx
        for k in idxs_sorted:
            ck = codas[k]
            best_c = None
            best_dist = 1e9
            for ci, mems in enumerate(clusters):
                # Check compatibility with cluster centroid
                mean_b = sum(codas[m]["bearing"] for m in mems) / len(mems)
                if abs(wrap_deg(ck["bearing"] - mean_b)) > TRACK_BRG_DEG:
                    continue
                rel_ipis = [codas[m]["ipi_34"] for m in mems if codas[m]["reliable"]]
                if ck["reliable"] and rel_ipis:
                    mean_i = sum(rel_ipis) / len(rel_ipis)
                    if abs(ck["ipi_34"] - mean_i) > TRACK_IPI_MS:
                        continue
                dist = abs(wrap_deg(ck["bearing"] - mean_b))
                if dist < best_dist:
                    best_dist = dist
                    best_c = ci
            if best_c is None:
                clusters.append([k])
            else:
                clusters[best_c].append(k)
        for ci, mems in enumerate(clusters):
            for k in mems:
                track_id[k] = (grp, leg, ci)
    return track_id


def compute_J_jackknife(pairs, near_win, local_win=LOCAL_WIN):
    """pairs: list of (abs_dt, block_id). Returns (J, log_se, ci_lo, ci_hi, n_near, n_local, n_blocks)."""
    w_near = near_win[1] - near_win[0]
    w_loc = local_win[1] - local_win[0]
    n_near = sum(1 for dt, _ in pairs if near_win[0] <= dt < near_win[1])
    n_loc = sum(1 for dt, _ in pairs if local_win[0] <= dt < local_win[1])
    if n_near == 0 or n_loc == 0:
        return (0.0 if n_loc > 0 else float("nan")), float("nan"), float("nan"), float("nan"), n_near, n_loc, 0
    J = (n_near / w_near) / (n_loc / w_loc)
    by_blk = defaultdict(lambda: [0, 0])
    for dt, blk in pairs:
        if near_win[0] <= dt < near_win[1]:
            by_blk[blk][0] += 1
        elif local_win[0] <= dt < local_win[1]:
            by_blk[blk][1] += 1
    blks = [b for b, (a, c) in by_blk.items() if a > 0 or c > 0]
    log_rs = []
    for b in blks:
        nn = n_near - by_blk[b][0]
        nl = n_loc - by_blk[b][1]
        if nn > 0 and nl > 0:
            log_rs.append(math.log((nn / w_near) / (nl / w_loc)))
    if len(log_rs) < 2:
        return J, float("nan"), float("nan"), float("nan"), n_near, n_loc, len(blks)
    m = sum(log_rs) / len(log_rs)
    k = len(log_rs)
    se = math.sqrt((k - 1) / k * sum((v - m) ** 2 for v in log_rs))
    ci_lo = math.exp(math.log(J) - 1.96 * se)
    ci_hi = math.exp(math.log(J) + 1.96 * se)
    return J, se, ci_lo, ci_hi, n_near, n_loc, len(blks)


def correct_J(J, log_se):
    if math.isnan(J) or J <= 0:
        return J, log_se, float("nan"), float("nan")
    jc = J / KEPT_FACTOR
    if math.isnan(log_se):
        return jc, float("nan"), float("nan"), float("nan")
    se_c = math.hypot(log_se, KEPT_SE / KEPT_FACTOR)
    return jc, se_c, math.exp(math.log(jc) - 1.96 * se_c), math.exp(math.log(jc) + 1.96 * se_c)


def cyclic_shift_J(codas, track_id, pair_filter_fn, near_win, n_shifts=2000, seed=SEED):
    """Shift each caller track's codas cyclically within its (group, leg) span; preserve exact rhythms."""
    rng = random.Random(seed)
    by_gl = defaultdict(list)
    for idx, c in enumerate(codas):
        by_gl[(c["group"], c["leg"])].append(idx)

    # Precompute eligible unordered pairs (i, j) within each (group, leg) and static pair qualification
    gl_info = []
    for gl, idxs in sorted(by_gl.items()):
        if len(idxs) < 2:
            continue
        t0 = min(codas[i]["start"] for i in idxs)
        t1 = max(codas[i]["start"] for i in idxs)
        span = (t1 - t0) + 1.0
        tracks = sorted({track_id[i] for i in idxs})
        t_map = {tr: ti for ti, tr in enumerate(tracks)}
        elig = []
        for a_pos in range(len(idxs)):
            i = idxs[a_pos]
            for b_pos in range(a_pos + 1, len(idxs)):
                j = idxs[b_pos]
                if track_id[i] == track_id[j]:
                    # Only distinct-track pairs shift relative to each other; same-track IPI pairs stay fixed
                    pass
                if pair_filter_fn(codas[i], codas[j]):
                    elig.append((codas[i]["start"] - t0, t_map[track_id[i]], codas[j]["start"] - t0, t_map[track_id[j]]))
        gl_info.append((span, len(tracks), elig))

    w_near = near_win[1] - near_win[0]
    w_loc = LOCAL_WIN[1] - LOCAL_WIN[0]
    null_Js = []
    for _ in range(n_shifts):
        nn = 0
        nl = 0
        for span, n_tr, elig in gl_info:
            offs = [rng.random() * span for _ in range(n_tr)]
            for ti, tri, tj, trj in elig:
                si = (ti + offs[tri]) % span
                sj = (tj + offs[trj]) % span
                dt = abs(si - sj)
                if near_win[0] <= dt < near_win[1]:
                    nn += 1
                elif LOCAL_WIN[0] <= dt < LOCAL_WIN[1]:
                    nl += 1
        null_Js.append((nn / w_near) / (nl / w_loc) if nl > 0 else 0.0)
    return null_Js


def binom_two_sided_p(k, n):
    """Exact two-sided binomial p-value for p=0.5."""
    if n == 0:
        return 1.0
    m = min(k, n - k)
    tail = sum(math.comb(n, i) for i in range(m + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


# ---------------------------------------------------------------------------
# Test 2A: Stratified Cox own-cycle lead-placebo (#865 style)
# ---------------------------------------------------------------------------


def build_cox_cases(codas, track_id, win_lo=0.20, win_hi=1.00, shared_tol_ms=SHARED_CLICK_MS):
    """Build silence intervals for tracks with >= TRACK_MIN_CODAS codas in a (group, leg).
    Cue stream = starts of codas in the same (group, leg) qualifying as distinct_combined
    from the focal track's codas."""
    by_track = defaultdict(list)
    by_gl = defaultdict(list)
    for idx, c in enumerate(codas):
        by_track[track_id[idx]].append(idx)
        by_gl[(c["group"], c["leg"])].append(idx)

    # Leg end per (group, leg)
    gl_end = {gl: max(codas[i]["end"] for i in idxs) for gl, idxs in by_gl.items()}

    cases = []
    for tr, idxs in sorted(by_track.items()):
        if len(idxs) < TRACK_MIN_CODAS:
            continue
        grp, leg, _ = tr
        idxs_t = sorted(idxs, key=lambda i: codas[i]["start"])
        # Other codas in same (group, leg) not in this track
        other_idxs = [j for j in by_gl[(grp, leg)] if track_id[j] != tr]
        # Representative bearing & reliable IPI of focal track
        mean_b = sum(codas[i]["bearing"] for i in idxs_t) / len(idxs_t)
        rel_ipis = [codas[i]["ipi_34"] for i in idxs_t if codas[i]["reliable"]]
        mean_ipi = sum(rel_ipis) / len(rel_ipis) if rel_ipis else None

        # Filter other codas that are distinct from this focal track (using frozen distinct_combined rule)
        cue_starts = []
        for j in other_idxs:
            cj = codas[j]
            d_brg = abs(wrap_deg(cj["bearing"] - mean_b))
            both_rel = (mean_ipi is not None) and cj["reliable"]
            d_ipi = abs(cj["ipi_34"] - mean_ipi) if both_rel else None
            ipi_sep = both_rel and (d_ipi >= IPI_DIFF_MIN_MS)
            brg_sep = (d_brg >= BRG_DIFF_MIN_DEG) and (not both_rel or d_ipi >= IPI_BRG_NO_CONFLICT_MS)
            if ipi_sep or brg_sep:
                cue_starts.append(cj["start"])
        cue_starts.sort()

        t_leg_end = gl_end[(grp, leg)]
        for k in range(len(idxs_t)):
            c_prev = codas[idxs_t[k]]
            origin = c_prev["end"]
            if k + 1 < len(idxs_t):
                c_next = codas[idxs_t[k + 1]]
                if c_next["start"] <= origin:
                    continue  # own overlap excluded
                dt = c_next["start"] - origin
                if dt <= COX_CAP_S:
                    followup = dt
                    event = 1
                else:
                    followup = COX_CAP_S
                    event = 0
            else:
                dt = min(COX_CAP_S, t_leg_end - origin)
                if dt <= 0:
                    continue
                followup = dt
                event = 0
            # Filter cues to those near this interval
            rel_cues = [cs for cs in cue_starts if origin - win_hi - 0.1 <= cs <= origin + followup + win_hi + 0.1]
            cases.append({
                "stratum": tr,
                "group": grp,
                "leg": leg,
                "origin": origin,
                "followup": followup,
                "event": event,
                "cues": rel_cues,
                "win_lo": win_lo,
                "win_hi": win_hi,
            })
    return cases


def cue_indicators(origin, u, cues, win_lo, win_hi):
    t = origin + u
    # Lag (heard): cue in (t - win_hi, t - win_lo] -> t - cs in [win_lo, win_hi)
    # Lead (unheard): cue in [t + win_lo, t + win_hi) -> cs - t in [win_lo, win_hi)
    z_lag = 0
    z_lead = 0
    for cs in cues:
        d_lag = t - cs
        if win_lo <= d_lag < win_hi:
            z_lag = 1
        d_lead = cs - t
        if win_lo <= d_lead < win_hi:
            z_lead = 1
        if z_lag and z_lead:
            break
    return z_lag, z_lead


def fit_stratified_cox(cases, l2_reg=0.0):
    """Exact stratified Breslow partial likelihood for (z_lag, z_lead) via 2D Newton-Raphson.
    Returns dict with O_lag, E_lag, O_lead, E_lead, beta_lag, beta_lead, HR_lag, HR_lead, ratio, n_events, n_cases."""
    by_s = defaultdict(list)
    for c in cases:
        by_s[c["stratum"]].append(c)

    # Precompute risk sets at each event time within each stratum
    risk_sets = []
    O_lag = O_lead = 0
    E_lag = E_lead = 0.0
    n_events = 0
    for s, sc in by_s.items():
        # Group events by exact followup time (Breslow ties)
        ev_times = sorted({c["followup"] for c in sc if c["event"] == 1})
        for u in ev_times:
            evs = [c for c in sc if c["event"] == 1 and c["followup"] == u]
            at_risk = [c for c in sc if c["followup"] >= u]
            if len(at_risk) < 2:
                continue
            ev_z = [cue_indicators(c["origin"], u, c["cues"], c["win_lo"], c["win_hi"]) for c in evs]
            rk_z = [cue_indicators(c["origin"], u, c["cues"], c["win_lo"], c["win_hi"]) for c in at_risk]
            d = len(evs)
            n_events += d
            O_lag += sum(z[0] for z in ev_z)
            O_lead += sum(z[1] for z in ev_z)
            E_lag += d * (sum(z[0] for z in rk_z) / len(rk_z))
            E_lead += d * (sum(z[1] for z in rk_z) / len(rk_z))
            risk_sets.append((ev_z, rk_z))

    if n_events == 0 or not risk_sets:
        return {
            "n_cases": len(cases), "n_events": 0, "O_lag": 0, "E_lag": 0.0, "O_lead": 0, "E_lead": 0.0,
            "beta_lag": 0.0, "beta_lead": 0.0, "HR_lag": 1.0, "HR_lead": 1.0, "ratio": 1.0, "reg": l2_reg,
        }

    def loglik_grad_hess(b0, b1, reg):
        ll = -0.5 * reg * (b0 * b0 + b1 * b1)
        g0 = -reg * b0
        g1 = -reg * b1
        h00 = -reg
        h01 = 0.0
        h11 = -reg
        for ev_z, rk_z in risk_sets:
            d = len(ev_z)
            sw = sw0 = sw1 = sw01 = 0.0
            for z0, z1 in rk_z:
                eta = b0 * z0 + b1 * z1
                eta = max(-20.0, min(20.0, eta))
                w = math.exp(eta)
                sw += w
                if z0:
                    sw0 += w
                if z1:
                    sw1 += w
                if z0 and z1:
                    sw01 += w
            p0 = sw0 / sw
            p1 = sw1 / sw
            p01 = sw01 / sw
            for z0, z1 in ev_z:
                ll += (b0 * z0 + b1 * z1) - math.log(sw)
                g0 += z0 - p0
                g1 += z1 - p1
            h00 -= d * (p0 * (1.0 - p0))
            h11 -= d * (p1 * (1.0 - p1))
            h01 -= d * (p01 - p0 * p1)
        return ll, g0, g1, h00, h01, h11

    def solve(reg):
        b0, b1 = 0.0, 0.0
        ll, g0, g1, h00, h01, h11 = loglik_grad_hess(b0, b1, reg)
        for _ in range(40):
            det = h00 * h11 - h01 * h01
            if abs(det) < 1e-12:
                return None
            # Newton step: -H^{-1} g
            d0 = -(h11 * g0 - h01 * g1) / det
            d1 = -(-h01 * g0 + h00 * g1) / det
            if abs(d0) < 1e-9 and abs(d1) < 1e-9:
                break
            step = 1.0
            while step > 1e-6:
                nb0, nb1 = b0 + step * d0, b1 + step * d1
                if abs(nb0) > 12.0 or abs(nb1) > 12.0:
                    step *= 0.5
                    continue
                nll, ng0, ng1, nh00, nh01, nh11 = loglik_grad_hess(nb0, nb1, reg)
                if nll >= ll - 1e-12:
                    b0, b1, ll, g0, g1, h00, h01, h11 = nb0, nb1, nll, ng0, ng1, nh00, nh01, nh11
                    break
                step *= 0.5
            else:
                return None
        if abs(b0) > 8.0 or abs(b1) > 8.0:
            return None
        return b0, b1

    res = solve(l2_reg)
    used_reg = l2_reg
    if res is None:
        used_reg = 1.0
        res = solve(1.0)
    b0, b1 = res if res is not None else (0.0, 0.0)
    return {
        "n_cases": len(cases),
        "n_events": n_events,
        "O_lag": O_lag,
        "E_lag": E_lag,
        "O_lead": O_lead,
        "E_lead": E_lead,
        "beta_lag": b0,
        "beta_lead": b1,
        "HR_lag": math.exp(b0),
        "HR_lead": math.exp(b1),
        "ratio": math.exp(b0 - b1),
        "reg": used_reg,
    }


def cox_leg_jackknife(cases, l2_reg=0.0):
    base = fit_stratified_cox(cases, l2_reg=l2_reg)
    legs = sorted({c["leg"] for c in cases if c["event"] == 1})
    diffs = []
    for lg in legs:
        sub = [c for c in cases if c["leg"] != lg]
        r = fit_stratified_cox(sub, l2_reg=base["reg"])
        if r["n_events"] > 0:
            diffs.append(r["beta_lag"] - r["beta_lead"])
    if len(diffs) < 2:
        return base, float("nan"), float("nan")
    m = sum(diffs) / len(diffs)
    k = len(diffs)
    se = math.sqrt((k - 1) / k * sum((v - m) ** 2 for v in diffs))
    d0 = base["beta_lag"] - base["beta_lead"]
    return base, math.exp(d0 - 1.96 * se), math.exp(d0 + 1.96 * se)


# ---------------------------------------------------------------------------
# Full scoring pipeline
# ---------------------------------------------------------------------------


def collect_within_pairs(codas, shared_tol_ms=SHARED_CLICK_MS, min_clicks=3, max_stray=CLEAN_STRAY):
    by_gl = defaultdict(list)
    for idx, c in enumerate(codas):
        if c["clicks"] >= min_clicks and c["stray"] <= max_stray:
            by_gl[(c["group"], c["leg"])].append(idx)

    screened = Counter()
    pairs = []
    for (grp, leg), idxs in sorted(by_gl.items()):
        for a_pos in range(len(idxs)):
            i = idxs[a_pos]
            for b_pos in range(a_pos + 1, len(idxs)):
                j = idxs[b_pos]
                ci, cj = codas[i], codas[j]
                if abs(ci["start"] - cj["start"]) > 60.0:
                    continue
                reason = screen_pair(ci, cj, shared_tol_ms=shared_tol_ms)
                if reason is not None:
                    screened[reason] += 1
                    continue
                cls = classify_within_group_pair(ci, cj)
                dt = abs(ci["start"] - cj["start"])
                blk = int(math.floor(min(ci["start"], cj["start"]) / BLOCK_S))
                pairs.append({
                    "i": i, "j": j, "group": grp, "leg": leg,
                    "dt": dt, "blk": blk,
                    "signed_t_j_minus_i": cj["start"] - ci["start"],
                    **cls,
                })
    return pairs, screened


def collect_distant_pairs(codas, shared_tol_ms=SHARED_CLICK_MS):
    """Between-group pairs (>= 15 deg apart) on the exact same 7 legs."""
    by_leg = defaultdict(list)
    for idx, c in enumerate(codas):
        by_leg[c["leg"]].append(idx)
    pairs = []
    for leg, idxs in sorted(by_leg.items()):
        for a_pos in range(len(idxs)):
            i = idxs[a_pos]
            for b_pos in range(a_pos + 1, len(idxs)):
                j = idxs[b_pos]
                ci, cj = codas[i], codas[j]
                if ci["group"] == cj["group"]:
                    continue
                if abs(ci["start"] - cj["start"]) > 60.0:
                    continue
                if abs(wrap_deg(ci["bearing"] - cj["bearing"])) < 15.0:
                    continue
                if screen_pair(ci, cj, shared_tol_ms=shared_tol_ms) is not None:
                    continue
                dt = abs(ci["start"] - cj["start"])
                blk = int(math.floor(min(ci["start"], cj["start"]) / BLOCK_S))
                pairs.append((dt, blk))
    return pairs


def fmt_J(label, pairs_dt_blk, near_win):
    J, se, lo, hi, nn, nl, nb = compute_J_jackknife(pairs_dt_blk, near_win)
    jc, sec, loc, hic = correct_J(J, se)
    return (
        f"  {label:<32} near={nn:3d} local={nl:4d} blks={nb:2d} | "
        f"raw J={J:.4f} ({lo:.3f}-{hi:.3f}) | corr J={jc:.4f} ({loc:.3f}-{hic:.3f})"
    ), (J, se, lo, hi, jc, sec, loc, hic, nn, nl, nb)


def score_dataset(ipi_csv, n_shifts=2000):
    manifest = load_manifest()
    verify_sha256(CODAS_CSV, manifest["experiments/far-groups-codas.csv"])
    verify_sha256(SHIP_CSV, manifest["experiments/far-groups-ship.csv"])
    array = TowedArray(SHIP_CSV)
    codas = load_acd_codas(CODAS_CSV, array)
    attach_ipis(codas, ipi_csv)
    track_id = cluster_tracks(codas)

    print("=== HAWAII S08 WITHIN-GROUP ONSET JOINING & LEAD-PLACEBO SCORER ===")
    print(f"Current (pure stdlib): east={array.current[0]:+.4f}, north={array.current[1]:+.4f} m/s")
    print(f"Kept codas in Groups A, C, D across legs 1-5c: {len(codas)}")
    for grp in ("A", "C", "D"):
        sub = [c for c in codas if c["group"] == grp]
        rel = [c for c in sub if c["reliable"]]
        ipis = sorted(c["ipi_34"] for c in rel)
        med = ipis[len(ipis) // 2] if ipis else float("nan")
        rng_s = f"{ipis[0]:.2f}-{ipis[-1]:.2f}" if ipis else "n/a"
        # Witness ch2 agreement when ch2 also z >= 2.5
        w_tot = sum(1 for c in rel if c["z_ch2"] >= 2.5 and c["ipi_ch2"] is not None)
        w_ok = sum(1 for c in rel if c["z_ch2"] >= 2.5 and c["ipi_ch2"] is not None and abs(c["ipi_ch2"] - c["ipi_34"]) <= 0.25)
        print(f"  Group {grp}: {len(sub):3d} codas, {len(rel):3d} reliable IPI ({100*len(rel)/len(sub):.1f}%), median={med:.2f} ms, range={rng_s} ms, ch2 witness agree={w_ok}/{w_tot}")

    pairs, screened = collect_within_pairs(codas)
    print(f"\nWithin-group pairs (|dt|<=60s) screened out: {dict(screened)}")
    dist_pairs = collect_distant_pairs(codas)

    print("\n=== TEST 1: WITHIN-GROUP ONSET JOINING RATIO (0.05-1.00 s vs 3-10 s) ===")
    p_comb = [(p["dt"], p["blk"]) for p in pairs if p["distinct_combined"]]
    p_ipi = [(p["dt"], p["blk"]) for p in pairs if p["distinct_ipi"]]
    p_tight = [(p["dt"], p["blk"]) for p in pairs if p["tight_ipi"]]
    p_brg = [(p["dt"], p["blk"]) for p in pairs if p["bearing_only"]]

    line, s_comb_05 = fmt_J("Primary A: Distinct-Combined", p_comb, NEAR_05)
    print(line)
    line, s_ipi_05 = fmt_J("Primary B: Distinct-IPI-Only", p_ipi, NEAR_05)
    print(line)
    line, s_tight_05 = fmt_J("Unseen Tight <1.5deg IPI-Sep", p_tight, NEAR_05)
    print(line)
    line, _ = fmt_J("Bearing-only (>=1.5deg)", p_brg, NEAR_05)
    print(line)
    line, s_dist_05 = fmt_J("Distant Control (>=15deg)", dist_pairs, NEAR_05)
    print(line)

    # Ratio within / distant
    if s_comb_05[4] > 0 and s_dist_05[4] > 0 and not math.isnan(s_comb_05[5]) and not math.isnan(s_dist_05[5]):
        q_wd = s_comb_05[4] / s_dist_05[4]
        q_se = math.hypot(s_comb_05[1], s_dist_05[1])  # shared detection factor cancels
        q_lo, q_hi = math.exp(math.log(q_wd) - 1.96 * q_se), math.exp(math.log(q_wd) + 1.96 * q_se)
        print(f"  Within / Distant ratio (0.05-1s): {q_wd:.4f} (95% CI {q_lo:.3f}-{q_hi:.3f})")
    else:
        q_wd, q_lo, q_hi = float("nan"), float("nan"), float("nan")

    # Within-leg cyclic shift nulls
    def f_comb(a, b):
        return screen_pair(a, b) is None and classify_within_group_pair(a, b)["distinct_combined"]

    def f_ipi(a, b):
        return screen_pair(a, b) is None and classify_within_group_pair(a, b)["distinct_ipi"]

    def f_tight(a, b):
        return screen_pair(a, b) is None and classify_within_group_pair(a, b)["tight_ipi"]

    null_comb_05 = cyclic_shift_J(codas, track_id, f_comb, NEAR_05, n_shifts=n_shifts, seed=SEED)
    p_shift_comb_05 = (1 + sum(1 for v in null_comb_05 if v >= s_comb_05[0] - 1e-12)) / (1 + n_shifts)
    null_ipi_05 = cyclic_shift_J(codas, track_id, f_ipi, NEAR_05, n_shifts=n_shifts, seed=SEED + 1)
    p_shift_ipi_05 = (1 + sum(1 for v in null_ipi_05 if v >= s_ipi_05[0] - 1e-12)) / (1 + n_shifts)
    null_tight_05 = cyclic_shift_J(codas, track_id, f_tight, NEAR_05, n_shifts=n_shifts, seed=SEED + 2)
    p_shift_tight_05 = (1 + sum(1 for v in null_tight_05 if v >= s_tight_05[0] - 1e-12)) / (1 + n_shifts)
    print(f"  Cyclic shift null ({n_shifts} draws, 0.05-1s):")
    print(f"    Distinct-Combined: obs J={s_comb_05[0]:.4f}, null mean={sum(null_comb_05)/len(null_comb_05):.4f}, p_shift={p_shift_comb_05:.4f}")
    print(f"    Distinct-IPI-Only: obs J={s_ipi_05[0]:.4f}, null mean={sum(null_ipi_05)/len(null_ipi_05):.4f}, p_shift={p_shift_ipi_05:.4f}")
    print(f"    Tight <1.5deg IPI: obs J={s_tight_05[0]:.4f}, null mean={sum(null_tight_05)/len(null_tight_05):.4f}, p_shift={p_shift_tight_05:.4f}")

    print("\n=== TEST 1B: #1090 WINDOW (0.15-1.00 s vs 3-10 s) ===")
    line, s_comb_15 = fmt_J("Primary A: Distinct-Combined", p_comb, NEAR_15)
    print(line)
    line, s_ipi_15 = fmt_J("Primary B: Distinct-IPI-Only", p_ipi, NEAR_15)
    print(line)
    line, s_tight_15 = fmt_J("Unseen Tight <1.5deg IPI-Sep", p_tight, NEAR_15)
    print(line)
    line, s_dist_15 = fmt_J("Distant Control (>=15deg)", dist_pairs, NEAR_15)
    print(line)
    null_comb_15 = cyclic_shift_J(codas, track_id, f_comb, NEAR_15, n_shifts=n_shifts, seed=SEED + 3)
    p_shift_comb_15 = (1 + sum(1 for v in null_comb_15 if v >= s_comb_15[0] - 1e-12)) / (1 + n_shifts)
    print(f"    Distinct-Combined (0.15-1s): p_shift={p_shift_comb_15:.4f}")

    print("\n=== ANGULAR / LATERAL-DISTANCE GRADIENT (0.05-1.00 s & 0.15-1.00 s) ===")
    bins = [
        ("<1.5 deg (IPI-sep, ~0-0.5km)", lambda p: p["tight_ipi"]),
        ("1.5-4.0 deg (~0.5-1.3km)", lambda p: p["distinct_combined"] and 1.5 <= p["d_brg"] < 4.0),
        ("4.0-8.0 deg (~1.3-2.7km)", lambda p: p["distinct_combined"] and 4.0 <= p["d_brg"] < 8.0),
        ("8.0-15.0 deg (~2.7-5.0km)", lambda p: p["distinct_combined"] and 8.0 <= p["d_brg"] < 15.0),
    ]
    for label, pred in bins:
        sub = [(p["dt"], p["blk"]) for p in pairs if pred(p)]
        l05, _ = fmt_J(label + " [0.05-1]", sub, NEAR_05)
        l15, _ = fmt_J(label + " [0.15-1]", sub, NEAR_15)
        print(l05)
        print(l15)

    print("\n=== POST-HOC REVIEW DIAGNOSTICS (4-DEG SPLIT & BEARING OVERLAP WITH #1090) ===")
    p_lt4 = [(p["dt"], p["blk"]) for p in pairs if p["distinct_combined"] and p["d_brg"] < 4.0]
    p_ge4 = [(p["dt"], p["blk"]) for p in pairs if p["distinct_combined"] and p["d_brg"] >= 4.0]
    for lbl, sub in (
        ("Post-hoc <4.0 deg [0.05-1]", p_lt4),
        ("Post-hoc >=4.0 deg [0.05-1]", p_ge4),
    ):
        lstr, _ = fmt_J(lbl, sub, NEAR_05)
        print(lstr)
    for lbl, sub in (
        ("Post-hoc <4.0 deg [0.15-1]", p_lt4),
        ("Post-hoc >=4.0 deg [0.15-1]", p_ge4),
    ):
        lstr, _ = fmt_J(lbl, sub, NEAR_15)
        print(lstr)
    a_brg_near = sum(1 for p in pairs if p["distinct_combined"] and p["d_brg"] >= BRG_DIFF_MIN_DEG and NEAR_05[0] <= p["dt"] < NEAR_05[1])
    a_brg_loc = sum(1 for p in pairs if p["distinct_combined"] and p["d_brg"] >= BRG_DIFF_MIN_DEG and LOCAL_WIN[0] <= p["dt"] < LOCAL_WIN[1])
    b_brg_near = sum(1 for p in pairs if p["distinct_ipi"] and p["d_brg"] >= BRG_DIFF_MIN_DEG and NEAR_05[0] <= p["dt"] < NEAR_05[1])
    b_brg_loc = sum(1 for p in pairs if p["distinct_ipi"] and p["d_brg"] >= BRG_DIFF_MIN_DEG and LOCAL_WIN[0] <= p["dt"] < LOCAL_WIN[1])
    print(f"  Primary A pairs >=1.5 deg (overlap #1090 side rows): near={a_brg_near}/{s_comb_05[8]}, local={a_brg_loc}/{s_comb_05[9]}")
    print(f"  Primary B pairs >=1.5 deg (overlap #1090 side rows): near={b_brg_near}/{s_ipi_05[8]}, local={b_brg_loc}/{s_ipi_05[9]}")

    print("\n=== LEAVE-ONE-LEG-OUT & GROUP SENSITIVITY (Distinct-Combined, 0.05-1.00 s) ===")
    lolo_vals = []
    for lg in LEG_ORDER:
        sub = [(p["dt"], p["blk"]) for p in pairs if p["distinct_combined"] and p["leg"] != lg]
        lstr, st = fmt_J(f"Drop Leg {lg}", sub, NEAR_05)
        print(lstr)
        lolo_vals.append((lg, st[4]))
    for grp_lbl, grp_set in (("Group A only", {"A"}), ("Groups C+D only", {"C", "D"})):
        sub = [(p["dt"], p["blk"]) for p in pairs if p["distinct_combined"] and p["group"] in grp_set]
        lstr, _ = fmt_J(grp_lbl, sub, NEAR_05)
        print(lstr)

    # Extra screens: clicks >= 4, shared click 5 ms, stray <= 4
    p_c4, _ = collect_within_pairs(codas, min_clicks=4)
    p_sc5, _ = collect_within_pairs(codas, shared_tol_ms=5.0)
    p_st4, _ = collect_within_pairs(codas, max_stray=4)
    for lbl, plist in (
        ("Clicks >= 4 only", p_c4),
        ("Shared-click +/-5 ms screen", p_sc5),
        ("Stray <= 4 screen", p_st4),
    ):
        lstr, _ = fmt_J(lbl, [(p["dt"], p["blk"]) for p in plist if p["distinct_combined"]], NEAR_05)
        print(lstr)

    print("\n=== TEST 2A: OWN-CYCLE STRATIFIED COX LEAD-PLACEBO (#865 STYLE) ===")
    for w_lbl, wlo, whi in (("Primary (0.20, 1.00] s", 0.20, 1.00), ("Secondary (0.05, 1.00] s", 0.05, 1.00)):
        cases = build_cox_cases(codas, track_id, win_lo=wlo, win_hi=whi)
        cox, rlo, rhi = cox_leg_jackknife(cases)
        print(f"  {w_lbl}: cases={cox['n_cases']}, events={cox['n_events']}, reg={cox['reg']}")
        print(f"    Lag  (heard):   O={cox['O_lag']:3d}, E_own={cox['E_lag']:6.2f}, O/E={cox['O_lag']/max(cox['E_lag'],1e-9):.3f}, HR={cox['HR_lag']:.3f}")
        print(f"    Lead (unheard): O={cox['O_lead']:3d}, E_own={cox['E_lead']:6.2f}, O/E={cox['O_lead']/max(cox['E_lead'],1e-9):.3f}, HR={cox['HR_lead']:.3f}")
        print(f"    HR_lag / HR_lead = {cox['ratio']:.3f} (LOLO 95% CI {rlo:.3f}-{rhi:.3f})")
        if wlo == 0.20:
            cox_primary, cox_rlo, cox_rhi = cox, rlo, rhi

    print("\n=== TEST 2B & 2C: DIRECTIONAL ASYMMETRY (IPI-ORDERED & LOUDNESS-ORDERED) ===")
    for win_lbl, wlo, whi in (("0.05-1.00 s", 0.05, 1.00), ("0.20-1.00 s", 0.20, 1.00)):
        s_after_l = l_after_s = 0
        loud_after_q = q_after_loud = 0
        for p in pairs:
            ci, cj = codas[p["i"]], codas[p["j"]]
            if p["distinct_ipi"]:
                if ci["ipi_34"] > cj["ipi_34"]:
                    dt_sl = cj["start"] - ci["start"]  # small - large
                else:
                    dt_sl = ci["start"] - cj["start"]
                if wlo <= dt_sl < whi:
                    s_after_l += 1
                elif wlo <= -dt_sl < whi:
                    l_after_s += 1
            if p["distinct_combined"] and abs(ci["level_db"] - cj["level_db"]) >= LEVEL_DIFF_MIN_DB:
                if ci["level_db"] > cj["level_db"]:
                    dt_lq = ci["start"] - cj["start"]  # loud - quiet
                else:
                    dt_lq = cj["start"] - ci["start"]
                if wlo <= dt_lq < whi:
                    loud_after_q += 1
                elif wlo <= -dt_lq < whi:
                    q_after_loud += 1
        p_ipi_dir = binom_two_sided_p(s_after_l, s_after_l + l_after_s)
        p_lvl_dir = binom_two_sided_p(loud_after_q, loud_after_q + q_after_loud)
        print(f"  [{win_lbl}] IPI-ordered (|dIPI|>=0.25ms): Small-after-Large={s_after_l}, Large-after-Small={l_after_s} (two-sided exact p={p_ipi_dir:.4f})")
        print(f"  [{win_lbl}] Loudness-ordered (|dLvl|>=3dB): Loud-after-Quiet={loud_after_q}, Quiet-after-Loud={q_after_loud} (two-sided exact p={p_lvl_dir:.4f})")

    # Lag profile in fine bins
    print("\n=== LAG PROFILE (Distinct-Combined, ratio over 3-10 s rate) ===")
    loc_rate = s_comb_05[9] / 7.0
    for a, b in ((0.0, 0.05), (0.05, 0.15), (0.15, 0.25), (0.25, 0.50), (0.50, 1.00), (1.00, 2.00), (2.00, 3.00), (3.00, 5.00), (5.00, 10.00), (10.00, 20.00)):
        cnt = sum(1 for dt, _ in p_comb if a <= dt < b)
        r = (cnt / (b - a)) / loc_rate if loc_rate > 0 else float("nan")
        print(f"  [{a:5.2f}, {b:5.2f}) s: count={cnt:4d}, rate/local={r:.3f}")

    # Evaluate frozen verdict rules (including explicit LOLO sign-reversal & IPI-support clauses from plan Section 5)
    min_lolo = min(v for _, v in lolo_vals) if lolo_vals else float("nan")
    max_lolo = max(v for _, v in lolo_vals) if lolo_vals else float("nan")
    jc_comb, loc_comb, hic_comb = s_comb_05[4], s_comb_05[6], s_comb_05[7]
    jc_ipi, loc_ipi, hic_ipi, nl_ipi = s_ipi_05[4], s_ipi_05[6], s_ipi_05[7], s_ipi_05[9]

    verdict, lolo_sign_reversal = evaluate_verdict(
        jc_comb, loc_comb, hic_comb, p_shift_comb_05,
        jc_ipi, loc_ipi, nl_ipi, p_shift_ipi_05,
        [v for _, v in lolo_vals], q_lo, cox_rlo,
    )
    print(f"\n=== FROZEN VERDICT: {verdict} ===")
    print(f"  Gates: J_05_corr={jc_comb:.3f} (CI {loc_comb:.3f}-{hic_comb:.3f}), p_shift={p_shift_comb_05:.4f}, "
          f"IPI-only J_05_corr={jc_ipi:.3f} (local={nl_ipi}, p_shift={p_shift_ipi_05:.4f}), "
          f"LOLO={min_lolo:.3f}..{max_lolo:.3f} (sign_reversal={lolo_sign_reversal}), Within/Distant CI={q_lo:.3f}-{q_hi:.3f}")


def evaluate_verdict(
    jc_comb, loc_comb, hic_comb, p_shift_comb,
    jc_ipi, loc_ipi, nl_ipi, p_shift_ipi,
    lolo_corrs, q_lo, cox_rlo,
):
    """Apply frozen Section 5 verdict rules verbatim, including LOLO sign-reversal -> INCONCLUSIVE."""
    valid_lolo = [v for v in lolo_corrs if not math.isnan(v)]
    min_lolo = min(valid_lolo) if valid_lolo else float("nan")
    lolo_sign_reversal = (
        not math.isnan(jc_comb)
        and any((jc_comb - 1.0) * (v - 1.0) < 0.0 for v in valid_lolo)
    )
    low_ipi_support = nl_ipi < 20

    replicated = (
        jc_comb > 1.25
        and not math.isnan(loc_comb) and loc_comb > 1.00
        and p_shift_comb <= 0.05
        and not math.isnan(jc_ipi) and jc_ipi > 1.00
        and not math.isnan(min_lolo) and min_lolo > 1.00
        and not math.isnan(q_lo) and q_lo > 1.00
        and not lolo_sign_reversal
        and not low_ipi_support
    )
    failed = (
        not lolo_sign_reversal
        and not low_ipi_support
        and not math.isnan(hic_comb) and hic_comb < TAG_BENCHMARK
        and p_shift_comb > 0.05
        and (p_shift_ipi > 0.05 or math.isnan(loc_ipi) or loc_ipi <= 1.00)
    )
    if replicated:
        if not math.isnan(cox_rlo) and cox_rlo > 1.00:
            return "REPLICATED (directional heard-onset joining)", lolo_sign_reversal
        return "REPLICATED (symmetric within-group co-onset)", lolo_sign_reversal
    if failed:
        return "FAILED / NOT REPLICATED", lolo_sign_reversal
    return "INCONCLUSIVE", lolo_sign_reversal


# ---------------------------------------------------------------------------
# Synthetic self-tests (--selftest)
# ---------------------------------------------------------------------------


def run_selftest():
    # 1. Verify DSP bandpass + FFT autocorrelation recovers known 4.00 ms pulse interval
    fs = 50000
    n = 1600
    x = [0.0] * n
    for p_idx, amp in ((600, 1.0), (800, 0.7), (1000, 0.35)):  # 4.00 ms = 200 samples
        for k in range(-20, 21):
            # 5 kHz damped burst
            x[p_idx + k] += amp * math.exp(-0.5 * (k / 5.0) ** 2) * math.cos(2 * math.pi * 5000 * k / fs)
    ac = autocorr_norm(bandpass_50k(x))
    ipi, z = peak_ipi_from_rep(ac, fs)
    assert abs(ipi - 4.00) <= 0.06 and z >= 5.0, f"DSP IPI failed: {ipi}, z={z}"

    # 2. Verify echo and shared-click screens
    c1 = {"start": 100.0, "end": 100.6, "clicks": 4, "delay_ms": 5.0, "level_db": 15.0,
          "gaps_ms": [200.0, 200.0, 200.0], "click_times": [100.0, 100.2, 100.4, 100.6],
          "group": "A", "leg": "1", "bearing": 240.0, "ipi_34": 4.0, "reliable": True, "stray": 0, "row_idx": 1}
    c_echo = dict(c1, start=100.5, end=101.1, delay_ms=6.0, bearing=243.0, ipi_34=3.2,
                  click_times=[100.5, 100.7, 100.9, 101.1], row_idx=2)
    c_shared = dict(c1, start=100.201, end=100.901, clicks=3, delay_ms=6.5, bearing=244.0, ipi_34=3.2,
                    gaps_ms=[350.0, 350.0], click_times=[100.201, 100.551, 100.901], row_idx=3)
    assert screen_pair(c1, c_echo) == "echo_copy", "Echo screen failed"
    assert screen_pair(c1, c_shared) == "shared_click", "Shared-click screen failed"

    # 3. Synthetic planted joining vs avoidance + Cox directional lag vs lead
    rng = random.Random(42)
    def make_synth(mode):
        syn = []
        rid = 0
        for lg in ("1", "2", "3", "4"):
            t = 0.0
            a_times = []
            while t < 400.0:
                t += 5.0 + rng.random() * 4.0
                a_times.append(t)
                syn.append({
                    "row_idx": rid, "start": t, "end": t + 0.5, "clicks": 4, "delay_ms": 5.0,
                    "level_db": 16.0, "kind": "coda", "stray": 0, "gaps_ms": [150.0, 170.0, 180.0],
                    "click_times": [t, t + 0.15, t + 0.32, t + 0.50], "group": "A", "leg": lg,
                    "bearing": 240.0, "ipi_34": 4.2, "reliable": True,
                })
                rid += 1
            if mode == "join":
                b_times = [ta + 0.35 + rng.random() * 0.30 for ta in a_times if rng.random() < 0.7]
                # add background
                tb = 2.0
                while tb < 400.0:
                    tb += 6.0 + rng.random() * 6.0
                    b_times.append(tb)
                b_times.sort()
            elif mode == "avoid":
                b_times = []
                tb = 2.0
                while tb < 400.0:
                    tb += 4.5 + rng.random() * 3.0
                    if all(abs(tb - ta) > 1.2 for ta in a_times):
                        b_times.append(tb)
            for tb in b_times:
                syn.append({
                    "row_idx": rid, "start": tb, "end": tb + 0.45, "clicks": 4, "delay_ms": 6.0,
                    "level_db": 14.0, "kind": "coda", "stray": 0, "gaps_ms": [130.0, 150.0, 170.0],
                    "click_times": [tb, tb + 0.13, tb + 0.28, tb + 0.45], "group": "A", "leg": lg,
                    "bearing": 243.0, "ipi_34": 3.5, "reliable": True,
                })
                rid += 1
        return syn

    syn_j = make_synth("join")
    pj, _ = collect_within_pairs(syn_j)
    Jj, _, loj, _, _, _, _ = compute_J_jackknife([(p["dt"], p["blk"]) for p in pj if p["distinct_combined"]], NEAR_05)
    assert Jj > 2.0 and loj > 1.5, f"Planted join failed: J={Jj}, lo={loj}"
    tr_j = cluster_tracks(syn_j)
    # In planted join, B follows A at +0.35..+0.65 s -> for B's track, lag > lead!
    b_cases = [c for c in build_cox_cases(syn_j, tr_j, 0.20, 1.00) if c["stratum"][2] == 1]
    cox_j = fit_stratified_cox(b_cases)
    assert cox_j["ratio"] > 2.0, f"Planted directional lag>lead failed: {cox_j}"

    syn_a = make_synth("avoid")
    pa, _ = collect_within_pairs(syn_a)
    Ja, _, _, hia, _, _, _ = compute_J_jackknife([(p["dt"], p["blk"]) for p in pa if p["distinct_combined"]], NEAR_05)
    assert Ja < 0.2, f"Planted avoid failed: J={Ja}"

    # Verify independent null streams give J near 1.0
    syn_n = []
    rid = 0
    for lg in ("1", "2", "3", "4"):
        for brg, ipi, dms, gaps in ((240.0, 4.2, 5.0, [120.0, 140.0, 140.0]), (243.0, 3.5, 6.0, [180.0, 190.0, 210.0])):
            t = rng.random() * 5.0
            while t < 800.0:
                t += 3.0 + rng.random() * 6.0
                ct = [t, t + gaps[0]/1000, t + (gaps[0]+gaps[1])/1000, t + sum(gaps)/1000]
                syn_n.append({
                    "row_idx": rid, "start": t, "end": ct[-1], "clicks": 4, "delay_ms": dms,
                    "level_db": 15.0, "kind": "coda", "stray": 0, "gaps_ms": gaps,
                    "click_times": ct, "group": "A", "leg": lg,
                    "bearing": brg, "ipi_34": ipi, "reliable": True,
                })
                rid += 1
    pn, _ = collect_within_pairs(syn_n)
    Jn, _, lon, hin, _, _, _ = compute_J_jackknife([(p["dt"], p["blk"]) for p in pn if p["distinct_combined"]], NEAR_05)
    assert 0.7 < Jn < 1.3 and lon < 1.0 < hin, f"Null calibration failed: J={Jn} ({lon}-{hin})"

    # 4. Verify pure-stdlib Ship/Array reproduces #1090 counts (350 A, 84 C, 73 D)
    array = TowedArray(SHIP_CSV)
    codas = load_acd_codas(CODAS_CSV, array)
    gc = Counter(c["group"] for c in codas)
    assert gc == Counter({"A": 350, "C": 84, "D": 73}), f"Group count mismatch: {gc}"

    # 5. Verify frozen verdict clauses: LOLO sign reversal forces INCONCLUSIVE; consistent below-1 LOLO allows FAILED
    v_rev, rev_flag = evaluate_verdict(1.076, 0.864, 1.340, 0.523, 1.227, 0.723, 64, 0.285, [0.832, 1.105, 1.076], 0.799, 0.135)
    assert v_rev == "INCONCLUSIVE" and rev_flag is True, f"LOLO sign-reversal clause failed: {v_rev}, {rev_flag}"
    v_fail, rev_flag2 = evaluate_verdict(0.920, 0.750, 1.120, 0.650, 0.950, 0.600, 64, 0.550, [0.880, 0.940, 0.910], 0.700, 0.400)
    assert v_fail == "FAILED / NOT REPLICATED" and rev_flag2 is False, f"Consistent null failed: {v_fail}, {rev_flag2}"

    print("self-tests passed (DSP IPI=4.00ms, echo/shared-click screens, planted join/avoid/null/Cox lag>lead, #1090 350/84/73, LOLO verdict clause)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--extract-ipi", type=Path, metavar="FLAC_DIR")
    ap.add_argument("--out", type=Path, default=HERE / "hawaii-within-group-ipis.csv")
    ap.add_argument("--ipi-csv", type=Path, default=HERE / "hawaii-within-group-ipis.csv")
    ap.add_argument("--shifts", type=int, default=2000)
    args = ap.parse_args()
    if args.selftest:
        run_selftest()
        return
    if args.extract_ipi:
        extract_all_ipis(args.extract_ipi, args.out)
        return
    score_dataset(args.ipi_csv, n_shifts=args.shifts)


if __name__ == "__main__":
    main()
