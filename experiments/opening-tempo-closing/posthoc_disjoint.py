"""Post-hoc sensitivity checks after PR #1291 reviews.

Preserves the frozen score.py result verbatim and adds three post-hoc checks:
1. Prefix-only click-4 LOYO check on strictly disjoint closing ratio
   y_disjoint = log(ICI_last / median(ICI_4..k-2)) and raw log(ICI_last).
2. Last-gap shuffle null (199 shuffles of ICI_last within (clan, date, nClicks),
   seed 2026) preserving the correlation between x_open and the interior
   denominator median(ICI_4..k-2). Shows whether disjoint ratio gains come from
   the closing gap or from denominator scaling.
3. Within-published-coda-type centered slopes (centering x_open, y_frozen, and
   y_disjoint within each published coda_type per clan) to separate clan-level
   repertoire mixtures from within-type tempo scaling.

Usage:
    python3 -I experiments/opening-tempo-closing/posthoc_disjoint.py "$D/S01/sperm-whale-dialogues.csv" "$D/S02/pacific_coda_data.csv"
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
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LAST_GAP_SHUFFLES = 199
SEED = 2026


def fit_1d(xs: list[float], ys: list[float]) -> tuple[float, float]:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / (sxx + 1e-12)
    return my - slope * mx, slope


def eq_mae(rows: list[dict], ys: list[float], preds: list[float]) -> float:
    by_d: dict[str, list[float]] = defaultdict(list)
    for r, y, p in zip(rows, ys, preds):
        by_d[r["date"]].append(abs(y - p))
    return sum(sum(v) / len(v) for v in by_d.values()) / len(by_d)


def eval_loyo_1d(rows: list[dict], ys: list[float]) -> tuple[float, float, float, float]:
    years = sorted({r["year"] for r in rows})
    pb = [0.0] * len(rows)
    pa = [0.0] * len(rows)
    slopes = []
    for yr in years:
        tr_idx = [i for i, r in enumerate(rows) if r["year"] != yr]
        mu = sum(ys[i] for i in tr_idx) / len(tr_idx)
        a, b = fit_1d([rows[i]["x_open"] for i in tr_idx], [ys[i] for i in tr_idx])
        slopes.append(b)
        for i, r in enumerate(rows):
            if r["year"] == yr:
                pb[i] = mu
                pa[i] = a + b * r["x_open"]
    mb = eq_mae(rows, ys, pb)
    ma = eq_mae(rows, ys, pa)
    return sum(slopes) / len(slopes), mb, ma, mb - ma


def eval_last_gap_shuffle_null(rows: list[dict]) -> dict:
    """Shuffle ICI_last within (date, nClicks), preserving x_open -> interior_med coupling."""
    obs_slope, mb, ma, obs_gain = eval_loyo_1d(rows, [r["y_disj"] for r in rows])
    _, interior_slope = fit_1d([r["x_open"] for r in rows], [r["log_int"] for r in rows])

    blocks: dict[tuple[str, int], list[int]] = defaultdict(list)
    for i, r in enumerate(rows):
        blocks[(r["date"], r["k"])].append(i)
    movable = [idxs for idxs in blocks.values() if len(idxs) >= 2]

    rng = random.Random(SEED)
    null_gains = []
    for _ in range(LAST_GAP_SHUFFLES):
        shuf_last = [r["log_last"] for r in rows]
        for idxs in movable:
            vals = [rows[i]["log_last"] for i in idxs]
            rng.shuffle(vals)
            for orig, val in zip(idxs, vals):
                shuf_last[orig] = val
        ys_null = [shuf_last[i] - rows[i]["log_int"] for i in range(len(rows))]
        _, _, _, g_null = eval_loyo_1d(rows, ys_null)
        null_gains.append(g_null)

    null_gains.sort()
    mean_null = sum(null_gains) / len(null_gains)
    p95 = null_gains[int(math.ceil(0.95 * len(null_gains))) - 1]
    ge = sum(1 for g in null_gains if g >= obs_gain)
    return {
        "obs_slope": obs_slope,
        "interior_slope": interior_slope,
        "obs_gain": obs_gain,
        "null_mean": mean_null,
        "null_p95": p95,
        "upper_tail": (ge + 1) / (LAST_GAP_SHUFFLES + 1),
    }


def within_type_slopes(rows: list[dict]) -> tuple[float, float, int]:
    """Center x_open, y_frozen, y_disj within published coda_type and compute OLS slopes."""
    by_type: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_type[r["ctype"]].append(r)
    cx, cy_f, cy_d = [], [], []
    for grp in by_type.values():
        mx = sum(r["x_open"] for r in grp) / len(grp)
        mf = sum(r["y_frozen"] for r in grp) / len(grp)
        md = sum(r["y_disj"] for r in grp) / len(grp)
        for r in grp:
            cx.append(r["x_open"] - mx)
            cy_f.append(r["y_frozen"] - mf)
            cy_d.append(r["y_disj"] - md)
    _, sf = fit_1d(cx, cy_f)
    _, sd = fit_1d(cx, cy_d)
    return sf, sd, len(by_type)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 -I experiments/opening-tempo-closing/posthoc_disjoint.py <S01.csv> <S02.csv>")
    p1, p2 = Path(sys.argv[1]), Path(sys.argv[2])
    assert hashlib.sha256(p1.read_bytes()).hexdigest() == S01_SHA
    assert hashlib.sha256(p2.read_bytes()).hexdigest() == S02_SHA

    by_clan: dict[str, list[dict]] = defaultdict(list)
    seen2: dict[tuple[str, str, int], list[list[float]]] = defaultdict(list)
    with p2.open(newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            clan = (r.get("clan_name") or "").strip()
            d = (r.get("date") or "").strip()
            if not clan or clan == "#N/A" or not DATE_RE.match(d):
                continue
            k = int(float(r["nclicks"]))
            if k < 6:
                continue
            gaps = [float(r[f"ICI{i}"]) for i in range(1, k)]
            if min(gaps) <= 0.015:
                continue
            if any(all(abs(a - b) <= 0.002 for a, b in zip(gaps, prev)) for prev in seen2[(clan, d, k)]):
                continue
            seen2[(clan, d, k)].append(gaps)
            log_last = math.log(gaps[-1])
            log_int = math.log(statistics.median(gaps[3:-1]))
            by_clan[clan].append({
                "date": d, "year": d[:4], "k": k,
                "ctype": (r.get("coda_type") or "").strip(),
                "x_open": math.log(statistics.median(gaps[:3])),
                "log_last": log_last,
                "log_int": log_int,
                "y_frozen": log_last - math.log(statistics.median(gaps[:-1])),
                "y_disj": log_last - log_int,
            })

    print(f"=== Post-hoc 1: Last-gap shuffle null on y_disjoint ({LAST_GAP_SHUFFLES} shuffles within clan/date/nClicks, seed {SEED}) ===")
    print(f"{'Clan':<6} {'n':>5} {'IntSlp':>7} {'DisjSlp':>8} {'ObsGain':>8} {'NullMean':>9} {'NullP95':>8} {'Tail':>7}")
    for clan, rows in sorted(by_clan.items()):
        res = eval_last_gap_shuffle_null(rows)
        print(
            f"{clan:<6} {len(rows):>5} {res['interior_slope']:>+7.3f} {res['obs_slope']:>+8.4f} "
            f"{res['obs_gain']:>+8.5f} {res['null_mean']:>+9.5f} {res['null_p95']:>+8.5f} {res['upper_tail']:>7.3f}"
        )

    print("\n=== Post-hoc 2: Within-published-coda-type centered slopes (S02) ===")
    print(f"{'Clan':<6} {'n':>5} {'Types':>5} {'RawFroz':>8} {'WtFroz':>8} {'RawDisj':>8} {'WtDisj':>8}")
    for clan, rows in sorted(by_clan.items()):
        _, raw_f = fit_1d([r["x_open"] for r in rows], [r["y_frozen"] for r in rows])
        _, raw_d = fit_1d([r["x_open"] for r in rows], [r["y_disj"] for r in rows])
        wt_f, wt_d, n_types = within_type_slopes(rows)
        print(
            f"{clan:<6} {len(rows):>5} {n_types:>5} {raw_f:>+8.4f} {wt_f:>+8.4f} {raw_d:>+8.4f} {wt_d:>+8.4f}"
        )


if __name__ == "__main__":
    main()
