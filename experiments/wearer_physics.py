#!/usr/bin/env python3
"""Level-invariant physical wearer-vs-other caller attribution on raw tag audio.

Streams S04 (60 kHz mono FLAC), S07 tag clips 1204-1422 (120 kHz stereo WAV),
and S07 boat clips 1-362 (44.1 kHz mono WAV) one file at a time, hashes each
source file, extracts 6 dimensionless propagation/coherence features, deletes
the raw audio immediately (peak disk < 25 MB), writes derived summaries to
experiments/wearer-physics-rows.tsv and SHA-256 pins to
experiments/wearer-physics-archives.sha256, and evaluates frozen LODO gates.

No raw audio, waveforms, click timestamps, or verbatim S04/S19A values are
written to committed artifacts. No local absolute paths are hardcoded.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import os
import re
import struct
import subprocess
import sys
import urllib.request
import wave
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.signal import butter, hilbert, sosfiltfilt

S04_XLS_FOLDER = "18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K"
S04_FLAC_FOLDER = "1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE"
S07_REV = "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"
S07_BASE = f"https://huggingface.co/datasets/orrp/DSWP/resolve/{S07_REV}"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
S01_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"

DATES = {
    "sw061b": "2015-03-02",
    "sw140a": "2018-05-20",
    "sw140b": "2018-05-20",
    "sw143a": "2018-05-23",
}
OVERLAP_EXCLUDE_S04 = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
PHYS_COLS = ["env_coh", "wav_coh", "ipi_mad_log", "acf_peak", "d2m_db", "p0_share"]
BASE_REL_COLS = ["rel_level_db", "snr_db"]
BASE_RAW_COLS = ["peak_dbfs", "snr_db"]
BASE_CLIP_COLS = ["rel_level_db", "snr_db", "clipped_frac"]
BAND_HZ = (2000.0, 20000.0)
GRID_FS = 60000.0
NOISE_MED_FACTOR = 0.454936423119572  # median(chi2_1) for robust Gaussian variance
L2_REG = 1.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- pure-Python OLE2/BIFF8 .xls reader

def _cfb_read_streams(data: bytes) -> dict[str, bytes]:
    if data[:8] != b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1":
        raise ValueError("Not an OLE2/CFB file")
    sec_shift = struct.unpack_from("<H", data, 30)[0]
    mini_shift = struct.unpack_from("<H", data, 32)[0]
    sec_size = 1 << sec_shift
    mini_size = 1 << mini_shift
    num_fat = struct.unpack_from("<I", data, 44)[0]
    first_dir = struct.unpack_from("<I", data, 48)[0]
    mini_cutoff = struct.unpack_from("<I", data, 56)[0]
    first_minifat = struct.unpack_from("<I", data, 60)[0]
    num_minifat = struct.unpack_from("<I", data, 64)[0]
    first_difat = struct.unpack_from("<I", data, 68)[0]
    num_difat = struct.unpack_from("<I", data, 72)[0]

    difat = list(struct.unpack_from("<109I", data, 76))
    cur = first_difat
    for _ in range(num_difat):
        if cur >= 0xFFFFFFFA:
            break
        off = (cur + 1) * sec_size
        vals = struct.unpack_from(f"<{sec_size // 4}I", data, off)
        difat.extend(vals[:-1])
        cur = vals[-1]

    fat: list[int] = []
    for s in difat[:num_fat]:
        if s >= 0xFFFFFFFA:
            continue
        off = (s + 1) * sec_size
        fat.extend(struct.unpack_from(f"<{sec_size // 4}I", data, off))

    def read_chain(start: int, size: int | None = None) -> bytes:
        out = bytearray()
        idx = start
        seen = set()
        while idx < 0xFFFFFFFA and idx not in seen:
            seen.add(idx)
            off = (idx + 1) * sec_size
            out.extend(data[off : off + sec_size])
            if size is not None and len(out) >= size:
                return bytes(out[:size])
            idx = fat[idx]
        return bytes(out[:size]) if size is not None else bytes(out)

    dir_bytes = read_chain(first_dir)
    entries = []
    for pos in range(0, len(dir_bytes), 128):
        chunk = dir_bytes[pos : pos + 128]
        if len(chunk) < 128:
            break
        name_len = struct.unpack_from("<H", chunk, 64)[0]
        obj_type = chunk[66]
        if obj_type == 0 or name_len < 2:
            continue
        name = chunk[: name_len - 2].decode("utf-16-le", errors="replace")
        start_sec = struct.unpack_from("<I", chunk, 116)[0]
        stream_size = struct.unpack_from("<Q", chunk, 120)[0] & 0xFFFFFFFF
        entries.append((name, obj_type, start_sec, stream_size))

    root = next((e for e in entries if e[1] == 5), None)
    mini_stream = read_chain(root[2], root[3]) if root and root[2] < 0xFFFFFFFA else b""
    minifat: list[int] = []
    if num_minifat and first_minifat < 0xFFFFFFFA:
        mf_bytes = read_chain(first_minifat)
        minifat = list(struct.unpack_from(f"<{len(mf_bytes) // 4}I", mf_bytes, 0))

    streams: dict[str, bytes] = {}
    for name, obj_type, start_sec, stream_size in entries:
        if obj_type != 2:
            continue
        if stream_size < mini_cutoff and mini_stream:
            out = bytearray()
            idx = start_sec
            seen = set()
            while idx < 0xFFFFFFFA and idx not in seen and len(out) < stream_size:
                seen.add(idx)
                off = idx * mini_size
                out.extend(mini_stream[off : off + mini_size])
                idx = minifat[idx]
            streams[name] = bytes(out[:stream_size])
        else:
            streams[name] = read_chain(start_sec, stream_size)
    return streams


def _decode_rk(rk: int) -> float:
    if rk & 0x2:
        val = float(struct.unpack("<i", struct.pack("<I", rk & 0xFFFFFFFC))[0] >> 2)
    else:
        val = struct.unpack("<d", struct.pack("<Q", (rk & 0xFFFFFFFC) << 32))[0]
    if rk & 0x1:
        val /= 100.0
    return val


def _parse_sst(records: list[tuple[int, bytes]]) -> list[str]:
    if not records:
        return []
    bufs = [r[1] for r in records]
    idx = 0
    pos = 0

    def need(n: int) -> bytes:
        nonlocal idx, pos
        out = bytearray()
        while len(out) < n:
            if pos >= len(bufs[idx]):
                idx += 1
                pos = 0
                if idx >= len(bufs):
                    raise ValueError("Truncated SST")
            take = min(n - len(out), len(bufs[idx]) - pos)
            out.extend(bufs[idx][pos : pos + take])
            pos += take
        return bytes(out)

    def read_str() -> str:
        nonlocal idx, pos
        cch = struct.unpack("<H", need(2))[0]
        flags = need(1)[0]
        rich = bool(flags & 0x08)
        ext = bool(flags & 0x04)
        high = bool(flags & 0x01)
        rt_runs = struct.unpack("<H", need(2))[0] if rich else 0
        ext_len = struct.unpack("<I", need(4))[0] if ext else 0
        chars = []
        rem = cch
        while rem > 0:
            if pos >= len(bufs[idx]):
                idx += 1
                pos = 0
                cont_flag = bufs[idx][0]
                pos = 1
                high = bool(cont_flag & 0x01)
            bpc = 2 if high else 1
            avail = (len(bufs[idx]) - pos) // bpc
            take = min(rem, avail)
            if take == 0:
                raise ValueError("Zero-byte SST read")
            raw = bufs[idx][pos : pos + take * bpc]
            pos += take * bpc
            chars.append(raw.decode("utf-16-le" if high else "latin-1"))
            rem -= take
        skip = 4 * rt_runs + ext_len
        if skip:
            need(skip)
        return "".join(chars)

    _cst_total, cst_unique = struct.unpack("<II", need(8))
    return [read_str() for _ in range(cst_unique)]


def read_xls_first_sheet(path: Path) -> list[list[object]]:
    """Minimal pure-Python BIFF8 reader for Sheet 0."""
    streams = _cfb_read_streams(path.read_bytes())
    wb = streams.get("Workbook") or streams.get("Book")
    if wb is None:
        raise ValueError(f"No Workbook stream in {path}")
    # Parse records once
    recs: list[tuple[int, bytes]] = []
    pos = 0
    while pos + 4 <= len(wb):
        rtype, rlen = struct.unpack_from("<HH", wb, pos)
        pos += 4
        recs.append((rtype, wb[pos : pos + rlen]))
        pos += rlen

    sst_recs: list[tuple[int, bytes]] = []
    in_sst = False
    first_sheet_bof = None
    for i, (rtype, payload) in enumerate(recs):
        if rtype == 0x00FC:
            sst_recs.append((rtype, payload))
            in_sst = True
        elif in_sst and rtype == 0x003C:
            sst_recs.append((rtype, payload))
        else:
            in_sst = False
        if rtype == 0x0085 and first_sheet_bof is None:
            first_sheet_bof = struct.unpack_from("<I", payload, 0)[0]
    sst = _parse_sst(sst_recs)

    # Walk worksheet substream starting at first_sheet_bof (or second BOF)
    cells: dict[tuple[int, int], object] = {}
    max_r = -1
    max_c = -1
    p = first_sheet_bof if first_sheet_bof is not None else 0
    depth = 0
    started = False
    while p + 4 <= len(wb):
        rtype, rlen = struct.unpack_from("<HH", wb, p)
        payload = wb[p + 4 : p + 4 + rlen]
        p += 4 + rlen
        if rtype == 0x0809:
            depth += 1
            if not started:
                started = True
                continue
        elif rtype == 0x000A:
            depth -= 1
            if started and depth == 0:
                break
        if not started or depth != 1:
            continue
        if rtype == 0x0203:  # NUMBER
            r, c = struct.unpack_from("<HH", payload, 0)
            cells[(r, c)] = struct.unpack_from("<d", payload, 6)[0]
            max_r, max_c = max(max_r, r), max(max_c, c)
        elif rtype == 0x027E:  # RK
            r, c = struct.unpack_from("<HH", payload, 0)
            cells[(r, c)] = _decode_rk(struct.unpack_from("<I", payload, 6)[0])
            max_r, max_c = max(max_r, r), max(max_c, c)
        elif rtype == 0x00BD:  # MULRK
            r, c0 = struct.unpack_from("<HH", payload, 0)
            c_last = struct.unpack_from("<H", payload, len(payload) - 2)[0]
            for k in range(c_last - c0 + 1):
                rk = struct.unpack_from("<I", payload, 4 + 6 * k + 2)[0]
                cells[(r, c0 + k)] = _decode_rk(rk)
                max_r, max_c = max(max_r, r), max(max_c, c0 + k)
        elif rtype == 0x00FD:  # LABELSST
            r, c = struct.unpack_from("<HH", payload, 0)
            idx = struct.unpack_from("<I", payload, 6)[0]
            cells[(r, c)] = sst[idx] if idx < len(sst) else ""
            max_r, max_c = max(max_r, r), max(max_c, c)
        elif rtype == 0x0204:  # LABEL
            r, c = struct.unpack_from("<HH", payload, 0)
            cch = struct.unpack_from("<H", payload, 6)[0]
            flags = payload[8]
            high = bool(flags & 0x01)
            raw = payload[9 : 9 + cch * (2 if high else 1)]
            cells[(r, c)] = raw.decode("utf-16-le" if high else "latin-1")
            max_r, max_c = max(max_r, r), max(max_c, c)
        elif rtype == 0x0006:  # FORMULA cached numeric
            r, c = struct.unpack_from("<HH", payload, 0)
            res = payload[6:14]
            if res[6:8] != b"\xff\xff":
                cells[(r, c)] = struct.unpack("<d", res)[0]
                max_r, max_c = max(max_r, r), max(max_c, c)

    rows = []
    for r in range(max_r + 1):
        rows.append([cells.get((r, c), "") for c in range(max_c + 1)])
    return rows


# ---------------------------------------------------------------- audio I/O

def read_wav_float(path: Path) -> tuple[np.ndarray, int]:
    """Read PCM16/24/32 WAV into float64 array shape (n_frames, n_ch) in [-1, 1]."""
    with wave.open(str(path), "rb") as wf:
        fs = wf.getframerate()
        nch = wf.getnchannels()
        sw = wf.getsampwidth()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    if sw == 2:
        x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    elif sw == 3:
        b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
        v = b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)
        v = np.where(v >= (1 << 23), v - (1 << 24), v)
        x = v.astype(np.float64) / float(1 << 23)
    elif sw == 4:
        x = np.frombuffer(raw, dtype="<i4").astype(np.float64) / float(1 << 31)
    else:
        raise ValueError(f"Unsupported WAV sampwidth={sw} in {path}")
    return x.reshape(-1, nch), fs


def decode_flac_to_wav_array(flac_path: Path, ffmpeg_bin: str) -> tuple[np.ndarray, int]:
    """Decode FLAC losslessly to PCM24 WAV via ffmpeg pipe (no extra disk file)."""
    cmd = [ffmpeg_bin, "-v", "error", "-i", str(flac_path), "-f", "wav", "-acodec", "pcm_s24le", "pipe:1"]
    proc = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    buf = proc.stdout
    if buf[:4] != b"RIFF":
        raise ValueError(f"Unexpected ffmpeg wav output for {flac_path}")
    pos = 12
    fs = nch = bits = None
    data_bytes = b""
    while pos + 8 <= len(buf):
        cid = buf[pos : pos + 4]
        clen = struct.unpack_from("<I", buf, pos + 4)[0]
        pos += 8
        if cid == b"fmt ":
            _fmt, nch, fs, _br, _ba, bits = struct.unpack_from("<HHIIHH", buf, pos)
        elif cid == b"data":
            data_bytes = buf[pos : pos + clen]
            break
        pos += clen + (clen & 1)
    if bits != 24 or fs is None or nch is None:
        raise ValueError(f"Bad fmt in decoded {flac_path}: fs={fs}, nch={nch}, bits={bits}")
    b = np.frombuffer(data_bytes, dtype=np.uint8).reshape(-1, 3)
    v = b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)
    v = np.where(v >= (1 << 23), v - (1 << 24), v)
    x = (v.astype(np.float64) / float(1 << 23)).reshape(-1, nch)
    return x, int(fs)


def find_drive_ids(folder_id: str, pattern: str) -> dict[str, str]:
    html = urllib.request.urlopen(f"https://drive.google.com/drive/folders/{folder_id}", timeout=30).read().decode("utf-8", "ignore")
    names = sorted(set(re.findall(pattern, html)))
    out: dict[str, str] = {}
    for name in names:
        m = re.search(r"ssk=.{0,20}:([A-Za-z0-9_-]{25,40})-0-\d+.{0,320}" + re.escape(name), html)
        if not m:
            m = re.search(r'data-id="([A-Za-z0-9_-]{25,40})".{0,420}' + re.escape(name), html)
        if not m:
            raise RuntimeError(f"Could not find Drive file ID for {name}")
        out[name] = m.group(1)
    return out


def download_url(url: str, dest: Path, retries: int = 3) -> None:
    tmp = dest.with_suffix(dest.suffix + ".part")
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "w2h-wearer-physics/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp, open(tmp, "wb") as out:
                while True:
                    blk = resp.read(1 << 16)
                    if not blk:
                        break
                    out.write(blk)
            tmp.replace(dest)
            return
        except Exception:
            if tmp.exists():
                tmp.unlink()
            if attempt == retries:
                raise


# ---------------------------------------------------------------- signal processing

_SOS_CACHE: dict[int, np.ndarray] = {}


def bandpass(x: np.ndarray, fs: int) -> np.ndarray:
    if fs not in _SOS_CACHE:
        hi = min(BAND_HZ[1], 0.45 * fs)
        _SOS_CACHE[fs] = butter(4, (BAND_HZ[0], hi), btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(_SOS_CACHE[fs], x)


def parabolic_peak(y: np.ndarray, i: int) -> tuple[float, float]:
    if 0 < i < len(y) - 1:
        a, b, c = float(y[i - 1]), float(y[i]), float(y[i + 1])
        den = a - 2.0 * b + c
        if den != 0.0:
            off = 0.5 * (a - c) / den
            if abs(off) <= 1.0:
                return i + off, b - 0.25 * (a - c) * off
    return float(i), float(y[i])


def _ms(ms: float, fs: int) -> int:
    return int(round(ms * 1e-3 * fs))


def extract_coda_features(
    raw: np.ndarray,
    bp: np.ndarray,
    fs: int,
    marks_s: list[float],
    all_marks_s: np.ndarray | None = None,
    search_ms: float = 2.0,
    shift_ms: float = 0.0,
    reverse_click: bool = False,
    check_collisions: bool = True,
) -> dict[str, object]:
    """Compute 6 level-invariant physical features plus baseline level/SNR/clip."""
    n = len(bp)
    srch = _ms(search_ms, fs)
    pre_s = _ms(10.0, fs)
    post_s = _ms(25.0, fs)
    m_env_lo, m_env_hi = _ms(-1.0, fs), _ms(8.0, fs)
    m_wav_lo, m_wav_hi = _ms(-0.5, fs), _ms(6.0, fs)
    m_acf_lo, m_acf_hi = _ms(-1.5, fs), _ms(10.0, fs)
    m_dir_lo, m_dir_hi = _ms(-0.5, fs), _ms(6.0, fs)
    m_mul_lo, m_mul_hi = _ms(8.0, fs), _ms(25.0, fs)
    m_p0_hi = _ms(1.5, fs)
    m_bg_lo, m_bg_hi = _ms(-10.0, fs), _ms(-2.0, fs)
    lag_lo, lag_hi = _ms(1.5, fs), _ms(5.5, fs)
    clip_lo, clip_hi = _ms(-1.0, fs), _ms(10.0, fs)

    # Interpolated grid for shift-tolerant wav_coh across sample rates
    t_grid = np.arange(-0.5, 6.0, 1000.0 / GRID_FS) * 1e-3
    max_shift = int(round(0.15e-3 * GRID_FS))

    peaks: list[int] = []
    envs: list[np.ndarray] = []
    wavs: list[np.ndarray] = []
    ipis: list[float] = []
    acf_h: list[float] = []
    d2ms: list[float] = []
    p0s: list[float] = []
    peak_amps: list[float] = []
    snrs: list[float] = []
    clipped_clicks = 0
    detected_ok = 0
    valid_clicks = 0

    for t_m in marks_s:
        t_use = t_m + shift_ms * 1e-3
        c0 = int(round(t_use * fs))
        if c0 - srch < 0 or c0 + srch >= n:
            continue
        seg_s = bp[c0 - srch : c0 + srch + 1]
        env_s = np.abs(hilbert(seg_s))
        if shift_ms != 0.0:
            pk = c0  # strict offset placement for pre-click decoy
        else:
            pk = c0 - srch + int(np.argmax(env_s))
        if pk - pre_s < 0 or pk + post_s >= n:
            continue
        detected_ok += 1

        # Raw clipping flag on un-filtered signal
        r_win = raw[pk + clip_lo : pk + clip_hi]
        if np.any(np.abs(r_win) >= 0.999):
            clipped_clicks += 1
        valid_clicks += 1

        # Extract [-10, +25 ms] window; optionally time-reverse for causal placebo
        win = bp[pk - pre_s : pk + post_s].copy()
        if reverse_click:
            win = win[::-1]
        env_w = np.abs(hilbert(win))
        idx0 = pre_s  # index corresponding to 0 ms

        bg_slice = win[idx0 + m_bg_lo : idx0 + m_bg_hi]
        sigma_n2 = float(np.median(bg_slice * bg_slice) / NOISE_MED_FACTOR)
        sigma_n2 = max(sigma_n2, 1e-18)
        bg_env = float(np.median(env_w[idx0 + m_bg_lo : idx0 + m_bg_hi]))

        p_peak = float(np.max(env_w[idx0 + m_dir_lo : idx0 + m_dir_hi]))
        p_d_raw = float(np.mean(win[idx0 + m_dir_lo : idx0 + m_dir_hi] ** 2))
        peak_amps.append(p_peak)
        snrs.append(10.0 * math.log10(max(p_d_raw, 1e-18) / sigma_n2))

        # Collision screen for trailing multipath window
        collided = False
        if check_collisions and all_marks_s is not None and len(all_marks_s) > 0:
            t_pk = pk / fs
            # Count marks within [-10, +26 ms] excluding this click itself (within search_ms + 0.5 ms)
            diffs = np.abs(all_marks_s - t_m)
            rel = all_marks_s - t_pk
            other = (diffs > 1e-4) & (rel >= -0.010) & (rel <= 0.026)
            if np.any(other):
                collided = True

        # 1. Envelope vector [-1, +8 ms]
        ev = env_w[idx0 + m_env_lo : idx0 + m_env_hi] - bg_env
        ev = np.maximum(ev, 0.0)
        en = float(np.linalg.norm(ev))
        if en > 0.0:
            envs.append(ev / en)

        # 2. Waveform vector [-0.5, +6 ms] interpolated to common 60 kHz grid
        t_nat = np.arange(m_wav_lo, m_wav_hi, dtype=np.float64) / fs
        wv_nat = win[idx0 + m_wav_lo : idx0 + m_wav_hi]
        wv = np.interp(t_grid, t_nat, wv_nat)
        wv = wv - np.mean(wv)
        wn = float(np.linalg.norm(wv))
        if wn > 0.0:
            wavs.append(wv / wn)

        # 3 & 4. Envelope autocorrelation IPI lag & peak height
        ae = env_w[idx0 + m_acf_lo : idx0 + m_acf_hi]
        ae = ae - np.mean(ae)
        denom = float(np.dot(ae, ae))
        if denom > 0.0 and lag_hi < len(ae):
            m = len(ae)
            nfft = 1 << (2 * m - 1).bit_length()
            spec = np.fft.rfft(ae, n=nfft)
            ac = np.fft.irfft(spec * np.conj(spec), n=nfft)[:m] / denom
            seg = ac[lag_lo : lag_hi + 1]
            j_rel = int(np.argmax(seg))
            j_abs = lag_lo + j_rel
            lag_f, h_f = parabolic_peak(ac, j_abs)
            acf_h.append(float(h_f))
            if h_f >= 0.05:
                ipis.append(1000.0 * lag_f / fs)

        # 5. Background-subtracted direct-to-early-multipath ratio (non-colliding only)
        if not collided:
            p_d = max(p_d_raw - sigma_n2, 0.1 * sigma_n2)
            p_m_raw = float(np.mean(win[idx0 + m_mul_lo : idx0 + m_mul_hi] ** 2))
            p_m = max(p_m_raw - sigma_n2, 0.1 * sigma_n2)
            d2ms.append(10.0 * math.log10(p_d / p_m))

        # 6. P0-window excess energy share [-0.5, +1.5 ms] / [-0.5, +10.0 ms]
        ex = np.maximum(win[idx0 + m_dir_lo : idx0 + m_acf_hi] ** 2 - sigma_n2, 0.0)
        tot_ex = float(np.sum(ex))
        if tot_ex > 0.0:
            p0_len = m_p0_hi - m_dir_lo
            p0s.append(min(max(float(np.sum(ex[:p0_len]) / tot_ex), 0.0), 1.0))

        peaks.append(pk)

    res: dict[str, object] = {
        "n_valid": valid_clicks,
        "n_d2m": len(d2ms),
        "n_ipi": len(ipis),
        "n_env": len(envs),
        "n_wav": len(wavs),
        "clipped_clicks": clipped_clicks,
        "clipped_frac": (clipped_clicks / valid_clicks) if valid_clicks else 0.0,
        "clipped_any": int(clipped_clicks > 0),
        "peak_dbfs": (20.0 * math.log10(max(float(np.median(peak_amps)), 1e-12))) if peak_amps else float("nan"),
        "snr_db": float(np.median(snrs)) if snrs else float("nan"),
        "d2m_db": float(np.median(d2ms)) if d2ms else float("nan"),
        "p0_share": float(np.median(p0s)) if p0s else float("nan"),
        "peaks": peaks,
        "eligible": 0,
        "abstain_reason": "",
    }
    if len(envs) < 3 or len(wavs) < 3:
        res["abstain_reason"] = "too_few_clicks"
        return res
    if len(ipis) < 3:
        res["abstain_reason"] = "too_few_ipi_clicks"
        return res
    if len(d2ms) < 2:
        res["abstain_reason"] = "too_few_clean_d2m_clicks"
        return res
    if not p0s or not acf_h:
        res["abstain_reason"] = "missing_pulse_feature"
        return res

    # Cross-click env coherence (median pairwise dot product)
    ec_vals = []
    for i in range(len(envs)):
        for j in range(i + 1, len(envs)):
            L = min(len(envs[i]), len(envs[j]))
            ec_vals.append(float(np.dot(envs[i][:L], envs[j][:L])))

    # Cross-click shift-tolerant absolute waveform coherence
    wc_vals = []
    wl = len(wavs[0])
    for i in range(len(wavs)):
        wi = wavs[i]
        for j in range(i + 1, len(wavs)):
            wj = wavs[j]
            best = 0.0
            for sh in range(-max_shift, max_shift + 1):
                if sh == 0:
                    c = abs(float(np.dot(wi, wj)))
                elif sh > 0:
                    c = abs(float(np.dot(wi[sh:], wj[: wl - sh])))
                else:
                    c = abs(float(np.dot(wi[: wl + sh], wj[-sh:])))
                if c > best:
                    best = c
            wc_vals.append(best)

    ipi_arr = np.array(ipis, dtype=np.float64)
    ipi_med = float(np.median(ipi_arr))
    ipi_mad_ms = float(np.median(np.abs(ipi_arr - ipi_med)))

    res.update(
        {
            "eligible": 1,
            "abstain_reason": "",
            "env_coh": float(np.median(ec_vals)),
            "wav_coh": float(np.median(wc_vals)),
            "ipi_mad_ms": ipi_mad_ms,
            "ipi_mad_log": math.log1p(ipi_mad_ms / 0.05),
            "acf_peak": float(np.median(acf_h)),
            "d2m_db": float(np.median(d2ms)),
            "p0_share": float(np.median(p0s)),
        }
    )
    return res


def extract_quiet_noise(bp: np.ndarray, fs: int, all_marks_s: np.ndarray, need_len: int) -> np.ndarray | None:
    """Gather real ambient background samples >= 50 ms from any marked click."""
    mask = np.ones(len(bp), dtype=bool)
    guard = _ms(50.0, fs)
    for t in all_marks_s:
        c = int(round(t * fs))
        mask[max(0, c - guard) : min(len(bp), c + guard)] = False
    avail = bp[mask]
    if len(avail) < max(need_len, _ms(100.0, fs)):
        return None
    # Guard against accidental unmarked loud clicks in background pool
    mad = float(np.median(np.abs(avail))) * 1.4826
    if mad <= 0.0:
        return None
    clean = avail[np.abs(avail) <= 6.0 * mad]
    if len(clean) < _ms(50.0, fs):
        return None
    return clean


def make_snr_equalized_copy(
    raw: np.ndarray,
    bp: np.ndarray,
    fs: int,
    peaks: list[int],
    cur_snr_db: float,
    target_snr_db: float,
    quiet_pool: np.ndarray | None,
    rng: np.random.Generator,
) -> tuple[np.ndarray, bool]:
    """Inject recording-matched noise to lower wearer SNR to target_snr_db."""
    # Estimate current median noise variance around clicks
    m_bg_lo, m_bg_hi = _ms(-10.0, fs), _ms(-2.0, fs)
    sig2s = []
    for pk in peaks:
        if pk + m_bg_lo >= 0:
            bg = bp[pk + m_bg_lo : pk + m_bg_hi]
            sig2s.append(float(np.median(bg * bg) / NOISE_MED_FACTOR))
    if not sig2s:
        return bp, False
    cur_sig2 = max(float(np.median(sig2s)), 1e-18)
    ratio = 10.0 ** ((cur_snr_db - target_snr_db) / 10.0)
    if ratio <= 1.0:
        return bp, False
    add_var = cur_sig2 * (ratio - 1.0)

    out = bp.copy()
    used_fallback = False
    if quiet_pool is not None and len(quiet_pool) > _ms(50.0, fs):
        qvar = max(float(np.var(quiet_pool)), 1e-18)
        scale = math.sqrt(add_var / qvar)
        win_pre, win_post = _ms(15.0, fs), _ms(30.0, fs)
        for pk in peaks:
            a = max(0, pk - win_pre)
            b = min(len(out), pk + win_post)
            L = b - a
            if L <= len(quiet_pool):
                st = int(rng.integers(0, len(quiet_pool) - L + 1))
                out[a:b] += quiet_pool[st : st + L] * scale
            else:
                idx = rng.integers(0, len(quiet_pool), size=L)
                out[a:b] += quiet_pool[idx] * scale
    else:
        used_fallback = True
        noise = rng.normal(0.0, math.sqrt(add_var), size=len(out))
        out += bandpass(noise, fs) * (math.sqrt(add_var) / max(float(np.std(noise)), 1e-18))
    return out, used_fallback


def stereo_tdoa_us(ch0_bp: np.ndarray, ch1_bp: np.ndarray, fs: int, peaks: list[int]) -> float | None:
    """Independent 2-hydrophone GCC delay in microseconds (1 ms Hann, +-50 us, x16 FFT)."""
    half = _ms(0.5, fs)
    win_n = 2 * half
    if win_n < 16:
        return None
    hann = np.hanning(win_n)
    up = 16
    nfft = (1 << (2 * win_n).bit_length()) * up
    max_lag_s = 50e-6
    max_k = int(round(max_lag_s * fs * up))
    lags = []
    for pk in peaks:
        if pk - half < 0 or pk + half > len(ch0_bp):
            continue
        x0 = ch0_bp[pk - half : pk + half] * hann
        x1 = ch1_bp[pk - half : pk + half] * hann
        d = float(np.linalg.norm(x0) * np.linalg.norm(x1))
        if d <= 0.0:
            continue
        s0 = np.fft.rfft(x0, n=nfft)
        s1 = np.fft.rfft(x1, n=nfft)
        cc = np.fft.irfft(s1 * np.conj(s0), n=nfft) / d
        pos_part = cc[: max_k + 1]
        neg_part = cc[-max_k:]
        comb = np.concatenate([neg_part, pos_part])
        k = int(np.argmax(comb))
        lag_samp = (k - max_k) / up
        lags.append(1e6 * lag_samp / fs)
    if len(lags) < 3:
        return None
    return float(np.median(lags))


# ---------------------------------------------------------------- logistic model & metrics

def fit_logreg(X: np.ndarray, y: np.ndarray, reg: float = L2_REG) -> dict[str, np.ndarray | float]:
    mu = np.mean(X, axis=0)
    sd = np.std(X, axis=0)
    sd = np.where(sd > 1e-12, sd, 1.0)
    Xs = (X - mu) / sd
    d = Xs.shape[1]

    def loss_and_grad(params: np.ndarray) -> tuple[float, np.ndarray]:
        w = params[:d]
        b = params[d]
        z = np.clip(Xs @ w + b, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        # Negative log-likelihood (natural log) + L2 on weights only
        nll = float(np.sum(np.logaddexp(0.0, z) - y * z) + 0.5 * reg * np.dot(w, w))
        diff = p - y
        gw = Xs.T @ diff + reg * w
        gb = float(np.sum(diff))
        return nll, np.append(gw, gb)

    res = minimize(loss_and_grad, np.zeros(d + 1), jac=True, method="L-BFGS-B")
    return {"mu": mu, "sd": sd, "w": res.x[:d], "b": float(res.x[d])}


def predict_logreg(model: dict[str, np.ndarray | float], X: np.ndarray) -> np.ndarray:
    Xs = (X - model["mu"]) / model["sd"]
    z = np.clip(Xs @ model["w"] + model["b"], -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-z))


def roc_auc(y: np.ndarray, s: np.ndarray) -> float:
    y = np.asarray(y, dtype=int)
    s = np.asarray(s, dtype=np.float64)
    pos = s[y == 1]
    neg = s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), dtype=np.float64)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[order[j + 1]] == s[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    r_pos = float(np.sum(ranks[y == 1]))
    np_ = len(pos)
    nn_ = len(neg)
    return (r_pos - np_ * (np_ + 1) / 2.0) / (np_ * nn_)


def log_loss_bits(y: np.ndarray, p: np.ndarray) -> float:
    p = np.clip(np.asarray(p, dtype=np.float64), 1e-6, 1.0 - 1e-6)
    y = np.asarray(y, dtype=np.float64)
    return float(-np.mean(y * np.log2(p) + (1.0 - y) * np.log2(1.0 - p)))


def brier_score(y: np.ndarray, p: np.ndarray) -> float:
    return float(np.mean((np.asarray(p) - np.asarray(y)) ** 2))


def balanced_acc(y: np.ndarray, pred: np.ndarray) -> float:
    y = np.asarray(y, dtype=int)
    pred = np.asarray(pred, dtype=int)
    pos = y == 1
    neg = y == 0
    if not np.any(pos) or not np.any(neg):
        return float("nan")
    return 0.5 * (float(np.mean(pred[pos] == 1)) + float(np.mean(pred[neg] == 0)))


def ece_10(y: np.ndarray, p: np.ndarray) -> float:
    y = np.asarray(y, dtype=np.float64)
    p = np.asarray(p, dtype=np.float64)
    n = len(y)
    if n == 0:
        return float("nan")
    ece = 0.0
    for b in range(10):
        lo = b / 10.0
        hi = (b + 1) / 10.0
        mask = (p >= lo) & (p <= hi if b == 9 else p < hi)
        if np.any(mask):
            ece += (np.sum(mask) / n) * abs(float(np.mean(y[mask])) - float(np.mean(p[mask])))
    return float(ece)


def wilson_ci(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    ph = k / n
    den = 1.0 + z * z / n
    cen = (ph + z * z / (2.0 * n)) / den
    rad = z * math.sqrt((ph * (1.0 - ph) + z * z / (4.0 * n)) / n) / den
    return (max(0.0, cen - rad), min(1.0, cen + rad))


# ---------------------------------------------------------------- dual-tag matching (diagnostic)

def match_dual_tag_s04(views_a: list[dict], views_b: list[dict]) -> list[tuple[dict, dict]]:
    """Match equal-length (>=4) codas across sw140a and sw140b by ICI within 2 ms."""
    pairs = []
    for va in views_a:
        if len(va["marks"]) < 4:
            continue
        ga = np.diff(va["marks"])
        for vb in views_b:
            if len(vb["marks"]) != len(va["marks"]):
                continue
            gb = np.diff(vb["marks"])
            if float(np.max(np.abs(ga - gb))) <= 0.002:
                pairs.append((va, vb, float(vb["marks"][0] - va["marks"][0])))
    if not pairs:
        return []
    offs = np.array([p[2] for p in pairs])
    med = float(np.median(offs))
    keep = [(a, b) for a, b, o in pairs if abs(o - med) <= 0.015]
    return keep


# ---------------------------------------------------------------- streaming extraction

def extract_all(work_dir: Path, ffmpeg_bin: str, out_tsv: Path, out_sha: Path) -> list[dict]:
    raw_dir = work_dir / "tmp_audio"
    raw_dir.mkdir(parents=True, exist_ok=True)
    sha_lines: list[str] = []

    # Verify S01 & S19A metadata CSVs
    s01_csv = work_dir / "DominicaCodas.csv"
    s19a_csv = work_dir / "dswp-2014-2016-retagged-maor-2025.csv"
    if not s01_csv.exists():
        download_url(
            "https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv",
            s01_csv,
        )
    if not s19a_csv.exists():
        download_url(
            "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv",
            s19a_csv,
        )
    h_s01 = sha256_file(s01_csv)
    h_s19a = sha256_file(s19a_csv)
    if h_s01 != S01_SHA or h_s19a != S19A_SHA:
        raise RuntimeError(f"CSV checksum mismatch: S01={h_s01}, S19A={h_s19a}")
    sha_lines.append(f"{h_s01}  S01/DominicaCodas.csv")
    sha_lines.append(f"{h_s19a}  S19A/dswp-2014-2016-retagged-maor-2025.csv")

    rng = np.random.default_rng(20261222)
    rows_out: list[dict] = []

    # ---------------- 1. S04 (2018-05-20 sw140a/b, 2018-05-23 sw143a)
    print("[S04] Listing Google Drive folders...", flush=True)
    xls_ids = find_drive_ids(S04_XLS_FOLDER, r"sw14[0-9][ab]_Coda_[0-9]+\.xls")
    flac_ids = find_drive_ids(S04_FLAC_FOLDER, r"sw14[0-9][ab]_Coda_[0-9]+\.flac")
    print(f"[S04] Found {len(xls_ids)} xls, {len(flac_ids)} flac", flush=True)

    s04_meta_by_stem: dict[str, list[dict]] = {}
    for xls_name in sorted(xls_ids):
        stem = xls_name[:-4]
        p = raw_dir / xls_name
        download_url(f"https://drive.usercontent.google.com/download?id={xls_ids[xls_name]}&export=download&confirm=t", p)
        sha_lines.append(f"{sha256_file(p)}  S04/{xls_name}")
        sheet = read_xls_first_sheet(p)
        tag = stem.split("_")[0]
        recs = []
        for r_idx in range(1, len(sheet)):
            v = sheet[r_idx]
            if not v or v[0] == "" or v[0] is None:
                continue
            focal_raw = v[1] if len(v) > 1 else ""
            focal = None if focal_raw == "" or focal_raw is None else int(round(float(focal_raw)))
            ipi_raw = v[3] if len(v) > 3 else ""
            ipi_val = float(ipi_raw) if (ipi_raw != "" and ipi_raw is not None) else None
            marks = [float(x) for x in v[4:] if x != "" and x is not None]
            recs.append(
                {
                    "tag": tag,
                    "date": DATES[tag],
                    "stem": stem,
                    "row": r_idx + 1,
                    "view_id": f"{stem}:r{r_idx + 1}",
                    "focal": focal,
                    "table_ipi": ipi_val,
                    "marks": marks,
                }
            )
        s04_meta_by_stem[stem] = recs
        p.unlink()

    # Pass 1: stream each S04 FLAC once, extract features, shifted/reversed, and noise-equalized wearer copies
    s04_tag_rows: list[dict] = []
    s04_overlap_views: dict[str, list[dict]] = defaultdict(list)

    for flac_name in sorted(flac_ids):
        stem = flac_name[:-5]
        if stem not in s04_meta_by_stem:
            continue
        p = raw_dir / flac_name
        download_url(f"https://drive.usercontent.google.com/download?id={flac_ids[flac_name]}&export=download&confirm=t", p)
        h_f = sha256_file(p)
        sha_lines.append(f"{h_f}  S04/{flac_name}")
        x, fs = decode_flac_to_wav_array(p, ffmpeg_bin)
        p.unlink()  # Delete raw FLAC immediately!
        mono = x[:, 0]
        bp = bandpass(mono, fs)
        recs = s04_meta_by_stem[stem]
        all_marks = np.array(sorted(t for rc in recs for t in rc["marks"]), dtype=np.float64)
        quiet_pool = extract_quiet_noise(bp, fs, all_marks, _ms(45.0, fs))
        # First measure all rows in this file
        file_items = []
        for rc in recs:
            is_ov = stem in OVERLAP_EXCLUDE_S04
            if is_ov:
                s04_overlap_views[stem].append(rc)
            feat = extract_coda_features(mono, bp, fs, rc["marks"], all_marks, search_ms=2.0, check_collisions=True)
            feat_sh = extract_coda_features(mono, bp, fs, rc["marks"], all_marks, search_ms=2.0, shift_ms=-30.0, check_collisions=False) if feat["eligible"] else {}
            feat_rv = extract_coda_features(mono, bp, fs, rc["marks"], all_marks, search_ms=2.0, reverse_click=True, check_collisions=True) if feat["eligible"] else {}
            item = {
                "source_id": "S04",
                "panel": "s04_overlap_diag" if is_ov else ("tag_primary" if rc["focal"] in (0, 1) else "s04_unlabelled"),
                "date": rc["date"],
                "tag": rc["tag"],
                "file_stem": stem,
                "view_id": rc["view_id"],
                "fs": fs,
                "is_wearer": -1 if rc["focal"] is None else int(rc["focal"]),
                "table_ipi": rc["table_ipi"],
                "feat": feat,
                "feat_sh": feat_sh,
                "feat_rv": feat_rv,
                "mono": mono,
                "bp": bp,
                "quiet_pool": quiet_pool,
            }
            file_items.append(item)
        # Keep only summary arrays needed for SNR equalization inside this file (not raw mono!)
        s04_file_nonw_snrs = [
            it["feat"]["snr_db"]
            for it in file_items
            if it["is_wearer"] == 0 and it["feat"]["eligible"] and not math.isnan(it["feat"]["snr_db"])
        ]
        # Store per-file lightweight refs for cross-file tag median computation later
        # Better: compute tag-level SNR target using the file's non-wearer median or a fixed 2-pass?
        # Even simpler: keep peak+snr cache, and run noise-equalization inside each file using
        # the file's own median non-wearer SNR (or fall back to 15 dB if no non-wearer in file) — wait:
        # strictly matching the plan ("tag median non-wearer SNR"): compute SNR target in memory?
        # We want <25 MB peak disk, and S04 uncompressed audio is ~150 MB across 30 files; too big for RAM?
        # No, we can stream tag-by-tag? Even better: compute tag_target_snr per tag using a tiny 1-line
        # log of non-wearer snrs OR re-stream only files with eligible unclipped wearers (only ~12 files!).
        # Let's store file_items without raw audio now, and store SNR-eq per file in pass 2 below.
        for it in file_items:
            del it["mono"], it["bp"], it["quiet_pool"]
            s04_tag_rows.append(it)
        print(f"  [S04] {flac_name}: {len(recs)} rows, {sum(1 for it in file_items if it['feat']['eligible'])} eligible", flush=True)

    # Compute tag-level median non-wearer SNR & wearer peak reference (label-free 75th pct of ALL codas on tag)
    tag_nonw_snr: dict[str, float] = {}
    for tag in ("sw140a", "sw140b", "sw143a"):
        vals = [it["feat"]["snr_db"] for it in s04_tag_rows if it["tag"] == tag and it["panel"] == "tag_primary" and it["is_wearer"] == 0 and it["feat"]["eligible"]]
        tag_nonw_snr[tag] = float(np.median(vals)) if vals else 15.0

    # Pass 2 on S04 files that contain >=1 eligible unclipped wearer (for exact tag-median SNR equalization)
    by_stem_eq: dict[str, list[dict]] = defaultdict(list)
    for it in s04_tag_rows:
        if it["panel"] == "tag_primary" and it["is_wearer"] == 1 and it["feat"]["eligible"] and not it["feat"]["clipped_any"]:
            if it["feat"]["snr_db"] > tag_nonw_snr[it["tag"]] + 1.0:
                by_stem_eq[it["file_stem"]].append(it)
    n_eq_fb = 0
    for stem in sorted(by_stem_eq):
        flac_name = f"{stem}.flac"
        p = raw_dir / flac_name
        download_url(f"https://drive.usercontent.google.com/download?id={flac_ids[flac_name]}&export=download&confirm=t", p)
        x, fs = decode_flac_to_wav_array(p, ffmpeg_bin)
        p.unlink()
        mono = x[:, 0]
        bp = bandpass(mono, fs)
        recs = s04_meta_by_stem[stem]
        all_marks = np.array(sorted(t for rc in recs for t in rc["marks"]), dtype=np.float64)
        quiet_pool = extract_quiet_noise(bp, fs, all_marks, _ms(45.0, fs))
        rec_map = {rc["view_id"]: rc for rc in recs}
        for it in by_stem_eq[stem]:
            rc = rec_map[it["view_id"]]
            bp_eq, fb = make_snr_equalized_copy(
                mono, bp, fs, it["feat"]["peaks"], it["feat"]["snr_db"], tag_nonw_snr[it["tag"]], quiet_pool, rng
            )
            if fb:
                n_eq_fb += 1
            it["feat_eq"] = extract_coda_features(mono, bp_eq, fs, rc["marks"], all_marks, search_ms=2.0, check_collisions=True)
    print(f"[S04] SNR-equalization pass complete (synthetic noise fallbacks: {n_eq_fb})", flush=True)

    # Label-free tag 75th-pct peak_dbfs reference (matching T-748 B3) & stranger far-IPI flag
    for tag in ("sw140a", "sw140b", "sw143a"):
        all_peaks = [it["feat"]["peak_dbfs"] for it in s04_tag_rows if it["tag"] == tag and not math.isnan(it["feat"]["peak_dbfs"])]
        ref75 = float(np.percentile(all_peaks, 75)) if all_peaks else 0.0
        w_ipis = [
            it["table_ipi"]
            for it in s04_tag_rows
            if it["tag"] == tag and it["panel"] == "tag_primary" and it["is_wearer"] == 1 and it["table_ipi"] is not None and 1.5 <= it["table_ipi"] <= 5.5
        ]
        w_med_ipi = float(np.median(w_ipis)) if w_ipis else float("nan")
        for it in s04_tag_rows:
            if it["tag"] != tag:
                continue
            it["rel_level_db"] = it["feat"]["peak_dbfs"] - ref75 if not math.isnan(it["feat"]["peak_dbfs"]) else float("nan")
            ti = it["table_ipi"]
            if it["is_wearer"] == 0 and ti is not None and 1.5 <= ti <= 5.5 and not math.isnan(w_med_ipi):
                it["stranger_far_ipi"] = int(abs(ti - w_med_ipi) > 0.25)
                it["stranger_high_ipi"] = int(ti > w_med_ipi + 0.25 and 2.0 <= ti <= 5.0)
                it["near_ipi_wearer"] = int(abs(ti - w_med_ipi) <= 0.10)
            else:
                it["stranger_far_ipi"] = 0
                it["stranger_high_ipi"] = 0
                it["near_ipi_wearer"] = 0

    # Dual-tag matches on S04 (sw140a_15/b_19, sw140a_16/b_21)
    by_stem_all = defaultdict(list)
    for it in s04_tag_rows:
        by_stem_all[it["file_stem"]].append(it)
    dual_tag_map: dict[str, str] = {}
    for fa, fb in (("sw140a_Coda_15", "sw140b_Coda_19"), ("sw140a_Coda_16", "sw140b_Coda_21")):
        mp = match_dual_tag_s04(s04_overlap_views.get(fa, []) or s04_meta_by_stem.get(fa, []), s04_meta_by_stem.get(fb, []))
        for k_idx, (va, vb) in enumerate(mp):
            gid = f"{fa}__{fb}:{k_idx}"
            dual_tag_map[va["view_id"]] = gid
            dual_tag_map[vb["view_id"]] = gid
    for it in s04_tag_rows:
        it["dual_group"] = dual_tag_map.get(it["view_id"], "")
        it["stereo_tdoa_us"] = float("nan")
        it["tdoa_on_wearer_track"] = -1
        # Scrub raw table_ipi before appending to output rows
        it.pop("table_ipi", None)
    rows_out.extend(s04_tag_rows)

    # ---------------- 2. S07 stereo tag clips 1204-1422 -> S19A lines 2-219 (sw061b, 2015-03-02)
    print("[S07-tag] Building sequence join to S19A lines 2-219...", flush=True)
    with open(s19a_csv, newline="", encoding="utf-8") as f:
        s19a_all = list(csv.DictReader(f))
    s19a_sw061b = [(i + 2, r) for i, r in enumerate(s19a_all[:218])]
    rec_order: list[str] = []
    for _, r in s19a_sw061b:
        if r["REC"] not in rec_order:
            rec_order.append(r["REC"])
    rec_rank = {rc: idx for idx, rc in enumerate(rec_order)}
    s19a_seq = sorted(s19a_sw061b, key=lambda pair: (rec_rank[pair[1]["REC"]], int(float(pair[1]["Whale"])), pair[0]))
    clips_tag = [c for c in range(1204, 1423) if c != 1390]
    assert len(clips_tag) == len(s19a_seq) == 218

    s07_tag_rows: list[dict] = []
    s07_clip_meta: dict[int, tuple[int, dict, list[float]]] = {}
    for clip_num, (line_no, r) in zip(clips_tag, s19a_seq):
        n_cl = int(r["nClicks"])
        gaps = [float(r[f"ICI{k}"]) for k in range(1, min(n_cl, 41))]
        marks = list(0.5 + np.cumsum([0.0] + gaps))
        s07_clip_meta[clip_num] = (line_no, r, marks)
        wav_name = f"{clip_num}.wav"
        p = raw_dir / wav_name
        download_url(f"{S07_BASE}/{wav_name}", p)
        sha_lines.append(f"{sha256_file(p)}  S07/{wav_name}")
        x, fs = read_wav_float(p)
        p.unlink()
        dur_err = abs(len(x) / fs - 1.0 - float(r["Duration"]))
        if dur_err > 2.5 / fs:
            raise RuntimeError(f"S07 sequence join mismatch clip {clip_num} line {line_no}: err={dur_err}")
        ch0 = x[:, 0]
        bp0 = bandpass(ch0, fs)
        bp1 = bandpass(x[:, 1], fs) if x.shape[1] >= 2 else bp0
        all_m = np.array(marks, dtype=np.float64)
        feat = extract_coda_features(ch0, bp0, fs, marks, all_m, search_ms=2.0, check_collisions=True)
        feat_sh = extract_coda_features(ch0, bp0, fs, marks, all_m, search_ms=2.0, shift_ms=-30.0, check_collisions=False) if feat["eligible"] else {}
        feat_rv = extract_coda_features(ch0, bp0, fs, marks, all_m, search_ms=2.0, reverse_click=True, check_collisions=True) if feat["eligible"] else {}
        tdoa = stereo_tdoa_us(bp0, bp1, fs, feat["peaks"]) if feat["peaks"] else None
        ipis_v = [float(r[f"IPI{k}"]) for k in range(1, min(n_cl, 40) + 1)]
        ipis_v = [v for v in ipis_v if 1.5 <= v <= 5.5]
        ti = float(np.median(ipis_v)) if ipis_v else None
        s07_tag_rows.append(
            {
                "source_id": "S07",
                "panel": "tag_primary",
                "date": DATES["sw061b"],
                "tag": "sw061b",
                "file_stem": r["REC"],
                "view_id": f"S19A:{line_no}:clip{clip_num}",
                "clip_num": clip_num,
                "tsto_local": float(r["TsTo"]),
                "dur_local": float(r["Duration"]),
                "fs": fs,
                "is_wearer": int(float(r["Focal"])),
                "table_ipi": ti,
                "feat": feat,
                "feat_sh": feat_sh,
                "feat_rv": feat_rv,
                "stereo_tdoa_us": float("nan") if tdoa is None else tdoa,
                "dual_group": "",
            }
        )
    print(f"[S07-tag] Extracted 218 clips ({sum(1 for it in s07_tag_rows if it['feat']['eligible'])} eligible)", flush=True)

    # SNR-equalization pass on S07 sw061b unclipped wearers
    nonw_s07_snrs = [it["feat"]["snr_db"] for it in s07_tag_rows if it["is_wearer"] == 0 and it["feat"]["eligible"]]
    target_s07_snr = float(np.median(nonw_s07_snrs)) if nonw_s07_snrs else 15.0
    n_eq07_fb = 0
    for it in s07_tag_rows:
        if it["is_wearer"] == 1 and it["feat"]["eligible"] and not it["feat"]["clipped_any"] and it["feat"]["snr_db"] > target_s07_snr + 1.0:
            clip_num = it["clip_num"]
            _, _, marks = s07_clip_meta[clip_num]
            wav_name = f"{clip_num}.wav"
            p = raw_dir / wav_name
            download_url(f"{S07_BASE}/{wav_name}", p)
            x, fs = read_wav_float(p)
            p.unlink()
            ch0 = x[:, 0]
            bp0 = bandpass(ch0, fs)
            all_m = np.array(marks, dtype=np.float64)
            qpool = extract_quiet_noise(bp0, fs, all_m, _ms(45.0, fs))
            bp_eq, fb = make_snr_equalized_copy(ch0, bp0, fs, it["feat"]["peaks"], it["feat"]["snr_db"], target_s07_snr, qpool, rng)
            if fb:
                n_eq07_fb += 1
            it["feat_eq"] = extract_coda_features(ch0, bp_eq, fs, marks, all_m, search_ms=2.0, check_collisions=True)
    print(f"[S07-tag] SNR-equalization pass complete (synthetic noise fallbacks: {n_eq07_fb})", flush=True)

    # Reference 75th pct peak & stranger/T-1232 flags (scrub table_ipi afterwards)
    all_p07 = [it["feat"]["peak_dbfs"] for it in s07_tag_rows if not math.isnan(it["feat"]["peak_dbfs"])]
    ref75_07 = float(np.percentile(all_p07, 75)) if all_p07 else 0.0
    w_ipis_07 = [it["table_ipi"] for it in s07_tag_rows if it["is_wearer"] == 1 and it["table_ipi"] is not None]
    w_med_07 = float(np.median(w_ipis_07)) if w_ipis_07 else float("nan")
    # Build local wearer TDOA anchor (+-60 s inside same REC)
    for it in s07_tag_rows:
        it["rel_level_db"] = it["feat"]["peak_dbfs"] - ref75_07 if not math.isnan(it["feat"]["peak_dbfs"]) else float("nan")
        ti = it["table_ipi"]
        if it["is_wearer"] == 0 and ti is not None and not math.isnan(w_med_07):
            it["stranger_far_ipi"] = int(abs(ti - w_med_07) > 0.25)
            it["stranger_high_ipi"] = int(ti > w_med_07 + 0.25 and 2.0 <= ti <= 5.0)
            it["near_ipi_wearer"] = int(abs(ti - w_med_07) <= 0.10)
        else:
            it["stranger_far_ipi"] = 0
            it["stranger_high_ipi"] = 0
            it["near_ipi_wearer"] = 0
        # Anchor TDOA on nearby wearer-labelled codas (for descriptive T-1232-style check only)
        peers = [
            o["stereo_tdoa_us"]
            for o in s07_tag_rows
            if o["file_stem"] == it["file_stem"]
            and o["view_id"] != it["view_id"]
            and o["is_wearer"] == 1
            and not math.isnan(o["stereo_tdoa_us"])
            and abs(o["tsto_local"] - it["tsto_local"]) <= 60.0
        ]
        if peers and not math.isnan(it["stereo_tdoa_us"]):
            it["tdoa_on_wearer_track"] = int(abs(it["stereo_tdoa_us"] - float(np.median(peers))) <= 3.0)
        else:
            it["tdoa_on_wearer_track"] = -1

    # Flag overlapping stereo two-source pairs (|dTDOA| > 4 us, overlapping in time inside same REC)
    ov_idx = 0
    for i in range(len(s07_tag_rows)):
        a = s07_tag_rows[i]
        if a["is_wearer"] != 1 or math.isnan(a["stereo_tdoa_us"]):
            continue
        for j in range(len(s07_tag_rows)):
            b = s07_tag_rows[j]
            if b["is_wearer"] != 0 or b["file_stem"] != a["file_stem"] or math.isnan(b["stereo_tdoa_us"]):
                continue
            ov = min(a["tsto_local"] + a["dur_local"], b["tsto_local"] + b["dur_local"]) - max(a["tsto_local"], b["tsto_local"])
            if ov > 0.0 and abs(a["stereo_tdoa_us"] - b["stereo_tdoa_us"]) > 4.0 and not a["dual_group"] and not b["dual_group"]:
                gid = f"sw061b_ov:{ov_idx}"
                a["dual_group"] = gid
                b["dual_group"] = gid
                ov_idx += 1
    for it in s07_tag_rows:
        it.pop("table_ipi", None)
        it.pop("clip_num", None)
        it.pop("tsto_local", None)
        it.pop("dur_local", None)
    rows_out.extend(s07_tag_rows)

    # ---------------- 3. S07 boat hydrophone clips 1-362 (12 dates Jan-Mar 2005, zero wearers!)
    print("[S07-boat] Streaming 362 zero-wearer boat clips (12 dates)...", flush=True)
    clip_map_path = Path("experiments/s07-join-audit/clip-rows.csv")
    clip_to_line: dict[int, int] = {}
    with open(clip_map_path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            c = int(row["clip"])
            if 1 <= c <= 362:
                clip_to_line[c] = int(row["line"])
    s01_lines: dict[int, dict] = {}
    with open(s01_csv, newline="", encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f), start=2):
            s01_lines[idx] = row

    boat_rows: list[dict] = []
    for c in range(1, 363):
        ln = clip_to_line[c]
        r = s01_lines[ln]
        n_cl = int(r["nClicks"])
        gaps = []
        for k in range(1, min(n_cl, 41)):
            gv = r.get(f"ICI{k}", "")
            if gv not in ("", None):
                gaps.append(float(gv))
        marks = list(0.5 + np.cumsum([0.0] + gaps)) if gaps else []
        d_raw = r["Date"]  # DD/MM/YYYY
        dd, mm, yyyy = d_raw.split("/")
        iso_date = f"{yyyy}-{mm.zfill(2)}-{dd.zfill(2)}"
        wav_name = f"{c}.wav"
        p = raw_dir / wav_name
        download_url(f"{S07_BASE}/{wav_name}", p)
        sha_lines.append(f"{sha256_file(p)}  S07/{wav_name}")
        x, fs = read_wav_float(p)
        p.unlink()
        ch0 = x[:, 0]
        bp0 = bandpass(ch0, fs)
        feat = extract_coda_features(ch0, bp0, fs, marks, np.array(marks, dtype=np.float64), search_ms=5.0, check_collisions=True)
        boat_rows.append(
            {
                "source_id": "S07_boat",
                "panel": "boat_stranger",
                "date": iso_date,
                "tag": "boat2005",
                "file_stem": "boat2005",
                "view_id": f"S01:{ln}:clip{c}",
                "fs": fs,
                "is_wearer": 0,
                "rel_level_db": float("nan"),
                "stranger_far_ipi": 0,
                "stranger_high_ipi": 0,
                "near_ipi_wearer": 0,
                "dual_group": "",
                "stereo_tdoa_us": float("nan"),
                "tdoa_on_wearer_track": -1,
                "feat": feat,
                "feat_sh": {},
                "feat_rv": {},
            }
        )
    all_pb = [it["feat"]["peak_dbfs"] for it in boat_rows if not math.isnan(it["feat"]["peak_dbfs"])]
    ref75_b = float(np.percentile(all_pb, 75)) if all_pb else 0.0
    for it in boat_rows:
        it["rel_level_db"] = it["feat"]["peak_dbfs"] - ref75_b if not math.isnan(it["feat"]["peak_dbfs"]) else float("nan")
    print(f"[S07-boat] Extracted 362 clips ({sum(1 for it in boat_rows if it['feat']['eligible'])} eligible)", flush=True)
    rows_out.extend(boat_rows)

    # Save SHA-256 manifest
    out_sha.write_text("\n".join(sorted(sha_lines)) + "\n", encoding="utf-8")
    return rows_out


# ---------------------------------------------------------------- scoring & derived table

def _mat(items: list[dict], cols: list[str], key: str = "feat") -> np.ndarray:
    rows = []
    for it in items:
        src = it[key] if key != "top" else it
        vals = []
        for c in cols:
            if c in ("rel_level_db",):
                vals.append(float(it["rel_level_db"]))
            else:
                vals.append(float(src[c]))
        rows.append(vals)
    return np.array(rows, dtype=np.float64)


def _fmt(v: object) -> str:
    if v is None:
        return ""
    if isinstance(v, float):
        if math.isnan(v):
            return ""
        return f"{v:.6f}"
    return str(v)


def score_and_write(rows_out: list[dict], out_tsv: Path) -> dict:
    primary = [it for it in rows_out if it["panel"] == "tag_primary" and it["feat"]["eligible"]]
    tag_dates = sorted({it["date"] for it in primary})
    print(f"\n=== PRIMARY ELIGIBLE TAG CODAS: {len(primary)} across {tag_dates} ===")
    for d in tag_dates:
        sub = [it for it in primary if it["date"] == d]
        print(
            f"  {d}: n={len(sub)} wearer={sum(it['is_wearer'] for it in sub)} "
            f"unclipped={sum(1 for it in sub if not it['feat']['clipped_any'])} "
            f"uncl_wearer={sum(1 for it in sub if it['is_wearer'] == 1 and not it['feat']['clipped_any'])}"
        )

    # Exclusions summary
    excl = Counter()
    for it in rows_out:
        if it["panel"] == "tag_primary" and not it["feat"]["eligible"]:
            excl[(it["date"], it["feat"]["abstain_reason"])] += 1
    if excl:
        print("  Exclusions:", dict(sorted(excl.items())))

    # Assign LODO out-of-fold probabilities
    models_by_date: dict[str, dict] = {}
    for d in tag_dates:
        tr = [it for it in primary if it["date"] != d]
        te = [it for it in primary if it["date"] == d]
        y_tr = np.array([it["is_wearer"] for it in tr], dtype=int)
        m0_p = float(np.mean(y_tr))
        m_rel = fit_logreg(_mat(tr, BASE_REL_COLS), y_tr)
        m_raw = fit_logreg(_mat(tr, BASE_RAW_COLS), y_tr)
        m_clip = fit_logreg(_mat(tr, BASE_CLIP_COLS), y_tr)
        m_phys = fit_logreg(_mat(tr, PHYS_COLS), y_tr)
        m_comb = fit_logreg(_mat(tr, BASE_REL_COLS + PHYS_COLS), y_tr)
        models_by_date[d] = {"m_rel": m_rel, "m_phys": m_phys, "m_comb": m_comb, "m0_p": m0_p}

        p_rel = predict_logreg(m_rel, _mat(te, BASE_REL_COLS))
        p_raw = predict_logreg(m_raw, _mat(te, BASE_RAW_COLS))
        p_clip = predict_logreg(m_clip, _mat(te, BASE_CLIP_COLS))
        p_phys = predict_logreg(m_phys, _mat(te, PHYS_COLS))
        p_comb = predict_logreg(m_comb, _mat(te, BASE_REL_COLS + PHYS_COLS))

        for i, it in enumerate(te):
            it["m0_oof_p"] = m0_p
            it["m1_rel_oof_p"] = float(p_rel[i])
            it["m1_raw_oof_p"] = float(p_raw[i])
            it["m1_clip_oof_p"] = float(p_clip[i])
            it["m2_oof_p"] = float(p_phys[i])
            it["m3_oof_p"] = float(p_comb[i])
            if it.get("feat_eq") and it["feat_eq"].get("eligible"):
                it["m2_eq_p"] = float(predict_logreg(m_phys, _mat([it], PHYS_COLS, key="feat_eq"))[0])
            if it.get("feat_sh") and it["feat_sh"].get("eligible"):
                it["m2_sh_p"] = float(predict_logreg(m_phys, _mat([it], PHYS_COLS, key="feat_sh"))[0])
            if it.get("feat_rv") and it["feat_rv"].get("eligible"):
                it["m2_rv_p"] = float(predict_logreg(m_phys, _mat([it], PHYS_COLS, key="feat_rv"))[0])

    # Fit full 3-date M2 for OOD boat clips and S04 dual-tag diagnostic
    y_all = np.array([it["is_wearer"] for it in primary], dtype=int)
    m_phys_full = fit_logreg(_mat(primary, PHYS_COLS), y_all)
    m_rel_full = fit_logreg(_mat(primary, BASE_REL_COLS), y_all)
    for it in rows_out:
        if it["panel"] in ("boat_stranger", "s04_overlap_diag") and it["feat"]["eligible"]:
            it["m2_oof_p"] = float(predict_logreg(m_phys_full, _mat([it], PHYS_COLS))[0])
            it["m1_rel_oof_p"] = float(predict_logreg(m_rel_full, _mat([it], BASE_REL_COLS))[0])

    # Also store per-tag loudness quartile (label-free) for stratified permutation null
    for tag in sorted({it["tag"] for it in primary}):
        sub = [it for it in primary if it["tag"] == tag]
        qs = np.quantile([it["rel_level_db"] for it in sub], [0.25, 0.5, 0.75])
        for it in sub:
            v = it["rel_level_db"]
            it["lvl_q"] = int(np.searchsorted(qs, v))

    # Write derived TSV (ZERO raw audio, timestamps, or verbatim S04/S19A values!)
    fields = [
        "source_id", "panel", "date", "tag", "file_stem", "view_id", "fs", "eligible", "abstain_reason",
        "is_wearer", "n_valid", "n_d2m", "n_ipi", "clipped_any", "clipped_frac",
        "rel_level_db", "peak_dbfs", "snr_db", "lvl_q",
        "env_coh", "wav_coh", "ipi_mad_ms", "ipi_mad_log", "acf_peak", "d2m_db", "p0_share",
        "d2m_db_rev", "p0_share_rev", "d2m_db_shift",
        "stranger_far_ipi", "stranger_high_ipi", "near_ipi_wearer", "dual_group",
        "stereo_tdoa_us", "tdoa_on_wearer_track",
        "m0_oof_p", "m1_rel_oof_p", "m1_raw_oof_p", "m1_clip_oof_p", "m2_oof_p", "m3_oof_p",
        "m2_eq_p", "m2_sh_p", "m2_rv_p",
    ]
    with open(out_tsv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
        w.writeheader()
        for it in rows_out:
            ft = it["feat"]
            fr = it.get("feat_rv") or {}
            fs_ = it.get("feat_sh") or {}
            row = {
                "source_id": it["source_id"],
                "panel": it["panel"],
                "date": it["date"],
                "tag": it["tag"],
                "file_stem": it["file_stem"],
                "view_id": it["view_id"],
                "fs": it["fs"],
                "eligible": ft["eligible"],
                "abstain_reason": ft["abstain_reason"],
                "is_wearer": it["is_wearer"],
                "n_valid": ft["n_valid"],
                "n_d2m": ft["n_d2m"],
                "n_ipi": ft["n_ipi"],
                "clipped_any": ft["clipped_any"],
                "clipped_frac": _fmt(ft["clipped_frac"]),
                "rel_level_db": _fmt(it["rel_level_db"]),
                "peak_dbfs": _fmt(ft["peak_dbfs"]),
                "snr_db": _fmt(ft["snr_db"]),
                "lvl_q": _fmt(it.get("lvl_q")),
                "env_coh": _fmt(ft.get("env_coh")),
                "wav_coh": _fmt(ft.get("wav_coh")),
                "ipi_mad_ms": _fmt(ft.get("ipi_mad_ms")),
                "ipi_mad_log": _fmt(ft.get("ipi_mad_log")),
                "acf_peak": _fmt(ft.get("acf_peak")),
                "d2m_db": _fmt(ft.get("d2m_db")),
                "p0_share": _fmt(ft.get("p0_share")),
                "d2m_db_rev": _fmt(fr.get("d2m_db")),
                "p0_share_rev": _fmt(fr.get("p0_share")),
                "d2m_db_shift": _fmt(fs_.get("d2m_db")),
                "stranger_far_ipi": it["stranger_far_ipi"],
                "stranger_high_ipi": it["stranger_high_ipi"],
                "near_ipi_wearer": it["near_ipi_wearer"],
                "dual_group": it["dual_group"],
                "stereo_tdoa_us": _fmt(it.get("stereo_tdoa_us")),
                "tdoa_on_wearer_track": it.get("tdoa_on_wearer_track", -1),
                "m0_oof_p": _fmt(it.get("m0_oof_p")),
                "m1_rel_oof_p": _fmt(it.get("m1_rel_oof_p")),
                "m1_raw_oof_p": _fmt(it.get("m1_raw_oof_p")),
                "m1_clip_oof_p": _fmt(it.get("m1_clip_oof_p")),
                "m2_oof_p": _fmt(it.get("m2_oof_p")),
                "m3_oof_p": _fmt(it.get("m3_oof_p")),
                "m2_eq_p": _fmt(it.get("m2_eq_p")),
                "m2_sh_p": _fmt(it.get("m2_sh_p")),
                "m2_rv_p": _fmt(it.get("m2_rv_p")),
            }
            w.writerow(row)
    print(f"Wrote derived table: {out_tsv} ({len(rows_out)} rows)")

    # Print full frozen report from derived table!
    return print_report_from_rows(out_tsv)


def print_report_from_rows(tsv_path: Path) -> dict:
    """Compute every frozen gate and diagnostic directly from the derived TSV."""
    with open(tsv_path, newline="", encoding="utf-8") as f:
        all_rows = list(csv.DictReader(f, delimiter="\t"))

    def flt(r: dict, k: str) -> float:
        return float(r[k]) if r[k] != "" else float("nan")

    primary = [r for r in all_rows if r["panel"] == "tag_primary" and r["eligible"] == "1"]
    tag_dates = sorted({r["date"] for r in primary})

    print("\n--- LODO RESULTS (ALL ELIGIBLE VIEWS) ---")
    per_date = {}
    for model_key, label in [
        ("m0_oof_p", "M0_prior"),
        ("m1_raw_oof_p", "M1_raw"),
        ("m1_rel_oof_p", "M1_rel"),
        ("m1_clip_oof_p", "M1_clip"),
        ("m2_oof_p", "M2_phys6"),
        ("m3_oof_p", "M3_rel+phys6"),
    ]:
        aucs, bas, lls, brs, eces, ab_accs, ab_rates = [], [], [], [], [], [], []
        parts = []
        for d in tag_dates:
            sub = [r for r in primary if r["date"] == d]
            y = np.array([int(r["is_wearer"]) for r in sub])
            p = np.array([flt(r, model_key) for r in sub])
            auc = roc_auc(y, p)
            ba = balanced_acc(y, (p >= 0.5).astype(int))
            ll = log_loss_bits(y, p)
            br = brier_score(y, p)
            ece = ece_10(y, p)
            dec = (p <= 0.2) | (p >= 0.8)
            ab_r = float(1.0 - np.mean(dec))
            ab_a = balanced_acc(y[dec], (p[dec] >= 0.5).astype(int)) if np.any(dec) else float("nan")
            aucs.append(auc); bas.append(ba); lls.append(ll); brs.append(br); eces.append(ece)
            ab_accs.append(ab_a); ab_rates.append(ab_r)
            parts.append(f"{d}: AUC={auc:.3f} BA={ba:.3f} LL={ll:.3f} ECE={ece:.3f} ab={ab_r:.2f}")
        per_date[label] = {"aucs": aucs, "bas": bas, "lls": lls, "brs": brs, "eces": eces, "ab_accs": ab_accs, "ab_rates": ab_rates}
        print(f"  {label:12s} | eq-date AUC={np.mean(aucs):.4f} BA={np.mean(bas):.4f} LL={np.mean(lls):.4f} Brier={np.mean(brs):.4f} ECE={np.mean(eces):.4f} abAcc={np.nanmean(ab_accs):.4f} abRate={np.mean(ab_rates):.3f}")
        for pt in parts:
            print(f"      {pt}")

    # Univariate physical AUCs (orientation-checked)
    print("\n--- UNIVARIATE FEATURE AUCS (wearer=1) ---")
    for feat in ["rel_level_db", "snr_db", "env_coh", "wav_coh", "ipi_mad_ms", "acf_peak", "d2m_db", "p0_share"]:
        vals = []
        for d in tag_dates:
            sub = [r for r in primary if r["date"] == d]
            y = np.array([int(r["is_wearer"]) for r in sub])
            x = np.array([flt(r, feat) for r in sub])
            vals.append(roc_auc(y, x))
        print(f"  {feat:14s}: {tag_dates[0]}={vals[0]:.3f}  {tag_dates[1]}={vals[1]:.3f}  {tag_dates[2]}={vals[2]:.3f}  mean={np.mean(vals):.3f}")

    # Unclipped-only LODO refit & OOF
    print("\n--- UNCLIPPED-ONLY VIEWS (clipped_any == 0) ---")
    uncl = [r for r in primary if r["clipped_any"] == "0"]
    uncl_refit = {}
    for d in tag_dates:
        tr = [r for r in uncl if r["date"] != d]
        te = [r for r in uncl if r["date"] == d]
        y_tr = np.array([int(r["is_wearer"]) for r in tr], dtype=int)
        y_te = np.array([int(r["is_wearer"]) for r in te], dtype=int)
        Xtr_rel = np.array([[flt(r, c) for c in BASE_REL_COLS] for r in tr])
        Xte_rel = np.array([[flt(r, c) for c in BASE_REL_COLS] for r in te])
        Xtr_p = np.array([[flt(r, c) for c in PHYS_COLS] for r in tr])
        Xte_p = np.array([[flt(r, c) for c in PHYS_COLS] for r in te])
        p_rel = predict_logreg(fit_logreg(Xtr_rel, y_tr), Xte_rel)
        p_p = predict_logreg(fit_logreg(Xtr_p, y_tr), Xte_p)
        p_comb = predict_logreg(fit_logreg(np.hstack([Xtr_rel, Xtr_p]), y_tr), np.hstack([Xte_rel, Xte_p]))
        uncl_refit[d] = {
            "n": len(te),
            "y": y_te,
            "m1_rel": p_rel,
            "m2": p_p,
            "m3": p_comb,
        }
        print(
            f"  {d} (n={len(te)}, w={int(np.sum(y_te))}): "
            f"M1_rel AUC={roc_auc(y_te, p_rel):.3f} LL={log_loss_bits(y_te, p_rel):.3f} | "
            f"M2 AUC={roc_auc(y_te, p_p):.3f} LL={log_loss_bits(y_te, p_p):.3f} | "
            f"M3 AUC={roc_auc(y_te, p_comb):.3f} LL={log_loss_bits(y_te, p_comb):.3f}"
        )
    uncl_m1_ll = float(np.mean([log_loss_bits(v["y"], v["m1_rel"]) for v in uncl_refit.values()]))
    uncl_m3_ll = float(np.mean([log_loss_bits(v["y"], v["m3"]) for v in uncl_refit.values()]))
    uncl_m1_auc = float(np.mean([roc_auc(v["y"], v["m1_rel"]) for v in uncl_refit.values()]))
    uncl_m3_auc = float(np.mean([roc_auc(v["y"], v["m3"]) for v in uncl_refit.values()]))
    uncl_m2_auc = float(np.mean([roc_auc(v["y"], v["m2"]) for v in uncl_refit.values()]))
    print(f"  eq-date unclipped: M1_rel AUC={uncl_m1_auc:.4f} LL={uncl_m1_ll:.4f} | M2 AUC={uncl_m2_auc:.4f} | M3 AUC={uncl_m3_auc:.4f} LL={uncl_m3_ll:.4f}")

    # Stratified within-(tag, lvl_q) permutation null on unclipped views for M3 vs M1_rel LL gain
    rng = np.random.default_rng(4207)
    obs_gain = uncl_m1_ll - uncl_m3_ll
    strata: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i, r in enumerate(uncl):
        strata[(r["tag"], r["lvl_q"])].append(i)
    y_uncl_orig = np.array([int(r["is_wearer"]) for r in uncl], dtype=int)
    d_uncl = np.array([r["date"] for r in uncl])
    X_uncl_rel = np.array([[flt(r, c) for c in BASE_REL_COLS] for r in uncl])
    X_uncl_p = np.array([[flt(r, c) for c in PHYS_COLS] for r in uncl])
    X_uncl_comb = np.hstack([X_uncl_rel, X_uncl_p])
    # Permute physics rows within each (tag, lvl_q) stratum (actually within (tag, lvl_q, is_wearer) preserves y?
    # No: to test whether F_phys adds info beyond loudness, permute F_phys rows within (tag, lvl_q)!)
    n_perm = 1000
    perm_ge = 0
    perm_gains = []
    for _ in range(n_perm):
        Xp_perm = X_uncl_p.copy()
        for idxs in strata.values():
            if len(idxs) > 1:
                shuf = rng.permutation(idxs)
                Xp_perm[idxs] = X_uncl_p[shuf]
        Xc_perm = np.hstack([X_uncl_rel, Xp_perm])
        lls_m1, lls_m3 = [], []
        for d in tag_dates:
            tr = d_uncl != d
            te = d_uncl == d
            # M1_rel does not change under permuting F_phys
            lls_m1.append(log_loss_bits(uncl_refit[d]["y"], uncl_refit[d]["m1_rel"]))
            p3 = predict_logreg(fit_logreg(Xc_perm[tr], y_uncl_orig[tr]), Xc_perm[te])
            lls_m3.append(log_loss_bits(y_uncl_orig[te], p3))
        g = float(np.mean(lls_m1) - np.mean(lls_m3))
        perm_gains.append(g)
        if g >= obs_gain:
            perm_ge += 1
    perm_p = (perm_ge + 1) / (n_perm + 1)
    print(f"  Stratified (tag, lvl_q) perm null on unclipped LL gain ({n_perm} perms): obs={obs_gain:+.4f}, null_med={np.median(perm_gains):+.4f}, p={perm_p:.4f}")

    # Disjoint +-3.0 dB RMS/peak level-matched opposite-label pairs within file_stem
    def eval_level_matched(pool: list[dict], label: str) -> tuple[int, int, int, int]:
        by_file: dict[str, list[dict]] = defaultdict(list)
        for r in pool:
            by_file[r["file_stem"]].append(r)
        w_m2 = w_m1 = tot = 0
        dates_used = set()
        for fs_key in sorted(by_file):
            items = by_file[fs_key]
            ws = [r for r in items if r["is_wearer"] == "1"]
            ns = [r for r in items if r["is_wearer"] == "0"]
            cands = []
            for i, a in enumerate(ws):
                for j, b in enumerate(ns):
                    dd = abs(flt(a, "rel_level_db") - flt(b, "rel_level_db"))
                    if dd <= 3.0:
                        cands.append((dd, i, j))
            cands.sort(key=lambda t: (t[0], t[1], t[2]))
            used_w, used_n = set(), set()
            for dd, i, j in cands:
                if i in used_w or j in used_n:
                    continue
                used_w.add(i); used_n.add(j)
                tot += 1
                dates_used.add(ws[i]["date"])
                if flt(ws[i], "m2_oof_p") > flt(ns[j], "m2_oof_p"):
                    w_m2 += 1
                if flt(ws[i], "m1_rel_oof_p") > flt(ns[j], "m1_rel_oof_p"):
                    w_m1 += 1
        print(f"  Level-matched +-3 dB ({label}): M2={w_m2}/{tot} ({w_m2/tot if tot else float('nan'):.3f}) vs M1_rel={w_m1}/{tot} ({w_m1/tot if tot else float('nan'):.3f}), dates={len(dates_used)}")
        return w_m2, w_m1, tot, len(dates_used)

    print("\n--- LEVEL-MATCHED +-3 dB OPPOSITE-LABEL PAIRS ---")
    lm_all = eval_level_matched(primary, "all")
    lm_uncl = eval_level_matched(uncl, "unclipped")

    # SNR-equalization control
    print("\n--- SNR-EQUALIZATION CONTROL (unclipped wearers degraded to tag median non-wearer SNR) ---")
    eq_aucs = []
    for d in tag_dates:
        sub_w = [r for r in uncl if r["date"] == d and r["is_wearer"] == "1" and r["m2_eq_p"] != ""]
        sub_w_keep = [r for r in uncl if r["date"] == d and r["is_wearer"] == "1" and r["m2_eq_p"] == ""]
        sub_n = [r for r in uncl if r["date"] == d and r["is_wearer"] == "0"]
        ys = np.array([1] * (len(sub_w) + len(sub_w_keep)) + [0] * len(sub_n))
        ps = np.array([flt(r, "m2_eq_p") for r in sub_w] + [flt(r, "m2_oof_p") for r in sub_w_keep] + [flt(r, "m2_oof_p") for r in sub_n])
        auc_eq = roc_auc(ys, ps)
        eq_aucs.append(auc_eq)
        print(f"  {d}: degraded_wearers={len(sub_w)} kept={len(sub_w_keep)} nonw={len(sub_n)} -> M2_eq AUC={auc_eq:.3f}")
    eq_mean_auc = float(np.mean(eq_aucs))
    print(f"  eq-date SNR-equalized M2 AUC={eq_mean_auc:.4f}")

    # Pre-click shift (-30 ms) and time-reverse waveform controls
    print("\n--- PLACEBOS (-30 ms shift, time-reversed click) ---")
    sh_aucs, rv_aucs, d2m_orig, d2m_rv, p0_orig, p0_rv = [], [], [], [], [], []
    for d in tag_dates:
        ss = [r for r in primary if r["date"] == d and r["m2_sh_p"] != ""]
        rr = [r for r in primary if r["date"] == d and r["m2_rv_p"] != ""]
        sa = roc_auc([int(r["is_wearer"]) for r in ss], [flt(r, "m2_sh_p") for r in ss]) if ss else float("nan")
        ra = roc_auc([int(r["is_wearer"]) for r in rr], [flt(r, "m2_rv_p") for r in rr]) if rr else float("nan")
        sh_aucs.append(sa); rv_aucs.append(ra)
        ww = [r for r in primary if r["date"] == d and r["is_wearer"] == "1" and r["d2m_db_rev"] != ""]
        d2m_orig.extend([flt(r, "d2m_db") for r in ww])
        d2m_rv.extend([flt(r, "d2m_db_rev") for r in ww])
        wwp = [r for r in primary if r["date"] == d and r["is_wearer"] == "1" and r["p0_share_rev"] != ""]
        p0_orig.extend([flt(r, "p0_share") for r in wwp])
        p0_rv.extend([flt(r, "p0_share_rev") for r in wwp])
        print(f"  {d}: -30ms shift M2 AUC={sa:.3f} (n={len(ss)}) | reversed M2 AUC={ra:.3f} (n={len(rr)})")
    if d2m_orig and p0_orig:
        print(f"  Wearer d2m_db median (n={len(d2m_orig)}): orig={np.median(d2m_orig):+.2f} dB -> reversed={np.median(d2m_rv):+.2f} dB | p0_share (n={len(p0_orig)}): orig={np.median(p0_orig):.3f} -> rev={np.median(p0_rv):.3f}")

    # Stranger-whale rejection: same-tag far-IPI & high-IPI & 12-date boat hydrophone
    print("\n--- STRANGER-WHALE REJECTION ---")
    far_s = [r for r in primary if r["stranger_far_ipi"] == "1"]
    hi_s = [r for r in primary if r["stranger_high_ipi"] == "1"]
    far_fp50 = sum(1 for r in far_s if flt(r, "m2_oof_p") >= 0.5)
    far_fp80 = sum(1 for r in far_s if flt(r, "m2_oof_p") >= 0.8)
    m1_far_fp50 = sum(1 for r in far_s if flt(r, "m1_rel_oof_p") >= 0.5)
    hi_fp50 = sum(1 for r in hi_s if flt(r, "m2_oof_p") >= 0.5)
    hi_fp80 = sum(1 for r in hi_s if flt(r, "m2_oof_p") >= 0.8)
    print(f"  Same-tag far-IPI (|dIPI|>0.25 ms, n={len(far_s)}): M2 P>=0.5 = {far_fp50}/{len(far_s)} ({far_fp50/len(far_s) if far_s else float('nan'):.3f}), P>=0.8 = {far_fp80}/{len(far_s)} ({far_fp80/len(far_s) if far_s else float('nan'):.3f}) | M1_rel P>=0.5 = {m1_far_fp50}/{len(far_s)}")
    print(f"  Same-tag high-IPI (dIPI>+0.25, 2-5 ms, n={len(hi_s)}): M2 P>=0.5 = {hi_fp50}/{len(hi_s)} ({hi_fp50/len(hi_s) if hi_s else float('nan'):.3f}), P>=0.8 = {hi_fp80}/{len(hi_s)} ({hi_fp80/len(hi_s) if hi_s else float('nan'):.3f})")

    boat = [r for r in all_rows if r["panel"] == "boat_stranger" and r["eligible"] == "1"]
    boat_dates = sorted({r["date"] for r in boat})
    b_fp50 = sum(1 for r in boat if flt(r, "m2_oof_p") >= 0.5)
    b_fp80 = sum(1 for r in boat if flt(r, "m2_oof_p") >= 0.8)
    b_m1_50 = sum(1 for r in boat if flt(r, "m1_rel_oof_p") >= 0.5)
    b_date_rates = [
        sum(1 for r in boat if r["date"] == bd and flt(r, "m2_oof_p") >= 0.5) / sum(1 for r in boat if r["date"] == bd)
        for bd in boat_dates
    ]
    print(f"  Boat 2005 OOD (0 wearers, n={len(boat)}, {len(boat_dates)} dates): M2 P>=0.5 = {b_fp50}/{len(boat)} ({b_fp50/len(boat) if boat else float('nan'):.3f}, eq-date={np.mean(b_date_rates):.3f}), P>=0.8 = {b_fp80}/{len(boat)} ({b_fp80/len(boat) if boat else float('nan'):.3f}) | M1_rel P>=0.5 = {b_m1_50}/{len(boat)}")

    # Multi-receiver diagnostics
    print("\n--- MULTI-RECEIVER DIAGNOSTICS (DESCRIPTIVE) ---")
    ov_groups: dict[str, list[dict]] = defaultdict(list)
    for r in all_rows:
        if r["dual_group"] and r["eligible"] == "1":
            ov_groups[r["dual_group"]].append(r)
    sw_wins = sw_tot = 0
    s04_single_wins = s04_single_tot = 0
    s04_neither_fp = s04_neither_tot = 0
    s04_both_list = []
    for gid, grp in sorted(ov_groups.items()):
        if len(grp) != 2:
            continue
        if gid.startswith("sw061b_ov:"):
            w = [r for r in grp if r["is_wearer"] == "1"]
            nw = [r for r in grp if r["is_wearer"] == "0"]
            if len(w) == 1 and len(nw) == 1:
                sw_tot += 1
                if flt(w[0], "m2_oof_p") > flt(nw[0], "m2_oof_p"):
                    sw_wins += 1
        else:
            fvals = sorted(int(r["is_wearer"]) for r in grp)
            if fvals == [0, 0]:
                s04_neither_tot += 2
                s04_neither_fp += sum(1 for r in grp if flt(r, "m2_oof_p") >= 0.5)
            elif fvals == [0, 1]:
                w = [r for r in grp if r["is_wearer"] == "1"][0]
                nw = [r for r in grp if r["is_wearer"] == "0"][0]
                s04_single_tot += 1
                if flt(w, "m2_oof_p") > flt(nw, "m2_oof_p"):
                    s04_single_wins += 1
            elif fvals == [1, 1]:
                s04_both_list.append((gid, grp[0]["tag"], flt(grp[0], "m2_oof_p"), grp[1]["tag"], flt(grp[1], "m2_oof_p")))
    print(f"  S07 stereo >4 us overlapping pairs: M2 wearer > other in {sw_wins}/{sw_tot}")
    print(f"  S04 dual-tag: single-credit own>far={s04_single_wins}/{s04_single_tot} | neither-credit FP(>=0.5)={s04_neither_fp}/{s04_neither_tot} | both-credit={len(s04_both_list)}")
    for gid, t0, p0, t1, p1 in s04_both_list:
        print(f"      {gid}: {t0}={p0:.3f} vs {t1}={p1:.3f}")
    t1232 = [r for r in primary if r["tag"] == "sw061b" and r["is_wearer"] == "0" and r["near_ipi_wearer"] == "1" and r["tdoa_on_wearer_track"] == "1"]
    print(f"  S07 quiet near-IPI on-wearer-TDOA-track codas (T-1232-like): n={len(t1232)}, M2>=0.5={sum(1 for r in t1232 if flt(r, 'm2_oof_p') >= 0.5)}")

    # Frozen verdict gates
    m2_d = per_date["M2_phys6"]
    m1_d = per_date["M1_rel"]
    m3_d = per_date["M3_rel+phys6"]
    m2_auc_mean = float(np.mean(m2_d["aucs"]))
    m2_ba_mean = float(np.mean(m2_d["bas"]))
    m2_ece_mean = float(np.mean(m2_d["eces"]))
    m2_ab_acc = float(np.nanmean(m2_d["ab_accs"]))
    m2_ab_rate = float(np.mean(m2_d["ab_rates"]))
    ll_drops = [m1_d["lls"][i] - m3_d["lls"][i] for i in range(len(tag_dates))]
    auc_rises = [m3_d["aucs"][i] - m1_d["aucs"][i] for i in range(len(tag_dates))]
    g2_dates_hit = sum(1 for i in range(len(tag_dates)) if ll_drops[i] >= 0.05 or auc_rises[i] >= 0.02)

    g1 = m2_auc_mean >= 0.75 and min(m2_d["aucs"]) >= 0.65 and m2_ba_mean >= 0.65
    g2 = (g2_dates_hit >= 2) and (np.mean(ll_drops) > 0.0) and (uncl_m3_ll < uncl_m1_ll) and (uncl_m3_auc > uncl_m1_auc) and (perm_p <= 0.05)
    g3 = (lm_all[2] >= 20) and (lm_all[3] >= 2) and (lm_all[0] / lm_all[2] > 0.60) and (lm_all[0] > lm_all[1])
    g4 = eq_mean_auc >= 0.65
    g5 = (m2_ece_mean <= 0.12) or (m2_ab_acc >= 0.85 and m2_ab_rate <= 0.40)
    g6 = bool(far_s) and (far_fp50 / len(far_s) <= 0.25) and (far_fp80 / len(far_s) <= 0.10)

    fail_auc = m2_auc_mean < 0.65
    fail_uncl_lm = (uncl_m3_ll >= uncl_m1_ll) and (lm_all[2] > 0) and (lm_all[0] / lm_all[2] <= 0.55 or lm_all[0] <= lm_all[1])
    fail_eq = eq_mean_auc < 0.55

    if g1 and g2 and g3 and g4 and g5 and g6:
        verdict = "SUPPORTED"
    elif fail_auc or fail_uncl_lm or fail_eq:
        verdict = "FAILED"
    else:
        verdict = "INCONCLUSIVE"

    print("\n--- FROZEN VERDICT GATES ---")
    print(f"  G1 (M2 AUC>=0.75, min>=0.65, BA>=0.65): {g1} (mean={m2_auc_mean:.4f}, min={min(m2_d['aucs']):.4f}, BA={m2_ba_mean:.4f})")
    print(f"  G2 (M3>M1_rel all + unclipped + perm p<=0.05): {g2} (dates={g2_dates_hit}/3, dLL={np.mean(ll_drops):+.4f}, uncl_dLL={uncl_m1_ll-uncl_m3_ll:+.4f}, uncl_dAUC={uncl_m3_auc-uncl_m1_auc:+.4f}, p={perm_p:.4f})")
    print(f"  G3 (+-3 dB level-matched >60% & >M1_rel): {g3} ({lm_all[0]}/{lm_all[2]} vs {lm_all[1]}/{lm_all[2]}, dates={lm_all[3]})")
    print(f"  G4 (SNR-eq M2 AUC>=0.65): {g4} ({eq_mean_auc:.4f})")
    print(f"  G5 (Calibration ECE<=0.12 or abAcc>=0.85@<=0.40): {g5} (ECE={m2_ece_mean:.4f}, abAcc={m2_ab_acc:.4f}, abRate={m2_ab_rate:.3f})")
    print(f"  G6 (Same-tag far-IPI FP<=0.25@0.5 & <=0.10@0.8): {g6} ({far_fp50}/{len(far_s)}, {far_fp80}/{len(far_s)})")
    print(f"  VERDICT: {verdict}")
    return {"verdict": verdict, "g": [g1, g2, g3, g4, g5, g6], "m2_auc_mean": m2_auc_mean, "uncl_dLL": uncl_m1_ll - uncl_m3_ll, "eq_auc": eq_mean_auc, "perm_p": perm_p}


# ---------------------------------------------------------------- synthetic selftest

def run_selftest() -> None:
    fs = 60000
    rng = np.random.default_rng(7)
    t_dur = 2.0
    n = int(t_dur * fs)
    marks = [0.2, 0.45, 0.72, 1.01, 1.33]

    def pulse(t_arr: np.ndarray, t0: float, f0: float = 8000.0, tau: float = 0.00025) -> np.ndarray:
        dt = t_arr - t0
        return np.exp(-0.5 * (dt / tau) ** 2) * np.sin(2.0 * math.pi * f0 * dt)

    t = np.arange(n) / fs
    w_sig = rng.normal(0.0, 0.002, n)
    for tm in marks:
        for k, amp in enumerate((1.0, 0.55, 0.25)):
            w_sig += amp * pulse(t, tm + k * 0.00310 + rng.normal(0.0, 0.00001))
    o_sig = rng.normal(0.0, 0.002, n)
    for idx, tm in enumerate(marks):
        for k, amp in enumerate((0.8, 0.5, 0.3)):
            o_sig += amp * pulse(t, tm + k * (0.00310 + 0.00045 * (idx - 2)), f0=7000.0 + 1200.0 * idx)
        # Early surface/multipath echo in [8, 25 ms]
        o_sig += 0.45 * pulse(t, tm + 0.011 + 0.002 * idx, f0=7500.0)

    fw = extract_coda_features(w_sig, bandpass(w_sig, fs), fs, marks, np.array(marks))
    fs_scaled = extract_coda_features(w_sig * 0.01, bandpass(w_sig * 0.01, fs), fs, marks, np.array(marks))
    fo = extract_coda_features(o_sig, bandpass(o_sig, fs), fs, marks, np.array(marks))
    fr = extract_coda_features(w_sig, bandpass(w_sig, fs), fs, marks, np.array(marks), reverse_click=True)
    assert fw["eligible"] == 1 and fo["eligible"] == 1
    assert not math.isnan(fr["d2m_db"]) and not math.isnan(fr["p0_share"])
    assert fw["env_coh"] > fo["env_coh"] + 0.15, f"env_coh failed: {fw['env_coh']} vs {fo['env_coh']}"
    assert fw["wav_coh"] > fo["wav_coh"] + 0.20, f"wav_coh failed: {fw['wav_coh']} vs {fo['wav_coh']}"
    assert fw["ipi_mad_ms"] < fo["ipi_mad_ms"], f"ipi_mad failed: {fw['ipi_mad_ms']} vs {fo['ipi_mad_ms']}"
    assert fw["d2m_db"] > fo["d2m_db"] + 5.0, f"d2m_db failed: {fw['d2m_db']} vs {fo['d2m_db']}"
    assert fw["d2m_db"] > fr["d2m_db"] + 5.0, f"reverse d2m failed: {fw['d2m_db']} vs {fr['d2m_db']}"
    for c in PHYS_COLS:
        assert abs(fw[c] - fs_scaled[c]) < 1e-8, f"Scale invariance failed on {c}: {fw[c]} vs {fs_scaled[c]}"
    # Verify logistic + AUC sanity
    y = np.array([1, 1, 0, 0])
    assert abs(roc_auc(y, np.array([0.9, 0.8, 0.2, 0.1])) - 1.0) < 1e-12
    assert abs(roc_auc(y, np.array([0.5, 0.5, 0.5, 0.5])) - 0.5) < 1e-12
    # Verify SNR equalizer
    bp_w = bandpass(w_sig, fs)
    qpool = extract_quiet_noise(bp_w, fs, np.array(marks), _ms(45.0, fs))
    bp_eq, fb = make_snr_equalized_copy(w_sig, bp_w, fs, fw["peaks"], fw["snr_db"], 12.0, qpool, rng)
    feq = extract_coda_features(w_sig, bp_eq, fs, marks, np.array(marks))
    assert not fb and abs(feq["snr_db"] - 12.0) < 3.0, f"SNR eq mismatch: {feq['snr_db']}"
    print("SELFTEST PASS: coherence, IPI stability, multipath, reverse-flip, 40 dB scale invariance, SNR eq, AUC.")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--work-dir", type=Path, help="External cache directory (outside repo)")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    ap.add_argument("--out-tsv", type=Path, default=Path("experiments/wearer-physics-rows.tsv"))
    ap.add_argument("--out-sha", type=Path, default=Path("experiments/wearer-physics-archives.sha256"))
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        run_selftest()
        return
    if args.report_only:
        print_report_from_rows(args.out_tsv)
        return
    if not args.work_dir:
        raise SystemExit("--work-dir is required")
    args.work_dir.mkdir(parents=True, exist_ok=True)
    rows_out = extract_all(args.work_dir, args.ffmpeg, args.out_tsv, args.out_sha)
    score_and_write(rows_out, args.out_tsv)


if __name__ == "__main__":
    main()
