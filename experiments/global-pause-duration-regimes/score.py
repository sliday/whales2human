#!/usr/bin/env python3
"""Out-of-sample global replication of short (5.0, 8.0] s vs. long > 8.0 s
transit click-pause kinematics across all 111 non-S06 S429C tags (90 dates),
plus S2648R human acoustic-content decomposition (buzz / sc_coda / rc_omit /
pure_silent) across 38 aligned Norwegian tags (30 dates).

Implements experiments/global-pause-duration-regimes/plan.md verbatim.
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
S06_EXCL = {
    "sw14_106a", "sw14_106b", "sw14_114a", "sw14_114b", "sw14_119a", "sw14_119b",
    "sw15_061a", "sw15_061b", "sw15_061c", "sw15_078a", "sw15_078b", "sw15_078c",
    "sw15_085a", "sw15_090a", "sw15_090b", "sw15_090c", "sw15_091a", "sw15_091b",
    "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a", "sw16_115a", "sw16_115b",
    "sw16_133a", "sw16_133b", "sw16_134a", "sw16_134ad",
}
DUP_EXCL = {"sw19_243a", "sw05_199a"}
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
        tg: {"buzz": [], "sc_coda": [], "rc": [], "son_starts": []} for tg in tags
    }
    for idx, tv, dv, lb in zip(ids, t, dur, labels):
        tv_f = float(tv)
        if not math.isfinite(tv_f):
            continue
        tg = tags[int(idx) - 1]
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


def load_clall_non_s06(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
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
            if tg in S06_EXCL or tg in DUP_EXCL:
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


def extract_event_kinematics(tl: np.ndarray, zl: np.ndarray, k: int) -> tuple[float, float, float] | None:
    """Return (z_pre, v_pre, v_in) for onset pause [tl[k], tl[k+1]]."""
    tk, tk1 = float(tl[k]), float(tl[k + 1])
    a, b = tk - 15.0, tk - 6.0
    in_w = np.flatnonzero((tl >= a) & (tl <= b))
    if in_w.size == 0:
        return None
    z_pre = float(np.mean(zl[in_w]))
    # Consecutive intervals strictly inside [a, b]
    v_vals = []
    for j in in_w[:-1]:
        if j + 1 <= in_w[-1]:
            dt_j = float(tl[j + 1] - tl[j])
            if dt_j > 0.05:
                v_vals.append(abs(float(zl[j + 1] - zl[j])) / dt_j)
    if len(v_vals) < 2:
        return None
    v_pre = float(np.mean(v_vals))
    v_in = abs(float(zl[k + 1] - zl[k])) / (tk1 - tk)
    if not (math.isfinite(z_pre) and math.isfinite(v_pre) and math.isfinite(v_in)):
        return None
    return z_pre, v_pre, v_in


def depth_matched_diff(short_evs: list[tuple[float, float, float]], long_evs: list[tuple[float, float, float]], idx: int) -> float | None:
    """100 m depth-stratum matched (long - short) weighted by min(n_s, n_l)."""
    bs: dict[int, list[float]] = defaultdict(list)
    bl: dict[int, list[float]] = defaultdict(list)
    for ev in short_evs:
        bs[int(math.floor(ev[0] / 100.0))].append(ev[idx])
    for ev in long_evs:
        bl[int(math.floor(ev[0] / 100.0))].append(ev[idx])
    w_tot = 0.0
    s_tot = 0.0
    for b in sorted(set(bs) & set(bl)):
        if len(bs[b]) >= 2 and len(bl[b]) >= 2:
            w = float(min(len(bs[b]), len(bl[b])))
            w_tot += w
            s_tot += w * (float(np.mean(bl[b])) - float(np.mean(bs[b])))
    return (s_tot / w_tot) if w_tot > 0.0 else None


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


def eval_kinematics(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    keep_tags: set[str] | None = None,
    leg_mode: str = "pooled",
    s2648r: dict[str, dict] | None = None,
    pure_silent_only: bool = False,
    pre_son_only: bool = False,
    seed: int = SEED,
) -> dict:
    rng = np.random.default_rng(seed)
    per_tag: dict[str, dict] = {}
    ns = nl = 0
    for tg in sorted(clall):
        if keep_tags is not None and tg not in keep_tags:
            continue
        t, z = clall[tg]
        ann = s2648r.get(tg) if s2648r is not None else None
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        starts, ends = np.r_[0, splits], np.r_[splits, len(t)]
        evs_s, evs_l = [], []
        for s, e in zip(starts, ends):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            if len(td) < 20 or float(np.max(zd)) < 200.0:
                continue
            if pre_son_only and ann is not None and float(td[0]) >= ann["first_son"]:
                continue
            im = int(np.argmax(zd))
            hi = 0.75 * float(np.max(zd))
            for li, (tl, zl) in enumerate([(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]):
                if (leg_mode == "asc" and li == 0) or (leg_mode == "desc" and li == 1):
                    continue
                m = zl <= hi
                if int(np.sum(m)) < 20:
                    continue
                dt = np.diff(tl)
                v = m[:-1] & m[1:]
                if float(np.sum(dt[v])) < 60.0:
                    continue
                t0_leg = float(tl[0])
                for k in np.flatnonzero(v & (dt > 5.0)):
                    tk, tk1 = float(tl[k]), float(tl[k + 1])
                    if tk - 15.0 < t0_leg:
                        continue
                    j0 = int(np.searchsorted(tl, tk - 15.0, side="right")) - 1
                    if j0 < 0 or not all(dt[j] <= 2.50 and m[j] and m[j + 1] for j in range(j0, k)):
                        continue
                    if pure_silent_only and ann is not None:
                        if classify_gap(tk, tk1, ann["buzz"], ann["sc_coda"], ann["rc"]) != "pure_silent":
                            continue
                    kin = extract_event_kinematics(tl, zl, int(k))
                    if kin is None:
                        continue
                    if tk1 - tk <= 8.0:
                        evs_s.append(kin)
                    else:
                        evs_l.append(kin)
        if evs_s and evs_l:
            ns += len(evs_s)
            nl += len(evs_l)
            ms = np.mean(np.asarray(evs_s), axis=0)
            ml = np.mean(np.asarray(evs_l), axis=0)
            rec = {
                "n_short": len(evs_s),
                "n_long": len(evs_l),
                "d_depth": float(ml[0] - ms[0]),
                "d_v_pre": float(ml[1] - ms[1]),
                "d_v_in": float(ml[2] - ms[2]),
                "s_depth": float(ms[0]),
                "l_depth": float(ml[0]),
                "s_v_pre": float(ms[1]),
                "l_v_pre": float(ml[1]),
                "s_v_in": float(ms[2]),
                "l_v_in": float(ml[2]),
            }
            dm_vp = depth_matched_diff(evs_s, evs_l, 1)
            dm_vi = depth_matched_diff(evs_s, evs_l, 2)
            if dm_vp is not None:
                rec["dm_v_pre"] = dm_vp
            if dm_vi is not None:
                rec["dm_v_in"] = dm_vi
            per_tag[tg] = rec

    tags = sorted(per_tag)
    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)
    out: dict = {
        "leg_mode": leg_mode,
        "pure_silent_only": pure_silent_only,
        "pre_son_only": pre_son_only,
        "n_tags": len(tags),
        "n_dates": len(dates),
        "n_short": ns,
        "n_long": nl,
    }
    for k in ("d_depth", "d_v_pre", "d_v_in", "s_depth", "l_depth", "s_v_pre", "l_v_pre", "s_v_in", "l_v_in"):
        out[k] = summarize([per_tag[t][k] for t in tags], rng)
        out[f"date_{k}"] = summarize([float(np.mean([x[k] for x in by_date[d]])) for d in dates], rng)
    for k in ("dm_v_pre", "dm_v_in"):
        vals = [per_tag[t][k] for t in tags if k in per_tag[t]]
        out[k] = summarize(vals, rng)
    out["per_tag"] = per_tag
    return out


def eval_s2648r_content(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    s2648r: dict[str, dict],
    pre_son_only: bool = False,
    seed: int = SEED,
) -> dict:
    rng = np.random.default_rng(seed)
    per_tag: dict[str, dict] = {}
    ns = nl = 0
    for tg in sorted(set(clall) & set(s2648r)):
        t, z = clall[tg]
        ann = s2648r[tg]
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        starts, ends = np.r_[0, splits], np.r_[splits, len(t)]
        cs = {c: 0 for c in CATS}
        cl = {c: 0 for c in CATS}
        tot_s = tot_l = 0
        for s, e in zip(starts, ends):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            if len(td) < 20 or float(np.max(zd)) < 200.0:
                continue
            if pre_son_only and float(td[0]) >= ann["first_son"]:
                continue
            im = int(np.argmax(zd))
            hi = 0.75 * float(np.max(zd))
            for tl, zl in [(td[: im + 1], zd[: im + 1]), (td[im:], zd[im:])]:
                m = zl <= hi
                if int(np.sum(m)) < 20:
                    continue
                dt = np.diff(tl)
                v = m[:-1] & m[1:]
                if float(np.sum(dt[v])) < 60.0:
                    continue
                t0_leg = float(tl[0])
                for k in np.flatnonzero(v & (dt > 5.0)):
                    tk, tk1 = float(tl[k]), float(tl[k + 1])
                    if tk - 15.0 < t0_leg:
                        continue
                    j0 = int(np.searchsorted(tl, tk - 15.0, side="right")) - 1
                    if j0 < 0 or not all(dt[j] <= 2.50 and m[j] and m[j + 1] for j in range(j0, k)):
                        continue
                    cat = classify_gap(tk, tk1, ann["buzz"], ann["sc_coda"], ann["rc"])
                    if tk1 - tk <= 8.0:
                        cs[cat] += 1; tot_s += 1
                    else:
                        cl[cat] += 1; tot_l += 1
        if tot_s > 0 and tot_l > 0:
            ns += tot_s; nl += tot_l
            rec = {"n_short": tot_s, "n_long": tot_l}
            for c in CATS:
                fs_c = cs[c] / tot_s
                fl_c = cl[c] / tot_l
                rec[f"s_{c}"] = fs_c
                rec[f"l_{c}"] = fl_c
                rec[f"d_{c}"] = fl_c - fs_c
            per_tag[tg] = rec

    tags = sorted(per_tag)
    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)
    out: dict = {"pre_son_only": pre_son_only, "n_tags": len(tags), "n_dates": len(dates), "n_short": ns, "n_long": nl}
    for c in CATS:
        out[f"s_{c}"] = summarize([per_tag[t][f"s_{c}"] for t in tags], rng)
        out[f"l_{c}"] = summarize([per_tag[t][f"l_{c}"] for t in tags], rng)
        out[f"d_{c}"] = summarize([per_tag[t][f"d_{c}"] for t in tags], rng)
        out[f"date_d_{c}"] = summarize([float(np.mean([x[f"d_{c}"] for x in by_date[d]])) for d in dates], rng)
    out["per_tag"] = per_tag
    return out


def classify(primary: dict, content: dict, pure_kin: dict) -> tuple[str, str]:
    dd = primary["d_depth"]
    dv = primary["d_v_pre"]
    ddd = primary["date_d_depth"]
    ddv = primary["date_d_v_pre"]
    if dd["mean"] <= -15.0 and dd["p"] <= 0.01 and ddd["p"] <= 0.01 and dv["mean"] >= 0.03 and dv["p"] <= 0.01 and ddv["p"] <= 0.01:
        v_kin = "GLOBAL_REGIME_REPLICATED"
    elif dd["mean"] < 0.0 and dv["mean"] > 0.0 and (
        (dd["p"] <= 0.01 and ddd["p"] <= 0.05) or (dv["p"] <= 0.01 and ddv["p"] <= 0.05)
    ):
        v_kin = "PARTIAL_REPLICATION"
    else:
        v_kin = "S06_LOCAL_OR_NULL"

    db = content["d_buzz"]
    pl = content["l_pure_silent"]
    if (db["mean"] >= 0.10 and db["p"] <= 0.01) or pl["mean"] < 0.50:
        v_ac = "BUZZ_CONTAMINATED"
    elif pl["mean"] >= 0.70 and (abs(db["mean"]) < 0.05 or (pure_kin["d_v_pre"]["mean"] > 0.0 and pure_kin["d_v_pre"]["p"] <= 0.05)):
        v_ac = "PURE_SILENT_REGIME"
    else:
        v_ac = "MIXED_ACOUSTIC"
    return v_kin, v_ac


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clall", type=Path, required=True)
    ap.add_argument("--s2648r", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()

    clall = load_clall_non_s06(args.clall)
    s2648r = load_s2648r(args.s2648r)
    nor_tags = set(clall) & set(s2648r)
    non_nor_tags = set(clall) - nor_tags

    primary = eval_kinematics(clall, leg_mode="pooled")
    g1_asc = eval_kinematics(clall, leg_mode="asc")
    g1_desc = eval_kinematics(clall, leg_mode="desc")
    g3_non_nor = eval_kinematics(clall, keep_tags=non_nor_tags, leg_mode="pooled")
    nor_content = eval_s2648r_content(clall, s2648r, pre_son_only=False)
    nor_content_preson = eval_s2648r_content(clall, s2648r, pre_son_only=True)
    nor_pure_kin = eval_kinematics(clall, keep_tags=nor_tags, s2648r=s2648r, pure_silent_only=True)

    v_kin, v_ac = classify(primary, nor_content, nor_pure_kin)
    payload = {
        "verdict_kinematics": v_kin,
        "verdict_acoustic": v_ac,
        "primary": primary,
        "g1_asc": g1_asc,
        "g1_desc": g1_desc,
        "g3_non_nor": g3_non_nor,
        "nor_content": nor_content,
        "nor_content_preson": nor_content_preson,
        "nor_pure_kin": nor_pure_kin,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT_KINEMATICS: {v_kin} | VERDICT_ACOUSTIC: {v_ac}")
    for nm, d in [("PRIMARY ALL", primary), ("G1 ASC     ", g1_asc), ("G1 DESC    ", g1_desc), ("G3 NON-NOR ", g3_non_nor), ("NOR PURE_S ", nor_pure_kin)]:
        print(
            f"{nm}: {d['n_tags']:3d}t/{d['n_dates']:2d}d (s={d['n_short']}, l={d['n_long']}) | "
            f"d_depth={d['d_depth']['mean']:+.2f}m (p={d['d_depth']['p']:.4f}, date={d['date_d_depth']['p']:.4f}) | "
            f"d_v_pre={d['d_v_pre']['mean']:+.4f} (p={d['d_v_pre']['p']:.4f}, date={d['date_d_v_pre']['p']:.4f}) | "
            f"dm_v_pre={d['dm_v_pre']['mean']:+.4f} (p={d['dm_v_pre']['p']:.4f}) | "
            f"d_v_in={d['d_v_in']['mean']:+.4f} (p={d['d_v_in']['p']:.4f}) | "
            f"dm_v_in={d['dm_v_in']['mean']:+.4f} (p={d['dm_v_in']['p']:.4f})"
        )
    for nm, c in [("S2648R ALL   ", nor_content), ("S2648R PRE-SN", nor_content_preson)]:
        print(f"{nm}: {c['n_tags']}t/{c['n_dates']}d (s={c['n_short']}, l={c['n_long']})")
        for cat in CATS:
            print(f"  {cat:11s}: short={c['s_'+cat]['mean']:.4f} long={c['l_'+cat]['mean']:.4f} diff={c['d_'+cat]['mean']:+.4f} (p={c['d_'+cat]['p']:.4f})")


if __name__ == "__main__":
    main()
