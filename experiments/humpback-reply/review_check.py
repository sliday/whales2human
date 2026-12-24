"""Reviewer's recount, written from the text of plan.md. Imports nothing from the study.

python3 -I review_check.py TABLES SMALL      (numpy only, about a minute)

Differences from the study: own clock search, own loudness measure (whole call,
background = the median of the quietest quarter of each band), exact chance over all moves.
Also: only the time in which every whale of the group carried a tag ("Validation"),
and the published 100 s number read as "every call to the next call of another whale".
"""
import csv
import sys

import numpy as np

TABLES, SMALL = sys.argv[1:3]
GROUPS = dict(A=["mn25_176a", "mn25_176b"], B=["mn24_202a", "mn24_202b"],
              C=["mn25_174a", "mn25_174b", "mn25_174c"], D=["mn23_204b", "mn23_204c"],
              E=["mn23_201a", "mn23_201b", "mn23_201c"])
MOVES = [s * k / 2 for k in range(16, 33) for s in (-1, 1)]
LOUDEST = ("focal", "pfocal")


def table(tag):
    with open(f"{TABLES}/{tag}_focal_classification_final.csv", encoding="utf-8-sig") as f:
        return [dict(raw=float(r["Call start time"]), dur=float(r["Duration"]), who=r["Acoustic assignment"].strip(),
                     period=r["Validation period"].strip()) for r in csv.DictReader(f)]


def clock(a, b):
    """Offset of b against a: 0.2 s steps, the commonest, then the median within 1 s."""
    d = np.subtract.outer([r["raw"] for r in b], [r["raw"] for r in a]).ravel()
    k = np.rint(d / 0.2).astype(int)
    top = np.bincount(k - k.min()).argmax() + k.min()
    return np.median(d[np.abs(d - 0.2 * top) < 1])


def picture(x):
    n = (len(x) - 512) // 128 + 1
    if n < 2:
        return None
    w = np.hanning(512)
    p = np.array([np.abs(np.fft.rfft(w * x[128 * i:128 * i + 512])) ** 2 for i in range(n)])
    f = np.fft.rfftfreq(512, 1 / 4000)
    return p[:, (f >= 62) & (f <= 1550)]


def margin(x, y):
    """dB of x over y in the cells that stand 10 dB above the background in either copy."""
    P, Q = picture(x), picture(y)
    if P is None or Q is None:
        return None
    n = [np.median(np.sort(Z, 0)[:max(1, len(Z) // 4)], 0) + 1e-30 for Z in (P, Q)]
    L = [np.log10(Z / m + 1e-2) for Z, m in zip((P, Q), n)]
    best = (-9, 0)
    for s in range(-10, 11):
        i, j = max(s, 0), max(-s, 0)
        m = min(len(P) - i, len(Q) - j)
        if m >= 0.6 * min(len(P), len(Q)) and m > 1:
            best = max(best, (np.corrcoef(L[0][i:i + m].ravel(), L[1][j:j + m].ravel())[0, 1], s))
    i, j = max(best[1], 0), max(-best[1], 0)
    m = min(len(P) - i, len(Q) - j)
    P, Q = P[i:i + m], Q[j:j + m]
    k = (P > 10 * n[0]) | (Q > 10 * n[1])
    if k.sum() < 10:
        return None
    return 10 * np.log10(max((P - n[0])[k].sum(), 1e-20) / max((Q - n[1])[k].sum(), 1e-20))


def load(g):
    tags = GROUPS[g]
    M = {t: table(t) for t in tags}
    for t in tags:
        o = 0 if t == tags[0] else clock(M[tags[0]], M[t])
        for r in M[t]:
            r["t"] = r["raw"] - o
            r["name"] = "%.1f_%.1f" % (r["raw"], r["dur"])
    M = {t: sorted((r for r in M[t] if r["period"] != "Separate"), key=lambda r: r["t"]) for t in tags}
    snd = {} if g == "A" else {t: np.load(f"{SMALL}/{t}.npz", allow_pickle=False) for t in tags}
    calls, dropped = {t: [] for t in tags}, 0
    for t in tags:
        for r in M[t]:
            if r["who"] not in LOUDEST:
                continue
            db, copies, twice = [], 0, False
            for u in tags:
                near = [q for q in M[u] if abs(q["t"] - r["t"]) <= .5] if u != t else []
                low = [q for q in near if q["who"] not in LOUDEST]
                twice |= bool(near) and not low
                if low:
                    copies += 1
                    q = min(low, key=lambda q: abs(q["t"] - r["t"]))
                    if snd and r["name"] in snd[t] and q["name"] in snd[u]:
                        d = margin(snd[t][r["name"]], snd[u][q["name"]])
                        if d is not None:
                            db.append(d)
            if twice:
                dropped += 1
                continue
            m = min(db) if db else (np.nan if copies else np.inf)
            calls[t].append((r["t"], r["t"] + r["dur"], m, r["period"] == "Validation"))
    return M, {t: np.array(calls[t], float).reshape(-1, 4) for t in tags}, dropped


def directions(M, calls, only=None):
    """(X, Y, lo, hi): does Y start after X?"""
    for x in calls:
        for y in calls:
            if x == y:
                continue
            tx, ty = ([r["t"] for r in M[z] if only is None or r["period"] == only] for z in (x, y))
            if not tx or not ty:
                continue
            lo, hi = max(tx[0], ty[0]), min(tx[-1], ty[-1])
            yield [Z[(Z[:, 0] >= lo) & (Z[:, 0] <= hi) & ((Z[:, 3] == 1) if only else True)]
                   for Z in (calls[x], calls[y])] + [lo, hi]


def test(dirs, clear):
    n = o = 0
    table_ = []
    for X, Y, lo, hi in dirs:
        s, end = [], -np.inf
        for a, b, m, _ in Y:
            if a - end >= 10 and lo + 60 <= a <= hi - 60 and (m >= 6 or not clear):
                s.append(a)
            end = max(end, b)
        X = X[X[:, 2] >= 6] if clear else X
        s = np.array(s)

        def heard(k):
            """moving X by k is the same as looking at the start minus k"""
            if not len(s) or not len(X):
                return 0
            q = (s - k)[:, None]
            return int(((X[None, :, 0] < q) & (q - X[None, :, 1] <= 5)).any(1).sum())
        n += len(s)
        o += heard(0)
        table_.append([heard(k) for k in MOVES])
    # exact spread of the sum when every direction gets its own move
    p = np.ones(1)
    for r in table_:
        p = np.convolve(p, np.bincount(r) / len(r))
    e = np.mean(table_, 1).sum()
    return "starts %4d  heard %3d  chance %6.1f  ratio %5.2f  p %.4f" % (n, o, e, o / e if e else np.nan, p[o:].sum())


D = {g: load(g) for g in GROUPS}
print("Calls with a caller, and how many of them while EVERY whale of the group had a tag")
for g, (M, c, d) in D.items():
    Z = np.vstack(list(c.values()))
    f = Z[np.isfinite(Z[:, 2]), 2]
    print("  %s  calls %4d  dropped %2d  all tagged %3d (%2.0f%%)  clear %3d  median margin %s  under 0 dB %s" % (
        g, len(Z), d, Z[:, 3].sum(), 100 * Z[:, 3].mean(), (Z[:, 2] >= 6).sum(),
        "%.1f" % np.median(f) if len(f) else "-", "%.0f%%" % (100 * (f < 0).mean()) if len(f) else "-"))
Z = np.vstack([z for g in D for z in D[g][1].values()])
print("  all  %d, all tagged %d" % (len(Z), Z[:, 3].sum()))
print("\nMain comparison, all periods as in the study")
print("  all calls, A-E      ", test([q for g in D for q in directions(*D[g][:2])], False))
print("  clear calls, B and C", test([q for g in "BC" for q in directions(*D[g][:2])], True))
for g in D:
    print("  %s, all calls        " % g, test(directions(*D[g][:2]), False))
print("\nOnly while every whale of the group had a tag (not in the plan)")
print("  all calls, A-E      ", test([q for g in D for q in directions(*D[g][:2], "Validation")], False))
print("  clear calls, B and C", test([q for g in "BC" for q in directions(*D[g][:2], "Validation")], True))

print("\n100 s, two readings of the published number")
ch = near = n = hit = 0
rng = np.random.default_rng(1)
far = np.zeros((200, 2))
for g in D:
    for X, Y, lo, hi in directions(*D[g][:2]):
        x, y = X[:, 0], np.sort(Y[:, 0])

        def nxt(x):
            i = np.searchsorted(y, x, "right")
            k = i < len(y)
            return np.array([k.sum(), (y[i[k]] - x[k] <= 100).sum()])
        a = nxt(x)
        n, hit = n + a[0], hit + a[1]
        far += [nxt(lo + (x - lo + rng.uniform(0, hi - lo)) % (hi - lo)) for _ in range(200)]
        for t in x:                         # last call of X before a call of Y
            later = np.concatenate([x[x > t], y[y > t]])
            if len(later) and later.min() in y:
                ch += 1
                near += later.min() - t <= 100
print("  only where the caller changes                 %.2f" % (near / ch))
print("  every call to the next call of the other      %.2f   moved anywhere %.2f" % (hit / n, (far[:, 1] / far[:, 0]).mean()))
