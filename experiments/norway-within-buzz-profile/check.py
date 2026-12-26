#!/usr/bin/env python3
"""Independent verification for experiments/norway-within-buzz-profile.

Zero imports from score.py. Independently recomputes Test 1A (mean_abs_vz FE
diff), Test 1B (v_tortuosity FE diff), Part 2 vz_pr, and unclipped pp_un_pr
and asserts agreement with results.json to < 1e-9.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io


def _sha(p: Path) -> str:
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def _pf(v: str | None) -> float | None:
    if v is None or v in ("", "NA", "NaN"):
        return None
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except ValueError:
        return None


def _fe(rows: list[dict], yk: str, xks: list[str]) -> np.ndarray:
    g = defaultdict(list)
    for r in rows:
        if r[yk] is not None:
            g[r["t"]].append(r)
    ys, xs = [], []
    for k in sorted(g):
        ds = g[k]
        if len(ds) < 2:
            continue
        y = np.array([d[yk] for d in ds], dtype=float)
        x = np.column_stack([np.array([d[c] for d in ds], dtype=float) for c in xks])
        ys.append(y - y.mean())
        xs.append(x - x.mean(axis=0))
    b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
    return b


def _z(rows: list[dict], cols: list[str]) -> None:
    for c in cols:
        a = np.array([r[c] for r in rows], dtype=float)
        mu, sd = float(a.mean()), float(a.std(ddof=0))
        for r in rows:
            r[f"z_{c}"] = (r[c] - mu) / sd


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--results", required=True, type=Path)
    args = ap.parse_args()

    res = json.loads(args.results.read_text(encoding="utf-8"))
    assert _sha(args.s243c_dir / "Data_Sheet_1.ZIP") == res["checksums"]["Data_Sheet_1.ZIP"]
    assert _sha(args.s243c_dir / "data_sheet_2.zip") == res["checksums"]["data_sheet_2.zip"]
    assert _sha(args.s243c_dir / "data_sheet_3.zip") == res["checksums"]["data_sheet_3.zip"]

    unpacked = args.s243c_dir / "unpacked"
    bt = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("ind") and r["ind"] != "NA":
                bt[r["ind"]].append(r)
    lt = defaultdict(list)
    with (unpacked / "IsojunnoMiller_2018_ltab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ind = r.get("ind", "")
            t0, du, dp = _pf(r.get("sfromtot")), _pf(r.get("duration")), _pf(r.get("depth"))
            if ind and ind != "NA" and t0 is not None and du is not None and dp is not None:
                lt[ind].append((t0, du, dp))

    r2 = []
    vz_pr_t = defaultdict(list)
    pp_pr_t = defaultdict(list)
    for tg in sorted(bt):
        mp = unpacked / f"C_table_{tg}.mat"
        if not mp.exists() or tg not in lt:
            continue
        m = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(m["sfromtot"], dtype=float).ravel()
        pp = np.asarray(m["ppeak"], dtype=float).ravel()
        cl = np.asarray(m["clipped"], dtype=np.int64).ravel()
        ok = np.isfinite(st)
        st, pp, cl = st[ok], pp[ok], cl[ok]
        o = np.argsort(st, kind="stable")
        st, pp, cl = st[o], pp[o], cl[o]

        la = np.asarray(lt[tg], dtype=float)
        la = la[la[:, 0].argsort(kind="stable")]
        lt_t = la[:, 0]

        for r in bt[tg]:
            t0, dur, dep, pa = _pf(r.get("sfromtot")), _pf(r.get("duration")), _pf(r.get("depth_mean")), _pf(r.get("pausedurl"))
            if any(x is None for x in (t0, dur, dep, pa)) or dur <= 0.0 or pa < 0.0:
                continue
            t1 = t0 + dur + 0.01
            i0, i1 = np.searchsorted(st, [t0, t1])
            ct = st[i0:i1]
            if len(ct) < 6:
                continue
            ici = np.diff(ct)
            ct = np.r_[ct[0], ct[1:][ici > 0]]
            ici = np.diff(ct)
            n = len(ici)
            if n < 5:
                continue
            med = np.empty(n, dtype=float)
            med[0] = float(np.median(ici[:3]))
            med[1] = float(np.median(ici[:4]))
            med[2 : n - 2] = np.median(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)
            med[n - 2] = float(np.median(ici[n - 4 :]))
            med[n - 1] = float(np.median(ici[n - 3 :]))
            tm = 0.5 * (ct[:-1] + ct[1:])
            hi = np.flatnonzero(1.0 / med >= 0.75 * np.percentile(1.0 / med, 90))
            if len(hi) == 0:
                continue
            ps, pe = float(tm[hi[0]]), float(tm[hi[-1]])
            rm, pr = ps - float(ct[0]), float(ct[-1]) - ps

            l0, l1 = np.searchsorted(lt_t, [t0 - 0.01, t1])
            if l1 - l0 < 3:
                continue
            sub_t, sub_z = la[l0:l1, 0], la[l0:l1, 2]
            dt = np.diff(sub_t)
            dz = np.diff(sub_z)
            ok_i = (dt >= 0.1) & (dt <= 2.0) & np.isfinite(dz)
            if int(ok_i.sum()) < 2:
                continue
            ad = np.abs(dz[ok_i])
            vz = ad / dt[ok_i]
            ti = 0.5 * (sub_t[:-1][ok_i] + sub_t[1:][ok_i])
            vr = vz[ti < ps]
            vp = vz[(ti >= ps) & (ti <= pe)]
            if len(vr) and len(vp):
                vz_pr_t[tg].append(float(vp.mean() - vr.mean()))

            okc = (cl[i0:i1] == 0) & np.isfinite(pp[i0:i1])
            tc, pc = st[i0:i1][okc], pp[i0:i1][okc]
            pr_b = pc[tc < ps]
            pp_b = pc[(tc >= ps) & (tc <= pe)]
            if len(pr_b) and len(pp_b):
                pp_pr_t[tg].append(float(np.median(pp_b) - np.median(pr_b)))

            sa = float(ad.sum())
            tort = (1.0 - abs(float(sub_z[-1] - sub_z[0])) / sa) if sa > 0.0 else None
            if rm > 0.0 and pr > 0.0:
                r2.append({"t": tg, "lr": math.log(rm), "lpr": math.log(pr), "dep": dep, "lpa": math.log1p(pa), "mvz": float(vz.mean()), "tort": tort})

    _z(r2, ["lr", "lpr", "dep", "lpa"])
    b1a = _fe(r2, "mvz", ["z_lr", "z_lpr", "z_dep", "z_lpa"])
    b1b = _fe(r2, "tort", ["z_lr", "z_lpr", "z_dep", "z_lpa"])
    vz_m = float(np.mean([float(np.mean(vz_pr_t[k])) for k in sorted(vz_pr_t)]))
    pp_m = float(np.mean([float(np.mean(pp_pr_t[k])) for k in sorted(pp_pr_t)]))

    diffs = {
        "t1a_diff": abs(float(b1a[1] - b1a[0]) - res["part1_test1a_mean_abs_vz"]["diff"]["est"]),
        "t1b_diff": abs(float(b1b[1] - b1b[0]) - res["part1_test1b_v_tortuosity"]["diff"]["est"]),
        "vz_pr": abs(vz_m - res["part2_within_buzz"]["vz_pr"]["mean"]),
        "pp_un_pr": abs(pp_m - res["part2_within_buzz"]["pp_un_pr"]["mean"]),
    }
    mx = max(diffs.values())
    print("DIFFS:", {k: f"{v:.3e}" for k, v in diffs.items()})
    print(f"MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-9, f"Check failed: {mx}"


if __name__ == "__main__":
    main()
