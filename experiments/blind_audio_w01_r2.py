"""Round-2 expansion extractor for blind raw-audio W01 test.

Imports unchanged causal detectors from blind_audio_w01.py. Streams one file
at a time into --work-dir/tmp, logs 64-hex SHA-256 checksums, writes derived
burst rows to experiments/blind-audio-w01-r2-rows.tsv, and immediately deletes
every temporary audio file.

Usage:
    python3 -I experiments/blind_audio_w01_r2.py \
        --work-dir /path/outside/repo --run-all
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import blind_audio_w01 as r1  # noqa: E402

# 6 pre-calibrated S08 encounters x 6 NEW consecutive untouched minutes (36 min total).
# Wiring: array_codas.py WIRING for det53/121/291; Round-1 cal OK for det79/98/196.
S08_R2 = [
    ("2017-07-16", "1706", "53", ((3, 4), 1, -38.27), [
        "1706_20170716_034521_568.flac",
        "1706_20170716_034621_568.flac",
        "1706_20170716_034721_568.flac",
        "1706_20170716_034821_568.flac",
        "1706_20170716_034921_568.flac",
        "1706_20170716_035021_568.flac",
    ]),
    ("2017-07-23", "1706", "79", ((3, 4), 0, -39.72), [
        "1706_20170723_043356_240.flac",
        "1706_20170723_043456_240.flac",
        "1706_20170723_043556_240.flac",
        "1706_20170723_043656_240.flac",
        "1706_20170723_043756_240.flac",
        "1706_20170723_043856_240.flac",
    ]),
    ("2017-07-31", "1706", "121", ((3, 4), 2, -37.60), [
        "1706_20170731_232310_693.flac",
        "1706_20170731_232410_693.flac",
        "1706_20170731_232510_694.flac",
        "1706_20170731_232610_693.flac",
        "1706_20170731_232710_693.flac",
        "1706_20170731_232810_693.flac",
    ]),
    ("2017-09-04", "1705", "98", ((3, 4), 0, 24.27), [
        "1705_20170904_200942_225.flac",
        "1705_20170904_201042_225.flac",
        "1705_20170904_201142_225.flac",
        "1705_20170904_201242_225.flac",
        "1705_20170904_201342_225.flac",
        "1705_20170904_201442_225.flac",
    ]),
    ("2017-09-18", "1706", "291", ((0, 1), 4, 45.44), [
        "1706_20170918_203520_615.flac",
        "1706_20170918_203620_615.flac",
        "1706_20170918_203720_615.flac",
        "1706_20170918_203820_615.flac",
        "1706_20170918_203920_615.flac",
        "1706_20170918_204020_615.flac",
    ]),
    ("2017-10-02", "1705", "196", ((0, 1), 3, 30.40), [
        "1705_20171002_032335_135.flac",
        "1705_20171002_032435_134.flac",
        "1705_20171002_032535_134.flac",
        "1705_20171002_032635_134.flac",
        "1705_20171002_032735_134.flac",
        "1705_20171002_032835_134.flac",
    ]),
]

# All 14 remaining untouched non-pilot CETI23 WAVs in S62R (+-5 cluster scheme).
S62R_R2 = [
    ("CETI23-038", "C037", "1jpKBMcID1U9NsWdeWlimjYL_-G8pJkoK"),
    ("CETI23-093b", "C093", "1U6kyAuF7sdOJ-2_byr2Wb7yToq9uymFl"),
    ("CETI23-163b", "C163", "1leYlM2cuS_K1VHIpgkYfrw4yYEOeMmb_"),
    ("CETI23-163c", "C163", "11IYSZ_Jk6tyzRrQAbl_M36hKQPhtHjUO"),
    ("CETI23-164", "C163", "1-_GkyrDC5OdJCtsseI3Ox6jpS0w7Dkgg"),
    ("CETI23-192", "C190", "1YK7IWR6HhklgTkBVcdc3k-QnbTOHwVnH"),
    ("CETI23-203b", "C203", "1fSDkcBlBVVxYaZFjcQ6BexPWKqd8_4Xt"),
    ("CETI23-203c", "C203", "1UodiIaHDp7Z51oe7Q_n0zXFSPwQykaAp"),
    ("CETI23-205", "C203", "16JoINSlRHLROjv0GcAQOooWOJ9qmW_lE"),
    ("CETI23-213", "C213", "1jHEsGAD7GceKgu4YY7Snu0KQLtG79Dsq"),
    ("CETI23-213b", "C213", "1pqEfifbW65PTNQvYNcTvO_3iJGInQlnw"),
    ("CETI23-222", "C221", "1jpqnrr42OUufO9VSRr1EZqRW9cQfjwia"),
    ("CETI23-223", "C221", "1_KFW5-DqgrPKNLXlaHE4D9M64oOnN8mc"),
    ("CETI23-224", "C221", "1S76Q69cc460sp9m1gZIbdIQhr-eo3ciQ"),
]

# 27 non-duplicate launch raw mono 60 kHz FLACs from S04 May 2018 Dominica (no .xls read).
S04_R2 = [
    ("sw140a_Coda_2", "2018-05-20", "14Puj-V9z7OmwBRiK4IW4XPVg0OLko64w"),
    ("sw140a_Coda_3", "2018-05-20", "1dEnWXqyoyCSaN_KGGUvZaNrqysqtNRIg"),
    ("sw140a_Coda_15", "2018-05-20", "1QkmCfDL35eTLE6vNf59HyI46lxTiWTbp"),
    ("sw140a_Coda_16", "2018-05-20", "1bQgLKQp41Pcg_-0nA_tHaHtfEa4t5ezI"),
    ("sw140b_Coda_7", "2018-05-20", "1GCQ9aBESHKCvpxmcIcvKGd-K4XdXu8-i"),
    ("sw140b_Coda_8", "2018-05-20", "1AMtKPwM4OPcL-eAwRfV-clvTyUpqB4-X"),
    ("sw140b_Coda_11", "2018-05-20", "1l4s_8KP_ntskbxwYu029oA2hmVgfl2Vf"),
    ("sw140b_Coda_12", "2018-05-20", "13ZOzEMot4umS4FCJ3lyEfLOb_oaFeDZ9"),
    ("sw140b_Coda_13", "2018-05-20", "12bEn3KAViz5NM7mQx03rJUpL6b5i_kyd"),
    ("sw140b_Coda_14", "2018-05-20", "1LvEMu4SyCD4C0ybsf_mRzb1o-XimCuA3"),
    ("sw140b_Coda_25", "2018-05-20", "1oJ2PVN5ukJW2kSTtZ0XFgYHnkYQq3ST-"),
    ("sw140b_Coda_27", "2018-05-20", "100uy-rz8kU4stwzJn_4RIP_8gvtn1qgp"),
    ("sw140b_Coda_28", "2018-05-20", "11qFxliXpfz0JdUTwj75DTVKo89YPyNwp"),
    ("sw140b_Coda_30", "2018-05-20", "12Zk17cg9xlN9rr_rMRVxcMaas5eXSBrS"),
    ("sw140b_Coda_31", "2018-05-20", "1kD0ffbsPLKaDHtvE1TU6UdxAi5DElhEA"),
    ("sw140b_Coda_33", "2018-05-20", "1Kvamg9t6L52wQ-SBH5mGWvowgm-Ty5F0"),
    ("sw140b_Coda_36", "2018-05-20", "1hzi4FBr5XA7ZKvKfJZlFNc50v_-7reZE"),
    ("sw140b_Coda_38", "2018-05-20", "18KAPdvtoidMFhF3xerr1htJ7dTgcGXMk"),
    ("sw143a_Coda_1", "2018-05-23", "1_6QvbFRn6KViA1pBCBd05yxNx9YZ-Ukm"),
    ("sw143a_Coda_2", "2018-05-23", "1_SG1s-1u_GVVJLRuPAGsEYn8JLEHvXly"),
    ("sw143a_Coda_3", "2018-05-23", "1L4FqEw72jdXfxwP4ouv6l1qtefcxSYue"),
    ("sw143a_Coda_4", "2018-05-23", "1iPH9fSXZuRrGhde_1yYRGiNKrgjeoiwL"),
    ("sw143a_Coda_5", "2018-05-23", "139k_UELTQY8BQvPHdlEhaOJ0L7WxkR5F"),
    ("sw143a_Coda_6", "2018-05-23", "12RHDazSIVqDSVO1wr7Ap1C9q1276A-8P"),
    ("sw143a_Coda_7", "2018-05-23", "1wV6KMhOUcaQZd3kTM7V9iN6WfhhKv_8B"),
    ("sw143a_Coda_8", "2018-05-23", "1Ss2lZ9jaqMzCEUfqUnB88z1dYfiOt3PG"),
    ("sw143a_Coda_9", "2018-05-23", "1H2cph08pyXPJ3FlT5f3YXuJip-htDeii"),
]

S04_FS = 60000


def run_s04_r2(work_dir: Path, out_rows: Path, out_sha: Path):
    tmp = work_dir / "tmp"
    for stem, day, did in S04_R2:
        r1.check_disk(work_dir)
        url = f"https://drive.usercontent.google.com/download?id={did}&export=download&confirm=t"
        dst = tmp / f"{stem}.flac"
        try:
            r1.download_curl(url, dst, timeout_s=120)
            sha = r1.sha256_file(dst)
            r1.append_sha(out_sha, sha, f"S04/{stem}.flac", "S04_R2", day, url)
            x = r1.decode_audio(dst, S04_FS, n_ch=1, channel=0)
        finally:
            if dst.exists():
                dst.unlink()
        dur_s = len(x) / S04_FS
        file_rows = []
        c6 = r1.detect_1ch_causal(x, S04_FS, thr=6.0, ref_ms=14.0)
        file_rows.extend(r1.extract_rows("S04_R2", "1ch", "primary", stem, stem, day, c6, dur_s, 0.5, t_end=1.00))
        for lbl, te in (("tend060", 0.60), ("tend150", 1.50), ("tend200", 2.00)):
            file_rows.extend(r1.extract_rows("S04_R2", "1ch", lbl, stem, stem, day, c6, dur_s, 0.5, t_end=te))
        for lbl, thr, ref_ms in (("thr8", 8.0, 14.0), ("thr10", 10.0, 14.0), ("ref25", 6.0, 25.0)):
            cc = r1.detect_1ch_causal(x, S04_FS, thr=thr, ref_ms=ref_ms)
            file_rows.extend(r1.extract_rows("S04_R2", "1ch", lbl, stem, stem, day, cc, dur_s, 0.5, t_end=1.00))
        r1.append_rows(out_rows, file_rows)
        n_pri = sum(1 for r in file_rows if r["cond"] == "primary")
        print(f"  [S04] {stem}: dur={dur_s:.1f}s clicks6={len(c6)} pri={n_pri}", flush=True)


def run_s62r_r2(work_dir: Path, out_rows: Path, out_sha: Path):
    tmp = work_dir / "tmp"
    for stem, cluster, did in S62R_R2:
        r1.check_disk(work_dir)
        url = f"https://drive.usercontent.google.com/download?id={did}&export=download&confirm=t"
        dst = tmp / f"{stem}.WAV"
        print(f"[S62R_R2] downloading {stem} ({cluster})...", flush=True)
        try:
            r1.download_curl(url, dst, timeout_s=180)
            sha = r1.sha256_file(dst)
            r1.append_sha(out_sha, sha, f"S62R/Remote/{stem}.WAV", "S62R_R2", cluster, url)
            x = r1.decode_audio(dst, r1.S62R_FS, n_ch=2, channel=0)
        finally:
            if dst.exists():
                dst.unlink()
        dur_s = len(x) / r1.S62R_FS
        file_rows = []
        c6 = r1.detect_1ch_causal(x, r1.S62R_FS, thr=6.0, ref_ms=14.0)
        file_rows.extend(r1.extract_rows("S62R_R2", "1ch", "primary", stem, stem, cluster, c6, dur_s, 0.5, t_end=1.00))
        for lbl, te in (("tend060", 0.60), ("tend150", 1.50), ("tend200", 2.00)):
            file_rows.extend(r1.extract_rows("S62R_R2", "1ch", lbl, stem, stem, cluster, c6, dur_s, 0.5, t_end=te))
        for lbl, thr, ref_ms in (("thr8", 8.0, 14.0), ("thr10", 10.0, 14.0), ("ref25", 6.0, 25.0)):
            cc = r1.detect_1ch_causal(x, r1.S62R_FS, thr=thr, ref_ms=ref_ms)
            file_rows.extend(r1.extract_rows("S62R_R2", "1ch", lbl, stem, stem, cluster, cc, dur_s, 0.5, t_end=1.00))
        r1.append_rows(out_rows, file_rows)
        n_pri = sum(1 for r in file_rows if r["cond"] == "primary")
        print(f"  {stem}: dur={dur_s:.1f}s clicks6={len(c6)} pri={n_pri}", flush=True)


def run_s08_r2(work_dir: Path, out_rows: Path, out_sha: Path):
    tmp = work_dir / "tmp"
    sos = butter(4, [r1.BAND[0], min(r1.BAND[1], r1.S08_FS * 0.45)], btype="bandpass", fs=r1.S08_FS, output="sos")
    for date_str, cruise, det, ((a, b), c, ratio), fnames in S08_R2:
        enc_id = f"{cruise}_det{det}_r2"
        print(f"[S08_R2] {date_str} ({enc_id}, 6 min, pair=({a},{b}) far={c} ratio={ratio})...", flush=True)
        x_abc_parts = []
        x4_parts = []
        for fn in fnames:
            r1.check_disk(work_dir)
            rel = f"dclde_2022_{cruise}/audio/{fn}"
            url = f"{r1.S08_BUCKET}{rel}"
            dst = tmp / fn
            try:
                r1.download_curl(url, dst, timeout_s=240)
                sha = r1.sha256_file(dst)
                r1.append_sha(out_sha, sha, f"S08/{rel}", "S08_R2", date_str, url)
                x6 = r1.decode_audio(dst, r1.S08_FS, n_ch=6, channel=None)
            finally:
                if dst.exists():
                    dst.unlink()
            x_abc_parts.append(x6[[a, b, c]].copy())
            x4_parts.append(x6[4].copy())
            del x6
        x_abc = np.concatenate(x_abc_parts, axis=1)
        x4 = np.concatenate(x4_parts)
        del x_abc_parts, x4_parts
        dur_s = len(x4) / r1.S08_FS
        enc_rows = []
        # 6-ch bearing-separated at thr=6.0 (matching array_codas.py LEVEL=6.0)
        y_abc = sosfilt(sos, x_abc, axis=1).astype(np.float32)
        c6 = r1.detect_6ch_causal(x_abc, y_abc, r1.S08_FS, ratio=ratio, thr=6.0, ref_ms=14.0)
        r6 = r1.extract_rows("S08_R2", "6ch", "primary", enc_id, date_str, date_str, c6, dur_s, 0.5, t_end=1.00, use_bearing=True)
        enc_rows.extend(r6)
        for lbl, te in (("tend060", 0.60), ("tend150", 1.50), ("tend200", 2.00)):
            enc_rows.extend(r1.extract_rows("S08_R2", "6ch", lbl, enc_id, date_str, date_str, c6, dur_s, 0.5, t_end=te, use_bearing=True))
        for lbl, thr, ref_ms in (("thr8", 8.0, 14.0), ("ref25", 6.0, 25.0)):
            cc = r1.detect_6ch_causal(x_abc, y_abc, r1.S08_FS, ratio=ratio, thr=thr, ref_ms=ref_ms)
            enc_rows.extend(r1.extract_rows("S08_R2", "6ch", lbl, enc_id, date_str, date_str, cc, dur_s, 0.5, t_end=1.00, use_bearing=True))
        del x_abc, y_abc
        # 1-ch comparison on exact same 6 minutes
        c1 = r1.detect_1ch_causal(x4, r1.S08_FS, thr=6.0, ref_ms=14.0)
        r1_rows = r1.extract_rows("S08_R2", "1ch", "primary", enc_id, date_str, date_str, c1, dur_s, 0.5, t_end=1.00)
        enc_rows.extend(r1_rows)
        for lbl, thr in (("thr8", 8.0), ("thr10", 10.0)):
            cc = r1.detect_1ch_causal(x4, r1.S08_FS, thr=thr, ref_ms=14.0)
            enc_rows.extend(r1.extract_rows("S08_R2", "1ch", lbl, enc_id, date_str, date_str, cc, dur_s, 0.5, t_end=1.00))
        del x4
        r1.append_rows(out_rows, enc_rows)
        print(f"  {enc_id}: dur={dur_s:.1f}s 6ch_clicks={len(c6)} 6ch_pri={len(r6)} 1ch_clicks={len(c1)} 1ch_pri={len(r1_rows)}", flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--work-dir", type=Path, required=True)
    ap.add_argument("--out-rows", type=Path, default=HERE / "blind-audio-w01-r2-rows.tsv")
    ap.add_argument("--out-sha", type=Path, default=HERE / "blind-audio-w01-r2-archives.sha256")
    ap.add_argument("--run-s04", action="store_true")
    ap.add_argument("--run-s62r", action="store_true")
    ap.add_argument("--run-s08", action="store_true")
    ap.add_argument("--run-all", action="store_true")
    args = ap.parse_args()
    if args.run_all or args.run_s04:
        run_s04_r2(args.work_dir, args.out_rows, args.out_sha)
    if args.run_all or args.run_s62r:
        run_s62r_r2(args.work_dir, args.out_rows, args.out_sha)
    if args.run_all or args.run_s08:
        run_s08_r2(args.work_dir, args.out_rows, args.out_sha)


if __name__ == "__main__":
    main()
