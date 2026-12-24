"""Chosen after the score. The frozen rule counts code F only as the dive of an adult.
Here nine codes count. calf_guard.py itself is unchanged.
Corrected on 24 December 2026 after review, wording only: these are not all codes of a dive
(check.py, part 2c, adds the mixed ones), and the second row does not compare the same whales.

  python3 -I codes.py PHOTOS.xlsx GENETICS.xlsx [--simulate]
"""
import collections
import importlib.util
import pathlib
import sys

spec = importlib.util.spec_from_file_location("calf_guard", pathlib.Path(__file__).with_name("calf_guard.py"))
cg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cg)

ADULT = ("A", "AA")
DEEP = ("F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "NN1F", "NN2F", "FFF")
raw_rows = cg.rows


def load(photos, genetics, codes):
    """Rename the given adult codes, and the code of a diving calf, to F and use the frozen loader."""
    def renamed(path, sha):
        table = raw_rows(path, sha)
        head = next(table)
        yield head
        if "Part" not in head:
            yield from table
            return
        part, cls = head.index("Part"), head.index("Class")
        for r in table:
            r += [""] * (len(head) - len(r))
            kind = r[cls].upper()
            if kind in ADULT:
                r[part] = "F" if r[part].upper() in codes else "other"
            elif kind in ("C", "CC") and r[part].upper() in ("F", "FCF"):
                r[part] = "F"
            yield r
    cg.rows = renamed
    try:
        return cg.load(photos, genetics)[0]
    finally:
        cg.rows = raw_rows


def seen_again(photos):
    """After a deep dive a whale cannot be photographed again within 20 minutes."""
    table = raw_rows(photos, cg.SHA["photos"])
    head = next(table)
    col = {k: head.index(k) for k in ("DateTime", "Part", "Class", "IDN", "Cluster", "Year")}
    times, shots = collections.defaultdict(list), collections.defaultdict(dict)
    for r in table:
        r += [""] * (len(head) - len(r))
        who, t = cg.number(r[col["IDN"]]), round(float(r[col["DateTime"]]) * 86400)
        if not who or r[col["Year"]].startswith("2015"):      # two cameras, clocks apart
            continue
        times[t // 86400, who].append(t)
        if r[col["Class"]].upper() in ADULT:
            key = (t // 86400, who, cg.number(r[col["Cluster"]]))
            last = shots[r[col["Part"]].upper()]
            last[key] = max(t, last.get(key, t))
    print("same adult photographed again 2 to 20 min after this code (2015 left out)")
    for code in ("F", "NNF", "ESCF", "FF", "ESF", "SLOWF", "SF", "LD", "RD", "LOB"):
        n = len(shots[code])
        again = sum(any(120 <= y - t <= 1200 for y in times[k[:2]]) for k, t in shots[code].items())
        print("  %-6s %4d cases  %5.1f%%" % (code, n, 100 * again / n))


def main(photos, genetics):
    seen_again(photos)
    for name, codes in (("F only, the frozen rule", ("F",)), ("F, NNF, ESCF", DEEP[:3]), ("nine codes of a deep dive", DEEP),
                        ("the nine and SF (not a deep dive)", DEEP + ("SF",))):
        cases = load(photos, genetics, codes)
        small = cg.main_set(cases)
        print("\n" + name)
        for n in (2, 3):
            print("  %d adults:" % n, ", ".join("%s %d of %d = %.0f%%" % (
                label, sum(c["empty"] for c in g), len(g), 100 * sum(c["empty"] for c in g) / len(g))
                for label, g in (("calf", [c for c in small if c["n"] == n and c["calf"]]),
                                 ("no calf", [c for c in small if c["n"] == n and not c["calf"]]))))
        for test, r in cg.tests(cases).items():
            cg.line("  " + test.replace("same whale:", "not matched:"), r)
    cases = load(photos, genetics, DEEP)
    small = cg.main_set(cases)
    print("\nnine codes of a deep dive, main row, cut in other ways")
    checks = [("two adults only", lambda c: c["n"] == 2), ("three adults only", lambda c: c["n"] == 3),
              ("the calf did not dive too", lambda c: not c["calf_dived"]),
              ("without 2015", lambda c: c["year"] != 2015), ("2005 to 2011", lambda c: c["year"] < 2012),
              ("2012 to 2016", lambda c: c["year"] > 2011)]
    checks += [("without family " + f, lambda c, f=f: c["family"] != f)
               for f in sorted({c["family"] for c in small if c["calf"]})]
    for name, keep in checks:
        cg.line("  " + name, cg.compare([c for c in small if keep(c)], "calf", "empty"))
    lone = [c for c in cases if c["n"] == 1 and c["calf"]]
    print("\nlone adult beside a calf dives: %d times on %d days, the calf photographed diving too in %d" % (
        len(lone), len({c["day"] for c in lone}), sum(c["calf_dived"] for c in lone)))
    if "--simulate" in sys.argv:
        print("\nmade-up dives on these clusters")
        cg.simulate(cases, 500)


main(sys.argv[1], sys.argv[2])
