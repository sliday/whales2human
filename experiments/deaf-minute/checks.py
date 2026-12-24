"""Chosen after the score. Attempts to turn the result of deaf_minute.py round.

checks.py S06 retag.csv     prints counts, no single time
"""
import sys

import numpy as np

import deaf_minute as m


def line(R, how, windows, rng):
    out, ps = [], []
    for w in windows:
        real, null = sum(bool(m.recent(r, r.when, w)) for r in R), m.chance(R, how, w, rng)
        ps.append(m.p_low(null, real))
        out.append(f"{real} against {null.mean():.2f}, p {ps[-1]:.4f}")
    return " | ".join(out), ps


def mirrored(R):
    """the same rests run backwards: leaving becomes coming up"""
    out = []
    for r in R:
        q = object.__new__(m.Rest)
        q.tag, q.size, q.when = r.tag, r.size, np.sort(r.size - r.when)
        q.clock = {k: (h[-1] - h[::-1], s[-1] - s[::-1]) for k, (h, s) in r.clock.items()}
        out.append(q)
    return out


def main():
    D, rng, both = m.load(sys.argv[1], sys.argv[2]), np.random.default_rng(3), ((m.LAST, -1), m.BEFORE)
    R = m.build(D, "another whale")
    print("1. another whale's codas, listing clock, last minute | one to five minutes")
    print("   before leaving:   ", line(R, "by listing", both, rng)[0])
    print("   after coming up:  ", line(mirrored(R), "by listing", both, rng)[0])
    print("2. other shares listed above 0.5 m, 0.5-1 m, 1-2 m, deeper")
    for w in ([.02, .5, .85, .96], [.05, .5, .85, .96], [.2, .5, .85, .96], [.4, .6, .85, .96], [1, 1, 1, 1]):
        text, p = line(m.build(D, "another whale", w), "by listing", both, rng)
        print(f"   {w}: {text} -> {m.verdict(*p)}")
    text, p = line(m.build(D, "another whale", lambda t: [.86, .9, .95, .96] if t == "sw090b" else m.LISTED), "by listing", both, rng)
    print(f"   090b listing 86% at the surface, as T-1487 counts: {text} -> {m.verdict(*p)}")
    print("3. rest ends at the 10 m crossing")
    text, p = line(m.build(D, "another whale", onset=False), "by listing", both, rng)
    print(f"   {text} -> {m.verdict(*p)}")
    print("4. one tag for each date (the one with most rests)")
    n = {}
    for r in R:
        n[r.tag] = n.get(r.tag, 0) + 1
    keep = {max((t for t in n if t[:-1] == d), key=lambda t: (n[t], t)) for d in {t[:-1] for t in n}}
    Q = [r for r in R if r.tag in keep]
    text, p = line(Q, "by listing", both, rng)
    print(f"   {len(Q)} rests: {text} -> {m.verdict(*p)}")
    print("5. windows before leaving, seconds")
    for w in ((30, -1), (120, -1), (300, -1), (120, 60), (180, 60), (600, 60), (600, 300)):
        print(f"   {w[0]} to {max(w[1], 0)}: {line(R, 'by listing', (w,), rng)[0]}")
    print("6. does the last minute add anything while the exchange is alive? chance to leave by time since another whale's coda")
    edges, exposure, left = [60, 300, 600, np.inf], np.zeros(4), np.zeros(4, int)
    for r in R:
        t = np.arange(int(np.ceil(r.when[0])), r.size)
        since = t - r.when[np.searchsorted(r.when, t, "right") - 1]
        exposure += np.bincount(np.searchsorted(edges, since), minlength=4)
        left[np.searchsorted(edges, r.size - r.when[-1])] += 1
    for name, e, k in zip(("up to 1 min", "1 to 5 min", "5 to 10 min", "over 10 min"), exposure, left):
        print(f"   {name:12s}: {k:2d} departures in {e / 60:6.1f} min of rest, {60 * k / e * 10:.2f} for each 10 min")
    f = exposure[0] / exposure[:2].sum()
    print(f"   within 5 min of a coda: {left[0]} of {left[:2].sum()} departures came in the first minute, which holds {f:.0%} of that time; p {(1 - f) ** left[:2].sum() if left[0] == 0 else np.nan:.3f}")
    print("7. the wearer's own codas, and what a second tag lists")
    own = {t: (z, np.c_[c[c[:, 1] == 1, 0], np.zeros((c[:, 1] == 1).sum())]) for t, (z, c) in D.items()}
    O = m.build(own, "another whale")
    text, p = line(O, "by listing", both, rng)
    print(f"   own codas, {len(O)} rests: {text} -> {m.verdict(*p)}")
    print("8. tags:", ", ".join(f"{t} {k}" for t, k in sorted(n.items())))
    print("9. is the pile of departures 5 to 10 min after the last coda a clock? the same count at the other end of the rest")
    size = np.array([r.size for r in R]) / 60
    print(f"   rests with a coda last {np.median(size):.1f} min (median; {np.percentile(size, 25):.1f} to {np.percentile(size, 75):.1f})")
    for name, S in (("last coda 5 to 10 min before leaving", R), ("first coda 5 to 10 min after coming up", mirrored(R))):
        def count(pick):
            gap = [r.size - pick(r) for r in S]
            return sum(((g > 300) & (g <= 600)).astype(int) for g in gap)
        real, null = int(count(lambda r: r.when.max())), count(lambda r: r.turn("by listing", rng, m.DRAWS).max(1))
        dates = {r.tag[:-1] for r in S if 300 < r.size - r.when.max() <= 600}
        print(f"   {name}: {real} of {len(S)} on {len(dates)} dates, by chance {null.mean():.2f}, one-sided p {(1 + (null >= real).sum()) / (len(null) + 1):.4f}")
    print("10. rests of the same tags without any listed coda: is the silence before leaving just an ordinary pause between dives?")
    plain = []
    for t in sorted(n):
        z, c = D[t]
        plain += [(b - a) / 60 for a, b in m.rests(z) if not ((c[:, 0] >= a) & (c[:, 0] < b)).any()]
    print(f"   {len(plain)} rests, median {np.median(plain):.1f} min ({np.percentile(plain, 25):.1f} to {np.percentile(plain, 75):.1f}); {np.mean((np.array(plain) > 5) & (np.array(plain) <= 10)):.0%} last 5 to 10 min")


if __name__ == "__main__":
    main()
