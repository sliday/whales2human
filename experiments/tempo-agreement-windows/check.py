#!/usr/bin/env python3
"""Independent stdlib verifier for experiments/tempo-agreement-windows.

Zero imports from score.py. Independently verifies SHA-256 digests,
keep-one-copy deduplication counts, all 6 lag-window steps against >15 s,
all 3 matched 0-5 s / 1-5 s / post-end vs 5-15 s contrasts, 95% day-bootstrap
CIs, and within-(episode, caller) permutation null means and p-values against
results.json.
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
from pathlib import Path

EXPECTED_S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
EXPECTED_S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
RE_DAY = re.compile(r"^(sw\d+)", re.IGNORECASE)
RE_TAG = re.compile(r"^(sw\d+[a-z])", re.IGNORECASE)


def check_sha(path: Path, expected: str, label: str) -> None:
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != expected:
        raise AssertionError(f"{label} SHA mismatch: {got} != {expected}")


def to_float(raw: str | None) -> float | None:
    txt = (raw or "").strip()
    if not txt:
        return None
    try:
        val = float(txt)
        return val if math.isfinite(val) else None
    except ValueError:
        return None


def coda_kind(nc: int, gaps: list[float]) -> tuple[int, tuple[bool, ...]]:
    m = statistics.median(gaps)
    return (nc, tuple(g > 1.5 * m for g in gaps))


def read_s01(path: Path) -> list[tuple[str, str, str, float, float, tuple, float]]:
    check_sha(path, EXPECTED_S01_SHA, "S01")
    rec_seen: dict[tuple[str, int], list[list[float]]] = {}
    day_seen: dict[tuple[str, int], list[tuple[str, list[float]]]] = {}
    out = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            rec = (r.get("REC") or "").strip()
            w = (r.get("Whale") or "").strip()
            t = to_float(r.get("TsTo"))
            md = RE_DAY.match(rec)
            ncf = to_float(r.get("nClicks"))
            if not rec or not w or w.lower() in {"na", "#n/a"} or t is None or not md or ncf is None or int(ncf) != ncf or int(ncf) < 3:
                continue
            nc = int(ncf)
            gs = [to_float(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(x is None or x < 0.015 for x in gs):
                continue
            gv = [float(x) for x in gs]
            if any(max(abs(a - b) for a, b in zip(gv, p)) <= 0.002 for p in rec_seen.get((rec, nc), [])):
                continue
            rec_seen.setdefault((rec, nc), []).append(gv)
            day = md.group(1).lower()
            mt = RE_TAG.match(rec)
            tag = mt.group(1).lower() if mt else rec.lower()
            if any(pt != tag and max(abs(a - b) for a, b in zip(gv, pg)) <= 0.002 for pt, pg in day_seen.get((day, nc), [])):
                continue
            day_seen.setdefault((day, nc), []).append((tag, gv))
            dur = math.fsum(gv)
            out.append((day, rec, w, t, dur, coda_kind(nc, gv), math.log(dur / len(gv))))
    return out


def read_s19a(path: Path) -> list[tuple[str, str, str, float, float, tuple, float]]:
    check_sha(path, EXPECTED_S19A_SHA, "S19A")
    tag_seen: dict[tuple[str, int], list[list[float]]] = {}
    day_seen: dict[tuple[str, int], list[tuple[str, list[float]]]] = {}
    out = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            tag = (r.get("Tag") or "").strip()
            w = (r.get("Whale") or "").strip()
            t = to_float(r.get("TsTo"))
            bout = (r.get("Bout") or "").strip()
            rec = (r.get("REC") or "").strip()
            ncf = to_float(r.get("nClicks"))
            if not tag or not w or w.lower() in {"na", "#n/a"} or t is None or ncf is None or int(ncf) != ncf or int(ncf) < 3:
                continue
            nc = int(ncf)
            gs = [to_float(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(x is None or x < 0.015 for x in gs):
                continue
            gv = [float(x) for x in gs]
            tl = tag.lower()
            day = tl[:-1] if len(tl) >= 2 and tl[-1].isalpha() else tl
            if any(max(abs(a - b) for a, b in zip(gv, p)) <= 0.002 for p in tag_seen.get((tl, nc), [])):
                continue
            tag_seen.setdefault((tl, nc), []).append(gv)
            if any(pt != tl and max(abs(a - b) for a, b in zip(gv, pg)) <= 0.002 for pt, pg in day_seen.get((day, nc), [])):
                continue
            day_seen.setdefault((day, nc), []).append((tl, gv))
            ep = f"{tag}:{bout}" if bout else (rec or tag)
            dur = math.fsum(gv)
            out.append((day, ep, w, t, dur, coda_kind(nc, gv), math.log(dur / len(gv))))
    return out


def close(label: str, got: float, exp: float, tol: float = 2e-5) -> None:
    if abs(got - exp) > tol:
        raise AssertionError(f"{label}: got {got}, expected {exp} (tol={tol})")


def verify_corpus(name: str, rows: list[tuple], ref: dict) -> None:
    assert len(rows) == ref["load_counts"]["kept_rows"], f"{name} kept_rows: {len(rows)} != {ref['load_counts']['kept_rows']}"

    kind_vals: dict[tuple, list[float]] = {}
    for row in rows:
        kind_vals.setdefault(row[5], []).append(row[6])
    kmean = {k: math.fsum(v) / len(v) for k, v in kind_vals.items()}
    z = [row[6] - kmean[row[5]] for row in rows]

    ep_map: dict[str, list[int]] = {}
    grp_map: dict[tuple[str, str], list[int]] = {}
    for idx, row in enumerate(rows):
        ep_map.setdefault(row[1], []).append(idx)
        grp_map.setdefault((row[1], row[2]), []).append(idx)
    pgroups = [g for g in grp_map.values() if len(g) > 1]

    buckets: dict[str, list[tuple[str, str, int, list[int], list[int]]]] = {
        k: [] for k in (
            "W_0_5", "W_5_10", "W_10_15", "W_5_15", "W_1_5", "W_0_5_postend",
            "step_imm", "step_imm_1_5", "step_imm_postend",
        )
    }
    for ep, idxs in ep_map.items():
        day = rows[idxs[0]][0]
        for i in idxs:
            _, _, wi, ti, _, _, _ = rows[i]
            n05, n15, npe, n510, n1015, n515, nfar = [], [], [], [], [], [], []
            for j in idxs:
                if j == i:
                    continue
                _, _, wj, tj, dj, _, _ = rows[j]
                if wj == wi:
                    continue
                dt = ti - tj
                if abs(dt) > 15.0:
                    nfar.append(j)
                elif 0.0 < dt <= 5.0:
                    n05.append(j)
                    if dt > 1.0:
                        n15.append(j)
                    if ti >= tj + dj:
                        npe.append(j)
                elif 5.0 < dt <= 10.0:
                    n510.append(j)
                    n515.append(j)
                elif 10.0 < dt <= 15.0:
                    n1015.append(j)
                    n515.append(j)
            if not nfar:
                continue
            if n05:
                buckets["W_0_5"].append((day, ep, i, n05, nfar))
            if n510:
                buckets["W_5_10"].append((day, ep, i, n510, nfar))
            if n1015:
                buckets["W_10_15"].append((day, ep, i, n1015, nfar))
            if n515:
                buckets["W_5_15"].append((day, ep, i, n515, nfar))
            if n15:
                buckets["W_1_5"].append((day, ep, i, n15, nfar))
            if npe:
                buckets["W_0_5_postend"].append((day, ep, i, npe, nfar))
            if n05 and n515:
                buckets["step_imm"].append((day, ep, i, n05, n515))
            if n15 and n515:
                buckets["step_imm_1_5"].append((day, ep, i, n15, n515))
            if npe and n515:
                buckets["step_imm_postend"].append((day, ep, i, npe, n515))

    for key, recs in buckets.items():
        rref = ref["contrasts"][key]
        assert len(recs) == rref["calls"], f"{name}.{key} calls mismatch: {len(recs)} != {rref['calls']}"
        by_day: dict[str, list[tuple[float, float]]] = {}
        for day, _ep, i, ni, ri in recs:
            zi = z[i]
            dn = math.fsum(abs(zi - z[j]) for j in ni) / len(ni)
            dr = math.fsum(abs(zi - z[j]) for j in ri) / len(ri)
            by_day.setdefault(day, []).append((dn, dr))
        days = sorted(by_day)
        nd = len(days)
        assert nd == rref["days"], f"{name}.{key} days mismatch"
        d_near = math.fsum(math.fsum(x[0] for x in by_day[d]) / len(by_day[d]) for d in days) / nd
        d_ref = math.fsum(math.fsum(x[1] for x in by_day[d]) / len(by_day[d]) for d in days) / nd
        step = d_ref - d_near
        close(f"{name}.{key}.d_near", d_near, rref["d_near"])
        close(f"{name}.{key}.d_ref", d_ref, rref["d_ref"])
        close(f"{name}.{key}.step", step, rref["step"])

        day_step = {d: (math.fsum(x[1] - x[0] for x in by_day[d]) / len(by_day[d])) for d in days}
        assert sum(1 for d in days if day_step[d] > 0) == rref["pos_days"], f"{name}.{key} pos_days mismatch"

        rng_b = random.Random(20261223)
        bs = sorted(math.fsum(day_step[days[rng_b.randrange(nd)]] for _ in range(nd)) / nd for _ in range(1000))
        close(f"{name}.{key}.ci_lo", bs[25], rref["ci95"][0])
        close(f"{name}.{key}.ci_hi", bs[975], rref["ci95"][1])

        rng_p = random.Random(20261223)
        pz = list(z)
        psteps = []
        for _ in range(999):
            for g in pgroups:
                sh = [z[idx] for idx in g]
                rng_p.shuffle(sh)
                for idx, v in zip(g, sh):
                    pz[idx] = v
            ds: dict[str, float] = {}
            dc: dict[str, int] = {}
            for day, _ep, i, ni, ri in recs:
                zi = pz[i]
                dn = math.fsum(abs(zi - pz[j]) for j in ni) / len(ni)
                dr = math.fsum(abs(zi - pz[j]) for j in ri) / len(ri)
                ds[day] = ds.get(day, 0.0) + (dr - dn)
                dc[day] = dc.get(day, 0) + 1
            psteps.append(math.fsum(ds[d] / dc[d] for d in days) / nd)
        nm = math.fsum(psteps) / len(psteps)
        exc = step - nm
        ge_c = sum(1 for x in psteps if abs(x - nm) >= abs(exc) - 1e-12)
        close(f"{name}.{key}.null_mean", nm, rref["null_mean"])
        close(f"{name}.{key}.excess", exc, rref["excess"])
        close(f"{name}.{key}.p_perm_centered", (ge_c + 1) / 1000.0, rref["p_perm_centered"], tol=1e-4)


def read_s19a_no_within_tag_dedup(path: Path) -> list[tuple[str, str, str, float, float, tuple, float]]:
    check_sha(path, EXPECTED_S19A_SHA, "S19A")
    day_seen: dict[tuple[str, int], list[tuple[str, list[float]]]] = {}
    out = []
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for r in csv.DictReader(fh):
            tag = (r.get("Tag") or "").strip()
            w = (r.get("Whale") or "").strip()
            t = to_float(r.get("TsTo"))
            bout = (r.get("Bout") or "").strip()
            rec = (r.get("REC") or "").strip()
            ncf = to_float(r.get("nClicks"))
            if not tag or not w or w.lower() in {"na", "#n/a"} or t is None or ncf is None or int(ncf) != ncf or int(ncf) < 3:
                continue
            nc = int(ncf)
            gs = [to_float(r.get(f"ICI{k}")) for k in range(1, nc)]
            if any(x is None or x < 0.015 for x in gs):
                continue
            gv = [float(x) for x in gs]
            tl = tag.lower()
            day = tl[:-1] if len(tl) >= 2 and tl[-1].isalpha() else tl
            if any(pt != tl and max(abs(a - b) for a, b in zip(gv, pg)) <= 0.002 for pt, pg in day_seen.get((day, nc), [])):
                continue
            day_seen.setdefault((day, nc), []).append((tl, gv))
            ep = f"{tag}:{bout}" if bout else (rec or tag)
            dur = math.fsum(gv)
            out.append((day, ep, w, t, dur, coda_kind(nc, gv), math.log(dur / len(gv))))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", type=Path, required=True)
    ap.add_argument("--s19a", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path(__file__).with_name("results.json"))
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    verify_corpus("S01", read_s01(args.s01), ref["S01"])
    verify_corpus("S19A", read_s19a(args.s19a), ref["S19A"])
    verify_corpus("S19A_no_within_tag_dedup", read_s19a_no_within_tag_dedup(args.s19a), ref["S19A_no_within_tag_dedup"])
    print("CHECK PASS: independent verifier matched all S01, S19A, and S19A no-within-tag-dedup windows, matched contrasts, CIs, null means, and p-values.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
