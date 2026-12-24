"""A second program for the same text: plain Python, no shared code with tracks.py.
Recorded tracks are compared in whole numbers and exact fractions, so the tie rule is
tested against exact arithmetic. Rebuilt tracks use floats and the written 1e-9 margins."""
import cmath
import math
from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as F
from statistics import median

import numpy as np

TAU = 2 * math.pi


def load(path):
    enc = defaultdict(list)
    for line in open(path):
        l, r = line.split("|")
        l, r = l.split(), r.split()
        t, now = [], 0
        for q in l[2:]:
            now += int(q)
            t.append(now)
        dirs = {int(r[0]) + i: int(q) for i, q in enumerate(r[1:]) if q != "-"}
        enc[l[0]].append({"t": t, "dir": dirs})
    return [enc[k] for k in sorted(enc)]


def med2(v):                      # twice the median, whole number
    v = sorted(v)
    n = len(v)
    return 2 * v[n // 2] if n % 2 else v[n // 2 - 1] + v[n // 2]


def prepare(tr):
    t = tr["t"]
    x = [b - a for a, b in zip(t, t[1:])]
    tr["x"], tr["reg"] = x, []
    ft, freg, tr["fill"] = [], [], []
    for k, xk in enumerate(x):
        m = F(med2(x[max(0, k - 5):k + 6]), 2)
        inside = 30000 < m < 200000
        ok = abs(xk / m - 1) < F(1, 4) and inside
        tr["reg"].append(ok)
        n = round(xk / m)                      # Fraction: exact halves go to even
        fill = not ok and 2 <= n <= 6 and abs(xk / (n * m) - 1) < F(3, 20) and inside
        tr["fill"].append(n if fill else 0)
        for j in range(n if fill else 1):
            ft.append(t[k] + F(j * xk, n if fill else 1))
            freg.append(ok or fill)
    ft.append(F(t[-1]))
    tr["ft"], tr["freg"] = ft, freg


def ph(t, reg, s):
    j = bisect_right(t, s) - 1
    if j < 0 or j >= len(t) - 1 or not reg[j]:
        return None
    return TAU * float(F(s - t[j]) / F(t[j + 1] - t[j]))


def pair(a, b, M):
    s = M * 1_000_000
    return a is not b and a["t"][0] + s < b["t"][-1] and a["t"][-1] + s > b["t"][0]


def gap(a, b, w, M):
    v = [a["dir"][q - M] - b["dir"][q] for q in range(6 * w, 6 * w + 6) if q in b["dir"] and q - M in a["dir"]]
    return F(abs(sum(v)), len(v) * 20000) if v else None


def b_minutes(x, reg, minute_of):
    """minute -> (clicks, e, u), x in seconds."""
    by = defaultdict(list)
    for k in range(1, len(x)):
        if reg[k - 1] and reg[k]:
            by[minute_of(k)].append(k)
    out = {}
    for w, ks in by.items():
        if len(ks) < 15:
            continue
        ch = [math.log(x[k] / x[k - 1]) for k in ks]
        mid = median(ch)
        v = 1.4826 * median(abs(c - mid) for c in ch)
        if v > 0.004:
            out[w] = (ks, [max(-4, min(4, (c - mid) / v)) for c in ch], 1000 * v * median(x[k] for k in ks))
    return out


def echoes(all_minutes):
    s, n = [0.0] * 7, [0] * 7
    for mins in all_minutes:
        for ks, e, _ in mins.values():
            for i in range(len(ks)):
                for j in range(i, len(ks)):
                    if ks[j] - ks[i] <= 6:
                        s[ks[j] - ks[i]] += e[i] * e[j]
                        n[ks[j] - ks[i]] += 1
    return [a / b if b else 0.0 for a, b in zip(s, n)]


def SEI(ks, z, e, r):
    mz = sum(z) / len(z)
    z = [q - mz for q in z]
    S = E = I = 0.0
    for i in range(len(z)):
        for j in range(len(z)):
            p = (z[i] * z[j].conjugate()).real
            S += p * e[i] * e[j]
            g = abs(ks[i] - ks[j])
            E += p * r[g] if g <= 6 else 0
            I += p * p
    return S, E, I


def finish(rows):
    def b(q):
        return 2 * sum((S - E) / u ** 2 for *_, S, E, I, u in q) / sum(I / u ** 4 for *_, S, E, I, u in q)
    near = {}
    for row in rows:
        key = row[:3]
        near.setdefault(key, []).append(row)
    pick = []
    for q in near.values():
        low = min(z[4] for z in q)
        pick.append(next(z for z in q if z[4] == low))
    return b(rows), b(pick), len(rows), len(pick)


def used_exact(a, b, k, M):
    s = M * 1_000_000
    f = ph(a["t"], a["reg"], b["t"][k] - s)
    if f is None:
        return None
    for j in (k - 1, k, k + 1):
        if min(abs(b["t"][j] - s - q) for q in a["t"]) <= 1500:
            return None
    return f


def job_a(encs, moves, delays):
    sums = np.zeros((3, 3, 3, len(delays)))
    for ei, enc in enumerate(encs):
        for tr in enc:
            prepare(tr)
        for b in enc:
            mins = b_minutes([q / 1e5 for q in b["x"]], b["reg"], lambda k: b["t"][k] // 6_000_000)
            for w, (ks, e, u) in mins.items():
                for M in moves:
                    for a in enc:
                        if not pair(a, b, M):
                            continue
                        g = gap(a, b, w, M)
                        if g is None or g < F(1, 2):
                            continue
                        z = {k: used_exact(a, b, k, M) for k in ks}
                        z = {k: cmath.exp(1j * f) for k, f in z.items() if f is not None}
                        if len(z) < 15:
                            continue
                        look = {}
                        for ver, (t, reg) in enumerate(((a["ft"], a["freg"]), (a["t"], a["reg"]))):
                            for k in z:
                                for l, L in enumerate(delays):
                                    look[ver, k, l] = [ph(t, reg, b["t"][q] - M * 1_000_000 - int(L * 100000))
                                                       for q in (k, k - 1)]
                        for ver in range(3):
                            src = min(ver, 1)
                            use = [k for k in z if ver < 2 or
                                   all(None not in look[1, k, l] for l in range(len(delays)))]
                            if len(use) < 15:
                                continue
                            _, _, I = SEI(use, [z[k] for k in use], [0] * len(use), [0] * 7)
                            sums[ei, ver, 0, 0] += 1
                            sums[ei, ver, 0, 1] += len(use)
                            sums[ei, ver, 0, 2] += I / u ** 4
                            mz = sum(z[k] for k in use) / len(use)
                            for l in range(len(delays)):
                                tot = np.zeros((2, 4))
                                for k in use:
                                    f1, f0 = look[src, k, l]
                                    y = (cmath.exp(1j * f1) if f1 is not None else 0) - \
                                        (cmath.exp(1j * f0) if f0 is not None else 0)
                                    d = z[k] - mz
                                    v = np.array([d.real * y.real, d.imag * y.real, d.real * y.imag, d.imag * y.imag])
                                    tot[0] += v
                                    if f1 is not None and f0 is not None:
                                        tot[1] += v
                                sums[ei, ver, 1:, l] += (tot ** 2).sum(1) / u ** 4
    return sums


def job_b(encs, cell, i, L, size, nearest):
    rng = np.random.default_rng(1_000_000_000 + 10_000_000 * cell + i)
    moves = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in range(3)]
    rows = []
    for ei, (enc, M) in enumerate(zip(encs, moves)):
        for tr in enc:
            prepare(tr)
            tr["ts"] = [q / 1e5 for q in tr["t"]]
            tr["fts"] = [float(q / 100000) for q in tr["ft"]]
        built = []
        for b in enc:
            heard = [a for a in enc if pair(a, b, M)]
            ab = 2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (len(heard), 2)) if heard else []
            choice = {}
            s = [b["ts"][0]]
            for k, xk in enumerate(b["x"]):
                who = range(len(heard))
                if nearest:
                    w = b["t"][k] // 6_000_000
                    if w not in choice:
                        g = [(gap(a, b, w, M), h) for h, a in enumerate(heard)]
                        g = [q for q in g if q[0] is not None and q[0] >= F(1, 2)]
                        choice[w] = [min(g)[1]] if g else []
                    who = choice[w]
                push = 0.0
                for h in who:
                    a, q = heard[h], s[-1] - 10 * M - L
                    j = bisect_right(a["fts"], q + 1e-9) - 1
                    if 0 <= j < len(a["fts"]) - 1 and a["freg"][j]:
                        f = TAU * (q - a["fts"][j]) / (a["fts"][j + 1] - a["fts"][j])
                        push += math.cos(f + ab[h][0] + ab[h][1] * s[-1])
                s.append(s[-1] + xk / 1e5 + size / 1000 * push)
            built.append(s)
        allmin = []
        for s in built:
            x = [q - p for p, q in zip(s, s[1:])]
            reg = []
            for k, xk in enumerate(x):
                m = median(x[max(0, k - 5):k + 6])
                reg.append(abs(xk / m - 1) < 0.25 - 1e-9 and 0.3 + 1e-9 < m < 2 - 1e-9)
            allmin.append(b_minutes(x, reg, lambda k: math.floor((s[k] + 1e-9) / 60)))
        r = echoes(allmin)
        for bi, (b, s) in enumerate(zip(enc, built)):
            for w, (ks, e, u) in allmin[bi].items():
                for ai, a in enumerate(enc):
                    if not pair(a, b, M):
                        continue
                    g = gap(a, b, w, M)
                    if g is None or g < F(1, 2):
                        continue
                    kk, z, ee = [], [], []
                    for k, ek in zip(ks, e):
                        q = s[k] - 10 * M
                        j = bisect_right(a["ts"], q + 1e-9) - 1
                        if not (0 <= j < len(a["ts"]) - 1 and a["reg"][j]):
                            continue
                        if min(abs(s[c] - 10 * M - y) for c in (k - 1, k, k + 1) for y in a["ts"]) <= 0.015 + 1e-9:
                            continue
                        kk.append(k)
                        ee.append(ek)
                        z.append(cmath.exp(1j * TAU * (q - a["ts"][j]) / (a["ts"][j + 1] - a["ts"][j])))
                    if len(kk) >= 15:
                        rows.append((ei, bi, w, ai, g, *SEI(kk, z, ee, r), u))
    return (moves, *finish(rows))
