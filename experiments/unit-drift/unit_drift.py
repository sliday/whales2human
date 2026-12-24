"""Loader for the T-1645 feasibility check: five-click codas by Dominica unit and encounter."""
import collections
import csv
import datetime
import hashlib

import numpy as np
import openpyxl

SHA = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
SHA_S01 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
EC1 = set("ADFJNRSTUV")
EARLY, LATE = range(2005, 2011), range(2014, 2020)
MIN_CODAS = 5
SAME_MS = 2.0
JOIN_DAYS = 3  # dates of one unit at most this far apart are one encounter; 0 counts every date


def load(path, years, days=JOIN_DAYS):
    """Five-click Dominica codas of single EC1 units: (unit, first date of the encounter, four gaps in ms)."""
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA:
        raise SystemExit("workbook differs from S28V v1")
    sheet = openpyxl.load_workbook(path, read_only=True, data_only=True)["FULL"]
    rows = sheet.iter_rows(values_only=True)
    head = next(rows)
    at = {name: i for i, name in enumerate(head)}
    out = []
    for r in rows:
        if r[at["LocName"]] != "DOM" or r[at["NumClicks"]] != 5 or r[at["Year"]] not in years:
            continue
        unit = r[at["SGUnit"]] or r[at["FVUnit"]]
        unit = "A" if unit in ("A1", "A1/2") else unit
        gaps = [r[at[f"ICI{k}"]] for k in range(1, 5)]
        if unit in EC1 and all(isinstance(g, (int, float)) and g > 0 for g in gaps):
            out.append((unit, tuple(r[at[k]] for k in ("Year", "Month", "Day")), 1000 * np.array(gaps, float)))
    return join(drop_copies(out), days)


def join(codas, days):
    """Name every coda by the first date of its unit's encounter. An encounter ends at a break of more than `days` days."""
    first = {}
    for unit in {c[0] for c in codas}:
        dates = sorted({c[1] for c in codas if c[0] == unit})
        for k, d in enumerate(dates):
            near = k and (datetime.date(*map(int, d)) - datetime.date(*map(int, dates[k - 1]))).days <= days
            first[unit, d] = first[unit, dates[k - 1]] if near else d
    return [(u, first[u, d], g) for u, d, g in codas]


def drop_copies(codas):
    """One coda per rhythm and date. A rhythm credited to two units on one date is dropped."""
    days = collections.defaultdict(list)
    for c in codas:
        days[c[1]].append(c)
    kept = []
    for rows in days.values():
        g = np.array([c[2] for c in rows])
        same = (np.abs(g[:, None] - g[None]) < SAME_MS).all(2)
        units = np.array([c[0] for c in rows])
        for i, c in enumerate(rows):
            if not same[i, :i].any() and not (same[i] & (units != units[i])).any():
                kept.append(c)
    return kept


def centroids(path):
    """Median gaps (ms) of each labelled five-click type in S01, 2005-2010 only."""
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA_S01:
        raise SystemExit("DominicaCodas.csv differs from S01")
    types = collections.defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["nClicks"] == "5" and int(r["Date"][-4:]) in EARLY and "NOISE" not in r["CodaType"] \
                    and r["Unit"] in EC1:
                types[r["CodaType"]].append([1000 * float(r[f"ICI{k}"]) for k in range(1, 5)])
    return {t: np.median(v, 0) for t, v in types.items() if len(v) >= 20}


def rhythm(gaps, cents):
    """Nearest type centroid, or None beyond 150 ms (Euclidean over the four gaps)."""
    dist = {t: np.linalg.norm(gaps - c) for t, c in cents.items()}
    best = min(dist, key=dist.get)
    return best if dist[best] < 150 else None


def day_means(codas, kind, cents, shares=False):
    days = collections.defaultdict(list)
    for unit, date, gaps in codas:
        if rhythm(gaps, cents) == kind:
            days[unit, date].append(1000 * gaps / gaps.sum() if shares else gaps)
    return {k: np.mean(v, 0) for k, v in days.items() if len(v) >= MIN_CODAS}


def linked(days):
    """Largest set of units joined through shared years; only these can be compared."""
    best = set()
    for start in sorted({u for u, _ in days}):
        group = {start}
        while True:
            years = {d[0] for u, d in days if u in group}
            wider = {u for u, d in days if d[0] in years}
            if wider == group:
                break
            group = wider
        best = max(best, group, key=len)
    return best


def counts(days):
    c = collections.Counter((u, d[0]) for u, d in days)
    return " ".join(f"{u}{y}:{n}" for (u, y), n in sorted(c.items()))
