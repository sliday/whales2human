"""Checks chosen after the score of score.py was known. No vote.

Section H and the label of the "next 120 s" row in E date from the review of 23 December 2026. That row had been
labelled "at most one before", which the program never asked. The numbers of A to G are unchanged.

    python3 -I experiments/meerkat-control/posthoc.py DIR
"""
import collections
import os
import random
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as s  # noqa: E402


def line(name, cues, days, rng, q=0, null=None):
    o, e, r = s.ratio(cues, q)
    lo, hi = s.boot(cues, len(days), q, rng)
    print(f"   {name:46s} {len(cues):4d} cues, {o:3d} left, {e:5.1f} expected, {r:.2f} ({lo:.2f} to {hi:.2f})"
          + (f", strangers {null:.2f}" if null is not None else ""))
    return r


def strangers(days, rng, runs=50, **kw):
    return statistics.median(s.ratio(s.study(days, s.move, donors=s.derange(days, rng), **kw)[0], 0)[2] for _ in range(runs))


def variant(days, keep=None, ref=lambda v: v <= 1, cue=lambda v, w: v >= 2, stratum=None, calls=s.move, ahead=False, shift=0):
    """score.study written out with switches. keep(day, moment, new) drops moments, stratum(moment) adds to the match."""
    out = []
    for di, day in enumerate(days):
        cs = calls(day)
        own, _ = s.masks(cs, day["m"])
        new, old = s.masks(cs, day["m"], shift - 12 if ahead else shift)
        refs, first = collections.defaultdict(list), {}
        for x in day["M"]:
            i, t, stay, age, moved, y, still = x
            if keep and not keep(day, x, new):
                continue
            me = 1 << i
            v, w = (new[t] & ~me).bit_count(), (old[t] & ~me).bit_count()
            k = (i, age, bool(own[t] & me), moved, stratum(day, x) if stratum else 0)
            if ref(v):
                refs[k].append(y)
            if cue(v, w) and stay not in first:
                first[stay] = (t, k, y)
        for t, k, y in first.values():
            if len(refs[k]) >= s.MINREF:
                out.append((di, t // 30, y, tuple(sum(z[q] for z in refs[k]) / len(refs[k]) for q in range(len(y)))))
    return out


def main(folder):
    raw = s.load(folder)
    days = [d for d in map(s.prepare, raw) if d["M"]]
    rng = random.Random(7)
    assert variant(days) == s.study(days, s.move)[0]
    print("A. A distance at which leaving is as rare as in T-128 (0.032 expected per cue)")
    for D in (18.0, 20.0, 22.0, 25.0):
        s.FAR = (15.0, D)
        dd = [d for d in map(s.prepare, raw) if d["M"]]
        c, p = s.study(dd, s.move)[0], s.study(dd, s.move, placebo=True)[0]
        _, e, r = s.ratio(c, 1)
        got = {n: s.small(c, p, n, 1, rng, 1000 if n == 21 else 200)[1] for n in (21, 100, 200, 400, 800)}
        print(f"   {D:.0f} m: {e / len(c):.3f} expected per cue, ratio {r:.2f}, p < .05 in "
              + ", ".join(f"{100 * v:.1f}% with {n}" for n, v in got.items()))
    s.FAR = (15.0, 30.0)
    days = [d for d in map(s.prepare, raw) if d["M"]]
    base = s.study(days, s.move)[0]
    print("B. Is the link the work of a few? 15 m")
    line("all", base, days, rng, null=strangers(days, rng))
    for g in ("HM2017", "HM2019", "L2019"):
        dd = [d for d in days if d["group"] == g]
        line(g, s.study(dd, s.move)[0], dd, rng, null=strangers(dd, rng))
    lo = []
    for k in range(len(days)):
        lo.append((s.ratio([c for c in base if c[0] != k], 0)[2], days[k]["date"]))
    print("   leaving out one date: lowest", "%.2f without %s" % min(lo), "highest", "%.2f without %s" % max(lo))
    print("C. Was the listener on its way already? 15 m")

    def back(day, x, n):
        a, b = day["P"][x[0]][x[1] - n], day["P"][x[0]][x[1]]
        return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
    line("matched also on metres in the last 60 s (0-1.5-3-5)", variant(days, stratum=lambda d, x: sum(back(d, x, 6) > v for v in (1.5, 3))), days, rng)
    line("only moments 60 s or more into the stay", variant(days, keep=lambda d, x, n: starts[id(d), x[2]] + 6 <= x[1]) if (starts := first_of(days)) else [], days, rng)
    line("moved at most 1 m in the last 10 s", variant(days, keep=lambda d, x, n: not x[4]), days, rng)
    line("the second caller has just joined (not a cue 10 s ago)", fresh(days), days, rng)
    print("D. How many callers? 15 m, against moments with at most one")
    for k in (1, 2, 3, 4):
        line(f"exactly {k}" if k < 4 else "4 or more", variant(days, cue=lambda v, w, k=k: v == k if k < 4 else v >= 4, ref=(lambda v: v == 0) if k == 1 else (lambda v: v <= 1)), days, rng)
    print("E. Calls moved in time within the same day, 15 m (0 = real; minus = listeners' moments set against later calls)")
    print("   " + ", ".join(f"{m:+d} min {s.ratio(variant(days, shift=m * 6), 0)[2]:.2f}" for m in (-20, -15, -10, -6, -4, -2, -1, 0, 1, 2, 4, 6, 10, 15, 20)))
    line("two callers in the NEXT 120 s, whatever came before", variant(days, ahead=True, cue=lambda v, w: v >= 2), days, rng)
    line("placebo of T-128, 2 to 4 min ago", s.study(days, s.move, placebo=True)[0], days, rng, null=strangers(days, rng, placebo=True))
    print("F. Is it the kind of call or that move calls come in bunches? 15 m, 100 draws")

    def bunched(day):
        cs, other = s.move(day), [c for c in day["C"] if "mo" not in c[2]]
        lo_, hi_ = day["C"][0][0], day["C"][-1][0]
        off = rng.uniform(0, hi_ - lo_)
        out, used = [], set()
        for c in cs:
            t = lo_ + (c[0] - lo_ + off) % (hi_ - lo_)
            j = min((j for j in range(len(other)) if j not in used), key=lambda j: abs(other[j][0] - t))
            used.add(j)
            out.append(other[j])
        return out
    draws = []
    for _ in range(100):
        memo = {id(d): bunched(d) for d in days}
        draws.append(s.study(days, lambda d: memo[id(d)])[0])
    print(f"   other calls bunched like move calls: {statistics.mean(map(len, draws)):.0f} cues, median ratio "
          f"{statistics.median(s.ratio(c, 0)[2] for c in draws):.2f}; move calls over these {'%.2f (%.2f to %.2f)' % s.matters(base, draws, len(days), 0, rng)}")
    pool = [[c for _ in range(20) for c in s.study(days, s.anykind(rng, k))[0]] for k in ("cc", "mo")]
    print(f"   move calls over close calls {'%.2f (%.2f to %.2f)' % s.matters(base, pool[:1], len(days), 0, rng)}")
    print("G. T-128 told a chorus of 21 from different dates cannot do better: departures needed for p < .05 with the mean expected share")
    for q in (0, 1):
        e = s.ratio(base, q)[1] / len(base)
        need = next(k for k in range(22) if s.tail(k, [e] * 21) < .05)
        print(f"   {s.FAR[q]:.0f} m: {e:.3f} per cue, {need} of 21 needed, ratio {need / 21 / e:.1f}")
    after_review(days, base)


def after_review(days, base):
    rng = random.Random(8)
    print("H. Added after the review, 15 m unless said otherwise")
    past = {id(d): s.masks(s.move(d), d["m"])[0] for d in days}
    coming = {id(d): s.masks(s.move(d), d["m"], -12)[0] for d in days}

    def few(side):
        return lambda d, x, new: (side[id(d)][x[1]] & ~(1 << x[0])).bit_count() <= 1
    line("callers only BEFORE: 2+ in the last 120 s, 0-1 next", variant(days, keep=few(coming)), days, rng)
    line("callers only AFTER: 2+ in the next 120 s, 0-1 last", variant(days, ahead=True, keep=few(past)), days, rng)

    def swapped(day):
        """For every move call the nearest call of another kind that is not used yet."""
        other, out = [c for c in day["C"] if "mo" not in c[2]], []
        for c in s.move(day):
            j = min(range(len(other)), key=lambda j: abs(other[j][0] - c[0]))
            gaps.append(abs(other[j][0] - c[0]))
            out.append(other.pop(j))
        return out
    gaps = []
    memo = {id(d): swapped(d) for d in days}
    same = s.study(days, lambda d: memo[id(d)])[0]
    line("calls of other kinds at the same moments", same, days, rng)
    gaps.sort()
    print(f"      middle distance to the move call {statistics.median(gaps):.1f} s, nine in ten within {gaps[int(.9 * len(gaps))]:.1f} s; "
          "move calls over these %.2f (%.2f to %.2f)" % s.matters(base, [same], len(days), 0, rng))
    for need in (2, 3):
        c, p = s.study(days, s.move, need)[0], s.study(days, s.move, need, placebo=True)[0]
        print(f"   {need} or more callers, studies of 21 with p < .05: "
              + ", ".join(f"{100 * s.small(c, p, 21, q, rng, 2000)[1]:.1f}% at {s.FAR[q]:.0f} m" for q in (0, 1)))
    c, left = s.study(days, lambda d: d["C"])
    print(f"   every call counted, no thinning: {len(c)} cues, {left} left out")
    keep = s.MINREF
    for s.MINREF in (10, 5, 1):
        c, left = s.study(days, s.move)
        print(f"   at least {s.MINREF} comparison moments: {len(c)} cues, {left} left out, ratio {s.ratio(c, 0)[2]:.2f}")
    s.MINREF = keep
    print("   Cases needed if they were independent, for p < .05 in 80% of studies")
    for e in (.032, .076):
        print(f"      {e} expected per case: " + ", ".join(f"{enough(e, r)} for a ratio of {r}" for r in (1.5, 2, 3)))


def enough(e, r):
    """Smallest n (in steps of 10) from which on at least 80% of studies of n independent cases reach p < .05."""
    def share(n):
        def over(p):
            pmf, out = (1 - p) ** n, []
            for k in range(n + 1):
                out.append(pmf)
                pmf *= (n - k) / (k + 1) * p / (1 - p)
            return out
        a, b = over(e), over(min(1, e * r))
        t, k = 1.0, 0
        while t >= .05:
            t -= a[k]
            k += 1
        return 1 - sum(b[:k])
    n = 2000
    while n > 10 and share(n - 10) >= .8:
        n -= 10
    return n


def first_of(days):
    out = {}
    for d in days:
        for x in d["M"]:
            out.setdefault((id(d), x[2]), x[1])
    return out


def fresh(days):
    """Cue: first moment of a stay with two callers when 10 s earlier the listener, in the same stay, had fewer."""
    out = []
    for di, day in enumerate(days):
        new, _ = s.masks(s.move(day), day["m"])
        refs, first, prev = collections.defaultdict(list), {}, {}
        for i, t, stay, age, moved, y, still in day["M"]:
            v = (new[t] & ~(1 << i)).bit_count()
            k = (i, age, bool(new[t] >> i & 1), moved)
            if v <= 1:
                refs[k].append(y)
            elif stay not in first and prev.get((stay, t - 1), 9) <= 1:
                first[stay] = (t, k, y)
            prev[stay, t] = v
        for t, k, y in first.values():
            if len(refs[k]) >= s.MINREF:
                out.append((di, t // 30, y, tuple(sum(z[q] for z in refs[k]) / len(refs[k]) for q in range(2))))
    return out


if __name__ == "__main__":
    main(sys.argv[1])
