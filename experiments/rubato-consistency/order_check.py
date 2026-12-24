"""Independent CSV reconstruction and QR check of the order contrast."""
import csv
import hashlib
import sys
from collections import defaultdict
from math import fsum, log, sqrt
from pathlib import Path
from statistics import mean


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b))


def qr(rows):
    # Modified Gram-Schmidt, then back substitution.
    basis, upper = [], []
    for column in zip(*(x for x, _ in rows)):
        v = list(column)
        coefs = []
        for q in basis:
            c = dot(q, v)
            coefs.append(c)
            v = [x-c*y for x, y in zip(v, q)]
        size = sqrt(dot(v, v))
        upper.append(coefs + [size])
        basis.append([x/size for x in v])
    y = [t for _, t in rows]
    b = [0.] * len(basis)
    for j in reversed(range(len(b))):
        tail = fsum(b[k]*upper[k][j] for k in range(j+1, len(b)))
        b[j] = (dot(basis[j], y) - tail) / upper[j][j]
    return b


path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
    raise ValueError("S01 checksum")
segments = defaultdict(list)
with path.open() as stream:
    for line, row in enumerate(csv.DictReader(stream), 2):
        key = row["REC"]
        if key[:6] in "sw106a sw114a sw119a sw061b sw078a sw085a sw090a".split():
            segments[key].append((float(row["TsTo"]), line, row["Whale"],
                                  int(row["nClicks"]), float(row["Duration"])))

folds = defaultdict(list)
for rec, marks in segments.items():
    last, earlier = {}, []
    for t, i, role, count, d in sorted(marks):
        # Remember the last start even when its duration is unusable.
        now = (t, i, role, count, d)
        p = last.get(role)
        last[role] = now
        earlier.append(now)
        if not p or d <= 0:
            continue
        s, _, _, n, length = p
        if n < 3 or length <= 0 or s < t-60 or s+length >= t:
            continue
        candidates = [(a+v, -a, -j, voice, v) for a, j, voice, m, v in earlier
                      if voice != role and m == n and s < a and v > 0]
        h = max((r for r in candidates if t-10 <= r[0] <= t-.3), default=None)
        if h is None:
            continue
        _, negstart, _, sender, duration = h
        activity = sum(t-10 <= a < t for a, *_ in earlier)
        x = [1, log(length), t-s, t+negstart, n, activity, log(duration)]
        substitutes = [(a+v, -a, -j, v) for a, j, voice, m, v in earlier
                       if voice == sender and n == m and v > 0 and t-60 <= a+v < s]
        z = log(max(substitutes)[3]) if substitutes and -negstart >= s+length else None
        folds[rec[:5]].append((x, log(d), z))

contrasts = []
for day, cases in sorted(folds.items()):
    training = [(x, y) for other in folds if day != other for x, y, _ in folds[other]]
    beta = qr(training)
    base = qr([(x[:-1], y) for x, y in training])
    losses = [((dot(base, x[:-1])-y)**2, (dot(beta, x)-y)**2,
               (dot(beta, x[:-1]+[z])-y)**2) for x, y, z in cases if z is not None]
    contrasts.append([mean(col) for col in zip(*losses)])
    print(day, len(cases), len(losses), "worse", sum(h > o for _, h, o in losses))
history, latest, older = map(mean, zip(*contrasts))
print("history, latest, older, difference", *(f"{v:.9f}" for v in
      (history, latest, older, older-latest)))
