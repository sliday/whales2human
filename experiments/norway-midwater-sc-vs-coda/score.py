#!/usr/bin/env python3
"""Separate slow clicks (SC) from codas (CODA) during mid-water (200..0.75 z_max)
vs shallow (<200 m) and full transit (0..0.75 z_max) ascent vs descent using
S2648R + S429C aligned Norwegian male tags.

Implements experiments/norway-midwater-sc-vs-coda/plan.md verbatim.
Never executes R code; reads only primitive XDR vectors from S2648R.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import math
import struct
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path

import numpy as np

SHA_CLALL = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SHA_S2648R = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
EXCLUDED = {"sw19_243a", "sw05_199a"}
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


def overlap_seconds(merged: list[tuple[float, float]], a: float, b: float) -> float:
    if b <= a or not merged:
        return 0.0
    lo, hi = 0, len(merged)
    while lo < hi:
        mid = (lo + hi) // 2
        if merged[mid][1] < a:
            lo = mid + 1
        else:
            hi = mid
    tot = 0.0
    for s, e in merged[lo:]:
        if s >= b:
            break
        os_ = a if a > s else s
        oe_ = b if b < e else e
        if oe_ > os_:
            tot += oe_ - os_
    return tot


def overlaps_padded(merged: list[tuple[float, float]], a: float, b: float, tol: float) -> bool:
    if not merged:
        return False
    lo_t, hi_t = a - tol, b + tol
    lo, hi = 0, len(merged)
    while lo < hi:
        mid = (lo + hi) // 2
        if merged[mid][1] < lo_t:
            lo = mid + 1
        else:
            hi = mid
    return lo < len(merged) and merged[lo][0] <= hi_t


def count_onsets_in_span(onsets_sorted: list[float], a: float, b: float) -> int:
    return bisect_right(onsets_sorted, b) - bisect_left(onsets_sorted, a)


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

    raw = {
        tg: {"buzz": [], "sc": [], "coda": [], "sc_on": [], "coda_on": [], "son": []}
        for tg in tags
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
        elif lb == "SC":
            raw[tg]["sc"].append((tv_f, end_f))
            raw[tg]["sc_on"].append(tv_f)
        elif lb == "CODA":
            raw[tg]["coda"].append((tv_f, end_f))
            raw[tg]["coda_on"].append(tv_f)
        elif lb == "SON":
            raw[tg]["son"].append(tv_f)

    return {
        tg: {
            "buzz": merge_intervals(d["buzz"]),
            "sc": merge_intervals(d["sc"]),
            "coda": merge_intervals(d["coda"]),
            "sc_on": sorted(d["sc_on"]),
            "coda_on": sorted(d["coda_on"]),
            "first_son": min(d["son"]) if d["son"] else math.inf,
            "n_son": len(d["son"]),
        }
        for tg, d in raw.items()
    }


def load_clall_subset(path: Path, tag_set: set[str]) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    if sha256_file(path) != SHA_CLALL:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    rt: dict[str, list[float]] = defaultdict(list)
    rz: dict[str, list[float]] = defaultdict(list)
    with path.open("r", encoding="utf-8-sig") as f:
        f.readline()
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
                rt[tg].append(tv)
                rz[tg].append(zv)
    out = {}
    for tg in sorted(rt):
        t = np.asarray(rt[tg], dtype=np.float64)
        z = np.asarray(rz[tg], dtype=np.float64)
        order = np.argsort(t, kind="mergesort")
        out[tg] = (t[order], z[order])
    return out


def leg_metrics(tl: np.ndarray, ml: np.ndarray, ann: dict, tol: float = 1.0) -> dict[str, float] | None:
    dt = np.diff(tl)
    v = ml[:-1] & ml[1:]
    span = float(np.sum(dt[v]))
    if span <= 0.0:
        return None
    sc_gap = coda_gap = sc_only = coda_only = both_gap = 0.0
    sc_on = coda_on = 0
    sc_occ = coda_occ = 0.0
    for k in np.flatnonzero(v):
        a, b = float(tl[k]), float(tl[k + 1])
        d = b - a
        sc_on += count_onsets_in_span(ann["sc_on"], a, b)
        coda_on += count_onsets_in_span(ann["coda_on"], a, b)
        sc_occ += overlap_seconds(ann["sc"], a, b)
        coda_occ += overlap_seconds(ann["coda"], a, b)
        if d > 2.50 and not overlaps_padded(ann["buzz"], a, b, tol):
            hs = overlaps_padded(ann["sc"], a, b, tol)
            hc = overlaps_padded(ann["coda"], a, b, tol)
            if hs:
                sc_gap += d
            if hc:
                coda_gap += d
            if hs and hc:
                both_gap += d
            elif hs:
                sc_only += d
            elif hc:
                coda_only += d
    hrs = span / 3600.0
    return {
        "span": span,
        "sc_gap": sc_gap / span,
        "coda_gap": coda_gap / span,
        "sc_only": sc_only / span,
        "coda_only": coda_only / span,
        "both_gap": both_gap / span,
        "sc_rate": sc_on / hrs,
        "coda_rate": coda_on / hrs,
        "sc_occ": sc_occ / span,
        "coda_occ": coda_occ / span,
    }


def sign_flip_p(vals: np.ndarray, rng: np.random.Generator, n_mc: int = 10000) -> float:
    n = len(vals)
    if n == 0:
        return 1.0
    obs = abs(float(np.mean(vals)))
    if obs == 0.0:
        return 1.0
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


METRICS = ("sc_gap", "coda_gap", "sc_only", "coda_only", "both_gap", "sc_rate", "coda_rate", "sc_occ", "coda_occ")


def eval_band(
    clall: dict[str, tuple[np.ndarray, np.ndarray]],
    anns: dict[str, dict],
    band: str = "MID",
    tol: float = 1.0,
    pre_son: bool = False,
    extra_excl: set[str] | None = None,
    seed: int = SEED,
) -> dict:
    excl = EXCLUDED | (extra_excl or set())
    per_tag: dict[str, dict] = {}
    n_dives = 0
    for tg in sorted(clall):
        if tg in excl or tg not in anns:
            continue
        t, z = clall[tg]
        ann = anns[tg]
        splits = np.where(np.diff(t) > 600.0)[0] + 1
        starts = np.r_[0, splits]
        ends = np.r_[splits, len(t)]
        diffs = {k: [] for k in METRICS}
        for s, e in zip(starts, ends):
            td, zd = t[int(s) : int(e)], z[int(s) : int(e)]
            if pre_son and float(td[-1]) >= ann["first_son"]:
                continue
            mz = float(np.max(zd))
            im = int(np.argmax(zd))
            hi = 0.75 * mz
            if band == "MID":
                if mz < 350.0:
                    continue
                md = (zd[: im + 1] >= 200.0) & (zd[: im + 1] <= hi)
                ma = (zd[im:] >= 200.0) & (zd[im:] <= hi)
                min_c, min_s = 15, 40.0
            elif band == "SHALLOW":
                if mz < 200.0:
                    continue
                md = zd[: im + 1] < 200.0
                ma = zd[im:] < 200.0
                min_c, min_s = 10, 20.0
            elif band == "FULL":
                if mz < 200.0:
                    continue
                md = zd[: im + 1] <= hi
                ma = zd[im:] <= hi
                min_c, min_s = 20, 60.0
            else:
                raise ValueError(band)
            if int(np.sum(md)) < min_c or int(np.sum(ma)) < min_c:
                continue
            rd = leg_metrics(td[: im + 1], md, ann, tol=tol)
            ra = leg_metrics(td[im:], ma, ann, tol=tol)
            if rd is None or ra is None or rd["span"] < min_s or ra["span"] < min_s:
                continue
            for k in METRICS:
                diffs[k].append(ra[k] - rd[k])
            n_dives += 1
        if diffs["sc_gap"]:
            per_tag[tg] = {"n_dives": len(diffs["sc_gap"]), **{k: float(np.mean(diffs[k])) for k in METRICS}}

    tags = sorted(per_tag)
    rng = np.random.default_rng(seed)

    def summ(vals: list[float]) -> dict:
        a = np.asarray(vals, dtype=np.float64)
        nz = a[a != 0.0]
        return {
            "n": len(a),
            "nz": len(nz),
            "mean": float(np.mean(a)) if len(a) else math.nan,
            "pos": int(np.sum(a > 0.0)),
            "neg": int(np.sum(a < 0.0)),
            "p": sign_flip_p(a, rng),
            "p_nz": sign_flip_p(nz, rng) if len(nz) else 1.0,
            "ci95": boot_ci(a, rng),
        }

    by_date: dict[str, list[dict]] = defaultdict(list)
    for tg in tags:
        by_date[tg[:8]].append(per_tag[tg])
    dates = sorted(by_date)
    return {
        "n_tags": len(tags),
        "n_dates": len(dates),
        "n_dives": n_dives,
        **{k: summ([per_tag[tg][k] for tg in tags]) for k in METRICS},
        "date_sc_gap": summ([float(np.mean([x["sc_gap"] for x in by_date[d]])) for d in dates]),
        "date_coda_gap": summ([float(np.mean([x["coda_gap"] for x in by_date[d]])) for d in dates]),
        "date_sc_rate": summ([float(np.mean([x["sc_rate"] for x in by_date[d]])) for d in dates]),
        "date_coda_rate": summ([float(np.mean([x["coda_rate"] for x in by_date[d]])) for d in dates]),
        "per_tag": per_tag,
    }


def decide(mid: dict, sh: dict, g1: dict, g3: dict, g4: dict) -> str:
    sc_ok = (
        mid["sc_gap"]["mean"] >= 0.015 and mid["sc_gap"]["p"] <= 0.01
        and mid["sc_rate"]["mean"] > 0.0 and mid["sc_rate"]["p"] <= 0.05
        and g1["sc_gap"]["mean"] > 0.0 and g1["sc_gap"]["p"] <= 0.05
        and g3["sc_gap"]["mean"] > 0.0 and g3["sc_gap"]["p"] <= 0.05
        and g4["sc_gap"]["mean"] > 0.0 and g4["sc_gap"]["p"] <= 0.05
    )
    co_ok = (
        mid["coda_gap"]["mean"] >= 0.015 and mid["coda_gap"]["p"] <= 0.01
        and mid["coda_rate"]["mean"] > 0.0 and mid["coda_rate"]["p"] <= 0.05
        and g1["coda_gap"]["mean"] > 0.0 and g1["coda_gap"]["p"] <= 0.05
        and g3["coda_gap"]["mean"] > 0.0 and g3["coda_gap"]["p"] <= 0.05
        and g4["coda_gap"]["mean"] > 0.0 and g4["coda_gap"]["p"] <= 0.05
    )
    if sc_ok and co_ok:
        return "BOTH_MIDWATER_ASCENT"
    if sc_ok:
        return "SC_MIDWATER_ASCENT"
    if co_ok:
        return "CODA_MIDWATER_ASCENT"
    if (
        (mid["sc_gap"]["mean"] > 0 and mid["sc_gap"]["p"] <= 0.05 and sh["sc_gap"]["mean"] <= 0)
        or (mid["coda_gap"]["mean"] > 0 and mid["coda_gap"]["p"] <= 0.05 and sh["coda_gap"]["mean"] <= 0)
    ):
        return "SHALLOW_DEPTH_OFFSET"
    return "NOT_SUPPORTED_OR_INCONCLUSIVE"


def fmt(s: dict) -> str:
    return (
        f"{s['mean']:+.4f} (pos {s['pos']}/neg {s['neg']}/nz {s['nz']}/{s['n']}, "
        f"p={s['p']:.4f}, p_nz={s['p_nz']:.4f}, 95% CI [{s['ci95'][0]:+.4f}, {s['ci95'][1]:+.4f}])"
    )


def pblock(title: str, r: dict) -> None:
    print(f"\n=== {title} (tags={r['n_tags']}, dates={r['n_dates']}, dives={r['n_dives']}) ===")
    for k in METRICS:
        print(f"  {k:10s}: {fmt(r[k])}")
    print(f"  DATE sc_g : {fmt(r['date_sc_gap'])}")
    print(f"  DATE co_g : {fmt(r['date_coda_gap'])}")
    print(f"  DATE sc_r : {fmt(r['date_sc_rate'])}")
    print(f"  DATE co_r : {fmt(r['date_coda_rate'])}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("clall", type=Path)
    ap.add_argument("s2648r", type=Path)
    args = ap.parse_args()

    anns = load_s2648r(args.s2648r)
    clall = load_clall_subset(args.clall, set(anns))

    mid = eval_band(clall, anns, "MID", tol=1.0)
    sh = eval_band(clall, anns, "SHALLOW", tol=1.0)
    full = eval_band(clall, anns, "FULL", tol=1.0)
    g1 = eval_band(clall, anns, "MID", tol=1.0, pre_son=True)
    g2 = eval_band(clall, anns, "MID", tol=0.0)
    g3 = eval_band(clall, anns, "MID", tol=1.0, extra_excl={"sw19_241b"})
    g4 = eval_band(clall, anns, "MID", tol=1.0, extra_excl={"sw09_141a"})

    print(f"VERDICT: {decide(mid, sh, g1, g3, g4)}")
    pblock("PRIMARY MID (200..0.75 z_max, tol=1.0s)", mid)
    pblock("SHALLOW (<200 m, tol=1.0s)", sh)
    pblock("FULL (0..0.75 z_max, tol=1.0s)", full)
    pblock("G1 MID PRE-FIRST-SON", g1)
    pblock("G2 MID STRICT tol=0.0s", g2)
    pblock("G3 MID EXCL sw19_241b", g3)
    pblock("G4 MID EXCL sw09_141a", g4)

    print("\n=== PER-TAG MID NON-ZERO SC/CODA BREAKDOWN ===")
    print(f"{'tag':11s} {'dives':>5s} {'sc_gap':>8s} {'co_gap':>8s} {'sc_rate':>9s} {'co_rate':>9s}")
    for tg, v in sorted(mid["per_tag"].items()):
        if v["sc_gap"] != 0 or v["coda_gap"] != 0 or v["sc_rate"] != 0 or v["coda_rate"] != 0:
            print(f"{tg:11s} {v['n_dives']:5d} {v['sc_gap']:+8.4f} {v['coda_gap']:+8.4f} {v['sc_rate']:+9.2f} {v['coda_rate']:+9.2f}")


if __name__ == "__main__":
    main()
