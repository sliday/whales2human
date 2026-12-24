"""The rule and its score.

For every departure: which share of the rests that had lasted as long, this one included, had a coda
in the last BACK columns? The sum of these shares is expected, the departures after a coda are seen."""
import sys

import numpy as np

FIRST, BACK, LEAST = 2, 4, 5   # columns of 1.065 min; fewest rests to compare
DATE = {"222a": "222", "222b": "222", "228a": "228", "228b": "228"}      # the others stand alone


def calling(rest, age, first=FIRST, back=BACK):
    return any(first <= a and age - back <= a <= age for a in rest.codas)


def dipped(rest, age, back=BACK):
    return any(age - back <= a <= age for a in rest.dips)


def score(rests, first=FIRST, back=BACK, least=LEAST, same=False, dips=False, closed=False):
    """Rows (whale, age, coda before leaving, share expected, rests compared)."""
    rows, skipped = [], 0
    for r in rests:
        if r.open or r.length < first:
            continue
        age = r.length
        alike = [q for q in rests if q.length >= age and not (q.open and q.length == age)
                 and (not same or q.whale == r.whale) and (not dips or dipped(q, age) == dipped(r, age))
                 and (not closed or not q.open)]
        if len(alike) < least:
            skipped += 1
            continue
        rows.append((r.whale, age, calling(r, age, first, back), float(np.mean([calling(q, age, first, back) for q in alike])), len(alike)))
    return rows, skipped


def tail(rows):
    """Departures after a coda, expected, and the chance of so few or fewer."""
    dist = np.array([1.0])
    for r in rows:
        dist = np.convolve(dist, [1 - r[3], r[3]])
    seen = sum(r[2] for r in rows)
    return int(seen), float(sum(r[3] for r in rows)), float(dist[: seen + 1].sum())


def show(name, rows, skipped=0):
    seen, want, p = tail(rows)
    print(f"{name}: {len(rows)} departures compared, {skipped} not; after a coda {seen}, expected {want:.2f}, chance {p:.4f}")
    return seen, want, p


def first_coda(rests, first=FIRST, wait=BACK, least=LEAST):
    """Second look: one case per rest, its first coda. Does the whale leave within WAIT columns?"""
    rows = []

    def leaves(r, age):
        return None if r.open and r.length - age <= wait else r.length - age <= wait

    for r in rests:
        ages = [a for a in r.codas if a >= first]
        if not ages or leaves(r, ages[0]) is None:
            continue
        age = ages[0]
        alike = [leaves(q, age) for q in rests if q is not r and q.length >= age and not any(first <= a <= age for a in q.codas)]
        alike = [v for v in alike if v is not None]
        if len(alike) >= least:
            rows.append((r.whale, age, leaves(r, age), float(np.mean(alike)), len(alike)))
    return rows


def verdict(rests):
    rows, _ = score(rests)
    seen, want, p = tail(rows)
    if want < 3:
        return "NO DECISION"
    for d in sorted({DATE.get(r.whale, r.whale) for r in rests}):
        s, e, _ = tail(score([r for r in rests if DATE.get(r.whale, r.whale) != d])[0])
        if s and s >= e:
            return "NOT HELD"
    return "HELD" if p <= .05 and seen <= want / 2 else "NOT HELD"


if __name__ == "__main__":
    sys.path.insert(0, sys.argv[1])
    import figure
    R = figure.collect(sys.argv[2])
    print(len(R), "rests,", sum(not r.open for r in R), "end in a deep dive")
    rows, skipped = score(R)
    show("PLANNED", rows, skipped)
    print("VERDICT", verdict(R))
    for d in sorted({DATE.get(r.whale, r.whale) for r in R}):
        show(f"without date {d}", *score([r for r in R if DATE.get(r.whale, r.whale) != d]))
    for w in sorted({r.whale for r in R}):
        got = [r for r in rows if r[0] == w]
        print(f"departures of {w}: {len(got)}, after a coda {sum(r[2] for r in got)}, expected {sum(r[3] for r in got):.2f}; rests with a coda that counts {sum(any(a >= FIRST for a in r.codas) for r in R if r.whale == w)}")
    show("same whale only, 3 rests or more", *score(R, same=True, least=3))
    show("alike in dips below 22.5 m in the last 4 columns", *score(R, dips=True))
    show("open rests left out", *score(R, closed=True))
    for b in (2, 3, 5, 6, 9):
        show(f"coda in the last {b} columns", *score(R, back=b))
    for f in (0, 1, 5):
        show(f"codas from column {f}", *score(R, first=f))
    case = first_coda(R)
    show("one case per rest, its first coda", case)
    print("first codas (whale, minutes after surfacing, left within the wait, share of alike rests):", [(r[0], round(r[1] * 1.065), r[2], round(r[3], 2)) for r in case])
    print("departures after a coda (whale, minutes after surfacing, share):", [(r[0], round(r[1] * 1.065), round(r[3], 2)) for r in rows if r[2]])
