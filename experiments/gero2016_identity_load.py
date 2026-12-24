"""Load the Gero, Whitehead & Rendell identity-cue workbook (S24G) and check it.

    python3 -I experiments/gero2016_identity_load.py DATA_DIR

DATA_DIR holds S24G/gero2016_identity_cues_ici.xlsx (Zenodo 4963528, same MD5
as Dryad doi:10.5061/dryad.ck4h0) and S01/DominicaCodas.csv.

1. Verifies SHA-256 of both inputs.
2. Compares with the Results of Gero et al. (2016), section 3, page 4: 4,116
   codas attributed to nine units in five different years; noise codas
   excluded and the remaining 3,876 typed into 21 types; '1+1+3' and '5R1'
   65.0% of the typed codas (1,512 and 1,007 in Figure 1). The paper's six
   years are the 2005-2010 study span, with recordings in five of them.
   Replaced (23 December 2026, after the maintainer's review): this item
   compared with the abstract only and said that 4,116 is not a published
   figure, that excluding NOISE for the 65% was a choice made after seeing
   0.612 over all rows, and that the years disagree. The Results give all
   three. gero2016_paper_check.py compares the paper's figures in detail.
3. Matches each workbook row to S01 DominicaCodas on date, click count,
   duration and ICIs, then compares WhaleID with S01 IDN. This tells whether
   the caller labels are new or already in S01.

Changed post hoc after the second independent review (23 December 2026):
the first version rounded the match keys to 3 decimals. Both files carry 4
decimals in 2005-2010, and the workbook's Length has float noise
(0.15849999999999997 for 0.1585), so 3-decimal rounding split 60 true pairs.
Keys are now rounded to 4 decimals, the script checks that S01 has no more
than 4 decimals in the workbook's years, and it prints the largest difference
between matched rows. It also lists WhaleID labels that are not one
four-digit ID, and compares row counts per year. The first version's output
stays on the report page, marked as replaced.
"""
import csv
import datetime as dt
import hashlib
import os
import sys
from collections import Counter

import pandas as pd

SHA = {
    "S24G/gero2016_identity_cues_ici.xlsx": "832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc",
    "S01/DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
}
FIELDS_S01 = ["Duration"] + [f"ICI{i}" for i in range(1, 10)]
FIELDS_WB = ["Length"] + [f"ICI{i}" for i in range(1, 10)]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def key(day, n, values):
    # 4 decimals: the precision both files carry in 2005-2010 (checked below).
    return (day, int(n)) + tuple(round(float(v), 4) for v in values)


def main(root):
    for rel, want in SHA.items():
        got = sha256(os.path.join(root, rel))
        print(f"{rel}: {'OK' if got == want else 'MISMATCH ' + got}")
        if got != want:
            sys.exit(1)

    g = pd.read_excel(os.path.join(root, "S24G/gero2016_identity_cues_ici.xlsx"))
    g["day"] = [dt.date(1899, 12, 30) + dt.timedelta(days=int(d)) for d in g["Date"]]
    n = len(g)
    types = Counter(g["CodaName"])
    real = {k: v for k, v in types.items() if str(k).upper() != "NOISE"}
    share = (types.get("1+1+3", 0) + types.get("5R1", 0)) / n
    share_real = (types.get("1+1+3", 0) + types.get("5R1", 0)) / sum(real.values())
    print(f"\nrows {n}; coda names {len(types)}; excluding NOISE {len(real)} types, "
          f"{sum(real.values())} codas")
    print(f"1+1+3 {types.get('1+1+3', 0)}, 5R1 {types.get('5R1', 0)}: "
          f"{share:.3f} of all rows, {share_real:.3f} of typed codas")
    assigned = g[g["WhaleID"].astype(str) != "0"]
    years = sorted({d.year for d in g["day"]})
    labels = Counter(assigned["WhaleID"].astype(str))
    print(f"assigned (WhaleID != 0): {len(assigned)} codas, {len(labels)} labels; "
          f"units {g['Unit'].nunique()}; dates {g['day'].nunique()}; years {years}")
    odd = {k: v for k, v in labels.items() if not (k.isdigit() and len(k) == 4)}
    print(f"  four-digit IDs {len(labels) - len(odd)}; other labels: "
          + ", ".join(f"{k} ({v} codas)" for k, v in sorted(odd.items())))

    # Match to S01 on date + nClicks + duration + ICIs, keys at 4 decimals.
    s01, s01_year, decimals = {}, Counter(), 0
    with open(os.path.join(root, "S01/DominicaCodas.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            d = dt.datetime.strptime(r["Date"].replace("-", "/"), "%d/%m/%Y").date()
            if d.year in years:
                s01_year[d.year] += 1
                for k in FIELDS_S01:
                    if "." in r[k]:
                        decimals = max(decimals, len(r[k].split(".")[1]))
            s01.setdefault(key(d, r["nClicks"], [r[k] for k in FIELDS_S01]), []).append(r)
    print(f"\nS01 rows in the workbook's years: most decimals in duration and ICIs {decimals}")
    hit = amb = 0
    worst = 0.0
    agree = Counter({"same ID": 0, "different ID": 0})
    only_wb = Counter()
    wb_keys = Counter()
    for _, r in g.iterrows():
        k = key(r["day"], r["nClicks"], [r[f] for f in FIELDS_WB])
        wb_keys[k] += 1
        m = s01.get(k, [])
        if not m:
            continue
        hit += 1
        if len(m) > 1:
            amb += 1
        worst = max(worst, min(max(abs(float(r[a]) - float(x[b])) for a, b in zip(FIELDS_WB, FIELDS_S01))
                               for x in m))
        idn = {x["IDN"] for x in m}
        w = str(r["WhaleID"])
        if w == "0":
            agree["workbook unassigned; S01 IDN " + ("0" if idn == {"0"} else "set")] += 1
        elif w in idn:
            agree["same ID"] += 1
        elif idn == {"0"}:
            agree["workbook assigned; S01 IDN 0"] += 1
            only_wb[w] += 1
        else:
            agree["different ID"] += 1
    print(f"matched to S01: {hit}/{n} rows ({amb} with >1 S01 candidate); "
          f"largest difference in a matched row {worst:.1e} s; S01 dates {len({k[0] for k in s01})}")
    for k, v in sorted(agree.items()):
        print(f"  {k}: {v}")
    nb = agree["workbook assigned; S01 IDN 0"]
    print(f"workbook labels not in S01: {nb} of {len(assigned)} ({nb / len(assigned):.1%}); by label: "
          + ", ".join(f"{k} {v}" for k, v in sorted(only_wb.items())))
    s01_count = Counter({k: len(v) for k, v in s01.items()})
    contained = all(v <= s01_count[k] for k, v in wb_keys.items())
    wb_year = Counter(d.year for d in g["day"])
    print("rows per year, workbook / S01: "
          + ", ".join(f"{y} {wb_year[y]}/{s01_year[y]}" for y in years))
    print(f"every workbook row has its own S01 row (multiset containment): {'yes' if contained else 'no'}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
