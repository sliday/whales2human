"""How well is each mother known? Written after the review of T-2632, after the score. Same two files.

    python3 -I mothers.py PHOTOS.xlsx FAMILIES.xlsx

For each calf: the grown whales found most often in its clusters, and the grown whales that share a
number in the column "Suckling Link" with it. Then the main row with some births left out.
"""
import collections, importlib.util, pathlib, statistics as st, sys

spec = importlib.util.spec_from_file_location("company", pathlib.Path(__file__).with_name("company.py"))
co = importlib.util.module_from_spec(spec)
spec.loader.exec_module(co)

GENES = {"55861", "57232", "57123", "59791", "57332"}      # Table 1 of Konrad and colleagues 2019; 57123 fits two females
UNDER_A_YEAR = {"55861", "57123", "59791"}                 # called less than a year old in the same paper

rows, listed = co.load(sys.argv[1], sys.argv[2])
cl, _ = co.clusters(rows)
fam, ok = co.members(rows, listed, cl), co.grown(rows)
link = collections.defaultdict(set)
for r in rows:
    if r["link"] not in ("", "."):
        link[r["day"], r["cluster"], r["link"]].add((r["who"], r["year"]))
print("family, calf, mother of the plan | clusters shared with grown whales | suckling links shared with grown whales")
for f, v in {**co.EVENTS, **co.PUBLISHED}.items():
    for calf, m, y in v:
        near = collections.Counter(w for c in cl.values() if calf in c["who"] for w in c["who"] if w != calf and (w, c["year"]) in ok)
        milk = collections.Counter(w for g in link.values() if calf in {w for w, _ in g} for w, z in g if w != calf and (w, z) in ok)
        top = lambda c: ", ".join(f"{w} {n}" for w, n in sorted(c.items(), key=lambda e: (-e[1], e[0]))[:3])
        print(f"  {f} {calf} {m} {'genes' if calf in GENES else 'published' if f == 'F' else 'number only'} | {top(near)} | {top(milk)}")

D = co.Days(co.table(cl, fam, ok), fam)
print("the main row with some births left out")
for name, keep in (("mothers known by genes only", GENES), ("without 56981", {c for v in co.EVENTS.values() for c, _, _ in v} - {"56981"}),
                   ("calves called less than a year old only", UNDER_A_YEAR)):
    ev = {f: [e for e in v if e[0] in keep] for f, v in co.EVENTS.items()}
    res = co.run(D, ev)
    m, lo, hi, v = co.verdict(list(res.values()))
    print(f"  {name}: {m:+.3f} ({lo:+.3f} to {hi:+.3f}) {v}, {sum(map(len, ev.values()))} births, {len(res)} families")
