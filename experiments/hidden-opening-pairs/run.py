"""Withhold the two first marks. See plan.md for the decision and controls."""
import argparse
import hashlib
import json
import runpy
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, pairwise, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
io = runpy.run_path(str(HERE / "corpus.py"))
model = runpy.run_path(str(HERE / "search.py"))
METHODS = model["METHODS"]
MS = {"S04": 60, "Remote": 96}


def date(name):
    if name.startswith("sw"):
        return "2018-05-20" if name.startswith("sw140") else "2018-05-23"
    if name.startswith("CETI22"):
        return "2022-07-09"
    d = dict(zip("070 086 104 109 116 157 184 192 205 221 225 232".split(),
                 (1, 2, 3, 4, 4, 7, 10, 10, 13, 13, 13, 15))).get(name[7:])
    return f"2023-03-{d:02}" if d else "2023-undated"


def cases(tables, panel):
    ms = MS[panel]
    counts = Counter()
    calls = defaultdict(dict)
    for name, rows in tables.items():
        seen = set()
        for i, row in sorted(rows.items()):
            counts["rows"] += 1
            if len(row) < 5:
                continue
            counts["five"] += 1
            t = row[:5]
            if any(a >= b for a, b in pairwise(t)):
                raise ValueError(f"Unordered marks {name} {i}")
            if t in seen:
                counts["duplicate"] += 1
                continue
            seen.add(t)
            calls[name][i] = t
    flagged = set()
    for a, b in combinations(calls, 2):
        if a[:5 if panel == "S04" else 6] != b[:5 if panel == "S04" else 6]:
            continue
        x, y = np.diff(list(calls[a].values())), np.diff(list(calls[b].values()))
        i, j = np.where(abs(x[:, None]-y).max(axis=2) <= 2*ms)
        flagged.update((a, k) for k in np.array(list(calls[a]))[i])
        flagged.update((b, k) for k in np.array(list(calls[b]))[j])
    counts["flagged_rows"] = len(flagged)
    accepted = defaultdict(list)
    for name, rows in calls.items():
        used = set()
        overlaps = [(min(rows[i][0], rows[j][0]), i, j) for i, j in combinations(rows, 2)
                    if max(rows[i][0], rows[j][0]) < min(rows[i][-1], rows[j][-1])]
        for _, i, j in sorted(overlaps):
            counts["overlaps"] += 1
            if (name, i) in flagged or (name, j) in flagged:
                counts["flag"] += 1
            elif min(np.diff(sorted(rows[i]+rows[j]))) < 6*ms:
                counts["close"] += 1
            elif {i, j} & used:
                counts["reuse"] += 1
            else:
                used.update((i, j))
                accepted[name].append((i, j, rows[i], rows[j]))
                counts["kept"] += 1
    print(panel, len(tables), "sheets", len(accepted), "with trials", dict(counts))
    if counts["kept"] != (99 if panel == "S04" else 124):
        raise ValueError("Unexpected inventory")
    return accepted


def grade(guess, targets, tol):
    i, j, _ = guess
    a, b = targets
    if i < 0:
        return "abstain"
    if abs(i-b) <= tol and abs(j-a) <= tol:
        return "swap"
    return ("miss", "one", "both")[int(abs(i-a) <= tol)+int(abs(j-b) <= tol)]


def score_case(x, ms, name, trial, channel):
    i, j, a, b = trial
    # Canonical order is derived independently in each task using visible marks only.
    first, second = sorted((a, b), key=lambda r: r[1:5])
    hidden, peaks = model["search"](x, [first[1:5], second[1:5]], ms)
    control, decoys = model["search"](x, sorted((a[:4], b[:4])), ms)
    targets = first[0], second[0]
    possible = any(abs(u-v) >= 6*ms and abs(u-targets[0]) <= 2*ms and abs(v-targets[1]) <= 2*ms
                   for u, v in product(*peaks))
    status = {k: grade(g, targets, 2*ms) for k, g in hidden.items()}
    h = hidden["H"]
    clean = all(np.max(np.abs(x[t-3*ms:t+3*ms+1].astype(int))) < .999*32768 for t in a+b)
    group = name[:10] if name.startswith("CETI") else name
    # Canonical audit row includes both shortlists, every pick and its confidence.
    record = [name, i, j, channel, peaks, decoys, list(hidden.values()), list(control.values())]
    return dict(name=name, group=group, ids=(i, j), channel=channel, status=status,
                hidden=hidden, control=control, possible=possible, clean=clean, record=record,
                order=h[0] >= 0 and (h[0] < h[1]) == (targets[0] < targets[1]),
                earlier=targets[0] < targets[1])


def counts(rows):
    return {k: sum(r["status"][k] == "both" for r in rows) for k in METHODS}


def contrast(rows):
    c = counts(rows)
    rival = max("TLB", key=c.get)
    return rival, Fraction(c["H"]-c[rival], len(rows))


def describe(label, rows):
    print(label, len(rows), *counts(rows).values(),
          sum(r["possible"] for r in rows), sum(r["order"] for r in rows),
          sum(r["earlier"] for r in rows))


def summary(panel, rows):
    print("set N", *METHODS, "available H-order second-order")
    describe(panel, rows)
    for key in (lambda r: date(r["name"]), lambda r: r["name"][:6]):
        for value in sorted(set(map(key, rows))):
            describe(value, [r for r in rows if key(r) == value])
    if panel == "S04":
        describe("no-sw140b", [r for r in rows if not r["name"].startswith("sw140b")])
    describe("unclipped", [r for r in rows if r["clean"]])
    rival, gain = contrast(rows)
    c = counts(rows)
    print("H outcomes", dict(Counter(r["status"]["H"] for r in rows)))
    for k in ("T", "L", "B", "W"):
        joint = Counter((r["status"]["H"] == "both", r["status"][k] == "both") for r in rows)
        print("H-only, rival-only vs", k, joint[True, False], joint[False, True])
    drops = []
    for group in sorted({r["group"] for r in rows}):
        describe(group, [r for r in rows if r["group"] == group])
        drops.append((contrast([r for r in rows if r["group"] != group])[1], group))
    print("best baseline", rival, "gain", round(float(gain), 6),
          "omission limits", [(round(float(g), 6), group) for g, group in (min(drops), max(drops))])
    if len(rows) < 50 or len({r["name"] for r in rows}) < 5:
        return "unresolved"
    ok = (2*c["H"] >= len(rows) and gain >= Fraction(1, 10)
          and c["H"] > c["W"] and min(drops)[0] > 0)
    return "pass" if ok else "retire"


def diagnostic(rows, cutoffs):
    for k in ("H", "B"):
        if k not in cutoffs:
            scores = sorted((r["control"][k][2] for r in rows), reverse=True)
            cutoffs[k] = scores[len(scores)//10]
        cutoff = cutoffs[k]
        extra = sum(r["control"][k][2] > cutoff for r in rows)
        issued = [r for r in rows if r["hidden"][k][2] > cutoff]
        exact = counts(issued)[k]
        print(k, "cutoff", cutoff, "extra issued exact total", extra, len(issued), exact, len(rows),
              "both gates", 10*extra <= len(rows) and 2*exact >= len(rows))


def audit(data, details):
    decisions, cutoffs, records = [], {}, []
    for panel in ("S04", "Remote"):
        tables = io["sheets"](data, panel)
        trials = cases(tables, panel)
        rows, other = [], []
        for name, subset in trials.items():
            audio = io["pcm"](data, panel, name)
            for channel, x in enumerate(audio.T, 1):
                for trial in subset:
                    r = score_case(x, MS[panel], name, trial, channel)
                    (rows if channel == 1 else other).append(r)
                    records.append(r["record"])
                    if details:
                        print("case", name, *r["ids"], channel, int(r["possible"]),
                              *r["status"].values(), "H,B hidden/control confidence",
                              *(r[task][k][2] for k in ("H", "B") for task in ("hidden", "control")))
        decisions.append(summary(panel, rows))
        diagnostic(rows, cutoffs)
        if other:
            describe("channel-2", other)
            one = {r["ids"]: r for r in rows if r["name"] == "CETI22-027"}
            print("H both channels, first only, second only, neither",
                  dict(Counter((one[r["ids"]]["status"]["H"] == "both",
                                r["status"]["H"] == "both") for r in other)))
    print("panels", *decisions, "joint", "unresolved" if "unresolved" in decisions else
          "pass" if decisions == ["pass", "pass"] else "retire")
    payload = json.dumps(sorted(records), separators=(",", ":")).encode()
    print("decision digest", hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    audit(args.data, args.details)
