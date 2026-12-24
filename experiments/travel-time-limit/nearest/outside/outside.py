"""Outside author's program: planted sets with one pushing whale.

Written from plan-outside.md of this run and the base text it names, nothing else.
Click-by-click loops compiled with numba. reference.py is a second, literal version.

  python outside.py DATA --cells 24 --out sets.csv
  python outside.py DATA --cells 24,43,44,45,46,65 --out sets.csv --plan-is-frozen
"""
import argparse
import csv
import hashlib
import math
import sys
import time

import numpy as np
from numba import njit

DATA_SHA = "50112dd9cdfe65a34aca2519bd30174d4cd60285252052bb7b546ee0b44fc398"
RULES = {"every": 0, "A": 1, "B": 2, "C": 3, "Cmuted": 4}
# cell: (push in ms, rule, delay L in s)
CELLS = {24: (5.0, "A", 0.0), 43: (4.0, "B", 0.0), 44: (5.0, "B", 0.0),
         45: (4.0, "C", 0.0), 46: (5.0, "C", 0.0), 65: (5.0, "Cmuted", 0.0)}
OPEN_BEFORE_FREEZE = {24}
POOLED_LINE, NEAREST_LINE = 9.1166, 12.1248

TOL = 1e-9
NEAR = 1e-11          # a value this close to the edge of a margin is reported
NODIR = -(2 ** 60)

SUMS = ["num_all", "den_all", "num_near", "den_near", "pair_minutes",
        "minutes", "minutes_below_tenth", "minutes_none",
        "changes", "changes_reached", "kept", "kept_reached_by_A",
        "w", "w_share1", "w_share2", "edge_hits", "smallest_interval"]


# ---------------------------------------------------------------- reading

def read(path, check=True):
    raw = open(path, "rb").read()
    if check and hashlib.sha256(raw).hexdigest() != DATA_SHA:
        sys.exit("the data file has another SHA-256")
    enc = {}
    for line in raw.decode().splitlines():
        left, right = line.split("|")
        left, right = left.split(), right.split()
        clicks = np.cumsum(np.array(left[2:], dtype=np.int64))
        dirs = np.array([NODIR if q == "-" else int(q) for q in right[1:]], dtype=np.int64)
        enc.setdefault(left[0], []).append((clicks, int(right[0]), dirs))
    return [Encounter(day, enc[day]) for day in sorted(enc)]


class Encounter:
    def __init__(self, day, tracks):
        self.day, self.n = day, len(tracks)
        self.off = np.cumsum([0] + [len(c) for c, _, _ in tracks])
        self.t = np.concatenate([c for c, _, _ in tracks]) / 100000.0
        self.x = np.concatenate([np.append(np.diff(c), 0) for c, _, _ in tracks]) / 100000.0
        self.doff = np.cumsum([0] + [len(d) for _, _, d in tracks])
        self.dbin = np.array([b for _, b, _ in tracks], dtype=np.int64)
        self.dirs = np.concatenate([d for _, _, d in tracks])
        edge = np.zeros(1, dtype=np.int64)
        self.reg, self.mid = regular_all(self.off, self.x, edge)
        self.ft, self.freg, self.foff, self.filled = fill(self.off, self.t, self.x, self.reg, self.mid)
        self.minutes = np.array([minute(self.t[b - 1]) - minute(self.t[a]) + 1
                                 for a, b in zip(self.off[:-1], self.off[1:])])

    def hears(self, M):
        """For each B the whales it hears, in file order."""
        first, last = self.t[self.off[:-1]], self.t[self.off[1:] - 1]
        out = []
        for b in range(self.n):
            ok = (first + 10 * M < last[b] - TOL) & (last + 10 * M > first[b] + TOL)
            ok[b] = False
            out.append(np.flatnonzero(ok))
        return out


# ---------------------------------------------------------------- one track

@njit(cache=True)
def minute(t):
    return int(math.floor((t + TOL) / 60.0))


@njit(cache=True)
def near(value, edge_at, edge):
    if abs(value - edge_at) < NEAR:
        edge[0] += 1


@njit(cache=True)
def regular(x, reg, mid, edge):
    """x holds the intervals of one track."""
    n = len(x)
    for k in range(n):
        m = np.median(x[max(0, k - 5):min(n, k + 6)])
        mid[k] = m
        dev = abs(x[k] / m - 1.0)
        reg[k] = dev < 0.25 - TOL and m > 0.3 + TOL and m < 2.0 - TOL
        near(dev, 0.25 - TOL, edge)
        near(m, 0.3 + TOL, edge)
        near(m, 2.0 - TOL, edge)


@njit(cache=True)
def regular_all(off, x, edge):
    reg, mid = np.zeros(len(x), np.bool_), np.zeros(len(x))
    for b in range(len(off) - 1):
        i, j = off[b], off[b + 1] - 1
        regular(x[i:j], reg[i:j], mid[i:j], edge)
    return reg, mid


def nearest_whole(q):
    low = math.floor(q)
    if abs(q - low - 0.5) <= TOL:
        return low if low % 2 == 0 else low + 1
    return low + 1 if q - low > 0.5 else low


def fill(off, t, x, reg, mid):
    ft, freg, foff, count = [], [], [0], {}
    for b in range(len(off) - 1):
        for k in range(off[b], off[b + 1] - 1):
            ft.append(t[k])
            freg.append(bool(reg[k]))
            if reg[k] or not (0.3 + TOL < mid[k] < 2.0 - TOL):
                continue
            n = nearest_whole(x[k] / mid[k])
            if 2 <= n <= 6 and abs(x[k] / (n * mid[k]) - 1.0) < 0.15 - TOL:
                freg[-1] = True
                count[n] = count.get(n, 0) + 1
                for j in range(1, n):
                    ft.append(t[k] + x[k] * j / n)
                    freg.append(True)
        ft.append(t[off[b + 1] - 1])
        freg.append(False)
        foff.append(len(ft))
    return np.array(ft), np.array(freg), np.array(foff), count


@njit(cache=True)
def last_at(t, i, j, s, edge):
    """Index of the last click of t[i:j] at or before s; i - 1 if none."""
    lo, hi = i, j
    while lo < hi:
        m = (lo + hi) // 2
        if t[m] <= s + TOL:
            lo = m + 1
        else:
            hi = m
    if lo < j:
        near(t[lo] - s, TOL, edge)
    if lo > i:
        near(t[lo - 1] - s, TOL, edge)
    return lo - 1


@njit(cache=True)
def phase(t, reg, i, j, s, edge):
    """Phase of the track t[i:j] at s, or nan."""
    p = last_at(t, i, j, s, edge)
    if p < i or p >= j - 1 or not reg[p]:
        return np.nan
    return 2.0 * math.pi * (s - t[p]) / (t[p + 1] - t[p])


@njit(cache=True)
def clear(t, i, j, s, edge):
    """Is s more than 15 ms from every click of t[i:j]?"""
    p = last_at(t, i, j, s, edge)
    ok = True
    for q in (p, p + 1):
        if i <= q < j:
            d = abs(s - t[q])
            near(d, 0.015 + TOL, edge)
            if not d > 0.015 + TOL:
                ok = False
    return ok


@njit(cache=True)
def gap(a, b, w, M, dirs, doff, dbin):
    """Gap in direction in ms, or nan without a common bin."""
    total, n = 0, 0
    for q in range(6 * w, 6 * w + 6):
        ib, ia = q - dbin[b], q - M - dbin[a]
        if 0 <= ib < doff[b + 1] - doff[b] and 0 <= ia < doff[a + 1] - doff[a]:
            db, da = dirs[doff[b] + ib], dirs[doff[a] + ia]
            if db != NODIR and da != NODIR:
                total += da - db
                n += 1
    return abs(total) / (20000.0 * n) if n else np.nan


@njit(cache=True)
def first_smallest(g):
    """First index whose value is within 1e-9 of the smallest; nan = not allowed."""
    low = np.inf
    for v in g:
        if v < low:
            low = v
    for i in range(len(g)):
        if g[i] <= low + TOL:
            return i
    return -1


@njit(cache=True)
def tables(off, t, x, reg, edge):
    """Counted minutes of all tracks: changes, e, u."""
    ck = []             # click of each change
    ce = []             # its e
    mb = []             # track of each counted minute
    mw = []             # the minute
    mu = []             # its u
    mi = []             # its changes are ck[mi:mj]
    mj = []
    for b in range(len(off) - 1):
        k, end = off[b] + 1, off[b + 1] - 1
        while k < end:
            w = minute(t[k])
            ks = []
            while k < end and minute(t[k]) == w:
                near((t[k] + TOL) / 60.0, np.rint((t[k] + TOL) / 60.0), edge)
                if reg[k - 1] and reg[k]:
                    ks.append(k)
                k += 1
            if len(ks) < 15:
                continue
            d = np.array([math.log(x[q] / x[q - 1]) for q in ks])
            med = np.median(d)
            v = 1.4826 * np.median(np.abs(d - med))
            if not v > 0.004:
                continue
            mb.append(b)
            mw.append(w)
            mu.append(1000.0 * v * np.median(np.array([x[q] for q in ks])))
            mi.append(len(ck))
            for q, dd in zip(ks, d):
                ck.append(q)
                ce.append(min(4.0, max(-4.0, (dd - med) / v)))
            mj.append(len(ck))
    return ck, ce, mb, mw, mu, mi, mj


@njit(cache=True)
def kept_clicks(ck, i, j, t, a, shift, at, areg, aoff, edge):
    """Positions in ck[i:j] that the pair-minute keeps, and A's phase there."""
    pos = []
    ph = []
    lo, hi = aoff[a], aoff[a + 1]
    for p in range(i, j):
        k = ck[p]
        f = phase(at, areg, lo, hi, t[k] - shift, edge)
        if np.isnan(f):
            continue
        if (clear(at, lo, hi, t[k - 1] - shift, edge) and clear(at, lo, hi, t[k] - shift, edge)
                and clear(at, lo, hi, t[k + 1] - shift, edge)):
            pos.append(p)
            ph.append(f)
    return pos, ph


# ---------------------------------------------------------------- one encounter of one set

@njit(cache=True)
def candidates(rule, off, t, reg, x, M, heard, hoff, dirs, doff, dbin, muted, moff, edge):
    """gaps[moff[b] + w - first minute, position among the heard]; nan = cannot be chosen."""
    nb = len(off) - 1
    widest = 1
    for b in range(nb):
        widest = max(widest, hoff[b + 1] - hoff[b])
    g = np.full((moff[nb], widest), np.nan)
    if rule <= 2:
        for b in range(nb):
            w0 = minute(t[off[b]])
            for q in range(moff[b + 1] - moff[b]):
                for h in range(hoff[b + 1] - hoff[b]):
                    d = gap(heard[hoff[b] + h], b, w0 + q, M, dirs, doff, dbin)
                    if d >= 0.5 - TOL:
                        g[moff[b] + q, h] = d
        return g
    ck, ce, mb, mw, mu, mi, mj = tables(off, t, x, reg, edge)
    for z in range(len(mb)):
        b = mb[z]
        q = moff[b] + mw[z] - minute(t[off[b]])
        if rule == 4 and muted[q]:
            continue
        for h in range(hoff[b + 1] - hoff[b]):
            a = heard[hoff[b] + h]
            d = gap(a, b, mw[z], M, dirs, doff, dbin)
            if d >= 0.5 - TOL:
                pos, ph = kept_clicks(ck, mi[z], mj[z], t, a, 10.0 * M, t, reg, off, edge)
                if len(pos) >= 15:
                    g[q, h] = d
    return g


@njit(cache=True)
def rebuild(rule, size, L, off, t, x, ft, freg, foff, M, heard, hoff, ab, g, moff, edge):
    """New click times; the whale chosen at each click (-1 none); was the click reached."""
    s = t.copy()
    chosen = np.full(len(t), -1, np.int64)
    reached = np.zeros(len(t), np.bool_)
    for b in range(len(off) - 1):
        w0 = minute(t[off[b]])
        nh = hoff[b + 1] - hoff[b]
        for k in range(off[b], off[b + 1] - 1):
            at = s[k] - 10.0 * M - L
            push = 0.0
            row = g[moff[b] + minute(t[k]) - w0, :nh]
            if rule == 0:
                for h in range(nh):
                    a = heard[hoff[b] + h]
                    f = phase(ft, freg, foff[a], foff[a + 1], at, edge)
                    if not np.isnan(f):
                        push += math.cos(f + ab[hoff[b] + h, 0] + ab[hoff[b] + h, 1] * s[k])
            else:
                if rule == 2:
                    row = row.copy()
                    for h in range(nh):
                        if not np.isnan(row[h]):
                            a = heard[hoff[b] + h]
                            if np.isnan(phase(ft, freg, foff[a], foff[a + 1], at, edge)):
                                row[h] = np.nan
                h = first_smallest(row)
                if h >= 0:
                    a = heard[hoff[b] + h]
                    chosen[k] = a
                    f = phase(ft, freg, foff[a], foff[a + 1], at, edge)
                    if not np.isnan(f):
                        reached[k] = True
                        push = math.cos(f + ab[hoff[b] + h, 0] + ab[hoff[b] + h, 1] * s[k])
            s[k + 1] = s[k] + x[k] + size / 1000.0 * push
    return s, chosen, reached


@njit(cache=True)
def score(off, s, t, reg, M, heard, hoff, dirs, doff, dbin, chosen, reached, edge):
    out = np.zeros(17)
    y = np.zeros(len(s))
    y[:-1] = s[1:] - s[:-1]
    smallest = np.inf
    for b in range(len(off) - 1):
        for k in range(off[b], off[b + 1] - 1):
            smallest = min(smallest, y[k])
    yreg, _ = regular_all(off, y, edge)
    ck, ce, mb, mw, mu, mi, mj = tables(off, s, y, yreg, edge)

    r, rn = np.zeros(7), np.zeros(7)
    for z in range(len(mb)):
        for p in range(mi[z], mj[z]):
            for q in range(p, mj[z]):
                lag = ck[q] - ck[p]
                if lag > 6:
                    break
                r[lag] += ce[p] * ce[q]
                rn[lag] += 1
    for lag in range(7):
        r[lag] = r[lag] / rn[lag] if rn[lag] else 0.0

    for z in range(len(mb)):
        b, u2 = mb[z], mu[z] ** 2
        rows = []                       # gap, numerator, I, kept, kept and reached by A
        for h in range(hoff[b], hoff[b + 1]):
            a = heard[h]
            d = gap(a, b, mw[z], M, dirs, doff, dbin)
            if not d >= 0.5 - TOL:
                continue
            pos, ph = kept_clicks(ck, mi[z], mj[z], s, a, 10.0 * M, t, reg, off, edge)
            n = len(pos)
            if n < 15:
                continue
            c, sn = np.cos(np.array(ph)), np.sin(np.array(ph))
            c -= c.mean()
            sn -= sn.mean()
            ce_, se_, cc, cs, ss, E, own = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0
            for i in range(n):
                ei, k = ce[pos[i]], ck[pos[i]]
                ce_ += c[i] * ei
                se_ += sn[i] * ei
                cc += c[i] * c[i]
                cs += c[i] * sn[i]
                ss += sn[i] * sn[i]
                E += (c[i] * c[i] + sn[i] * sn[i]) * r[0]
                for j in range(i + 1, n):
                    lag = ck[pos[j]] - k
                    if lag > 6:
                        break
                    E += 2.0 * (c[i] * c[j] + sn[i] * sn[j]) * r[lag]
                if reached[k] and chosen[k] == a:
                    own += 1
            S = ce_ * ce_ + se_ * se_
            I = cc * cc + 2.0 * cs * cs + ss * ss
            rows.append((d, (S - E) / u2, I / u2 ** 2, float(n), float(own)))
            out[0] += (S - E) / u2
            out[1] += I / u2 ** 2
            out[4] += 1
        if not rows:
            continue
        best = rows[first_smallest(np.array([q[0] for q in rows]))]
        out[2] += best[1]
        out[3] += best[2]
        n = mj[z] - mi[z]
        hit = 0
        for p in range(mi[z], mj[z]):
            hit += reached[ck[p]]
        out[5] += 1
        out[6] += 10 * hit < n
        out[7] += hit == 0
        out[8] += n
        out[9] += hit
        out[10] += best[3]
        out[11] += best[4]
        out[12] += best[2]
        out[13] += hit / n * best[2]
        out[14] += best[4] / best[3] * best[2]
    out[15] = edge[0]
    out[16] = smallest
    return out


# ---------------------------------------------------------------- sets

def draw(encounters, cell, i):
    rng = np.random.default_rng(1_000_000_000 + 10_000_000 * cell + i)
    moves = [int(rng.integers(12, 61) * rng.choice([-1, 1])) for _ in encounters]
    heard, ab = [], []
    for e, M in zip(encounters, moves):
        heard.append(e.hears(M))
        ab.append([2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (len(h), 2))
                   if len(h) else np.zeros((0, 2)) for h in heard[-1]])
    return moves, heard, ab


def draw_muted(encounters, cell, i):
    rng = np.random.default_rng(2_000_000_000 + 10_000_000 * cell + i)
    return [np.concatenate([rng.random(int(n)) for n in e.minutes]) < 0.43 for e in encounters]


def one_set(encounters, cell, i, size, rule, L):
    moves, heard, ab = draw(encounters, cell, i)
    code = RULES[rule]
    muted = draw_muted(encounters, cell, i) if code == 4 else [np.zeros(1, np.bool_)] * len(encounters)
    total, details = np.zeros(17), []
    total[16] = np.inf
    for e, M, hs, abs_, mu in zip(encounters, moves, heard, ab, muted):
        edge = np.zeros(1, dtype=np.int64)
        hoff = np.cumsum([0] + [len(h) for h in hs])
        flat, abf = np.concatenate(hs).astype(np.int64), np.concatenate(abs_)
        moff = np.cumsum(np.append(0, e.minutes))
        g = candidates(code, e.off, e.t, e.reg, e.x, M, flat, hoff,
                       e.dirs, e.doff, e.dbin, mu, moff, edge)
        s, chosen, reached = rebuild(code, size, L, e.off, e.t, e.x, e.ft, e.freg, e.foff,
                                     M, flat, hoff, abf, g, moff, edge)
        out = score(e.off, s, e.t, e.reg, M, flat, hoff, e.dirs, e.doff, e.dbin,
                    chosen, reached, edge)
        low = min(total[16], out[16])
        total += out
        total[16] = low
        details.append((s, chosen, reached))
    row = dict(zip(SUMS, total))
    row["pooled"] = 2 * row["num_all"] / row["den_all"] if row["den_all"] else math.nan
    row["nearest"] = 2 * row["num_near"] / row["den_near"] if row["den_near"] else math.nan
    return moves, row, details


def summary(rows):
    def ratio(a, b):
        den = sum(r[b] for r in rows)
        return sum(r[a] for r in rows) / den if den else math.nan
    p = [r["pooled"] <= POOLED_LINE for r in rows]
    q = [r["nearest"] <= NEAREST_LINE for r in rows]
    return {"sets": len(rows), "pooled at or below": sum(p), "nearest at or below": sum(q),
            "both": sum(a and b for a, b in zip(p, q)),
            "minutes below a tenth": ratio("minutes_below_tenth", "minutes"),
            "minutes none reached": ratio("minutes_none", "minutes"),
            "share 1": ratio("changes_reached", "changes"),
            "share 2": ratio("kept_reached_by_A", "kept"),
            "share 1 weighted": ratio("w_share1", "w"),
            "share 2 weighted": ratio("w_share2", "w"),
            "sets with an edge hit": sum(r["edge_hits"] > 0 for r in rows),
            "smallest rebuilt interval, s": min(r["smallest_interval"] for r in rows)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--cells", default="24")
    ap.add_argument("--sets", type=int, default=100)
    ap.add_argument("--out", required=True)
    ap.add_argument("--plan-is-frozen", action="store_true")
    o = ap.parse_args()
    cells = [int(c) for c in o.cells.split(",")]
    if not o.plan_is_frozen and set(cells) - OPEN_BEFORE_FREEZE:
        sys.exit("only cell 24 may run on the data file before the plan is frozen")
    began = time.time()
    encounters = read(o.data)
    for e in encounters:
        _, _, mb, *_ = tables(e.off, e.t, e.x, e.reg, np.zeros(1, dtype=np.int64))
        print(e.day, "tracks", e.n, "counted minutes", len(mb), "filled", sorted(e.filled.items()))
    fields = ["cell", "i", "move_1", "move_2", "move_3", "pooled", "nearest"] + SUMS
    with open(o.out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        for cell in cells:
            size, rule, L = CELLS[cell]
            rows = []
            for i in range(o.sets):
                moves, row, _ = one_set(encounters, cell, i, size, rule, L)
                rows.append(row)
                w.writerow([cell, i, *moves] + [format(row[f], ".15g") for f in fields[5:]])
            fh.flush()
            print(f"cell {cell}: {size} ms, rule {rule}, {time.time() - began:.0f} s")
            for k, v in summary(rows).items():
                print(f"   {k}: {v}")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
