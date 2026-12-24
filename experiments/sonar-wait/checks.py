"""Planned checks without a decision. checks.py DATA"""
import sys

import numpy as np

import sonar_wait as m

D, rng = m.load(sys.argv[1]), np.random.default_rng(5)


def show(name, rows, cue=2, strata=(0,), adjust=True, unit="s"):
    t = m.Test(rows, cue, strata, adjust)
    if not t.g:
        return print(f"   {name}: no stratum with both kinds")
    real, _, p = t.run(rng)
    print(f"   {name}: {t.size()}; {real:+.2f} {unit}, p later {p:.3f}" if unit != "s" else f"   {name}: {t.size()}; {real:+.0f} s, p later {p:.3f}")


for title, strata in (("test 1, same tag", (0,)), ("test 2, same tag and same calling of the wearer", (0, 3))):
    print(title)
    rows = m.dives(D)
    for wait in (90, 120):
        show(f"forecast at {wait} s", m.dives(D, wait), strata=strata)
    show("without depth", rows, strata=strata, adjust=False)
    show("log seconds", [(r[0], np.log(r[1]), *r[2:]) for r in rows], strata=strata, unit="log")
    for d in sorted({r[0][:-1] for r in rows}):
        show(f"without {d}", [r for r in rows if r[0][:-1] != d], strata=strata)
print("the wearer's own codas as the cue")
show("same tag", m.dives(D), cue=3)
show("same tag and same calling of others", m.dives(D), cue=3, strata=(0, 2))
print("median start after 10 m, by who called in the first 60 s")
for o, w, name in ((0, 0, "nobody listed"), (1, 0, "only another whale"), (0, 1, "only the wearer"), (1, 1, "both")):
    v = [r[1] for r in m.dives(D) if (r[2], r[3]) == (o, w)]
    print(f"   {name}: {len(v)} dives, {np.median(v):.0f} s ({np.percentile(v, 25):.0f} to {np.percentile(v, 75):.0f})")
