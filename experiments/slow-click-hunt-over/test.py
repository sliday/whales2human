"""Six males off Andenes, 2005 and 2010, scored once. Slow clicks from Figure V.2 of Oliveira's thesis, depths and buzzes from S148M.

python3 -I test.py HERE p106.svg Manuscript_mtab_etab.Rd"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
import thesis
from rule import expected, line, marked, moments, report, score, verdict
from tables import s148m

GAP = {"sw05_199c": (2 * 3600 + 46, 2 * 3600 + 29 * 60 + 36)}       # seconds after tagging without sound


def tables(svg, depths, fit=True, drawing=None):
    """Whale -> table with slow clicks, and what the reading can tell without them."""
    A, out, info = s148m(depths), {}, {}
    for w, o in (drawing or thesis.read(svg)).items():
        T = A[w]
        if w in GAP:
            T = dict(T, heard=T["heard"] & ~((T["t"] + 60 > GAP[w][0]) & (T["t"] < GAP[w][1])))
        out[w], info[w] = thesis.tag(o, T, fit)
    return out, info


if __name__ == "__main__":
    T, _ = tables(*sys.argv[2:4])
    main, down = report(T, {"2005": [w for w in T if w[2:4] == "05"], "2010": [w for w in T if w[2:4] == "10"], "without sw05_196a": [w for w in T if w != "sw05_196a"]})
    C, _ = tables(*sys.argv[2:4], fit=False)
    line("circles placed by the clock alone", score({w: (M, expected(M), marked(t, M)) for w, t in C.items() for M in [moments(t)]}))
    print("\n" + verdict(main, down))
