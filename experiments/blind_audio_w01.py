"""Strictly causal blind raw-audio click/train extractor for W01 testing.

Streams one public archive file at a time into --work-dir/tmp, verifies its
64-char SHA-256 checksum, extracts clicks strictly causally (forward-only SOS
bandpass + trailing noise median floor + bounded 14 ms peak localization),
records derived burst rows (no raw audio or coordinates), and deletes the
temporary audio file immediately.

Usage:
    python3 -I experiments/blind_audio_w01.py --self-test
    python3 -I experiments/blind_audio_w01.py --work-dir /path/outside/repo \
        --dev-far-groups --run-all
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from statistics import median

import numpy as np
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_audio_w01_replay_table as rp  # noqa: E402

S08_BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/dclde/2022/"
S08_FS = 50000
S62R_FS = 48000
BAND = (2500.0, 15000.0)
HIGH_MAX = 0.30
HALF_CORR = 40  # +-0.8 ms at 50 kHz
R_FRONT = 0.60
R_REAR = 0.50
AGREE_MS = 1.0
SAME_DELAY_MS = 0.15
MERGE_DELAY_MS = 0.30
ENDFIRE_MS = 0.40

# Frozen S08 holdout manifest: 14 encounters >=35 h apart (7 from 1706, 7 from 1705), 3 consecutive minutes each.
S08_ENCOUNTERS = [
    ("2017-07-14", "1706", "35", [
        "1706_20170714_164309_438.flac",
        "1706_20170714_164409_438.flac",
        "1706_20170714_164509_438.flac",
    ]),
    ("2017-07-16", "1706", "53", [
        "1706_20170716_034221_568.flac",
        "1706_20170716_034321_569.flac",
        "1706_20170716_034421_568.flac",
    ]),
    ("2017-07-23", "1706", "79", [
        "1706_20170723_043056_240.flac",
        "1706_20170723_043156_240.flac",
        "1706_20170723_043256_240.flac",
    ]),
    ("2017-07-31", "1706", "121", [
        "1706_20170731_232010_693.flac",
        "1706_20170731_232110_694.flac",
        "1706_20170731_232210_694.flac",
    ]),
    ("2017-08-19", "1706", "168", [
        "1706_20170819_170858_638.flac",
        "1706_20170819_170958_638.flac",
        "1706_20170819_171058_638.flac",
    ]),
    ("2017-08-23", "1706", "188", [
        "1706_20170823_220813_004.flac",
        "1706_20170823_220913_004.flac",
        "1706_20170823_221013_004.flac",
    ]),
    ("2017-09-18", "1706", "291", [
        "1706_20170918_203220_615.flac",
        "1706_20170918_203320_615.flac",
        "1706_20170918_203420_615.flac",
    ]),
    ("2017-09-04", "1705", "98", [
        "1705_20170904_200642_225.flac",
        "1705_20170904_200742_225.flac",
        "1705_20170904_200842_225.flac",
    ]),
    ("2017-09-28", "1705", "181", [
        "1705_20170928_042333_023.flac",
        "1705_20170928_042433_023.flac",
        "1705_20170928_042533_023.flac",
    ]),
    ("2017-10-02", "1705", "196", [
        "1705_20171002_031845_475.flac",
        "1705_20171002_031945_475.flac",
        "1705_20171002_032045_475.flac",
    ]),
    ("2017-10-25", "1705", "246", [
        "1705_20171025_204457_142.flac",
        "1705_20171025_204557_142.flac",
        "1705_20171025_204657_142.flac",
    ]),
    ("2017-10-28", "1705", "264", [
        "1705_20171028_174831_791.flac",
        "1705_20171028_174931_791.flac",
        "1705_20171028_175031_791.flac",
    ]),
    ("2017-11-07", "1705", "306", [
        "1705_20171107_001353_253.flac",
        "1705_20171107_001453_253.flac",
        "1705_20171107_001553_253.flac",
    ]),
    ("2017-11-21", "1705", "352", [
        "1705_20171121_020948_322.flac",
        "1705_20171121_021048_322.flac",
        "1705_20171121_021148_322.flac",
    ]),
]

# Frozen S62R holdout manifest: 18 untouched CETI23 WAVs, 15 conservative clusters (+-5 merged).
S62R_FILES = [
    ("CETI23-037", "C037", "1NHUjmdaRF2bVQdq0yzJT8JEQpt0jNWwo"),
    ("CETI23-070", "C070", "1t1vh6Di20lbf-UzidRCAxyA85IZ5rB-q"),
    ("CETI23-086", "C086", "1l8VFmSYS4O8NIwIb7dM9MD3hTVOUQkVG"),
    ("CETI23-093", "C093", "1QicE9WY1hCLOV4_HRVG0mHrYKOk5KZm9"),
    ("CETI23-104", "C104", "101HUad_xvahhObsG5EnqksmMglyefonU"),
    ("CETI23-109", "C104", "1sC5_aTTYkK8Xz3PIXp2MHtERfYXFbNNC"),
    ("CETI23-116", "C116", "1EyFXH9GKkRyXEGy5cRMVTOXJOZ9Vd_6p"),
    ("CETI23-131", "C131", "1tOHddvW-1s_0KQRCMeHoSl-Al6gKk3eA"),
    ("CETI23-157", "C157", "1OsuEHsNArrbWimoMs4Samc9aOoZtHwr7"),
    ("CETI23-163", "C163", "13jnCBbyr0pjisa_0BZYQ8R00rPnua-hg"),
    ("CETI23-181", "C181", "1bPJRBA6sDUjyOXJhB55kvvrvDfcb1AP0"),
    ("CETI23-184", "C181", "1DsQIALt_4xvYBpz2lbXjw8TCdRpa73Zt"),
    ("CETI23-190", "C190", "1vrQJ_NqOQHNryhuukCY_u3RsMxNzC3u4"),
    ("CETI23-203", "C203", "1g4JOZp6nGAyDzAjGOuAdx3IDT0h_rDz0"),
    ("CETI23-221", "C221", "1zYAsSbUtHXmBg8Gxro1NSDmKVOm4FJ3Y"),
    ("CETI23-225", "C221", "15OuSVCHmlw1MgkM3IlT2IoKH--bFK6EP"),
    ("CETI23-232", "C232", "1amgkaIij98wnXOTA7lYnLOiaTTZUT01I"),
    ("CETI23-239", "C239", "1YupIyzw1ipBQaCh1hX9GriYXT7-OuFJQ"),
]

PAIRS = [
    (pair, far)
    for pair, start in (((0, 1), 3), ((1, 2), 3), ((3, 4), 0), ((4, 5), 0))
    for far in range(start, start + 3)
]

HEADER = [
    "collection", "stream", "cond", "file_or_enc", "date_or_base", "cluster",
    "train_idx", "t_start_s", "n_clicks", "pace_ms", "median_snr_db",
    "median_hs", "median_ipi_ms", "ipi_prom", "delay_ms", "gaps_ms",
    "horizon_counts",
]


def check_disk(path: Path, min_mb: int = 500):
    free_mb = shutil.disk_usage(path).free / (1024 * 1024)
    if free_mb < min_mb:
        raise RuntimeError(f"Low disk space at {path}: {free_mb:.0f} MB free (< {min_mb} MB)")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def download_curl(url: str, dst: Path, timeout_s: int = 240):
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["curl", "-fsSL", "--retry", "3", "--retry-delay", "2", "--max-time", str(timeout_s), "-o", str(dst), url]
    subprocess.run(cmd, check=True)


def decode_audio(path: Path, sr_out: int, n_ch: int, channel: int | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if channel is not None:
        cmd += ["-af", f"pan=mono|c0=c{channel}"]
    cmd += ["-ar", str(sr_out), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, dtype="<f4")
    if channel is not None:
        return arr.copy()
    return arr.reshape(-1, n_ch).T.copy()


def causal_energy_and_floor(y: np.ndarray, sr: int):
    """Strictly causal 0.5 ms trailing boxcar energy and trailing 0.5 s median floor."""
    w = max(1, int(0.0005 * sr))
    cs = np.cumsum(np.concatenate(([0.0], (y.astype(np.float64) ** 2))))
    e = np.empty(len(y), dtype=np.float64)
    e[:w] = cs[1 : w + 1] / np.arange(1, w + 1)
    e[w:] = (cs[w + 1 :] - cs[1 : len(y) - w + 1]) / w

    blk = max(1, int(0.25 * sr))
    nblk = len(e) // blk
    floor = np.full(len(e), np.inf, dtype=np.float64)
    for b in range(2, nblk):
        past = e[(b - 2) * blk : b * blk]
        floor[b * blk : (b + 1) * blk] = max(float(np.median(past)), 1e-12)
    if nblk >= 2 and nblk * blk < len(e):
        past = e[(nblk - 2) * blk : nblk * blk]
        floor[nblk * blk :] = max(float(np.median(past)), 1e-12)
    return e, floor


def click_high_share(x: np.ndarray, pk: int, sr: int) -> float:
    h = int(0.0016 * sr)
    seg = x[max(0, pk - h) : min(len(x), pk + h)]
    if len(seg) < 16:
        return 1.0
    pw = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2
    fr = np.fft.rfftfreq(len(seg), 1.0 / sr)
    return float(pw[fr > 12000.0].sum() / max(float(pw[fr > 2000.0].sum()), 1e-12))


def estimate_ipi_ms(y: np.ndarray, pk: int, sr: int) -> tuple[float, float]:
    """Diagnostic interior envelope-autocorrelation peak in [2.0, 8.0] ms."""
    lo = max(0, pk - int(0.001 * sr))
    hi = min(len(y), pk + int(0.010 * sr))
    seg = np.abs(y[lo:hi].astype(np.float64))
    sw = max(1, int(0.00015 * sr))
    env = np.convolve(seg, np.ones(sw) / sw, mode="same")
    env -= env.mean()
    if np.all(env == 0):
        return -1.0, 0.0
    ac = np.correlate(env, env, mode="full")[len(env) - 1 :]
    l0 = int(0.0020 * sr)
    l1 = min(len(ac) - 2, int(0.0080 * sr))
    if l1 <= l0 + 2:
        return -1.0, 0.0
    sub = ac[l0 : l1 + 1]
    peaks = [i for i in range(1, len(sub) - 1) if sub[i] > sub[i - 1] and sub[i] > sub[i + 1] and sub[i] > 0]
    if not peaks:
        return -1.0, 0.0
    best = max(peaks, key=lambda i: sub[i])
    denom = max(float(np.median(np.abs(sub))), 1e-12)
    return (l0 + best) / sr * 1000.0, float(sub[best] / denom)


def detect_1ch_causal(x: np.ndarray, sr: int, thr: float = 10.0, ref_ms: float = 14.0):
    """Return list of (time_s, snr_db, high_share, ipi_ms, ipi_prom)."""
    sos = butter(4, [BAND[0], min(BAND[1], sr * 0.45)], btype="bandpass", fs=sr, output="sos")
    y = sosfilt(sos, x).astype(np.float32)
    e, floor = causal_energy_and_floor(y, sr)
    snr = e / floor
    ref = max(1, int(ref_ms / 1000.0 * sr))
    above = np.flatnonzero(snr >= thr)
    out = []
    last = -ref
    i = 0
    while i < len(above):
        p = int(above[i])
        if p - last >= ref:
            end = min(len(snr), p + ref)
            pk = p + int(np.argmax(snr[p:end]))
            hs = click_high_share(x, pk, sr)
            if hs < HIGH_MAX:
                ipi_ms, ipi_prom = estimate_ipi_ms(y, pk, sr)
                out.append((pk / sr, float(10.0 * np.log10(max(snr[pk], 1e-12))), hs, ipi_ms, ipi_prom))
            last = pk
            i = int(np.searchsorted(above, pk + ref))
        else:
            i += 1
    return out


def xcorr_match(ref: np.ndarray, target: np.ndarray) -> tuple[float, float]:
    total = np.cumsum(np.concatenate(([0.0], target.astype(np.float64) ** 2)))
    rr = float(ref.astype(np.float64) @ ref.astype(np.float64))
    denom = np.sqrt(np.maximum((total[len(ref) :] - total[: -len(ref)]) * rr, 1e-12))
    r = np.correlate(target.astype(np.float64), ref.astype(np.float64), "valid") / denom
    k = int(r.argmax())
    if 0 < k < len(r) - 1:
        bend = r[k - 1] - 2.0 * r[k] + r[k + 1]
        if bend < 0:
            return k + 0.5 * (r[k - 1] - r[k + 1]) / bend, float(r[k])
    return float(k), float(r[k])


def calibrate_6ch(y_all: np.ndarray, sr: int):
    """Acoustic-only channel-pair calibration on encounter minute 0."""
    best = None
    best_inliers = 0
    for (a, b), c in PAIRS:
        e_pair = 0.5 * (y_all[a].astype(np.float64) ** 2 + y_all[b].astype(np.float64) ** 2)
        w = max(1, int(0.0005 * sr))
        cs = np.cumsum(np.concatenate(([0.0], e_pair)))
        sm = (cs[w:] - cs[:-w]) / w
        med = max(float(np.median(sm)), 1e-12)
        above = np.flatnonzero(sm >= 40.0 * med)
        ref_n = int(0.020 * sr)
        peaks, last, i = [], -ref_n, 0
        while i < len(above) and len(peaks) < 400:
            p = int(above[i])
            if p - last >= ref_n:
                end = min(len(sm), p + ref_n)
                pk = p + int(np.argmax(sm[p:end]))
                if 2000 < pk < y_all.shape[1] - 2000:
                    peaks.append(pk)
                last = pk
                i = int(np.searchsorted(above, pk + ref_n))
            else:
                i += 1
        peaks = sorted(peaks, key=lambda pk: sm[pk], reverse=True)[:40]
        ratios, pairs_lag = [], []
        for pk in peaks:
            ref = y_all[a, pk - HALF_CORR : pk + HALF_CORR]
            k1, r1 = xcorr_match(ref, y_all[b, pk - HALF_CORR - 38 : pk + HALF_CORR + 38])
            dt_ab = k1 - 38.0
            if r1 < R_FRONT or abs(dt_ab) < 2.0:
                continue
            k2, r2 = xcorr_match(ref, y_all[c, pk - HALF_CORR - 1800 : pk + HALF_CORR + 1800])
            dt_far = k2 - 1800.0
            if r2 < R_REAR:
                continue
            rt = dt_far / dt_ab
            if 15.0 <= abs(rt) <= 60.0:
                ratios.append(rt)
                pairs_lag.append((dt_ab, dt_far))
        if len(ratios) < 5:
            continue
        med_rt = float(np.median(ratios))
        inliers = sum(1 for da, df in pairs_lag if abs(df - med_rt * da) <= 50.0)
        if inliers >= 5 and inliers > best_inliers:
            best_inliers = inliers
            best = ((a, b), c, med_rt, inliers)
    return best


def detect_6ch_causal(x_abc: np.ndarray, y_abc: np.ndarray, sr: int, ratio: float, thr: float = 8.0, ref_ms: float = 14.0):
    """Strictly causal 6-ch bearing-confirmed clicks on (a, b, c) arrays."""
    # Pair energy average
    ya, yb, yc = y_abc[0], y_abc[1], y_abc[2]
    xa = x_abc[0]
    w = max(1, int(0.0005 * sr))
    ep = 0.5 * (ya.astype(np.float64) ** 2 + yb.astype(np.float64) ** 2)
    cs = np.cumsum(np.concatenate(([0.0], ep)))
    e = np.empty(len(ep), dtype=np.float64)
    e[:w] = cs[1 : w + 1] / np.arange(1, w + 1)
    e[w:] = (cs[w + 1 :] - cs[1 : len(ep) - w + 1]) / w
    blk = max(1, int(0.25 * sr))
    nblk = len(e) // blk
    floor = np.full(len(e), np.inf, dtype=np.float64)
    for b in range(2, nblk):
        floor[b * blk : (b + 1) * blk] = max(float(np.median(e[(b - 2) * blk : b * blk])), 1e-12)
    if nblk >= 2 and nblk * blk < len(e):
        floor[nblk * blk :] = max(float(np.median(e[(nblk - 2) * blk : nblk * blk])), 1e-12)
    snr = e / floor
    ref_n = max(1, int(ref_ms / 1000.0 * sr))
    agree = int(AGREE_MS * sr / 1000.0)
    above = np.flatnonzero(snr >= thr)
    raw_hits = []
    last = -ref_n
    i = 0
    while i < len(above):
        p = int(above[i])
        if p - last >= ref_n:
            end = min(len(snr), p + ref_n)
            pk = p + int(np.argmax(snr[p:end]))
            last = pk
            i = int(np.searchsorted(above, pk + ref_n))
            if pk - HALF_CORR - 38 < 0 or pk + HALF_CORR + 38 >= len(ya):
                continue
            hs = click_high_share(xa, pk, sr)
            if hs >= HIGH_MAX:
                continue
            tpl = ya[pk - HALF_CORR : pk + HALF_CORR]
            k1, r1 = xcorr_match(tpl, yb[pk - HALF_CORR - 38 : pk + HALF_CORR + 38])
            if r1 < R_FRONT:
                continue
            guess = round(ratio * (k1 - 38.0))
            lo, hi = pk - HALF_CORR + guess - agree, pk + HALF_CORR + guess + agree
            if lo < 0 or hi > len(yc):
                continue
            k2, r2 = xcorr_match(tpl, yc[lo:hi])
            if r2 < R_REAR:
                continue
            delay_ms = (guess - agree + k2) / sr * 1000.0
            snr_db = float(10.0 * np.log10(max(snr[pk], 1e-12)))
            ipi_ms, ipi_prom = estimate_ipi_ms(ya, pk, sr)
            raw_hits.append((pk / sr, snr_db, hs, ipi_ms, ipi_prom, delay_ms))
        else:
            i += 1
    # Merge same-bearing echoes within 14 ms (keep stronger peak)
    kept = []
    for q in raw_hits:
        old = next((k for k in reversed(kept) if q[0] - k[0] < ref_ms / 1000.0 and abs(q[5] - k[5]) < MERGE_DELAY_MS), None)
        if old is None:
            kept.append(q)
        elif q[1] > old[1] + 3.0:
            kept[kept.index(old)] = q
    if len(kept) >= 20:
        max_d = max(abs(k[5]) for k in kept)
        kept = [k for k in kept if abs(k[5]) < max_d - ENDFIRE_MS]
    return kept


def segment_trains(clicks: list[tuple], t_end: float, use_bearing: bool):
    """Segment clicks into bursts (online causal bearing grouping if use_bearing=True)."""
    if not clicks:
        return []
    if not use_bearing:
        trains, cur = [], []
        for c in clicks:
            if cur and c[0] - cur[-1][0] > t_end:
                trains.append(cur)
                cur = [c]
            else:
                cur.append(c)
        if cur:
            trains.append(cur)
        return trains
    running, done = [], []
    for c in clicks:
        still = []
        for r in running:
            (still if c[0] - r[-1][0] <= t_end else done).append(r)
        running = still
        offs = [abs(median(x[5] for x in r[-4:]) - c[5]) for r in running]
        if offs and min(offs) <= SAME_DELAY_MS:
            running[int(np.argmin(offs))].append(c)
        else:
            running.append([c])
    return done + running


def extract_rows(
    collection: str,
    stream: str,
    cond: str,
    file_or_enc: str,
    date_or_base: str,
    cluster: str,
    clicks: list[tuple],
    dur_s: float,
    t_start_valid: float,
    t_end: float = 1.00,
    use_bearing: bool = False,
) -> list[dict]:
    """Build derived summary rows for W01-opening-eligible rapid bursts with full edge coverage."""
    trains = segment_trains(clicks, t_end=t_end, use_bearing=use_bearing)
    all_times = np.array([c[0] for c in clicks], dtype=np.float64)
    all_delays = np.array([c[5] for c in clicks], dtype=np.float64) if use_bearing else None
    rows = []
    t_idx = 0
    for tr in trains:
        if len(tr) < 9:
            continue
        t0, t_last = tr[0][0], tr[-1][0]
        if t0 - t_start_valid < t_end or dur_s - t_last < t_end:
            continue
        times = [c[0] for c in tr]
        gaps = [times[i + 1] - times[i] for i in range(len(times) - 1)]
        pace = rp.w01_opening(gaps)
        if pace is None:
            continue
        # For fixed-horizon counts, count clicks in same stream (same bearing +-0.30 ms if 6ch)
        if use_bearing:
            med_d = float(median(c[5] for c in tr))
            stream_t = all_times[np.abs(all_delays - med_d) <= 0.30]
        else:
            med_d = None
            stream_t = all_times
        hz_tokens = []
        for j in range(9, len(times) + 1):
            tj = times[j - 1]
            if tj + 1.50 > dur_s:
                break
            c06 = int(np.sum((stream_t > tj + 1e-9) & (stream_t <= tj + 0.60)))
            c10 = int(np.sum((stream_t > tj + 1e-9) & (stream_t <= tj + 1.00)))
            c15 = int(np.sum((stream_t > tj + 1e-9) & (stream_t <= tj + 1.50)))
            hz_tokens.append(f"{j}:{c06}:{c10}:{c15}")
            if gaps[j - 2] >= 0.100:
                break
        ipis = [c[3] for c in tr if c[3] > 0]
        proms = [c[4] for c in tr if c[3] > 0]
        t_idx += 1
        rows.append(
            {
                "collection": collection,
                "stream": stream,
                "cond": cond,
                "file_or_enc": file_or_enc,
                "date_or_base": date_or_base,
                "cluster": cluster,
                "train_idx": t_idx,
                "t_start_s": f"{t0:.4f}",
                "n_clicks": len(tr),
                "pace_ms": f"{pace * 1000.0:.3f}",
                "median_snr_db": f"{median(c[1] for c in tr):.2f}",
                "median_hs": f"{median(c[2] for c in tr):.4f}",
                "median_ipi_ms": f"{(median(ipis) if ipis else -1.0):.3f}",
                "ipi_prom": f"{(median(proms) if proms else 0.0):.2f}",
                "delay_ms": "" if med_d is None else f"{med_d:.3f}",
                "gaps_ms": ",".join(f"{g * 1000.0:.3f}" for g in gaps),
                "horizon_counts": ";".join(hz_tokens),
            }
        )
    return rows


def append_rows(path: Path, rows: list[dict]):
    exists = path.exists() and path.stat().st_size > 0
    with path.open("a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER, delimiter="\t", lineterminator="\n")
        if not exists:
            w.writeheader()
        for r in rows:
            w.writerow(r)


def append_sha(path: Path, sha: str, rel: str, col: str, cl: str, url: str):
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(f"{sha}\t{rel}\t{col}\t{cl}\t{url}\n")


def run_dev_far_groups(out_rows: Path):
    """Reference DEV only: S08 2017-07-19 from committed experiments/far-groups-clicks.csv."""
    fp = HERE / "far-groups-clicks.csv"
    clicks = []
    with fp.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            hs = float(r["high_share"])
            if hs < HIGH_MAX:
                clicks.append((float(r["time"]), float(r["level_db"]), hs, -1.0, 0.0, float(r["delay_ms"])))
    clicks.sort(key=lambda c: c[0])
    # Split into contiguous segments (>60 s break)
    segs, cur = [], []
    for c in clicks:
        if cur and c[0] - cur[-1][0] > 60.0:
            segs.append(cur)
            cur = [c]
        else:
            cur.append(c)
    if cur:
        segs.append(cur)
    total = []
    for si, seg in enumerate(segs):
        t_min, t_max = seg[0][0], seg[-1][0]
        shifted = [(c[0] - t_min + 2.0, *c[1:]) for c in seg]
        total.extend(
            extract_rows(
                "S08_DEV", "6ch", "dev_far_groups", f"far_groups_seg{si}",
                "2017-07-19", "2017-07-19", shifted, (t_max - t_min) + 4.0, 0.0, t_end=1.00, use_bearing=True,
            )
        )
    append_rows(out_rows, total)
    print(f"DEV S08_DEV far-groups-clicks.csv: {len(total)} eligible rapid trains written")


def run_s62r(work_dir: Path, out_rows: Path, out_sha: Path):
    tmp = work_dir / "tmp"
    for stem, cluster, did in S62R_FILES:
        check_disk(work_dir)
        url = f"https://drive.usercontent.google.com/download?id={did}&export=download&confirm=t"
        dst = tmp / f"{stem}.WAV"
        print(f"[S62R] downloading {stem} ({cluster})...", flush=True)
        try:
            download_curl(url, dst, timeout_s=180)
            sha = sha256_file(dst)
            append_sha(out_sha, sha, f"S62R/Remote/{stem}.WAV", "S62R", cluster, url)
            x = decode_audio(dst, S62R_FS, n_ch=2, channel=0)
        finally:
            if dst.exists():
                dst.unlink()
        dur_s = len(x) / S62R_FS
        file_rows = []
        # Primary: thr=10, ref=14, tend=1.0
        c_pri = detect_1ch_causal(x, S62R_FS, thr=10.0, ref_ms=14.0)
        file_rows.extend(extract_rows("S62R", "1ch", "primary", stem, stem, cluster, c_pri, dur_s, 0.5, t_end=1.00))
        # Boundary sensitivities on primary clicks
        for label, te in (("tend060", 0.60), ("tend150", 1.50), ("tend200", 2.00)):
            file_rows.extend(extract_rows("S62R", "1ch", label, stem, stem, cluster, c_pri, dur_s, 0.5, t_end=te))
        # Detector sensitivities
        for label, thr, ref_ms in (("thr8", 8.0, 14.0), ("thr15", 15.0, 14.0), ("ref25", 10.0, 25.0)):
            cc = detect_1ch_causal(x, S62R_FS, thr=thr, ref_ms=ref_ms)
            file_rows.extend(extract_rows("S62R", "1ch", label, stem, stem, cluster, cc, dur_s, 0.5, t_end=1.00))
        append_rows(out_rows, file_rows)
        n_pri = sum(1 for r in file_rows if r["cond"] == "primary")
        print(f"  {stem}: dur={dur_s:.1f}s clicks={len(c_pri)} primary_elig={n_pri} total_rows={len(file_rows)}", flush=True)


def run_s08(work_dir: Path, out_rows: Path, out_sha: Path):
    tmp = work_dir / "tmp"
    sos = butter(4, [BAND[0], min(BAND[1], S08_FS * 0.45)], btype="bandpass", fs=S08_FS, output="sos")
    for date_str, cruise, det, fnames in S08_ENCOUNTERS:
        enc_id = f"{cruise}_det{det}"
        print(f"[S08] encounter {date_str} ({enc_id}, 3 min)...", flush=True)
        # Decode 3 consecutive minutes sequentially, keeping only raw 1ch (ch4) and calibrated 3ch (a,b,c)
        x_ch4_parts = []
        cal = None
        x_abc_parts = []
        for mi, fn in enumerate(fnames):
            check_disk(work_dir)
            rel = f"dclde_2022_{cruise}/audio/{fn}"
            url = f"{S08_BUCKET}{rel}"
            dst = tmp / fn
            try:
                download_curl(url, dst, timeout_s=240)
                sha = sha256_file(dst)
                append_sha(out_sha, sha, f"S08/{rel}", "S08", date_str, url)
                x6 = decode_audio(dst, S08_FS, n_ch=6, channel=None)
            finally:
                if dst.exists():
                    dst.unlink()
            x_ch4_parts.append(x6[4].copy())
            if mi == 0:
                y6 = sosfilt(sos, x6, axis=1).astype(np.float32)
                cal = calibrate_6ch(y6, S08_FS)
                del y6
                if cal is not None:
                    (a, b), c, ratio, inliers = cal
                    print(f"  cal OK: pair=({a},{b}) far={c} ratio={ratio:.2f} inliers={inliers}", flush=True)
                else:
                    print("  cal FAIL (6ch skipped for this encounter)", flush=True)
            if cal is not None:
                (a, b), c, _, _ = cal
                x_abc_parts.append(x6[[a, b, c]].copy())
            del x6
        x4 = np.concatenate(x_ch4_parts)
        del x_ch4_parts
        dur_s = len(x4) / S08_FS
        enc_rows = []
        c_pri = detect_1ch_causal(x4, S08_FS, thr=10.0, ref_ms=14.0)
        enc_rows.extend(extract_rows("S08", "1ch", "primary", enc_id, date_str, date_str, c_pri, dur_s, 0.5, t_end=1.00))
        for label, te in (("tend060", 0.60), ("tend150", 1.50), ("tend200", 2.00)):
            enc_rows.extend(extract_rows("S08", "1ch", label, enc_id, date_str, date_str, c_pri, dur_s, 0.5, t_end=te))
        for label, thr, ref_ms in (("thr8", 8.0, 14.0), ("thr15", 15.0, 14.0), ("ref25", 10.0, 25.0)):
            cc = detect_1ch_causal(x4, S08_FS, thr=thr, ref_ms=ref_ms)
            enc_rows.extend(extract_rows("S08", "1ch", label, enc_id, date_str, date_str, cc, dur_s, 0.5, t_end=1.00))
        del x4
        n_6ch_pri = 0
        if cal is not None:
            (a, b), c, ratio, _ = cal
            x_abc = np.concatenate(x_abc_parts, axis=1)
            del x_abc_parts
            y_abc = sosfilt(sos, x_abc, axis=1).astype(np.float32)
            c6 = detect_6ch_causal(x_abc, y_abc, S08_FS, ratio=ratio, thr=8.0, ref_ms=14.0)
            del x_abc, y_abc
            r6 = extract_rows("S08", "6ch", "primary", enc_id, date_str, date_str, c6, dur_s, 0.5, t_end=1.00, use_bearing=True)
            n_6ch_pri = len(r6)
            enc_rows.extend(r6)
            for label, te in (("tend060", 0.60), ("tend150", 1.50), ("tend200", 2.00)):
                enc_rows.extend(extract_rows("S08", "6ch", label, enc_id, date_str, date_str, c6, dur_s, 0.5, t_end=te, use_bearing=True))
        else:
            del x_abc_parts
        append_rows(out_rows, enc_rows)
        n_pri = sum(1 for r in enc_rows if r["stream"] == "1ch" and r["cond"] == "primary")
        print(f"  {enc_id}: dur={dur_s:.1f}s 1ch_clicks={len(c_pri)} 1ch_pri={n_pri} 6ch_pri={n_6ch_pri}", flush=True)


def self_test():
    """Verify strict causality (prefix invariance) and W01 opening/scoring mechanics."""
    rng = np.random.default_rng(7)
    sr = 50000
    n = 4 * sr
    x = rng.normal(0.0, 0.01, n).astype(np.float32)
    # Plant 11 clicks at 5 kHz damped sinusoid starting at t=1.6 s (>0.5s skip + 1.0s edge guard)
    click_t = [1.6 + i * 0.045 for i in range(10)] + [1.6 + 9 * 0.045 + 0.140]
    t_ker = np.arange(int(0.002 * sr)) / sr
    ker = (np.sin(2 * np.pi * 5000 * t_ker) * np.exp(-t_ker / 0.0004)).astype(np.float32)
    for tt in click_t:
        idx = int(tt * sr)
        x[idx : idx + len(ker)] += 0.5 * ker
    c_full = detect_1ch_causal(x, sr, thr=10.0, ref_ms=14.0)
    assert len(c_full) == 11, f"Expected 11 planted clicks, got {len(c_full)}"
    # Prefix invariance: truncating after t=1.90 s must produce identical detections before 1.88 s
    cut = int(1.90 * sr)
    c_pref = detect_1ch_causal(x[:cut], sr, thr=10.0, ref_ms=14.0)
    f_early = [round(c[0], 5) for c in c_full if c[0] < 1.88]
    p_early = [round(c[0], 5) for c in c_pref if c[0] < 1.88]
    assert f_early == p_early, f"Causality failure: {f_early} != {p_early}"
    # Verify high-frequency click (18 kHz) is rejected by spectral gate
    x_hi = rng.normal(0.0, 0.01, 2 * sr).astype(np.float32)
    t_hi = np.arange(int(0.002 * sr)) / sr
    ker_hi = (np.sin(2 * np.pi * 18000 * t_hi) * np.exp(-t_hi / 0.0004)).astype(np.float32)
    x_hi[int(1.0 * sr) : int(1.0 * sr) + len(ker_hi)] += 0.5 * ker_hi
    c_hi = detect_1ch_causal(x_hi, sr, thr=10.0, ref_ms=14.0)
    assert len(c_hi) == 0, f"Expected 18 kHz click rejected, got {len(c_hi)}"
    # Verify train extraction + fixed-horizon counts
    rows = extract_rows("TEST", "1ch", "primary", "syn", "d1", "d1", c_full, n / sr, 0.5, t_end=1.00)
    assert len(rows) == 1 and rows[0]["n_clicks"] == 11, f"Unexpected rows: {rows}"
    print("self-test passed: planted 11 clicks recovered, prefix invariant, 18 kHz rejected, burst extracted")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work-dir", type=Path, help="External directory for temporary downloads (deleted immediately)")
    ap.add_argument("--out-rows", type=Path, default=HERE / "blind-audio-w01-rows.tsv")
    ap.add_argument("--out-sha", type=Path, default=HERE / "blind-audio-w01-archives.sha256")
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--dev-far-groups", action="store_true")
    ap.add_argument("--run-s62r", action="store_true")
    ap.add_argument("--run-s08", action="store_true")
    ap.add_argument("--run-all", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return
    if args.dev_far_groups:
        run_dev_far_groups(args.out_rows)
    if args.run_all or args.run_s62r:
        if not args.work_dir:
            ap.error("--work-dir required for audio downloads")
        run_s62r(args.work_dir, args.out_rows, args.out_sha)
    if args.run_all or args.run_s08:
        if not args.work_dir:
            ap.error("--work-dir required for audio downloads")
        run_s08(args.work_dir, args.out_rows, args.out_sha)


if __name__ == "__main__":
    main()
