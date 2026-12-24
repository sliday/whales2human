"""Independent verification script for experiments/opening-tempo-closing/score.py.

Re-parses S01 and S02 from scratch without importing score.py, solves OLS via
Cholesky decomposition, and asserts exact agreement on all seven Pacific clans
and Dominica DEV.

Usage:
    python3 -I experiments/opening-tempo-closing/check.py "$D/S01/sperm-whale-dialogues.csv" "$D/S02/pacific_coda_data.csv"
"""
from __future__ import annotations

import csv
import hashlib
import math
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"

S01_DEV = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}

EXPECTED = {
    "FP": (1098, 26, 12, -0.8450, 0.08063, 0.00568),
    "PALI": (1010, 15, 4, -0.8836, 0.16789, 0.02145),
    "PO": (1230, 16, 6, +0.2785, 0.00001, -0.01777),
    "REG": (3664, 50, 9, -0.2620, 0.02957, 0.02053),
    "RI": (700, 19, 10, -0.5501, 0.12593, 0.05353),
    "SH": (1169, 49, 15, -0.3915, 0.03368, 0.01979),
    "SI": (379, 16, 5, -0.4062, 0.06775, 0.00850),
}


def chol_ols(x: list[list[float]], y: list[float]) -> list[float]:
    p = len(x[0])
    n = len(x)
    g = [[sum(x[i][r] * x[i][c] for i in range(n)) for c in range(p)] for r in range(p)]
    for i in range(p):
        g[i][i] += 1e-12
    rhs = [sum(x[i][r] * y[i] for i in range(n)) for r in range(p)]
    l = [[0.0] * p for _ in range(p)]
    for i in range(p):
        for j in range(i + 1):
            s = sum(l[i][k] * l[j][k] for k in range(j))
            l[i][j] = math.sqrt(g[i][i] - s) if i == j else (g[i][j] - s) / l[j][j]
    z = [0.0] * p
    for i in range(p):
        z[i] = (rhs[i] - sum(l[i][k] * z[k] for k in range(i))) / l[i][i]
    w = [0.0] * p
    for i in range(p - 1, -1, -1):
        w[i] = (z[i] - sum(l[k][i] * w[k] for k in range(i + 1, p))) / l[i][i]
    return w


def eq_mae(rows: list[tuple[str, int, float, float]], preds: list[float]) -> float:
    by_d: dict[str, list[float]] = defaultdict(list)
    for (d, _k, _x, y), p in zip(rows, preds):
        by_d[d].append(abs(y - p))
    return sum(sum(v) / len(v) for v in by_d.values()) / len(by_d)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 -I experiments/opening-tempo-closing/check.py <S01.csv> <S02.csv>")
    p1, p2 = Path(sys.argv[1]), Path(sys.argv[2])
    assert hashlib.sha256(p1.read_bytes()).hexdigest() == S01_SHA, "S01 SHA mismatch"
    assert hashlib.sha256(p2.read_bytes()).hexdigest() == S02_SHA, "S02 SHA mismatch"

    s01_kept = []
    s01_seen: dict[tuple[str, int], list[list[float]]] = defaultdict(list)
    with p1.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            tag = (r.get("REC") or "")[:6]
            if tag not in S01_DEV:
                continue
            k = int(float(r["nClicks"]))
            if k < 6:
                continue
            gaps = [float(r[f"ICI{i}"]) for i in range(1, k)]
            if min(gaps) <= 0.015:
                continue
            d = S01_DEV[tag]
            if any(all(abs(a - b) <= 0.002 for a, b in zip(gaps, prev)) for prev in s01_seen[(d, k)]):
                continue
            s01_seen[(d, k)].append(gaps)
            s01_kept.append((d, k, math.log(statistics.median(gaps[:3])), math.log(gaps[-1] / statistics.median(gaps[:-1]))))

    assert len(s01_kept) == 378, f"s01_kept={len(s01_kept)}"
    s01_b = chol_ols([[1.0, float(k)] for _, k, _, _ in s01_kept], [y for _, _, _, y in s01_kept])
    s01_a = chol_ols([[1.0, float(k), x] for _, k, x, _ in s01_kept], [y for _, _, _, y in s01_kept])
    assert abs(s01_a[2] - (-0.070505)) < 1e-5, f"s01_slope={s01_a[2]}"

    by_clan: dict[str, list[tuple[str, int, float, float]]] = defaultdict(list)
    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    with p2.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            clan = (r.get("clan_name") or "").strip()
            d = (r.get("date") or "").strip()
            if not clan or clan == "#N/A" or not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
                continue
            k = int(float(r["nclicks"]))
            if k < 6:
                continue
            gaps = [float(r[f"ICI{i}"]) for i in range(1, k)]
            if min(gaps) <= 0.015:
                continue
            if any(all(abs(a - b) <= 0.002 for a, b in zip(gaps, prev)) for prev in seen[(clan, d, k)]):
                continue
            seen[(clan, d, k)].append(gaps)
            by_clan[clan].append((d, k, math.log(statistics.median(gaps[:3])), math.log(gaps[-1] / statistics.median(gaps[:-1]))))

    for clan, (exp_n, exp_d, exp_y, exp_sl, exp_g, exp_tr) in EXPECTED.items():
        rows = by_clan[clan]
        dates = {d for d, _, _, _ in rows}
        years = sorted({d[:4] for d, _, _, _ in rows})
        assert (len(rows), len(dates), len(years)) == (exp_n, exp_d, exp_y), f"{clan} counts mismatch"
        pb = [0.0] * len(rows)
        pa = [0.0] * len(rows)
        sls = []
        for yr in years:
            tr = [row for row in rows if row[0][:4] != yr]
            cb = chol_ols([[1.0, float(k)] for _, k, _, _ in tr], [y for _, _, _, y in tr])
            ca = chol_ols([[1.0, float(k), x] for _, k, x, _ in tr], [y for _, _, _, y in tr])
            sls.append(ca[2])
            for idx, (d, k, x, _) in enumerate(rows):
                if d[:4] == yr:
                    pb[idx] = cb[0] + cb[1] * float(k)
                    pa[idx] = ca[0] + ca[1] * float(k) + ca[2] * x
        mean_sl = sum(sls) / len(sls)
        gain = eq_mae(rows, pb) - eq_mae(rows, pa)
        tr_b = [s01_b[0] + s01_b[1] * float(k) for _, k, _, _ in rows]
        tr_a = [s01_a[0] + s01_a[1] * float(k) + s01_a[2] * x for _, k, x, _ in rows]
        tr_g = eq_mae(rows, tr_b) - eq_mae(rows, tr_a)
        assert abs(mean_sl - exp_sl) < 1e-4, f"{clan} slope={mean_sl}"
        assert abs(gain - exp_g) < 1e-5, f"{clan} gain={gain}"
        assert abs(tr_g - exp_tr) < 1e-5, f"{clan} tr_g={tr_g}"

    print("Independent check passed: all 7 Pacific clans and S01 DEV verified.")


if __name__ == "__main__":
    main()
