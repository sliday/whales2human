#!/usr/bin/env python3
"""Decompose T-2960 ascent transit click pauses (>2.50 s) into BUZZ, SC_CODA,
RC_OMISSION, and PURE_SILENT using S2648R human acoustic annotations (and
out-of-archive Azores sw17_196a buzz_start/buzz_end from S744A).

Implements experiments/transit-pause-buzz-decomp/plan.md verbatim.
Never executes R code; reads only primitive XDR vectors from S2648R.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import math
import struct
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
SHA_SW17 = "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"
EXCLUDED = {"sw19_243a", "sw05_199a"}
SEED = 20261225
CATS = ("buzz", "sc_coda", "rc_omit", "pure_silent")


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
    # Binary search first interval that could end >= a
    lo, hi = 0, len(merged)
    while lo < hi:
        mid = (lo + hi) // 2
        if merged[mid][1] < a:
            lo = mid + 1
        else:
            hi = mid
    for s, e in merged[lo:]:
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
    tol: float,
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

    out: dict[str, dict] = {}
    for tg, d in raw.items():
        out[tg] = {
            "buzz": merge_intervals(d["buzz"]),
            "sc_coda": merge_intervals(d["sc_coda"]),
            "rc": merge_intervals(d["rc"]),
            "first_son": min(d["son_starts"]) if d["son_starts"] else math.inf,
            "n_son": len(d["son_starts"]),
        }
    return out


def load_clall_subset(path: Path, tag_set: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    raw_t: dict[str, list[float]] = defaultdict(list)
    raw_z: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
        for line in f:
            parts = line.split()
            if len(parts) < 4:
                continue
            tg = parts[2].strip('"')
            if tg not in tag_set:
                continue
            if parts[1] == "NA" or parts[3] == "NA":
                continue
            try:
                tv, zv = float(parts[1]), float(parts[3])
            except ValueError:
                continue
            if math.isfinite(tv) and math.isfinite(zv):
                raw_t[tg].append(tv)
                raw_z[tg].append(zv)
    out = {}
    for tg in sorted(raw_t):
        t = np.asarray(raw_t[tg], dtype=np.float64)
        z = np.asarray(raw_z[tg], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tg] = (t[order], z[order])
    return out


def leg_decomp(
    tl: np.ndarray,
    ml: np.ndarray,
    ann: dict,
    pause_thr: float,
    tol: float,
) -> tuple[float, float, dict[str, float], float] | None:
    """Return (span, pf_total, {cat: pf_cat}, buzz_time_in_pauses)."""
    dt = np.diff(tl)
    v = ml[:-1] & ml[1:]
    span = float(np.sum(dt[v]))
    if span <= 0.0:
        return None
    sums = {c: 0.0 for c in CATS}
    for k in np.flatnonzero(v & (dt > pause_thr)):
        a, b = float(tl[k]), float(tl[k + 1])
        cat = classify_gap(a, b, ann["buzz"], ann["sc_coda"], ann["rc"], tol)
        sums[cat] += b - a
    pf_cats = {c: sums[c] / span for c in CATS}
    pf_total = float(np.sum(dt[v & (dt > pause_thr)]) / span)
    assert abs(pf_total - sum(pf_cats.values())) < 1e-12
    return span, pf_total, pf_cats, sums["buzz"]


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


def boot_ci(vals: np.ndarray, rng: np.random.Generator, n_boot: int = 2000) -> tuple[float, float]:
    if len(vals) == 0:
        return (math.nan, math.nan)
    idx = rng.integers(0, len(vals), size=(n_boot, len(vals)))
    means = np.mean(vals[idx], axis=1)
    lo, hi = np.quantile(means, [0.025, 0.975])
    return float(lo), float(hi)


def eval_cohort(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    anns: dict[str, dict],
    pause_thr: float = 2.50,
    tol: float = 1.0,
    z_min_band: float | None = None,
    min_dive_z: float = 200.0,
    min_clicks: int = 20,
    min_span: float = 60.0,
    pre_son_only: bool = False,
    son_filter: str | None = None,
    seed: int = SEED,
) -> dict:
    per_tag: dict[str, dict] = {}
    n_dives = 0
    for tg in sorted(clall):
        if tg in EXCLUDED or tg not in anns:
            continue
        ann = anns[tg]
        if son_filter == "exposed" and ann["n_son"] == 0:
            continue
        if son_filter == "unexposed" and ann["n_son"] > 0:
            continue
        t, z = clall[tg]
        if len(t) < 2:
            continue
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]

        d_tot, d_nb_adj = [], []
        d_cats = {c: [] for c in CATS}
        asc_tot, desc_tot = [], []
        asc_cats = {c: [] for c in CATS}
        desc_cats = {c: [] for c in CATS}

        for s, e in zip(starts, ends):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            if pre_son_only and float(td[-1]) >= ann["first_son"]:
                continue
            mz = float(np.max(zd))
            if mz < min_dive_z:
                continue
            im = int(np.argmax(zd))
            t_d, z_d = td[: im + 1], zd[: im + 1]
            t_a, z_a = td[im:], zd[im:]
            hi_z = 0.75 * mz
            if z_min_band is None:
                md, ma = (z_d <= hi_z), (z_a <= hi_z)
            else:
                md = (z_d >= z_min_band) & (z_d <= hi_z)
                ma = (z_a >= z_min_band) & (z_a <= hi_z)
            if int(np.sum(md)) < min_clicks or int(np.sum(ma)) < min_clicks:
                continue
            res_d = leg_decomp(t_d, md, ann, pause_thr, tol)
            res_a = leg_decomp(t_a, ma, ann, pause_thr, tol)
            if res_d is None or res_a is None:
                continue
            sd, pf_d, cd, bz_d = res_d
            sa, pf_a, ca, bz_a = res_a
            if sd < min_span or sa < min_span:
                continue
            d_tot.append(pf_a - pf_d)
            desc_tot.append(pf_d)
            asc_tot.append(pf_a)
            for c in CATS:
                d_cats[c].append(ca[c] - cd[c])
                desc_cats[c].append(cd[c])
                asc_cats[c].append(ca[c])
            # Buzz-gap-excluded denominator adjustment
            rem_d, rem_a = sd - bz_d, sa - bz_a
            if rem_d >= 30.0 and rem_a >= 30.0:
                pf_nb_d = (pf_d * sd - bz_d) / rem_d
                pf_nb_a = (pf_a * sa - bz_a) / rem_a
                d_nb_adj.append(pf_nb_a - pf_nb_d)
            n_dives += 1

        if d_tot:
            per_tag[tg] = {
                "n_dives": len(d_tot),
                "total": float(np.mean(d_tot)),
                "desc_total": float(np.mean(desc_tot)),
                "asc_total": float(np.mean(asc_tot)),
                "cats": {c: float(np.mean(d_cats[c])) for c in CATS},
                "desc_cats": {c: float(np.mean(desc_cats[c])) for c in CATS},
                "asc_cats": {c: float(np.mean(asc_cats[c])) for c in CATS},
                "no_buzz_adj": float(np.mean(d_nb_adj)) if d_nb_adj else math.nan,
            }

    tags = sorted(per_tag)
    rng = np.random.default_rng(seed)

    def summarize(vals_list: list[float]) -> dict:
        arr = np.asarray([v for v in vals_list if math.isfinite(v)], dtype=np.float64)
        return {
            "n": len(arr),
            "mean": float(np.mean(arr)) if len(arr) else math.nan,
            "pos": int(np.sum(arr > 0.0)),
            "p": sign_flip_p(arr, rng),
            "ci95": boot_ci(arr, rng),
        }

    # Date-clustered sensitivity (prefix swYY_DDD)
    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)
    date_tot = [float(np.mean([x["total"] for x in by_date[d]])) for d in dates]
    date_pure = [float(np.mean([x["cats"]["pure_silent"] for x in by_date[d]])) for d in dates]

    return {
        "n_tags": len(tags),
        "n_dives": n_dives,
        "n_dates": len(dates),
        "desc_total": float(np.mean([per_tag[t]["desc_total"] for t in tags])) if tags else math.nan,
        "asc_total": float(np.mean([per_tag[t]["asc_total"] for t in tags])) if tags else math.nan,
        "desc_cats": {c: float(np.mean([per_tag[t]["desc_cats"][c] for t in tags])) if tags else math.nan for c in CATS},
        "asc_cats": {c: float(np.mean([per_tag[t]["asc_cats"][c] for t in tags])) if tags else math.nan for c in CATS},
        "total": summarize([per_tag[t]["total"] for t in tags]),
        "cats": {c: summarize([per_tag[t]["cats"][c] for t in tags]) for c in CATS},
        "no_buzz": summarize([per_tag[t]["total"] - per_tag[t]["cats"]["buzz"] for t in tags]),
        "no_buzz_adj": summarize([per_tag[t]["no_buzz_adj"] for t in tags]),
        "date_total": summarize(date_tot),
        "date_pure": summarize(date_pure),
        "per_tag": per_tag,
    }


def eval_sw17(sw17_dir: Path, pause_thr: float = 2.50, tol: float = 1.0) -> dict:
    import scipy.io as sio

    p = sw17_dir / "sw17_196a_data.mat"
    if sha256_file(p) != SHA_SW17:
        raise ValueError(f"SHA-256 mismatch for {p.name}")
    wh = sio.loadmat(p, simplify_cells=True)["whale"]
    d_tot, d_bz, d_nb, d_nb_adj = [], [], [], []
    asc_tot, desc_tot, asc_bz, desc_bz, asc_nb, desc_nb = [], [], [], [], [], []
    for d in wh:
        t = np.asarray(d["CLreg"], dtype=np.float64).ravel()
        z = np.asarray(d["CLreg_depth"], dtype=np.float64).ravel()
        bs = np.asarray(d["buzz_start"], dtype=np.float64).ravel()
        be = np.asarray(d["buzz_end"], dtype=np.float64).ravel()
        bz = merge_intervals([(float(a), float(b)) for a, b in zip(bs, be) if math.isfinite(a) and math.isfinite(b)])
        if len(t) < 2 or float(np.max(z)) < 200.0:
            continue
        im = int(np.argmax(z))
        hi_z = 0.75 * float(np.max(z))
        t_d, z_d = t[: im + 1], z[: im + 1]
        t_a, z_a = t[im:], z[im:]
        md, ma = (z_d <= hi_z), (z_a <= hi_z)
        if int(np.sum(md)) < 20 or int(np.sum(ma)) < 20:
            continue
        ann = {"buzz": bz, "sc_coda": [], "rc": []}
        rd = leg_decomp(t_d, md, ann, pause_thr, tol)
        ra = leg_decomp(t_a, ma, ann, pause_thr, tol)
        if rd is None or ra is None or rd[0] < 60.0 or ra[0] < 60.0:
            continue
        sd, pd_, cd, bzd = rd
        sa, pa_, ca, bza = ra
        d_tot.append(pa_ - pd_)
        d_bz.append(ca["buzz"] - cd["buzz"])
        d_nb.append((pa_ - ca["buzz"]) - (pd_ - cd["buzz"]))
        desc_tot.append(pd_)
        asc_tot.append(pa_)
        desc_bz.append(cd["buzz"])
        asc_bz.append(ca["buzz"])
        desc_nb.append(pd_ - cd["buzz"])
        asc_nb.append(pa_ - ca["buzz"])
        if sd - bzd >= 30.0 and sa - bza >= 30.0:
            d_nb_adj.append((pa_ * sa - bza) / (sa - bza) - (pd_ * sd - bzd) / (sd - bzd))
    return {
        "n_dives": len(d_tot),
        "desc_total": float(np.mean(desc_tot)),
        "asc_total": float(np.mean(asc_tot)),
        "d_total": float(np.mean(d_tot)),
        "desc_buzz": float(np.mean(desc_bz)),
        "asc_buzz": float(np.mean(asc_bz)),
        "d_buzz": float(np.mean(d_bz)),
        "desc_non_buzz": float(np.mean(desc_nb)),
        "asc_non_buzz": float(np.mean(asc_nb)),
        "d_non_buzz": float(np.mean(d_nb)),
        "d_non_buzz_adj": float(np.mean(d_nb_adj)) if d_nb_adj else math.nan,
    }


def decide(primary: dict, g1: dict, g2: dict, g4: dict) -> str:
    tot = primary["total"]
    pure = primary["cats"]["pure_silent"]
    bz = primary["cats"]["buzz"]
    rc = primary["cats"]["rc_omit"]
    if tot["p"] > 0.05 or abs(tot["mean"]) < 0.02:
        return "NO_BASELINE_ASYMMETRY"
    if tot["mean"] >= 0.02 and tot["p"] <= 0.01:
        if (
            pure["mean"] >= 0.50 * tot["mean"]
            and pure["p"] <= 0.01
            and g1["cats"]["pure_silent"]["mean"] > 0.0 and g1["cats"]["pure_silent"]["p"] <= 0.05
            and g2["cats"]["pure_silent"]["mean"] > 0.0 and g2["cats"]["pure_silent"]["p"] <= 0.05
            and g4["cats"]["pure_silent"]["mean"] > 0.0 and g4["cats"]["pure_silent"]["p"] <= 0.05
        ):
            return "TRUE_SILENT_GLIDES"
        if (bz["mean"] + rc["mean"]) >= 0.50 * tot["mean"] and (
            pure["p"] > 0.05 or pure["mean"] < 0.25 * tot["mean"]
        ):
            return "BUZZ_OR_ARTIFACT_DRIVEN"
        return "MIXED_MECHANISM"
    return "INCONCLUSIVE"


def fmt_stat(s: dict) -> str:
    return f"{s['mean']:+.4f} (pos {s['pos']}/{s['n']}, p={s['p']:.4f}, 95% CI [{s['ci95'][0]:+.4f}, {s['ci95'][1]:+.4f}])"


def print_block(title: str, res: dict) -> None:
    print(f"\n=== {title} (tags={res['n_tags']}, dates={res['n_dates']}, dives={res['n_dives']}) ===")
    print(f"  TOTAL       desc={res['desc_total']:.4f}  asc={res['asc_total']:.4f}  d={fmt_stat(res['total'])}")
    for c in CATS:
        print(f"  {c:11s} desc={res['desc_cats'][c]:.4f}  asc={res['asc_cats'][c]:.4f}  d={fmt_stat(res['cats'][c])}")
    print(f"  no_buzz     d={fmt_stat(res['no_buzz'])}")
    print(f"  no_buzz_adj d={fmt_stat(res['no_buzz_adj'])}")
    print(f"  DATE-CLUST  total={fmt_stat(res['date_total'])}")
    print(f"  DATE-CLUST  pure ={fmt_stat(res['date_pure'])}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=Path)
    ap.add_argument("s2648r", type=Path)
    ap.add_argument("sw17_dir", type=Path, nargs="?")
    args = ap.parse_args()

    anns = load_s2648r(args.s2648r)
    clall = load_clall_subset(args.clall, set(anns))

    primary = eval_cohort(clall, anns, pause_thr=2.50, tol=1.0)
    g1 = eval_cohort(clall, anns, pause_thr=2.50, tol=1.0, pre_son_only=True)
    g2 = eval_cohort(clall, anns, pause_thr=5.00, tol=1.0)
    g3 = eval_cohort(clall, anns, pause_thr=2.50, tol=1.0, z_min_band=200.0, min_dive_z=350.0, min_clicks=15, min_span=40.0)
    g4 = eval_cohort(clall, anns, pause_thr=2.50, tol=0.0)
    exp_s = eval_cohort(clall, anns, pause_thr=2.50, tol=1.0, son_filter="exposed")
    unexp_s = eval_cohort(clall, anns, pause_thr=2.50, tol=1.0, son_filter="unexposed")

    verdict = decide(primary, g1, g2, g4)
    print(f"VERDICT: {verdict}")
    print_block("PRIMARY (>2.50s, tol=1.0s)", primary)
    print_block("G1 PRE-FIRST-SON (>2.50s, tol=1.0s)", g1)
    print_block("G2 LONGER PAUSES (>5.00s, tol=1.0s)", g2)
    print_block("G3 MID-WATER 200..0.75 z_max (>2.50s, tol=1.0s)", g3)
    print_block("G4 STRICT OVERLAP (>2.50s, tol=0.0s)", g4)
    print_block("DIAG SON-EXPOSED TAGS (n_son>0)", exp_s)
    print_block("DIAG UNEXPOSED TAGS (n_son=0)", unexp_s)

    print("\n=== PER-TAG PRIMARY BREAKDOWN ===")
    print(f"{'tag':12s} {'dives':>5s} {'d_tot':>8s} {'d_buzz':>8s} {'d_sc_cd':>8s} {'d_rc':>8s} {'d_pure':>8s}")
    for tg, v in sorted(primary["per_tag"].items()):
        c = v["cats"]
        print(f"{tg:12s} {v['n_dives']:5d} {v['total']:+8.4f} {c['buzz']:+8.4f} {c['sc_coda']:+8.4f} {c['rc_omit']:+8.4f} {c['pure_silent']:+8.4f}")

    if args.sw17_dir is not None:
        s17 = eval_sw17(args.sw17_dir, pause_thr=2.50, tol=1.0)
        print("\n=== G5 AZORES sw17_196a (S744A, out-of-archive, no vote) ===")
        print(f"  dives={s17['n_dives']} | TOTAL desc={s17['desc_total']:.4f} asc={s17['asc_total']:.4f} d={s17['d_total']:+.4f}")
        print(f"  BUZZ     desc={s17['desc_buzz']:.4f} asc={s17['asc_buzz']:.4f} d={s17['d_buzz']:+.4f}")
        print(f"  NON_BUZZ desc={s17['desc_non_buzz']:.4f} asc={s17['asc_non_buzz']:.4f} d={s17['d_non_buzz']:+.4f} (adj={s17['d_non_buzz_adj']:+.4f})")


if __name__ == "__main__":
    main()
