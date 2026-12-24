"""Checks chosen after the planned tables. python3 -I after.py CODAS.csv DIR..."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plays as P  # noqa: E402

A3 = ("call", "turn", "dive")


def score(lib, a, seed=7, **k):
    return P.world(lib, np.random.default_rng(seed), a, P.MEASURES.index(a), **k)


def main():
    dates, unit = P.load(sys.argv[1], sys.argv[2:])
    L = P.library(dates, "quiet", seed=13)                          # the library of the planned tables
    N = lambda lib, a, **k: P.say(P.need(score(lib, a, **k)["D"], lib))

    print("1. Chosen design (quiet, up to 6 plays): days by share of codas answered, 20% 25% 33% 50% 67%")
    for a in A3:
        print("  ", a, *(N(L, a, coda=s, cap=6) for s in (.2, .25, .33, .5, .67)))

    print("2. Luck of the draw: the same at 33% and 50% with five other seeds (new runs of the plan each time)")
    libs = [P.library(dates, "quiet", seed=100 + i) for i in range(5)]
    for a in A3:
        for s in (.33, .5):
            print("  ", a, f"{s:.0%}", *(P.say(P.need(score(l, a, seed=50 + i, coda=s, cap=6)["D"], l, seed=70 + i)) for i, l in enumerate(libs)))

    print("3. One date left out, then one family left out: least and most days, 33%, up to 6 plays")
    groups = {}
    for d in dates:
        groups.setdefault({"U": "F&U", "F": "F&U"}.get(unit[d], unit[d]), []).append(d)
    for a in A3:
        D = score(L, a, coda=.33, cap=6)["D"]
        one = {d: P.need(D[L["date"] != i], L) or 999 for i, d in enumerate(dates)}
        fam = {f: P.need(D[~np.isin(L["date"], [list(dates).index(d) for d in ds])], L) or 999 for f, ds in groups.items()}
        print("  ", a, "date:", min(one.values()), "to", max(one.values()), "  family:", fam)

    print("4. A no: the share answered that a study of so many days finds in 95 of 100 tries (steps of 2%), and in 80")
    for a in A3:
        for n in (9, 14, 21, 30):
            got = {}
            for s in np.arange(.1, 1.001, .02):
                f = P.power(score(L, a, coda=s, cap=6)["D"], L, n)
                for want in (.95, .8):
                    if f >= want:
                        got.setdefault(want, s)
            print("  ", a, n, "days:", *(f"{want:.0%} at {got[want]:.0%}" if want in got else f"{want:.0%} never" for want in (.95, .8)))

    print("5. Fewer families, more days with each: families needed when all families answer alike, 1, 2, 3 days each (33%, up to 6 plays)")
    for a in A3:
        D = score(L, a, coda=.33, cap=6)["D"]
        print("  ", a, *(P.say(P.need(D, L, visits=v)) for v in (1, 2, 3)))

    print("6. A day counts by its number of plays instead of equally (33%, 50%); false yes at 14 days")
    for a in A3:
        out = []
        for s in (.33, .5, 0):
            w = score(L, a, coda=s, cap=6)
            x = w["D"] * w["plays"]
            out.append(P.say(P.need(x, L)) if s else f"{100 * P.power(x, L, 14, sign=0):.1f}")
        print("  ", a, *out)

    print("7. Dives: another time limit, and plays only 2 to 4 minutes after a whale came up (33%, 50%, false yes at 14 days, plays a day)")
    was, seen = P.outcomes, {}

    def early(w, t, rng, **k):
        s = t - w["t0"]
        return was(w, t, rng, **k) if 0 <= s < w["n"] and w["begin"][s] >= 0 and s - w["begin"][s] <= 240 else None
    P.outcomes = early
    E = P.library(dates, "quiet", seed=13, gap=600)
    P.outcomes = was
    for a in A3:
        w = score(E, a, cap=6)
        print("   early plays only,", a, N(E, a, coda=.33, cap=6), N(E, a, coda=.5, cap=6), f"{100 * P.power(w['D'], E, 14, sign=0):.1f}", f"{w['plays'].mean():.1f}")

    print("8. How many studies of 4 groups (Rendell and Whitehead 2005) could pass with the group as unit, if every coda is answered:",
          f"{P.power(score(L, 'call', coda=1.)['D'], L, 4):.0%}; with 6 groups {P.power(score(L, 'call', coda=1.)['D'], L, 6):.0%}")
    print("9. Plays needed in all (days x plays a day), call, 33%, by limit:",
          *(f"{c}: {(lambda n, w: round(n * w['plays'].mean()))(P.need(score(L, 'call', coda=.33, cap=c)['D'], L), score(L, 'call', coda=.33, cap=c))}" for c in (2, 4, 6, 8, 16)))
    print("10. False yes of the chosen design (quiet, up to 6), nobody / boat / any sound / any sound with tiring, at 9, 14, 21 days")
    for a in A3:
        for n in (9, 14, 21):
            print("  ", a, n, *(f"{100 * P.power(score(L, a, cap=6, **k)['D'], L, n, sign=0):.1f}" for k in (dict(), dict(boat=.33), dict(coda=.33, noise=.33), dict(coda=.33, noise=.33, tire=.7))))


main()
