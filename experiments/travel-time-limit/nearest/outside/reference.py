"""Second, literal version of the same text: plain Python, dictionaries, double sums.

Slow on purpose. Shares no code with outside.py. Used only to compare single sets.
"""
import math
from bisect import bisect_right
from fractions import Fraction
from statistics import median

import numpy as np          # only for the random numbers

T = 1e-9


def read(path):
    days = {}
    for line in open(path):
        head, tail = line.rstrip("\n").split("|")
        head, tail = head.split(), tail.split()
        c = [int(head[2])]
        for v in head[3:]:
            c.append(c[-1] + int(v))
        first = int(tail[0])
        d = {first + j: int(v) for j, v in enumerate(tail[1:]) if v != "-"}
        days.setdefault(head[0], []).append({"t": [v / 100000 for v in c], "d": d})
    return [days[k] for k in sorted(days)]


def minute(t):
    return math.floor((t + T) / 60)


def regular(t):
    x = [q - p for p, q in zip(t, t[1:])]
    m = [median(x[max(0, k - 5):k + 6]) for k in range(len(x))]
    return x, m, [abs(a / b - 1) < 0.25 - T and 0.3 + T < b < 2 - T for a, b in zip(x, m)]


def filled(t):
    x, m, reg = regular(t)
    new, ok = [], []
    for k in range(len(x)):
        parts = 1
        good = reg[k]
        if not good and 0.3 + T < m[k] < 2 - T:
            q = x[k] / m[k]
            half = math.floor(q) + 0.5
            n = 2 * round(half / 2) if abs(q - half) <= T else round(q)
            if 2 <= n <= 6 and abs(x[k] / (n * m[k]) - 1) < 0.15 - T:
                parts, good = n, True
        for j in range(parts):
            new.append(t[k] + j * x[k] / parts)
            ok.append(good)
    return new + [t[-1]], ok


def phase(t, ok, s):
    p = bisect_right(t, s + T) - 1
    if p < 0 or p >= len(t) - 1 or not ok[p]:
        return None
    return 2 * math.pi * (s - t[p]) / (t[p + 1] - t[p])


_gaps = {}


def gap(A, B, w, M):
    key = (id(A), id(B), w, M)
    if key not in _gaps:
        _gaps[key] = gap_now(A, B, w, M)
    return _gaps[key]


def gap_now(A, B, w, M):
    v = [A["d"][b - M] - B["d"][b] for b in range(6 * w, 6 * w + 6) if b in B["d"] and b - M in A["d"]]
    return float(abs(Fraction(sum(v), len(v) * 20000))) if v else None


def counted(t):
    """{minute: (changes {k: change}, e {k: e}, u)}"""
    x, _, reg = regular(t)
    by = {}
    for k in range(1, len(x)):
        if reg[k - 1] and reg[k]:
            by.setdefault(minute(t[k]), {})[k] = math.log(x[k] / x[k - 1])
    out = {}
    for w, d in by.items():
        if len(d) < 15:
            continue
        med = median(d.values())
        v = 1.4826 * median(abs(q - med) for q in d.values())
        if v > 0.004:
            e = {k: max(-4, min(4, (q - med) / v)) for k, q in d.items()}
            out[w] = (d, e, 1000 * v * median(x[k] for k in d))
    return out


def kept(ks, t, A, M):
    ta, ok = A["t"], A["reg"]
    out = {}
    for k in ks:
        f = phase(ta, ok, t[k] - 10 * M)
        far = True
        for j in (k - 1, k, k + 1):
            v = t[j] - 10 * M
            z = bisect_right(ta, v)
            far = far and all(abs(v - q) > 0.015 + T for q in ta[max(0, z - 3):z + 3])
        if f is not None and far:
            out[k] = f
    return out


def smallest(options):
    """options: list of (gap, whale) in file order"""
    if not options:
        return None
    low = min(g for g, _ in options)
    return next(a for g, a in options if g <= low + T)


def one_set(days, cell, i, size, rule, L):
    _gaps.clear()
    rng = np.random.default_rng(1_000_000_000 + 10_000_000 * cell + i)
    moves = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in days]
    rng2 = np.random.default_rng(2_000_000_000 + 10_000_000 * cell + i)
    tot = dict.fromkeys(["num_all", "den_all", "num_near", "den_near", "pair_minutes", "minutes",
                         "minutes_below_tenth", "minutes_none", "changes", "changes_reached", "kept",
                         "kept_reached_by_A", "w", "w_share1", "w_share2"], 0)
    built = []
    for tracks, M in zip(days, moves):
        for A in tracks:
            _, _, A["reg"] = regular(A["t"])
            A["ft"], A["fok"] = filled(A["t"])
        new = []
        for b, B in enumerate(tracks):
            t = B["t"]
            hear = [a for a, A in enumerate(tracks) if a != b
                    and A["t"][0] + 10 * M < t[-1] - T and A["t"][-1] + 10 * M > t[0] + T]
            draws = {a: [2 * math.pi * q for q in rng.uniform((0, -0.2 / 60), (1, 0.2 / 60))] for a in hear}
            quiet = set()
            if rule == "Cmuted":
                for w in range(minute(t[0]), minute(t[-1]) + 1):
                    if rng2.random() < 0.43:
                        quiet.add(w)
            usable = {}
            if rule in ("C", "Cmuted"):
                for w, (d, _, _) in counted(t).items():
                    for a in hear:
                        g = gap(tracks[a], B, w, M)
                        if g is not None and g >= 0.5 - T and len(kept(d, t, tracks[a], M)) >= 15:
                            usable.setdefault(w, []).append((g, a))
            s, who = [t[0]], []
            for k in range(len(t) - 1):
                w = minute(t[k])
                f = {a: phase(tracks[a]["ft"], tracks[a]["fok"], s[k] - 10 * M - L) for a in hear}
                if rule in ("C", "Cmuted"):
                    options = [] if w in quiet else usable.get(w, [])
                else:
                    options = [(gap(tracks[a], B, w, M), a) for a in hear]
                    options = [(g, a) for g, a in options if g is not None and g >= 0.5 - T]
                    if rule == "B":
                        options = [(g, a) for g, a in options if f[a] is not None]
                pushers = hear if rule == "every" else [a for a in [smallest(options)] if a is not None]
                move = sum(math.cos(f[a] + draws[a][0] + draws[a][1] * s[k])
                           for a in pushers if f[a] is not None)
                s.append(s[k] + (t[k + 1] - t[k]) + size / 1000 * move)
                one = pushers[0] if pushers and rule != "every" else None
                who.append((one, one is not None and f[one] is not None))
            new.append((s, who, hear, counted(s)))
        built.append(new)

        lags = {g: [] for g in range(7)}
        for s, who, hear, mins in new:
            for d, e, u in mins.values():
                for p in e:
                    for q in e:
                        if abs(p - q) <= 6:
                            lags[abs(p - q)].append(e[p] * e[q])
        r = {g: sum(v) / len(v) if v else 0 for g, v in lags.items()}

        for b, (s, who, hear, mins) in enumerate(new):
            for w, (d, e, u) in mins.items():
                rows = []
                for a in hear:
                    g = gap(tracks[a], tracks[b], w, M)
                    if g is None or g < 0.5 - T:
                        continue
                    ph = kept(d, s, tracks[a], M)
                    if len(ph) < 15:
                        continue
                    mc = sum(map(math.cos, ph.values())) / len(ph)
                    ms = sum(map(math.sin, ph.values())) / len(ph)
                    c = {k: math.cos(q) - mc for k, q in ph.items()}
                    z = {k: math.sin(q) - ms for k, q in ph.items()}
                    S = E = I = 0
                    for p in ph:
                        for q in ph:
                            P = c[p] * c[q] + z[p] * z[q]
                            S += P * e[p] * e[q]
                            E += P * r.get(abs(p - q), 0)
                            I += P * P
                    rows.append((g, (a, ph, (S - E) / u ** 2, I / u ** 4)))
                    tot["num_all"] += (S - E) / u ** 2
                    tot["den_all"] += I / u ** 4
                    tot["pair_minutes"] += 1
                if not rows:
                    continue
                a, ph, num, wt = smallest(rows)
                hit = sum(who[k][1] for k in d)
                own = sum(who[k] == (a, True) for k in ph)
                for name, v in [("num_near", num), ("den_near", wt), ("minutes", 1),
                                ("minutes_below_tenth", Fraction(hit, len(d)) < Fraction(1, 10)),
                                ("minutes_none", hit == 0), ("changes", len(d)), ("changes_reached", hit),
                                ("kept", len(ph)), ("kept_reached_by_A", own), ("w", wt),
                                ("w_share1", hit / len(d) * wt), ("w_share2", own / len(ph) * wt)]:
                    tot[name] += v
    tot["pooled"] = 2 * tot["num_all"] / tot["den_all"] if tot["den_all"] else math.nan
    tot["nearest"] = 2 * tot["num_near"] / tot["den_near"] if tot["den_near"] else math.nan
    return moves, tot, built
