"""Second program for five cells of measure.py. It shares no code with it:
own reading of S01, plain loops with np.roll, other seeds, 199 chance sets.
Set D as for measure.py. Same author as the first program.
It reads only the S01 file with the SHA-256 below, prints that sum and stops on any other.

An exchange keeps its two voices with the most codas. Equal counts need a rule, and it moves the result:
"name" keeps the labels that sort last as text, "later" the voices whose first coda came later, which is
what measure.py does. Both are printed. --table prints a SHA-256 of the exchanges built and stops:
    for h in 0 1 2 random; do PYTHONHASHSEED=$h python3 experiments/null-bench/recount.py --table; done"""
import csv
import hashlib
import os
import sys
from itertools import groupby

import numpy as np

STUDIES, SETS = 600, 199
FILE = os.path.join(os.environ.get("D", "."), "S01/sperm-whale-dialogues.csv")
SHA256 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"  # written here, not read from inputs.sha256


def load(tie):
    with open(FILE, "rb") as f:
        raw = f.read()
    found = hashlib.sha256(raw).hexdigest()
    if found != SHA256:
        raise SystemExit(f"{FILE} has SHA-256 {found}, expected {SHA256}: nothing counted")
    table = [r for r in csv.DictReader(raw.decode("utf-8-sig").splitlines())
             if float(r["ICI1"] or 0) > 0]
    table.sort(key=lambda r: (r["REC"], float(r["TsTo"])))
    kept, heard = [], {}
    for rec, group in groupby(table, key=lambda r: r["REC"]):
        part, last = [], None
        chunks = []
        for r in group:
            t = float(r["TsTo"])
            if last is not None and t - last > 60:
                chunks.append(part)
                part = []
            icis = [float(r[f"ICI{k}"] or 0) for k in range(1, 29)]
            part.append((t, r["Whale"], tuple(v for v in icis if v > 0)))
            last = t
        for part in chunks + [part]:
            rank = {"name": lambda w: w, "later": lambda w: min(p[0] for p in part if p[1] == w)}[tie]
            names = sorted({w for _, w, _ in part},  # a set has no fixed order, so ties need the rule
                           key=lambda w: (sum(p[1] == w for p in part), rank(w)))[-2:]
            voices = [[p for p in part if p[1] == w] for w in names]
            if len(voices) < 2 or min(map(len, voices)) < 5:
                continue
            day = rec[2:5]
            calls = [p[2] for v in voices for p in v]

            def known(old):
                return sum(any(len(c) == len(o) and np.abs(
                    np.subtract(c, o)).max() < .002 for o in old)
                    for c in calls)
            if any(known(old) >= max(3, len(calls) / 2)
                   for old in heard.get(day, [])):
                continue
            heard.setdefault(day, []).append(calls)
            start = min(v[0][0] for v in voices)
            size = int((max(v[-1][0] for v in voices) - start) / 5) + 1
            slots = [np.isin(np.arange(size), [int((p[0] - start) / 5)
                                               for p in v]) * 1. for v in voices]
            pace = [np.log([sum(p[2]) for p in v]) for v in voices]
            kept.append((day, slots, pace))
    return kept


def study(kept, which, rng):
    """Caller here, listener from an exchange of another date."""
    out = []
    order = rng.permutation(len(kept))
    for i, j in enumerate(order):
        while kept[i][0] == kept[j][0]:
            j = rng.integers(len(kept))
        x = kept[i][which][rng.integers(2)]
        y = kept[j][which][rng.integers(2)][1:]
        n = min(len(x), len(y) + 1) - 1
        if n >= 4:
            out.append((x[:n], y[:n]))
    return out


def straight(z):
    t = np.arange(len(z))
    return z - np.polyval(np.polyfit(t, z, 1), t)


def digest(kept):
    return hashlib.sha256(b"".join(np.asarray(a).tobytes() for _, slots, pace in kept for a in slots + pace)).hexdigest()


def main(tie):
    kept = load(tie)
    print(f"{len(kept)} exchanges, {len({k[0] for k in kept})} dates; "
          f"{STUDIES} studies, {SETS} chance sets; alarms at .05, per cent")
    rng = np.random.default_rng(77)
    hits = np.zeros(5, int)
    for _ in range(STUDIES):
        calls, codas = study(kept, 1, rng), study(kept, 2, rng)
        seen, null = np.zeros(4), np.zeros((4, SETS))
        for x, y in calls:
            n, y = len(x), y - y.mean()
            far = [s for s in range(1, n) if min(s, n - s) >= 6] or [0]
            seen[:2] += x @ y
            for k in range(SETS):
                null[0, k] += np.roll(x, rng.choice(far)) @ y
                null[1, k] += np.roll(x, rng.integers(n)) @ y
        score = []
        for x, y in codas:
            y = y - y.mean()
            seen[2:] += x @ y
            for k in range(SETS):
                null[2, k] += np.roll(x, rng.integers(1, len(x))) @ y
                null[3, k] += rng.permutation(x) @ y
            score.append(straight(x) @ straight(y))
        flip = np.array([sum(s * rng.choice((-1, 1)) for s in score)
                         for _ in range(SETS)])
        high = (null >= seen[:, None] - 1e-9).sum(1)
        hits[:4] += (1 + high) / (SETS + 1) <= .05 + 1e-9
        hits[4] += (1 + (flip >= sum(score) - 1e-9).sum()) / (SETS + 1) \
            <= .05 + 1e-9
    for name, h in zip(("calls, turned, 30 s left out",
                        "calls, turned, all shifts and the true one",
                        "coda length, turned", "coda length, shuffled",
                        "coda length, signs of exchanges flipped"), hits):
        print(f"  {name:44s}{100*h/STUDIES:5.1f}")


if __name__ == "__main__":
    load("name")  # stops here on another file
    print(f"S01/sperm-whale-dialogues.csv verified, SHA-256 {SHA256}")
    if "--table" in sys.argv:
        print("exchanges built:", *(f"{tie} {digest(load(tie))[:16]}" for tie in ("name", "later")))
        raise SystemExit
    for tie, text in (("name", "by label as text"), ("later", "the voice that began later, as in measure.py")):
        print(f"equal counts of codas: {text}")
        main(tie)
