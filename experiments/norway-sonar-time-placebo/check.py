#!/usr/bin/env python3
"""Independent verification for experiments/norway-sonar-time-placebo.

Zero imports from score.py. Independently recomputes Arm A delta_late_minus_early,
Arm B delta_late_minus_early, Arm C delta_d_total, and Arm C tag-FE (beta_step,
beta_time) directly from clall.txt and experiment_clean.RData and asserts
agreement with results.json to < 1e-9.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np


def _digest(p: Path) -> str:
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def _qual_d(td: np.ndarray, zd: np.ndarray) -> float | None:
    if len(td) == 0:
        return None
    mz = float(zd.max())
    if mz < 200.0:
        return None
    im = int(zd.argmax())
    hi = 0.75 * mz
    pfs = []
    for st, sz in ((td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])):
        m = sz <= hi
        v = m[:-1] & m[1:]
        dt = np.diff(st)
        den = float(dt[v].sum())
        if int(m.sum()) < 20 or den < 60.0:
            return None
        pfs.append(float(dt[v & (dt > 2.50)].sum()) / den)
    return pfs[1] - pfs[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", required=True, type=Path)
    ap.add_argument("--s2648r", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    assert _digest(args.clall) == res["checksums"]["clall.txt"]
    assert _digest(args.s2648r) == res["checksums"]["experiment_clean.RData"]

    with gzip.open(args.s2648r) as s:
        def rv(pos: int, cnt: int, is_str: bool = False) -> np.ndarray:
            s.seek(pos)
            _, n = struct.unpack(">II", s.read(8))
            assert n == cnt
            if is_str:
                rows = np.frombuffer(s.read(17 * n), dtype=[("h", ">u8"), ("t", "S9")])
                return rows["t"].astype(str)
            return np.frombuffer(s.read(8 * n), dtype=">f8").astype(float)

        utc = rv(177151536, 37301)
        mt = rv(177450028, 37301, True)
        tm = rv(178084153, 37301)
        dep = rv(179277817, 37301)
        dt = rv(684560665, 1099, True)
        dv_all = np.column_stack([rv(p, 1099) for p in (684588156, 684596956, 684690612, 684699488)])

        base = 527381899
        s.seek(base)
        blob = s.read(534988661 - base + 1024)

    n_ev = 53567
    def rstr(pos: int, cnt: int) -> list[str]:
        out = []
        for _ in range(cnt):
            _, sz = struct.unpack_from(">Ii", blob, pos)
            pos += 8
            out.append((blob[pos : pos + sz] if sz >= 0 else b"").decode("utf-8", "replace"))
            pos += max(sz, 0)
        return out

    lv = blob.index(struct.pack(">II", 16, 44), 16 + 4 * n_ev, 527596981 - base)
    atags = rstr(lv + 8, 44)
    aids = np.frombuffer(blob, ">i4", count=n_ev, offset=527381907 - base + 8)
    at = np.frombuffer(blob, ">f8", count=n_ev, offset=527596981 - base + 8)
    alb = rstr(528882689 - base + 8, n_ev)
    first_son = {tg: math.inf for tg in atags}
    for i, tv, lb in zip(aids, at, alb):
        if lb == "SON" and math.isfinite(float(tv)):
            tg = atags[int(i) - 1]
            if float(tv) < first_son[tg]:
                first_son[tg] = float(tv)

    # Load clicks
    raw = defaultdict(list)
    with args.clall.open("r", encoding="utf-8") as f:
        next(f)
        for ln in f:
            c = ln.split()
            if len(c) < 4 or "NA" in (c[1], c[3]):
                continue
            tv, zv = float(c[1]), float(c[3])
            if math.isfinite(tv) and math.isfinite(zv):
                raw[c[2].strip('"')].append((tv, zv))
    clicks = {}
    for tg, pts in raw.items():
        a = np.asarray(pts, dtype=float)
        o = np.argsort(a[:, 0], kind="stable")
        clicks[tg] = (a[o, 0], a[o, 1])

    dt_set = set(np.unique(dt).tolist())

    # Arm A
    a_deltas = []
    for tg in sorted(clicks):
        if tg in dt_set or tg in ("sw19_243a", "sw05_199a"):
            continue
        t, z = clicks[tg]
        sp = np.where(np.diff(t) > 600.0)[0] + 1
        ds = []
        for ix in np.split(np.arange(len(t)), sp):
            val = _qual_d(t[ix], z[ix])
            if val is not None:
                ds.append(val)
        if len(ds) >= 2:
            h = len(ds) // 2
            a_deltas.append(float(np.mean(ds[len(ds) - h :]) - np.mean(ds[:h])))

    # Screen #3146 + Arm B + Arm C
    b_deltas = []
    c_deltas = []
    fe_y = []
    fe_x = []
    for tg in sorted(dt_set):
        if tg == "sw19_243a" or tg not in clicks or tg not in first_son:
            continue
        dvs = dv_all[dt == tg]
        mns = np.column_stack((tm, dep, utc))[mt == tg]
        if len(mns) == 0 or not np.isfinite(dvs).all():
            continue
        if np.any(dvs[:, 0] >= dvs[:, 1]) or np.any(dvs[:-1, 1] > dvs[1:, 0]):
            continue
        off = float(np.median(mns[:, 2] - mns[:, 0]))
        if not np.all(np.abs(np.r_[dvs[:, 2] - dvs[:, 0], dvs[:, 3] - dvs[:, 1]] - off) <= 0.1):
            continue
        t, z = clicks[tg]
        u, dz = mns[:, :2].T
        j = np.searchsorted(t, u)
        l, r = np.maximum(0, j - 1), np.minimum(len(t) - 1, j)
        nr = np.where(np.abs(t[l] - u) <= np.abs(t[r] - u), l, r)
        ok = np.isfinite(dz) & (np.abs(t[nr] - u) <= 1.0)
        er = np.abs(z[nr[ok]] - dz[ok])
        if len(er) < 100 or float(np.percentile(er, 50)) > 1.0 or float(np.percentile(er, 90)) > 3.0:
            continue

        ds = []
        for s0, e0 in sorted(dvs[:, :2].tolist()):
            i0, i1 = np.searchsorted(t, [s0, e0])
            td, zd = t[i0:i1], z[i0:i1]
            val = _qual_d(td, zd)
            if val is not None:
                ds.append((float(td[0]), float(td[-1]), 0.5 * (float(td[0]) + float(td[-1])), val))
        fs = first_son[tg]
        if math.isinf(fs):
            if len(ds) >= 2:
                h = len(ds) // 2
                b_deltas.append(float(np.mean([x[3] for x in ds[len(ds) - h :]]) - np.mean([x[3] for x in ds[:h]])))
        else:
            pre = [x for x in ds if x[1] < fs]
            post = [x for x in ds if x[0] >= fs]
            if pre and post:
                c_deltas.append(float(np.mean([x[3] for x in post]) - np.mean([x[3] for x in pre])))
                t0 = ds[0][2]
                rows = [(x[3], 0.0, (x[2] - t0) / 3600.0) for x in pre] + [
                    (x[3], 1.0, (x[2] - t0) / 3600.0) for x in post
                ]
                arr = np.asarray(rows, dtype=float)
                fe_y.append(arr[:, 0] - arr[:, 0].mean())
                fe_x.append(arr[:, 1:] - arr[:, 1:].mean(axis=0))

    beta, *_ = np.linalg.lstsq(np.vstack(fe_x), np.concatenate(fe_y), rcond=None)
    diffs = {
        "arm_a_n": abs(len(a_deltas) - res["arm_a_global_placebo"]["n_tags"]),
        "arm_a_delta": abs(float(np.mean(a_deltas)) - res["arm_a_global_placebo"]["delta_late_minus_early_tag"]["mean"]),
        "arm_b_n": abs(len(b_deltas) - res["arm_b_norway_noson"]["n_tags"]),
        "arm_b_delta": abs(float(np.mean(b_deltas)) - res["arm_b_norway_noson"]["delta_late_minus_early_tag"]["mean"]),
        "arm_c_n": abs(len(c_deltas) - res["arm_c_norway_sonar_archive"]["n_tags"]),
        "arm_c_delta": abs(float(np.mean(c_deltas)) - res["arm_c_norway_sonar_archive"]["delta_d_total_tag"]["mean"]),
        "arm_c_beta_step": abs(float(beta[0]) - res["arm_c_norway_sonar_archive"]["fe_step_time"]["coefs"]["is_post"]["est"]),
        "arm_c_beta_time": abs(float(beta[1]) - res["arm_c_norway_sonar_archive"]["fe_step_time"]["coefs"]["t_hours"]["est"]),
    }
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
