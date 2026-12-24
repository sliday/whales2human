#!/usr/bin/env python3
"""Score multi-window tempo agreement (0-5 s, 5-10 s, 10-15 s, >15 s) on S01 and S19A.

Standard-library only. Implements the frozen plan in
experiments/tempo-agreement-windows/plan.md (follow-up to T-1866).
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAY_RE = re.compile(r"^(sw\d+)", re.IGNORECASE)
TAG_RE = re.compile(r"^(sw\d+[a-z])", re.IGNORECASE)

MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
BOOT_B = 1000
PERM_B = 999
SEED = 20261223


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_float(s: str | None) -> float | None:
    s = (s or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def make_kind(nc: int, gaps: list[float]) -> tuple[int, tuple[bool, ...]]:
    med = statistics.median(gaps)
    return (nc, tuple(g > 1.5 * med for g in gaps))


def load_s01_keep_one(path: Path) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S01_SHA:
        raise ValueError("S01 SHA-256 mismatch")
    seen_rec: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    seen_day: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    counts = defaultdict(int)
    rows: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            counts["total_rows"] += 1
            rec = (r.get("REC") or "").strip()
            whale = (r.get("Whale") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            m_day = DAY_RE.match(rec)
            nc_f = parse_float(r.get("nClicks"))
            if not rec or not whale or whale.lower() in {"na", "#n/a"} or tsto is None or not m_day or nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                counts["drop_invalid"] += 1
                continue
            nc = int(nc_f)
            gaps: list[float] = []
            ok = True
            for k in range(1, nc):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps.append(v)
            if not ok:
                counts["drop_bad_ici"] += 1
                continue
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen_rec[(rec, nc)]):
                counts["drop_within_rec_dup"] += 1
                continue
            seen_rec[(rec, nc)].append(gaps)
            day = m_day.group(1).lower()
            m_tag = TAG_RE.match(rec)
            tag = m_tag.group(1).lower() if m_tag else rec.lower()
            if any(pt != tag and max(abs(a - b) for a, b in zip(gaps, pg)) <= DUP_TOL_S for pt, pg in seen_day[(day, nc)]):
                counts["drop_cross_tag_dup"] += 1
                continue
            seen_day[(day, nc)].append((tag, gaps))
            dur = sum(gaps)
            rows.append({
                "day": day,
                "tag": tag,
                "ep": rec,
                "whale": whale,
                "t": tsto,
                "dur": dur,
                "kind": make_kind(nc, gaps),
                "raw_tempo": math.log(dur / len(gaps)),
            })
    counts["kept_rows"] = len(rows)
    return rows, dict(counts)


def load_s19a_keep_one(path: Path) -> tuple[list[dict], dict[str, int]]:
    if sha256_file(path) != S19A_SHA:
        raise ValueError("S19A SHA-256 mismatch")
    seen_tag: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    seen_day: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    counts = defaultdict(int)
    rows: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            counts["total_rows"] += 1
            tag = (r.get("Tag") or "").strip()
            whale = (r.get("Whale") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            bout = (r.get("Bout") or "").strip()
            rec = (r.get("REC") or "").strip()
            nc_f = parse_float(r.get("nClicks"))
            if not tag or not whale or whale.lower() in {"na", "#n/a"} or tsto is None or nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                counts["drop_invalid"] += 1
                continue
            nc = int(nc_f)
            gaps: list[float] = []
            ok = True
            for k in range(1, nc):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps.append(v)
            if not ok:
                counts["drop_bad_ici"] += 1
                continue
            tag_l = tag.lower()
            day = tag_l[:-1] if len(tag_l) >= 2 and tag_l[-1].isalpha() else tag_l
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen_tag[(tag_l, nc)]):
                counts["drop_within_tag_dup"] += 1
                continue
            seen_tag[(tag_l, nc)].append(gaps)
            if any(pt != tag_l and max(abs(a - b) for a, b in zip(gaps, pg)) <= DUP_TOL_S for pt, pg in seen_day[(day, nc)]):
                counts["drop_cross_tag_dup"] += 1
                continue
            seen_day[(day, nc)].append((tag_l, gaps))
            ep = f"{tag}:{bout}" if bout else (rec or tag)
            dur = sum(gaps)
            rows.append({
                "day": day,
                "tag": tag_l,
                "ep": ep,
                "whale": whale,
                "t": tsto,
                "dur": dur,
                "kind": make_kind(nc, gaps),
                "raw_tempo": math.log(dur / len(gaps)),
            })
    counts["kept_rows"] = len(rows)
    return rows, dict(counts)


def load_s19a_no_within_tag_dedup(path: Path) -> tuple[list[dict], dict[str, int]]:
    """Post-review sensitivity: S19A keep-one-copy cross-tag dedup only (no within-tag ICI dedup)."""
    if sha256_file(path) != S19A_SHA:
        raise ValueError("S19A SHA-256 mismatch")
    seen_day: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    counts = defaultdict(int)
    rows: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            counts["total_rows"] += 1
            tag = (r.get("Tag") or "").strip()
            whale = (r.get("Whale") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            bout = (r.get("Bout") or "").strip()
            rec = (r.get("REC") or "").strip()
            nc_f = parse_float(r.get("nClicks"))
            if not tag or not whale or whale.lower() in {"na", "#n/a"} or tsto is None or nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
                counts["drop_invalid"] += 1
                continue
            nc = int(nc_f)
            gaps: list[float] = []
            ok = True
            for k in range(1, nc):
                v = parse_float(r.get(f"ICI{k}"))
                if v is None or v < MIN_GAP_S:
                    ok = False
                    break
                gaps.append(v)
            if not ok:
                counts["drop_bad_ici"] += 1
                continue
            tag_l = tag.lower()
            day = tag_l[:-1] if len(tag_l) >= 2 and tag_l[-1].isalpha() else tag_l
            if any(pt != tag_l and max(abs(a - b) for a, b in zip(gaps, pg)) <= DUP_TOL_S for pt, pg in seen_day[(day, nc)]):
                counts["drop_cross_tag_dup"] += 1
                continue
            seen_day[(day, nc)].append((tag_l, gaps))
            ep = f"{tag}:{bout}" if bout else (rec or tag)
            dur = sum(gaps)
            rows.append({
                "day": day,
                "tag": tag_l,
                "ep": ep,
                "whale": whale,
                "t": tsto,
                "dur": dur,
                "kind": make_kind(nc, gaps),
                "raw_tempo": math.log(dur / len(gaps)),
            })
    counts["kept_rows"] = len(rows)
    return rows, dict(counts)


def score_contrast(
    rows: list[dict],
    vals: list[float],
    pgroups: list[list[int]],
    records: list[tuple[str, str, int, list[int], list[int]]],
) -> dict:
    """Score equal-day mean of d(ref) - d(near) where records is (day, ep, i, near_idxs, ref_idxs)."""
    by_day: dict[str, list[tuple[float, float]]] = defaultdict(list)
    eps: set[str] = set()
    for day, ep, i, near_i, ref_i in records:
        vi = vals[i]
        dn = sum(abs(vi - vals[j]) for j in near_i) / len(near_i)
        dr = sum(abs(vi - vals[j]) for j in ref_i) / len(ref_i)
        by_day[day].append((dn, dr))
        eps.add(ep)

    days = sorted(by_day)
    nd = len(days)
    day_near = {d: sum(x[0] for x in by_day[d]) / len(by_day[d]) for d in days}
    day_ref = {d: sum(x[1] for x in by_day[d]) / len(by_day[d]) for d in days}
    day_step = {d: day_ref[d] - day_near[d] for d in days}

    d_near = sum(day_near[d] for d in days) / nd
    d_ref = sum(day_ref[d] for d in days) / nd
    step = d_ref - d_near
    pos_days = sum(1 for d in days if day_step[d] > 0)
    lodo = [sum(day_step[d] for d in days if d != drop) / (nd - 1) for drop in days]
    call_eq = sum(x[1] - x[0] for d in days for x in by_day[d]) / len(records)

    # Day-cluster bootstrap
    rng_b = random.Random(SEED)
    b_steps: list[float] = []
    for _ in range(BOOT_B):
        samp = [days[rng_b.randrange(nd)] for _ in range(nd)]
        b_steps.append(sum(day_step[d] for d in samp) / nd)
    b_steps.sort()
    ci_lo = b_steps[int(0.025 * BOOT_B)]
    ci_hi = b_steps[int(0.975 * BOOT_B)]

    # Within-(episode, caller) permutation null
    rng_p = random.Random(SEED)
    pvals = list(vals)
    perm_steps: list[float] = []
    for _ in range(PERM_B):
        for g in pgroups:
            sh = [vals[idx] for idx in g]
            rng_p.shuffle(sh)
            for idx, v in zip(g, sh):
                pvals[idx] = v
        dsum: dict[str, float] = defaultdict(float)
        dcnt: dict[str, int] = defaultdict(int)
        for day, _ep, i, near_i, ref_i in records:
            vi = pvals[i]
            dn = sum(abs(vi - pvals[j]) for j in near_i) / len(near_i)
            dr = sum(abs(vi - pvals[j]) for j in ref_i) / len(ref_i)
            dsum[day] += (dr - dn)
            dcnt[day] += 1
        perm_steps.append(sum(dsum[d] / dcnt[d] for d in days) / nd)

    null_mean = sum(perm_steps) / len(perm_steps)
    excess = step - null_mean
    ge_raw = sum(1 for x in perm_steps if abs(x) >= abs(step) - 1e-12)
    ge_centered = sum(1 for x in perm_steps if abs(x - null_mean) >= abs(excess) - 1e-12)

    return {
        "days": nd,
        "episodes": len(eps),
        "calls": len(records),
        "d_near": round(d_near, 5),
        "d_ref": round(d_ref, 5),
        "step": round(step, 5),
        "ci95": [round(ci_lo, 5), round(ci_hi, 5)],
        "null_mean": round(null_mean, 5),
        "excess": round(excess, 5),
        "p_perm_centered": round((ge_centered + 1) / (PERM_B + 1), 4),
        "p_perm_raw": round((ge_raw + 1) / (PERM_B + 1), 4),
        "pos_days": pos_days,
        "call_eq": round(call_eq, 5),
        "lodo": [round(min(lodo), 5), round(max(lodo), 5)],
    }


def analyze_corpus(name: str, rows: list[dict], load_counts: dict[str, int]) -> dict:
    by_kind: dict[tuple, list[float]] = defaultdict(list)
    for r in rows:
        by_kind[r["kind"]].append(r["raw_tempo"])
    km = {k: sum(vs) / len(vs) for k, vs in by_kind.items()}
    vals = [r["raw_tempo"] - km[r["kind"]] for r in rows]

    by_ep: dict[str, list[int]] = defaultdict(list)
    groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_ep[r["ep"]].append(i)
        groups[(r["ep"], r["whale"])].append(i)
    pgroups = [g for g in groups.values() if len(g) > 1]

    # Precompute neighbor index sets per call
    win_records: dict[str, list[tuple[str, str, int, list[int], list[int]]]] = defaultdict(list)
    for ep, idxs in by_ep.items():
        day = rows[idxs[0]]["day"]
        for i in idxs:
            ri = rows[i]
            ti = ri["t"]
            wi = ri["whale"]
            w_0_5: list[int] = []
            w_1_5: list[int] = []
            w_0_5_pe: list[int] = []
            w_5_10: list[int] = []
            w_10_15: list[int] = []
            w_5_15: list[int] = []
            w_far: list[int] = []
            for j in idxs:
                if j == i:
                    continue
                rj = rows[j]
                if rj["whale"] == wi:
                    continue
                dt = ti - rj["t"]
                if abs(dt) > 15.0:
                    w_far.append(j)
                elif 0.0 < dt <= 5.0:
                    w_0_5.append(j)
                    if dt > 1.0:
                        w_1_5.append(j)
                    if ti >= rj["t"] + rj["dur"]:
                        w_0_5_pe.append(j)
                elif 5.0 < dt <= 10.0:
                    w_5_10.append(j)
                    w_5_15.append(j)
                elif 10.0 < dt <= 15.0:
                    w_10_15.append(j)
                    w_5_15.append(j)

            if not w_far:
                continue
            if w_0_5:
                win_records["W_0_5"].append((day, ep, i, w_0_5, w_far))
            if w_5_10:
                win_records["W_5_10"].append((day, ep, i, w_5_10, w_far))
            if w_10_15:
                win_records["W_10_15"].append((day, ep, i, w_10_15, w_far))
            if w_5_15:
                win_records["W_5_15"].append((day, ep, i, w_5_15, w_far))
            if w_1_5:
                win_records["W_1_5"].append((day, ep, i, w_1_5, w_far))
            if w_0_5_pe:
                win_records["W_0_5_postend"].append((day, ep, i, w_0_5_pe, w_far))
            if w_0_5 and w_5_15:
                win_records["step_imm"].append((day, ep, i, w_0_5, w_5_15))
            if w_1_5 and w_5_15:
                win_records["step_imm_1_5"].append((day, ep, i, w_1_5, w_5_15))
            if w_0_5_pe and w_5_15:
                win_records["step_imm_postend"].append((day, ep, i, w_0_5_pe, w_5_15))

    results = {}
    for key in [
        "W_0_5",
        "W_5_10",
        "W_10_15",
        "W_5_15",
        "W_1_5",
        "W_0_5_postend",
        "step_imm",
        "step_imm_1_5",
        "step_imm_postend",
    ]:
        results[key] = score_contrast(rows, vals, pgroups, win_records[key])

    return {"corpus": name, "load_counts": load_counts, "contrasts": results}


def decide_verdict(s01: dict, s19a: dict) -> str:
    c1 = s01["contrasts"]
    c2 = s19a["contrasts"]
    imm1, imm2 = c1["step_imm"], c2["step_imm"]
    if (
        imm1["step"] > 0.02 and imm2["step"] > 0.02
        and imm1["ci95"][0] > 0.0 and imm2["ci95"][0] > 0.0
        and imm1["excess"] > 0.01 and imm2["excess"] > 0.01
        and imm1["p_perm_centered"] < 0.05 and imm2["p_perm_centered"] < 0.05
    ):
        return "IMMEDIATE_5S_SPECIFIC"
    if (
        c1["W_0_5"]["ci95"][0] > 0.0 and c2["W_0_5"]["ci95"][0] > 0.0
        and c1["W_5_15"]["ci95"][0] > 0.0 and c2["W_5_15"]["ci95"][0] > 0.0
    ):
        return "BROAD_15S_LOCAL"
    return "INCONCLUSIVE"


def main() -> int:
    ap = argparse.ArgumentParser(description="Score multi-window tempo agreement on S01 and S19A.")
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    s01_rows, s01_counts = load_s01_keep_one(args.s01)
    s19a_rows, s19a_counts = load_s19a_keep_one(args.s19a)
    s19a_nwt_rows, s19a_nwt_counts = load_s19a_no_within_tag_dedup(args.s19a)

    s01_res = analyze_corpus("S01_keep_one", s01_rows, s01_counts)
    s19a_res = analyze_corpus("S19A_keep_one", s19a_rows, s19a_counts)
    s19a_nwt_res = analyze_corpus("S19A_no_within_tag_dedup", s19a_nwt_rows, s19a_nwt_counts)
    verdict = decide_verdict(s01_res, s19a_res)

    out = {
        "verdict": verdict,
        "S01": s01_res,
        "S19A": s19a_res,
        "S19A_no_within_tag_dedup": s19a_nwt_res,
    }
    if args.out is not None:
        args.out.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")

    print(f"VERDICT: {verdict}")
    for cname in ("S01", "S19A", "S19A_no_within_tag_dedup"):
        r = out[cname]
        print(f"\n=== {cname} (kept={r['load_counts']['kept_rows']}, counts={r['load_counts']}) ===")
        for k, v in r["contrasts"].items():
            print(
                f"  {k:17s} | days={v['days']:2d} ep={v['episodes']:3d} calls={v['calls']:4d} | "
                f"near={v['d_near']:.5f} ref={v['d_ref']:.5f} step={v['step']:+.5f} "
                f"CI95=[{v['ci95'][0]:+.5f}, {v['ci95'][1]:+.5f}] | "
                f"null={v['null_mean']:+.5f} excess={v['excess']:+.5f} p_c={v['p_perm_centered']:.4f} "
                f"({v['pos_days']}/{v['days']} days, LODO=[{v['lodo'][0]:+.5f}, {v['lodo'][1]:+.5f}])"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
