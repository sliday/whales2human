#!/usr/bin/env python3
"""Post-hoc corrected stereo TDOA diagnostic for S07 sw061b (2015-03-02).

Fixes the time-domain zero-padding bug in the frozen primary script's
diagnostic-only stereo_tdoa_us helper (which compressed lags by ~16x; primary
mono features M1/M2/M3 and frozen verdict gates G1-G6 do not use TDOA).

Uses proper frequency-domain 16x zero-padding in the cross-spectrum so each
lag step equals 1 / (16 * 120000 Hz) = 0.5208 us. Checks all S19A lines 2-219
overlapping opposite-Focal pairs with |dTDOA| > 4 us and the quiet near-IPI
codas on the local wearer TDOA track. Streams clips with immediate deletion.
"""
from __future__ import annotations

import argparse
import csv
import math
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt

S07_REV = "a2e5d6dd02fc60343e1288c33314e14e8b7aa5be"
S07_BASE = f"https://huggingface.co/datasets/orrp/DSWP/resolve/{S07_REV}"


def proper_gcc_tdoa_us(ch0_bp: np.ndarray, ch1_bp: np.ndarray, fs: int, peaks: list[int], up: int = 16) -> float | None:
    half = int(round(0.0005 * fs))
    win_n = 2 * half
    hann = np.hanning(win_n)
    n_base = 1 << (2 * win_n).bit_length()
    n_hi = n_base * up
    max_k = int(round(50e-6 * fs * up))
    lags = []
    for pk in peaks:
        if pk - half < 0 or pk + half > len(ch0_bp):
            continue
        x0 = ch0_bp[pk - half : pk + half] * hann
        x1 = ch1_bp[pk - half : pk + half] * hann
        denom = float(np.linalg.norm(x0) * np.linalg.norm(x1))
        if denom <= 0.0:
            continue
        s0 = np.fft.rfft(x0, n=n_base)
        s1 = np.fft.rfft(x1, n=n_base)
        cross = s1 * np.conj(s0)
        # Frequency-domain zero-padding for true x16 lag interpolation
        pad = np.zeros(n_hi // 2 + 1, dtype=np.complex128)
        pad[: len(cross)] = cross
        cc = np.fft.irfft(pad, n=n_hi) * up / denom
        comb = np.concatenate([cc[-max_k:], cc[: max_k + 1]])
        k = int(np.argmax(comb))
        lags.append(1e6 * (k - max_k) / (fs * up))
    if len(lags) < 3:
        return None
    return float(np.median(lags))


def selftest() -> None:
    fs = 120000
    n = 2400
    t = np.arange(n) / fs
    delay_s = 12.5e-6  # exact 1.5 samples -> 12.5 us
    f0 = 10000.0
    x0 = np.exp(-0.5 * ((t - 0.01) / 0.00015) ** 2) * np.sin(2 * math.pi * f0 * (t - 0.01))
    x1 = np.exp(-0.5 * ((t - 0.01 - delay_s) / 0.00015) ** 2) * np.sin(2 * math.pi * f0 * (t - 0.01 - delay_s))
    est = proper_gcc_tdoa_us(x0, x1, fs, [1200, 1200, 1200])
    assert est is not None and abs(est - 12.5) < 0.6, f"Expected 12.5 us, got {est}"
    print(f"STEREO SELFTEST PASS: true=12.50 us, est={est:.2f} us")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--tsv", type=Path, default=Path("experiments/wearer-physics-rows.tsv"))
    ap.add_argument("--s19a", type=Path, required=False)
    ap.add_argument("--work-dir", type=Path, required=False)
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    selftest()

    rows = list(csv.DictReader(open(args.tsv, newline="", encoding="utf-8"), delimiter="\t"))
    s07 = {r["view_id"]: r for r in rows if r["tag"] == "sw061b" and r["eligible"] == "1"}
    with open(args.s19a, newline="", encoding="utf-8") as f:
        s19a_all = list(csv.DictReader(f))
    sw = [(i + 2, r) for i, r in enumerate(s19a_all[:218])]
    seen_rec: list[str] = []
    for _, r in sw:
        if r["REC"] not in seen_rec:
            seen_rec.append(r["REC"])
    rank = {rc: k for k, rc in enumerate(seen_rec)}
    seq = sorted(sw, key=lambda pr: (rank[pr[1]["REC"]], int(float(pr[1]["Whale"])), pr[0]))
    clips = [c for c in range(1204, 1423) if c != 1390]

    meta: dict[str, dict] = {}
    for clip_num, (ln, r) in zip(clips, seq):
        vid = f"S19A:{ln}:clip{clip_num}"
        if vid not in s07:
            continue
        meta[vid] = {
            "clip": clip_num,
            "rec": r["REC"],
            "tsto": float(r["TsTo"]),
            "dur": float(r["Duration"]),
            "n": int(r["nClicks"]),
            "gaps": [float(r[f"ICI{k}"]) for k in range(1, min(int(r["nClicks"]), 41))],
            "focal": int(s07[vid]["is_wearer"]),
            "near_ipi": int(s07[vid]["near_ipi_wearer"]),
            "m2": float(s07[vid]["m2_oof_p"]),
            "m1": float(s07[vid]["m1_rel_oof_p"]),
            "rel": float(s07[vid]["rel_level_db"]),
        }

    # Find all overlapping opposite-Focal pairs + all near-IPI non-wearer rows + their +-60s wearer peers
    ov_pairs = []
    need_vids = set()
    vids = sorted(meta)
    for i in range(len(vids)):
        a = meta[vids[i]]
        for j in range(i + 1, len(vids)):
            b = meta[vids[j]]
            if a["rec"] != b["rec"] or a["focal"] == b["focal"]:
                continue
            ov = min(a["tsto"] + a["dur"], b["tsto"] + b["dur"]) - max(a["tsto"], b["tsto"])
            if ov > 0.0:
                wa, nb = (vids[i], vids[j]) if a["focal"] == 1 else (vids[j], vids[i])
                ov_pairs.append((wa, nb))
                need_vids.add(wa); need_vids.add(nb)
    for vid, m in meta.items():
        if m["focal"] == 0 and m["near_ipi"] == 1:
            need_vids.add(vid)
            for pvid, pm in meta.items():
                if pm["rec"] == m["rec"] and pm["focal"] == 1 and abs(pm["tsto"] - m["tsto"]) <= 60.0:
                    need_vids.add(pvid)

    print(f"Downloading & measuring true TDOA on {len(need_vids)} sw061b clips ({len(ov_pairs)} overlap pairs)...", flush=True)
    sos = butter(4, (2000.0, 20000.0), btype="bandpass", fs=120000, output="sos")
    tmp_dir = args.work_dir / "_stereo_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    def fetch_and_measure(vid: str) -> tuple[str, float | None]:
        m = meta[vid]
        c = m["clip"]
        p = tmp_dir / f"{c}.wav"
        req = urllib.request.Request(f"{S07_BASE}/{c}.wav", headers={"User-Agent": "w2h-stereo/1.0"})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read())
        with wave.open(str(p), "rb") as wf:
            fs = wf.getframerate()
            nch = wf.getnchannels()
            swb = wf.getsampwidth()
            raw = wf.readframes(wf.getnframes())
        p.unlink()
        if swb == 2:
            x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
        elif swb == 3:
            b = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3)
            v = b[:, 0].astype(np.int32) | (b[:, 1].astype(np.int32) << 8) | (b[:, 2].astype(np.int32) << 16)
            v = np.where(v >= (1 << 23), v - (1 << 24), v)
            x = v.astype(np.float64) / float(1 << 23)
        else:
            return vid, None
        x = x.reshape(-1, nch)
        bp0 = sosfiltfilt(sos, x[:, 0])
        bp1 = sosfiltfilt(sos, x[:, 1])
        marks = list(0.5 + np.cumsum([0.0] + m["gaps"]))
        srch = int(round(0.002 * fs))
        pks = []
        for tm in marks:
            c0 = int(round(tm * fs))
            if c0 - srch >= 0 and c0 + srch < len(bp0):
                pks.append(c0 - srch + int(np.argmax(np.abs(hilbert(bp0[c0 - srch : c0 + srch + 1])))))
        return vid, proper_gcc_tdoa_us(bp0, bp1, fs, pks)

    tdoas: dict[str, float | None] = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        for vid, val in ex.map(fetch_and_measure, sorted(need_vids)):
            tdoas[vid] = val
    try:
        tmp_dir.rmdir()
    except OSError:
        pass

    vals = [v for v in tdoas.values() if v is not None]
    print(f"True TDOA measured on {len(vals)}/{len(need_vids)} clips: min={min(vals):.2f}, med={np.median(vals):.2f}, max={max(vals):.2f} us")

    # Overlapping >4 us pairs (two verified distinct sources!)
    two_src = [(wa, nb) for wa, nb in ov_pairs if tdoas.get(wa) is not None and tdoas.get(nb) is not None and abs(tdoas[wa] - tdoas[nb]) > 4.0]
    m2_w = sum(1 for wa, nb in two_src if meta[wa]["m2"] > meta[nb]["m2"])
    m1_w = sum(1 for wa, nb in two_src if meta[wa]["m1"] > meta[nb]["m1"])
    lm_two = [(wa, nb) for wa, nb in two_src if abs(meta[wa]["rel"] - meta[nb]["rel"]) <= 6.0]
    lm_m2 = sum(1 for wa, nb in lm_two if meta[wa]["m2"] > meta[nb]["m2"])
    print(f"Overlapping pairs: total={len(ov_pairs)}, |dTDOA|>4 us={len(two_src)} -> M2 wearer>other={m2_w}/{len(two_src)}, M1_rel={m1_w}/{len(two_src)}")
    if lm_two:
        print(f"  Close-level (<=6 dB) subset: M2={lm_m2}/{len(lm_two)}")

    # Quiet near-IPI non-wearer codas on vs off local wearer TDOA track (<= 3 us)
    on_tr, off_tr = [], []
    for vid, m in meta.items():
        if m["focal"] == 0 and m["near_ipi"] == 1 and tdoas.get(vid) is not None:
            peers = [tdoas[pvid] for pvid, pm in meta.items() if pm["rec"] == m["rec"] and pm["focal"] == 1 and abs(pm["tsto"] - m["tsto"]) <= 60.0 and tdoas.get(pvid) is not None]
            if not peers:
                continue
            if abs(tdoas[vid] - float(np.median(peers))) <= 3.0:
                on_tr.append(m)
            else:
                off_tr.append(m)
    print(f"Near-IPI non-wearer vs local wearer TDOA track (<=3 us):")
    if on_tr:
        print(f"  ON-track (n={len(on_tr)}): M2>=0.5={sum(1 for x in on_tr if x['m2']>=0.5)}/{len(on_tr)}, med_M2={np.median([x['m2'] for x in on_tr]):.3f}, med_rel={np.median([x['rel'] for x in on_tr]):+.1f} dB")
    if off_tr:
        print(f"  OFF-track (n={len(off_tr)}): M2>=0.5={sum(1 for x in off_tr if x['m2']>=0.5)}/{len(off_tr)}, med_M2={np.median([x['m2'] for x in off_tr]):.3f}, med_rel={np.median([x['rel'] for x in off_tr]):+.1f} dB")


if __name__ == "__main__":
    main()
