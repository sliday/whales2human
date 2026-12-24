"""wide.py inside the Gulf of Maine: are whales of the same hours alike in click pace at two stations 85 km apart or more?

    python3 gulf_wide.py known.csv [known.csv ...]                      two stations known before, 2023 to 2024
    python3 gulf_wide.py known.csv [...] --new new.csv [new.csv ...]    only pairs with a whale of the new recorders

Inputs are tables of ../adeon/pace.py. Everything else as in wide.py: pairs of different recordings, 6 minutes to 12 hours apart, blocks of two days.

Corrected on 2026-12-24: the line "one recording, two whales for certain" is not that. It holds every two rows of one recording, and one whale that
pauses gives two. The program is left as frozen, certain.py has the right pairs."""
import csv
import sys

import numpy as np

import wide

wide.SITES = {"aeon1": (42.30367, -65.9881), "aeon2": (42.84087, -66.7313), "aeon3": (42.62137, -68.14347), "aeon4": (43.80627, -67.68012), "aeon5": (42.86636, -70.06359)}

if __name__ == "__main__":
    a = sys.argv[1:]
    cut = a.index("--new") if "--new" in a else len(a)
    site, unit, hour, y, new = [], [], [], [], []
    for n, path in enumerate(a[:cut] + a[cut + 1:]):
        for q in csv.DictReader(open(path)):
            s = q["station_day"][:5]
            if s in wide.SITES:
                site.append(s)
                unit.append(q["station_day"][:-8] + q["recording"].split(".")[0])
                hour.append(float(q["hour"]))
                y.append(np.log(float(q["pace"])))
                new.append(n >= cut)
    site, unit, hour, y, new = map(np.array, (site, unit, hour, y, new))
    for u in np.unique(unit):
        y[unit == u] = (y[unit == u] - y[unit == u].mean()) / y[unit == u].std()
    gap, one, total = abs(hour[:, None] - hour), site[:, None] == site, int(hour.max() // 48) + 1
    fresh = new[:, None] | new if new.any() else np.ones((len(y), len(y)), bool)
    count = {str(s): int(((site == s) & (new if new.any() else True)).sum()) for s in np.unique(site)}
    print("whales", count, "· stations", round(min(wide.km(p, q) for p in count for q in count if p < q)), "km apart or more")
    parts = [wide.blocks(hour, y, fresh & k, total) for k in (one & (gap < .02), one & (gap >= .1) & (gap < 12), ~one & (gap < 12))]
    for name, p in zip(("one recording, two whales for certain", "same station, 12 hours", "another station, 12 hours"), parts):
        print(f"  {name:40s}" + "%+.2f (%+.2f to %+.2f)" % wide.interval([p])[0], f" {p[2].sum()} pairs, {(p[2] > 0).sum()} blocks of two days")
    for name, p in (("one recording less another station", parts[0]), ("same station less another station", parts[1])):
        print(f"  {name:40s}" + "%+.2f (%+.2f to %+.2f)" % wide.interval([p, parts[2]])[2])
    twelve = (hour // 12).astype(int)
    for share in (.1, .2, .3):
        rng, x = np.random.default_rng(1), []
        for _ in range(40):
            v = rng.permutation(y)
            x.append(wide.interval([wide.blocks(hour, np.sqrt(1 - share) * v + np.sqrt(share) * rng.normal(size=twelve.max() + 1)[twelve], fresh & ~one & (gap < 12), total)], 2000)[0])
        print(f"  planted, a part of {share:.0%} common to all stations for 12 hours: another station {np.mean([v[0] for v in x]):+.2f}, interval above 0 in {np.mean([v[1] > 0 for v in x]):.0%}")
