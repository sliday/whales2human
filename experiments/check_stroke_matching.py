"""Recount T-354 from A forward and check both signed errors in every --cases line."""
import hashlib
import sys
from bisect import bisect_left
from math import isfinite
from pathlib import Path

import numpy as np
import rdata

path = Path(sys.argv[1])
assert hashlib.sha256(path.read_bytes()).hexdigest() == (
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
raw = rdata.read_rda(path)
tags = {}
for row, (r, baseline) in enumerate(zip(raw["mtab"].itertuples(), raw["fitBool_baseline"],
                                        strict=True), 1):
    tags.setdefault(r.ind[5:], []).append((round(r.datetime * 1000), row, baseline,
                                          r.depth_first, r.fluken, r.BUZZ_pres))


def history(window):
    if len(window) != 5 or window[-1][0] - window[0][0] != 240000:
        return
    _, _, masks, depths, strokes, marks = zip(*window)
    if not all(masks) or not all(map(isfinite, depths)) or depths[-1] < 100:
        return
    if not all(v in (0, 1) for v in marks[:-1]):
        return
    if not all(v >= 0 and float(v).is_integer() for v in strokes[:-1]):
        return
    step = depths[-1] - depths[-2]
    return [depths[-1], depths[-1]-depths[0], abs(step), step, *strokes[:4], *marks[:4]]


cases = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith("case "):
        _, name, a, b, *values = line.split()
        key = (name, int(a), int(b))
        assert key not in cases
        cases[key] = list(map(float, values))

rows = []
for k, (a, b) in enumerate([("241a", "241b"), ("244a", "245a"),
                            ("255b", "255c"), ("259a", "259b")]):
    for sender, receiver in [(a, b), (b, a)]:
        A, B = sorted(tags[sender]), sorted(tags[receiver])
        starts = [r[0] for r in B]
        for j in range(4, len(A)):
            u = history(A[j-4:j+1])
            i = bisect_left(starts, A[j][0] + 30000)
            if not u or i < 4 or i >= len(B) or starts[i] >= A[j][0] + 90000:
                continue
            v = history(B[i-4:i+1])
            if v and isfinite(B[i][4]):
                key = (sender, A[j-1][1], B[i][1])
                x = u[:-1] + v + [starts[i]-A[j][0], abs(u[0]-v[0])]
                rows.append((k, key, x, B[i][4], u[-1], u[7]-np.mean(u[4:7]),
                             v[7]-np.mean(v[4:7])))

for fold in range(4):
    train = [r for r in rows if r[0] != fold]
    x = np.array([r[2] for r in train])
    mu, sd = x.mean(0), x.std(0)
    design = np.column_stack((np.ones(len(x)), (x-mu)/sd))
    penalty = np.sqrt(10) * np.eye(design.shape[1])[1:]
    targets = np.r_[[r[3] for r in train], np.zeros(len(sd))]
    beta = np.linalg.lstsq(np.vstack((design, penalty)), targets, rcond=None)[0]
    errors = []
    for group, key, features, y, flag, change, prior in rows:
        if group == fold:
            base = max(0, beta[0] + beta[1:] @ ((features-mu)/sd))
            e = [y-base, y-max(0, base+flag*change/10)]
            np.testing.assert_allclose(cases.pop(key), [flag, change, prior, *e],
                                       rtol=0, atol=1e-9)
            errors.append(e)
    print(fold, len(errors), np.mean(np.square(errors), axis=0))
assert not cases
print("checked", len(rows))
