"""Compare the S24G workbook with the counts printed in Gero, Whitehead & Rendell (2016).

    python3 -I experiments/gero2016_paper_check.py DATA_DIR

Post hoc, written after the maintainer's review of #1950 (23 December 2026).
DATA_DIR holds S24G/gero2016_identity_cues_ici.xlsx (SHA-256 in inputs.sha256).

The paper counts below were typed in from the open-access article
(doi:10.1098/rsos.150372, PMC copy PMC4736920.1, 12 pages):
- Results, section 3, first paragraph (page 4);
- Figure 1 (page 5): typed codas per coda type and per unit, and recording
  days and years per unit;
- Figure 3 (page 8): typed codas per individual in unit F;
- electronic supplementary material, Figures S4 and S5: typed codas per
  individual in units J and U.

The workbook names units by number and whales by ID, not by letter or name.
Each workbook unit, and each WhaleID within its unit, is paired with the
paper column whose coda total it equals; the script stops if a pairing is
not one to one. The supplement gives three IDs directly (Fingers #5722,
Jocasta #5987, Pinchy #5560); they are printed as a check on the pairing.
"""
import datetime as dt
import hashlib
import os
import sys
from collections import Counter

import pandas as pd

WORKBOOK = "S24G/gero2016_identity_cues_ici.xlsx"
SHA = "832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc"

# Results, section 3 (page 4).
RESULTS = {"codas": 4116, "noise": 243, "typed": 3876, "types": 21, "years": 5,
           "1+1+3": 0.390, "5R1": 0.260, "both": 0.650,
           "individual codas": 1502, "individuals": 18}
# Figure 1: total typed codas by type.
FIG1_TYPES = {"3R": 17, "3D": 23, "4R1": 65, "4R2": 60, "1+31": 70, "1+32": 56, "4D": 217,
              "5R1": 1007, "5R2": 133, "5R3": 11, "1+1+3": 1512, "2+3": 49, "6I": 23,
              "6D": 76, "7I": 114, "7D": 152, "8I": 124, "8D": 30, "9I": 91, "9D": 13,
              "10I": 33}
# Figure 1: unit -> (typed codas, recording days, years). Overall: 78 calendar days, 87 unit days.
FIG1_UNITS = {"T": (380, 12, 2), "U": (265, 7, 3), "D": (310, 10, 3), "N": (293, 4, 2),
              "V": (501, 6, 1), "R": (286, 5, 1), "J": (490, 8, 4), "F": (1107, 27, 4),
              "A": (244, 8, 4)}
FIG1_DAYS = (78, 87)
# Figure 3 (F), Figures S4 (J) and S5 (U): column -> (age class, typed codas, whales in column).
# Section 3.2 says the codas of the two living calves in unit F were merged.
INDIVIDUALS = {
    "F": {"Puzzle": ("A", 28, 1), "Fingers": ("A", 281, 1), "Pinchy": ("A", 143, 1),
          "Quasi": ("A", 16, 1), "Mysterio": ("A", 131, 1), "Scar": ("JM", 197, 1),
          "calves merged": ("C", 142, 2), "Thumb": ("C", 50, 1)},
    "J": {"Oedipus": ("A", 132, 1), "Laius": ("A", 77, 1), "Sophocles": ("A", 95, 1),
          "Jocasta": ("A", 64, 1), "Antigone": ("C", 3, 1)},
    "U": {"Knife": ("A", 76, 1), "Canopener": ("A", 59, 1), "Spoon": ("C", 73, 1),
          "Fork": ("A", 35, 1)},
}
SUPPLEMENT_IDS = {"Fingers": "5722", "Jocasta": "5987", "Pinchy": "5560"}  # Tables S3-S5


def pair(observed, paper, what):
    """Pair keys of observed {key: count} with keys of paper {key: count} by equal count."""
    by_count = {}
    for k, v in paper.items():
        by_count.setdefault(v, []).append(k)
    out = {}
    for k, v in observed.items():
        hits = by_count.get(v, [])
        if len(hits) != 1:
            sys.exit(f"{what}: {k} with {v} codas matches {hits or 'no'} paper column")
        out[k] = hits[0]
    if sorted(out.values()) != sorted(paper):
        sys.exit(f"{what}: pairing is not one to one")
    return out


def main(root):
    h = hashlib.sha256(open(os.path.join(root, WORKBOOK), "rb").read()).hexdigest()
    print(f"{WORKBOOK}: {'OK' if h == SHA else 'MISMATCH ' + h}")
    if h != SHA:
        sys.exit(1)
    g = pd.read_excel(os.path.join(root, WORKBOOK))
    g["day"] = [dt.date(1899, 12, 30) + dt.timedelta(days=int(d)) for d in g["Date"]]
    g["year"] = [d.year for d in g["day"]]
    g["wid"] = g["WhaleID"].astype(str)
    noise = g["CodaName"].astype(str).str.upper() == "NOISE"
    t = g[~noise]

    print("\nResults, section 3 (page 4): paper / workbook")
    types = Counter(t["CodaName"])
    years = sorted(set(g["year"]))
    print(f"  codas attributed to units: {RESULTS['codas']} / {len(g)} rows")
    print(f"  excluded as noise: {RESULTS['noise']} / {int(noise.sum())} NOISE rows "
          f"({RESULTS['codas']} - {RESULTS['typed']} = {RESULTS['codas'] - RESULTS['typed']})")
    print(f"  typed codas: {RESULTS['typed']} / {len(t)}; types: {RESULTS['types']} / {len(types)}")
    for k in ("1+1+3", "5R1"):
        print(f"  {k}: {RESULTS[k]:.3f} / {types[k] / len(t):.3f} ({types[k]} of {len(t)})")
    both = types["1+1+3"] + types["5R1"]
    print(f"  1+1+3 and 5R1 together: {RESULTS['both']:.3f} / {both / len(t):.3f}")
    print(f"  years with recordings: {RESULTS['years']} / {len(years)} {years}")

    print("\nFigure 1 (page 5): paper / workbook")
    diff = {k: (v, types.get(k, 0)) for k, v in FIG1_TYPES.items() if types.get(k, 0) != v}
    extra = sorted(set(types) - set(FIG1_TYPES))
    print(f"  typed codas per type: {len(FIG1_TYPES) - len(diff)} of {len(FIG1_TYPES)} types equal"
          + (f"; differ: {diff}" if diff else "") + (f"; not in figure: {extra}" if extra else ""))
    units = pair(Counter(t["Unit"]), {k: v[0] for k, v in FIG1_UNITS.items()}, "units")
    same = 0
    for u, letter in sorted(units.items(), key=lambda x: x[1]):
        s = g[g["Unit"] == u]
        obs = (int((~noise[s.index]).sum()), s["day"].nunique(), s["year"].nunique())
        same += obs == FIG1_UNITS[letter]
        print(f"  unit {u} = {letter}: codas, days, years {FIG1_UNITS[letter]} / {obs}")
    print(f"  units equal on codas, days and years: {same} of {len(units)}")
    print(f"  days, calendar / summed over units: {FIG1_DAYS} / "
          f"({g['day'].nunique()}, {sum(g[g['Unit'] == u]['day'].nunique() for u in units)})")

    print("\nCaller labels: Figure 3 (F) and supplementary Figures S4 (J), S5 (U)")
    lab = g[g["wid"] != "0"]
    tl = t[t["wid"] != "0"]
    print(f"  rows with a WhaleID: {len(lab)} = {len(tl)} typed codas + {len(lab) - len(tl)} NOISE rows; "
          f"labels {lab['wid'].nunique()}")
    back = {v: k for k, v in units.items()}
    other = sorted(set(lab["Unit"]) - {back[x] for x in INDIVIDUALS})
    if other:
        sys.exit(f"labels outside F, J and U: units {other}")
    total_codas = total_whales = 0
    named = {}
    for letter, cols in INDIVIDUALS.items():
        s = tl[tl["Unit"] == back[letter]]
        ids = pair(Counter(s["wid"]), {k: v[1] for k, v in cols.items()}, f"unit {letter}")
        for w, col in sorted(ids.items(), key=lambda x: -cols[x[1]][1]):
            age, n, whales = cols[col]
            named[col] = w
            print(f"  {letter} {col} ({age}{', ' + str(whales) + ' whales' if whales > 1 else ''}): "
                  f"{n} / {int((s['wid'] == w).sum())} codas, WhaleID {w}")
        codas = sum(v[1] for v in cols.values())
        total_codas += codas
        total_whales += sum(v[2] for v in cols.values())
        print(f"  unit {letter}: {codas} codas in the figure / {len(s)} in the workbook")
    print("  supplement IDs (Tables S3-S5): "
          + ", ".join(f"{k} #{v} {'=' if named[k] == v else '!='} {named[k]}" for k, v in SUPPLEMENT_IDS.items()))
    print(f"  sum of the three figures: {total_codas} codas, {sum(len(c) for c in INDIVIDUALS.values())} "
          f"columns, {total_whales} whales (the merged column counted as two)")
    print(f"  Results text: {RESULTS['individual codas']} codas, {RESULTS['individuals']} individuals; "
          f"gap to the figures {total_codas - RESULTS['individual codas']} codas")

    gap_t = len(tl) - RESULTS["individual codas"]
    gap_all = len(lab) - RESULTS["individual codas"]
    groups = {"label": ["wid"], "year": ["year"], "unit-year": ["Unit", "year"],
              "label-year": ["wid", "year"], "coda type": ["CodaName"], "click count": ["nClicks"]}
    hits = []
    for name, cols in groups.items():
        for k, n in tl.groupby(cols).size().items():
            if n == gap_t:
                hits.append(f"typed {name} {k}")
        for k, n in lab.groupby(cols).size().items():
            if n == gap_all:
                hits.append(f"all labelled rows {name} {k}")
    print(f"  single groups (by {', '.join(groups)}) holding exactly {gap_t} typed labelled codas "
          f"or {gap_all} labelled rows: {', '.join(hits) if hits else 'none'}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
