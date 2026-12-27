"""Independent zero-import verifier for s590z-buzz-phase-carryover."""
import argparse
import csv
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[_v] = "1"

import numpy as np

DSWP_SHA = "69c6d1d6d615d947f16f199446d461ea818a8e12ec5cb0d04243f8f450e9bf2a"
CETI_SHA = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for ch in iter(lambda: f.read(1 << 20), b""):
            h.update(ch)
    return h.hexdigest()


def pf(s: str) -> float:
    return float("nan") if s in ("", "NA", "NaN", "nan", "None") else float(s)


def fe_lstsq(y, X, cl, mask):
    idx = np.flatnonzero(mask & np.isfinite(y) & np.all(np.isfinite(X), axis=1))
    by_c = defaultdict(list)
    for i in idx:
        by_c[str(cl[i])].append(int(i))
    w = np.zeros(len(idx))
    pos = {int(v): k for k, v in enumerate(idx)}
    for ii in by_c.values():
        ww = 1.0 / (len(by_c) * len(ii))
        for i in ii:
            w[pos[i]] = ww
    Xc = X[idx].copy(); yc = y[idx].copy()
    for ii in by_c.values():
        ks = [pos[i] for i in ii]
        Xc[ks] -= X[ii].mean(axis=0)
        yc[ks] -= y[ii].mean()
    sw = np.sqrt(w)
    return np.linalg.lstsq(Xc * sw[:, None], yc * sw, rcond=None)[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dswp-csv", type=Path, required=True)
    ap.add_argument("--ceti-csv", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    assert sha(args.dswp_csv) == DSWP_SHA
    assert sha(args.ceti_csv) == CETI_SHA

    with open(args.dswp_csv, encoding="utf-8") as f:
        drows = list(csv.DictReader(f))
    ind = np.array([r["individual_id"] for r in drows])
    dive = np.array([r["dive_id"] for r in drows])
    ramp = np.array([pf(r["ramp_up_duration_s"]) for r in drows])
    plat = np.array([pf(r["plateau_duration_s"]) for r in drows])
    term = np.array([pf(r["terminal_duration_s"]) for r in drows])
    depth = np.array([pf(r["avg_depth_m"]) for r in drows])
    spd = np.array([pf(r["avg_speed_3d_m_s"]) for r in drows])
    roll = np.array([pf(r["avg_roll_speed_deg_s"]) for r in drows])
    apvv = np.abs(np.array([pf(r["pre_buzz_vertical_velocity_m_s"]) for r in drows]))
    vdb = np.array([pf(r["vertical_direction_before"]) for r in drows])
    vda = np.array([pf(r["vertical_direction_after"]) for r in drows])
    turn = np.where(np.isfinite(vdb) & np.isfinite(vda), (vdb != vda).astype(float), np.nan)
    bs = np.array([pf(r["deployment_buzz_start_s"]) for r in drows])
    be = np.array([pf(r["buzz_end_s"]) - pf(r["buzz_start_s"]) for r in drows]) + bs

    fin = (
        np.isfinite(ramp) & (ramp >= 0) & np.isfinite(plat) & (plat >= 0) & np.isfinite(term) & (term >= 0)
        & np.isfinite(depth) & np.isfinite(spd) & np.isfinite(roll) & np.isfinite(apvv) & np.isfinite(turn)
    )
    def zs(a): return (a - float(np.mean(a[fin]))) / float(np.std(a[fin]))
    Xt = np.column_stack((zs(np.log1p(ramp)), zs(np.log1p(plat)), zs(np.log1p(term)), zs(depth), zs(spd), zs(roll), zs(apvv)))
    bt = fe_lstsq(turn, Xt, ind, fin)
    diffs = [abs(float(bt[j]) - ref["part1_turn_ind_fe"]["coefs"][k]["beta"]) for j, k in enumerate(("z_log1p_ramp", "z_log1p_plat", "z_log1p_term"))]

    by_d = defaultdict(list)
    for i in range(len(drows)):
        if np.isfinite(bs[i]) and np.isfinite(be[i]):
            by_d[(str(ind[i]), str(dive[i]))].append((float(bs[i]), float(be[i]), i))
    pairs = []
    for grp in by_d.values():
        grp.sort(key=lambda x: x[0])
        for a, b in zip(grp[:-1], grp[1:]):
            dt = b[0] - a[0]
            if 0 < dt <= 600 and b[0] - a[1] >= 0:
                pairs.append((a[2], b[2], dt))
    ik = np.array([p[0] for p in pairs]); ik1 = np.array([p[1] for p in pairs]); dt = np.array([p[2] for p in pairs])
    fp = (
        np.isfinite(ramp[ik]) & (ramp[ik] >= 0) & np.isfinite(plat[ik]) & (plat[ik] >= 0) & np.isfinite(term[ik]) & (term[ik] >= 0)
        & np.isfinite(ramp[ik1]) & (ramp[ik1] >= 0) & np.isfinite(plat[ik1]) & (plat[ik1] >= 0) & np.isfinite(term[ik1]) & (term[ik1] >= 0)
        & np.isfinite(depth[ik]) & np.isfinite(depth[ik1])
    )
    Xp = np.column_stack((np.log1p(np.maximum(ramp[ik], 0)), np.log1p(np.maximum(plat[ik], 0)), np.log1p(np.maximum(term[ik], 0)), depth[ik], np.log(dt)))
    bdj = fe_lstsq(np.log1p(np.abs(depth[ik1] - depth[ik])), Xp, ind[ik], fp)
    br1 = fe_lstsq(np.log1p(np.maximum(ramp[ik1], 0)), Xp, ind[ik], fp)
    bp1 = fe_lstsq(np.log1p(np.maximum(plat[ik1], 0)), Xp, ind[ik], fp)
    for j, k in enumerate(("log1p_ramp", "log1p_plat", "log1p_term")):
        diffs.append(abs(float(bdj[j]) - ref["part2_depth_jump_dswp"]["3ph_with_wait"]["coefs"][k]["beta"]))
        diffs.append(abs(float(br1[j]) - ref["part3_carry_dswp_ind_fe"]["next_ramp"]["coefs"][k]["beta"]))
    diffs.append(abs(float(bp1[1]) - ref["part3_carry_dswp_ind_fe"]["next_plat"]["coefs"]["log1p_plat"]["beta"]))

    mx = max(diffs)
    print(f"CHECKED {len(diffs)} quantities | MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-12


if __name__ == "__main__":
    main()
