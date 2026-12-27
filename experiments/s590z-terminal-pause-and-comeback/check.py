"""Independent zero-import verifier for s590z-terminal-pause-and-comeback."""
import argparse
import csv
import hashlib
import json
import math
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
    for c, ii in by_c.items():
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
    ramp = np.array([pf(r["ramp_up_duration_s"]) for r in drows])
    plat = np.array([pf(r["plateau_duration_s"]) for r in drows])
    term = np.array([pf(r["terminal_duration_s"]) for r in drows])
    pause = np.array([pf(r["post_buzz_pause_s"]) for r in drows])
    depth = np.array([pf(r["avg_depth_m"]) for r in drows])
    spd = np.array([pf(r["avg_speed_3d_m_s"]) for r in drows])
    roll = np.array([pf(r["avg_roll_speed_deg_s"]) for r in drows])
    mrate = np.array([pf(r["median_click_rate_hz"]) for r in drows])
    xrate = np.array([pf(r["max_click_rate_hz"]) for r in drows])
    cb = np.array([1.0 if r["comeback_buzz"] == "True" else 0.0 for r in drows])
    vdb_p = np.array([1.0 if pf(r["vertical_direction_before"]) > 0 else 0.0 for r in drows])

    fin = (
        np.isfinite(ramp) & (ramp >= 0) & np.isfinite(plat) & (plat >= 0)
        & np.isfinite(term) & (term >= 0) & np.isfinite(pause) & (pause >= 0)
        & np.isfinite(depth) & np.isfinite(spd) & np.isfinite(roll)
    )
    m60 = fin & (pause <= 60.0)
    X1 = np.column_stack((ramp, plat, term, depth, spd, roll))
    bp = fe_lstsq(pause, X1, ind, m60)
    bt = fe_lstsq(term + pause, X1, ind, m60)

    diffs = [
        abs(float(bp[2]) - ref["part1_conservation"]["raw_s_le60_ind_fe"]["post_buzz_pause_s"]["coefs"]["term_s"]["beta"]),
        abs(float(bt[2]) - ref["part1_conservation"]["raw_s_le60_ind_fe"]["from_plateau_end_s"]["coefs"]["term_s"]["beta"]),
        abs((float(bt[2]) - float(bp[2])) - 1.0),
    ]

    # Comeback check
    mcb = fin & np.isfinite(mrate) & np.isfinite(xrate)
    def zs(a): return (a - float(np.mean(a[mcb]))) / float(np.std(a[mcb]))
    Xcb = np.column_stack((zs(np.log1p(ramp)), zs(np.log1p(plat)), zs(np.log1p(term)), zs(mrate), zs(xrate), zs(depth), zs(spd), zs(roll), vdb_p))
    bcb = fe_lstsq(cb, Xcb, ind, mcb)
    for j, k in enumerate(("z_log1p_ramp", "z_log1p_plat", "z_log1p_term")):
        diffs.append(abs(float(bcb[j]) - ref["part2_comeback_all"]["coefs"][k]["beta"]))

    # CETI check
    with open(args.ceti_csv, encoding="utf-8") as f:
        crows = list(csv.DictReader(f))
    unit = np.array([r["unit_id"] for r in crows])
    cr = np.array([pf(r["ramp_up_duration_s"]) for r in crows])
    cbdur = np.array([pf(r["buzz_duration_s"]) for r in crows])
    cpr = np.maximum(cbdur - cr, 0.0)
    cdep = np.array([pf(r["depth_mean_m"]) for r in crows])
    cttnb = np.array([pf(r["time_to_next_buzz_s"]) for r in crows])
    cs10 = np.array([pf(r["straightness_after_10m"]) - pf(r["straightness_before_10m"]) for r in crows])
    fc = np.isfinite(cr) & (cr >= 0) & np.isfinite(cpr) & (cpr >= 0) & np.isfinite(cdep)
    Xc = np.column_stack((np.log1p(cr), np.log1p(cpr), cdep))
    bc_t = fe_lstsq(np.log(np.maximum(cttnb, 1e-6)), Xc, unit, fc & np.isfinite(cttnb) & (cttnb > 0) & (cttnb <= 600.0))
    bc_s = fe_lstsq(cs10, Xc, unit, fc & np.isfinite(cs10))
    diffs.append(abs(float(bc_t[0]) - ref["part3_ceti_transfer"]["log_time_to_next_buzz_s"]["coefs"]["log1p_ramp"]["beta"]))
    diffs.append(abs(float(bc_t[1]) - ref["part3_ceti_transfer"]["log_time_to_next_buzz_s"]["coefs"]["log1p_post_ramp"]["beta"]))
    diffs.append(abs(float(bc_s[1]) - ref["part3_ceti_transfer"]["d_straightness_10m"]["coefs"]["log1p_post_ramp"]["beta"]))

    mx = max(diffs)
    print(f"CHECKED {len(diffs)} quantities | MAX ABS DIFF: {mx:.3e}")
    assert mx < 1e-12


if __name__ == "__main__":
    main()
