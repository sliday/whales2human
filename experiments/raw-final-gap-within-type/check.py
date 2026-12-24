"""Independent verification script for experiments/raw-final-gap-within-type/score.py.

Re-parses S02 from scratch without importing score.py and independently verifies
eligible/supported counts, equal-panel MAEs (M0, M0.5, M1, Mfit), all 7 per-clan
summaries, leave-one-clan-out bounds, and the 499-shuffle null (frozen seed 2026
to 1e-6 plus an independent seed stream 7777 confirming upper_tail <= 0.01).

Usage:
    python3 -I experiments/raw-final-gap-within-type/check.py "$D/S02/pacific_coda_data.csv"
"""
from __future__ import annotations

import csv
import hashlib
import math
import random
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

S02_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"

EXPECTED_CLANS = {
    "FP": (8, 1148, -0.063, 0.17482, 0.23177, 0.32974, 0.17521),
    "PALI": (8, 871, -0.058, 0.17412, 0.21268, 0.27839, 0.16690),
    "PO": (10, 1482, +0.714, 0.17240, 0.14129, 0.14648, 0.13516),
    "REG": (16, 7092, +0.782, 0.13920, 0.08973, 0.07564, 0.06684),
    "RI": (5, 470, +0.442, 0.37830, 0.37552, 0.40907, 0.40451),
    "SH": (10, 885, +0.362, 0.27890, 0.26151, 0.30289, 0.24204),
    "SI": (2, 150, +0.340, 0.08552, 0.07553, 0.10796, 0.04594),
}


def date_mae(items: list[tuple[str, str, float, float]], preds: list[float]) -> float:
    acc: dict[str, list[float]] = defaultdict(list)
    for (d, _y, _x, target), pr in zip(items, preds):
        acc[d].append(abs(target - pr))
    return sum(sum(v) / len(v) for v in acc.values()) / len(acc)


def run_shuffles(panel_data: dict, keys: list, eq_m0: float, seed: int) -> tuple[float, float]:
    rng = random.Random(seed)
    blocks = {}
    for k in keys:
        by_d: dict[str, list[int]] = defaultdict(list)
        for i, row in enumerate(panel_data[k]["items"]):
            by_d[row[0]].append(i)
        blocks[k] = [idxs for idxs in by_d.values() if len(idxs) >= 2]

    gains = []
    for _ in range(499):
        tot = 0.0
        for k in keys:
            items = panel_data[k]["items"]
            ff = panel_data[k]["folds"]
            xs = [r[2] for r in items]
            for idxs in blocks[k]:
                vals = [items[i][2] for i in idxs]
                rng.shuffle(vals)
                for orig, val in zip(idxs, vals):
                    xs[orig] = val
            pr = [ff[r[1]][1] + ff[r[1]][2] * (xs[i] - ff[r[1]][0]) for i, r in enumerate(items)]
            tot += date_mae(items, pr)
        gains.append(eq_m0 - tot / len(keys))
    gains.sort()
    p95 = gains[int(math.ceil(0.95 * len(gains))) - 1]
    return p95, gains


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 -I experiments/raw-final-gap-within-type/check.py <S02.csv>")
    p = Path(sys.argv[1])
    assert hashlib.sha256(p.read_bytes()).hexdigest() == S02_SHA, "S02 SHA mismatch"

    seen: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    raw_panels: dict[tuple[str, str], list[tuple[str, str, float, float]]] = defaultdict(list)
    kept = dropped = 0
    with p.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            clan = (r.get("clan_name") or "").strip()
            d = (r.get("date") or "").strip()
            ct = (r.get("coda_type") or "").strip()
            if not clan or clan == "#N/A" or not ct or ct == "#N/A" or not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
                continue
            try:
                k = int(float(r["nclicks"]))
                if float(r["nclicks"]) != k or k < 5:
                    continue
                gaps = [float(r[f"ICI{i}"]) for i in range(1, k)]
            except (ValueError, KeyError):
                continue
            if any((not math.isfinite(g)) or g <= 0.015 for g in gaps):
                continue
            if any(all(abs(a - b) <= 0.002 for a, b in zip(gaps, prev)) for prev in seen[(clan, d, k)]):
                dropped += 1
                continue
            seen[(clan, d, k)].append(gaps)
            kept += 1
            raw_panels[(clan, ct)].append((d, d[:4], math.log(statistics.median(gaps[:3])), math.log(gaps[-1])))

    assert (kept, dropped) == (15413, 121), f"kept={kept}, dropped={dropped}"

    panels = {
        key: items for key, items in sorted(raw_panels.items())
        if len(items) >= 50 and len({i[0] for i in items}) >= 5 and len({i[1] for i in items}) >= 2
    }
    keys = sorted(panels.keys())
    assert len(keys) == 59 and sum(len(v) for v in panels.values()) == 12098

    panel_data = {}
    for key in keys:
        items = panels[key]
        yrs = sorted({i[1] for i in items})
        n = len(items)
        p0, p05, p1, pf = [0.0] * n, [0.0] * n, [0.0] * n, [0.0] * n
        folds = {}
        sls = []
        for yr in yrs:
            tr = [it for it in items if it[1] != yr]
            mx = sum(it[2] for it in tr) / len(tr)
            my = sum(it[3] for it in tr) / len(tr)
            b = sum((it[2] - mx) * (it[3] - my) for it in tr) / (sum((it[2] - mx) ** 2 for it in tr) + 1e-12)
            folds[yr] = (mx, my, b)
            sls.append(b)
            for idx, it in enumerate(items):
                if it[1] == yr:
                    dx = it[2] - mx
                    p0[idx], p05[idx], p1[idx], pf[idx] = my, my + 0.5 * dx, my + dx, my + b * dx
        panel_data[key] = {
            "items": items, "folds": folds, "slope": sum(sls) / len(sls),
            "m0": date_mae(items, p0), "m05": date_mae(items, p05),
            "m1": date_mae(items, p1), "mf": date_mae(items, pf),
        }

    eq_m0 = sum(panel_data[k]["m0"] for k in keys) / len(keys)
    eq_m05 = sum(panel_data[k]["m05"] for k in keys) / len(keys)
    eq_m1 = sum(panel_data[k]["m1"] for k in keys) / len(keys)
    eq_mf = sum(panel_data[k]["mf"] for k in keys) / len(keys)
    assert abs(eq_m0 - 0.196515) < 1e-6
    assert abs(eq_m05 - 0.187252) < 1e-6
    assert abs(eq_m1 - 0.217461) < 1e-6
    assert abs(eq_mf - 0.164284) < 1e-6
    assert sum(1 for k in keys if panel_data[k]["m1"] < panel_data[k]["m0"]) == 27
    assert sum(1 for k in keys if panel_data[k]["m1"] < panel_data[k]["m05"]) == 19

    for clan, (ep, ec, esl, em0, em05, em1, emf) in EXPECTED_CLANS.items():
        ck = [k for k in keys if k[0] == clan]
        assert len(ck) == ep and sum(len(panel_data[k]["items"]) for k in ck) == ec
        assert abs(sum(panel_data[k]["slope"] for k in ck) / ep - esl) < 1e-3
        assert abs(sum(panel_data[k]["m0"] for k in ck) / ep - em0) < 1e-5
        assert abs(sum(panel_data[k]["m05"] for k in ck) / ep - em05) < 1e-5
        assert abs(sum(panel_data[k]["m1"] for k in ck) / ep - em1) < 1e-5
        assert abs(sum(panel_data[k]["mf"] for k in ck) / ep - emf) < 1e-5

    # Explicit leave-one-clan-out assertions (Gate 3)
    expected_loco = {
        "FP": (+0.000069, -0.019581),
        "PALI": (-0.007876, -0.024640),
        "PO": (-0.030512, -0.035315),
        "REG": (-0.052390, -0.046689),
        "RI": (-0.020037, -0.029900),
        "SH": (-0.020324, -0.027930),
        "SI": (-0.020893, -0.030131),
    }
    for drop_clan, (exp_m0_m1, exp_m05_m1) in expected_loco.items():
        kept_k = [k for k in keys if k[0] != drop_clan]
        dm0 = sum(panel_data[k]["m0"] for k in kept_k) / len(kept_k)
        dm05 = sum(panel_data[k]["m05"] for k in kept_k) / len(kept_k)
        dm1 = sum(panel_data[k]["m1"] for k in kept_k) / len(kept_k)
        assert abs((dm0 - dm1) - exp_m0_m1) < 1e-6, f"LOCO {drop_clan} M0-M1={dm0-dm1}"
        assert abs((dm05 - dm1) - exp_m05_m1) < 1e-6, f"LOCO {drop_clan} M0.5-M1={dm05-dm1}"

    obs_g = eq_m0 - eq_mf
    p95_2026, g2026 = run_shuffles(panel_data, keys, eq_m0, seed=2026)
    tail_2026 = (sum(1 for g in g2026 if g >= obs_g) + 1) / 500.0
    assert abs(p95_2026 - 0.013958) < 1e-6, f"p95={p95_2026}"
    assert abs(tail_2026 - 0.0020) < 1e-6, f"tail={tail_2026}"

    _, g7777 = run_shuffles(panel_data, keys, eq_m0, seed=7777)
    tail_7777 = (sum(1 for g in g7777 if g >= obs_g) + 1) / 500.0
    assert tail_7777 <= 0.01, f"alt tail={tail_7777}"

    print(
        f"Independent check passed: 59 panels (12,098 codas), M0={eq_m0:.6f}, M0.5={eq_m05:.6f}, "
        f"M1={eq_m1:.6f}, Mfit={eq_mf:.6f}, p95={p95_2026:+.6f}, tail={tail_2026:.4f} (alt_tail={tail_7777:.4f})"
    )


if __name__ == "__main__":
    main()
