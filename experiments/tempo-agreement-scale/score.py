"""Test T-1560's 4-scale episode-vs-moment decomposition on coda tempo (S01 & S19A).

Standard library only (Python 3.11+). See experiments/tempo-agreement-scale/plan.md.
Usage:
    python3 -I experiments/tempo-agreement-scale/score.py \
        "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
"""
from __future__ import annotations

import argparse
import bisect
import csv
import hashlib
import math
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DAY_RE = re.compile(r"^(sw\d+)", re.IGNORECASE)
MIN_GAP_S = 0.015
DUP_TOL_S = 0.002
MOMENT_S = 5.0
EPISODE_MIN_S = 15.0
DRAWS = 999
SEED = 2026


def verify_sha(path: Path, expected: str, label: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise SystemExit(f"SHA-256 mismatch for {label} ({path}): got {got}, expected {expected}")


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


def load_s01(path: Path) -> list[dict]:
    verify_sha(path, S01_SHA, "S01")
    seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    rows: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rec = (r.get("REC") or "").strip()
            whale = (r.get("Whale") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            m_day = DAY_RE.match(rec)
            if not rec or not whale or whale.lower() in {"na", "#n/a"} or tsto is None or not m_day:
                continue
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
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
                continue
            dkey = (rec, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen[dkey]):
                continue
            seen[dkey].append(gaps)
            rows.append({
                "day": m_day.group(1).lower(),
                "ep": rec,
                "whale": whale,
                "t": tsto,
                "kind": make_kind(nc, gaps),
                "raw_tempo": math.log(sum(gaps) / len(gaps)),
            })
    return rows


TAG_RE = re.compile(r"^(sw\d+[a-z])", re.IGNORECASE)


def load_s01_cross_tag_dedup(path: Path) -> tuple[list[dict], int]:
    """Same as load_s01, plus drop cross-tag copies (<= 2 ms on same day & nClicks, different tag)."""
    verify_sha(path, S01_SHA, "S01")
    seen_rec: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    seen_day: dict[tuple[str, int], list[tuple[str, list[float]]]] = defaultdict(list)
    rows: list[dict] = []
    dropped_cross_tag = 0
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            rec = (r.get("REC") or "").strip()
            whale = (r.get("Whale") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            m_day = DAY_RE.match(rec)
            if not rec or not whale or whale.lower() in {"na", "#n/a"} or tsto is None or not m_day:
                continue
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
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
                continue
            dkey = (rec, nc)
            if any(max(abs(a - b) for a, b in zip(gaps, prev)) <= DUP_TOL_S for prev in seen_rec[dkey]):
                continue
            seen_rec[dkey].append(gaps)
            day = m_day.group(1).lower()
            m_tag = TAG_RE.match(rec)
            tag = m_tag.group(1).lower() if m_tag else rec.lower()
            if any(pt != tag and max(abs(a - b) for a, b in zip(gaps, pg)) <= DUP_TOL_S for pt, pg in seen_day[(day, nc)]):
                dropped_cross_tag += 1
                continue
            seen_day[(day, nc)].append((tag, gaps))
            rows.append({
                "day": day,
                "ep": rec,
                "whale": whale,
                "t": tsto,
                "kind": make_kind(nc, gaps),
                "raw_tempo": math.log(sum(gaps) / len(gaps)),
            })
    return rows, dropped_cross_tag


def load_s19a(path: Path) -> list[dict]:
    verify_sha(path, S19A_SHA, "S19A")
    raw: list[dict] = []
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = (r.get("Tag") or "").strip()
            whale = (r.get("Whale") or "").strip()
            tsto = parse_float(r.get("TsTo"))
            bout = (r.get("Bout") or "").strip()
            rec = (r.get("REC") or "").strip()
            if not tag or not whale or whale.lower() in {"na", "#n/a"} or tsto is None:
                continue
            day = tag[:-1].lower() if len(tag) >= 2 and tag[-1].isalpha() else tag.lower()
            ep = f"{tag}:{bout}" if bout else (rec or tag)
            nc_f = parse_float(r.get("nClicks"))
            if nc_f is None or int(nc_f) != nc_f or int(nc_f) < 3:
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
                continue
            raw.append({
                "day": day,
                "tag": tag,
                "ep": ep,
                "whale": whale,
                "t": tsto,
                "nc": nc,
                "gaps": gaps,
                "kind": make_kind(nc, gaps),
                "raw_tempo": math.log(sum(gaps) / len(gaps)),
            })
    # Remove cross-tag ICI duplicates (<= 2 ms within (day, nc) across different tags)
    by_dn: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, r in enumerate(raw):
        by_dn[(r["day"], r["nc"])].append(i)
    dup_idx: set[int] = set()
    for idxs in by_dn.values():
        m = len(idxs)
        for a in range(m):
            ia = idxs[a]
            ra = raw[ia]
            for b in range(a + 1, m):
                ib = idxs[b]
                rb = raw[ib]
                if ra["tag"] == rb["tag"]:
                    continue
                if max(abs(x - y) for x, y in zip(ra["gaps"], rb["gaps"])) <= DUP_TOL_S:
                    dup_idx.add(ia)
                    dup_idx.add(ib)
    return [r for i, r in enumerate(raw) if i not in dup_idx]


def build_sorted_prefix(vals: list[float]) -> tuple[list[float], list[float]]:
    sv = sorted(vals)
    pref = [0.0]
    acc = 0.0
    for v in sv:
        acc += v
        pref.append(acc)
    return sv, pref


def mean_abs_diff_sorted(x: float, sv: list[float], pref: list[float]) -> float:
    n = len(sv)
    k = bisect.bisect_left(sv, x)
    tot = (2 * k - n) * x - 2.0 * pref[k] + pref[n]
    return tot / n


def evaluate(rows: list[dict], mode: str = "kind_centered") -> dict | None:
    """mode: 'kind_centered', 'raw', or 'same_kind_only'."""
    by_kind: dict[tuple, list[float]] = defaultdict(list)
    for r in rows:
        by_kind[r["kind"]].append(r["raw_tempo"])
    kind_mean = {k: sum(vs) / len(vs) for k, vs in by_kind.items()}

    vals = [
        (r["raw_tempo"] - kind_mean[r["kind"]]) if mode == "kind_centered" else r["raw_tempo"]
        for r in rows
    ]
    by_ep: dict[str, list[int]] = defaultdict(list)
    by_day: dict[str, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        by_ep[r["ep"]].append(i)
        by_day[r["day"]].append(i)

    same_kind = mode == "same_kind_only"

    # Precompute sorted arrays for other-day and same-day-other-ep lookups
    if not same_kind:
        all_sv, all_pref = build_sorted_prefix(vals)
        day_sv_pref = {d: build_sorted_prefix([vals[i] for i in idxs]) for d, idxs in by_day.items()}
        ep_sv_pref = {e: build_sorted_prefix([vals[i] for i in idxs]) for e, idxs in by_ep.items()}
    else:
        by_kind_all: dict[tuple, list[float]] = defaultdict(list)
        by_dk: dict[tuple[str, tuple], list[float]] = defaultdict(list)
        by_ek: dict[tuple[str, tuple], list[float]] = defaultdict(list)
        for i, r in enumerate(rows):
            by_kind_all[r["kind"]].append(vals[i])
            by_dk[(r["day"], r["kind"])].append(vals[i])
            by_ek[(r["ep"], r["kind"])].append(vals[i])
        ka_sv = {k: build_sorted_prefix(vs) for k, vs in by_kind_all.items()}
        dk_sv = {k: build_sorted_prefix(vs) for k, vs in by_dk.items()}
        ek_sv = {k: build_sorted_prefix(vs) for k, vs in by_ek.items()}

    def sum_abs_diff_sorted(x: float, sv: list[float], pref: list[float]) -> tuple[float, int]:
        n = len(sv)
        if n == 0:
            return 0.0, 0
        k = bisect.bisect_left(sv, x)
        return (2 * k - n) * x - 2.0 * pref[k] + pref[n], n

    # Collect per-call four-scale distances
    call_records: list[tuple[str, str, int, float, float, float, float]] = []
    # Also store moment & episode neighbor index lists for fast within-episode permutation
    ep_neighbors: dict[int, tuple[list[int], list[int]]] = {}

    for ep, idxs in by_ep.items():
        day = rows[idxs[0]]["day"]
        for i in idxs:
            ri = rows[i]
            ti = ri["t"]
            wi = ri["whale"]
            ki = ri["kind"]
            vi = vals[i]
            mom_idx = []
            ep_idx = []
            for j in idxs:
                if j == i:
                    continue
                rj = rows[j]
                if rj["whale"] == wi:
                    continue
                if same_kind and rj["kind"] != ki:
                    continue
                dt = ti - rj["t"]
                if 0.0 < dt <= MOMENT_S:
                    mom_idx.append(j)
                if abs(dt) > EPISODE_MIN_S:
                    ep_idx.append(j)
            if not mom_idx or not ep_idx:
                continue

            if not same_kind:
                ds_sum, ds_n = sum_abs_diff_sorted(vi, *day_sv_pref[day])
                es_sum, es_n = sum_abs_diff_sorted(vi, *ep_sv_pref[ep])
                as_sum, as_n = sum_abs_diff_sorted(vi, all_sv, all_pref)
            else:
                ds_sum, ds_n = sum_abs_diff_sorted(vi, *dk_sv[(day, ki)])
                es_sum, es_n = sum_abs_diff_sorted(vi, *ek_sv[(ep, ki)])
                as_sum, as_n = sum_abs_diff_sorted(vi, *ka_sv[ki])

            other_ep_n = ds_n - es_n
            other_day_n = as_n - ds_n
            if other_ep_n <= 0 or other_day_n <= 0:
                continue

            d_mom = sum(abs(vi - vals[j]) for j in mom_idx) / len(mom_idx)
            d_ep = sum(abs(vi - vals[j]) for j in ep_idx) / len(ep_idx)
            d_day = (ds_sum - es_sum) / other_ep_n
            d_other = (as_sum - ds_sum) / other_day_n
            call_records.append((day, ep, i, d_mom, d_ep, d_day, d_other))
            ep_neighbors[i] = (mom_idx, ep_idx)

    if not call_records:
        return None

    # Day-equal aggregation
    by_d_rec: dict[str, list[tuple[float, float, float, float]]] = defaultdict(list)
    for day, _ep, _i, dm, de, dd, do in call_records:
        by_d_rec[day].append((dm, de, dd, do))
    days = sorted(by_d_rec)
    day_means: dict[str, tuple[float, float, float, float]] = {}
    for d in days:
        rs = by_d_rec[d]
        n = len(rs)
        day_means[d] = (
            sum(x[0] for x in rs) / n,
            sum(x[1] for x in rs) / n,
            sum(x[2] for x in rs) / n,
            sum(x[3] for x in rs) / n,
        )

    nd = len(days)
    dm = sum(day_means[d][0] for d in days) / nd
    de = sum(day_means[d][1] for d in days) / nd
    dd = sum(day_means[d][2] for d in days) / nd
    do = sum(day_means[d][3] for d in days) / nd
    step_mom = de - dm
    step_ep = dd - de
    step_day = do - dd
    tot_exc = do - dm
    share = step_mom / tot_exc if tot_exc > 1e-12 else float("nan")

    # Call-equal check
    ncalls = len(call_records)
    call_step_mom = sum(x[4] - x[3] for x in call_records) / ncalls
    call_step_ep = sum(x[5] - x[4] for x in call_records) / ncalls

    # Day-cluster bootstrap 95% CIs
    rng = random.Random(SEED)
    b_mom, b_ep = [], []
    for _ in range(DRAWS):
        sm = se = 0.0
        for _k in range(nd):
            d = days[rng.randrange(nd)]
            x0, x1, x2, _x3 = day_means[d]
            sm += (x1 - x0)
            se += (x2 - x1)
        b_mom.append(sm / nd)
        b_ep.append(se / nd)
    b_mom.sort()
    b_ep.sort()
    lo_i, hi_i = int(0.025 * DRAWS), int(0.975 * DRAWS)

    # Leave-one-day-out
    lodo_mom = {}
    for drop in days:
        if nd <= 1:
            continue
        rem = [d for d in days if d != drop]
        lodo_mom[drop] = sum(day_means[d][1] - day_means[d][0] for d in rem) / len(rem)

    # Within-episode tempo permutation (permute vals across calls within each (episode, whale),
    # preserving caller identity, timestamps, and kind if same_kind)
    ep_groups: dict[tuple, list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        gkey = (r["ep"], r["whale"], r["kind"]) if same_kind else (r["ep"], r["whale"])
        ep_groups[gkey].append(i)
    perm_groups = [idxs for idxs in ep_groups.values() if len(idxs) > 1]

    rng_p = random.Random(SEED)
    pvals = list(vals)
    ge = 0
    for _ in range(DRAWS):
        for idxs in perm_groups:
            shuffled = [vals[i] for i in idxs]
            rng_p.shuffle(shuffled)
            for idx, v in zip(idxs, shuffled):
                pvals[idx] = v
        # Compute day-equal step_moment under permuted tempos
        day_sum: dict[str, float] = defaultdict(float)
        day_cnt: dict[str, int] = defaultdict(int)
        for day, _ep, i, *_ in call_records:
            mi, ei = ep_neighbors[i]
            vi = pvals[i]
            pm = sum(abs(vi - pvals[j]) for j in mi) / len(mi)
            pe = sum(abs(vi - pvals[j]) for j in ei) / len(ei)
            day_sum[day] += (pe - pm)
            day_cnt[day] += 1
        p_step = sum(day_sum[d] / day_cnt[d] for d in days) / nd
        if abs(p_step) >= abs(step_mom) - 1e-12:
            ge += 1
    p_perm = (ge + 1) / (DRAWS + 1)

    return {
        "days": nd,
        "episodes": len({x[1] for x in call_records}),
        "calls": ncalls,
        "d_moment": dm,
        "d_episode": de,
        "d_day": dd,
        "d_other_day": do,
        "step_moment": step_mom,
        "step_moment_ci": (b_mom[lo_i], b_mom[hi_i]),
        "step_episode": step_ep,
        "step_episode_ci": (b_ep[lo_i], b_ep[hi_i]),
        "step_day": step_day,
        "moment_share": share,
        "p_perm": p_perm,
        "call_step_moment": call_step_mom,
        "call_step_episode": call_step_ep,
        "lodo_mom": lodo_mom,
        "days_pos_mom": sum(1 for d in days if day_means[d][1] - day_means[d][0] > 0),
        "days_pos_ep": sum(1 for d in days if day_means[d][2] - day_means[d][1] > 0),
    }


def show(label: str, res: dict | None) -> None:
    if res is None:
        print(f"{label:28s} | NO ELIGIBLE CALLS")
        return
    lodo_v = list(res["lodo_mom"].values())
    lodo_s = f"[{min(lodo_v):+.5f}, {max(lodo_v):+.5f}]" if lodo_v else "n/a"
    print(
        f"{label:28s} | days={res['days']:2d} ep={res['episodes']:3d} calls={res['calls']:4d} | "
        f"mom={res['d_moment']:.5f} ep={res['d_episode']:.5f} day={res['d_day']:.5f} oth={res['d_other_day']:.5f}\n"
        f"  step_moment={res['step_moment']:+.5f} [{res['step_moment_ci'][0]:+.5f}, {res['step_moment_ci'][1]:+.5f}] "
        f"(p_perm={res['p_perm']:.3f}, {res['days_pos_mom']}/{res['days']} days, call_eq={res['call_step_moment']:+.5f}, LODO={lodo_s})\n"
        f"  step_episode={res['step_episode']:+.5f} [{res['step_episode_ci'][0]:+.5f}, {res['step_episode_ci'][1]:+.5f}] "
        f"({res['days_pos_ep']}/{res['days']} days, call_eq={res['call_step_episode']:+.5f}) | moment_share={res['moment_share']:+.3f}"
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("s01_csv", type=Path)
    ap.add_argument("s19a_csv", type=Path)
    args = ap.parse_args()

    s01 = load_s01(args.s01_csv)
    s01_ct, dropped_ct = load_s01_cross_tag_dedup(args.s01_csv)
    s19a = load_s19a(args.s19a_csv)
    print(
        f"Loaded S01 kept calls={len(s01)} (cross-tag dedup={len(s01_ct)}, dropped={dropped_ct}), "
        f"S19A kept calls={len(s19a)}\n"
    )

    for cname, data in [("S01", s01), ("S01_cross_tag_dedup", s01_ct), ("S19A", s19a)]:
        for mode in ("kind_centered", "same_kind_only", "raw"):
            show(f"{cname}:{mode}", evaluate(data, mode))


if __name__ == "__main__":
    main()
