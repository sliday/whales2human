"""Can "listed codas come just after leaving the surface" be tested on new dates, and would the test mean what it says?

supply.py count S06 retag.csv ENCOUNTERS.csv   dives per tag; coda times are used only for the first and last coda of a tag
supply.py plant                                planted worlds; reads no recording. Also runs without arguments

Counts only. No coda is compared with a dive. Result and reading: theories/failed/calls-after-leaving.md
"""
import csv
import hashlib
import re
import sys
from math import comb
from pathlib import Path

import numpy as np

RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WET, DEEP, LONG, EDGE, SPAN = 5.0, 200.0, 600.0, 600.0, 120.0     # as in T-1502
SCORED = {"T-1405": "061 078 090 091 119", "T-1442": "085 100 103 106 114", "T-1452": "133", "T-1502": "061 078 090 091 133"}
# Dives with a listed coda in the first two minutes under water, by date (T-1502, output.txt): 061, 078, 090, 091, 133
AFTER = [(6, 6), (0, 5), (6, 11), (3, 8), (0, 8)]
# Codas of the second tag that the first lists too, first tag at 2 to 5, 5 to 50 and 50 to 200 m (T-1502, output.txt)
EAR = [(54, 74), (381, 426), (371, 385)]
TRIALS, T95 = ((8, 4), (13, 4), (19, 4), (30, 1), (30, 4)), {8: 2.365, 13: 2.179, 19: 2.101, 30: 2.045}
WORLDS, FLIPS = 4000, 2000


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def dives(p, fs):
    """Whole dives of ten minutes or more below DEEP: seconds of leaving and of coming up."""
    down = np.r_[False, p >= WET, False]
    a, b = np.flatnonzero(down[1:] & ~down[:-1]), np.flatnonzero(~down[1:] & down[:-1])
    return [(i / fs, j / fs) for i, j in zip(a, b) if i > 0 and j < len(p) and j - i >= LONG * fs and p[i:j].max() >= DEEP]


def count(folder, table, register):
    from scipy.io import loadmat
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "listing-share"))
    from listing import worn
    assert digest(table) == RETAG, "a different coda table"
    span = {}
    with open(table, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            span.setdefault(r["Tag"], []).append(float(r["TsTo"]))
    state = {}
    with open(register, newline="") as f:
        for r in csv.DictReader(f):
            for view in r["views"].split():
                state[view.split(":")[1]] = r["date"], r["state"]
    print("tag   date        register     codas  dives  leaving  whole dive in coda hours  date scored in")
    total = {}
    for f in sorted(Path(folder).glob("sw*prh*.mat")):
        tag = re.match(r"sw\d\d_(\d+[a-z])prh", f.name)[1]
        m = loadmat(f, variable_names=["p", "fs"])
        p, fs = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
        first = worn(p, fs)[0]                                   # before the first dive below 20 m the tag may not be on a whale (T-1487)
        c, d = span.get("sw" + tag, []), dives(p, fs)
        use = [a for a, b in d if c and a >= min(c) - EDGE and b <= max(c) + EDGE]
        loose = sum(bool(c) and min(c) - EDGE <= a <= max(c) + EDGE for a, b in d)
        early = sum(a - SPAN < first for a in use)
        old = [k for k, v in SCORED.items() if tag[:3] in v.split()]
        date, s = state.get(tag, ("-", "no codas"))
        print(f"{tag}  {date:10}  {s:11}  {len(c):5}  {len(d):5}  {loose:7}  {len(use):5}"
              + (f" ({early} with the surface part before the first 20 m)" if early else "") + "  " + (" ".join(old) or "-"))
        if c:
            k = s, bool(old)
            total[k] = np.add(total.get(k, (0, 0)), (len(use), loose))
    for (s, old), n in sorted(total.items()):
        print(f"  {s}, {'date already scored' if old else 'date not yet scored'} for this question: {n[0]} whole dives, {n[1]} by the moment of leaving alone")


def sign(k, n):
    """One-sided sign test: k or more of n."""
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n


def world(rng, dates, each, before, hear_before, hear_after, same=False):
    """Dives with a coda only after, less only before, per date; and their totals per world.
    A date's share of dives with calls is drawn from the five dates of T-1502. `before` scales it for the window before leaving."""
    k = np.array(AFTER)
    pick = k[rng.integers(len(k), size=(WORLDS, dates))]
    share = np.full((WORLDS, dates), k[:, 0].sum() / k[:, 1].sum()) if same else rng.beta(pick[..., 0] + .5, pick[..., 1] - pick[..., 0] + .5)
    a = rng.random((WORLDS, dates, each)) < (share * hear_after)[..., None]
    b = rng.random((WORLDS, dates, each)) < (share * before * hear_before)[..., None]
    return (a & ~b).sum(2), (b & ~a).sum(2)


def passes(rng, a, b):
    """Share of worlds with p <= .05: dives as units (sign test), dates as units (signs of whole dates flipped)."""
    n = (a + b).sum(1)
    table = {(k, m): sign(k, m) for m in range(n.max() + 1) for k in range(m + 1)}
    by_dive = np.mean([m > 0 and table[k, m] <= .05 for k, m in zip(a.sum(1).tolist(), n.tolist())])
    d = (a - b).astype(np.int64)
    flips = rng.choice([-1, 1], size=(d.shape[1], FLIPS))
    p = (1 + (d @ flips >= d.sum(1)[:, None]).sum(1)) / (FLIPS + 1)
    return by_dive, np.mean(p <= .05)


def plant():
    rng = np.random.default_rng(20261222)
    print("1. The test as asked: one tag, two minutes before leaving against two minutes after. Share of worlds that pass.")
    print("   hears = chance that a calling whale's window at the surface has any listed coda; under water .97")
    print("   dives (dates)   truth                       hears   dives as units   dates as units")
    for dates, each in ((5, 4), (8, 4), (13, 4)):
        for truth, before in (("calls as often before", 1), ("half as often before", .5), ("never calls before", 0)):
            for hear in ((.97, .5, .25, .1) if before else (.25,)):
                x, y = passes(rng, *world(rng, dates, each, before, hear, .97))
                print(f"   {dates * each:3} ({dates:2})        {truth:24}   {hear:4.2f}     {x:4.0%}             {y:4.0%}")
    print("2. An ideal test: a second tag, under water in both windows, is the ear and lists equally much (.97 in both). Dates needed for 80%, dates as units.")
    for each in (1, 2, 4):
        for truth, before in (("never before", 0), ("a quarter as often", .25), ("half as often", .5)):
            need = None
            for dates in list(range(5, 41)) + [50, 60, 80, 100, 120]:
                if passes(rng, *world(rng, dates, each, before, .97, .97))[1] >= .8:
                    need = dates
                    break
            print(f"   {each} dive(s) a date, {truth:18}: " + (f"{need} dates, {need * each} dives" if need else "more than 120 dates"))
    for dates, each in ((13, 4), (30, 1)):
        x, y = passes(rng, *world(rng, dates, each, 1, .97, .97))
        print(f"   false alarms, equal calling, {dates} dates of {each}: dives as units {x:.1%}, dates as units {y:.1%}")
    unequal_ear(rng)


def limits(k, n, z=1.96):
    """Wilson 95% limits of a share."""
    mid, half = k + z * z / 2, z * (k * (n - k) / n + z * z / 4) ** .5
    return (mid - half) / (n + z * z), (mid + half) / (n + z * z)


def unequal_ear(rng):
    """Added in review: a second tag also lists fewer codas near the surface. One coda a window, the worst case."""
    print("3. The ear itself is shallow before leaving and deep after. Equal calling: share of worlds that pass, dates as units.")
    print("   dates of dives                        " + "  ".join(f"{d:3} of {e}" for d, e in TRIALS))
    for name, (b, m), (a, n) in (("2 to 5 m, then 50 to 200 m", EAR[0], EAR[2]), ("5 to 50 m, then 50 to 200 m", EAR[1], EAR[2])):
        got = [passes(rng, *world(rng, d, e, 1, b / m, a / n))[1] for d, e in TRIALS]
        print(f"   {name:28} ({b / m:.2f}, {a / n:.2f})" + "  ".join(f"{g:8.1%}" for g in got))
    low, high = limits(*EAR[1])[0], limits(*EAR[2])[1]
    keep = low / high
    print(f"4. The rule: ear at 5 to 200 m, each coda listed with the ear deeper than 50 m kept with chance {low:.3f} / {high:.3f} = {keep:.3f}")
    for name, b, a in (("rates as counted", EAR[1][0] / EAR[1][1], EAR[2][0] / EAR[2][1]), ("rates at their worst limits", low, high)):
        got = [passes(rng, *world(rng, d, e, 1, b, a * keep))[1] for d, e in TRIALS]
        print(f"   equal calling, {name:28}" + "  ".join(f"{g:8.1%}" for g in got))
    hear = EAR[1][0] / EAR[1][1], EAR[2][0] / EAR[2][1] * keep
    for each in (1, 2, 4):
        for truth, before in (("never before", 0), ("a quarter as often", .25), ("half as often", .5)):
            need = next((d for d in [*range(5, 41), 50, 60, 80, 100, 120] if passes(rng, *world(rng, d, each, before, *hear))[1] >= .8), None)
            print(f"   {each} dive(s) a date, {truth:18}: " + (f"{need} dates" if need else "more than 120 dates"))
    for d, e in TRIALS:
        a, b = world(rng, d, e, 1, *hear)
        x = (a - b) / e
        print(f"   equal calling, {d} dates of {e}: the upper 95% limit of the difference is below 10% of dives in {np.mean(x.mean(1) + T95[d] * x.std(1, ddof=1) / d ** .5 < .1):.0%}")
    print("   for comparison, an ear that lists 97% in both windows " + "  ".join(f"{passes(rng, *world(rng, d, e, 1, .97, .97))[1]:.1%}" for d, e in TRIALS))


if __name__ == "__main__":
    count(*sys.argv[2:]) if sys.argv[1:2] == ["count"] else plant()
