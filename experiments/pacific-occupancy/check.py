#!/usr/bin/env python3
"""Independent recount of S02 occupancy statistics; no imports from score.py."""

import csv
import datetime
import hashlib
import random
import sys
from collections import Counter, defaultdict

SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
REPS = 99_999


def records(path):
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA
    counts = Counter()
    retained = []
    for rec in csv.DictReader(raw.decode("utf-8-sig").splitlines()):
        try:
            day = datetime.date.fromisoformat(rec["date"])
            assert len(rec["date"]) == 10 and day.isoformat() == rec["date"]
        except (ValueError, AssertionError):
            counts["invalid_or_partial_date"] += 1
            continue
        try:
            clicks = int(rec["nclicks"])
        except (ValueError, TypeError):
            counts["noninteger_click_count"] += 1
            continue
        if str(day.year) != rec["year"]:
            counts["date_year_mismatch"] += 1
            continue
        if rec["clan_name"] in ("", "#N/A"):
            counts["unassigned_clan"] += 1
            continue
        if not rec["loc"]:
            counts["missing_locality"] += 1
            continue
        retained.append((rec["clan_name"], rec["loc"], rec["year"], rec["date"], clicks >= 11))
    date_roster = defaultdict(set)
    for c, l, y, d, _ in retained:
        date_roster[(c, l, y)].add(d)
    allowed = {g for g, ds in date_roster.items() if len(ds) >= 5}
    pre_gate_rows = len(retained)
    pre_gate_strata = len(date_roster)
    retained = [r for r in retained if r[:3] in allowed]
    roster = defaultdict(set)
    for c, l, y, d, _ in retained:
        roster[(c, l, y)].add(d)
    assert len(roster) == 11 and sum(map(len, roster.values())) == 91
    assert len({d for ds in roster.values() for d in ds}) == 91
    return retained, counts, pre_gate_rows, pre_gate_strata


def measures(rows):
    groups = sorted({r[:3] for r in rows})
    dates = sorted({(r[:3], r[3]) for r in rows})
    gid = {g: i for i, g in enumerate(groups)}
    did = {d: i for i, d in enumerate(dates)}
    N = [0] * len(groups)
    K = [0] * len(groups)
    cellN = [0] * len(dates)
    cellK = [0] * len(dates)
    group_per_row = []
    cells_per_group = [[] for _ in groups]
    for c, l, y, d, is_long in rows:
        g = (c, l, y)
        j = did[(g, d)]
        i = gid[g]
        N[i] += 1
        K[i] += bool(is_long)
        cellN[j] += 1
        cellK[j] += bool(is_long)
        group_per_row.append(i)
        cells_per_group[i].append(j)
    cells = [[] for _ in groups]
    for j, (g, _) in enumerate(dates):
        cells[gid[g]].append(j)
    p = sum(K) / sum(N)
    tmix = sum(a * (b / a - p) ** 2 for a, b in zip(N, K))
    tdate = 0.0
    for i in range(len(groups)):
        q = K[i] / N[i]
        if q in (0, 1):
            continue
        for j in cells[i]:
            h = cellN[j] * q * (1-q) * (N[i]-cellN[j]) / (N[i]-1)
            if h:
                tdate += (cellK[j] - cellN[j]*q) ** 2 / h
    return groups, dates, N, K, cellN, cellK, group_per_row, cells_per_group, cells, tmix, tdate


def check_randomization(x, reps=REPS):
    groups, dates, N, K, cellN, cellK, group_per_row, cells_per_group, cells, tmix, tdate = x
    r_mix = random.Random(4412026)
    r_date = random.Random(4412027)
    mge = dge = 0
    flatN = sum(N)
    long_total = sum(K)
    for _ in range(reps):
        shuffled = [0] * len(N)
        for idx in r_mix.sample(range(flatN), long_total):
            shuffled[group_per_row[idx]] += 1
        p0 = long_total / flatN
        trial = sum(a * (b / a - p0) ** 2 for a, b in zip(N, shuffled))
        mge += trial >= tmix - 1e-14

        trialK = [[0] * len(cells[i]) for i in range(len(N))]
        positions = [{j: k for k, j in enumerate(cs)} for cs in cells]
        for i, cs in enumerate(cells_per_group):
            for rowpos in r_date.sample(range(N[i]), K[i]):
                trialK[i][positions[i][cs[rowpos]]] += 1
        trial_stat = 0.0
        for i, js in enumerate(cells):
            if K[i] in (0, N[i]):
                continue
            q = K[i] / N[i]
            for local, j in enumerate(js):
                h = cellN[j] * q * (1-q) * (N[i]-cellN[j])/(N[i]-1)
                if h:
                    trial_stat += (trialK[i][local]-cellN[j]*q)**2/h
        dge += trial_stat >= tdate - 1e-14
    return mge, dge


def main(path):
    rows, excluded, pre_gate_rows, pre_gate_strata = records(path)
    summary = measures(rows)
    mge, dge = check_randomization(summary)
    print(f"independent_pre_gate_rows={pre_gate_rows} pre_gate_strata={pre_gate_strata} excluded_by_stratum_gate={pre_gate_rows-len(rows)} exclusions_before_gate={dict(sorted(excluded.items()))}")
    print(f"independent_rows={len(rows)} dates={len(summary[1])} strata={len(summary[0])} long={sum(summary[3])}")
    print(f"independent_mixture_T={summary[-2]:.12g} exceedances={mge}/{REPS} p={(mge+1)/(REPS+1):.8f}")
    print(f"independent_date_T={summary[-1]:.12g} exceedances={dge}/{REPS} p={(dge+1)/(REPS+1):.8f}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -I experiments/pacific-occupancy/check.py DATA/pacific_coda_data.csv")
    main(sys.argv[1])
