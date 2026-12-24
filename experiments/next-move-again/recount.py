"""A second count that shares no code with again.py: no model, only rests and codas. recount.py S06 retag.csv

How long before leaving the surface was the last coda listed on the whale's own tag? Chance: the rest's codas turn round inside the rest.
"""
import csv, glob, random, sys
from scipy.io import loadmat

TAGS = "sw14_106a sw14_106b sw14_114b sw15_085a sw15_097a sw15_100a sw15_100b sw16_103a sw16_115b sw16_134a".split()
codas = {t: [] for t in TAGS}
for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
    for t in TAGS:
        if r["Tag"] == "sw" + t[5:]: codas[t].append(float(r["TsTo"]))
rests = []
for t in TAGS:
    m = loadmat(glob.glob(f"{sys.argv[1]}/{t}prh*.mat")[0], variable_names=["p", "fs"])
    fs, p = float(m["fs"].ravel()[0]), m["p"].ravel()
    z = [float(p[round(i * fs)]) for i in range(int((len(p) - 1) / fs))]
    dives, a = [], None
    for i, d in enumerate(z):
        if d >= 10 and a is None: a = i
        if d < 10 and a is not None:
            if a > 60 and max(z[a:i]) >= 200: dives.append((a, i))
            a = None
    rests += [(e, s, [c for c in codas[t] if e <= c < s]) for (_, e), (s, _) in zip(dives, dives[1:]) if s - e > 60]
print(f"{len(rests)} rests, {sum(bool(c) for *_, c in rests)} with a listed coda, {sum(len(c) for *_, c in rests)} codas in them")
random.seed(3)
for w in (60, 120):
    use = [(a, b, c) for a, b, c in rests if c and b - a > w + 60]
    seen = sum(any(x >= b - w for x in c) for a, b, c in use)
    draws = []
    for _ in range(4999):
        k = 0
        for a, b, c in use:
            u = random.uniform(0, b - a)
            k += any((x - a + u) % (b - a) >= b - a - w for x in c)
        draws.append(k)
    print(f"a coda in the last {w} s before leaving: {seen} of {len(use)} rests with codas, by chance {sum(draws) / 4999:.1f}, p {(1 + sum(k <= seen for k in draws)) / 5000:.4f}")
