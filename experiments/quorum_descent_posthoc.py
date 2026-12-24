"""Post-hoc verification checks for T-1416 (pulse-interval clusters before descent).

Performs three post-hoc checks requested in PR #1416 review without modifying the
frozen plan (experiments/quorum-descent-plan.md) or frozen primary scorer
(experiments/quorum_descent.py):

  1. One-caller control (S19A only, < 1 s): applies the exact same 0.10 ms IPI
     clustering, 300 s causal window, 60 s greedy spacing, and >= 2 codas rule
     to the tag wearer's own codas (Focal == 1.0, true caller count = 1).
  2. Candidate reconciliation (S19A only, < 1 s): compares IEEE-754 binary float
     arithmetic (plan section 3 inventory: 200 candidates) against exact rational
     Fraction arithmetic (frozen scorer: 197 candidates) on |IPI - ref| > 0.10 ms.
  3. All-depth cohort split: reports the shallow / not-descending / >= 20 m split
     from experiments/quorum-descent-rows.tsv and, when --s06-dir or --stream-s06
     is provided, counts how many of the 97 anchors at >= 20 m are already inside
     a dive reaching >= 300 m.

Usage:
  python3 -I experiments/quorum_descent_posthoc.py --self-test
  python3 -I experiments/quorum_descent_posthoc.py --s19a "$D/S19A.csv"
  python3 -I experiments/quorum_descent_posthoc.py --s19a "$D/S19A.csv" --s06-dir "$D/S06"
  python3 -I experiments/quorum_descent_posthoc.py --s19a "$D/S19A.csv" --stream-s06 --tmp-dir "$D/tmp-posthoc"
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import math
import struct
import subprocess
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
IPI_TOL = Fraction(1, 10)
WINDOW_S = 300.0
SPACING_S = 60.0
SHALLOW_M = 20.0
DEEP_M = 300.0


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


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


def cluster_count_float(ipis: list[float], tol: float = 0.10) -> int:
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


def has_distinct_overlap_exact(codas: list[dict], tol: Fraction = IPI_TOL) -> int:
    for i in range(len(codas)):
        ci = codas[i]
        for j in range(i + 1, len(codas)):
            cj = codas[j]
            if cj["t0"] < ci["t_end"] and ci["t0"] < cj["t_end"] and abs(ci["ipi"] - cj["ipi"]) > tol:
                return 1
    return 0


def has_distinct_overlap_float(codas: list[dict], tol: float = 0.10) -> int:
    for i in range(len(codas)):
        ci = codas[i]
        for j in range(i + 1, len(codas)):
            cj = codas[j]
            if cj["t0"] < ci["t_end"] and ci["t0"] < cj["t_end"] and abs(ci["ipi_flt"] - cj["ipi_flt"]) > tol:
                return 1
    return 0


def parse_coda_end(row: dict[str, str], t0: float) -> float | None:
    nc_s = row["nClicks"].strip()
    if not nc_s:
        return None
    need = int(float(nc_s)) - 1
    if need <= 0:
        return None
    dur_s = row["Duration"].strip()
    dur_f = float(dur_s) if dur_s else None

    if need <= 40:
        gaps = []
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
            gaps.append(v)
        if ok:
            return t0 + sum(gaps)

    if dur_f is not None and math.isfinite(dur_f) and dur_f > 0.0:
        pos = []
        for i in range(1, 41):
            s = row[f"ICI{i}"].strip()
            if not s:
                continue
            v = float(s)
            if math.isfinite(v) and v > 0.0:
                pos.append(v)
        if len(pos) >= need and abs(sum(pos[:need]) - dur_f) <= 1e-6:
            return t0 + sum(pos[:need])
    return None


def load_s19a_dual(path: Path) -> tuple[dict[str, list[dict]], dict[str, str], dict[str, Fraction], dict[str, float]]:
    digest = sha256_file(path)
    if digest != S19A_SHA:
        raise SystemExit(f"S19A SHA-256 mismatch: {digest} != {S19A_SHA}")
    by_tag: dict[str, list[dict]] = defaultdict(list)
    dates: dict[str, str] = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for line_no, r in enumerate(csv.DictReader(f), start=2):
            d, m, y = r["Date"].strip().split("-")
            dt = f"{y}-{MONTHS.get(m, m)}-{d}"
            tag = r["Tag"].strip()
            dates[tag] = dt
            t0 = float(r["TsTo"])
            t_end = parse_coda_end(r, t0)
            frac_vals: list[Fraction] = []
            flt_vals: list[float] = []
            for i in range(1, 41):
                s = r[f"IPI{i}"].strip()
                if not s:
                    continue
                fv = float(s)
                if not math.isfinite(fv) or fv <= 0.0 or fv >= 65535.0:
                    continue
                frac_vals.append(Fraction(s))
                flt_vals.append(fv)
            by_tag[tag].append(
                dict(
                    line=line_no,
                    tag=tag,
                    date=dt,
                    t0=t0,
                    t_end=t_end,
                    focal=r["Focal"].strip(),
                    ipi=exact_median(frac_vals) if frac_vals else None,
                    ipi_flt=float(np.median(flt_vals)) if flt_vals else None,
                )
            )
    ref_frac: dict[str, Fraction] = {}
    ref_flt: dict[str, float] = {}
    for tag, rows in by_tag.items():
        rows.sort(key=lambda x: (x["t0"], x["line"]))
        f_frac = [x["ipi"] for x in rows if x["focal"] == "1.0" and x["ipi"] is not None]
        f_flt = [x["ipi_flt"] for x in rows if x["focal"] == "1.0" and x["ipi_flt"] is not None]
        if f_frac:
            ref_frac[tag] = exact_median(f_frac)
            ref_flt[tag] = float(np.median(f_flt))
    return by_tag, dates, ref_frac, ref_flt


def run_one_caller_control(by_tag: dict[str, list[dict]], ref_frac: dict[str, Fraction]) -> dict:
    """Post-hoc check: apply exact same 0.10 ms clustering, 300 s window, and 60 s spacing to wearer's own codas."""
    windows = []
    for tag in sorted(by_tag):
        if tag not in ref_frac:
            continue
        own = [x for x in by_tag[tag] if x["focal"] == "1.0" and x["t_end"] is not None and x["ipi"] is not None]
        own.sort(key=lambda x: (x["t_end"], x["t0"], x["line"]))
        last_t = -1e18
        for idx, x in enumerate(own):
            te = float(x["t_end"])
            if te - last_t < SPACING_S:
                continue
            win = [y for y in own[: idx + 1] if y["t_end"] >= te - WINDOW_S and y["t0"] <= te]
            if len(win) < 2:
                continue
            last_t = te
            ipis = [y["ipi"] for y in win]
            windows.append(
                dict(
                    tag=tag,
                    date=x["date"],
                    n=len(win),
                    v_ipi=cluster_count_exact(ipis, IPI_TOL),
                    v_tol15=cluster_count_exact(ipis, Fraction(15, 100)),
                    v_tol20=cluster_count_exact(ipis, Fraction(20, 100)),
                    v_gt272=cluster_count_exact([u for u in ipis if u > Fraction(272, 100)], IPI_TOL),
                    o_overlap=has_distinct_overlap_exact(win, IPI_TOL),
                )
            )

    print("=== POST-HOC CHECK 1: One-caller control (wearer's own Focal == 1.0 codas) ===")
    print(f"Total wearer windows: {len(windows)} across {len({w['tag'] for w in windows})} tags, {len({w['date'] for w in windows})} dates")
    v_dist = dict(sorted(Counter(min(w["v_ipi"], 4) for w in windows).items()))
    print(f"V_ipi distribution (1, 2, 3, 4+): {v_dist}")
    bins = [
        ("All (>= 2 codas)", lambda w: True),
        ("N = 2", lambda w: w["n"] == 2),
        ("N = 3-5", lambda w: 3 <= w["n"] <= 5),
        ("N = 6-10", lambda w: 6 <= w["n"] <= 10),
        ("N >= 11", lambda w: w["n"] >= 11),
    ]
    for label, pred in bins:
        sub = [w for w in windows if pred(w)]
        n_sub = len(sub)
        g2 = sum(w["v_ipi"] >= 2 for w in sub)
        g2_15 = sum(w["v_tol15"] >= 2 for w in sub)
        g2_20 = sum(w["v_tol20"] >= 2 for w in sub)
        g2_272 = sum(w["v_gt272"] >= 2 for w in sub)
        ov = sum(w["o_overlap"] == 1 for w in sub)
        pct = 100.0 * g2 / n_sub if n_sub else 0.0
        print(
            f"  {label:16s}: V_ipi>=2: {g2:2d}/{n_sub:3d} ({pct:4.1f}%) | "
            f"V_tol15>=2: {g2_15:2d}/{n_sub:3d} | V_tol20>=2: {g2_20:2d}/{n_sub:3d} | "
            f"V_gt272>=2: {g2_272:2d}/{n_sub:3d} | O_overlap: {ov:2d}/{n_sub:3d}"
        )
    return dict(
        total=len(windows),
        ge2=sum(w["v_ipi"] >= 2 for w in windows),
        ge11=sum(w["n"] >= 11 for w in windows),
        ge11_ge2=sum(w["n"] >= 11 and w["v_ipi"] >= 2 for w in windows),
        o_overlap=sum(w["o_overlap"] == 1 for w in windows),
    )


def run_candidate_reconciliation(
    by_tag: dict[str, list[dict]],
    ref_frac: dict[str, Fraction],
    ref_flt: dict[str, float],
) -> dict:
    """Reconcile plan section 3 (200 candidates in binary float) vs frozen run (197 in exact Fraction)."""
    boundary_rows = []
    cands_exact = []
    cands_float = []
    for tag in sorted(by_tag):
        if tag not in ref_frac:
            continue
        rf = ref_frac[tag]
        rfl = ref_flt[tag]
        for x in by_tag[tag]:
            if x["focal"] != "0.0" or x["t_end"] is None or x["ipi"] is None:
                continue
            in_ex = abs(x["ipi"] - rf) > IPI_TOL
            in_fl = abs(x["ipi_flt"] - rfl) > 0.10
            if in_ex != in_fl:
                boundary_rows.append((tag, x["line"], x["ipi"], rf, abs(x["ipi_flt"] - rfl)))

        clean_ex = [
            x
            for x in by_tag[tag]
            if x["focal"] == "0.0" and x["t_end"] is not None and x["ipi"] is not None and abs(x["ipi"] - rf) > IPI_TOL
        ]
        clean_ex.sort(key=lambda x: (x["t_end"], x["t0"], x["line"]))
        last_t = -1e18
        for idx, x in enumerate(clean_ex):
            te = float(x["t_end"])
            if te - last_t < SPACING_S:
                continue
            win = [y for y in clean_ex[: idx + 1] if y["t_end"] >= te - WINDOW_S and y["t0"] <= te]
            if len(win) < 2:
                continue
            last_t = te
            ipis = [y["ipi"] for y in win]
            cands_exact.append(
                (
                    tag,
                    x["line"],
                    cluster_count_exact(ipis, IPI_TOL),
                    cluster_count_exact([u for u in ipis if u > Fraction(272, 100)], IPI_TOL),
                    has_distinct_overlap_exact(win, IPI_TOL),
                )
            )

        clean_fl = [
            x
            for x in by_tag[tag]
            if x["focal"] == "0.0" and x["t_end"] is not None and x["ipi_flt"] is not None and abs(x["ipi_flt"] - rfl) > 0.10
        ]
        clean_fl.sort(key=lambda x: (x["t_end"], x["t0"], x["line"]))
        last_t = -1e18
        for idx, x in enumerate(clean_fl):
            te = float(x["t_end"])
            if te - last_t < SPACING_S:
                continue
            win = [y for y in clean_fl[: idx + 1] if y["t_end"] >= te - WINDOW_S and y["t0"] <= te]
            if len(win) < 2:
                continue
            last_t = te
            ipis_fl = [y["ipi_flt"] for y in win]
            cands_float.append(
                (
                    tag,
                    x["line"],
                    cluster_count_float(ipis_fl, 0.10),
                    cluster_count_float([u for u in ipis_fl if u > 2.72], 0.10),
                    has_distinct_overlap_float(win, 0.10),
                )
            )

    ex_v = dict(sorted(Counter(min(c[2], 4) for c in cands_exact).items()))
    fl_v = dict(sorted(Counter(min(c[2], 4) for c in cands_float).items()))
    ex_272 = dict(sorted(Counter(min(c[3], 4) for c in cands_exact).items()))
    fl_272 = dict(sorted(Counter(min(c[3], 4) for c in cands_float).items()))
    ex_ov = dict(sorted(Counter(c[4] for c in cands_exact).items()))
    fl_ov = dict(sorted(Counter(c[4] for c in cands_float).items()))

    cnt_ex = Counter(c[0] for c in cands_exact)
    cnt_fl = Counter(c[0] for c in cands_float)
    tag_diffs = {t: (cnt_fl[t], cnt_ex[t]) for t in sorted(set(cnt_ex) | set(cnt_fl)) if cnt_fl[t] != cnt_ex[t]}

    print("\n=== POST-HOC CHECK 2: 200 vs 197 candidate reconciliation ===")
    print(f"Exact-0.10 ms boundary codas passing binary float (> 0.10) but excluded by exact Fraction (> 1/10): {len(boundary_rows)}")
    print(f"  Binary float (plan section 3): n={len(cands_float)}, V_ipi={fl_v}, V_gt272={fl_272}, O_overlap={fl_ov}")
    print(f"  Exact Fraction (frozen run):   n={len(cands_exact)}, V_ipi={ex_v}, V_gt272={ex_272}, O_overlap={ex_ov}")
    print(f"  Tag-level candidate diffs (float -> exact): {tag_diffs}")
    return dict(n_float=len(cands_float), n_exact=len(cands_exact), n_boundary=len(boundary_rows), tag_diffs=tag_diffs)


def _fresh_s06_loc() -> str:
    hdr = subprocess.check_output(
        ["curl", "-sS", "--retry", "4", "-D", "-", "-o", "/dev/null", "-r", "0-0", "-A", "Mozilla/5.0", S06_ZIP_URL],
        text=True,
    )
    locs = [line.split(": ", 1)[1].strip() for line in hdr.splitlines() if line.lower().startswith("location:")]
    if not locs:
        raise RuntimeError("Mendeley S06 redirect Location missing")
    return locs[0]


def _get_s06_zip_index() -> dict[str, tuple[int, int, int, int]]:
    loc = _fresh_s06_loc()
    tail_len = 65536
    req = urllib.request.Request(loc, headers={"Range": f"bytes={S06_ZIP_EXPECTED_SIZE - tail_len}-{S06_ZIP_EXPECTED_SIZE - 1}"})
    tail = urllib.request.urlopen(req, timeout=30).read()
    eocd = tail.rfind(b"PK\x05\x06")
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
        base = cd[pos + 46 : pos + 46 + fn_len].decode("utf-8", "replace").rsplit("/", 1)[-1]
        if base.endswith(".mat"):
            entries[base] = (cm, cs, us, lh_off)
        pos += 46 + fn_len + ex_len + cm_len
    return entries


def _stream_member(entry: tuple[int, int, int, int], out_path: Path) -> None:
    cm, cs, us, lh_off = entry
    loc = _fresh_s06_loc()
    lh = subprocess.check_output(["curl", "-fsS", "--retry", "4", "-r", f"{lh_off}-{lh_off + 29}", loc])
    fn_len, ex_len = struct.unpack_from("<HH", lh, 26)
    s0 = lh_off + 30 + fn_len + ex_len
    s1 = s0 + cs - 1
    part = out_path.with_suffix(".zip.part")
    try:
        subprocess.check_call(["curl", "-fsS", "--retry", "5", "--retry-delay", "2", "-r", f"{s0}-{s1}", "-o", str(part), loc])
        if cm == 0:
            part.replace(out_path)
            return
        dec = zlib.decompressobj(-15)
        written = 0
        with open(part, "rb") as pf, open(out_path, "wb") as mf:
            while blk := pf.read(1 << 20):
                out = dec.decompress(blk)
                mf.write(out)
                written += len(out)
            tail = dec.flush()
            mf.write(tail)
            written += len(tail)
        if written != us:
            raise RuntimeError(f"Decompressed size mismatch: {written} != {us}")
    finally:
        if part.exists():
            part.unlink()


def run_depth_split(tsv_path: Path, s06_dir: Path | None = None, stream_s06: bool = False, tmp_dir: Path | None = None) -> dict:
    """Report the exact shallow / not-descending / >= 20 m (and optionally S06 inside-300 m-dive) split."""
    with open(tsv_path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    sh = [r for r in rows if int(r["shallow"]) == 1]
    sh_nd = [r for r in sh if int(r["not_descending"]) == 1]
    sh_fail_nd = [r for r in sh if int(r["not_descending"]) == 0]
    deep = [r for r in rows if int(r["shallow"]) == 0]

    print("\n=== POST-HOC CHECK 3: All-depth cohort split ===")
    print(f"Total scored anchors: {len(rows)} (y_dive=1: {sum(int(r['y_dive']) for r in rows)})")
    print(f"  Shallow (< 20 m): {len(sh)} (y_dive=1: {sum(int(r['y_dive']) for r in sh)})")
    print(f"    Passing not-descending (v10 < 0.5 m/s & pitch > -20 deg): {len(sh_nd)} (y_dive=1: {sum(int(r['y_dive']) for r in sh_nd)})")
    print(f"    Failing not-descending:                                   {len(sh_fail_nd)} (y_dive=1: {sum(int(r['y_dive']) for r in sh_fail_nd)})")
    print(f"  Deep (>= 20 m):   {len(deep)} (y_dive=1: {sum(int(r['y_dive']) for r in deep)})")

    out = dict(
        total=len(rows),
        shallow=len(sh),
        shallow_not_desc=len(sh_nd),
        shallow_fail_not_desc=len(sh_fail_nd),
        deep=len(deep),
    )

    if s06_dir is None and not stream_s06:
        return out

    zip_entries = _get_s06_zip_index() if stream_s06 else {}
    if stream_s06 and tmp_dir is not None:
        tmp_dir.mkdir(parents=True, exist_ok=True)

    rows_by_tag: dict[str, list[dict]] = defaultdict(list)
    for r in deep:
        rows_by_tag[r["tag"]].append(r)

    in_300 = 0
    in_300_before_peak = 0
    in_300_after_peak = 0
    in_300_y1 = 0
    in_sub300 = 0
    in_incomplete = 0

    for tag, trows in sorted(rows_by_tag.items()):
        dt = trows[0]["date"]
        cands = [f"sw{dt[2:4]}_{tag[2:]}prh10.mat", f"sw{dt[2:4]}_{tag[2:]}prh13.mat"]
        tmp: Path | None = None
        path: Path | None = None
        if s06_dir is not None:
            for c in cands:
                if (s06_dir / c).exists():
                    path = s06_dir / c
                    break
        else:
            for c in cands:
                if c in zip_entries:
                    tmp = (tmp_dir or Path("tmp-posthoc")) / c
                    _stream_member(zip_entries[c], tmp)
                    path = tmp
                    break
        if path is None:
            raise SystemExit(f"Missing S06 .mat for {tag} ({dt})")
        try:
            d = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
            fs = float(np.asarray(d["fs"]).item())
            p = np.asarray(d["p"], dtype=float).reshape(-1).copy()
            if tag in RELEASE_FLAGS:
                p = p[: int(fs * (RELEASE_FLAGS[tag] - 30.0))]
            p[0] = p[1]
            depth = np.roll(median_filter(p, 5, mode="nearest"), 2)
            depth[:4] = np.nan
            below = depth >= SHALLOW_M
            for r in trows:
                k0 = int(math.floor(fs * float(r["t0"]) + 1e-9))
                if not below[k0]:
                    raise SystemExit(f"Expected depth >= 20 m for {tag} line {r['anchor_line']}, got {depth[k0]}")
                i = k0
                while i > 0 and below[i - 1]:
                    i -= 1
                j = k0
                while j + 1 < len(below) and below[j + 1]:
                    j += 1
                seg = depth[i : j + 1]
                peak = float(np.nanmax(seg))
                peak_idx = i + int(np.nanargmax(seg))
                if peak >= DEEP_M:
                    in_300 += 1
                    if k0 <= peak_idx:
                        in_300_before_peak += 1
                    else:
                        in_300_after_peak += 1
                    if int(r["y_dive"]) == 1:
                        in_300_y1 += 1
                elif j == len(below) - 1:
                    in_incomplete += 1
                else:
                    in_sub300 += 1
        finally:
            if tmp is not None and tmp.exists():
                tmp.unlink()

    print(f"    Already inside a dive reaching >= 300 m:       {in_300}/{len(deep)} (before peak: {in_300_before_peak}, after peak: {in_300_after_peak}; next-dive y_dive=1: {in_300_y1})")
    print(f"    Inside a >= 20 m excursion peaking < 300 m:    {in_sub300}/{len(deep)}")
    print(f"    Incomplete end-of-record >= 20 m excursion:    {in_incomplete}/{len(deep)}")
    out.update(
        in_300=in_300,
        in_300_before_peak=in_300_before_peak,
        in_300_after_peak=in_300_after_peak,
        in_sub300=in_sub300,
        in_incomplete=in_incomplete,
    )
    return out


def self_test() -> None:
    # Verify float vs exact Fraction boundary case (exact 0.10 ms difference)
    a_f, b_f = Fraction("29916667/10000000"), Fraction("30916667/10000000")
    assert abs(a_f - b_f) == IPI_TOL
    assert not (abs(a_f - b_f) > IPI_TOL)
    assert abs(float(a_f) - float(b_f)) > 0.10
    assert cluster_count_exact([Fraction("3.00"), Fraction("3.10")], IPI_TOL) == 1
    assert cluster_count_exact([Fraction("3.00"), Fraction("3.11")], IPI_TOL) == 2
    print("self-test OK: exact Fraction vs binary float boundary and clustering verified")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a", type=Path)
    ap.add_argument("--tsv", type=Path, default=Path(__file__).with_name("quorum-descent-rows.tsv"))
    ap.add_argument("--s06-dir", type=Path)
    ap.add_argument("--stream-s06", action="store_true")
    ap.add_argument("--tmp-dir", type=Path, default=Path("tmp-posthoc"))
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        return

    if args.s19a is not None:
        by_tag, _, ref_frac, ref_flt = load_s19a_dual(args.s19a)
        run_one_caller_control(by_tag, ref_frac)
        run_candidate_reconciliation(by_tag, ref_frac, ref_flt)

    if args.tsv.exists():
        run_depth_split(args.tsv, s06_dir=args.s06_dir, stream_s06=args.stream_s06, tmp_dir=args.tmp_dir)


if __name__ == "__main__":
    main()
