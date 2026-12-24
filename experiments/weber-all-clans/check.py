"""Independent verifier for experiments/weber-all-clans (stdlib only).

Recomputes group counts, LODO M_ms vs M_pct NLL deltas, between-group RMS
beta_marked, and within-uneven-group across-gap-position beta from S02
without importing score.py.

Usage:
    python3 -I experiments/weber-all-clans/check.py "$D/S02/pacific_coda_data.csv"
"""
from __future__ import annotations

import csv
import hashlib
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LOG_2PI = math.log(2.0 * math.pi)


def fe_slope(rows: list[tuple[float, float, float, object]]) -> float:
    ws = defaultdict(float)
    wxs = defaultdict(float)
    wys = defaultdict(float)
    for x, y, w, s in rows:
        ws[s] += w
        wxs[s] += w * x
        wys[s] += w * y
    num = den = 0.0
    for x, y, w, s in rows:
        dx = x - wxs[s] / ws[s]
        dy = y - wys[s] / ws[s]
        num += w * dx * dy
        den += w * dx * dx
    return num / den


def lodo_delta_pct_minus_ms(groups: list[dict]) -> tuple[float, float, float]:
    by_d = defaultdict(list)
    for g in groups:
        by_d[g["date"]].append(g)
    tot_r2 = sum(sum(g["r2s"]) for g in groups)
    tot_rel = sum(sum(r2 / (p * p) for p, r2 in zip(g["preds"], g["r2s"])) for g in groups)
    tot_n = sum(len(g["preds"]) for g in groups)

    sum_ms = sum_pct = 0.0
    for d, gs in by_d.items():
        dn = sum(len(g["preds"]) for g in gs)
        dr2 = sum(sum(g["r2s"]) for g in gs)
        drel = sum(sum(r2 / (p * p) for p, r2 in zip(g["preds"], g["r2s"])) for g in gs)
        sig_ms2 = (tot_r2 - dr2) / (tot_n - dn)
        c_pct2 = (tot_rel - drel) / (tot_n - dn)
        for g in gs:
            for p, r2 in zip(g["preds"], g["r2s"]):
                sum_ms += 0.5 * (LOG_2PI + math.log(sig_ms2) + r2 / sig_ms2)
                sp2 = c_pct2 * p * p
                sum_pct += 0.5 * (LOG_2PI + math.log(sp2) + r2 / sp2)
    nll_ms = sum_ms / tot_n
    nll_pct = sum_pct / tot_n
    return nll_ms, nll_pct, nll_pct - nll_ms


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I experiments/weber-all-clans/check.py <pacific_coda_data.csv>")
    path = Path(sys.argv[1])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == EXPECTED_SHA, "S02 SHA mismatch"

    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    raw: dict[tuple[str, str, str, int], list[list[float]]] = defaultdict(list)
    with path.open(newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            clan = (row.get("clan_name") or "").strip()
            date = (row.get("date") or "").strip()
            ctype = (row.get("coda_type") or "").strip()
            if not clan or clan == "#N/A" or not DATE_RE.match(date) or not ctype or ctype == "#N/A":
                continue
            try:
                nc_f = float((row.get("nclicks") or "").strip())
            except ValueError:
                continue
            if not math.isfinite(nc_f) or int(nc_f) != nc_f or not (5 <= int(nc_f) <= 10):
                continue
            nc = int(nc_f)
            gaps_s = []
            for k in range(1, nc):
                try:
                    v = float((row.get(f"ICI{k}") or "").strip())
                except ValueError:
                    gaps_s = []
                    break
                if not math.isfinite(v) or v < 0.015:
                    gaps_s = []
                    break
                gaps_s.append(v)
            if len(gaps_s) != nc - 1:
                continue
            dkey = (date, clan, nc)
            if any(max(abs(a - b) for a, b in zip(gaps_s, prev)) <= 0.002 for prev in seen[dkey]):
                continue
            seen[dkey].append(gaps_s)
            raw[(date, clan, ctype, nc)].append([g * 1000.0 for g in gaps_s])

    groups = []
    for (date, clan, ctype, nc), calls in raw.items():
        n = len(calls)
        if n < 8:
            continue
        m = nc - 1
        df = m / (m - 1)
        sums = [sum(c[k] for c in calls) for k in range(m)]
        means = [s / n for s in sums]
        is_even = (max(means) / min(means)) < 1.3
        preds, r2s = [], []
        pos_sq = [0.0] * m
        for c in calls:
            loo = [(sums[k] - c[k]) / (n - 1) for k in range(m)]
            sc = sum(c) / sum(loo)
            for k in range(m):
                p = sc * loo[k]
                r2 = df * (c[k] - p) ** 2
                preds.append(p)
                r2s.append(r2)
                pos_sq[k] += r2
        groups.append({
            "date": date, "clan": clan, "nc": nc, "n": n,
            "is_even": is_even, "mean_gap": sum(means) / m,
            "means": means, "rms": math.sqrt(sum(r2s) / len(r2s)),
            "pos_rms": [math.sqrt(pos_sq[k] / n) for k in range(m)],
            "preds": preds, "r2s": r2s,
        })

    assert len(groups) == 402, len(groups)
    assert sum(g["n"] for g in groups) == 10581

    reg = [g for g in groups if g["clan"] == "REG"]
    non_reg = [g for g in groups if g["clan"] != "REG"]
    assert len(reg) == 172 and sum(g["n"] for g in reg) == 6288
    assert len(non_reg) == 230 and sum(g["n"] for g in non_reg) == 4293

    m_ms, m_pct, d_reg = lodo_delta_pct_minus_ms(reg)
    assert abs(d_reg - 0.06165) < 1e-4, d_reg
    reg_even = [g for g in reg if g["is_even"]]
    assert len(reg_even) == 164 and sum(g["n"] for g in reg_even) == 6116
    _, _, d_reg_even = lodo_delta_pct_minus_ms(reg_even)
    assert abs(d_reg_even - 0.04492) < 1e-4, d_reg_even

    non_reg_even = [g for g in non_reg if g["is_even"]]
    assert len(non_reg_even) == 17 and sum(g["n"] for g in non_reg_even) == 238
    _, _, d_nr_even = lodo_delta_pct_minus_ms(non_reg_even)
    assert abs(d_nr_even - (-0.52374)) < 1e-4, d_nr_even

    m_ms_nr, m_pct_nr, d_nr = lodo_delta_pct_minus_ms(non_reg)
    assert abs(d_nr - 0.00201) < 1e-4, d_nr

    # Check 3-3 split across the 6 non-Regular clans
    nr_wins_ms = 0
    for c in sorted({g["clan"] for g in non_reg}):
        _, _, dc = lodo_delta_pct_minus_ms([g for g in non_reg if g["clan"] == c])
        if dc > 0:
            nr_wins_ms += 1
        if c == "RI":
            assert abs(dc - (-0.16093)) < 1e-4, dc
    assert nr_wins_ms == 3, nr_wins_ms

    beta_nr = fe_slope([(math.log(g["mean_gap"]), math.log(g["rms"]), float(g["n"]), g["nc"]) for g in non_reg])
    assert abs(beta_nr - 0.372) < 2e-3, beta_nr

    uneven_nr = [g for g in non_reg if not g["is_even"]]
    pos_rows = [
        (math.log(mg), math.log(pr), float(g["n"]), idx)
        for idx, g in enumerate(uneven_nr)
        for mg, pr in zip(g["means"], g["pos_rms"])
        if pr > 0.0
    ]
    pos_beta = fe_slope(pos_rows)
    assert abs(pos_beta - 0.527) < 2e-3, pos_beta

    print(
        f"CHECK PASS: 402 groups (10,581 calls); REG delta={d_reg:+.5f}, "
        f"NON_REG delta={d_nr:+.5f} ({nr_wins_ms}/6 clans favor fixed-ms), "
        f"NON_REG beta={beta_nr:+.3f}, uneven pos_beta={pos_beta:+.3f}."
    )


if __name__ == "__main__":
    main()
