#!/usr/bin/env python3
"""Test whether sonar exposure (SON) creates or amplifies Norway's ascent
transit-pause asymmetry (T-2960, d_total = pf_asc - pf_desc) and its 4-way
acoustic decomposition (buzz, sc_coda, rc_omit, pure_silent) using paired
within-tag non-straddling post-SON minus pre-SON contrasts on S2648R x S429C.

Implements experiments/norway-sonar-pause-asymmetry/plan.md verbatim.
Never executes R code; reads only primitive XDR vectors from S2648R.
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

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
EXCLUDED = {"sw19_243a", "sw05_199a"}
CATS = ("buzz", "sc_coda", "rc_omit", "pure_silent")
SEED = 20261226


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def merge_intervals(intervals: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if not intervals:
        return []
    pts = sorted(intervals)
    out = [pts[0]]
    for s, e in pts[1:]:
        ps, pe = out[-1]
        if s <= pe:
            if e > pe:
                out[-1] = (ps, e)
        else:
            out.append((s, e))
    return out


def overlap_fraction(merged: list[tuple[float, float]], a: float, b: float) -> float:
    dur = b - a
    if dur <= 0.0 or not merged:
        return 0.0
    total = 0.0
    for s, e in merged:
        if e <= a:
            continue
        if s >= b:
            break
        ov_s = a if a > s else s
        ov_e = b if b < e else e
        if ov_e > ov_s:
            total += ov_e - ov_s
    return total / dur


def overlaps_padded(merged: list[tuple[float, float]], a: float, b: float, tol: float) -> bool:
    if not merged:
        return False
    lo_t = a - tol
    hi_t = b + tol
    lo, hi = 0, len(merged)
    while lo < hi:
        mid = (lo + hi) // 2
        if merged[mid][1] < lo_t:
            lo = mid + 1
        else:
            hi = mid
    return lo < len(merged) and merged[lo][0] <= hi_t


def classify_gap(
    a: float,
    b: float,
    buzz_m: list[tuple[float, float]],
    sc_coda_m: list[tuple[float, float]],
    rc_m: list[tuple[float, float]],
    tol: float = 1.0,
) -> str:
    if overlaps_padded(buzz_m, a, b, tol):
        return "buzz"
    if overlaps_padded(sc_coda_m, a, b, tol):
        return "sc_coda"
    if overlap_fraction(rc_m, a, b) >= 0.50:
        return "rc_omit"
    return "pure_silent"


def load_s2648r(path: Path) -> dict[str, dict]:
    if sha256_file(path) != SHA_S2648R:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    base = 527381899
    with gzip.open(path) as stream:
        stream.seek(base)
        data = stream.read(534988661 - base + 1024)
    assert struct.unpack_from(">II", data) == (0x313, 17)
    n = 53567

    def strings(pos: int, count: int) -> list[str]:
        out = []
        for _ in range(count):
            flag, size = struct.unpack_from(">Ii", data, pos)
            assert flag & 255 == 9 and -1 <= size < 65536
            pos += 8
            out.append((data[pos : pos + size] if size >= 0 else b"").decode("utf-8", "replace"))
            pos += max(size, 0)
        return out

    def vector(start: int, dtype: str) -> np.ndarray:
        pos = start - base
        assert struct.unpack_from(">I", data, pos + 4)[0] == n
        return np.frombuffer(data, dtype, count=n, offset=pos + 8)

    levels = data.index(struct.pack(">II", 16, 44), 16 + 4 * n, 527596981 - base)
    tags = strings(levels + 8, 44)
    ids = vector(527381907, ">i4")
    t = vector(527596981, ">f8")
    dur = vector(528454145, ">f8")
    labels = strings(528882689 - base + 8, n)

    raw: dict[str, dict] = {
        tg: {"buzz": [], "sc_coda": [], "rc": [], "son_starts": []}
        for tg in tags
        if tg not in EXCLUDED
    }
    for idx, tv, dv, lb in zip(ids, t, dur, labels):
        tg = tags[int(idx) - 1]
        if tg in EXCLUDED:
            continue
        tv_f = float(tv)
        if not math.isfinite(tv_f):
            continue
        dv_f = float(dv)
        end_f = tv_f + (dv_f if math.isfinite(dv_f) and dv_f > 0.0 else 0.0)
        if lb in ("BUZZ", "BUZZ?"):
            raw[tg]["buzz"].append((tv_f, end_f))
        elif lb in ("SC", "CODA"):
            raw[tg]["sc_coda"].append((tv_f, end_f))
        elif lb == "RC" and math.isfinite(dv_f) and dv_f > 0.0:
            raw[tg]["rc"].append((tv_f, end_f))
        elif lb == "SON":
            raw[tg]["son_starts"].append(tv_f)

    return {
        tg: {
            "buzz": merge_intervals(d["buzz"]),
            "sc_coda": merge_intervals(d["sc_coda"]),
            "rc": merge_intervals(d["rc"]),
            "first_son": min(d["son_starts"]) if d["son_starts"] else math.inf,
        }
        for tg, d in raw.items()
    }


def load_clall_subset(path: Path, tag_set: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        next(f)
        for line in f:
            ps = line.split()
            if len(ps) < 4 or ps[1] == "NA" or ps[3] == "NA":
                continue
            tg = ps[2].strip('"')
            if tg not in tag_set:
                continue
            try:
                tv, zv = float(ps[1]), float(ps[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw_t[tg].append(tv)
                raw_z[tg].append(zv)
    out = {}
    for tg in sorted(raw_t):
        t = np.asarray(raw_t[tg], dtype=np.float64)
        z = np.asarray(raw_z[tg], dtype=np.float64)
        idx = np.argsort(t, kind="mergesort")
        out[tg] = (t[idx], z[idx])
    return out


def dive_period(t_start: float, t_end: float, first_son: float, include_straddle: bool = False) -> str:
    """Classify a dive relative to first_son: no_son, pre, post, or straddle."""
    if not math.isfinite(first_son):
        return "no_son"
    if include_straddle:
        return "pre" if t_start < first_son else "post"
    if t_end < first_son:
        return "pre"
    if t_start >= first_son:
        return "post"
    return "straddle"


def compute_dive_rows(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    s2648r: dict[str, dict],
) -> list[dict]:
    rows = []
    for tg in sorted(set(clall) & set(s2648r)):
        t, z = clall[tg]
        ann = s2648r[tg]
        fs_son = ann["first_son"]
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        for s, e in zip(np.r_[0, splits], np.r_[splits, len(t)]):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            if len(td) < 20 or float(np.max(zd)) < 200.0:
                continue
            im = int(np.argmax(zd))
            hi = 0.75 * float(np.max(zd))
            leg_stats = []
            ok = True
            for tl, zl in [(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]:
                m = zl <= hi
                dt = np.diff(tl)
                v = m[:-1] & m[1:]
                span = float(np.sum(dt[v]))
                if int(np.sum(m)) < 20 or span < 60.0:
                    ok = False
                    break
                cat_s = {c: 0.0 for c in CATS}
                for k in np.flatnonzero(v & (dt > 2.50)):
                    tk, tk1 = float(tl[k]), float(tl[k + 1])
                    cat = classify_gap(tk, tk1, ann["buzz"], ann["sc_coda"], ann["rc"])
                    cat_s[cat] += tk1 - tk
                pf_cats = {c: cat_s[c] / span for c in CATS}
                leg_stats.append((sum(pf_cats.values()), pf_cats))
            if not ok:
                continue
            (pf_d, cd), (pf_a, ca) = leg_stats
            row = {
                "tag": tg,
                "t_start": float(td[0]),
                "t_end": float(td[-1]),
                "first_son": fs_son,
                "period_strict": dive_period(float(td[0]), float(td[-1]), fs_son, include_straddle=False),
                "period_incl": dive_period(float(td[0]), float(td[-1]), fs_son, include_straddle=True),
                "pf_desc": pf_d,
                "pf_asc": pf_a,
                "d_total": pf_a - pf_d,
            }
            for c in CATS:
                row[f"d_{c}"] = ca[c] - cd[c]
            rows.append(row)
    return rows


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator, n_mc: int = 10000) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    if n <= 16:
        cnt = 0
        total = 1 << n
        for mask in range(total):
            s = 0.0
            for i in range(n):
                s += vals[i] if ((mask >> i) & 1) else -vals[i]
            if abs(s / n) >= obs - 1e-15:
                cnt += 1
        return cnt / total
    signs = rng.choice([-1.0, 1.0], size=(n_mc, n))
    means = np.abs(np.mean(signs * vals[None, :], axis=1))
    return float((1 + np.sum(means >= obs - 1e-15)) / (n_mc + 1))


def boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> list[float]:
    if len(vals) == 0:
        return [math.nan, math.nan]
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return [float(lo), float(hi)]


def summarize(vals: list[float], rng: np.random.Generator) -> dict:
    a = np.asarray([x for x in vals if math.isfinite(x)], dtype=np.float64)
    return {
        "n": int(len(a)),
        "mean": float(np.mean(a)) if len(a) else math.nan,
        "neg": int(np.sum(a < 0.0)),
        "pos": int(np.sum(a > 0.0)),
        "p": sign_flip_p(a, rng),
        "ci95": boot_ci(a, rng),
    }


def eval_paired(rows: list[dict], include_straddle: bool = False, post_mode: str = "all", seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    pk = "period_incl" if include_straddle else "period_strict"
    pre_by: dict[str, list[dict]] = defaultdict(list)
    post_by: dict[str, list[dict]] = defaultdict(list)
    n_straddle = 0
    for r in rows:
        p = r[pk]
        if p == "straddle":
            n_straddle += 1
        elif p == "pre":
            pre_by[r["tag"]].append(r)
        elif p == "post":
            dt_son = r["t_start"] - r["first_son"]
            if post_mode == "acute" and dt_son > 6.0 * 3600.0:
                continue
            if post_mode == "late" and dt_son <= 6.0 * 3600.0:
                continue
            post_by[r["tag"]].append(r)

    tags = sorted(set(pre_by) & set(post_by))
    metrics = ("d_total", "pf_asc", "pf_desc", "d_pure_silent", "d_buzz", "d_sc_coda", "d_rc_omit")
    per_tag: dict[str, dict] = {}
    n_pre = n_post = 0
    for tg in tags:
        pr, po = pre_by[tg], post_by[tg]
        n_pre += len(pr); n_post += len(po)
        rec: dict = {"n_pre": len(pr), "n_post": len(po)}
        for m in metrics:
            mp = float(np.mean([x[m] for x in pr]))
            mq = float(np.mean([x[m] for x in po]))
            rec[f"pre_{m}"] = mp
            rec[f"post_{m}"] = mq
            rec[f"delta_{m}"] = mq - mp
        per_tag[tg] = rec

    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)
    out: dict = {
        "include_straddle": include_straddle,
        "post_mode": post_mode,
        "n_tags": len(tags),
        "n_dates": len(dates),
        "n_pre_dives": n_pre,
        "n_post_dives": n_post,
        "n_straddle_dives": n_straddle,
    }
    for m in metrics:
        out[f"pre_{m}"] = summarize([per_tag[t][f"pre_{m}"] for t in tags], rng)
        out[f"post_{m}"] = summarize([per_tag[t][f"post_{m}"] for t in tags], rng)
        out[f"delta_{m}"] = summarize([per_tag[t][f"delta_{m}"] for t in tags], rng)
        out[f"date_delta_{m}"] = summarize([float(np.mean([x[f"delta_{m}"] for x in by_date[d]])) for d in dates], rng)
    out["per_tag"] = per_tag
    return out


def eval_unpaired_group(rows: list[dict], period_val: str, seed: int = SEED) -> dict:
    rng = np.random.default_rng(seed)
    by_tg: dict[str, list[dict]] = defaultdict(list)
    n_dives = 0
    for r in rows:
        if r["period_strict"] == period_val:
            by_tg[r["tag"]].append(r)
            n_dives += 1
    tags = sorted(by_tg)
    out: dict = {"period": period_val, "n_tags": len(tags), "n_dives": n_dives}
    for m in ("d_total", "pf_asc", "pf_desc", "d_pure_silent", "d_buzz", "d_sc_coda", "d_rc_omit"):
        vals = [float(np.mean([x[m] for x in by_tg[t]])) for t in tags]
        out[m] = summarize(vals, rng)
    return out


def classify(primary: dict) -> str:
    dd = primary["delta_d_total"]
    ddd = primary["date_delta_d_total"]
    pre = primary["pre_d_total"]
    if dd["mean"] >= 0.05 and dd["p"] <= 0.01 and ddd["p"] <= 0.05:
        return "SONAR_AMPLIFIES_ASYMMETRY"
    if dd["mean"] <= -0.05 and dd["p"] <= 0.01 and ddd["p"] <= 0.05:
        return "SONAR_REDUCES_ASYMMETRY"
    if (abs(dd["mean"]) < 0.05 or dd["p"] > 0.05) and pre["mean"] >= 0.10 and pre["p"] <= 0.01:
        return "BASELINE_INVARIANT"
    return "MIXED_OR_INCONCLUSIVE"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s2648r", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    s2648r = load_s2648r(args.s2648r)
    clall = load_clall_subset(args.clall, set(s2648r))
    rows = compute_dive_rows(clall, s2648r)

    primary = eval_paired(rows, include_straddle=False, post_mode="all")
    g1_noson = eval_unpaired_group(rows, "no_son")
    g1_pre_all = eval_unpaired_group(rows, "pre")
    g1_post_all = eval_unpaired_group(rows, "post")
    g2_acute = eval_paired(rows, include_straddle=False, post_mode="acute")
    g2_late = eval_paired(rows, include_straddle=False, post_mode="late")
    g3_straddle = eval_paired(rows, include_straddle=True, post_mode="all")
    verdict = classify(primary)

    payload = {
        "verdict": verdict,
        "primary_paired": primary,
        "g1_no_son": g1_noson,
        "g1_pre_all": g1_pre_all,
        "g1_post_all": g1_post_all,
        "g2_acute_0_6h": g2_acute,
        "g2_late_gt6h": g2_late,
        "g3_incl_straddle": g3_straddle,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    print(f"PRIMARY PAIRED ({primary['n_tags']}t/{primary['n_dates']}d, pre={primary['n_pre_dives']}, post={primary['n_post_dives']}, straddle_excl={primary['n_straddle_dives']}):")
    for m in ("d_total", "pf_asc", "pf_desc", "d_pure_silent", "d_buzz", "d_sc_coda", "d_rc_omit"):
        pr, po, dl, ddl = primary[f"pre_{m}"], primary[f"post_{m}"], primary[f"delta_{m}"], primary[f"date_delta_{m}"]
        print(f"  {m:13s}: pre={pr['mean']:+.4f} post={po['mean']:+.4f} delta={dl['mean']:+.4f} [{dl['ci95'][0]:+.4f},{dl['ci95'][1]:+.4f}] p={dl['p']:.4f} (date={ddl['p']:.4f}, pos={dl['pos']}/{dl['n']})")
    for nm, g in [("G1 NO-SON  ", g1_noson), ("G1 PRE ALL ", g1_pre_all), ("G1 POST ALL", g1_post_all)]:
        print(f"{nm} ({g['n_tags']}t, {g['n_dives']}d): d_total={g['d_total']['mean']:+.4f}(p={g['d_total']['p']:.4f}) pf_asc={g['pf_asc']['mean']:.4f} pf_desc={g['pf_desc']['mean']:.4f} pure={g['d_pure_silent']['mean']:+.4f} buzz={g['d_buzz']['mean']:+.4f} sc={g['d_sc_coda']['mean']:+.4f}")
    for nm, b in [("G2 ACUTE 0-6h ", g2_acute), ("G2 LATE >6h   ", g2_late), ("G3 INCL STRADD", g3_straddle)]:
        d = b["delta_d_total"]
        print(f"{nm} ({b['n_tags']}t/{b['n_dates']}d, pre={b['n_pre_dives']}, post={b['n_post_dives']}): pre={b['pre_d_total']['mean']:+.4f} post={b['post_d_total']['mean']:+.4f} delta={d['mean']:+.4f} (p={d['p']:.4f}, date={b['date_delta_d_total']['p']:.4f})")


if __name__ == "__main__":
    main()
