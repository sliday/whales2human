#!/usr/bin/env python3
"""Three-ocean transfer test on Northern Norway male sperm whales
(S101B IsojunnoMiller_2018_btab.csv x S243C C_table_*.mat, 28 tags):
do buzz phases (ramp_up vs plateau vs terminal) match Dominica S590Z
and Azores sw17_196a?

Implements experiments/norway-buzz-phase-transfer/plan.md verbatim.
Never loads R objects; reads only primitive XDR vectors from S2648R for G2.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np
import scipy.io

SHA_ZIP1 = "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"
SHA_ZIP2 = "8570ec455897b00bd1295b0309d14320a253b2d0811f3d9b9708a76877c5a476"
SHA_ZIP3 = "dd62b9ca0150e62d8506d0577e5868fa3eeacadb4135265ca11557a28b17b9c4"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
SEED = 20261226
N_BOOT = 2000


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pf(val: str | None) -> float | None:
    if val is None or val in ("", "NA", "NaN"):
        return None
    try:
        x = float(val)
    except ValueError:
        return None
    return x if math.isfinite(x) else None


def segment_buzz(cl: np.ndarray, frac: float = 0.75) -> dict | None:
    if len(cl) < 6:
        return None
    ici = np.diff(cl)
    valid = ici > 0.0
    cl = np.r_[cl[0], cl[1:][valid]]
    ici = np.diff(cl)
    n = len(ici)
    if n < 5:
        return None
    med = np.empty(n, dtype=float)
    med[0] = float(np.median(ici[:3]))
    med[1] = float(np.median(ici[:4]))
    med[2 : n - 2] = np.median(np.lib.stride_tricks.sliding_window_view(ici, 5), axis=1)
    med[n - 2] = float(np.median(ici[n - 4 :]))
    med[n - 1] = float(np.median(ici[n - 3 :]))
    rate = 1.0 / med
    t_mid = 0.5 * (cl[:-1] + cl[1:])
    thr = frac * float(np.percentile(rate, 90))
    hi = np.flatnonzero(rate >= thr)
    if len(hi) == 0:
        return None
    t0, t1 = float(cl[0]), float(cl[-1])
    ps, pe = float(t_mid[hi[0]]), float(t_mid[hi[-1]])
    return {"ramp": ps - t0, "plat": pe - ps, "term": t1 - pe, "post_ramp": t1 - ps, "dur": t1 - t0}


def load_first_son(s2648r_path: Path) -> dict[str, float]:
    if sha256_file(s2648r_path) != SHA_S2648R:
        raise ValueError(f"SHA-256 mismatch for {s2648r_path.name}")
    base = 527381899
    with gzip.open(s2648r_path) as s:
        s.seek(base)
        blob = s.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", blob) == (0x313, 17)
    n_ev = 53567

    def rstr(pos: int, cnt: int) -> list[str]:
        out = []
        for _ in range(cnt):
            flag, sz = struct.unpack_from(">Ii", blob, pos)
            assert (flag & 255) == 9 and -1 <= sz < 65536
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
    for idx, tv, lb in zip(aids, at, alb):
        if lb == "SON" and math.isfinite(float(tv)):
            tg = atags[int(idx) - 1]
            if float(tv) < first_son[tg]:
                first_son[tg] = float(tv)
    return first_son


def load_rows(
    unpacked_dir: Path,
    first_son: dict[str, float],
    frac: float = 0.75,
) -> tuple[list[dict], dict]:
    btab_path = unpacked_dir / "IsojunnoMiller_2018_btab.csv"
    by_tag: dict[str, list[dict]] = defaultdict(list)
    with btab_path.open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ind = r.get("ind", "")
            if ind and ind != "NA":
                by_tag[ind].append(r)

    rows = []
    n_btab = n_seg_fail = n_missing = n_neg_pause = 0
    for tg in sorted(by_tag.keys()):
        mp = unpacked_dir / f"C_table_{tg}.mat"
        if not mp.exists():
            continue
        mat = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(mat["sfromtot"], dtype=float).ravel()
        st = np.sort(st[np.isfinite(st)])
        fs = first_son.get(tg, math.inf)
        for r in by_tag[tg]:
            n_btab += 1
            t0 = pf(r.get("sfromtot"))
            dur = pf(r.get("duration"))
            odba = pf(r.get("odba_rms"))
            vspd = pf(r.get("vspeed_mean"))
            pvar = pf(r.get("pitch_var"))
            hvar = pf(r.get("head_var"))
            dep = pf(r.get("depth_mean"))
            pause = pf(r.get("pausedurl"))
            if any(x is None for x in (t0, dur, odba, vspd, pvar, hvar, dep, pause)) or dur <= 0.0:
                n_missing += 1
                continue
            if pause < 0.0:
                n_neg_pause += 1
                continue
            t1 = t0 + dur + 0.01  # #150 10 ms end offset
            i0, i1 = np.searchsorted(st, [t0, t1])
            seg = segment_buzz(st[i0:i1], frac=frac)
            if seg is None:
                n_seg_fail += 1
                continue
            rows.append(
                {
                    "tag": tg,
                    "date": tg[:8],
                    "filt1": r.get("filtBool1") == "TRUE",
                    "buzztype": r.get("buzztype", "NA"),
                    "pre_son": t1 < fs,
                    "ramp": max(seg["ramp"], 0.0),
                    "plat": max(seg["plat"], 0.0),
                    "term": max(seg["term"], 0.0),
                    "post_ramp": max(seg["post_ramp"], 0.0),
                    "log_ramp": math.log(seg["ramp"]) if seg["ramp"] > 0.0 else None,
                    "log_post_ramp": math.log(seg["post_ramp"]) if seg["post_ramp"] > 0.0 else None,
                    "log_plat": math.log(seg["plat"]) if seg["plat"] > 0.0 else None,
                    "log_term": math.log(seg["term"]) if seg["term"] > 0.0 else None,
                    "log1p_ramp": math.log1p(max(seg["ramp"], 0.0)),
                    "log1p_post_ramp": math.log1p(max(seg["post_ramp"], 0.0)),
                    "log1p_plat": math.log1p(max(seg["plat"], 0.0)),
                    "log1p_term": math.log1p(max(seg["term"], 0.0)),
                    "depth": dep,
                    "log_pause": math.log1p(pause),
                    "abs_vspeed": abs(vspd),
                    "odba_rms": odba,
                    "pitch_var": pvar,
                    "head_var": hvar,
                }
            )
    stats = {
        "n_tags_matched": len({r["tag"] for r in rows}),
        "n_btab_rows": n_btab,
        "n_missing": n_missing,
        "n_neg_pause": n_neg_pause,
        "n_seg_fail": n_seg_fail,
        "n_complete_all": len(rows),
        "n_2phase_pos": sum(1 for r in rows if r["log_ramp"] is not None and r["log_post_ramp"] is not None),
        "n_3phase_pos": sum(
            1
            for r in rows
            if r["log_ramp"] is not None and r["log_plat"] is not None and r["log_term"] is not None
        ),
        "n_pre_son_all": sum(1 for r in rows if r["pre_son"]),
        "n_filt1_all": sum(1 for r in rows if r["filt1"]),
    }
    return rows, stats


def zscore_copy(rows: list[dict], cols: list[str]) -> list[dict]:
    out = [dict(r) for r in rows]
    for c in cols:
        a = np.array([r[c] for r in out], dtype=float)
        mu, sd = float(a.mean()), float(a.std(ddof=0))
        if sd <= 0.0:
            raise ValueError(f"Zero SD for {c}")
        for r in out:
            r[f"z_{c}"] = (r[c] - mu) / sd
    return out


def fe_ols_cluster_boot(
    rows: list[dict],
    y_col: str,
    x_cols: list[str],
    rng: np.random.Generator,
    boot_col: str = "tag",
    diff_pair: tuple[str, str] | None = None,
) -> dict:
    by_t: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_t[r["tag"]].append(r)

    y_parts, x_parts = [], []
    by_b: dict[str, tuple[list[np.ndarray], list[np.ndarray]]] = defaultdict(lambda: ([], []))
    n_obs = 0
    for tk in sorted(by_t.keys()):
        ds = by_t[tk]
        if len(ds) < 2:
            continue
        yv = np.array([r[y_col] for r in ds], dtype=float)
        xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
        yc = yv - yv.mean()
        xc = xv - xv.mean(axis=0)
        y_parts.append(yc)
        x_parts.append(xc)
        n_obs += len(ds)
        bk = ds[0][boot_col]
        by_b[bk][0].append(yc)
        by_b[bk][1].append(xc)

    beta, *_ = np.linalg.lstsq(np.vstack(x_parts), np.concatenate(y_parts), rcond=None)
    bkeys = sorted(by_b.keys())
    n_cl = len(bkeys)
    p = len(x_cols)
    xtx_all = np.empty((n_cl, p, p), dtype=float)
    xty_all = np.empty((n_cl, p), dtype=float)
    for i, bk in enumerate(bkeys):
        yb = np.concatenate(by_b[bk][0])
        xb = np.vstack(by_b[bk][1])
        xtx_all[i] = xb.T @ xb
        xty_all[i] = xb.T @ yb

    boots = []
    for _ in range(N_BOOT):
        pick = rng.integers(0, n_cl, size=n_cl)
        wt = np.bincount(pick, minlength=n_cl).astype(float)
        try:
            bb = np.linalg.solve(np.tensordot(wt, xtx_all, axes=(0, 0)), wt @ xty_all)
        except np.linalg.LinAlgError:
            continue
        if np.all(np.isfinite(bb)):
            boots.append(bb)
    arr = np.asarray(boots, dtype=float)

    coefs = {}
    for j, c in enumerate(x_cols):
        lo, hi = np.percentile(arr[:, j], [2.5, 97.5])
        coefs[c] = {
            "est": float(beta[j]),
            "ci95": [float(lo), float(hi)],
            "boot_p": float(2.0 * min(np.mean(arr[:, j] <= 0.0), np.mean(arr[:, j] >= 0.0))),
        }

    out = {"n_obs": int(n_obs), "n_tags": int(len(y_parts)), "n_boot_clusters": int(n_cl), "coefs": coefs}
    if diff_pair is not None:
        ia, ib = x_cols.index(diff_pair[0]), x_cols.index(diff_pair[1])
        d_boot = arr[:, ia] - arr[:, ib]
        lo, hi = np.percentile(d_boot, [2.5, 97.5])
        out["diff"] = {
            "label": f"{diff_pair[0]} - {diff_pair[1]}",
            "est": float(beta[ia] - beta[ib]),
            "ci95": [float(lo), float(hi)],
            "boot_p": float(2.0 * min(np.mean(d_boot <= 0.0), np.mean(d_boot >= 0.0))),
        }
    return out


def loto_diff_range(rows: list[dict], y_col: str, x_cols: list[str], diff_pair: tuple[str, str]) -> list[float]:
    tags = sorted({r["tag"] for r in rows})
    ia, ib = x_cols.index(diff_pair[0]), x_cols.index(diff_pair[1])
    vals = []
    for drop_t in tags:
        by_t: dict[str, list[dict]] = defaultdict(list)
        for r in rows:
            if r["tag"] != drop_t:
                by_t[r["tag"]].append(r)
        ys, xs = [], []
        for ds in by_t.values():
            if len(ds) < 2:
                continue
            yv = np.array([r[y_col] for r in ds], dtype=float)
            xv = np.column_stack([np.array([r[c] for r in ds], dtype=float) for c in x_cols])
            ys.append(yv - yv.mean())
            xs.append(xv - xv.mean(axis=0))
        b, *_ = np.linalg.lstsq(np.vstack(xs), np.concatenate(ys), rcond=None)
        vals.append(float(b[ia] - b[ib]))
    return [min(vals), max(vals)]


def verdicts(t1: dict, t3: dict) -> tuple[str, str]:
    d1 = t1["diff"]
    if d1["est"] < 0.0 and d1["ci95"][1] < 0.0 and d1["boot_p"] < 0.05:
        v1 = "TRANSFERRED_TO_NORWAY"
    elif d1["est"] < 0.0:
        v1 = "SAME_SIGN_UNDERPOWERED"
    else:
        v1 = "NOT_TRANSFERRED"

    pl = t3["coefs"]["z_log_plat"]["est"]
    te = t3["coefs"]["z_log_term"]["est"]
    d3 = t3["diff"]
    if pl > 0.0 and te < 0.0 and d3["est"] < 0.0 and d3["ci95"][1] < 0.0:
        v3 = "PAUSED_REPLICATED"
    else:
        v3 = "PAUSED_NOT_REPLICATED"
    return v1, v3


def run_suite(raw_rows: list[dict], rng: np.random.Generator, boot_col: str = "tag") -> dict:
    r2_in = [r for r in raw_rows if r["log_ramp"] is not None and r["log_post_ramp"] is not None]
    r3_in = [r for r in r2_in if r["log_plat"] is not None and r["log_term"] is not None]
    r2 = zscore_copy(r2_in, ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    r3 = zscore_copy(r3_in, ["log_ramp", "log_plat", "log_term", "depth", "log_pause"])

    x2 = ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"]
    x3 = ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth", "z_log_pause"]
    x3_np = ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth"]
    d2 = ("z_log_post_ramp", "z_log_ramp")
    d3 = ("z_log_term", "z_log_plat")

    t1 = fe_ols_cluster_boot(r2, "abs_vspeed", x2, rng, boot_col, d2)
    t2 = {
        y: fe_ols_cluster_boot(r2, y, x2, rng, boot_col, d2)
        for y in ("odba_rms", "pitch_var", "head_var")
    }
    t3 = fe_ols_cluster_boot(r3, "log_pause", x3_np, rng, boot_col, d3)
    t3_kin = {
        y: fe_ols_cluster_boot(r3, y, x3, rng, boot_col)
        for y in ("abs_vspeed", "odba_rms", "pitch_var", "head_var")
    }
    return {
        "corrs": {
            "ramp_vs_post_ramp": float(np.corrcoef([r["ramp"] for r in r2_in], [r["post_ramp"] for r in r2_in])[0, 1]),
            "plat_vs_term": float(np.corrcoef([r["plat"] for r in r3_in], [r["term"] for r in r3_in])[0, 1]),
        },
        "test1_abs_vspeed": t1,
        "test2_maneuver": t2,
        "test3_log_pause_3phase": t3,
        "test3_kinematics_3phase": t3_kin,
        "lodo_t1_diff": loto_diff_range(r2, "abs_vspeed", x2, d2),
        "lodo_t3_diff": loto_diff_range(r3, "log_pause", x3_np, d3),
    }


def run_all(zips_dir: Path, s2648r_path: Path) -> dict:
    assert sha256_file(zips_dir / "Data_Sheet_1.ZIP") == SHA_ZIP1
    assert sha256_file(zips_dir / "data_sheet_2.zip") == SHA_ZIP2
    assert sha256_file(zips_dir / "data_sheet_3.zip") == SHA_ZIP3
    unpacked = zips_dir / "unpacked"
    first_son = load_first_son(s2648r_path)
    rng = np.random.default_rng(SEED)

    rows_075, stats_075 = load_rows(unpacked, first_son, frac=0.75)
    primary = run_suite(rows_075, rng, boot_col="tag")
    v1, v3 = verdicts(primary["test1_abs_vspeed"], primary["test3_log_pause_3phase"])

    # G1: filtBool1 == TRUE and by buzztype
    g1_filt = run_suite([r for r in rows_075 if r["filt1"]], rng)
    g1_types = {}
    for bt in ("shallow-sparse", "mid-active", "deep", "deep-descent"):
        sub = [r for r in rows_075 if r["filt1"] and r["buzztype"] == bt]
        r2_s = [r for r in sub if r["log_ramp"] is not None and r["log_post_ramp"] is not None]
        r3_s = [r for r in r2_s if r["log_plat"] is not None and r["log_term"] is not None]
        r2z = zscore_copy(r2_s, ["log_ramp", "log_post_ramp", "depth", "log_pause"])
        r3z = zscore_copy(r3_s, ["log_ramp", "log_plat", "log_term", "depth", "log_pause"])
        g1_types[bt] = {
            "t1": fe_ols_cluster_boot(r2z, "abs_vspeed", ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"], rng, "tag", ("z_log_post_ramp", "z_log_ramp")),
            "t3": fe_ols_cluster_boot(r3z, "log_pause", ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth"], rng, "tag", ("z_log_term", "z_log_plat")),
        }

    # G2: strictly pre-SON undisturbed
    g2_preson = run_suite([r for r in rows_075 if r["pre_son"]], rng)

    # G3: 0.65 and 0.85 click-rate cutoffs
    rows_065, stats_065 = load_rows(unpacked, first_son, frac=0.65)
    rows_085, stats_085 = load_rows(unpacked, first_son, frac=0.85)
    g3_065 = run_suite(rows_065, rng)
    g3_085 = run_suite(rows_085, rng)

    # G4: date-clustered (tg[:8])
    g4_date = run_suite(rows_075, rng, boot_col="date")

    # G5: unadjusted & log1p zero-edge retention
    r2_in = [r for r in rows_075 if r["log_ramp"] is not None and r["log_post_ramp"] is not None]
    r2_unadj = zscore_copy(r2_in, ["log_ramp", "log_post_ramp"])
    r_all_z = zscore_copy(rows_075, ["log1p_ramp", "log1p_post_ramp", "log1p_plat", "log1p_term", "depth", "log_pause"])
    g5 = {
        "unadj_abs_vspeed": fe_ols_cluster_boot(r2_unadj, "abs_vspeed", ["z_log_ramp", "z_log_post_ramp"], rng, "tag", ("z_log_post_ramp", "z_log_ramp")),
        "log1p_abs_vspeed": fe_ols_cluster_boot(r_all_z, "abs_vspeed", ["z_log1p_ramp", "z_log1p_post_ramp", "z_depth", "z_log_pause"], rng, "tag", ("z_log1p_post_ramp", "z_log1p_ramp")),
        "log1p_log_pause_3phase": fe_ols_cluster_boot(r_all_z, "log_pause", ["z_log1p_ramp", "z_log1p_plat", "z_log1p_term", "z_depth"], rng, "tag", ("z_log1p_term", "z_log1p_plat")),
    }

    return {
        "verdict_primary": v1,
        "verdict_pause": v3,
        "checksums": {
            "Data_Sheet_1.ZIP": SHA_ZIP1,
            "data_sheet_2.zip": SHA_ZIP2,
            "data_sheet_3.zip": SHA_ZIP3,
            "experiment_clean.RData": SHA_S2648R,
        },
        "stats_075": stats_075,
        "primary_075": primary,
        "g1_filt1": {"t1": g1_filt["test1_abs_vspeed"], "t2": g1_filt["test2_maneuver"], "t3": g1_filt["test3_log_pause_3phase"]},
        "g1_by_buzztype": g1_types,
        "g2_preson": {"t1": g2_preson["test1_abs_vspeed"], "t2": g2_preson["test2_maneuver"], "t3": g2_preson["test3_log_pause_3phase"]},
        "g3_065": {"stats": stats_065, "t1": g3_065["test1_abs_vspeed"], "t3": g3_065["test3_log_pause_3phase"]},
        "g3_085": {"stats": stats_085, "t1": g3_085["test1_abs_vspeed"], "t3": g3_085["test3_log_pause_3phase"]},
        "g4_date_clustered": {"t1": g4_date["test1_abs_vspeed"], "t3": g4_date["test3_log_pause_3phase"]},
        "g5_sensitivities": g5,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s243c-dir", required=True, type=Path)
    ap.add_argument("--s2648r", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    args = ap.parse_args()
    res = run_all(args.s243c_dir, args.s2648r)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    t1 = res["primary_075"]["test1_abs_vspeed"]
    t3 = res["primary_075"]["test3_log_pause_3phase"]
    print(f"VERDICT_PRIMARY: {res['verdict_primary']} | VERDICT_PAUSE: {res['verdict_pause']}")
    print(
        f"Test 1 abs_vspeed ({t1['n_obs']}b/{t1['n_tags']}t): "
        f"ramp={t1['coefs']['z_log_ramp']['est']:+.4f} "
        f"post={t1['coefs']['z_log_post_ramp']['est']:+.4f} "
        f"diff={t1['diff']['est']:+.4f} [{t1['diff']['ci95'][0]:+.4f}, {t1['diff']['ci95'][1]:+.4f}] p={t1['diff']['boot_p']:.4f}"
    )
    for k, v in res["primary_075"]["test2_maneuver"].items():
        print(
            f"Test 2 {k}: ramp={v['coefs']['z_log_ramp']['est']:+.4f} "
            f"post={v['coefs']['z_log_post_ramp']['est']:+.4f} "
            f"diff={v['diff']['est']:+.4f} [{v['diff']['ci95'][0]:+.4f}, {v['diff']['ci95'][1]:+.4f}] p={v['diff']['boot_p']:.4f}"
        )
    print(
        f"Test 3 log_pause 3-phase ({t3['n_obs']}b/{t3['n_tags']}t): "
        f"plat={t3['coefs']['z_log_plat']['est']:+.4f} "
        f"term={t3['coefs']['z_log_term']['est']:+.4f} "
        f"diff(t-p)={t3['diff']['est']:+.4f} [{t3['diff']['ci95'][0]:+.4f}, {t3['diff']['ci95'][1]:+.4f}] p={t3['diff']['boot_p']:.4f}"
    )


if __name__ == "__main__":
    main()
