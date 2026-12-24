"""Track 03: Quorum of distinct non-wearer callers before descent (Bousquet et al. 2011).

Plan: experiments/quorum-descent-plan.md (frozen BEFORE reading any S06 .mat file).
Inputs remain strictly outside the repository. Supports either:
  1) Local directory:
       python3 -I experiments/quorum_descent.py --s19a <S19A.csv> --s06-dir <dir>
  2) Single-file streaming from the public S06 Mendeley v2 zip (peak disk ~115 MB;
     each .mat file is verified by SHA-256, processed, and immediately deleted):
       python3 -I experiments/quorum_descent.py --s19a <S19A.csv> --stream-s06 --tmp-dir <dir>

Outputs:
  - Detailed stdout report (funnel, models, controls, sensitivities, verdict)
  - Optional derived scalar table: --out-tsv experiments/quorum-descent-rows.tsv
  - Optional SHA-256 manifest: --out-sha experiments/quorum-descent-archives.sha256
  - Synthetic self-test (no external data read): --self-test
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import os
import struct
import subprocess
import sys
import urllib.request
import zlib
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S06_ZIP_URL = "https://data.mendeley.com/public-api/zip/msvscjgtfp/download/2"
S06_ZIP_EXPECTED_SIZE = 3033204681

MONTHS = {"מרץ": "03", "מאי": "05"}
# W02 suspected tag release times (file seconds); stop 30 s earlier.
RELEASE_FLAGS = {
    "sw061b": 26830.0,
    "sw078a": 35600.0,
    "sw085a": 34260.0,
    "sw090b": 32485.0,
    "sw106a": 30655.0,
    "sw106b": 32175.0,
    "sw114b": 23390.0,
    "sw119a": 33470.0,
    "sw119b": 31620.0,
}
CLOCK_SKIPS = {"sw091a": 6432.0, "sw078c": 16346.0}
DEV_TAGS = ["sw106a", "sw114b", "sw119b", "sw061b", "sw078a", "sw085a", "sw090b"]

WINDOW_S = 300.0
SPACING_S = 60.0
HORIZON_S = 900.0
SHALLOW_M = 20.0
DEEP_M = 300.0
LONG_S = 1200.0
LONG_SHALLOW_M = 10.0
IPI_TOL = Fraction(1, 10)  # exact 0.10 ms
RIDGE = 5.0
SEED = 20261222

M0_RATE_COLS = ["log1p_n_nw", "nw_rate_min", "log1p_n_own", "own_called_60s"]
M0_KIN_COLS = [
    "depth_m",
    "v_speed_60s",
    "v_speed_10s",
    "pitch_mean_10s",
    "cos_roll_10s",
    "sin_roll_10s",
    "roll_std_10s",
    "min_since_deep",
]
M0_COLS = M0_RATE_COLS + M0_KIN_COLS
M0_COMPACT_COLS = [
    "log1p_n_nw",
    "log1p_n_own",
    "depth_m",
    "v_speed_60s",
    "pitch_mean_10s",
    "roll_std_10s",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def load_known_s06_hashes(repo_root: Path) -> dict[str, str]:
    known: dict[str, str] = {}
    for fname in ("inputs.sha256", "dive-depth.sha256", "heard-call.sha256"):
        p = repo_root / "experiments" / fname
        if not p.exists():
            continue
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) == 2 and parts[1].startswith("S06/"):
                known[parts[1].split("/", 1)[1]] = parts[0]
    return known


def exact_median(vals: list[Fraction]) -> Fraction:
    s = sorted(vals)
    n = len(s)
    if n % 2 == 1:
        return s[n // 2]
    return (s[n // 2 - 1] + s[n // 2]) / 2


def cluster_count_exact(ipis: list[Fraction], tol: Fraction = IPI_TOL) -> int:
    if not ipis:
        return 0
    s = sorted(ipis)
    clusters = 1
    anchor = s[0]
    for v in s[1:]:
        if v - anchor > tol:
            clusters += 1
            anchor = v
    return clusters


def pair_distinct_prob(ipis: list[Fraction], tol: Fraction = IPI_TOL) -> float:
    n = len(ipis)
    if n < 2:
        return 0.0
    diff = 0
    total = 0
    for i in range(n):
        for j in range(i + 1, n):
            total += 1
            if abs(ipis[i] - ipis[j]) > tol:
                diff += 1
    return diff / total


def parse_coda_end(row: dict[str, str], t0: float) -> tuple[float | None, str]:
    nc_s = row["nClicks"].strip()
    if not nc_s:
        return None, "missing_nclicks"
    nc = int(float(nc_s))
    need = nc - 1
    if need <= 0:
        return None, "lt2_clicks"
    dur_s = row["Duration"].strip()
    dur_f = float(dur_s) if dur_s else None

    if need <= 40:
        raw_gaps = []
        ok = True
        for i in range(1, need + 1):
            s = row[f"ICI{i}"].strip()
            if not s:
                ok = False
                break
            v = float(s)
            if not math.isfinite(v) or v <= 0.0:
                ok = False
                break
            raw_gaps.append(v)
        if ok:
            return t0 + sum(raw_gaps), "ok"

    # T-416 positive-gaps recovery only if sum matches Duration within 1e-6 s
    if dur_f is not None and math.isfinite(dur_f) and dur_f > 0.0:
        pos = []
        for i in range(1, 41):
            s = row[f"ICI{i}"].strip()
            if not s:
                continue
            v = float(s)
            if math.isfinite(v) and v > 0.0:
                pos.append(v)
        if len(pos) >= need:
            cand = sum(pos[:need])
            if abs(cand - dur_f) <= 1e-6:
                return t0 + cand, "recovered_pos_gaps"

    return None, "end_unknown"


def parse_coda_ipi(row: dict[str, str]) -> Fraction | None:
    vals: list[Fraction] = []
    for i in range(1, 41):
        s = row[f"IPI{i}"].strip()
        if not s:
            continue
        f = float(s)
        if not math.isfinite(f) or f <= 0.0 or f >= 65535.0:
            continue
        vals.append(Fraction(s))
    if not vals:
        return None
    return exact_median(vals)


def load_s19a(path: Path) -> tuple[dict[str, list[dict]], dict[str, str], dict[str, Fraction], Counter]:
    digest = sha256_file(path)
    if digest != S19A_SHA:
        raise SystemExit(f"S19A SHA-256 mismatch: {digest} != {S19A_SHA}")
    by_tag: dict[str, list[dict]] = defaultdict(list)
    dates: dict[str, str] = {}
    counts: Counter = Counter()
    with open(path, encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            counts["s19a_rows"] += 1
            d, m, y = r["Date"].strip().split("-")
            m = MONTHS.get(m, m)
            dt = f"{y}-{m}-{d}"
            tag = r["Tag"].strip()
            if tag in dates and dates[tag] != dt:
                raise SystemExit(f"{tag}: multiple dates {dates[tag]} vs {dt}")
            dates[tag] = dt
            t0 = float(r["TsTo"])
            t_end, end_status = parse_coda_end(r, t0)
            counts[f"end_{end_status}"] += 1
            ipi = parse_coda_ipi(r)
            focal = r["Focal"].strip()
            by_tag[tag].append(
                dict(
                    line=line_no,
                    tag=tag,
                    date=dt,
                    t0=t0,
                    t_end=t_end,
                    end_status=end_status,
                    focal=focal,
                    ipi=ipi,
                )
            )
    wearer_ipi: dict[str, Fraction] = {}
    for tag, rows in by_tag.items():
        rows.sort(key=lambda x: (x["t0"], x["line"]))
        f_ipis = [x["ipi"] for x in rows if x["focal"] == "1.0" and x["ipi"] is not None]
        if f_ipis:
            wearer_ipi[tag] = exact_median(f_ipis)
    return by_tag, dates, wearer_ipi, counts


def mat_name_candidates(tag: str, date: str) -> list[str]:
    yy = date[2:4]
    code = tag[2:]
    return [f"sw{yy}_{code}prh10.mat", f"sw{yy}_{code}prh13.mat"]


def get_s06_zip_index() -> tuple[str, dict[str, tuple[int, int, int, int]]]:
    hdr = subprocess.check_output(
        [
            "curl",
            "-sS",
            "-D",
            "-",
            "-o",
            "/dev/null",
            "-r",
            "0-0",
            "-A",
            "Mozilla/5.0",
            S06_ZIP_URL,
        ],
        text=True,
    )
    locs = [l.split(": ", 1)[1].strip() for l in hdr.splitlines() if l.lower().startswith("location:")]
    if not locs:
        raise RuntimeError("Mendeley S06 redirect Location missing")
    loc = locs[0]
    tail_len = 65536
    req = urllib.request.Request(loc, headers={"Range": f"bytes={S06_ZIP_EXPECTED_SIZE - tail_len}-{S06_ZIP_EXPECTED_SIZE - 1}"})
    tail = urllib.request.urlopen(req, timeout=30).read()
    eocd = tail.rfind(b"PK\x05\x06")
    if eocd < 0:
        raise RuntimeError("ZIP EOCD not found")
    cd_size, cd_offset = struct.unpack_from("<II", tail, eocd + 12)
    req = urllib.request.Request(loc, headers={"Range": f"bytes={cd_offset}-{cd_offset + cd_size - 1}"})
    cd = urllib.request.urlopen(req, timeout=30).read()
    entries: dict[str, tuple[int, int, int, int]] = {}
    pos = 0
    while pos < len(cd) and cd[pos : pos + 4] == b"PK\x01\x02":
        cm = struct.unpack_from("<H", cd, pos + 10)[0]
        cs, us = struct.unpack_from("<II", cd, pos + 20)
        fn_len, ex_len, cm_len = struct.unpack_from("<HHH", cd, pos + 28)
        lh_off = struct.unpack_from("<I", cd, pos + 42)[0]
        name = cd[pos + 46 : pos + 46 + fn_len].decode("utf-8", "replace")
        base = name.rsplit("/", 1)[-1]
        if base.endswith(".mat"):
            entries[base] = (cm, cs, us, lh_off)
        pos += 46 + fn_len + ex_len + cm_len
    return loc, entries


def stream_zip_member(loc: str, entry: tuple[int, int, int, int], out_path: Path) -> None:
    cm, cs, us, lh_off = entry
    req = urllib.request.Request(loc, headers={"Range": f"bytes={lh_off}-{lh_off + 29}"})
    lh = urllib.request.urlopen(req, timeout=30).read()
    if lh[:4] != b"PK\x03\x04":
        raise RuntimeError("Invalid local file header")
    fn_len, ex_len = struct.unpack_from("<HH", lh, 26)
    data_start = lh_off + 30 + fn_len + ex_len
    data_end = data_start + cs - 1

    part_path = out_path.with_suffix(".zip.part")
    try:
        req = urllib.request.Request(loc, headers={"Range": f"bytes={data_start}-{data_end}"})
        with urllib.request.urlopen(req, timeout=120) as resp, open(part_path, "wb") as pf:
            while chunk := resp.read(1 << 20):
                pf.write(chunk)
        if cm == 0:
            part_path.replace(out_path)
            return
        if cm != 8:
            raise RuntimeError(f"Unsupported zip compression method: {cm}")
        decomp = zlib.decompressobj(-15)
        written = 0
        with open(part_path, "rb") as pf, open(out_path, "wb") as mf:
            while chunk := pf.read(1 << 20):
                out = decomp.decompress(chunk)
                mf.write(out)
                written += len(out)
            tail = decomp.flush()
            mf.write(tail)
            written += len(tail)
        if written != us:
            raise RuntimeError(f"Decompressed size mismatch: {written} != {us}")
    finally:
        if part_path.exists():
            part_path.unlink()


def load_prh(path: Path, tag: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, float, str]:
    d = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "roll", "fs"])
    fs = float(np.asarray(d["fs"]).item())
    if fs not in (10.0, 12.5):
        raise SystemExit(f"{path.name}: unexpected fs={fs}")
    p = np.asarray(d["p"], dtype=float).reshape(-1).copy()
    pitch = np.asarray(d["pitch"], dtype=float).reshape(-1).copy()
    roll = np.asarray(d["roll"], dtype=float).reshape(-1).copy()
    if not (len(p) == len(pitch) == len(roll)):
        raise SystemExit(f"{path.name}: length mismatch p/pitch/roll")
    if tag in RELEASE_FLAGS:
        cut = int(fs * (RELEASE_FLAGS[tag] - 30.0))
        p = p[:cut]
        pitch = pitch[:cut]
        roll = roll[:cut]
    if len(p) < 10:
        raise SystemExit(f"{path.name}: too short")
    # Match T-474/T-514 startup spike guard
    p[0] = p[1]
    depth = np.roll(median_filter(p, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    unit = "rad" if (np.nanmax(np.abs(pitch)) <= 3.5 and np.nanmax(np.abs(roll)) <= 3.5) else "deg"
    if unit == "deg":
        pitch_rad = np.radians(pitch)
        roll_rad = np.radians(roll)
    else:
        pitch_rad = pitch
        roll_rad = roll
    return depth, pitch_rad, roll_rad, fs, unit


def dive_onsets(depth: np.ndarray, fs: float, shallow: float = SHALLOW_M, deep: float = DEEP_M) -> tuple[list[tuple[float, bool | None]], np.ndarray]:
    below = depth >= shallow
    down = np.flatnonzero(~below[:-1] & below[1:] & np.isfinite(depth[:-1])) + 1
    up = np.flatnonzero(below[:-1] & ~below[1:]) + 1
    onsets: list[tuple[float, bool | None]] = []
    for i in down:
        pos = np.searchsorted(up, i, side="right")
        j = int(up[pos]) if pos < len(up) else None
        seg = depth[i:j] if j is not None else depth[i:]
        peak = float(np.nanmax(seg)) if np.any(np.isfinite(seg)) else float("nan")
        if peak >= deep:
            onsets.append((i / fs, True))
        elif j is None:
            onsets.append((i / fs, None))
        else:
            onsets.append((i / fs, False))
    return onsets, up / fs


def compute_long_excursion(depth: np.ndarray, fs: float, t0: float, end_s: float) -> int | None:
    """1 if a stay deeper than 10 m beginning in [t0, t0 + HORIZON_S] lasts >= LONG_S before any 5 s visit <= 10 m."""
    k0 = int(math.floor(fs * t0 + 1e-9))
    # If already shallow (<= 10 m), locate the start of the next departure below 10 m within HORIZON_S.
    k_start = k0
    if depth[k0] <= LONG_SHALLOW_M:
        k_lim = min(len(depth), int(math.floor(fs * (t0 + HORIZON_S) + 1e-9)))
        sub = np.flatnonzero(depth[k0:k_lim] > LONG_SHALLOW_M)
        if len(sub) == 0:
            return None if t0 + HORIZON_S > end_s else 0
        k_start = k0 + int(sub[0])
    t_start = k_start / fs
    k_end = min(len(depth), int(math.floor(fs * (t_start + LONG_S) + 1e-9)))
    seg = depth[k_start:k_end]
    if len(seg) == 0 or not np.all(np.isfinite(seg)):
        return None
    at_surf = seg <= LONG_SHALLOW_M
    need = int(round(5.0 * fs))
    if len(at_surf) >= need:
        csum = np.concatenate([[0], np.cumsum(at_surf.astype(int))])
        if np.any((csum[need:] - csum[:-need]) == need):
            return 0
    if t_start + LONG_S > end_s:
        return None
    return 1


def has_distinct_overlap(codas: list[dict]) -> int:
    for i in range(len(codas)):
        ci = codas[i]
        for j in range(i + 1, len(codas)):
            cj = codas[j]
            if cj["t0"] < ci["t_end"] and ci["t0"] < cj["t_end"] and abs(ci["ipi"] - cj["ipi"]) > IPI_TOL:
                return 1
    return 0


def build_tag_anchors(
    tag: str,
    date: str,
    rows: list[dict],
    ref_ipi: Fraction,
    depth: np.ndarray,
    pitch_rad: np.ndarray,
    roll_rad: np.ndarray,
    fs: float,
    counts: Counter,
    window_s: float = WINDOW_S,
    spacing_s: float = SPACING_S,
    horizon_s: float = HORIZON_S,
) -> tuple[list[dict], list[dict]]:
    """Return (anchors, clean_nonwearer_codas_meta) for one tag."""
    n_samp = len(depth)
    max_depth = float(np.nanmax(depth))
    if max_depth < DEEP_M:
        counts["tags_below_300m"] += 1
        return [], []
    below20 = np.flatnonzero(depth >= SHALLOW_M)
    last_below_20 = float(below20[-1] / fs) if len(below20) else 0.0
    below100 = np.flatnonzero(depth >= 100.0)
    onsets, _ = dive_onsets(depth, fs, SHALLOW_M, DEEP_M)
    end_s = n_samp / fs

    # Build clean non-wearer list (valid end, valid IPI, >0.10 ms from wearer ref IPI)
    # and wearer list (for N_own / own_called_60s).
    clean_nw: list[dict] = []
    wearer_ends: list[float] = []
    for x in rows:
        if x["focal"] == "1.0":
            if x["t_end"] is not None:
                wearer_ends.append(x["t_end"])
            continue
        if x["focal"] != "0.0":
            continue
        if x["t_end"] is None:
            counts["nw_end_unknown"] += 1
            continue
        if x["ipi"] is None:
            counts["nw_missing_ipi"] += 1
            continue
        if abs(x["ipi"] - ref_ipi) <= IPI_TOL:
            counts["nw_wearer_like_ipi"] += 1
            continue
        clean_nw.append(x)

    clean_nw.sort(key=lambda x: (x["t_end"], x["t0"], x["line"]))
    wearer_ends.sort()

    anchors: list[dict] = []
    last_anchor_t0 = -1e18
    for idx, x in enumerate(clean_nw):
        te = float(x["t_end"])
        if te - last_anchor_t0 < spacing_s:
            counts["cand_too_close"] += 1
            continue
        win = [y for y in clean_nw[: idx + 1] if y["t_end"] >= te - window_s and y["t0"] <= te]
        if len(win) < 2:
            counts["cand_lt2_nw"] += 1
            continue
        last_anchor_t0 = te
        counts["cand_spaced_ge2"] += 1

        k0 = int(math.floor(fs * te + 1e-9))
        k10 = int(math.floor(fs * (te - 10.0) + 1e-9))
        k60 = int(math.floor(fs * (te - 60.0) + 1e-9))
        if k60 < 4 or k0 >= n_samp:
            counts["excl_outside_sensor"] += 1
            continue
        d_seg60 = depth[k60 : k0 + 1]
        p_seg10 = pitch_rad[k10 : k0 + 1]
        r_seg10 = roll_rad[k10 : k0 + 1]
        if not (np.all(np.isfinite(d_seg60)) and np.all(np.isfinite(p_seg10)) and np.all(np.isfinite(r_seg10))):
            counts["excl_nan_sensor"] += 1
            continue

        # Outcome Y_dive
        w_on = [(t, q) for t, q in onsets if te < t <= te + horizon_s]
        if any(q is True for _, q in w_on):
            y_dive = 1
        elif te + horizon_s > last_below_20:
            counts["excl_possible_release"] += 1
            continue
        elif te + horizon_s > end_s or any(q is None for _, q in w_on):
            counts["excl_incomplete_followup"] += 1
            continue
        else:
            y_dive = 0

        # Secondary outcomes
        y_long = compute_long_excursion(depth, fs, te, last_below_20)
        y_past = 1 if any(q is True and te - 1200.0 <= t < te - window_s for t, q in onsets) else 0
        past_covered = 1 if te - 1200.0 >= 0.0 else 0

        # Predictor features (strictly causal <= te)
        ipis = [y["ipi"] for y in win]
        ipis_gt272 = [v for v in ipis if v > Fraction(272, 100)]
        v_ipi = cluster_count_exact(ipis, IPI_TOL)
        v_gt272 = cluster_count_exact(ipis_gt272, IPI_TOL)
        v_tol15 = cluster_count_exact(ipis, Fraction(15, 100))
        v_tol20 = cluster_count_exact(ipis, Fraction(20, 100))
        v_pair = pair_distinct_prob(ipis, IPI_TOL)
        o_ov = has_distinct_overlap(win)
        span_s = max(te - min(y["t0"] for y in win), 10.0)
        n_nw = len(win)
        nw_rate_min = n_nw / span_s * 60.0

        n_own = sum(1 for wt in wearer_ends if te - window_s <= wt <= te)
        own_60 = 1 if any(te - 60.0 <= wt <= te for wt in wearer_ends) else 0

        depth_m = float(depth[k0])
        v60 = float((depth[k0] - depth[k60]) / ((k0 - k60) / fs))
        v10 = float((depth[k0] - depth[k10]) / ((k0 - k10) / fs))
        pitch_deg = float(np.degrees(np.mean(p_seg10)))
        cos_r = float(np.mean(np.cos(r_seg10)))
        sin_r = float(np.mean(np.sin(r_seg10)))
        r_bar = min(max(math.hypot(cos_r, sin_r), 1e-12), 1.0)
        roll_std_deg = float(np.degrees(math.sqrt(max(0.0, -2.0 * math.log(r_bar)))))

        pos_deep = np.searchsorted(below100, k0, side="right") - 1
        min_since_deep = min(60.0, (k0 - int(below100[pos_deep])) / fs / 60.0) if pos_deep >= 0 else 60.0

        # Future-quorum placebo (strictly post-horizon: (te + 900, te + 1200])
        fut_win = [y for y in clean_nw if te + horizon_s < y["t_end"] <= te + horizon_s + window_s]
        fut_n_nw = len(fut_win)
        fut_v_ipi = cluster_count_exact([y["ipi"] for y in fut_win], IPI_TOL) if fut_win else 0

        post_skip = 1 if (tag in CLOCK_SKIPS and te >= CLOCK_SKIPS[tag] - window_s) else 0

        anchors.append(
            dict(
                tag=tag,
                date=date,
                anchor_line=x["line"],
                t0=round(te, 3),
                is_dev=1 if tag in DEV_TAGS else 0,
                post_skip=post_skip,
                shallow=1 if depth_m < SHALLOW_M else 0,
                not_descending=1 if (depth_m < SHALLOW_M and v10 < 0.5 and pitch_deg > -20.0) else 0,
                y_dive=y_dive,
                y_long="" if y_long is None else int(y_long),
                y_past=y_past,
                past_covered=past_covered,
                n_nw=n_nw,
                log1p_n_nw=math.log1p(n_nw),
                span_s=round(span_s, 3),
                nw_rate_min=nw_rate_min,
                n_own=n_own,
                log1p_n_own=math.log1p(n_own),
                own_called_60s=own_60,
                v_ipi=v_ipi,
                log2_v_ipi=math.log2(v_ipi),
                v_gt272=v_gt272,
                log2_1p_v_gt272=math.log2(1 + v_gt272),
                v_tol15=v_tol15,
                v_tol20=v_tol20,
                v_pair=v_pair,
                o_overlap=o_ov,
                fut_n_nw=fut_n_nw,
                fut_v_ipi=fut_v_ipi,
                log2_fut_v=math.log2(fut_v_ipi) if fut_v_ipi >= 1 else 0.0,
                depth_m=depth_m,
                v_speed_60s=v60,
                v_speed_10s=v10,
                pitch_mean_10s=pitch_deg,
                cos_roll_10s=cos_r,
                sin_roll_10s=sin_r,
                roll_std_10s=roll_std_deg,
                min_since_deep=min_since_deep,
                # indices inside clean_nw for exact circular-shift null
                nw_idx_list=[clean_nw.index(y) for y in win],
            )
        )
        counts["scored_all_depth"] += 1
        if depth_m < SHALLOW_M:
            counts["scored_shallow"] += 1

    # Store only compact float IPIs for circular-shift null
    nw_meta = [dict(tag=tag, ipi=float(y["ipi"])) for y in clean_nw]
    return anchors, nw_meta


def cluster_count_float(vals: np.ndarray, tol: float = 0.10) -> int:
    if len(vals) == 0:
        return 0
    s = np.sort(vals)
    c = 1
    anchor = s[0]
    for v in s[1:]:
        if v - anchor > tol + 1e-12:
            c += 1
            anchor = v
    return c


def fit_ridge_logistic(X: np.ndarray, y: np.ndarray, sw: np.ndarray, lam: float = RIDGE) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    w_norm = sw / max(sw.sum(), 1e-12) * len(y)
    mu = (w_norm[:, None] * X).sum(axis=0) / w_norm.sum()
    var = (w_norm[:, None] * (X - mu) ** 2).sum(axis=0) / w_norm.sum()
    sd = np.sqrt(np.maximum(var, 0.0))
    sd[sd < 1e-12] = 1.0
    Z = np.column_stack([np.ones(len(y)), (X - mu) / sd])
    beta = np.zeros(Z.shape[1], dtype=float)
    pen = np.eye(Z.shape[1], dtype=float) * lam
    pen[0, 0] = 0.0
    for _ in range(50):
        eta = np.clip(Z @ beta, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-eta))
        g = Z.T @ (w_norm * (p - y)) + pen @ beta
        W = w_norm * p * (1.0 - p)
        H = (Z * W[:, None]).T @ Z + pen + 1e-10 * np.eye(Z.shape[1])
        step = np.linalg.solve(H, g)
        beta -= step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    return mu, sd, beta


def predict_logistic(X: np.ndarray, mu: np.ndarray, sd: np.ndarray, beta: np.ndarray) -> np.ndarray:
    Z = np.column_stack([np.ones(len(X)), (X - mu) / sd])
    eta = np.clip(Z @ beta, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-eta))


def lodo_cv(
    X0: np.ndarray,
    X1: np.ndarray | None,
    y: np.ndarray,
    dates: np.ndarray,
    lam: float = RIDGE,
) -> dict:
    uniq_dates = sorted(set(dates.tolist()))
    n = len(y)
    p0 = np.full(n, np.nan)
    p1 = np.full(n, np.nan)
    coefs = []
    for d in uniq_dates:
        te = dates == d
        tr = ~te
        if len(set(y[tr].tolist())) < 2:
            pv = float(np.mean(y[tr]))
            p0[te] = pv
            if X1 is not None:
                p1[te] = pv
            coefs.append(0.0)
            continue
        # Date-equal sample weights inside training fold
        tr_dates = dates[tr]
        d_tr = sorted(set(tr_dates.tolist()))
        cnt = Counter(tr_dates.tolist())
        sw = np.array([1.0 / (len(d_tr) * cnt[dt]) for dt in tr_dates], dtype=float)
        mu0, sd0, b0 = fit_ridge_logistic(X0[tr], y[tr], sw, lam=lam)
        p0[te] = predict_logistic(X0[te], mu0, sd0, b0)
        if X1 is not None:
            mu1, sd1, b1 = fit_ridge_logistic(X1[tr], y[tr], sw, lam=lam)
            p1[te] = predict_logistic(X1[te], mu1, sd1, b1)
            coefs.append(float(b1[-1]))
    p0c = np.clip(p0, 1e-6, 1.0 - 1e-6)
    ll0 = -(y * np.log(p0c) + (1.0 - y) * np.log(1.0 - p0c))
    br0 = (y - p0c) ** 2
    by_date_ll0 = {d: float(ll0[dates == d].mean()) for d in uniq_dates}
    by_date_br0 = {d: float(br0[dates == d].mean()) for d in uniq_dates}
    out = dict(
        p0=p0c,
        ll0_date=float(np.mean(list(by_date_ll0.values()))),
        br0_date=float(np.mean(list(by_date_br0.values()))),
        ll0_row=float(ll0.mean()),
        auc0=roc_auc(y, p0c),
    )
    if X1 is not None:
        p1c = np.clip(p1, 1e-6, 1.0 - 1e-6)
        ll1 = -(y * np.log(p1c) + (1.0 - y) * np.log(1.0 - p1c))
        br1 = (y - p1c) ** 2
        d_ll = {d: float((ll0[dates == d] - ll1[dates == d]).mean()) for d in uniq_dates}
        d_br = {d: float((br0[dates == d] - br1[dates == d]).mean()) for d in uniq_dates}
        out.update(
            p1=p1c,
            ll1_date=float(np.mean([ll1[dates == d].mean() for d in uniq_dates])),
            br1_date=float(np.mean([br1[dates == d].mean() for d in uniq_dates])),
            delta_ll_date=float(np.mean(list(d_ll.values()))),
            delta_br_date=float(np.mean(list(d_br.values()))),
            delta_ll_row=float((ll0 - ll1).mean()),
            by_date_delta_ll=d_ll,
            by_date_delta_br=d_br,
            auc1=roc_auc(y, p1c),
            coefs=coefs,
            frac_pos_coef=float(np.mean([c > 0.0 for c in coefs])),
        )
    return out


def roc_auc(y: np.ndarray, p: np.ndarray) -> float:
    pos = p[y == 1]
    neg = p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    wins = 0.0
    for a in pos:
        wins += float(np.sum(a > neg)) + 0.5 * float(np.sum(a == neg))
    return wins / (len(pos) * len(neg))


def cluster_or_ci(X0: np.ndarray, v: np.ndarray, y: np.ndarray, dates: np.ndarray, lam: float = 0.5) -> tuple[float, float, float]:
    """Weak-ridge logistic OR per unit of v with CR1 date-clustered 95% CI."""
    X = np.column_stack([X0, v])
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd < 1e-12] = 1.0
    # Keep v unstandardized so slope is per 1 unit (doubling of V_ipi)
    Xs = np.column_stack([np.ones(len(y)), (X0 - mu[:-1]) / sd[:-1], v])
    pen = np.eye(Xs.shape[1]) * lam
    pen[0, 0] = 0.0
    beta = np.zeros(Xs.shape[1])
    for _ in range(50):
        eta = np.clip(Xs @ beta, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-eta))
        g = Xs.T @ (p - y) + pen @ beta
        H = (Xs * (p * (1.0 - p))[:, None]).T @ Xs + pen + 1e-10 * np.eye(Xs.shape[1])
        step = np.linalg.solve(H, g)
        beta -= step
        if float(np.max(np.abs(step))) < 1e-10:
            break
    eta = np.clip(Xs @ beta, -30.0, 30.0)
    p = 1.0 / (1.0 + np.exp(-eta))
    H = (Xs * (p * (1.0 - p))[:, None]).T @ Xs + pen + 1e-10 * np.eye(Xs.shape[1])
    Hinv = np.linalg.inv(H)
    resid = y - p
    uniq = sorted(set(dates.tolist()))
    G = len(uniq)
    if G < 2:
        return math.exp(beta[-1]), float("nan"), float("nan")
    meat = np.zeros((Xs.shape[1], Xs.shape[1]))
    for d in uniq:
        m = dates == d
        s_g = Xs[m].T @ resid[m]
        meat += np.outer(s_g, s_g)
    dof = G / (G - 1.0)
    vcov = dof * (Hinv @ meat @ Hinv)
    se = math.sqrt(max(float(vcov[-1, -1]), 0.0))
    b = float(beta[-1])
    return math.exp(b), math.exp(b - 1.96 * se), math.exp(b + 1.96 * se)


def n_nw_bin(n_nw: int) -> int:
    if n_nw <= 2:
        return 0
    if n_nw <= 5:
        return 1
    if n_nw <= 10:
        return 2
    return 3


def analyze_cohort(
    rows: list[dict],
    nw_meta_by_tag: dict[str, list[dict]],
    n_shift: int = 1000,
    n_perm: int = 1000,
    n_swap: int = 200,
    n_boot: int = 10000,
    n_power: int = 200,
    label: str = "Primary (shallow < 20 m)",
    run_nulls: bool = True,
) -> dict:
    print(f"\n=== {label} ===")
    n = len(rows)
    dates_arr = np.array([r["date"] for r in rows])
    uniq_dates = sorted(set(dates_arr.tolist()))
    y = np.array([float(r["y_dive"]) for r in rows], dtype=float)
    n_pos = int(y.sum())
    n_neg = n - n_pos
    v_raw = np.array([int(r["v_ipi"]) for r in rows])
    info_dates = [d for d in uniq_dates if len({int(r["v_ipi"] >= 2) for r in rows if r["date"] == d}) == 2]
    print(f"n={n}, dates={len(uniq_dates)}, informative_dates(V=1 & V>=2)={len(info_dates)}, dives={n_pos}, non_dives={n_neg}")
    print(f"V_ipi counts: {dict(sorted(Counter(min(int(v), 4) for v in v_raw).items()))}")
    for d in uniq_dates:
        rs = [r for r in rows if r["date"] == d]
        v1 = [r for r in rs if r["v_ipi"] == 1]
        v2 = [r for r in rs if r["v_ipi"] >= 2]
        print(f"  {d}: n={len(rs):2d} dives={sum(r['y_dive'] for r in rs):2d}/{len(rs):2d} | V=1:{sum(r['y_dive'] for r in v1)}/{len(v1)} | V>=2:{sum(r['y_dive'] for r in v2)}/{len(v2)}")

    if n < 10 or n_pos < 2 or n_neg < 2 or len(uniq_dates) < 3:
        print("Insufficient variance for LODO CV.")
        return dict(verdict="INCONCLUSIVE (EVIDENCE GAP)", n=n, info_dates=len(info_dates), n_pos=n_pos, n_neg=n_neg)

    X0 = np.array([[float(r[c]) for c in M0_COLS] for r in rows], dtype=float)
    X_rate = np.array([[float(r[c]) for c in M0_RATE_COLS] for r in rows], dtype=float)
    X_kin = np.array([[float(r[c]) for c in M0_KIN_COLS] for r in rows], dtype=float)
    X_comp = np.array([[float(r[c]) for c in M0_COMPACT_COLS] for r in rows], dtype=float)
    v_feat = np.array([float(r["log2_v_ipi"]) for r in rows], dtype=float)
    X1 = np.column_stack([X0, v_feat])

    res = lodo_cv(X0, X1, y, dates_arr, lam=RIDGE)
    res_rate = lodo_cv(X_rate, np.column_stack([X_rate, v_feat]), y, dates_arr, lam=RIDGE)
    res_kin = lodo_cv(X_kin, np.column_stack([X_kin, v_feat]), y, dates_arr, lam=RIDGE)
    res_comp = lodo_cv(X_comp, np.column_stack([X_comp, v_feat]), y, dates_arr, lam=RIDGE)

    d_ll = res["delta_ll_date"]
    info_pos = sum(res["by_date_delta_ll"][d] > 0.0 for d in info_dates)
    dom_date = max(Counter(dates_arr.tolist()).items(), key=lambda kv: (kv[1], kv[0]))[0]
    m_nd = dates_arr != dom_date
    res_nd = lodo_cv(X0[m_nd], X1[m_nd], y[m_nd], dates_arr[m_nd], lam=RIDGE)

    orr, or_lo, or_hi = cluster_or_ci(X0, v_feat, y, dates_arr, lam=0.5)
    print(f"M0 (rate+kin) -> M1 (+log2 V_ipi): LL {res['ll0_date']:.5f} -> {res['ll1_date']:.5f} (dLL={d_ll:+.5f}, row dLL={res['delta_ll_row']:+.5f})")
    print(f"  Brier {res['br0_date']:.5f} -> {res['br1_date']:.5f} (dBrier={res['delta_br_date']:+.5f}), AUC {res['auc0']:.3f} -> {res['auc1']:.3f}")
    print(f"  info_dates improved: {info_pos}/{len(info_dates)}, positive coef folds: {sum(c > 0 for c in res['coefs'])}/{len(res['coefs'])}")
    print(f"  leave dominant date ({dom_date}) out: dLL={res_nd['delta_ll_date']:+.5f}")
    print(f"  OR per doubling of V_ipi (weak-ridge lam=0.5, CR1 date CI): {orr:.3f} (95% {or_lo:.3f}-{or_hi:.3f})")
    print(f"  M0_rate only -> +log2 V: dLL={res_rate['delta_ll_date']:+.5f} (LL {res_rate['ll0_date']:.5f}->{res_rate['ll1_date']:.5f})")
    print(f"  M0_kin only  -> +log2 V: dLL={res_kin['delta_ll_date']:+.5f} (LL {res_kin['ll0_date']:.5f}->{res_kin['ll1_date']:.5f})")
    print(f"  M0_compact   -> +log2 V: dLL={res_comp['delta_ll_date']:+.5f} (LL {res_comp['ll0_date']:.5f}->{res_comp['ll1_date']:.5f})")

    out = dict(
        n=n,
        n_dates=len(uniq_dates),
        info_dates=len(info_dates),
        info_pos=info_pos,
        n_pos=n_pos,
        n_neg=n_neg,
        dom_date=dom_date,
        ll0=res["ll0_date"],
        ll1=res["ll1_date"],
        delta_ll=d_ll,
        delta_br=res["delta_br_date"],
        auc0=res["auc0"],
        auc1=res["auc1"],
        dom_out_delta_ll=res_nd["delta_ll_date"],
        frac_pos_coef=res["frac_pos_coef"],
        or_v=orr,
        or_lo=or_lo,
        or_hi=or_hi,
        by_date_delta_ll=res["by_date_delta_ll"],
    )

    if not run_nulls:
        return out

    # Date-cluster bootstrap CI for delta_ll
    rng = np.random.default_rng(SEED)
    date_vals = np.array([res["by_date_delta_ll"][d] for d in uniq_dates], dtype=float)
    b_idx = rng.integers(0, len(uniq_dates), size=(n_boot, len(uniq_dates)))
    boot_means = date_vals[b_idx].mean(axis=1)
    ci_lo, ci_hi = float(np.quantile(boot_means, 0.025)), float(np.quantile(boot_means, 0.975))
    print(f"  Date-bootstrap 95% CI (dLL): [{ci_lo:+.5f}, {ci_hi:+.5f}]")
    out["boot_lo"], out["boot_hi"] = ci_lo, ci_hi

    # Future-quorum control
    v_fut = np.array([float(r["log2_fut_v"]) for r in rows], dtype=float)
    fut_cov_y1 = float(np.mean([r["fut_n_nw"] > 0 for r in rows if r["y_dive"] == 1]))
    fut_cov_y0 = float(np.mean([r["fut_n_nw"] > 0 for r in rows if r["y_dive"] == 0]))
    res_fut = lodo_cv(X0, np.column_stack([X0, v_fut]), y, dates_arr, lam=RIDGE)
    fut_m = np.array([r["fut_n_nw"] > 0 for r in rows])
    fut_sub_ll = float("nan")
    if fut_m.sum() >= 15 and len(set(y[fut_m].tolist())) == 2 and len(set(dates_arr[fut_m].tolist())) >= 3:
        fut_sub_ll = lodo_cv(X0[fut_m], np.column_stack([X0[fut_m], v_fut[fut_m]]), y[fut_m], dates_arr[fut_m], lam=RIDGE)["delta_ll_date"]
    print(f"  Future-quorum control (+900..+1200 s): full dLL={res_fut['delta_ll_date']:+.5f}, non-empty subset (n={int(fut_m.sum())}) dLL={fut_sub_ll:+.5f} (cov Y=1:{fut_cov_y1:.2f}, Y=0:{fut_cov_y0:.2f})")
    out["fut_delta_ll"] = res_fut["delta_ll_date"]
    out["fut_cov_y1"], out["fut_cov_y0"] = fut_cov_y1, fut_cov_y0

    # Past-dive mirror placebo
    pm = np.array([r["past_covered"] == 1 for r in rows])
    past_dll = float("nan")
    if pm.sum() >= 15 and len(set(int(r["y_past"]) for r, k in zip(rows, pm) if k)) == 2:
        yp = np.array([float(r["y_past"]) for r in rows], dtype=float)
        past_dll = lodo_cv(X0[pm], X1[pm], yp[pm], dates_arr[pm], lam=RIDGE)["delta_ll_date"]
    print(f"  Past-dive time-mirror placebo (n={int(pm.sum())}): dLL={past_dll:+.5f}")
    out["past_delta_ll"] = past_dll

    # Within-tag IPI circular-shift null
    rng_sh = np.random.default_rng(SEED + 1)
    tags_present = sorted({r["tag"] for r in rows})
    tag_ipis = {t: np.array([m["ipi"] for m in nw_meta_by_tag[t]], dtype=float) for t in tags_present}
    row_idxs_by_tag = defaultdict(list)
    for i, r in enumerate(rows):
        row_idxs_by_tag[r["tag"]].append((i, r["nw_idx_list"]))
    shift_null = np.zeros(n_shift, dtype=float)
    for s_i in range(n_shift):
        vs = np.empty(n, dtype=float)
        for t in tags_present:
            arr = tag_ipis[t]
            m = len(arr)
            if m > 10:
                off = int(rng_sh.integers(5, m - 4))
                shifted = np.roll(arr, off)
            elif m >= 2:
                off = int(rng_sh.integers(1, m))
                shifted = np.roll(arr, off)
            else:
                shifted = arr
            for ri, idxs in row_idxs_by_tag[t]:
                vs[ri] = math.log2(cluster_count_float(shifted[idxs], 0.10))
        shift_null[s_i] = lodo_cv(X0, np.column_stack([X0, vs]), y, dates_arr, lam=RIDGE)["delta_ll_date"]
    p_shift = float((1 + np.sum(shift_null >= d_ll - 1e-12)) / (1 + n_shift))
    print(f"  Within-tag IPI circular shift ({n_shift}): median={np.median(shift_null):+.5f}, p95={np.quantile(shift_null, 0.95):+.5f}, p={p_shift:.4f}")
    out["p_shift"], out["shift_p95"] = p_shift, float(np.quantile(shift_null, 0.95))

    # Date-stratified permutation null (within date x N_nw_bin)
    rng_pm = np.random.default_rng(SEED + 2)
    strata = defaultdict(list)
    for i, r in enumerate(rows):
        strata[(r["date"], n_nw_bin(r["n_nw"]))].append(i)
    perm_null = np.zeros(n_perm, dtype=float)
    for p_i in range(n_perm):
        vp = v_feat.copy()
        for idxs in strata.values():
            if len(idxs) > 1:
                vp[idxs] = rng_pm.permutation(v_feat[idxs])
        perm_null[p_i] = lodo_cv(X0, np.column_stack([X0, vp]), y, dates_arr, lam=RIDGE)["delta_ll_date"]
    p_perm = float((1 + np.sum(perm_null >= d_ll - 1e-12)) / (1 + n_perm))
    print(f"  Date x N_nw permutation ({n_perm}): median={np.median(perm_null):+.5f}, p95={np.quantile(perm_null, 0.95):+.5f}, p={p_perm:.4f}")
    out["p_perm"], out["perm_p95"] = p_perm, float(np.quantile(perm_null, 0.95))

    # Cross-date session-swap control
    rng_sw = np.random.default_rng(SEED + 3)
    donors_by_bin: dict[int, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        donors_by_bin[n_nw_bin(r["n_nw"])].append(i)
    donor_pools = []
    for i, r in enumerate(rows):
        b = n_nw_bin(r["n_nw"])
        pool = [j for j in donors_by_bin[b] if rows[j]["date"] != r["date"]]
        if not pool:
            pool = [j for j in range(n) if rows[j]["date"] != r["date"]]
        donor_pools.append(pool)
    swap_null = np.zeros(n_swap, dtype=float)
    for sw_i in range(n_swap):
        vsw = np.array([v_feat[donor_pools[i][int(rng_sw.integers(len(donor_pools[i])))]] for i in range(n)], dtype=float)
        swap_null[sw_i] = lodo_cv(X0, np.column_stack([X0, vsw]), y, dates_arr, lam=RIDGE)["delta_ll_date"]
    swap_p95 = float(np.quantile(swap_null, 0.95))
    p_swap = float((1 + np.sum(swap_null >= d_ll - 1e-12)) / (1 + n_swap))
    print(f"  Cross-date session swap ({n_swap}): median={np.median(swap_null):+.5f}, p95={swap_p95:+.5f}, p={p_swap:.4f}")
    out["p_swap"], out["swap_p95"] = p_swap, swap_p95

    # Secondary physical-separation predictors
    print("  Secondary physical cues (same M0 & LODO CV):")
    for col, nm in [
        ("log2_1p_v_gt272", "log2(1+V_gt272) [T-748 safe]"),
        ("o_overlap", "O_overlap [phys simultaneous]"),
        ("v_pair", "V_pair [Simpson prob]"),
        ("v_tol15", "V_tol15 [0.15 ms]"),
        ("v_tol20", "V_tol20 [0.20 ms]"),
    ]:
        vf = np.array([float(r[col]) for r in rows], dtype=float)
        if np.std(vf) < 1e-12:
            print(f"    {nm}: constant")
            continue
        rr = lodo_cv(X0, np.column_stack([X0, vf]), y, dates_arr, lam=RIDGE)
        print(f"    {nm:32s}: dLL={rr['delta_ll_date']:+.5f}, coef>0: {sum(c>0 for c in rr['coefs'])}/{len(rr['coefs'])}")
    vf_bin = (v_raw >= 2).astype(float)
    rr_b = lodo_cv(X0, np.column_stack([X0, vf_bin]), y, dates_arr, lam=RIDGE)
    print(f"    {'I[V_ipi >= 2] binary':32s}: dLL={rr_b['delta_ll_date']:+.5f}, coef>0: {sum(c>0 for c in rr_b['coefs'])}/{len(rr_b['coefs'])}")

    # Planted-effect power curve (gates 1, 2, 3, 5)
    power: dict[float, float] = {}
    if n_power > 0:
        rng_pw = np.random.default_rng(SEED + 4)
        p0_clip = np.clip(res["p0"], 0.02, 0.98)
        logit_p0 = np.log(p0_clip / (1.0 - p0_clip))
        vc = v_feat - v_feat.mean()
        for or_val in (1.5, 2.0, 3.0, 5.0):
            b_true = math.log(or_val)
            probs = 1.0 / (1.0 + np.exp(-(logit_p0 + b_true * vc)))
            hits = 0
            for _ in range(n_power):
                ys = (rng_pw.random(n) < probs).astype(float)
                if ys.sum() < 2 or ys.sum() > n - 2:
                    continue
                r_sim = lodo_cv(X0, X1, ys, dates_arr, lam=RIDGE)
                r_sim_nd = lodo_cv(X0[m_nd], X1[m_nd], ys[m_nd], dates_arr[m_nd], lam=RIDGE)
                g1 = r_sim["delta_ll_date"] > 0.010
                g2 = sum(r_sim["by_date_delta_ll"][d] > 0.0 for d in info_dates) >= 0.70 * len(info_dates)
                g3 = r_sim["frac_pos_coef"] >= 0.80
                g5 = r_sim_nd["delta_ll_date"] > 0.0
                hits += int(g1 and g2 and g3 and g5)
            power[or_val] = hits / n_power
        print("  Planted power (gates 1,2,3,5): " + ", ".join(f"OR={k}:{v:.2f}" for k, v in power.items()))
    out["power"] = power

    # Verdict under frozen rule
    if n < 40 or len(info_dates) < 6 or n_pos < 10 or n_neg < 10:
        verdict = "INCONCLUSIVE (EVIDENCE GAP)"
    else:
        g1 = d_ll > 0.010
        g2 = info_pos >= 0.70 * len(info_dates)
        g3 = res["frac_pos_coef"] >= 0.80
        g4 = (p_shift < 0.05) and (p_perm < 0.05) and (d_ll > swap_p95)
        g5 = res_nd["delta_ll_date"] > 0.0
        g6 = (d_ll > res_fut["delta_ll_date"]) and (math.isnan(past_dll) or d_ll > past_dll)
        print(f"  Gates: G1={g1} G2={g2} G3={g3} G4={g4} G5={g5} G6={g6}")
        if g1 and g2 and g3 and g4 and g5 and g6:
            verdict = "SUPPORTED (EXPLORATORY, REUSED DATES)"
        elif power.get(3.0, 0.0) >= 0.80 or (d_ll <= 0.0 and ci_hi < 0.010):
            verdict = "FAILED (EXPLORATORY, REUSED DATES)"
        else:
            verdict = "INCONCLUSIVE (LOW POWER, EXPLORATORY)"
    print(f"VERDICT [{label}]: {verdict}")
    out["verdict"] = verdict
    return out


TSV_COLS = [
    "tag",
    "date",
    "anchor_line",
    "t0",
    "is_dev",
    "post_skip",
    "shallow",
    "not_descending",
    "y_dive",
    "y_long",
    "y_past",
    "past_covered",
    "n_nw",
    "span_s",
    "nw_rate_min",
    "n_own",
    "own_called_60s",
    "v_ipi",
    "log2_v_ipi",
    "v_gt272",
    "log2_1p_v_gt272",
    "v_tol15",
    "v_tol20",
    "v_pair",
    "o_overlap",
    "fut_n_nw",
    "fut_v_ipi",
    "log2_fut_v",
    "depth_m",
    "v_speed_60s",
    "v_speed_10s",
    "pitch_mean_10s",
    "cos_roll_10s",
    "sin_roll_10s",
    "roll_std_10s",
    "min_since_deep",
]


def write_tsv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(TSV_COLS)
        for r in rows:
            vals = []
            for c in TSV_COLS:
                v = r[c]
                vals.append(f"{v:.6f}" if isinstance(v, float) else v)
            w.writerow(vals)


def self_test() -> None:
    # Verify exact clustering, positive-gap recovery, logistic solver, and planted recovery
    ipis = [Fraction("2.80"), Fraction("2.89"), Fraction("2.90"), Fraction("3.05")]
    assert cluster_count_exact(ipis, IPI_TOL) == 2
    assert cluster_count_exact([Fraction("2.80"), Fraction("2.90")], IPI_TOL) == 1
    assert cluster_count_exact([Fraction("2.80"), Fraction("2.9001")], IPI_TOL) == 2
    assert abs(pair_distinct_prob([Fraction("2.8"), Fraction("2.8"), Fraction("3.5")]) - 2 / 3) < 1e-12

    rng = np.random.default_rng(7)
    n = 160
    dates = np.array([f"2020-01-{1 + (i % 8):02d}" for i in range(n)])
    X0 = rng.normal(size=(n, 4))
    v = rng.integers(0, 3, size=n).astype(float)
    prob = 1.0 / (1.0 + np.exp(-(-0.2 + 0.3 * X0[:, 0] + 2.0 * (v - 1.0))))
    y = (rng.random(n) < prob).astype(float)
    r = lodo_cv(X0, np.column_stack([X0, v]), y, dates, lam=2.0)
    assert r["delta_ll_date"] > 0.10, f"Expected strong planted gain, got {r['delta_ll_date']}"
    assert r["frac_pos_coef"] == 1.0
    print("self-test OK:", f"planted dLL={r['delta_ll_date']:+.4f}, coefs all positive")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", type=Path)
    ap.add_argument("--s06-dir", type=Path)
    ap.add_argument("--stream-s06", action="store_true")
    ap.add_argument("--tmp-dir", type=Path, default=Path("tmp-s06"))
    ap.add_argument("--out-tsv", type=Path)
    ap.add_argument("--out-sha", type=Path)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--n-shift", type=int, default=1000)
    ap.add_argument("--n-perm", type=int, default=1000)
    ap.add_argument("--n-swap", type=int, default=200)
    ap.add_argument("--n-power", type=int, default=200)
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return
    if args.s19a is None or (args.s06_dir is None and not args.stream_s06):
        ap.error("Provide --s19a and either --s06-dir or --stream-s06")

    repo_root = Path(__file__).resolve().parent.parent
    known = load_known_s06_hashes(repo_root)
    by_tag, dates, wearer_ipi, counts = load_s19a(args.s19a)
    print(f"Loaded S19A: {counts['s19a_rows']} rows, {len(by_tag)} tags, {len(set(dates.values()))} dates")
    used_sha: list[tuple[str, str]] = [(S19A_SHA, "S19A/dswp-2014-2016-retagged-maor-2025.csv")]

    loc = None
    zip_entries: dict[str, tuple[int, int, int, int]] = {}
    if args.stream_s06:
        args.tmp_dir.mkdir(parents=True, exist_ok=True)
        loc, zip_entries = get_s06_zip_index()
        print(f"Connected to S06 v2 zip: {len(zip_entries)} .mat entries indexed")

    all_anchors: list[dict] = []
    nw_meta_by_tag: dict[str, list[dict]] = {}
    for tag in sorted(by_tag):
        if tag not in wearer_ipi:
            counts["tags_no_wearer_ipi"] += 1
            print(f"  skip {tag} ({dates[tag]}): no focal wearer IPI")
            continue
        dt = dates[tag]
        cands = mat_name_candidates(tag, dt)
        tmp_mat: Path | None = None
        mat_path: Path | None = None
        mat_name: str | None = None
        if args.s06_dir is not None:
            for c in cands:
                p = args.s06_dir / c
                if p.exists():
                    mat_path, mat_name = p, c
                    break
        else:
            for c in cands:
                if c in zip_entries:
                    mat_name = c
                    tmp_mat = args.tmp_dir / c
                    stream_zip_member(loc, zip_entries[c], tmp_mat)
                    mat_path = tmp_mat
                    break
        if mat_path is None or mat_name is None:
            counts["tags_missing_s06"] += 1
            print(f"  skip {tag} ({dt}): no S06 mat file found")
            continue
        try:
            digest = sha256_file(mat_path)
            if mat_name in known and known[mat_name] != digest:
                raise SystemExit(f"{mat_name}: SHA-256 mismatch {digest} != {known[mat_name]}")
            used_sha.append((digest, f"S06/{mat_name}"))
            depth, pitch_rad, roll_rad, fs, unit = load_prh(mat_path, tag)
            anchors, nw_meta = build_tag_anchors(tag, dt, by_tag[tag], wearer_ipi[tag], depth, pitch_rad, roll_rad, fs, counts)
            nw_meta_by_tag[tag] = nw_meta
            all_anchors.extend(anchors)
            sh_n = sum(a["shallow"] for a in anchors)
            sh_y = sum(a["y_dive"] for a in anchors if a["shallow"])
            print(f"  {dt} {tag:6s} ({mat_name}, fs={fs}, ang={unit}): anchors={len(anchors):2d} (shallow={sh_n:2d}, dives={sh_y:2d}), sha={digest[:12]}...")
        finally:
            if tmp_mat is not None and tmp_mat.exists():
                tmp_mat.unlink()

    print("\n=== Funnel counts ===")
    for k in sorted(counts):
        print(f"  {k}: {counts[k]}")

    if args.out_tsv is not None:
        write_tsv(args.out_tsv, all_anchors)
        print(f"\nWrote {len(all_anchors)} derived anchor rows to {args.out_tsv}")
    if args.out_sha is not None:
        args.out_sha.parent.mkdir(parents=True, exist_ok=True)
        with open(args.out_sha, "w", encoding="utf-8") as f:
            for dg, nm in used_sha:
                f.write(f"{dg}  {nm}\n")
        print(f"Wrote {len(used_sha)} checksums to {args.out_sha}")

    shallow = [a for a in all_anchors if a["shallow"] == 1]
    res_primary = analyze_cohort(
        shallow,
        nw_meta_by_tag,
        n_shift=args.n_shift,
        n_perm=args.n_perm,
        n_swap=args.n_swap,
        n_power=args.n_power,
        label="PRIMARY: Shallow pre-decision (depth < 20 m, Y_dive 20->300 m in 900 s)",
    )

    # Secondary A: All depths
    analyze_cohort(
        all_anchors,
        nw_meta_by_tag,
        n_shift=args.n_shift,
        n_perm=args.n_perm,
        n_swap=args.n_swap,
        n_power=0,
        label="SECONDARY A: All depths (with kinematics in M0, Y_dive)",
    ) if len(all_anchors) >= 20 else None

    # Secondary B: Not already descending (<20 m, v10<0.5, pitch>-20)
    nd_rows = [a for a in shallow if a["not_descending"] == 1]
    if len(nd_rows) >= 20 and len({a["y_dive"] for a in nd_rows}) == 2:
        analyze_cohort(
            nd_rows,
            nw_meta_by_tag,
            n_shift=min(args.n_shift, 500),
            n_perm=min(args.n_perm, 500),
            n_swap=args.n_swap,
            n_power=0,
            label="SECONDARY B: Strictly not-already-descending (depth<20, v10<0.5, pitch>-20)",
        )

    # Secondary C: Long excursion (>=20 min below 10 m) on shallow anchors
    long_rows = [dict(a, y_dive=int(a["y_long"])) for a in shallow if a["y_long"] != ""]
    if len(long_rows) >= 20 and len({a["y_dive"] for a in long_rows}) == 2:
        analyze_cohort(
            long_rows,
            nw_meta_by_tag,
            n_shift=min(args.n_shift, 500),
            n_perm=min(args.n_perm, 500),
            n_swap=args.n_swap,
            n_power=0,
            label="SECONDARY C: Shallow anchors, Y_long (>=20 min below 10 m)",
        )

    # Secondary D: One tag per date (DEV + max rows)
    one_per_date = [a for a in shallow if a["tag"] in _pick_one_per_date(by_tag, dates)]
    if len(one_per_date) >= 20 and len({a["y_dive"] for a in one_per_date}) == 2:
        analyze_cohort(
            one_per_date,
            nw_meta_by_tag,
            run_nulls=False,
            label="SECONDARY D: Shallow, one tag per date (DEV + max rows)",
        )

    # Secondary E: Exclude clock-skip tags post-skip
    noskip = [a for a in shallow if a["post_skip"] == 0]
    if len(noskip) != len(shallow) and len(noskip) >= 20:
        analyze_cohort(
            noskip,
            nw_meta_by_tag,
            run_nulls=False,
            label="SECONDARY E: Shallow, excluding sw091a/sw078c post-skip",
        )

    # Secondary F: Ridge penalty sensitivity on Primary
    if len(shallow) >= 20 and len({a["y_dive"] for a in shallow}) == 2:
        print("\n=== SECONDARY F: Ridge lambda sensitivity (Primary shallow) ===")
        d_arr = np.array([a["date"] for a in shallow])
        y_arr = np.array([float(a["y_dive"]) for a in shallow])
        X0 = np.array([[float(a[c]) for c in M0_COLS] for a in shallow])
        X1 = np.column_stack([X0, [float(a["log2_v_ipi"]) for a in shallow]])
        for lam in (1.0, 5.0, 10.0, 30.0):
            rr = lodo_cv(X0, X1, y_arr, d_arr, lam=lam)
            print(f"  lambda={lam:4.1f}: LL0={rr['ll0_date']:.5f} LL1={rr['ll1_date']:.5f} dLL={rr['delta_ll_date']:+.5f} pos_folds={sum(c>0 for c in rr['coefs'])}/{len(rr['coefs'])}")

    print(f"\nFINAL PRIMARY VERDICT: {res_primary['verdict']}")


def _pick_one_per_date(by_tag: dict[str, list[dict]], dates: dict[str, str]) -> set[str]:
    dev_dates = {dates[t] for t in DEV_TAGS if t in dates}
    later: dict[str, list[str]] = defaultdict(list)
    for t in by_tag:
        if t == "sw133b":
            continue
        if dates[t] not in dev_dates:
            later[dates[t]].append(t)
    chosen = set(DEV_TAGS)
    for _, ts in later.items():
        chosen.add(max(sorted(ts), key=lambda t: len(by_tag[t])))
    return chosen


if __name__ == "__main__":
    main()
