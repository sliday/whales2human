"""Second count from worksheet marks and PCM. Shares only the input reader corpus.py."""
import hashlib
import json
import runpy
import sys
from itertools import combinations, product
from pathlib import Path
from statistics import median

import numpy as np

reader = runpy.run_path(str(Path(__file__).with_name("corpus.py")))
EMPTY = (-1, -1, -1)


def cohort(tables, ms):
    # Mark cross-file repeats by scanning the sorted first interval.
    rows, sigs = {}, []
    for file, sheet in tables.items():
        rows[file] = {}
        prefixes = {}
        for line in sorted(sheet):
            marks = sheet[line][:5]
            if len(marks) == 5:
                prefixes.setdefault(marks, line)
        for marks, line in prefixes.items():
            rows[file][line] = marks
            gaps = tuple(q-p for p, q in zip(marks, marks[1:]))
            sigs.append((gaps, file, line))
    sigs.sort()
    bad = set()
    width = 5 if ms == 60 else 6
    for i, (x, a, j) in enumerate(sigs):
        for y, b, k in sigs[i+1:]:
            if y[0]-x[0] > 2*ms:
                break
            if a == b or a[:width] != b[:width]:
                continue
            if max(abs(p-q) for p, q in zip(x, y)) <= 2*ms:
                bad.update(((a, j), (b, k)))
    for name, group in rows.items():
        candidates = []
        for i, j in combinations(sorted(group), 2):
            a, b = group[i], group[j]
            if (name, i) in bad or (name, j) in bad or a[0] >= b[4] or b[0] >= a[4]:
                continue
            if all(abs(t-u) >= 6*ms for t, u in combinations(a+b, 2)):
                candidates.append((min(a[0], b[0]), i, j))
        kept = []
        while candidates:
            _, i, j = min(candidates)
            kept.append((i, j, group[i], group[j]))
            candidates = [z for z in candidates if {i, j}.isdisjoint(z[1:])]
        if kept:
            yield name, kept


def solve(x, tracks, ms):
    visible = sum(tracks, ())
    empty = [EMPTY]*6
    if min(visible) < 602*ms or max(visible)+4*ms >= x.size:
        return ((), ()), empty
    kernel = -np.ones(4*ms+1)
    kernel[2*ms] += len(kernel)
    def amplitudes(start, stop):
        return abs(np.correlate(x[start-2*ms:stop+2*ms+1].astype(float), kernel, "valid"))
    def unit(p):
        v = x[p-ms:p+ms+1].astype(float)
        v -= v.mean()
        power = v @ v
        return v/power**.5 if power else None
    known = {}
    for t in visible:
        y = amplitudes(t-2*ms, t+2*ms)
        p = int(y.argmax())+t-2*ms
        v = unit(p)
        if v is None or not y.max() or p in known:
            return ((), ()), empty
        known[p] = (y.max(), np.pad(v, ms//4))
    bank = list(known.values())
    vectors, positions = [], []
    for k, row in enumerate(tracks):
        own, rival = (bank[4:], bank[:4]) if k else (bank[:4], bank[4:])
        interval = sorted([row[j+1]-row[j] for j in range(3)])[1]
        ref = median([h for h, _ in own])
        start = row[0]-600*ms
        levels = amplitudes(start, row[0]-25*ms)
        allowed = levels > 0
        for t in visible:
            allowed &= abs(np.arange(start, start+len(levels))-t) >= 6*ms
        q, xs, used = [], [], 0
        for idx in np.argsort(-levels, kind="stable"):
            if not allowed[idx]:
                continue
            used += 1
            allowed[max(0, idx-6*ms+1):idx+6*ms] = False
            p = int(idx)+start
            y = unit(p)
            if y is not None:
                t = (row[0]-p)/interval
                t = min(t, 1/t)
                l = levels[idx]/ref
                l = min(l, 1/l)
                b = (l+t)/2
                def match(group):
                    return sum(abs(np.correlate(v, y, "valid")).max() for _, v in group)/4
                s, wrong = match(own), match(rival)
                q.append([round(float(u)*10**9) for u in (t, l, b, s, (s+b)/2, (wrong+b)/2)])
                xs.append(p)
            if used == 24:
                break
        positions.append(xs)
        vectors.append(q)
    best, result = [-1]*6, empty[:]
    for (i, a), (j, b) in product(enumerate(positions[0]), enumerate(positions[1])):
        if abs(a-b) < 6*ms:
            continue
        for m, (u, v) in enumerate(zip(vectors[0][i], vectors[1][j])):
            if u+v == best[m]:
                result[m] = EMPTY
            if u+v > best[m]:
                best[m], result[m] = u+v, (a, b, min(u, v))
    return positions, result


def verify(data):
    ledger, thresholds = [], {}
    for panel, ms in (("S04", 60), ("Remote", 96)):
        selected = list(cohort(reader["sheets"](data, panel), ms))
        records = []
        for name, cases in selected:
            raw = reader["pcm"](data, panel, name)
            for ch, x in enumerate(raw.T, 1):
                for i, j, a, b in cases:
                    answer = sorted((a, b), key=lambda z: z[1:])
                    peaks, picks = solve(x, tuple(z[1:] for z in answer), ms)
                    places, prior = solve(x, tuple(sorted((a[:4], b[:4]))), ms)
                    ledger.append([name, i, j, ch, peaks, places, picks, prior])
                    if ch != 1:
                        continue
                    hits = [max(abs(guess[d]-answer[d][0]) for d in (0, 1)) <= 2*ms
                            and guess != EMPTY for guess in picks]
                    records.append((hits, picks, prior))
        print(panel, len(records), "pairs T L B S H W", *map(sum, zip(*(r[0] for r in records))))
        for k in (4, 2):
            ordered = sorted(c[k][2] for _, _, c in records)
            limit = thresholds.setdefault(k, ordered[-1-len(ordered)//10])
            issued = [r for r in records if r[1][k][2] > limit]
            print("H" if k == 4 else "B", limit, sum(v > limit for v in ordered), len(issued),
                  sum(r[0][k] for r in issued))
    payload = json.dumps(sorted(ledger), separators=(",", ":")).encode()
    print("decision digest", hashlib.sha256(payload).hexdigest())


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
