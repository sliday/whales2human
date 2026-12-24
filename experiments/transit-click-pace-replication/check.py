#!/usr/bin/env python3
"""Independent verifier for T-2465 (S299R + S744A out-of-sample replication of T-2463).

Zero shared code with score.py; uses pure Python stdlib for S299R CSV parsing
and statistics, and independent scipy.io.loadmat + pure-Python statistics for
S744A, verifying both SHA-256 digests and all counts/means to < 1e-9.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from pathlib import Path

from scipy.io import loadmat

EXPECTED = {
    "S299R": "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d",
    "S744A": "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004",
}
EXCL = {"sw16_131a", "sw16_134a"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        while True:
            b = f.read(65536)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def check_s299r(path: Path) -> dict:
    by_ind: dict[str, list[tuple[float, float, float, float]]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            ind = (r.get("ind") or "").strip()
            if ind in EXCL or (r.get("ExposureType") or "").strip() != "BP" or (r.get("label") or "").strip() != "RC":
                continue
            try:
                s = float(r["sfromtot"])
                z1 = float(r["depth_first"])
                z2 = float(r["depth_last"])
                vz = float(r["vspeed_mean"])
                nc = float(r["ClickN"])
                ici = float(r["ICI_med"])
            except (ValueError, KeyError):
                continue
            if not all(math.isfinite(x) for x in (s, z1, z2, vz, nc, ici)):
                continue
            if nc < 5 or not (0.20 <= ici <= 2.50):
                continue
            by_ind[ind].append((s, 0.5 * (z1 + z2), vz, math.log(ici)))

    tag_dives = {}
    for ind, rows in sorted(by_ind.items()):
        rows.sort(key=lambda x: x[0])
        starts = [0] + [i for i in range(1, len(rows)) if rows[i][0] - rows[i - 1][0] >= 480.0] + [len(rows)]
        dives = []
        for a, b in zip(starts, starts[1:]):
            sub = rows[a:b]
            zmax = max(x[1] for x in sub)
            if zmax < 250.0:
                continue
            di, dv = defaultdict(list), defaultdict(list)
            ai, av = defaultdict(list), defaultdict(list)
            for _, zm, vz, li in sub:
                bd = int(zm // 50) * 50
                if bd < 150:
                    continue
                if vz > 0.30:
                    di[bd].append(li)
                    dv[bd].append(abs(vz))
                elif vz < -0.30:
                    ai[bd].append(li)
                    av[bd].append(abs(vz))
            bands = []
            for bd in sorted(di.keys()):
                if di[bd] and ai[bd]:
                    delta = statistics.median(ai[bd]) - statistics.median(di[bd])
                    dvz = statistics.median(av[bd]) - statistics.median(dv[bd])
                    bands.append((delta, (bd + 50) <= 0.75 * zmax, abs(dvz) <= 0.30))
            if bands:
                dives.append(bands)
        if dives:
            tag_dives[ind] = dives

    def agg(pred):
        tmeans = []
        nd, nb = 0, 0
        for dives in tag_dives.values():
            dmeans = []
            for bands in dives:
                kept = [b[0] for b in bands if pred(b)]
                if kept:
                    dmeans.append(sum(kept) / len(kept))
                    nb += len(kept)
            if dmeans:
                tmeans.append(sum(dmeans) / len(dmeans))
                nd += len(dmeans)
        return {"n_units": len(tmeans), "n_dives": nd, "n_bands": nb, "mean_delta": sum(tmeans) / len(tmeans)}

    return {
        "strict_transit": agg(lambda b: b[1]),
        "strict_transit_speed_matched": agg(lambda b: b[1] and b[2]),
        "all_bands": agg(lambda b: True),
        "bottom_layer": agg(lambda b: not b[1]),
    }


def check_s744a(path: Path) -> dict:
    w = loadmat(path, squeeze_me=True, struct_as_record=False)["whale"]
    dive_bands = []
    for k in range(len(w)):
        raw_t = w[k].CLreg
        raw_z = w[k].CLreg_depth
        if not hasattr(raw_t, "__len__") or not hasattr(raw_z, "__len__"):
            continue
        td = [float(x) for x in raw_t]
        zd = [float(x) for x in raw_z]
        if len(td) < 100 or max(zd) < 250.0:
            continue
        zmax = max(zd)
        imax = zd.index(zmax)
        di, dv = defaultdict(list), defaultdict(list)
        ai, av = defaultdict(list), defaultdict(list)
        n = len(td)
        for i in range(1, n - 1):
            ici = td[i] - td[i - 1]
            if not (0.20 <= ici <= 2.50):
                continue
            j0, j1 = max(0, i - 5), min(n - 1, i + 5)
            dt = td[j1] - td[j0]
            if dt < 1.0:
                continue
            vz = (zd[j1] - zd[j0]) / dt
            bd = int(zd[i] // 50) * 50
            if bd < 150:
                continue
            if i < imax and vz > 0.30:
                di[bd].append(math.log(ici))
                dv[bd].append(abs(vz))
            elif i > imax and vz < -0.30:
                ai[bd].append(math.log(ici))
                av[bd].append(abs(vz))
        bands = []
        for bd in sorted(di.keys()):
            if len(di[bd]) >= 10 and len(ai[bd]) >= 10:
                delta = statistics.median(ai[bd]) - statistics.median(di[bd])
                dvz = statistics.median(av[bd]) - statistics.median(dv[bd])
                bands.append((delta, (bd + 50) <= 0.75 * zmax, abs(dvz) <= 0.30))
        if bands:
            dive_bands.append(bands)

    def agg(pred):
        dmeans = []
        nb = 0
        for bands in dive_bands:
            kept = [b[0] for b in bands if pred(b)]
            if kept:
                dmeans.append(sum(kept) / len(kept))
                nb += len(kept)
        return {"n_units": len(dmeans), "n_dives": len(dmeans), "n_bands": nb, "mean_delta": sum(dmeans) / len(dmeans)}

    return {
        "strict_transit": agg(lambda b: b[1]),
        "strict_transit_speed_matched": agg(lambda b: b[1] and b[2]),
        "all_bands": agg(lambda b: True),
        "bottom_layer": agg(lambda b: not b[1]),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", type=Path, required=True)
    ap.add_argument("--primary-json", type=Path, required=True)
    args = ap.parse_args()

    pri = json.loads(args.primary_json.read_text(encoding="utf-8"))
    p_299 = args.data_dir / "s299r_supplement.csv"
    if not p_299.exists():
        p_299 = args.data_dir / "Supplement_data.csv"
    p_744 = args.data_dir / "sw17_196a_data.mat"

    assert sha256(p_299) == EXPECTED["S299R"], "S299R SHA-256 mismatch"
    assert sha256(p_744) == EXPECTED["S744A"], "S744A SHA-256 mismatch"

    c299 = check_s299r(p_299)
    c744 = check_s744a(p_744)

    max_diff = 0.0
    for cohort_key, chk in [("S299R_unseen_norway_13tags", c299), ("S744A_unseen_azores_2017", c744)]:
        for sub in ("strict_transit", "strict_transit_speed_matched", "all_bands", "bottom_layer"):
            p = pri[cohort_key][sub]
            c = chk[sub]
            assert c["n_units"] == p["n_units"], f"{cohort_key}.{sub} n_units mismatch"
            assert c["n_dives"] == p["n_dives"], f"{cohort_key}.{sub} n_dives mismatch"
            assert c["n_bands"] == p["n_bands"], f"{cohort_key}.{sub} n_bands mismatch"
            diff = abs(c["mean_delta"] - p["mean_delta"])
            max_diff = max(max_diff, diff)
            assert diff < 1e-9, f"{cohort_key}.{sub} diff {diff} >= 1e-9"

    print(f"INDEPENDENT_CHECK PASS (max_abs_diff={max_diff:.3e} < 1e-9 across all 8 checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
