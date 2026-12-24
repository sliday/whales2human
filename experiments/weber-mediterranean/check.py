#!/usr/bin/env python3
"""Independent stdlib verifier for experiments/weber-mediterranean.

Zero imports from score.py. Independently verifies SHA-256 digest, row/group
counts, leave-one-call-out residuals, LODO Gaussian NLLs, delta_nll, 95%
date-bootstrap CIs, median LODO beta_fit, median RMS/MAD scatter, and uneven
pos_beta across all pre-registered subsets, plus the 4-click subsets added after
scoring, against results.json.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import math
import random
import statistics
import sys
from pathlib import Path

EXPECTED_SHA = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
INVALID = frozenset({"", "NA", "#N/A", "N/A", "UNK", "UNKNOWN"})
L2PI = math.log(2.0 * math.pi)


def to_num(raw: str | None) -> float | None:
    s = (raw or "").strip()
    if not s:
        return None
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def make_date(row: dict[str, str]) -> str | None:
    try:
        return datetime.date(
            int(float((row.get("year") or "").strip())),
            int(float((row.get("month") or "").strip())),
            int(float((row.get("day") or "").strip())),
        ).isoformat()
    except (ValueError, TypeError):
        return None


def build_groups(path: Path, clean_only: bool, min_nc: int) -> list[dict]:
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED_SHA, "SHA-256 mismatch"
    seen: dict[tuple[str, str, int], list[list[float]]] = {}
    buckets: dict[tuple[str, str, str, int], list[list[float]]] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            if clean_only and (row.get("codacontam") or "").strip().lower() != "clean":
                continue
            dt = make_date(row)
            loc = (row.get("loc") or "").strip().upper()
            ct = (row.get("codatype") or "").strip()
            ncf = to_num(row.get("nclicks"))
            if dt is None or loc in INVALID or ct.upper() in INVALID or ncf is None or int(ncf) != ncf:
                continue
            nc = int(ncf)
            if not (min_nc <= nc <= 10):
                continue
            m = nc - 1
            gs = [to_num(row.get(f"ICI{k}")) for k in range(1, m + 1)]
            if any(x is None or x < 0.015 for x in gs):
                continue
            gv = [float(x) for x in gs]
            key = (dt, loc, nc)
            if any(max(abs(a - b) for a, b in zip(gv, prev)) <= 0.002 for prev in seen.get(key, [])):
                continue
            seen.setdefault(key, []).append(gv)
            buckets.setdefault((dt, loc, ct, nc), []).append([x * 1000.0 for x in gv])

    out = []
    for (dt, loc, ct, nc) in sorted(buckets):
        calls = buckets[(dt, loc, ct, nc)]
        n = len(calls)
        if n < 5:
            continue
        m = nc - 1
        dfs = m / (m - 1)
        sums = [math.fsum(c[k] for c in calls) for k in range(m)]
        means = [s / n for s in sums]
        even = (max(means) / min(means)) < 1.3
        ps, r2s, abs_r = [], [], []
        pos_s = [0.0] * m
        for c in calls:
            loo = [(sums[k] - c[k]) / (n - 1) for k in range(m)]
            sc = math.fsum(c) / math.fsum(loo)
            for k in range(m):
                p = sc * loo[k]
                e = c[k] - p
                ps.append(p)
                q = dfs * e * e
                r2s.append(q)
                abs_r.append(abs(e))
                pos_s[k] += q
        out.append({
            "date": dt,
            "loc": loc,
            "n": n,
            "even": even,
            "means": means,
            "rms": math.sqrt(math.fsum(r2s) / len(r2s)),
            "mad": 1.4826 * statistics.median(abs_r),
            "pos_rms": [math.sqrt(pos_s[k] / n) for k in range(m)],
            "ps": ps,
            "r2s": r2s,
        })
    return out


def mle_beta(ps: list[float], r2s: list[float]) -> tuple[float, float]:
    n = len(ps)
    lus = [math.log(p / 200.0) for p in ps]
    mlu = math.fsum(lus) / n

    def obj(b: float) -> tuple[float, float]:
        s = math.fsum(r2 * math.exp(-2.0 * b * lu) for lu, r2 in zip(lus, r2s))
        a2 = max(s / n, 1e-12)
        return 0.5 * (L2PI + math.log(a2) + 2.0 * b * mlu + 1.0), math.sqrt(a2)

    bb, bv = 0.0, float("inf")
    for idx in range(-10, 41):
        b = idx * 0.05
        v, _ = obj(b)
        if v < bv:
            bv, bb = v, b
    lo, hi = bb - 0.05, bb + 0.05
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = hi - gr * (hi - lo), lo + gr * (hi - lo)
    fc, _ = obj(c)
    fd, _ = obj(d)
    for _ in range(35):
        if fc < fd:
            hi, d, fd = d, c, fc
            c = hi - gr * (hi - lo)
            fc, _ = obj(c)
        else:
            lo, c, fc = c, d, fd
            d = lo + gr * (hi - lo)
            fd, _ = obj(d)
    b_hat = 0.5 * (lo + hi)
    _, a_hat = obj(b_hat)
    return a_hat, b_hat


def close(label: str, got: float | None, exp: float | None, tol: float = 2e-4) -> None:
    if got is None and exp is None:
        return
    if got is None or exp is None or abs(got - exp) > tol:
        raise AssertionError(f"{label}: got {got}, expected {exp} (tol={tol})")


def verify_subset(label: str, groups: list[dict], ref: dict | None) -> None:
    by_d: dict[str, list[dict]] = {}
    for g in groups:
        by_d.setdefault(g["date"], []).append(g)
    dates = sorted(by_d)
    if len(dates) < 5:
        assert ref is None, f"{label}: expected None"
        return
    assert ref is not None
    assert len(dates) == ref["n_dates"], f"{label}.n_dates"
    assert len(groups) == ref["n_groups"], f"{label}.n_groups"
    assert sum(g["n"] for g in groups) == ref["n_calls"], f"{label}.n_calls"

    dnll: dict[str, tuple[float, float, float, int]] = {}
    betas = []
    tms = tpc = tft = 0.0
    tg = 0
    for dh in dates:
        tp, tr = [], []
        for d, gs in by_d.items():
            if d == dh:
                continue
            for g in gs:
                tp.extend(g["ps"])
                tr.extend(g["r2s"])
        ntr = len(tp)
        s2 = max(math.fsum(tr) / ntr, 1e-12)
        c2 = max(math.fsum(r2 / (p * p) for p, r2 in zip(tp, tr)) / ntr, 1e-12)
        af, bf = mle_beta(tp, tr)
        betas.append(bf)
        dm = dp = df = 0.0
        dg = 0
        for g in by_d[dh]:
            for p, r2 in zip(g["ps"], g["r2s"]):
                dm += 0.5 * (L2PI + math.log(s2) + r2 / s2)
                vp = c2 * p * p
                dp += 0.5 * (L2PI + math.log(vp) + r2 / vp)
                vf = max((af * ((p / 200.0) ** bf)) ** 2, 1e-12)
                df += 0.5 * (L2PI + math.log(vf) + r2 / vf)
                dg += 1
        dnll[dh] = (dm, dp, df, dg)
        tms += dm; tpc += dp; tft += df; tg += dg

    assert tg == ref["n_gaps"], f"{label}.n_gaps"
    close(f"{label}.nll_ms", tms / tg, ref["nll_ms"])
    close(f"{label}.nll_pct", tpc / tg, ref["nll_pct"])
    close(f"{label}.nll_fit", tft / tg, ref["nll_fit"])
    close(f"{label}.delta_nll", (tpc - tms) / tg, ref["delta_nll"])
    close(f"{label}.median_beta_fit", statistics.median(betas), ref["median_beta_fit"], tol=5e-4)
    close(f"{label}.median_rms_ms", statistics.median(g["rms"] for g in groups), ref["median_rms_ms"], tol=0.02)
    close(f"{label}.median_mad_ms", statistics.median(g["mad"] for g in groups), ref["median_mad_ms"], tol=0.02)

    eqs = [(dnll[d][1] - dnll[d][0]) / dnll[d][3] for d in dates]
    close(f"{label}.eq_date_delta_nll", math.fsum(eqs) / len(dates), ref["eq_date_delta_nll"])
    assert sum(1 for x in eqs if x > 0) == ref["dates_fav_ms"], f"{label}.dates_fav_ms"

    rng = random.Random(20261223)
    nd = len(dates)
    bds = []
    for _ in range(1000):
        sm = sp = 0.0
        sg = 0
        for _i in range(nd):
            dm, dp, _df, dg = dnll[dates[rng.randrange(nd)]]
            sm += dm; sp += dp; sg += dg
        bds.append((sp - sm) / sg)
    bds.sort()
    close(f"{label}.ci_lo", bds[25], ref["ci95"][0])
    close(f"{label}.ci_hi", bds[975], ref["ci95"][1])

    slopes = []
    for g in groups:
        if g["even"]:
            continue
        xs = [math.log(v) for v in g["means"]]
        ys = [math.log(max(v, 1e-6)) for v in g["pos_rms"]]
        mx, my = math.fsum(xs) / len(xs), math.fsum(ys) / len(ys)
        sxx = math.fsum((x - mx) ** 2 for x in xs)
        if sxx > 1e-12:
            slopes.append(math.fsum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx)
    pb = math.fsum(slopes) / len(slopes) if slopes else None
    close(f"{label}.pos_beta_uneven", pb, ref["pos_beta_uneven"], tol=5e-4)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--s782m", type=Path, required=True)
    ap.add_argument("--results", type=Path, default=Path(__file__).with_name("results.json"))
    args = ap.parse_args()

    ref = json.loads(args.results.read_text(encoding="utf-8"))
    gc = build_groups(args.s782m, clean_only=True, min_nc=4)
    g5 = build_groups(args.s782m, clean_only=True, min_nc=5)
    ga = build_groups(args.s782m, clean_only=False, min_nc=4)

    verify_subset("ALL_4_10_CLEAN", gc, ref["subsets"]["ALL_4_10_CLEAN"])
    verify_subset("NC_5_10_CLEAN", g5, ref["subsets"]["NC_5_10_CLEAN"])
    verify_subset("ALL_4_10_WITH_CONTAM", ga, ref["subsets"]["ALL_4_10_WITH_CONTAM"])
    verify_subset("BAL_CLEAN", [g for g in gc if g["loc"] == "BAL"], ref["subsets"]["BAL_CLEAN"])
    verify_subset("HEL_CLEAN", [g for g in gc if g["loc"] == "HEL"], ref["subsets"]["HEL_CLEAN"])
    verify_subset("EVEN_CLEAN", [g for g in gc if g["even"]], ref["subsets"]["EVEN_CLEAN"])
    verify_subset("UNEVEN_CLEAN", [g for g in gc if not g["even"]], ref["subsets"]["UNEVEN_CLEAN"])
    # Added after scoring (#2124 review); a 4-click coda has exactly 3 gaps.
    g4 = [g for g in gc if len(g["means"]) == 3]
    verify_subset("NC_4_CLEAN", g4, ref["subsets"]["NC_4_CLEAN"])
    verify_subset(
        "NC_4_CLEAN_NO_2006_08_09",
        [g for g in g4 if g["date"] != "2006-08-09"],
        ref["subsets"]["NC_4_CLEAN_NO_2006_08_09"],
    )
    print("CHECK PASS: independent verifier matched all S782M Mediterranean Weber subsets, LODO NLLs, CIs, betas, and pos_beta.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
