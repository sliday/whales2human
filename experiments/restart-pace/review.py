"""Post hoc checks requested in review 6483320550. No new test dates."""
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from math import exp, sqrt
from pathlib import Path
from statistics import correlation, mean, pstdev, quantiles

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

DAYS = [a[:-1] for a, *_ in score.PAIRS]
SHIFTS = (0, -60, -40, -20, 20, 40, 60)


def forecasts(cases, size):
    rows = []
    for day in DAYS:
        train = [c for c in cases if c.date != day]
        fit = score.fit(train, size)
        rows.extend((c, fit(c)-c.y) for c in cases if c.date == day)
    return rows


def by_day(rows, weight):
    losses = defaultdict(list)
    for c, e in rows:
        losses[c.date].append((e + weight*c.cue)**2)
    return [mean(losses[d]) for d in DAYS]


def compare(cases, size):
    rows = forecasts(cases, size)
    base = by_day(rows, 0)
    # Minimum of the date-weighted quadratic on the scored outcomes.
    minus, plus = (mean(by_day(rows, w)) for w in (-1, 1))
    best = (minus-plus)/(2*(minus+plus-2*mean(base)))
    print("B only" if size == 5 else "shared",
          "cue vs residual r", round(correlation([c.cue for c, e in rows],
                                                 [-e for c, e in rows]), 6))
    for w in (.10, .05, .01, best):
        loss = by_day(rows, w)
        print(f"w {w:.6f}  {mean(base):.9f} -> {mean(loss):.9f}",
              "wins", *(d for d, x, y in zip(DAYS, base, loss) if y < x))
    if size == 5:
        # Apply the same earlier and rotated controls to B alone.
        cues = defaultdict(list)
        for c, e in rows:
            cues[c.tag].append(c.cue)
        controls = defaultdict(list)
        for c, e in rows:
            earlier = e + .1*(c.x[6]-c.x[5])
            others = cues[c.tag].copy()
            others.remove(c.cue)
            rotated = mean((e+.1*v)**2 for v in others or [c.cue])
            controls[c.date].append((earlier**2, rotated))
        print("B earlier and rotated",
              *score.fmt([mean(mean(pair[i] for pair in day) for day in controls.values())
                          for i in (0, 1)]))
        # Keep the original held-date predictions. Select only for reporting.
        long = [(c, e) for c, e in rows if exp(c.x[2]) >= 10]
        for panel in (rows, long):
            counts = Counter(c.date for c, e in panel)
            print("B baseline and B + 10%", len(panel))
            for d, n, x, y in zip(DAYS, map(counts.get, DAYS), by_day(panel, 0), by_day(panel, .1)):
                print(d, n, f"{x:.9f} {y:.9f}")
            print("mean", *score.fmt([mean(by_day(panel, w)) for w in (0, .1)]))
    else:
        for c, e in rows:
            fixed = e+.1*c.cue
            if round(e, 9) == round(fixed, 9) and fixed != e:
                print("rounded tie", c.tag, c.row, "error change", f"{fixed-e:.3g}")


def window(times, lo, hi, closed, shift=0):
    left = bisect_left if closed else bisect_right
    return [x+shift for x in times[left(times, lo-shift):bisect_right(times, hi-shift)]]


def screens(tags, strict):
    # Freeze eligibility at the nominal clock. Shift only the A list used
    # to count matching delays. Do not select or refit forecasts on shifts.
    hits = defaultdict(Counter)
    kept = Counter()
    tolerant = Counter()
    for left, right, offset, lstop, rstop in score.PAIRS:
        l = score.track(tags[left], lstop, 0)
        r = score.track(tags[right], rstop, offset)
        for tag, A, B in ((left, r, l), (right, l, r)):
            a, b = A[0], B[0]
            for i in range(1, len(b)):
                p, t = b[i-1:i+1]
                if not 6 <= t-p <= 60:
                    continue
                result = score.decision(A, B, i, strict)
                if isinstance(result, str) and result != "prior copy":
                    continue
                for late, lo, hi in ((False, p-20, p), (True, t-3, t+10.5)):
                    if late and (i+5 >= len(b) or score.pace(b, i+5) is None):
                        break
                    counts = hits["later" if late else "prior"]
                    counts["total"] += 1
                    bw = window(b, lo, hi, late)
                    aw = window(a, lo, hi, late)
                    exact = score.copies(aw, bw, strict)
                    fuzzy = score.copies(aw, bw, strict, width=.004 + 1e-10)
                    counts[0] += exact
                    for shift in SHIFTS[1:]:
                        shifted = window(a, lo, hi, late, shift)
                        counts[shift] += score.copies(shifted, bw, strict)
                    if exact != fuzzy:
                        print("boundary", tag, B[2][i], "later" if late else "prior")
                    if not late:
                        prior_fuzzy = fuzzy
                        tolerant["issued"] += not fuzzy
                    elif not prior_fuzzy and not fuzzy:
                        tolerant["scored"] += 1
                    if exact:
                        break
                    if late:
                        kept[tag[:-1]] += 1
    print("strict", strict, "scored", *[kept[d] for d in DAYS])
    for name, counts in hits.items():
        print(name, counts["total"], "flags", *[counts[s] for s in SHIFTS])
    print("with tolerance", dict(tolerant))


def main(path):
    tags = score.read(path)
    _, cases, _ = score.collect(tags)
    gaps = [exp(c.x[2]) for c in cases]
    daily = [[c.cue for c in cases if c.date == day] for day in DAYS]
    center = mean(map(mean, daily))
    variance = mean(mean((cue-center)**2 for cue in day) for day in daily)
    print("equal-date cue SD", round(sqrt(variance), 6))
    print("gap quartiles", *score.fmt(quantiles(gaps, n=4, method="inclusive")),
          "below 10", sum(g<10 for g in gaps), "cue SD", round(pstdev(c.cue for c in cases), 6))
    keys = {(c.tag, c.row) for c in cases}
    close = total = 0
    for a, b, off, *_ in score.PAIRS:
        first = [t for t, (_, i) in tags[a].items() if (a, i) in keys]
        second = [t+off for t, (_, i) in tags[b].items() if (b, i) in keys]
        total += len(first)
        close += sum(any(abs(t-u) <= 60 for u in second) for t in first)
    print("reverse within 60 s", close, "of", total)
    for size in (5, 9):
        compare(cases, size)
    print("screen shifts", *SHIFTS)
    for strict in (False, True):
        screens(tags, strict)


if __name__ == "__main__":
    main(sys.argv[1])
