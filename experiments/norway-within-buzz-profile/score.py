#!/usr/bin/env python3
"""Within-buzz vertical speed, tortuosity, and click source-level profiles
across 28 Northern Norway male tags (S101B btab+ltab x S243C C_table_*.mat).

Resolves whether signed vspeed_mean cancellation attenuated Iteration 46's
Test 1, and compares ramp_up vs plateau vs terminal strictly within the same
buzz (zero across-buzz confounding).

Implements experiments/norway-within-buzz-profile/plan.md verbatim.
Never loads R objects; reads only primitive XDR SON timestamps from S2648R.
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
N_FLIPS = 10000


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
    return {
        "t0": t0,
        "t1": t1,
        "ps": ps,
        "pe": pe,
        "ramp": ps - t0,
        "plat": pe - ps,
        "term": t1 - pe,
        "post_ramp": t1 - ps,
    }


def assign_phase(t: float, ps: float, pe: float) -> str:
    if t < ps:
        return "ramp"
    if t <= pe:
        return "plat"
    return "term"


def compute_ltab_metrics(
    lt_t: np.ndarray,
    lt_dur: np.ndarray,
    lt_dep: np.ndarray,
    lt_pp: np.ndarray,
    lt_sel: np.ndarray,
    ps: float,
    pe: float,
) -> dict | None:
    if len(lt_t) < 3:
        return None
    dt = np.diff(lt_t)
    dz = np.diff(lt_dep)
    ok = (dt >= 0.1) & (dt <= 2.0) & np.isfinite(dz)
    if int(ok.sum()) < 2:
        return None
    abs_dz = np.abs(dz[ok])
    vz = abs_dz / dt[ok]
    t_iv = 0.5 * (lt_t[:-1][ok] + lt_t[1:][ok])
    sum_abs = float(abs_dz.sum())
    tort = (1.0 - abs(float(lt_dep[-1] - lt_dep[0])) / sum_abs) if sum_abs > 0.0 else None

    vz_p_r = vz[t_iv < ps]
    vz_p_p = vz[(t_iv >= ps) & (t_iv <= pe)]
    vz_p_t = vz[t_iv > pe]
    vm = {
        "ramp": float(vz_p_r.mean()) if len(vz_p_r) else None,
        "plat": float(vz_p_p.mean()) if len(vz_p_p) else None,
        "term": float(vz_p_t.mean()) if len(vz_p_t) else None,
    }

    tm_b = lt_t + 0.5 * lt_dur
    m_r = tm_b < ps
    m_p = (tm_b >= ps) & (tm_b <= pe)
    m_t = tm_b > pe
    ok_pp = np.isfinite(lt_pp)
    ok_sl = np.isfinite(lt_sel)

    def _mask_mean(arr: np.ndarray, mask: np.ndarray) -> float | None:
        sub = arr[mask]
        return float(sub.mean()) if len(sub) else None

    def diff(a: float | None, b: float | None) -> float | None:
        return (a - b) if (a is not None and b is not None) else None

    pm = {
        "ramp": _mask_mean(lt_pp, m_r & ok_pp),
        "plat": _mask_mean(lt_pp, m_p & ok_pp),
        "term": _mask_mean(lt_pp, m_t & ok_pp),
    }
    sm = {
        "ramp": _mask_mean(lt_sel, m_r & ok_sl),
        "plat": _mask_mean(lt_sel, m_p & ok_sl),
        "term": _mask_mean(lt_sel, m_t & ok_sl),
    }
    return {
        "mean_abs_vz": float(vz.mean()),
        "v_tortuosity": tort,
        "vz_pr": diff(vm["plat"], vm["ramp"]),
        "vz_tp": diff(vm["term"], vm["plat"]),
        "pp_lt_pr": diff(pm["plat"], pm["ramp"]),
        "pp_lt_tp": diff(pm["term"], pm["plat"]),
        "sel_pr": diff(sm["plat"], sm["ramp"]),
        "sel_tp": diff(sm["term"], sm["plat"]),
    }


def unclipped_ppeak_diffs(
    cl_t: np.ndarray,
    cl_pp: np.ndarray,
    cl_clip: np.ndarray,
    ps: float,
    pe: float,
) -> tuple[float | None, float | None]:
    ok = (cl_clip == 0) & np.isfinite(cl_pp)
    if not np.any(ok):
        return None, None
    tc = cl_t[ok]
    pc = cl_pp[ok]
    br = pc[tc < ps]
    bp = pc[(tc >= ps) & (tc <= pe)]
    bt = pc[tc > pe]
    mr = float(np.median(br)) if len(br) else None
    mp = float(np.median(bp)) if len(bp) else None
    mt = float(np.median(bt)) if len(bt) else None
    pr = (mp - mr) if (mp is not None and mr is not None) else None
    tp = (mt - mp) if (mt is not None and mp is not None) else None
    return pr, tp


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
    fs = {tg: math.inf for tg in atags}
    for idx, tv, lb in zip(aids, at, alb):
        if lb == "SON" and math.isfinite(float(tv)):
            tg = atags[int(idx) - 1]
            if float(tv) < fs[tg]:
                fs[tg] = float(tv)
    return fs


def load_rows_multi(
    unpacked_dir: Path, first_son: dict[str, float], fracs: tuple[float, ...]
) -> tuple[dict[float, list[dict]], dict[float, dict]]:
    btab_by_t: dict[str, list[dict]] = defaultdict(list)
    with (unpacked_dir / "IsojunnoMiller_2018_btab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ind = r.get("ind", "")
            if ind and ind != "NA":
                btab_by_t[ind].append(r)

    ltab_by_t: dict[str, list[tuple[float, float, float, float, float]]] = defaultdict(list)
    with (unpacked_dir / "IsojunnoMiller_2018_ltab.csv").open("r", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ind = r.get("ind", "")
            t0 = pf(r.get("sfromtot"))
            du = pf(r.get("duration"))
            dp = pf(r.get("depth"))
            if not ind or ind == "NA" or t0 is None or du is None or dp is None:
                continue
            pp = pf(r.get("ppeak.max"))
            sl = pf(r.get("sel"))
            ltab_by_t[ind].append(
                (t0, du, dp, pp if pp is not None else math.nan, sl if sl is not None else math.nan)
            )

    rows_by_f: dict[float, list[dict]] = {fr: [] for fr in fracs}
    n_btab = {fr: 0 for fr in fracs}
    n_seg_fail = {fr: 0 for fr in fracs}
    n_ltab_fail = {fr: 0 for fr in fracs}
    n_missing = {fr: 0 for fr in fracs}
    for tg in sorted(btab_by_t.keys()):
        mp = unpacked_dir / f"C_table_{tg}.mat"
        if not mp.exists() or tg not in ltab_by_t:
            continue
        mat = scipy.io.loadmat(str(mp), simplify_cells=True)
        st = np.asarray(mat["sfromtot"], dtype=float).ravel()
        pp_c = np.asarray(mat["ppeak"], dtype=float).ravel()
        cl_c = np.asarray(mat["clipped"], dtype=np.int64).ravel()
        ok_c = np.isfinite(st)
        st, pp_c, cl_c = st[ok_c], pp_c[ok_c], cl_c[ok_c]
        ord_c = np.argsort(st, kind="stable")
        st, pp_c, cl_c = st[ord_c], pp_c[ord_c], cl_c[ord_c]

        la = np.asarray(ltab_by_t[tg], dtype=float)
        la = la[la[:, 0].argsort(kind="stable")]
        lt_t_all = la[:, 0]
        fs = first_son.get(tg, math.inf)

        for r in btab_by_t[tg]:
            t0 = pf(r.get("sfromtot"))
            dur = pf(r.get("duration"))
            dep = pf(r.get("depth_mean"))
            pause = pf(r.get("pausedurl"))
            if any(x is None for x in (t0, dur, dep, pause)) or dur <= 0.0 or pause < 0.0:
                for fr in fracs:
                    n_btab[fr] += 1
                    n_missing[fr] += 1
                continue
            t1 = t0 + dur + 0.01
            i0, i1 = np.searchsorted(st, [t0, t1])
            l0, l1 = np.searchsorted(lt_t_all, [t0 - 0.01, t1])
            cl_sub = st[i0:i1]
            pp_sub = pp_c[i0:i1]
            cc_sub = cl_c[i0:i1]
            lt_sub = la[l0:l1]
            for fr in fracs:
                n_btab[fr] += 1
                seg = segment_buzz(cl_sub, frac=fr)
                if seg is None:
                    n_seg_fail[fr] += 1
                    continue
                lm = compute_ltab_metrics(
                    lt_sub[:, 0], lt_sub[:, 1], lt_sub[:, 2], lt_sub[:, 3], lt_sub[:, 4], seg["ps"], seg["pe"]
                )
                if lm is None:
                    n_ltab_fail[fr] += 1
                    continue
                up_pr, up_tp = unclipped_ppeak_diffs(cl_sub, pp_sub, cc_sub, seg["ps"], seg["pe"])
                rows_by_f[fr].append(
                    {
                        "tag": tg,
                        "date": tg[:8],
                        "filt1": r.get("filtBool1") == "TRUE",
                        "buzztype": r.get("buzztype", "NA"),
                        "pre_son": t1 < fs,
                        "log_ramp": math.log(seg["ramp"]) if seg["ramp"] > 0.0 else None,
                        "log_post_ramp": math.log(seg["post_ramp"]) if seg["post_ramp"] > 0.0 else None,
                        "log_plat": math.log(seg["plat"]) if seg["plat"] > 0.0 else None,
                        "log_term": math.log(seg["term"]) if seg["term"] > 0.0 else None,
                        "depth": dep,
                        "log_pause": math.log1p(pause),
                        "pp_un_pr": up_pr,
                        "pp_un_tp": up_tp,
                        **lm,
                    }
                )
    stats_by_f = {
        fr: {
            "n_tags": len({r["tag"] for r in rows_by_f[fr]}),
            "n_btab": n_btab[fr],
            "n_missing": n_missing[fr],
            "n_seg_fail": n_seg_fail[fr],
            "n_ltab_fail": n_ltab_fail[fr],
            "n_kept": len(rows_by_f[fr]),
            "n_pre_son": sum(1 for r in rows_by_f[fr] if r["pre_son"]),
            "n_filt1": sum(1 for r in rows_by_f[fr] if r["filt1"]),
        }
        for fr in fracs
    }
    return rows_by_f, stats_by_f


def load_rows(unpacked_dir: Path, first_son: dict[str, float], frac: float = 0.75) -> tuple[list[dict], dict]:
    rb, sb = load_rows_multi(unpacked_dir, first_son, (frac,))
    return rb[frac], sb[frac]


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
    valid = [r for r in rows if r.get(y_col) is not None and all(r.get(c) is not None for c in x_cols)]
    by_t: dict[str, list[dict]] = defaultdict(list)
    for r in valid:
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


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator) -> float:
    n = len(vals)
    if n == 0:
        return math.nan
    obs = abs(float(np.mean(vals)))
    if n <= 16:
        idx = np.arange(1 << n, dtype=np.uint32)[:, None]
        signs = np.where((idx >> np.arange(n, dtype=np.uint32)) & 1, 1.0, -1.0)
        return float(np.mean(np.abs(signs @ vals) / n >= obs - 1e-15))
    signs = rng.choice((-1.0, 1.0), size=(N_FLIPS, n))
    return float((np.sum(np.abs(signs @ vals) / n >= obs - 1e-15) + 1) / (N_FLIPS + 1))


def summarize_paired_by_tag(rows: list[dict], col: str, rng: np.random.Generator) -> dict:
    by_t: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        v = r.get(col)
        if v is not None and math.isfinite(float(v)):
            by_t[r["tag"]].append(float(v))
    if not by_t:
        return {"n_tags": 0, "n_buzzes": 0}
    tag_means = {tg: float(np.mean(vs)) for tg, vs in sorted(by_t.items())}
    vals = np.array([tag_means[k] for k in sorted(tag_means)], dtype=float)
    boot = rng.choice(vals, size=(N_BOOT, len(vals)), replace=True).mean(axis=1)
    lo, hi = np.percentile(boot, [2.5, 97.5])

    by_d: dict[str, list[float]] = defaultdict(list)
    for tg, mv in tag_means.items():
        by_d[tg[:8]].append(mv)
    dvals = np.array([float(np.mean(by_d[dk])) for dk in sorted(by_d)], dtype=float)
    dboot = rng.choice(dvals, size=(N_BOOT, len(dvals)), replace=True).mean(axis=1)
    dlo, dhi = np.percentile(dboot, [2.5, 97.5])

    return {
        "n_tags": int(len(vals)),
        "n_dates": int(len(dvals)),
        "n_buzzes": int(sum(len(vs) for vs in by_t.values())),
        "mean": float(vals.mean()),
        "median": float(np.median(vals)),
        "pos": int(np.sum(vals > 0.0)),
        "neg": int(np.sum(vals < 0.0)),
        "ci95": [float(lo), float(hi)],
        "p_tag": sign_flip_p(vals, rng),
        "date_mean": float(dvals.mean()),
        "date_ci95": [float(dlo), float(dhi)],
        "p_date": sign_flip_p(dvals, rng),
    }


def loto_fe_diff(rows: list[dict], y_col: str, x_cols: list[str], diff_pair: tuple[str, str]) -> list[float]:
    valid = [r for r in rows if r.get(y_col) is not None and all(r.get(c) is not None for c in x_cols)]
    tags = sorted({r["tag"] for r in valid})
    ia, ib = x_cols.index(diff_pair[0]), x_cols.index(diff_pair[1])
    vals = []
    for drop_t in tags:
        by_t: dict[str, list[dict]] = defaultdict(list)
        for r in valid:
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


def compute_verdicts(t1a: dict, t1b: dict, vz_pr: dict) -> tuple[str, str]:
    a_ok = t1a["diff"]["est"] < 0.0 and t1a["diff"]["ci95"][1] < 0.0 and t1a["diff"]["boot_p"] < 0.05
    b_ok = t1b["diff"]["est"] > 0.0 and t1b["diff"]["ci95"][0] > 0.0
    if a_ok and b_ok:
        vc = "CANCELLATION_CONFIRMED"
    elif a_ok:
        vc = "SPEED_REVERSAL_CONFIRMED_NO_TORTUOSITY"
    else:
        vc = "NOT_CONFIRMED"

    if vz_pr["p_tag"] <= 0.01 and vz_pr["p_date"] <= 0.05:
        vw = "WITHIN_BUZZ_BRAKING_CONFIRMED" if vz_pr["mean"] < 0.0 else "WITHIN_BUZZ_ACCEL_CONFIRMED"
    else:
        vw = "MIXED_OR_FLAT"
    return vc, vw


def run_all(zips_dir: Path, s2648r_path: Path) -> dict:
    assert sha256_file(zips_dir / "Data_Sheet_1.ZIP") == SHA_ZIP1
    assert sha256_file(zips_dir / "data_sheet_2.zip") == SHA_ZIP2
    assert sha256_file(zips_dir / "data_sheet_3.zip") == SHA_ZIP3
    unpacked = zips_dir / "unpacked"
    first_son = load_first_son(s2648r_path)
    rng = np.random.default_rng(SEED)

    rows_by_f, stats_by_f = load_rows_multi(unpacked, first_son, (0.75, 0.65, 0.85))
    rows_075, stats_075 = rows_by_f[0.75], stats_by_f[0.75]
    r2_in = [r for r in rows_075 if r["log_ramp"] is not None and r["log_post_ramp"] is not None]
    r2 = zscore_copy(r2_in, ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    x2 = ["z_log_ramp", "z_log_post_ramp", "z_depth", "z_log_pause"]
    d2 = ("z_log_post_ramp", "z_log_ramp")

    t1a = fe_ols_cluster_boot(r2, "mean_abs_vz", x2, rng, "tag", d2)
    t1b = fe_ols_cluster_boot(r2, "v_tortuosity", x2, rng, "tag", d2)

    p2_cols = ("vz_pr", "vz_tp", "pp_lt_pr", "pp_lt_tp", "sel_pr", "sel_tp", "pp_un_pr", "pp_un_tp")
    part2 = {c: summarize_paired_by_tag(rows_075, c, rng) for c in p2_cols}
    vc, vw = compute_verdicts(t1a, t1b, part2["vz_pr"])

    # G1: pre-SON undisturbed
    r2_pre = zscore_copy([r for r in r2_in if r["pre_son"]], ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    g1_pre = {
        "t1a": fe_ols_cluster_boot(r2_pre, "mean_abs_vz", x2, rng, "tag", d2),
        "t1b": fe_ols_cluster_boot(r2_pre, "v_tortuosity", x2, rng, "tag", d2),
        "part2": {c: summarize_paired_by_tag([r for r in rows_075 if r["pre_son"]], c, rng) for c in ("vz_pr", "vz_tp", "pp_un_pr", "pp_un_tp")},
    }

    # G2: filtBool1 == TRUE and by buzztype
    r2_f = zscore_copy([r for r in r2_in if r["filt1"]], ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    g2_filt = {
        "t1a": fe_ols_cluster_boot(r2_f, "mean_abs_vz", x2, rng, "tag", d2),
        "t1b": fe_ols_cluster_boot(r2_f, "v_tortuosity", x2, rng, "tag", d2),
        "vz_pr": summarize_paired_by_tag([r for r in rows_075 if r["filt1"]], "vz_pr", rng),
        "pp_un_pr": summarize_paired_by_tag([r for r in rows_075 if r["filt1"]], "pp_un_pr", rng),
    }
    g2_types = {}
    for bt in ("shallow-sparse", "mid-active", "deep", "deep-descent"):
        sub_r2 = [r for r in r2_in if r["filt1"] and r["buzztype"] == bt]
        sub_all = [r for r in rows_075 if r["filt1"] and r["buzztype"] == bt]
        if len(sub_r2) >= 20:
            sz = zscore_copy(sub_r2, ["log_ramp", "log_post_ramp", "depth", "log_pause"])
            g2_types[bt] = {
                "t1a": fe_ols_cluster_boot(sz, "mean_abs_vz", x2, rng, "tag", d2),
                "t1b": fe_ols_cluster_boot(sz, "v_tortuosity", x2, rng, "tag", d2),
                "vz_pr": summarize_paired_by_tag(sub_all, "vz_pr", rng),
                "pp_un_pr": summarize_paired_by_tag(sub_all, "pp_un_pr", rng),
            }

    # G3: downstream log_pause adding within-buzz vz_pr and pp_un_pr
    r3_in = [
        r
        for r in r2_in
        if r["log_plat"] is not None
        and r["log_term"] is not None
        and r["vz_pr"] is not None
        and r["pp_un_pr"] is not None
    ]
    r3 = zscore_copy(r3_in, ["log_ramp", "log_plat", "log_term", "depth", "vz_pr", "pp_un_pr"])
    g3_pause = fe_ols_cluster_boot(
        r3,
        "log_pause",
        ["z_log_ramp", "z_log_plat", "z_log_term", "z_depth", "z_vz_pr", "z_pp_un_pr"],
        rng,
        "tag",
        ("z_log_term", "z_log_plat"),
    )

    # G4: LODO, date-clustered, and 0.65 / 0.85 cutoffs
    r_065, r_085 = rows_by_f[0.65], rows_by_f[0.85]
    r2_065 = zscore_copy([r for r in r_065 if r["log_ramp"] is not None and r["log_post_ramp"] is not None], ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    r2_085 = zscore_copy([r for r in r_085 if r["log_ramp"] is not None and r["log_post_ramp"] is not None], ["log_ramp", "log_post_ramp", "depth", "log_pause"])
    g4 = {
        "lodo_t1a_diff": loto_fe_diff(r2, "mean_abs_vz", x2, d2),
        "lodo_t1b_diff": loto_fe_diff(r2, "v_tortuosity", x2, d2),
        "date_clustered_t1a": fe_ols_cluster_boot(r2, "mean_abs_vz", x2, rng, "date", d2),
        "frac_065": {
            "t1a": fe_ols_cluster_boot(r2_065, "mean_abs_vz", x2, rng, "tag", d2),
            "vz_pr": summarize_paired_by_tag(r_065, "vz_pr", rng),
        },
        "frac_085": {
            "t1a": fe_ols_cluster_boot(r2_085, "mean_abs_vz", x2, rng, "tag", d2),
            "vz_pr": summarize_paired_by_tag(r_085, "vz_pr", rng),
        },
    }

    return {
        "verdict_cancellation": vc,
        "verdict_within_buzz": vw,
        "checksums": {
            "Data_Sheet_1.ZIP": SHA_ZIP1,
            "data_sheet_2.zip": SHA_ZIP2,
            "data_sheet_3.zip": SHA_ZIP3,
            "experiment_clean.RData": SHA_S2648R,
        },
        "stats_075": stats_075,
        "part1_test1a_mean_abs_vz": t1a,
        "part1_test1b_v_tortuosity": t1b,
        "part2_within_buzz": part2,
        "g1_preson": g1_pre,
        "g2_filt1": g2_filt,
        "g2_by_buzztype": g2_types,
        "g3_pause_with_within_buzz": g3_pause,
        "g4_robustness": g4,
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
    t1a = res["part1_test1a_mean_abs_vz"]
    t1b = res["part1_test1b_v_tortuosity"]
    p2 = res["part2_within_buzz"]
    print(f"VERDICT_CANCELLATION: {res['verdict_cancellation']} | VERDICT_WITHIN_BUZZ: {res['verdict_within_buzz']}")
    print(f"Test 1A mean_abs_vz ({t1a['n_obs']}b/{t1a['n_tags']}t): ramp={t1a['coefs']['z_log_ramp']['est']:+.4f} post={t1a['coefs']['z_log_post_ramp']['est']:+.4f} diff={t1a['diff']['est']:+.4f} [{t1a['diff']['ci95'][0]:+.4f}, {t1a['diff']['ci95'][1]:+.4f}] p={t1a['diff']['boot_p']:.4f}")
    print(f"Test 1B v_tortuosity ({t1b['n_obs']}b/{t1b['n_tags']}t): ramp={t1b['coefs']['z_log_ramp']['est']:+.4f} post={t1b['coefs']['z_log_post_ramp']['est']:+.4f} diff={t1b['diff']['est']:+.4f} [{t1b['diff']['ci95'][0]:+.4f}, {t1b['diff']['ci95'][1]:+.4f}] p={t1b['diff']['boot_p']:.4f}")
    for k in ("vz_pr", "vz_tp", "pp_lt_pr", "pp_lt_tp", "pp_un_pr", "pp_un_tp", "sel_pr", "sel_tp"):
        v = p2[k]
        print(f"Part 2 {k} ({v['n_buzzes']}b/{v['n_tags']}t): mean={v['mean']:+.4f} [{v['ci95'][0]:+.4f}, {v['ci95'][1]:+.4f}] pos={v['pos']} p_tag={v['p_tag']:.4f} p_date={v['p_date']:.4f}")


if __name__ == "__main__":
    main()
