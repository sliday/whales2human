"""Reviewer's second program for the meerkat control, written from the text of plan.md alone.

    python3 -I experiments/meerkat-control/review_check.py DIR

DIR holds the unpacked files of doi:10.17632/f6y7pcvz9p.1. Standard library only, no code shared with score.py.
Sections 1 to 5 repeat the planned score with other random draws. Section 6 onwards is the reviewer's own and was
chosen after the results were known.
"""
import bisect
import collections
import csv
import datetime
import gzip
import math
import random
import statistics as st
import struct
import sys
from array import array

DIR = sys.argv[1]
CSV = DIR + "/all_calls_sync_resolved_2023-09-10_cc_sn_filt_with_oor_anon.csv"
YEARS = ("HM2017", "HM2019", "L2019")
NAN = float("nan")


# ------------------------------------------------------------ R files, read as data
def unpack(path):
    """Top-level objects of a gzipped XDR R file, as {name: (values, attributes)}."""
    raw = memoryview(gzip.open(path).read())
    assert bytes(raw[:7]) in (b"RDX2\nX\n", b"RDX3\nX\n")
    at = [7]
    symbols = []

    def num():
        at[0] += 4
        return struct.unpack(">i", raw[at[0] - 4:at[0]])[0]

    def bulk(code, width):
        k = num()
        v = array(code, bytes(raw[at[0]:at[0] + k * width]))
        at[0] += k * width
        if sys.byteorder == "little":
            v.byteswap()
        return v

    def node():
        head = num()
        kind, has_attr, has_tag = head & 0xFF, head & 0x200, head & 0x400
        if kind == 254:                                    # NULL
            return None
        if kind == 1:                                      # symbol
            symbols.append(node())
            return symbols[-1]
        if kind == 0xFF:                                   # reference to a symbol
            return symbols[(head >> 8 or num()) - 1]
        if kind == 9:                                      # one string
            k = num()
            if k < 0:
                return None
            at[0] += k
            return bytes(raw[at[0] - k:at[0]]).decode("latin1")
        if kind == 2:                                      # pair list
            if has_attr:
                node()
            tag = node() if has_tag else None
            here = {tag: node()}
            rest = node()
            if rest:
                here.update(rest)
            return here
        if kind in (10, 13):
            v = bulk("i", 4)
        elif kind == 14:
            v = bulk("d", 8)
        elif kind in (16, 19):
            v = [node() for _ in range(num())]
        else:
            raise ValueError(kind)
        return v, (node() if has_attr else None) or {}

    if num() == 3:
        num(), num()
        k = num()
        at[0] += k
    else:
        num(), num()
    return node()


def seconds(text):
    d = datetime.datetime.fromisoformat(text[:19]).replace(tzinfo=datetime.timezone.utc)
    return d.timestamp() + float("0" + text[19:]) if text[19:] else d.timestamp()


class Day:
    pass


def read():
    rows = {}
    with open(CSV, encoding="latin1", newline="") as f:
        for r in csv.DictReader(f):
            if r["isCall"] == "1" and r["focalType"] == "F":
                rows.setdefault((r["ind"], r["t0GPS_UTC"], r["tendGPS_UTC"]), r)
    bydate = collections.defaultdict(list)
    for (who, start, _), r in rows.items():
        bydate[r["date"]].append((seconds(start), who, r["stn_call_type"].split()))
    out = []
    for y in YEARS:
        a, b = unpack(f"{DIR}/{y}_COORDINATES_all_sessions_anon.RData"), unpack(f"{DIR}/{y}_DATAPRESENCE_all_sessions_anon.RData")
        X, dims = a[y + "_allX"]
        Y = a[y + "_allY"][0]
        n, total = dims["dim"][0]
        line, starts = a[y + "_timeLine"][0], [int(v) - 1 for v in a[y + "_dayIdx"][0]] + [len(a[y + "_timeLine"][0])]
        info, ia = a[y + "_indInfo"]
        ids = info[ia["names"][0].index("code")][0]
        gps, aud = b[y + "_gpsOn"][0], b[y + "_audioOn"][0]
        for k, date in enumerate(a[y + "_dates"][0]):
            if date not in bydate:
                continue
            s0, s1 = starts[k], starts[k + 1]
            zero = seconds(line[s0])
            assert seconds(line[s1 - 1]) - zero == s1 - 1 - s0      # one row a second, no gap
            d = Day()
            d.group, d.date, d.n, d.m = y, date, n, (s1 - s0 + 9) // 10
            d.pos = []
            for i in range(n):
                track = []
                for g in range(d.m):
                    five = [j for j in range(s0 + g * 10 - 2, s0 + g * 10 + 3) if s0 <= j < s1 and gps[j * n + i] == 1]
                    xy = [(X[j * n + i], Y[j * n + i]) for j in five if X[j * n + i] == X[j * n + i] and Y[j * n + i] == Y[j * n + i]]
                    track.append((st.median(p[0] for p in xy), st.median(p[1] for p in xy)) if len(xy) >= 3 else None)
                d.pos.append(track)
            d.heard = [[aud[(s0 + g * 10) * n + i] == 1 for g in range(d.m)] for i in range(n)]
            d.calls = sorted((t - zero, ids.index(who), kinds) for t, who, kinds in bydate[date])
            out.append(d)
    return out


# ------------------------------------------------------------ moments
def far(p, q):
    return NAN if p is None or q is None else math.dist(p, q)


FARS = (15, 22, 30)


def moments(d):
    d.four = [sum(h[g] for h in d.heard) >= 4 for g in range(d.m)]
    d.first4 = d.four.index(True) if True in d.four else 0
    d.mom, d.stays = [], 0
    m60 = [[far(p[g], p[g - 6]) if g >= 6 else NAN for g in range(d.m)] for p in d.pos]
    for i, p in enumerate(d.pos):
        calm = [x <= 5 for x in m60[i]]
        g = 0
        while g < d.m:
            if not calm[g]:
                g += 1
                continue
            e = g
            while e + 1 < d.m and calm[e + 1]:
                e += 1
            if (e - g) * 10 >= 60:
                sid = (i, g)
                for t in range(g, e + 1):
                    if t < 24 or t + 12 >= d.m or not all(d.four[t - q] for q in (0, 6, 12, 18, 24)):
                        continue
                    last = far(p[t], p[t - 1])
                    if not last <= 2 or not (d.heard[i][t] and d.heard[i][t - 12]):
                        continue
                    way = [far(p[t], p[t + q]) for q in range(1, 13)]
                    if any(w != w for w in way):
                        continue
                    age = (t - g) * 10
                    others = [m60[o][t] for o in range(d.n) if o != i and m60[o][t] == m60[o][t]]
                    d.mom.append((i, t, sid, bisect.bisect_right((120, 300, 600), age), last > 1,
                                  [max(way) >= D for D in FARS], bool(others) and sum(x > 5 for x in others) <= len(others) / 3))
            g = e + 1


# ------------------------------------------------------------ cues
def heardlast(calls, d, shift=0):
    """Per 10 s point the set of callers in [t-120, t] and in [t-240, t-120)."""
    a, b = [set() for _ in range(d.m)], [set() for _ in range(d.m)]
    for t, who, _ in calls:
        t += 10 * shift
        for g in range(max(0, int(t // 10) - 1), min(d.m, int(t // 10) + 27)):
            lag = 10 * g - t
            if 0 <= lag <= 120:
                a[g].add(who)
            elif 120 < lag <= 240:
                b[g].add(who)
    return a, b


def run(days, choose, placebo=False, donor=None, still=False, need=2, floor=20, ahead=0):
    """ahead 1: voices of the NEXT 120 s. ahead 2: the same, and at most one voice in the last 120 s, for cues and comparison.
    ahead 3: voices of the last 120 s, and at most one voice in the next 120 s, for cues and comparison."""
    cues, left_out = [], 0
    for x, d in enumerate(days):
        mine = heardlast(choose(d), d)
        ok = None
        voices = heardlast(choose(d), d, -12) if ahead in (1, 2) else mine
        coming = heardlast(choose(d), d, -12)[0] if ahead == 3 else None
        if donor:
            s = days[donor[x]]
            sh = d.first4 - s.first4
            voices = heardlast(choose(s), d, sh)
            ok = [0 <= g - sh < s.m and s.four[g - sh] for g in range(d.m)]
        base, cue = collections.defaultdict(list), {}
        for i, t, sid, age, stir, gone, calm in d.mom:
            if ok and not (ok[t] and ok[t - 12] and ok[t - 24]) or still and not calm:
                continue
            now, before = len(voices[0][t] - {i}), len(voices[1][t] - {i})
            if ahead == 2 and len(mine[0][t] - {i}) > 1:
                continue
            if ahead == 3 and len(coming[t] - {i}) > 1:
                continue
            key = i, age, i in mine[0][t], stir
            if now < 2:
                base[key].append(gone)
            if (now < 2 and before >= need) if placebo else now >= need:
                cue.setdefault(sid, (t, key, gone))
        for sid, (t, key, gone) in cue.items():
            b = base[key]
            if len(b) < floor:
                left_out += 1
            else:
                cues.append((x, t // 30, gone, [sum(v[q] for v in b) / len(b) for q in range(len(FARS))], (sid, t)))
    return cues, left_out


def oe(cues, q):
    return sum(c[2][q] for c in cues), sum(c[3][q] for c in cues)


def chance(k, ps):
    """P(at least k) for independent cases, by the Poisson-binomial recursion."""
    below = [1.0] + [0.0] * k
    for p in ps:
        for j in range(k, 0, -1):
            below[j] = below[j] * (1 - p) + below[j - 1] * p
        below[0] *= 1 - p
    return max(0.0, 1 - sum(below[:k]))


def redraw(days, sets, q, rng, runs=2000):
    """95% range for the ratio of the first set, and for first over second, over redrawn dates."""
    tab = [[[0, 0.0] for _ in days] for _ in sets]
    for s, cues in zip(tab, sets):
        for c in cues:
            s[c[0]][0] += c[2][q]
            s[c[0]][1] += c[3][q]
    vals = []
    for _ in range(runs):
        pick = [rng.randrange(len(days)) for _ in days]
        r = []
        for s in tab:
            o, e = sum(s[k][0] for k in pick), sum(s[k][1] for k in pick)
            r.append(o / e if e else NAN)
        if len(r) == 1 and r[0] == r[0]:
            vals.append(r[0])
        elif len(r) == 2 and r[0] == r[0] and r[1]:
            vals.append(r[0] / r[1])
    vals.sort()
    return vals[int(.025 * len(vals))], vals[int(.975 * len(vals))]


def others(days, rng):
    """Another date of the same group-year for each date."""
    out = [None] * len(days)
    for y in YEARS:
        ks = [k for k, d in enumerate(days) if d.group == y]
        while True:
            s = rng.sample(ks, len(ks))
            if all(a != b for a, b in zip(ks, s)):
                break
        for a, b in zip(ks, s):
            out[a] = b
    return out


def studies(cues, n, q, rng, runs):
    """Share of studies of n cues (chorus first, then a cue in it) with p < .05."""
    g = collections.defaultdict(list)
    for c in cues:
        g[c[:2]].append(c)
    g = list(g.values())
    hit = 0
    for _ in range(runs):
        s = [rng.choice(rng.choice(g)) for _ in range(n)]
        hit += chance(sum(c[2][q] for c in s), [c[3][q] for c in s]) < .05
    return hit / runs


def moves(d):
    return [c for c in d.calls if "mo" in c[2]]


def main():
    rng = random.Random(20261223)
    days = read()
    for d in days:
        moments(d)
    days = [d for d in days if d.mom]
    names = [f"{D} m" for D in FARS]
    print(f"dates {len(days)}, listener-days {sum(len({x[0] for x in d.mom}) for d in days)}, "
          f"moments {sum(len(d.mom) for d in days)}, stays {sum(len({x[2] for x in d.mom}) for d in days)}, "
          f"move calls {sum(len(moves(d)) for d in days)}")

    cues, out = run(days, moves)
    pl, plout = run(days, moves, placebo=True)
    print(f"1. cues {len(cues)}, left out {out}, choruses {len({c[:2] for c in cues})}; placebo {len(pl)}, left out {plout}")
    for q, name in enumerate(names):
        o, e = oe(cues, q)
        po, pe = oe(pl, q)
        lo, hi = redraw(days, [cues], q, rng)
        print(f"   {name}: {o} left, {e:.2f} expected, ratio {o / e:.2f} ({lo:.2f} to {hi:.2f}), T-128 p {chance(o, [c[3][q] for c in cues]):.4f}; "
              f"placebo {po} left, {pe:.2f} expected, p {chance(po, [c[3][q] for c in pl]):.4f}")

    st_sets = [run(days, moves, donor=others(days, rng))[0] for _ in range(200)]
    for q, name in enumerate(names):
        o, e = oe(cues, q)
        s = [a / b for a, b in (oe(c, q) for c in st_sets)]
        print(f"2. strangers, {name}: middle {st.median(s):.2f}, p {(1 + sum(v >= o / e for v in s)) / 201:.3f}")

    any_sets = []
    for _ in range(100):
        drawn = {id(d): rng.sample(d.calls, len(moves(d))) for d in days}
        any_sets.append(run(days, lambda d: drawn[id(d)])[0])
    pooled = [c for s in any_sets for c in s]
    for q, name in enumerate(names):
        o, e = oe(cues, q)
        s = [a / b for a, b in (oe(c, q) for c in any_sets)]
        ao, ae = oe(pooled, q)
        lo, hi = redraw(days, [cues, pooled], q, rng)
        print(f"3. any calls, {name}: middle {st.median(s):.2f}, {len(pooled) / 100:.0f} cues; move over any {(o / e) / (ao / ae):.2f} ({lo:.2f} to {hi:.2f})")

    print("4. share of studies with p < .05")
    for q, name in enumerate(names):
        row = [f"{n}: {100 * studies(cues, n, q, rng, 4000 if n == 21 else 600):.1f}%" for n in (21, 100, 400, 800)]
        s21 = st.mean(studies(c, 21, q, rng, 20) for c in st_sets)
        a21 = st.mean(studies(c, 21, q, rng, 40) for c in any_sets)
        print(f"   {name}: move calls " + ", ".join(row) + f"; strangers 21: {100 * s21:.1f}%; any calls 21: {100 * a21:.1f}%")

    quiet, _ = run(days, moves, still=True)
    o, e = oe(quiet, 0)
    lo, hi = redraw(days, [quiet], 0, rng)
    print(f"5. others still, 15 m: {len(quiet)} cues, {o} left, {e:.2f} expected, ratio {o / e:.2f} ({lo:.2f} to {hi:.2f})")

    print("6. reviewer, after the results: power by arithmetic alone, a clean reaction of given strength, independent cases")
    for base in (.01, .032, .076):
        for r in (1.5, 2, 3, 4.5):
            row = []
            for n in (21, 100, 200, 400, 800, 1600):
                k = 0
                while chance(k, [base] * n) >= .05:
                    k += 1
                row.append(f"{n}: {100 * chance(k, [min(1, base * r)] * n):.0f}%")
            print(f"   expected {base:.3f} a case, reaction x{r}: " + ", ".join(row))
    print("   chance of 0 dives in 21 at 0.032 expected: " + ", ".join(f"x{r}: {(1 - .032 * r) ** 21:.2f}" for r in (1, 1.5, 2, 3, 4.5)))

    print("7. reviewer: the 195 left out, 15 m, with a lower floor for comparison moments")
    for floor in (20, 10, 5, 1):
        c, a = run(days, moves, floor=floor)
        o, e = oe(c, 0)
        print(f"   at least {floor}: {len(c)} cues, {a} left out, {o} left, {e:.1f} expected, ratio {o / e:.2f}")

    print("8. reviewer: every call counted, as T-128 counted every coda, 15 m and 30 m")
    c, a = run(days, lambda d: d.calls)
    print(f"   {len(c)} cues, {a} left out, " + ", ".join(f"{names[q]} {oe(c, q)[0]} left, {oe(c, q)[1]:.1f} expected" for q in (0, 2)))
    c, a = run(days, lambda d: [x for x in d.calls if "mo" not in x[2]])
    print(f"   without move calls: {len(c)} cues, {a} left out")

    print("9. reviewer: three or more callers, the published quorum (a planned row that the page leaves out)")
    three, a = run(days, moves, need=3)
    for q in (0, 2):
        o, e = oe(three, q)
        lo, hi = redraw(days, [three], q, rng)
        print(f"   {names[q]}: {len(three)} cues, {o} left, {e:.1f} expected, ratio {o / e:.2f} ({lo:.2f} to {hi:.2f}); studies of 21 with p < .05: "
              f"{100 * studies(three, 21, q, rng, 4000):.1f}%, of 100: {100 * studies(three, 100, q, rng, 600):.1f}%")

    print("10. reviewer: does the link point forward in time? 15 m and 22 m")
    for name, kw in (("last 2 min", {}), ("next 2 min, whatever came before", {"ahead": 1}), ("next 2 min, at most one before", {"ahead": 2}), ("last 2 min, at most one after", {"ahead": 3}),
                     ("2 to 4 min ago, at most one since", {"placebo": True})):
        c, _ = run(days, moves, **kw)
        text = []
        for q in (0, 1):
            o, e = oe(c, q)
            lo, hi = redraw(days, [c], q, rng)
            text.append(f"{names[q]} {o} left, {e:.1f} expected, {o / e:.2f} ({lo:.2f} to {hi:.2f})")
        print(f"   {name}: {len(c)} cues, " + "; ".join(text))

    print("11. reviewer: other calls made at the same time as the move calls, 15 m (each move call swapped for the nearest unused call of another kind)")
    swap, gaps = {}, []
    for d in days:
        rest, got = [c for c in d.calls if "mo" not in c[2]], []
        for c in moves(d):
            j = min(range(len(rest)), key=lambda j: abs(rest[j][0] - c[0]))
            gaps.append(abs(rest[j][0] - c[0]))
            got.append(rest.pop(j))
        swap[id(d)] = got
    c, a = run(days, lambda d: swap[id(d)])
    o, e = oe(c, 0)
    lo, hi = redraw(days, [c], 0, rng)
    l2, h2 = redraw(days, [cues, c], 0, rng)
    mo, me = oe(cues, 0)
    print(f"   {len(c)} cues, {a} left out, {o} left, {e:.1f} expected, ratio {o / e:.2f} ({lo:.2f} to {hi:.2f}); move calls over these {(mo / me) / (o / e):.2f} ({l2:.2f} to {h2:.2f}); "
          f"swapped call within {st.median(gaps):.1f} s (middle), {sorted(gaps)[int(.9 * len(gaps))]:.1f} s (nine in ten)")
    sw = []
    for _ in range(200):
        a_, b_ = oe(run(days, lambda d: swap[id(d)], donor=others(days, rng))[0], 0)
        sw.append(a_ / b_)
    print(f"   strangers for these: middle {st.median(sw):.2f}, p {(1 + sum(v >= o / e for v in sw)) / 201:.3f}")


main()
