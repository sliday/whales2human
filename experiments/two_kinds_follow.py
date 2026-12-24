"""Does the a sound itself rise with depth, in whales not used before? See two-kinds-follow-plan.md.

python experiments/two_kinds_follow.py INPUTS counts | known | control | score
"""
import collections
import csv
import math
import sys

import numpy as np
from scipy import io, stats

import two_kinds as K

KNOWN = {"ATWOOD": ("sw15_061b",), "FORK": ("sw15_085a",), "PINCHY": ("sw15_090a",)}
NEW = {"TBB": ("sw14_119b", "sw15_091a", "sw15_097a"), "FRUIT": ("sw14_106a",), "JOCASTA": ("sw14_114b", "sw16_133a"), "SAM": ("sw15_091b",),
       "LAIUS": ("sw15_100a", "sw16_134a"), "SOPH": ("sw15_100b",), "LADYO": ("sw16_115b",)}
AGAIN = {"FORK": ("sw15_078a", "sw15_090b")}
HZ = np.arange(5, 43) * 234.375
HALF = .036
MIN_SXX = .5


def rows(root, whales, label="a"):
    """Wearer codas with the manual label, not credited twice: whale, cell (tag and coda type), order, x = ln(1 + depth / 10)."""
    meta = {int(r["codanum"]): r for r in K.table(root, "S58B/codamd.csv")}
    wearer = [r for r in K.table(root, "S19A/retag.csv") if r["Focal"] == "1.0"]
    same, twice = collections.defaultdict(list), set()
    for r in wearer:
        r["k"], r["g"] = int(float(r["codaNUM2018"])), np.array([float(r[f"ICI{i}"]) for i in range(1, 41)])
        same[r["Tag"][2:5], r["nClicks"]].append(r)
    for x in same.values():
        for i, p in enumerate(x):
            for q in x[:i]:
                if p["Tag"] != q["Tag"] and np.abs(p["g"] - q["g"])[:int(p["nClicks"]) - 1].max() <= .002:
                    twice |= {p["k"], q["k"]}
    out = []
    for whale, files in whales.items():
        for f in files:
            name = f"S06/{f}prh{13 if f == 'sw16_134a' else 10}.mat"
            m = io.loadmat(K.checked(root, name), variable_names=["p", "fs"])
            p, fs = m["p"].ravel(), float(m["fs"].ravel()[0])
            for r in sorted((r for r in wearer if r["Tag"] == "sw" + f[5:]), key=lambda r: float(r["TsTo"])):
                c = meta.get(r["k"])
                if c is None or r["k"] in twice or c["handv"] != label or abs(float(c["Duration"]) - float(r["Duration"])) > .001:
                    continue
                z = float(p[int(fs * float(r["TsTo"]))])
                out.append(dict(k=r["k"], whale=whale, cell=(f, c["codatype"]), n=int(r["nClicks"]), z=z, x=math.log(1 + max(z, 0) / 10), t=float(r["TsTo"])))
    return out


def loud(root, rr):
    """y = mean over the coda's clicks of ln(frequency of the loudest column from 1 to 10 kHz). Codas with missing spectra go."""
    x, owner, _, bad = K.spectra(root, rr)
    n = np.bincount(owner, minlength=len(rr))
    y = np.bincount(owner, np.log(HZ[x.argmax(1)]), minlength=len(rr)) / np.maximum(n, 1)
    return [dict(r, y=v) for r, v, m in zip(rr, y, n) if m]


def centred(rr, key):
    v = np.array([r[key] for r in rr], float)
    cells = [r["cell"] for r in rr]
    for c in set(cells):
        m = np.array([d == c for d in cells])
        v[m] -= v[m].mean()
    return v


def slopes(rr, y=None):
    """Per whale: slope of y on x with one level per tag and coda type, and the sum of squares of x."""
    x, y = centred(rr, "x"), centred(rr, "y") if y is None else y
    who = np.array([r["whale"] for r in rr])
    names = [w for w in dict.fromkeys(who) if (x[who == w] ** 2).sum() >= MIN_SXX]
    S = np.array([(x[who == w] ** 2).sum() for w in names])
    B = np.array([x[who == w] @ y[who == w] for w in names]) / S
    return names, B, S


def pooled(B, S):
    """Mean slope weighted by sum of squares, each whale at most a third of the weight. Interval by leaving out one whale (t)."""
    def weight(S):
        w = S / S.sum()
        for _ in range(50):
            over = w > 1 / 3 + 1e-12
            if not over.any():
                break
            w = np.where(w >= 1 / 3 - 1e-12, 1 / 3, w)
            free = w < 1 / 3 - 1e-12
            if not free.any():
                break
            w[free] *= (1 - w[~free].sum()) / w[free].sum()
        return w / w.sum()

    n, T = len(B), weight(S) @ B
    left = np.array([weight(np.delete(S, i)) @ np.delete(B, i) for i in range(n)])
    half = stats.t.ppf(.975, n - 1) * math.sqrt((n - 1) / n * ((left - left.mean()) ** 2).sum())
    return T, T - half, T + half


def verdict(B, T, lo, hi):
    if lo > 0 and T >= HALF and (B > 0).sum() >= len(B) - 1:
        return "repeats"
    return "does not repeat" if hi < HALF else "undetermined"


def report(name, rr):
    names, B, S = slopes(rr)
    T, lo, hi = pooled(B, S)
    print(f"{name}: T {T:+.4f} [{lo:+.4f}, {hi:+.4f}];", ", ".join(f"{w} {b:+.3f} (S {s:.1f}, n {sum(r['whale'] == w for r in rr)})" for w, b, s in zip(names, B, S)))
    return B, T, lo, hi


def counts(root):
    for label in "ai":
        rr = rows(root, NEW, label)
        x = centred(rr, "x")
        for w in NEW:
            q = [i for i, r in enumerate(rr) if r["whale"] == w]
            if q:
                print(label, w, len(q), "codas,", len({rr[i]["cell"] for i in q}), "cells, S", round(float((x[q] ** 2).sum()), 2),
                      "depth", round(min(rr[i]["z"] for i in q)), "to", round(max(rr[i]["z"] for i in q)))


def known(root):
    rr = loud(root, rows(root, KNOWN))
    report("known whales, a", rr)
    x, y = centred(rr, "x"), centred(rr, "y")
    for w in KNOWN:
        q = np.array([r["whale"] == w for r in rr])
        e = y[q] - x[q] * (x[q] @ y[q]) / (x[q] @ x[q])
        near = [(a, b) for a, b, r, s in zip(e, e[1:], [r for r in rr if r["whale"] == w], [r for r in rr if r["whale"] == w][1:]) if r["cell"] == s["cell"]]
        print("  ", w, "sd around the line", round(float(e.std()), 3), "correlation of successive codas", round(float(np.corrcoef(np.array(near).T)[0, 1]), 2))


def control(root, tables=2000):
    rr = rows(root, NEW)
    rng = np.random.default_rng(K.SEED)
    x = centred(rr, "x")
    for size, own in ((0, 0), (0, .03), (.036, .03), (.072, 0), (.072, .03)):
        tally = collections.Counter()
        for _ in range(tables):
            e, prev = np.empty(len(rr)), None
            z = rng.normal(0, 1, len(rr))
            for i, r in enumerate(rr):
                e[i] = .7 * e[i - 1] + math.sqrt(1 - .49) * z[i] if r["cell"] == prev else z[i]
                prev = r["cell"]
            who = {w: size + rng.normal(0, own) for w in NEW}
            y = np.array([who[r["whale"]] for r in rr]) * x + .06 * e
            _, B, S = slopes([dict(r, y=v) for r, v in zip(rr, y)])
            tally[verdict(B, *pooled(B, S))] += 1
        print(f"slope {size}, whales differ by sd {own}:", {k: round(tally[k] / tables, 3) for k in ("repeats", "does not repeat", "undetermined")})


def score(root):
    B, T, lo, hi = report("new whales, a", loud(root, rows(root, NEW)))
    print("VERDICT:", verdict(B, T, lo, hi))


if __name__ == "__main__":
    dict(counts=counts, known=known, control=control, score=score)[sys.argv[2]](sys.argv[1])
