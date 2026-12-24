"""C02: rebuild its data from the seed and re-test two data sets by full listing. usage: controls_c02.py OUTPUT_FOLDER"""
import os, sys, csv, json
H = os.path.join(sys.argv[1], "controls", "")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from controls_brute import Lister
n = np.array([14,6,6,3,3,3,2,2,1,1,1,3,3,1,1,1,2,2,2,2,2,3,1,2,1])
R = list(csv.DictReader(open(H + "C02.csv"))); J = json.load(open(H + "C02.json"))
p = np.array([float(r["p"]) for r in R]); D = np.array([float(r["D"]) for r in R]); K = np.array([r["k_east_then_west"].split() for r in R], int)
g = np.random.default_rng(np.random.SeedSequence([20261224, 302, 0])); q = np.array([.6] + [.077]*5 + [.5] + [.077]*18)
assert len(R) == 5000 and (K == g.binomial(n, q, size=(5000, 25))).all() and abs(((p <= .02) & (D > 0)).mean() - J["share"]["holds"]) < 1e-12
L = Lister(); lines = []
for i in (int(abs(p - .02).argmin()), int(abs(p - .10).argmin())):
    c, d = L.count(K[i] / n, range(11)); assert c == int(R[i]["count"]) and abs(d - D[i]) < 1e-12
    lines.append(f"data set {i}: p = {p[i]:.5f}, count {c}")
print("passed" if J["share"]["holds"] <= .10 else "FAILED", J, lines, "mean k/n:", (K / n).mean(0).round(3))
