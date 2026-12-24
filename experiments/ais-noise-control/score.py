#!/usr/bin/env python3
"""Recount for theories/current/ais-quiet-windows-and-openwhale.md. Standard library only.

1. daily_431d_summary.csv: share of quiet, middle and noisy minutes.
2. minute_validation_2d.csv: rank correlation of the ship index with measured sound over every minute, with time shifts.
3. The same table: how its labels relate to loudness.

Usage: python3 -I experiments/ais-noise-control/score.py
"""
from __future__ import annotations

import csv
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _ranks(xs: list[float]) -> list[float]:
    n = len(xs)
    order = sorted(range(n), key=lambda i: xs[i])
    out = [0.0] * n
    i = 0
    while i < n:
        j = i + 1
        while j < n and xs[order[j]] == xs[order[i]]:
            j += 1
        avg_r = 0.5 * (i + j - 1) + 1.0
        for k in range(i, j):
            out[order[k]] = avg_r
        i = j
    return out


def spearman(xs: list[float], ys: list[float]) -> float:
    rx, ry = _ranks(xs), _ranks(ys)
    n = len(rx)
    mx = sum(rx) / n
    my = sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def circular_shift_p(xs: list[float], ys: list[float], step_min: int = 20, min_offset: int = 60) -> tuple[float, int, int, float]:
    obs = spearman(xs, ys)
    n = len(xs)
    shifts = [s for s in range(min_offset, n - min_offset + 1, step_min)]
    ge = 0
    for s in shifts:
        r = spearman(xs[s:] + xs[:s], ys)
        if r >= obs:
            ge += 1
    p = (ge + 1) / (len(shifts) + 1)
    return obs, ge, len(shifts), p


def main() -> None:
    # 1. 431-day and 429-day quiet-window totals
    with (HERE / "daily_431d_summary.csv").open(encoding="utf-8") as f:
        d_rows = list(csv.DictReader(f))
    n_days = len(d_rows)
    tot_min = sum(int(r["n_min"]) for r in d_rows)
    q_min = sum(int(r["quiet_or_low_min"]) for r in d_rows)
    m_min = sum(int(r["mod_min"]) for r in d_rows)
    n_min = sum(int(r["noisy_min"]) for r in d_rows)
    assert n_days == 431 and tot_min == 620640, (n_days, tot_min)
    assert q_min + m_min + n_min == tot_min
    print(f"431-day summary: {n_days} days, {tot_min} min | <=-18 dB: {q_min} ({100*q_min/tot_min:.1f}%), "
          f"-18..-12 dB: {m_min} ({100*m_min/tot_min:.1f}%), >-12 dB: {n_min} ({100*n_min/tot_min:.1f}%)")

    omitted = {"20170910", "20220829"}
    d429 = [r for r in d_rows if r["day"] not in omitted]
    t429 = sum(int(r["n_min"]) for r in d429)
    q429 = sum(int(r["quiet_or_low_min"]) for r in d429)
    m429 = sum(int(r["mod_min"]) for r in d429)
    n429 = sum(int(r["noisy_min"]) for r in d429)
    assert len(d429) == 429 and t429 == 617760
    print(f"429-day subset : {len(d429)} days, {t429} min | <=-18 dB: {q429} ({100*q429/t429:.1f}%), "
          f"-18..-12 dB: {m429} ({100*m429/t429:.1f}%), >-12 dB: {n429} ({100*n429/t429:.1f}%)")

    # 2. Minute-by-minute acoustic validation on 20171118 and 20210607
    by_day: dict[str, list[dict[str, str]]] = {}
    with (HERE / "minute_validation_2d.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            by_day.setdefault(r["day"], []).append(r)
    for day in sorted(by_day):
        rows = sorted(by_day[day], key=lambda r: int(r["minute"]))
        ais = [float(r["ais_db"]) for r in rows]
        b40 = [float(r["b_40_100_db"]) for r in rows]
        b100 = [float(r["b_100_500_db"]) for r in rows]
        obs40, ge40, nsh, p40 = circular_shift_p(ais, b40)
        obs100 = spearman(ais, b100)
        print(f"Day {day} ({len(rows)} min): Spearman(ais_db, 40-100 Hz) = {obs40:+.3f} "
              f"({ge40}/{nsh} shifts >= obs, p = {p40:.4f}); 100-500 Hz = {obs100:+.3f}")

    # 3. The labels of this table were chosen by sound
    for day in sorted(by_day):
        loud = {k: [float(r["b_40_100_db"]) for r in by_day[day] if r["label"] == k] for k in ("0.0", "1.0")}
        print(f"Day {day} labels, 40-100 Hz: {len(loud['0.0'])} quiet up to {max(loud['0.0']):.2f} dB, {len(loud['1.0'])} ship from {min(loud['1.0']):.2f} dB")


if __name__ == "__main__":
    main()
