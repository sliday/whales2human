#!/usr/bin/env python3
"""Zero-import independent verifier for Project CETI 2024 carryover, ramp, depth & path test."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import sys

import numpy as np

EXP_SHA = "1092f1b5675224e77d856a7d792e79bb1123b18736805dc034972a4c23945d27"


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def pf(s: str) -> float | None:
    if s in ("", "NA", "NaN", "nan", "Inf", "-Inf"):
        return None
    x = float(s)
    return x if math.isfinite(x) else None


def wls(X: np.ndarray, y: np.ndarray, w: np.ndarray, g: np.ndarray | None) -> np.ndarray:
    if g is None:
        Xd = np.column_stack([np.ones(X.shape[0]), X])
        sw = np.sqrt(w)
        b, _, _, _ = np.linalg.lstsq(Xd * sw[:, None], y * sw, rcond=None)
        return b[1:]
    Xc = X.copy()
    yc = y.copy()
    for gi in np.unique(g):
        m = g == gi
        wg = w[m]
        ws = float(np.sum(wg))
        Xc[m] -= np.sum(Xc[m] * wg[:, None], axis=0) / ws
        yc[m] -= float(np.sum(yc[m] * wg)) / ws
    sw = np.sqrt(w)
    b, _, _, _ = np.linalg.lstsq(Xc * sw[:, None], yc * sw, rcond=None)
    return b


def unit_w(units: list[str]) -> np.ndarray:
    cnt: dict[str, int] = {}
    for u in units:
        cnt[u] = cnt.get(u, 0) + 1
    return np.array([1.0 / cnt[u] for u in units], dtype=np.float64)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ceti-csv", required=True)
    ap.add_argument("--results", required=True)
    args = ap.parse_args()

    got_sha = sha256_of(args.ceti_csv)
    assert got_sha == EXP_SHA, f"sha mismatch: {got_sha}"
    res = json.load(open(args.results, encoding="utf-8"))

    raw = list(csv.DictReader(open(args.ceti_csv, encoding="utf-8")))
    idx = {(r["dive_id"], int(r["buzz_order_in_dive"])): r for r in raw}

    all_r = []
    for r in raw:
        dur, ramp, pause, ttnb, mr, xr = (pf(r[k]) for k in ("buzz_duration_s", "ramp_up_duration_s", "post_buzz_pause_s", "time_to_next_buzz_s", "median_click_rate_hz", "max_click_rate_hz"))
        if None in (dur, ramp, pause, ttnb, mr, xr):
            continue
        assert dur is not None and ramp is not None and pause is not None and ttnb is not None and mr is not None and xr is not None
        if dur <= 0 or ramp < 0 or pause <= 0 or ttnb <= pause or dur < ramp:
            continue
        nxt = idx.get((r["dive_id"], int(r["buzz_order_in_dive"]) + 1))
        dn = pf(nxt["buzz_duration_s"]) if nxt else None
        dep = pf(r["depth_mean_m"])
        pm = pf(r["path_to_next_buzz_m"])
        all_r.append({
            "u": r["unit_id"], "d": r["dive_id"],
            "kin": (r["has_kinematics"] == "True") and (dep is not None),
            "path": (r["has_kinematics"] == "True") and (dep is not None) and (pm is not None) and (pm > 0),
            "l1r": math.log1p(ramp), "l1pr": math.log1p(dur - ramp),
            "dep": dep, "lmr": math.log(mr), "lxr": math.log(xr),
            "ld": math.log(dur), "ldn": math.log(dn) if (dn and dn > 0) else None,
            "lp": math.log(pause), "ls": math.log(ttnb - pause),
            "lpath": math.log(pm) if (pm and pm > 0) else None,
        })

    co = [x for x in all_r if x["ldn"] is not None]
    lk = np.array([x["ld"] for x in co])
    ln = np.array([x["ldn"] for x in co])
    zk = (lk - lk.mean()) / lk.std()
    zn = (ln - ln.mean()) / ln.std()
    X_co = np.column_stack([zk, [x["lmr"] for x in co], [x["lxr"] for x in co]])
    w_co = unit_w([x["u"] for x in co])
    du_map = {d: i for i, d in enumerate(sorted({x["d"] for x in co}))}
    g_co_d = np.array([du_map[x["d"]] for x in co])
    b_co_p = wls(X_co, zn, w_co, None)
    b_co_d = wls(X_co, zn, w_co, g_co_d)

    kin = [x for x in all_r if x["kin"]]
    X_k = np.array([[x["l1r"], x["l1pr"], x["dep"], x["lmr"], x["lxr"]] for x in kin])
    w_k = unit_w([x["u"] for x in kin])
    dk_map = {d: i for i, d in enumerate(sorted({x["d"] for x in kin}))}
    g_k_d = np.array([dk_map[x["d"]] for x in kin])
    b_ks = wls(X_k, np.array([x["ls"] for x in kin]), w_k, g_k_d)
    b_kp = wls(X_k, np.array([x["lp"] for x in kin]), w_k, g_k_d)

    pth = [x for x in all_r if x["path"]]
    X_p = np.array([[x["l1r"], x["l1pr"], x["dep"], x["lmr"], x["lxr"]] for x in pth])
    w_p = unit_w([x["u"] for x in pth])
    dp_map = {d: i for i, d in enumerate(sorted({x["d"] for x in pth}))}
    g_p_d = np.array([dp_map[x["d"]] for x in pth])
    b_pl = wls(X_p, np.array([x["lpath"] for x in pth]), w_p, g_p_d)

    checks = [
        ("ok_all", float(len(all_r)), float(res["counts"]["ok_all"])),
        ("ok_kin", float(len(kin)), float(res["counts"]["ok_kin"])),
        ("ok_path", float(len(pth)), float(res["counts"]["ok_path"])),
        ("co_pooled_z", float(b_co_p[0]), float(res["primary"]["carryover_pooled"]["coefs"]["z_log_dur_k"]["beta"])),
        ("co_dive_fe_z", float(b_co_d[0]), float(res["primary"]["carryover_dive_fe"]["coefs"]["z_log_dur_k"]["beta"])),
        ("kin_search_ramp", float(b_ks[0]), float(res["primary"]["kin_search_dive_fe"]["coefs"]["log1p_ramp"]["beta"])),
        ("kin_pause_ramp", float(b_kp[0]), float(res["primary"]["kin_pause_dive_fe"]["coefs"]["log1p_ramp"]["beta"])),
        ("kin_search_depth", float(b_ks[2]), float(res["primary"]["kin_search_dive_fe"]["coefs"]["depth_mean_m"]["beta"])),
        ("kin_pause_post_ramp", float(b_kp[1]), float(res["primary"]["kin_pause_dive_fe"]["coefs"]["log1p_post_ramp"]["beta"])),
        ("path_dive_fe_depth", float(b_pl[2]), float(res["path_decomposition"]["PATH_DIVE_FE_log_path"]["coefs"]["depth_mean_m"]["beta"])),
    ]

    max_diff = 0.0
    for name, got, want in checks:
        d = abs(got - want)
        max_diff = max(max_diff, d)
        ok = d < 1e-12
        print(f"[{'OK' if ok else 'FAIL'}] {name:22s} got={got:+.12f} want={want:+.12f} diff={d:.3e}")
        if not ok:
            sys.exit(1)
    print(f"CHECK {len(checks)}/{len(checks)} MAX ABS DIFF: {max_diff:.3e}")


if __name__ == "__main__":
    main()
