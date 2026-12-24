"""Re-reads the saved CSVs: recomputes shares from p, and re-tests saved data sets nearest p=.02 and p=.10 by full listing.
Also gives the primary test on the same first 2000 data sets as the extra table. usage: controls_recheck.py OUTPUT_FOLDER"""
import os, sys, csv, json
H = os.path.join(sys.argv[1], "controls")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from controls_brute import Lister
n = np.array([14,6,6,3,3,3,2,2,1,1,1,3,3,1,1,1,2,2,2,2,2,3,1,2,1])
L = Lister(); bad = tested = 0; out = {}
for w in [f"A{i:02d}" for i in range(1, 12)] + [f"B{i:02d}" for i in range(1, 7)] + ["C01"]:
    R = list(csv.DictReader(open(f"{H}/{w}.csv"))); p = np.array([float(r["p"]) for r in R]); D = np.array([float(r["D"]) for r in R])
    J = json.load(open(f"{H}/{w}.json"))["share"]
    assert len(R) == 5000 and abs(((p <= .02) & (D > 0)).mean() - J["holds"]) < 1e-12 and abs(((p <= .02) & (D < 0)).mean() - J["reversed"]) < 1e-12 and abs((p < .1).mean() - J["p<.10"]) < 1e-12
    for i in {int(abs(p - .02).argmin()), int(abs(p - .10).argmin())}:
        c, d = L.count(np.array(R[i]["k_east_then_west"].split(), int) / n, range(11)); tested += 1
        bad += c != int(R[i]["count"]) or abs(d - D[i]) > 1e-12
    out[w] = dict(holds=float(((p[:2000] <= .02) & (D[:2000] > 0)).mean()), p02=float((p[:2000] <= .02).mean()), p10=float((p[:2000] < .1).mean()))
json.dump(dict(tested=tested, mismatches=bad, first2000=out), open(H + "/recheck.json", "w"), indent=1, default=lambda o: o.item())
print(tested, bad); [print(k, v) for k, v in out.items()]
