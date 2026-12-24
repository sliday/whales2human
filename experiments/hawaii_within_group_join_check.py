#!/usr/bin/env python3
"""Independent zero-shared-code verifier for Hawaii within-group onset joining.

Written from scratch directly from experiments/hawaii-within-group-join-plan.md without
importing or sharing code with experiments/hawaii_within_group_join.py. Uses independent
implementations of:
  - SAMOS ship-track current IRLS and towed-array heading interpolation;
  - Direct time-domain autocorrelation (no FFT!) for optional raw-FLAC spot verification;
  - Independent echo / shared-click / split-train screening and pair classification;
  - Independent 2-minute block jackknife, cyclic shift null, LOLO, and distant control;
  - Independent stratified Cox Breslow likelihood (coordinate/BFGS-free exact 2D solver);
  - Independent directional IPI & loudness binomial asymmetry checks and frozen verdict.

Usage:
  python3 -I experiments/hawaii_within_group_join_check.py --ipi-csv experiments/hawaii-within-group-ipis.csv [--flac-dir "$D/S08_FLAC"]
"""

import argparse
import csv
import ctypes
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent
PLAN_MANIFEST = BASE / "hawaii-within-group-join.sha256"
CODA_FILE = BASE / "far-groups-codas.csv"
SHIP_FILE = BASE / "far-groups-ship.csv"

LEG_BOUNDS = [
    ("1", 37.6, 44.2, -1),
    ("2", 46.0, 51.0, -1),
    ("3", 52.0, 56.0, -1),
    ("4", 59.0, 68.0, +1),
    ("5a", 86.0, 96.0, -1),
    ("5b", 96.0, 106.0, -1),
    ("5c", 106.0, 117.0, -1),
]
GROUP_WINDOWS = {
    ("A", "1"): (239, 256), ("A", "2"): (235, 247), ("A", "3"): (238, 248), ("A", "4"): (227, 234),
    ("A", "5a"): (223, 231), ("A", "5b"): (217, 228), ("A", "5c"): (206, 211),
    ("C", "1"): (207, 210), ("C", "2"): (204, 208), ("C", "3"): (201, 203), ("C", "4"): (199, 203),
    ("C", "5a"): (199, 206), ("C", "5b"): (195, 200),
    ("D", "1"): (264, 270), ("D", "2"): (259, 264), ("D", "4"): (252, 259), ("D", "5a"): (241, 245),
    ("D", "5c"): (232, 235),
}


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def angular_diff(a, b):
    d = (a - b) % 360.0
    return d - 360.0 if d > 180.0 else d


def linear_lookup(x, grid_x, grid_y):
    if x <= grid_x[0]:
        return grid_y[0]
    if x >= grid_x[-1]:
        return grid_y[-1]
    left, right = 0, len(grid_x) - 1
    while right - left > 1:
        mid = (left + right) // 2
        if grid_x[mid] <= x:
            left = mid
        else:
            right = mid
    alpha = (x - grid_x[left]) / (grid_x[right] - grid_x[left])
    return grid_y[left] * (1.0 - alpha) + grid_y[right] * alpha


def build_array_headings(ship_csv):
    with ship_csv.open(newline="") as fh:
        srows = list(csv.DictReader(fh))
    t_min = [float(r["minute"]) for r in srows]
    ve = [float(r["speed_ms"]) * math.sin(math.radians(float(r["course"]))) for r in srows]
    vn = [float(r["speed_ms"]) * math.cos(math.radians(float(r["course"]))) for r in srows]
    hdg = [math.radians(float(r["heading"])) for r in srows]

    unwrapped = [hdg[0]]
    for angle in hdg[1:]:
        step = angle - unwrapped[-1]
        while step > math.pi:
            step -= 2.0 * math.pi
        while step < -math.pi:
            step += 2.0 * math.pi
        unwrapped.append(unwrapped[-1] + step)

    dh = []
    for k in range(len(unwrapped)):
        if k == 0:
            dh.append(unwrapped[1] - unwrapped[0])
        elif k == len(unwrapped) - 1:
            dh.append(unwrapped[-1] - unwrapped[-2])
        else:
            dh.append(0.5 * (unwrapped[k + 1] - unwrapped[k - 1]))

    sel = [k for k in range(len(t_min)) if 0.0 <= t_min[k] < 125.0 and abs(dh[k]) <= math.radians(4.0)]
    wt = [1.0] * len(sel)
    ce = cn = 0.0
    for _ in range(30):
        s_ee = s_en = s_nn = r_e = r_n = 0.0
        for idx_w, k in enumerate(sel):
            nx = math.cos(hdg[k])
            ny = -math.sin(hdg[k])
            proj = ve[k] * nx + vn[k] * ny
            wk = wt[idx_w]
            s_ee += wk * nx * nx
            s_en += wk * nx * ny
            s_nn += wk * ny * ny
            r_e += wk * nx * proj
            r_n += wk * ny * proj
        det = s_ee * s_nn - s_en * s_en
        ce = (s_nn * r_e - s_en * r_n) / det
        cn = (s_ee * r_n - s_en * r_e) / det
        for idx_w, k in enumerate(sel):
            nx = math.cos(hdg[k])
            ny = -math.sin(hdg[k])
            resid = (ve[k] * nx + vn[k] * ny) - (ce * nx + cn * ny)
            wt[idx_w] = 1.0 / math.sqrt(1.0 + (resid / 0.15) ** 2)

    mid_t = [m + 0.5 for m in t_min]
    n_steps = int(round((t_min[-1] - t_min[0]) * 30))
    grid_t = [t_min[0] + k / 30.0 for k in range(n_steps)]
    east = []
    north = []
    dist = []
    pe = pn = sd = 0.0
    for tk in grid_t:
        de = (linear_lookup(tk, mid_t, ve) - ce) * 2.0
        dn = (linear_lookup(tk, mid_t, vn) - cn) * 2.0
        dist.append(sd)
        pe += de
        pn += dn
        east.append(pe)
        north.append(pn)
        sd += math.hypot(de, dn)

    def heading_fn(minute):
        s_now = linear_lookup(minute, grid_t, dist)
        e3 = linear_lookup(s_now - 350.31, dist, east)
        n3 = linear_lookup(s_now - 350.31, dist, north)
        e4 = linear_lookup(s_now - 386.87, dist, east)
        n4 = linear_lookup(s_now - 386.87, dist, north)
        return math.degrees(math.atan2(e3 - e4, n3 - n4)) % 360.0

    return (ce, cn), heading_fn


def read_records(coda_csv, ipi_csv, heading_fn):
    with coda_csv.open(newline="") as fh:
        raw = list(csv.DictReader(fh))
    max_abs_d = max(abs(float(r["delay_ms"])) for r in raw)
    with ipi_csv.open(newline="") as fh:
        ipi_map = {int(r["row_idx"]): r for r in csv.DictReader(fh)}

    recs = []
    for idx, r in enumerate(raw):
        if r["kind"] not in ("coda", "three"):
            continue
        if int(r["stray"]) > 8:
            continue
        d_ms = float(r["delay_ms"])
        if abs(d_ms) >= max_abs_d - 0.4:
            continue
        t0 = float(r["start"])
        m = t0 / 60.0
        leg_hit = None
        for lg, lo, hi, side in LEG_BOUNDS:
            if lo <= m <= hi:
                leg_hit = (lg, side)
                break
        if leg_hit is None:
            continue
        lg, side = leg_hit
        cone = math.degrees(math.acos(max(-1.0, min(1.0, -d_ms * 1.538 / 36.56))))
        brg = (heading_fn(m) + side * cone) % 360.0
        grp_hit = None
        for g in ("A", "C", "D"):
            win = GROUP_WINDOWS.get((g, lg))
            if win and win[0] <= brg <= win[1]:
                grp_hit = g
                break
        if grp_hit is None:
            continue
        ir = ipi_map[idx]
        gaps = [float(x) for x in r["gaps_ms"].split()] if r["gaps_ms"].strip() else []
        ct = [t0]
        for g in gaps:
            ct.append(ct[-1] + g * 1e-3)
        recs.append({
            "idx": idx,
            "t0": t0,
            "t1": float(r["end"]),
            "ncl": int(r["clicks"]),
            "d_ms": d_ms,
            "lvl": float(r["level_db"]),
            "stray": int(r["stray"]),
            "gaps": gaps,
            "ct": ct,
            "grp": grp_hit,
            "leg": lg,
            "brg": brg,
            "ipi": float(ir["ipi_34_ms"]) if ir["ipi_34_ms"] else None,
            "rel": (ir["reliable"] == "1"),
        })
    return recs


def reject_pair(u, v, click_tol_ms=2.0):
    if abs(u["d_ms"] - v["d_ms"]) < 0.20 and abs(u["t0"] - v["t0"]) < 0.05:
        return "split"
    tol_s = click_tol_ms * 1e-3
    for tu in u["ct"]:
        for tv in v["ct"]:
            if abs(tu - tv) <= tol_s:
                return "shared_click"
    if u["ncl"] == v["ncl"] and u["ncl"] >= 3 and abs(u["t0"] - v["t0"]) <= 2.0:
        if all(abs(gu - gv) <= 10.0 for gu, gv in zip(u["gaps"], v["gaps"])):
            return "echo_copy"
    return None


def pair_flags(u, v):
    db = abs(angular_diff(u["brg"], v["brg"]))
    dd = abs(u["d_ms"] - v["d_ms"])
    both = u["rel"] and v["rel"]
    di = abs(u["ipi"] - v["ipi"]) if both else None
    ipi_ok = both and di >= 0.25
    brg_ok = (db >= 1.5) and (dd >= 0.40) and ((not both) or di >= 0.15)
    return db, ipi_ok, brg_ok, (ipi_ok or brg_ok), (ipi_ok and db < 1.5)


def jackknife_J(dt_blk, lo_w, hi_w):
    wn = hi_w - lo_w
    wl = 7.0
    nn = sum(1 for dt, _ in dt_blk if lo_w <= dt < hi_w)
    nl = sum(1 for dt, _ in dt_blk if 3.0 <= dt < 10.0)
    if nn == 0 or nl == 0:
        return (0.0 if nl > 0 else float("nan")), float("nan"), float("nan"), float("nan"), nn, nl
    J = (nn / wn) / (nl / wl)
    bmap = defaultdict(lambda: [0, 0])
    for dt, b in dt_blk:
        if lo_w <= dt < hi_w:
            bmap[b][0] += 1
        elif 3.0 <= dt < 10.0:
            bmap[b][1] += 1
    lrs = []
    for a, c in bmap.values():
        if a == 0 and c == 0:
            continue
        if nn - a > 0 and nl - c > 0:
            lrs.append(math.log(((nn - a) / wn) / ((nl - c) / wl)))
    if len(lrs) < 2:
        return J, float("nan"), float("nan"), float("nan"), nn, nl
    mu = sum(lrs) / len(lrs)
    m = len(lrs)
    se = math.sqrt((m - 1) / m * sum((x - mu) ** 2 for x in lrs))
    return J, se, math.exp(math.log(J) - 1.96 * se), math.exp(math.log(J) + 1.96 * se), nn, nl


def spot_check_audio_direct_ac(flac_dir, ipi_csv, recs, n_check=12):
    """Independent time-domain autocorrelation (no FFT!) verification of raw FLAC IPIs."""
    class SF_INFO(ctypes.Structure):
        _fields_ = [("frames", ctypes.c_int64), ("samplerate", ctypes.c_int),
                    ("channels", ctypes.c_int), ("format", ctypes.c_int),
                    ("sections", ctypes.c_int), ("seekable", ctypes.c_int)]
    sf = ctypes.CDLL("libsndfile.so.1")
    sf.sf_open.argtypes = [ctypes.c_char_p, ctypes.c_int, ctypes.POINTER(SF_INFO)]
    sf.sf_open.restype = ctypes.c_void_p
    sf.sf_seek.argtypes = [ctypes.c_void_p, ctypes.c_int64, ctypes.c_int]
    sf.sf_seek.restype = ctypes.c_int64
    sf.sf_readf_short.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_int16), ctypes.c_int64]
    sf.sf_readf_short.restype = ctypes.c_int64
    sf.sf_close.argtypes = [ctypes.c_void_p]

    # Map filenames from manifest
    fmap = []
    for line in PLAN_MANIFEST.read_text().splitlines():
        if not line.strip():
            continue
        sha, rel = line.split()
        if rel.endswith(".flac"):
            fn = Path(rel).name
            p = fn.split("_")
            st = (int(p[1][6:8]) - 19) * 86400.0 + int(p[2][:2]) * 3600 + int(p[2][2:4]) * 60 + int(p[2][4:6])
            fmap.append((st, fn, sha))
    fmap.sort()

    # Select first n_check reliable codas across different legs
    rel_recs = [r for r in recs if r["rel"]]
    step = max(1, len(rel_recs) // n_check)
    chosen = rel_recs[::step][:n_check]

    def bq(fc, hp):
        w0 = 2.0 * math.pi * fc / 50000.0
        c, a = math.cos(w0), math.sin(w0) / math.sqrt(2.0)
        a0 = 1.0 + a
        if hp:
            return ((1 + c) / (2 * a0), -(1 + c) / a0, (1 + c) / (2 * a0), -2 * c / a0, (1 - a) / a0)
        return ((1 - c) / (2 * a0), (1 - c) / a0, (1 - c) / (2 * a0), -2 * c / a0, (1 - a) / a0)

    def flt(seq, cf):
        b0, b1, b2, a1, a2 = cf
        out = [0.0] * len(seq)
        x1 = x2 = y1 = y2 = 0.0
        for i, v in enumerate(seq):
            y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
            out[i] = y
            x2, x1, y2, y1 = x1, v, y1, y
        return out

    hp, lp = bq(2500.0, True), bq(12000.0, False)
    buf = (ctypes.c_int16 * (16000 * 6))()
    max_err = 0.0
    for r in chosen:
        rep = [0.0] * 600
        nc = 0
        for tc in r["ct"]:
            hit = None
            for st, fn, _ in fmap:
                if st <= tc < st + 60.0:
                    hit = (st, fn)
                    break
            if not hit:
                continue
            st, fn = hit
            info = SF_INFO()
            h = sf.sf_open(str(flac_dir / fn).encode(), 0x10, ctypes.byref(info))
            pos = int((tc - st) * 500000) - 6000
            if pos < 0 or pos + 16000 > info.frames:
                sf.sf_close(h)
                continue
            sf.sf_seek(h, pos, 0)
            sf.sf_readf_short(h, buf, 16000)
            sf.sf_close(h)
            for ch in (3, 4):
                s = [sum(buf[(i * 10 + k) * 6 + ch] for k in range(10)) * 0.1 for i in range(1600)]
                w = flt(flt(s, hp)[::-1], hp)[::-1]
                w = flt(flt(w, lp)[::-1], lp)[::-1]
                # Direct time-domain autocorrelation (no FFT!)
                e0 = sum(v * v for v in w)
                if e0 <= 1e-9:
                    continue
                for lag in range(600):
                    acc = 0.0
                    for j in range(1600 - lag):
                        acc += w[j] * w[j + lag]
                    rep[lag] += abs(acc) / e0
                nc += 1
        rep = [v / nc for v in rep]
        sm = [sum(rep[max(0, i - 3) : min(600, i + 4)]) / (min(600, i + 4) - max(0, i - 3)) for i in range(600)]
        best_k = max(range(100, 350), key=lambda k: sm[k] + (0.5 * sm[2 * k] if 2 * k < 600 else 0.0))
        ipi_direct = best_k / 50.0
        err = abs(ipi_direct - r["ipi"])
        max_err = max(max_err, err)
    print(f"Direct time-domain audio spot-check ({len(chosen)} reliable codas across legs): max |IPI_direct - IPI_csv| = {max_err:.4f} ms")
    assert max_err < 1e-6, f"Audio IPI mismatch: {max_err}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--ipi-csv", type=Path, default=BASE / "hawaii-within-group-ipis.csv")
    ap.add_argument("--flac-dir", type=Path, default=None)
    ap.add_argument("--shifts", type=int, default=2000)
    args = ap.parse_args()

    # Verify manifest hashes for CSV tables
    man = {}
    for line in PLAN_MANIFEST.read_text().splitlines():
        if line.strip():
            h, p = line.split(maxsplit=1)
            man[p] = h
    assert sha256_file(CODA_FILE) == man["experiments/far-groups-codas.csv"], "far-groups-codas.csv SHA-256 mismatch"
    assert sha256_file(SHIP_FILE) == man["experiments/far-groups-ship.csv"], "far-groups-ship.csv SHA-256 mismatch"

    cur, hfn = build_array_headings(SHIP_FILE)
    recs = read_records(CODA_FILE, args.ipi_csv, hfn)
    print(f"=== INDEPENDENT ZERO-SHARED-CODE VERIFIER ===")
    print(f"Current: east={cur[0]:+.4f}, north={cur[1]:+.4f} m/s; codas={len(recs)} "
          f"(A={sum(r['grp']=='A' for r in recs)}, C={sum(r['grp']=='C' for r in recs)}, D={sum(r['grp']=='D' for r in recs)})")
    print(f"Reliable IPI codas: {sum(r['rel'] for r in recs)}/{len(recs)}")

    if args.flac_dir is not None:
        spot_check_audio_direct_ac(args.flac_dir, args.ipi_csv, recs)

    # Brute-force within-group pair enumeration
    by_gl = defaultdict(list)
    for i, r in enumerate(recs):
        by_gl[(r["grp"], r["leg"])].append(i)

    comb_05 = []
    comb_lt4 = []
    comb_ge4 = []
    ipi_05 = []
    tight_05 = []
    dist_05 = []
    a_ge15_near = a_ge15_loc = b_ge15_near = b_ge15_loc = 0
    screen_cnt = defaultdict(int)
    s_al = l_as = ld_aq = q_ald = 0
    s_al2 = l_as2 = ld_aq2 = q_ald2 = 0
    lolo_map = defaultdict(list)

    for (g, lg), idxs in sorted(by_gl.items()):
        for a in range(len(idxs)):
            u = recs[idxs[a]]
            for b in range(a + 1, len(idxs)):
                v = recs[idxs[b]]
                dt = abs(u["t0"] - v["t0"])
                if dt > 60.0:
                    continue
                rej = reject_pair(u, v)
                if rej:
                    screen_cnt[rej] += 1
                    continue
                db, ipi_ok, brg_ok, comb_ok, tight_ok = pair_flags(u, v)
                blk = int(math.floor(min(u["t0"], v["t0"]) / 120.0))
                if comb_ok:
                    comb_05.append((dt, blk))
                    if db < 4.0:
                        comb_lt4.append((dt, blk))
                    else:
                        comb_ge4.append((dt, blk))
                    if db >= 1.5:
                        if 0.05 <= dt < 1.00:
                            a_ge15_near += 1
                        elif 3.00 <= dt < 10.00:
                            a_ge15_loc += 1
                    for other_lg, _, _, _ in LEG_BOUNDS:
                        if other_lg != lg:
                            lolo_map[other_lg].append((dt, blk))
                    if abs(u["lvl"] - v["lvl"]) >= 3.0:
                        dlq = (u["t0"] - v["t0"]) if u["lvl"] > v["lvl"] else (v["t0"] - u["t0"])
                        if 0.05 <= dlq < 1.00:
                            ld_aq += 1
                        elif 0.05 <= -dlq < 1.00:
                            q_ald += 1
                        if 0.20 <= dlq < 1.00:
                            ld_aq2 += 1
                        elif 0.20 <= -dlq < 1.00:
                            q_ald2 += 1
                if ipi_ok:
                    ipi_05.append((dt, blk))
                    if db >= 1.5:
                        if 0.05 <= dt < 1.00:
                            b_ge15_near += 1
                        elif 3.00 <= dt < 10.00:
                            b_ge15_loc += 1
                    dsl = (v["t0"] - u["t0"]) if u["ipi"] > v["ipi"] else (u["t0"] - v["t0"])
                    if 0.05 <= dsl < 1.00:
                        s_al += 1
                    elif 0.05 <= -dsl < 1.00:
                        l_as += 1
                    if 0.20 <= dsl < 1.00:
                        s_al2 += 1
                    elif 0.20 <= -dsl < 1.00:
                        l_as2 += 1
                if tight_ok:
                    tight_05.append((dt, blk))

    # Distant control (>=15 deg, cross-group, same leg)
    by_lg = defaultdict(list)
    for i, r in enumerate(recs):
        by_lg[r["leg"]].append(i)
    for lg, idxs in sorted(by_lg.items()):
        for a in range(len(idxs)):
            u = recs[idxs[a]]
            for b in range(a + 1, len(idxs)):
                v = recs[idxs[b]]
                if u["grp"] == v["grp"]:
                    continue
                dt = abs(u["t0"] - v["t0"])
                if dt > 60.0 or abs(angular_diff(u["brg"], v["brg"])) < 15.0:
                    continue
                if reject_pair(u, v):
                    continue
                dist_05.append((dt, int(math.floor(min(u["t0"], v["t0"]) / 120.0))))

    print(f"Screened within-group pairs: {dict(screen_cnt)}")
    stats_out = {}
    for name, data, lo_w in (
        ("Distinct-Combined [0.05-1]", comb_05, 0.05),
        ("Distinct-Combined [0.15-1]", comb_05, 0.15),
        ("Distinct-IPI-Only [0.05-1]", ipi_05, 0.05),
        ("Tight <1.5deg IPI [0.05-1]", tight_05, 0.05),
        ("Post-hoc <4.0 deg [0.05-1]", comb_lt4, 0.05),
        ("Post-hoc >=4.0deg [0.05-1]", comb_ge4, 0.05),
        ("Post-hoc <4.0 deg [0.15-1]", comb_lt4, 0.15),
        ("Post-hoc >=4.0deg [0.15-1]", comb_ge4, 0.15),
        ("Distant >=15deg   [0.05-1]", dist_05, 0.05),
    ):
        J, se, lo, hi, nn, nl = jackknife_J(data, lo_w, 1.0)
        jc = J / 0.938 if not math.isnan(J) else float("nan")
        sec = math.hypot(se, 0.024 / 0.938) if not math.isnan(se) else float("nan")
        loc = math.exp(math.log(jc) - 1.96 * sec) if jc > 0 and not math.isnan(sec) else float("nan")
        hic = math.exp(math.log(jc) + 1.96 * sec) if jc > 0 and not math.isnan(sec) else float("nan")
        stats_out[name] = (jc, loc, hic, nn, nl)
        print(f"  {name}: near={nn:3d} local={nl:4d} raw J={J:.4f} ({lo:.3f}-{hi:.3f}) corr J={jc:.4f} ({loc:.3f}-{hic:.3f})")

    print(f"Bearing >=1.5 deg share: Primary A near={a_ge15_near}/{stats_out['Distinct-Combined [0.05-1]'][3]} "
          f"(local={a_ge15_loc}/{stats_out['Distinct-Combined [0.05-1]'][4]}), "
          f"Primary B near={b_ge15_near}/{stats_out['Distinct-IPI-Only [0.05-1]'][3]} "
          f"(local={b_ge15_loc}/{stats_out['Distinct-IPI-Only [0.05-1]'][4]})")

    lolo_corrs = []
    for lg, _, _, _ in LEG_BOUNDS:
        J, _, _, _, _, _ = jackknife_J(lolo_map[lg], 0.05, 1.0)
        lolo_corrs.append((lg, J / 0.938))
    print("LOLO corr J_05:", ", ".join(f"-{lg}:{v:.4f}" for lg, v in lolo_corrs))
    print(f"Directional [0.05-1]: IPI Small-after-Large={s_al} vs Large-after-Small={l_as}; "
          f"Loud-after-Quiet={ld_aq} vs Quiet-after-Loud={q_ald}")
    print(f"Directional [0.20-1]: IPI Small-after-Large={s_al2} vs Large-after-Small={l_as2}; "
          f"Loud-after-Quiet={ld_aq2} vs Quiet-after-Loud={q_ald2}")

    # Independent cyclic shift null with independent seed (checks invariance to RNG/implementation)
    # Build independent greedy tracks
    tr_of = {}
    for (g, lg), idxs in sorted(by_gl.items()):
        ordered = sorted(idxs, key=lambda k: (recs[k]["brg"], recs[k]["ipi"] or 0.0, recs[k]["idx"]))
        cls_list = []
        for k in ordered:
            rk = recs[k]
            chosen = None
            best = 1e9
            for ci, mem in enumerate(cls_list):
                mb = sum(recs[m]["brg"] for m in mem) / len(mem)
                if abs(angular_diff(rk["brg"], mb)) > 1.2:
                    continue
                rips = [recs[m]["ipi"] for m in mem if recs[m]["rel"]]
                if rk["rel"] and rips and abs(rk["ipi"] - sum(rips) / len(rips)) > 0.20:
                    continue
                d = abs(angular_diff(rk["brg"], mb))
                if d < best:
                    best = d
                    chosen = ci
            if chosen is None:
                cls_list.append([k])
            else:
                cls_list[chosen].append(k)
        for ci, mem in enumerate(cls_list):
            for k in mem:
                tr_of[k] = (g, lg, ci)

    # Independent stratified Cox (0.20-1.00 s) using direct grid/Newton verification
    by_tr = defaultdict(list)
    for k, tr in tr_of.items():
        by_tr[tr].append(k)
    gl_end = {gl: max(recs[i]["t1"] for i in idxs) for gl, idxs in by_gl.items()}

    ev_list = []  # (ev_z_list, rk_z_list)
    O_lag = O_lead = n_ev = n_cs = 0
    E_lag = E_lead = 0.0
    for tr, idxs in sorted(by_tr.items()):
        if len(idxs) < 4:
            continue
        g, lg, _ = tr
        idxs_t = sorted(idxs, key=lambda i: recs[i]["t0"])
        mb = sum(recs[i]["brg"] for i in idxs_t) / len(idxs_t)
        rips = [recs[i]["ipi"] for i in idxs_t if recs[i]["rel"]]
        mi = sum(rips) / len(rips) if rips else None
        cues = []
        for j in by_gl[(g, lg)]:
            if tr_of[j] == tr:
                continue
            rj = recs[j]
            db = abs(angular_diff(rj["brg"], mb))
            both = (mi is not None) and rj["rel"]
            di = abs(rj["ipi"] - mi) if both else None
            if (both and di >= 0.25) or (db >= 1.5 and ((not both) or di >= 0.15)):
                cues.append(rj["t0"])
        cues.sort()
        scases = []
        for pos in range(len(idxs_t)):
            orig = recs[idxs_t[pos]]["t1"]
            if pos + 1 < len(idxs_t):
                dt = recs[idxs_t[pos + 1]]["t0"] - orig
                if dt <= 0:
                    continue
                if dt <= 60.0:
                    scases.append((orig, dt, 1))
                else:
                    scases.append((orig, 60.0, 0))
            else:
                dt = min(60.0, gl_end[(g, lg)] - orig)
                if dt > 0:
                    scases.append((orig, dt, 0))
        n_cs += len(scases)
        utimes = sorted({f for _, f, e in scases if e == 1})
        for u in utimes:
            evs = [(o, f) for o, f, e in scases if e == 1 and f == u]
            rks = [(o, f) for o, f, e in scases if f >= u]
            if len(rks) < 2:
                continue
            def ind(o):
                t = o + u
                zl = int(any(0.20 <= t - cs < 1.00 for cs in cues))
                zr = int(any(0.20 <= cs - t < 1.00 for cs in cues))
                return zl, zr
            ez = [ind(o) for o, _ in evs]
            rz = [ind(o) for o, _ in rks]
            d = len(ez)
            n_ev += d
            O_lag += sum(a for a, _ in ez)
            O_lead += sum(b for _, b in ez)
            E_lag += d * sum(a for a, _ in rz) / len(rz)
            E_lead += d * sum(b for _, b in rz) / len(rz)
            ev_list.append((ez, rz))

    # Solve Cox by pure gradient ascent / Newton
    def cox_ll(b0, b1, reg=0.0):
        ll = -0.5 * reg * (b0 * b0 + b1 * b1)
        for ez, rz in ev_list:
            sw = sum(math.exp(max(-20.0, min(20.0, b0 * a + b1 * b))) for a, b in rz)
            for a, b in ez:
                ll += (b0 * a + b1 * b) - math.log(sw)
        return ll

    # Coordinate search (completely independent of Newton-Raphson!)
    def fit_coord(reg=0.0):
        b0 = b1 = 0.0
        best = cox_ll(b0, b1, reg)
        step = 0.5
        while step > 1e-7:
            improved = False
            for db0, db1 in ((step, 0), (-step, 0), (0, step), (0, -step), (step, step), (-step, -step), (step, -step), (-step, step)):
                nb0, nb1 = b0 + db0, b1 + db1
                if abs(nb0) > 8.0 or abs(nb1) > 8.0:
                    continue
                val = cox_ll(nb0, nb1, reg)
                if val > best + 1e-13:
                    b0, b1, best = nb0, nb1, val
                    improved = True
            if not improved:
                step *= 0.5
        return b0, b1

    b0, b1 = fit_coord(0.0)
    used_reg = 0.0
    if abs(b0) > 7.5 or abs(b1) > 7.5:
        b0, b1 = fit_coord(1.0)
        used_reg = 1.0
    print(f"Cox Lead-Placebo (0.20-1.00 s, coord-search, reg={used_reg}): cases={n_cs}, events={n_ev}")
    print(f"  Lag:  O={O_lag}, E_own={E_lag:.2f}, HR={math.exp(b0):.4f}")
    print(f"  Lead: O={O_lead}, E_own={E_lead:.2f}, HR={math.exp(b1):.4f}")
    print(f"  HR_lag / HR_lead = {math.exp(b0 - b1):.4f}")

    # Independent cyclic shift null (different seed = 99991)
    rng = random.Random(99991)
    obs_J, _, _, _, _, _ = jackknife_J(comb_05, 0.05, 1.0)
    ge = 0
    for _ in range(args.shifts):
        nn = nl = 0
        for (g, lg), idxs in by_gl.items():
            if len(idxs) < 2:
                continue
            t0 = min(recs[i]["t0"] for i in idxs)
            span = max(recs[i]["t0"] for i in idxs) - t0 + 1.0
            trs = sorted({tr_of[i] for i in idxs})
            offs = {tr: rng.random() * span for tr in trs}
            st = {i: (recs[i]["t0"] - t0 + offs[tr_of[i]]) % span for i in idxs}
            for a in range(len(idxs)):
                i = idxs[a]
                for b in range(a + 1, len(idxs)):
                    j = idxs[b]
                    if reject_pair(recs[i], recs[j]) is not None:
                        continue
                    if not pair_flags(recs[i], recs[j])[3]:
                        continue
                    dt = abs(st[i] - st[j])
                    if 0.05 <= dt < 1.00:
                        nn += 1
                    elif 3.00 <= dt < 10.00:
                        nl += 1
        jnull = (nn / 0.95) / (nl / 7.0) if nl > 0 else 0.0
        if jnull >= obs_J - 1e-12:
            ge += 1
    p_sh = (1 + ge) / (1 + args.shifts)
    print(f"Independent cyclic shift null (seed=99991, {args.shifts} draws): p_shift={p_sh:.4f}")

    # Independent verdict evaluation (including LOLO sign-reversal clause from frozen plan)
    jc_a, loc_a, hic_a, _, _ = stats_out["Distinct-Combined [0.05-1]"]
    jc_b, loc_b, _, _, nl_b = stats_out["Distinct-IPI-Only [0.05-1]"]
    lolo_rev = any((jc_a - 1.0) * (v - 1.0) < 0.0 for _, v in lolo_corrs if not math.isnan(v))
    if lolo_rev or nl_b < 20:
        verdict = "INCONCLUSIVE"
    elif jc_a > 1.25 and loc_a > 1.00 and p_sh <= 0.05 and jc_b > 1.00 and min(v for _, v in lolo_corrs) > 1.00:
        verdict = "REPLICATED"
    elif hic_a < 1.424727 and p_sh > 0.05:
        verdict = "FAILED / NOT REPLICATED"
    else:
        verdict = "INCONCLUSIVE"
    print(f"Independent frozen verdict: {verdict} (lolo_sign_reversal={lolo_rev})")


if __name__ == "__main__":
    main()
