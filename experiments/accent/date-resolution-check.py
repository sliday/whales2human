#!/usr/bin/env python3
"""Recount the S02 sensitivity from a pandas table and NumPy length-pair arrays."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd


PIN = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
LENGTHS = range(4, 11)
METRICS = ("speed", "last", "first")
LEFT, RIGHT = np.asarray(list(itertools.permutations(range(7), 2))).T
KEY = ["clan_name", "day", "year", "nclicks"]


def aggregate(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("unexpected S02 v2 digest")
    source = pd.read_csv(path, low_memory=False)
    source = source[(source.date.str.len().eq(10) | source.date.eq("1992"))
                    & source.clan_name.notna()].copy()
    source["year"] = source.date.str[:4].astype(int)
    source["day"] = source["loc"] + source.date
    chunks = []
    for length in LENGTHS:
        rows = source.loc[source.nclicks.eq(length)]
        gaps = rows[[f"ICI{i}" for i in range(1, length)]].to_numpy(float)
        valid = np.isfinite(gaps).all(axis=1) & (gaps > 0).all(axis=1)
        keep, gaps = rows.loc[valid, KEY].copy(), gaps[valid]
        keep["speed"] = np.log(gaps.mean(axis=1))
        keep["last"] = np.log(gaps[:, -1] / gaps[:, :-1].mean(axis=1))
        keep["first"] = np.log(gaps[:, 0] / gaps[:, 1:].mean(axis=1))
        chunks.append(keep)
    calls = pd.concat(chunks)
    cells = calls.groupby(KEY).agg(**{
        **{name: (name, "mean") for name in METRICS},
        "count": ("speed", "size"),
    }).reset_index()
    return calls, cells.loc[cells["count"].ge(3)]


def sums_by_clan(early, late):
    x, y = early[:, LEFT], late[:, RIGHT]
    shared = np.isfinite(x) & np.isfinite(y)
    x, y = np.where(shared, x, 0.0), np.where(shared, y, 0.0)
    norm = np.sqrt((x * x).sum() * (y * y).sum())
    pool = (x * y).sum(axis=1) / norm

    count = shared.sum(axis=0)
    take = count >= 4
    x, y, shared = x[:, take], y[:, take], shared[:, take]
    x = np.where(shared, x - x.sum(axis=0) / count[take], 0.0)
    y = np.where(shared, y - y.sum(axis=0) / count[take], 0.0)
    scale = np.sqrt((x * x).sum(axis=0) * (y * y).sum(axis=0))
    defined = scale > 0
    pearson = (x[:, defined] * y[:, defined] / scale[defined]).mean(axis=1)
    return {"pooled": pool, "pearson": pearson}


def summarize(cells, measure, *, permutations=False):
    early = cells[cells.year.le(1995)]
    late = cells[cells.year.ge(1999)]
    clans = sorted(set(early.clan_name) & set(late.clan_name))

    def grid(frame):
        values = (frame.pivot_table(index="clan_name", columns="nclicks", values=measure)
                  .reindex(index=clans, columns=LENGTHS).to_numpy())
        return values - np.nanmean(values, axis=0)

    a, b = grid(early), grid(late)
    parts = sums_by_clan(a, b)
    observed = {name: float(values.sum()) for name, values in parts.items()}
    if not permutations:
        return observed
    shuffles = [sums_by_clan(a, b[list(order)]) for order in itertools.permutations(range(len(clans)))]
    stats = {}
    for method, r in observed.items():
        values = np.array([row[method].sum() for row in shuffles])
        stats[method] = {"r": r, "null_mean": float(values.mean()),
                         "null95": float(np.quantile(values, 0.95)),
                         "p": float((values >= r - 1e-12).mean()),
                         "contributions": dict(zip(clans, parts[method].tolist()))}

    def as_dict(array):
        return {clan: [None if np.isnan(v) else float(v) for v in row]
                for clan, row in zip(clans, array)}

    return {"n_cells": len(cells), "early": as_dict(a), "late": as_dict(b), "stats": stats}


def recount(path):
    calls, cells = aggregate(path)
    year_only = cells.day.str.endswith("1992")
    exact = cells[~year_only]
    candidates = calls[calls.clan_name.eq("SH") & calls.year.le(1995)
                       & ~calls.day.str.endswith("1992")].groupby("day").size()
    sh = exact[exact.clan_name.eq("SH") & exact.year.le(1995)]
    candidates = candidates[candidates.between(8, 18) & candidates.index.isin(sh.day)]
    output = {
        "measures": {},
        "qualified_1992": (cells.loc[year_only, ["nclicks", "count"]]
                           .sort_values("nclicks").values.tolist()),
    }
    for measure in METRICS:
        base = summarize(exact, measure, permutations=True)
        added = summarize(cells, measure, permutations=True)
        omit = []
        for day, count in candidates.items():
            excluded = exact.clan_name.eq("SH") & exact.day.eq(day)
            values = summarize(exact[~excluded], measure)
            deltas = {name: shift - base["stats"][name]["r"] for name, shift in values.items()}
            omit.append({"calls": int(count), "cells": int(excluded.sum()), "delta": deltas})
        deletions = {
            clan: {"base": summarize(exact[exact.clan_name.ne(clan)], measure),
                   "added": summarize(cells[cells.clan_name.ne(clan)], measure)}
            for clan in base["early"]
        }
        output["measures"][measure] = {
            "base": base, "added": added, "controls": omit, "clan_deletions": deletions,
        }
    return output


def compare(expected, observed, label="result"):
    if isinstance(expected, dict) and isinstance(observed, dict) and expected.keys() == observed.keys():
        return sum(compare(value, observed[key], f"{label}.{key}") for key, value in expected.items())
    if isinstance(expected, list) and isinstance(observed, list) and len(expected) == len(observed):
        return sum(compare(a, b, f"{label}[{i}]") for i, (a, b) in enumerate(zip(expected, observed)))
    if isinstance(expected, float) and isinstance(observed, float):
        if math.isclose(expected, observed, rel_tol=0, abs_tol=1e-10):
            return 1
    elif type(expected) is type(observed) and expected == observed:
        return 1
    raise SystemExit(f"{label}: scorer {expected!r}; independent recount {observed!r}")


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit("usage: python -I date-resolution-check.py S02_V2.csv [SCORER_JSON]")
    source = Path(sys.argv[1])
    check = recount(source)
    if len(sys.argv) == 3:
        reference = Path(sys.argv[2]).read_bytes()
    else:
        scorer = Path(__file__).with_name("date-resolution.py")
        reference = subprocess.check_output([sys.executable, "-I", "-X", "utf8", str(scorer), str(source)])
    n = compare(json.loads(reference), check)
    print(f"Matched {n} values across all three measurements, including both estimands, "
          "era cells, clan contributions and all omissions.")


if __name__ == "__main__":
    main()
