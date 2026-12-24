#!/usr/bin/env python3
"""Frozen extractor for ADEON 375-512 kHz wideband IPI across 3 seasons (2017-2020).

Reads the committed 4-ch 3D track minutes tables in experiments/adeon/
(season-minutes.csv, first-minutes.csv, vertical-minutes.csv), deterministically selects
one primary 4-ch recording per station-day, streams <= 20 MiB of the bracketing 375 kHz
(2017-2018) or 512 kHz (2018-2020) single-channel AMAR FLACs from public NOAA NCEI GCS,
pins exact SHA-256 checksums of the streamed byte prefixes, and writes derived IPI features
(no raw audio) to experiments/adeon-wideband-ipi-days.csv and experiments/adeon-wideband-ipi.sha256.

Requires: Python 3.11+, numpy, scipy, ffmpeg on PATH.
Plan: experiments/adeon-wideband-ipi-plan.md
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures
import csv
import datetime as dt
import hashlib
import json
import math
import ssl
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

REPO_ROOT = Path(__file__).resolve().parents[1]
ADEON_DIR = REPO_ROOT / "experiments" / "adeon"
API_BASE = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
RAW_BASE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
CTX = ssl.create_default_context()

# Frozen constants (experiments/adeon-wideband-ipi-plan.md Section 3)
MAX_PREFIX_BYTES = 20 * 1024 * 1024  # 20 MiB exact prefix (or full file if smaller)
TARGET_SR = 64000
MAX_DECODE_S = 50.0
MIN_DECODE_S = 5.0
DET_DS = 16                # 0.25 ms bins at 64 kHz
DET_RATIO = 40.0
DET_HI_RATIO = 3.0
DET_MIN_SEP_BINS = int(0.08 * (TARGET_SR / DET_DS))  # 80 ms = 320 bins
MIN_CLICKS = 8
MAX_SEL_CLICKS = 150
MIN_SNR_DB = 18.0
FALLBACK_TOP_CLICKS = 40
NFFT = 2048
PRE_SAMP = int(0.002 * TARGET_SR)   # 128 samples = 2.0 ms
POST_SAMP = int(0.018 * TARGET_SR)  # 1152 samples = 18.0 ms
LO_LAG = int(0.0020 * TARGET_SR)    # 128 -> 2.000 ms
HI_LAG = int(0.0085 * TARGET_SR)    # 544 -> 8.500 ms (exclusive)
PEAK_DIST_SAMP = int(0.0004 * TARGET_SR)  # 25 samples (~0.39 ms)
Z_GATE_PRIMARY = 4.5
AGREE_TOL_MS = 0.50

# Exact HF audio directories on NOAA NCEI GCS (verified metadata-only before freeze)
HF_DIRS = {
    ("ble", "AMAR501"): "adeon/audio/ble/adeon_ble_amar501.9/audio/",
    ("ble", "AMAR508"): "adeon/audio/ble/adeon_ble_amar508.9/audio/",
    ("wil", "AMAR511"): "adeon/audio/wil/adeon_wil_amar511.9/audio/",
    ("wil", "AMAR379"): "adeon/audio/wil/adeon_wil_amar379.9/audio/",
    ("ble", "AMAR384"): "adeon/audio/ble/adeon_ble_amar384.1.512/audio/",
    ("sav", "AMAR509"): "adeon/audio/sav/adeon_sav_amar509.1.512/audio/",
    ("wil", "AMAR504"): "adeon/audio/wil/adeon_wil_amar504.1.512/audio/",
    ("ble", "AMAR705"): "adeon/audio/ble/adeon_ble_amar705.1.512/audio/",
    ("sav", "AMAR679"): "adeon/audio/sav/adeon_sav_amar679.1.512/audio/",
    ("wil", "AMAR532"): "adeon/audio/wil/adeon_wil_amar532.1.512/audio/",
    ("chb", "AMAR706"): "adeon/audio/chb/adeon_chb_amar706.1.512/audio/",
}

# Station-days whose 2019-2020 512 kHz files had broadband species spectra checked in prior audit
PRIOR_PEEK_S3_DAYS = frozenset({
    "ble20200113", "ble20200626", "ble20200706",
    "sav20200402", "sav20200412", "sav20200817",
    "wil20191026", "wil20191110", "wil20191122", "wil20191125",
    "wil20191127", "wil20191201", "wil20200511",
    "chb20200224", "chb20200513", "chb20200531", "chb20200603", "chb20200808",
})


def parse_ts(fn: str) -> dt.datetime:
    for part in fn.split("."):
        if len(part) >= 15 and part[8] == "T" and part[:8].isdigit():
            return dt.datetime.strptime(part[:15], "%Y%m%dT%H%M%S")
    raise ValueError(f"cannot parse timestamp from {fn}")


def http_get(url: str, headers: dict[str, str], retries: int = 4, timeout: int = 60) -> bytes:
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout, context=CTX) as resp:
                return resp.read()
        except Exception as exc:
            last_err = exc
            if attempt + 1 < retries:
                time.sleep(1.5 * (2 ** attempt))
    raise RuntimeError(f"GET failed after {retries} tries: {url} ({last_err})")


def list_gcs_day(prefix: str, amar: str, ymd: str) -> list[tuple[str, int]]:
    out: list[tuple[str, int]] = []
    for pat in (f"{prefix}{amar}.{ymd}", f"{prefix}{amar}.9.{ymd}"):
        url = API_BASE + "?" + urllib.parse.urlencode(
            {"prefix": pat, "maxResults": 300, "fields": "items(name,size)"}
        )
        raw = http_get(url, {"User-Agent": "whales2human-adeon-ipi/1.0"}, timeout=30)
        items = json.loads(raw.decode("utf-8")).get("items", [])
        for it in items:
            nm = it["name"]
            if nm.endswith(".flac"):
                out.append((nm, int(it.get("size", 0))))
        if out:
            break
    return sorted(set(out))


def build_station_day_manifest() -> list[dict]:
    """Deterministically build the 249-day manifest from committed ADEON minutes tables."""
    season_specs = [
        ("2017-2018", ADEON_DIR / "season-minutes.csv"),
        ("2018-2019", ADEON_DIR / "first-minutes.csv"),
        ("2019-2020", ADEON_DIR / "vertical-minutes.csv"),
    ]
    manifest: list[dict] = []
    for season, path in season_specs:
        by_sd_rec: dict[str, dict[str, dict]] = collections.defaultdict(
            lambda: collections.defaultdict(
                lambda: {"whales": set(), "depths": [], "ranges": [], "minutes": 0, "by_w": collections.defaultdict(list)}
            )
        )
        with path.open(newline="") as f:
            for r in csv.DictReader(f):
                sd = r["station_day"]
                rec = r["recording"]
                d = by_sd_rec[sd][rec]
                d["whales"].add(r["whale"])
                d["depths"].append(float(r["depth"]))
                d["ranges"].append(float(r["range"]))
                d["minutes"] = int(r["minutes"])
                d["by_w"][r["whale"]].append((int(r["minute"]), float(r["depth"])))

        for sd in sorted(by_sd_rec):
            site = sd[:3]
            ymd = sd[3:]
            recs = by_sd_rec[sd]
            day_max_whales = max(len(v["whales"]) for v in recs.values())
            # Deterministic primary selection: max n_whales, max n_whale_minutes, earliest filename
            primary_rec = min(
                recs.keys(),
                key=lambda rec: (-len(recs[rec]["whales"]), -len(recs[rec]["depths"]), rec),
            )
            info = recs[primary_rec]
            amar = primary_rec.split(".")[0]
            nw = len(info["whales"])
            single_dz = ""
            if nw == 1:
                pts = sorted(next(iter(info["by_w"].values())))
                if len(pts) >= 3:
                    single_dz = f"{pts[-1][1] - pts[0][1]:.2f}"

            if season == "2018-2019" and site == "ble" and "20181101" <= ymd <= "20190131":
                split = "DEV"
            elif season == "2019-2020" and sd in PRIOR_PEEK_S3_DAYS:
                split = "BLIND_PEEKED"
            else:
                split = "BLIND_UNTOUCHED"

            manifest.append({
                "season": season,
                "split": split,
                "station_day": sd,
                "site": site,
                "date": f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:8]}",
                "amar": amar,
                "primary_recording": primary_rec,
                "rec_minutes": info["minutes"],
                "n_recs_day": len(recs),
                "n_whales": nw,
                "day_max_whales": day_max_whales,
                "n_whale_minutes": len(info["depths"]),
                "med_depth_m": round(float(np.median(info["depths"])), 2),
                "med_range_m": round(float(np.median(info["ranges"])), 1),
                "single_dz_m": single_dz,
            })
    return manifest


def resolve_hf_brackets(manifest: list[dict]) -> list[dict]:
    """List GCS HF directories per (site, amar, ymd) and match exact before/after HF files."""
    # Gather unique (site, amar, ymd) keys (including adjacent UTC days for midnight crossings)
    keys: set[tuple[str, str, str]] = set()
    for row in manifest:
        t_rec = parse_ts(row["primary_recording"])
        base_d = t_rec.date()
        keys.add((row["site"], row["amar"], base_d.strftime("%Y%m%d")))
        if t_rec.hour == 0 and t_rec.minute < 30:
            keys.add((row["site"], row["amar"], (base_d - dt.timedelta(days=1)).strftime("%Y%m%d")))
        if t_rec.hour == 23 and t_rec.minute >= 20:
            keys.add((row["site"], row["amar"], (base_d + dt.timedelta(days=1)).strftime("%Y%m%d")))

    day_cache: dict[tuple[str, str, str], list[tuple[str, int]]] = {}

    def _fetch_key(k: tuple[str, str, str]) -> tuple[tuple[str, str, str], list[tuple[str, int]]]:
        site, amar, ymd = k
        return k, list_gcs_day(HF_DIRS[(site, amar)], amar, ymd)

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        for k, files in ex.map(_fetch_key, sorted(keys)):
            day_cache[k] = files

    for row in manifest:
        t_rec = parse_ts(row["primary_recording"])
        d_rec = 60.0 * row["rec_minutes"]
        base_d = t_rec.date()
        cands: list[tuple[str, int]] = []
        for delta in (-1, 0, 1):
            k = (row["site"], row["amar"], (base_d + dt.timedelta(days=delta)).strftime("%Y%m%d"))
            cands.extend(day_cache.get(k, []))
        bef_cands = []
        aft_cands = []
        for obj, sz in cands:
            dt_s = (parse_ts(obj.split("/")[-1]) - t_rec).total_seconds()
            if -600.0 <= dt_s <= -10.0:
                bef_cands.append((dt_s, obj, sz))
            elif (d_rec - 30.0) <= dt_s <= (d_rec + 900.0):
                aft_cands.append((dt_s, obj, sz))
        bef = max(bef_cands, key=lambda x: x[0]) if bef_cands else None
        aft = min(aft_cands, key=lambda x: x[0]) if aft_cands else None
        row["bef_obj"] = bef[1] if bef else ""
        row["bef_dt_s"] = round(bef[0], 1) if bef else ""
        row["bef_full_size"] = bef[2] if bef else 0
        row["aft_obj"] = aft[1] if aft else ""
        row["aft_dt_s"] = round(aft[0], 1) if aft else ""
        row["aft_full_size"] = aft[2] if aft else 0
    return manifest


def parse_flac_sr(buf: bytes) -> int:
    if len(buf) < 42 or buf[:4] != b"fLaC":
        raise ValueError("missing fLaC STREAMINFO header")
    val = int.from_bytes(buf[18:26], "big")
    return (val >> 44) & 0xFFFFF


def zscore_curve(arr: list[np.ndarray], t_ms: np.ndarray) -> np.ndarray:
    m = np.mean(arr, axis=0)
    md = m - np.polyval(np.polyfit(t_ms, m, 2), t_ms)
    med = float(np.median(md))
    mad = 1.4826 * float(np.median(np.abs(md - med))) + 1e-12
    return (md - med) / mad


def analyze_hf_object(obj_name: str, full_size: int) -> dict:
    last_byte = min(full_size - 1, MAX_PREFIX_BYTES - 1) if full_size > 0 else MAX_PREFIX_BYTES - 1
    url = RAW_BASE + urllib.parse.quote(obj_name)
    buf = http_get(
        url,
        {"User-Agent": "whales2human-adeon-ipi/1.0", "Range": f"bytes=0-{last_byte}"},
        retries=4,
        timeout=75,
    )
    sha256_hex = hashlib.sha256(buf).hexdigest()
    bytes_read = len(buf)
    raw_sr = parse_flac_sr(buf)

    cmd = [
        "ffmpeg", "-v", "error", "-f", "flac", "-i", "pipe:0",
        "-t", str(MAX_DECODE_S), "-ar", str(TARGET_SR),
        "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1",
    ]
    proc = subprocess.run(cmd, input=buf, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    x = np.frombuffer(proc.stdout, dtype=np.float32).astype(np.float64)
    dur_s = len(x) / TARGET_SR
    base_res = {
        "obj": obj_name,
        "raw_sr": raw_sr,
        "full_size": full_size,
        "bytes_read": bytes_read,
        "sha256_prefix": sha256_hex,
        "dur_s": round(dur_s, 2),
        "n_det": 0,
        "n_sel": 0,
        "med_snr_db": "",
        "ipi_ms": "",
        "z_joint_h": "",
        "cep_ipi_ms": "",
        "z_cep_h": "",
        "z_eac_at_peak": "",
        "lg_nonharm_ms": "",
        "lg_nonharm_z": "",
        "quiet_z_joint_h": "",
    }
    if dur_s < MIN_DECODE_S:
        return base_res

    sos_lo = butter(4, [2000, 15000], "band", fs=TARGET_SR, output="sos")
    sos_hi = butter(4, [20000, 30000], "band", fs=TARGET_SR, output="sos")
    sos_hp = butter(4, 1800, "high", fs=TARGET_SR, output="sos")
    sos_wb = butter(4, [2000, 26000], "band", fs=TARGET_SR, output="sos")
    ylo = sosfiltfilt(sos_lo, x)
    yhi = sosfiltfilt(sos_hi, x)
    yhp = sosfiltfilt(sos_hp, x)
    ywb = sosfiltfilt(sos_wb, x)

    n_bins = len(ylo) // DET_DS
    elo = (ylo[: n_bins * DET_DS] ** 2).reshape(n_bins, DET_DS).mean(axis=1)
    ehi = (yhi[: n_bins * DET_DS] ** 2).reshape(n_bins, DET_DS).mean(axis=1)
    med_lo = float(np.median(elo))
    t_ms = np.arange(LO_LAG, HI_LAG) / TARGET_SR * 1000.0
    win_h = np.hanning(PRE_SAMP + POST_SAMP)

    # Quiet noise-floor null control (50 lowest-energy windows)
    step_q = max(1, len(elo) // 200)
    qbins = np.argsort(elo)[::step_q][:50]
    qc, qe = [], []
    for qb in qbins:
        pk = int(qb * DET_DS + DET_DS // 2)
        if PRE_SAMP <= pk < len(yhp) - POST_SAMP:
            seg_hp = yhp[pk - PRE_SAMP : pk + POST_SAMP] * win_h
            qc.append(np.fft.irfft(np.log(np.abs(np.fft.rfft(seg_hp, NFFT)) ** 2 + 1e-12))[LO_LAG:HI_LAG])
            env = np.abs(hilbert(ywb[pk - PRE_SAMP : pk + POST_SAMP]))
            env -= env.mean()
            ac = np.fft.irfft(np.abs(np.fft.rfft(env, NFFT)) ** 2)
            ac /= ac[0] + 1e-30
            qe.append(ac[LO_LAG:HI_LAG])
    if len(qc) >= 10:
        qzj = (zscore_curve(qc, t_ms) + 0.5 * zscore_curve(qe, t_ms)) / math.sqrt(1.25)
        qlp, _ = find_peaks(qzj, distance=PEAK_DIST_SAMP)
        if len(qlp):
            base_res["quiet_z_joint_h"] = round(float(np.max(qzj[qlp])), 3)

    # Sperm-whale click detection
    pks: list[int] = []
    snrs: list[float] = []
    last = -100000
    thr = DET_RATIO * med_lo
    for i in range(1, n_bins - 1):
        ei = elo[i]
        if ei > thr and ei >= elo[i - 1] and ei > elo[i + 1]:
            if i - last > DET_MIN_SEP_BINS and ei > DET_HI_RATIO * ehi[i]:
                pks.append(i * DET_DS + DET_DS // 2)
                snrs.append(10.0 * math.log10(float(ei) / (med_lo + 1e-30)))
                last = i

    base_res["n_det"] = len(pks)
    if len(pks) < MIN_CLICKS:
        return base_res

    ord_snr = np.argsort(snrs)[::-1]
    sel_idx = [int(i) for i in ord_snr if snrs[int(i)] >= MIN_SNR_DB][:MAX_SEL_CLICKS]
    if len(sel_idx) < MIN_CLICKS:
        sel_idx = [int(i) for i in ord_snr[: min(len(pks), FALLBACK_TOP_CLICKS)]]

    sc, se, sel_snrs = [], [], []
    for idx in sel_idx:
        pk = pks[idx]
        if PRE_SAMP <= pk < len(yhp) - POST_SAMP:
            seg_hp = yhp[pk - PRE_SAMP : pk + POST_SAMP] * win_h
            sc.append(np.fft.irfft(np.log(np.abs(np.fft.rfft(seg_hp, NFFT)) ** 2 + 1e-12))[LO_LAG:HI_LAG])
            env = np.abs(hilbert(ywb[pk - PRE_SAMP : pk + POST_SAMP]))
            env -= env.mean()
            ac = np.fft.irfft(np.abs(np.fft.rfft(env, NFFT)) ** 2)
            ac /= ac[0] + 1e-30
            se.append(ac[LO_LAG:HI_LAG])
            sel_snrs.append(snrs[idx])

    base_res["n_sel"] = len(sc)
    if len(sc) < MIN_CLICKS:
        return base_res
    base_res["med_snr_db"] = round(float(np.median(sel_snrs)), 2)

    zc = zscore_curve(sc, t_ms)
    ze = zscore_curve(se, t_ms)
    zj = (zc + 0.5 * ze) / math.sqrt(1.25)

    lp_j, _ = find_peaks(zj, distance=PEAK_DIST_SAMP)
    if len(lp_j):
        bj = int(lp_j[int(np.argmax(zj[lp_j]))])
        ipi_ms = float(t_ms[bj])
        base_res["ipi_ms"] = round(ipi_ms, 4)
        base_res["z_joint_h"] = round(float(zj[bj]), 3)
        base_res["z_eac_at_peak"] = round(float(ze[bj]), 3)
        # Non-harmonic large-whale secondary peak in [4.2, 8.2] ms
        lg_best_z = -1e9
        lg_best_ms = None
        for pos in lp_j:
            tm = float(t_ms[int(pos)])
            if 4.2 <= tm <= 8.2 and abs(tm - 2.0 * ipi_ms) > 0.30:
                zv = float(zj[int(pos)])
                if zv > lg_best_z:
                    lg_best_z = zv
                    lg_best_ms = tm
        if lg_best_ms is not None:
            base_res["lg_nonharm_ms"] = round(lg_best_ms, 4)
            base_res["lg_nonharm_z"] = round(lg_best_z, 3)

    lp_c, _ = find_peaks(zc, distance=PEAK_DIST_SAMP)
    if len(lp_c):
        bc = int(lp_c[int(np.argmax(zc[lp_c]))])
        base_res["cep_ipi_ms"] = round(float(t_ms[bc]), 4)
        base_res["z_cep_h"] = round(float(zc[bc]), 3)

    return base_res


def aggregate_day(row: dict, rb: dict | None, ra: dict | None) -> dict:
    out = dict(row)
    for pref, r in (("bef", rb), ("aft", ra)):
        for k in (
            "raw_sr", "bytes_read", "dur_s", "n_det", "n_sel", "med_snr_db",
            "ipi_ms", "z_joint_h", "cep_ipi_ms", "z_cep_h", "z_eac_at_peak",
            "lg_nonharm_ms", "lg_nonharm_z", "quiet_z_joint_h",
        ):
            out[f"{pref}_{k}"] = r[k] if r else ""

    def _f(v) -> float | None:
        return None if v == "" or v is None else float(v)

    ib, zb = _f(out["bef_ipi_ms"]), _f(out["bef_z_joint_h"])
    ia, za = _f(out["aft_ipi_ms"]), _f(out["aft_z_joint_h"])
    qb = ib is not None and zb is not None and zb >= Z_GATE_PRIMARY
    qa = ia is not None and za is not None and za >= Z_GATE_PRIMARY

    day_ipi = None
    day_z = None
    day_snr = None
    day_nsel = 0
    if qb and qa:
        if abs(ia - ib) <= AGREE_TOL_MS:
            day_ipi = 0.5 * (ib + ia)
            day_z = max(zb, za)
            day_snr = 0.5 * (_f(out["bef_med_snr_db"]) + _f(out["aft_med_snr_db"]))
            day_nsel = int(out["bef_n_sel"]) + int(out["aft_n_sel"])
        elif zb >= za:
            day_ipi, day_z, day_snr, day_nsel = ib, zb, _f(out["bef_med_snr_db"]), int(out["bef_n_sel"])
        else:
            day_ipi, day_z, day_snr, day_nsel = ia, za, _f(out["aft_med_snr_db"]), int(out["aft_n_sel"])
    elif qb:
        day_ipi, day_z, day_snr, day_nsel = ib, zb, _f(out["bef_med_snr_db"]), int(out["bef_n_sel"])
    elif qa:
        day_ipi, day_z, day_snr, day_nsel = ia, za, _f(out["aft_med_snr_db"]), int(out["aft_n_sel"])

    out["day_ipi_ms"] = round(day_ipi, 4) if day_ipi is not None else ""
    out["day_z_joint_h"] = round(day_z, 3) if day_z is not None else ""
    out["day_med_snr_db"] = round(day_snr, 2) if day_snr is not None else ""
    out["day_n_sel"] = day_nsel if day_ipi is not None else 0
    out["pair_both_qual"] = 1 if (qb and qa) else 0
    out["pair_dipi_ms"] = round(ia - ib, 4) if (qb and qa) else ""

    # Pure CEP-only aggregation (S3 sensitivity)
    cb, zcb = _f(out["bef_cep_ipi_ms"]), _f(out["bef_z_cep_h"])
    ca, zca = _f(out["aft_cep_ipi_ms"]), _f(out["aft_z_cep_h"])
    qcb = cb is not None and zcb is not None and zcb >= Z_GATE_PRIMARY
    qca = ca is not None and zca is not None and zca >= Z_GATE_PRIMARY
    cep_day = None
    if qcb and qca:
        cep_day = 0.5 * (cb + ca) if abs(ca - cb) <= AGREE_TOL_MS else (cb if zcb >= zca else ca)
    elif qcb:
        cep_day = cb
    elif qca:
        cep_day = ca
    out["day_cep_ipi_ms"] = round(cep_day, 4) if cep_day is not None else ""
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract frozen ADEON 375-512 kHz IPI features across 3 seasons.")
    parser.add_argument("--out-csv", type=Path, default=REPO_ROOT / "experiments" / "adeon-wideband-ipi-days.csv")
    parser.add_argument("--out-sha", type=Path, default=REPO_ROOT / "experiments" / "adeon-wideband-ipi.sha256")
    parser.add_argument("--workers", type=int, default=12)
    parser.add_argument("--dry-run", action="store_true", help="Resolve HF brackets only without streaming audio.")
    args = parser.parse_args()

    t0 = time.monotonic()
    manifest = build_station_day_manifest()
    print(f"Manifest built: {len(manifest)} station-days "
          f"(DEV={sum(1 for r in manifest if r['split']=='DEV')}, "
          f"BLIND_UNTOUCHED={sum(1 for r in manifest if r['split']=='BLIND_UNTOUCHED')}, "
          f"BLIND_PEEKED={sum(1 for r in manifest if r['split']=='BLIND_PEEKED')})", flush=True)

    manifest = resolve_hf_brackets(manifest)
    unique_objs: dict[str, int] = {}
    for row in manifest:
        if row["bef_obj"]:
            unique_objs[row["bef_obj"]] = row["bef_full_size"]
        if row["aft_obj"]:
            unique_objs[row["aft_obj"]] = row["aft_full_size"]
    n_bef = sum(1 for r in manifest if r["bef_obj"])
    n_aft = sum(1 for r in manifest if r["aft_obj"])
    print(f"Resolved HF brackets: before={n_bef}/{len(manifest)}, after={n_aft}/{len(manifest)}, unique_hf_files={len(unique_objs)}", flush=True)
    if args.dry_run:
        return 0

    results: dict[str, dict] = {}
    done = 0
    total = len(unique_objs)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        fut_to_obj = {ex.submit(analyze_hf_object, obj, sz): obj for obj, sz in sorted(unique_objs.items())}
        for fut in concurrent.futures.as_completed(fut_to_obj):
            obj = fut_to_obj[fut]
            results[obj] = fut.result()
            done += 1
            if done % 40 == 0 or done == total:
                print(f"  processed {done}/{total} HF files ({time.monotonic() - t0:.1f}s)", flush=True)

    rows_out = [
        aggregate_day(row, results.get(row["bef_obj"]), results.get(row["aft_obj"]))
        for row in manifest
    ]
    fieldnames = list(rows_out[0].keys())
    args.out_csv.parent.mkdir(parents=True, exist_ok=True)
    with args.out_csv.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows_out)

    with args.out_sha.open("w") as f:
        f.write("# SHA-256 checksums of exact byte prefixes streamed from gs://noaa-passive-bioacoustic/ (MAX_PREFIX_BYTES=20971520)\n")
        f.write("# Format: <sha256>  <gcs_object_path>  bytes=<bytes_read>/<full_size>\n")
        for obj in sorted(results):
            r = results[obj]
            f.write(f"{r['sha256_prefix']}  {obj}  bytes={r['bytes_read']}/{r['full_size']}\n")

    print(f"Wrote {len(rows_out)} rows -> {args.out_csv} and {len(results)} hashes -> {args.out_sha} in {time.monotonic() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
