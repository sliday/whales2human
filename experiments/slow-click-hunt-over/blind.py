"""What was read of the test whales before the plan: axes, clocks, counts. Outcomes are wiped before anything is counted.

python3 -I blind.py HERE p106.svg Manuscript_mtab_etab.Rd"""
import sys

sys.path.insert(0, sys.argv[1])
import numpy as np
from rule import count, dives, expected, marked, moments
from test import tables

if __name__ == "__main__":
    print(f"{'whale':<11}{'circles':>8}{'placed':>7}{'s/column':>9}{'m/row':>6}{'clock, s':>9}{'differ, m':>10}{'minutes':>8}{'no sound':>9}{'dives':>6}{'moments':>8}{'cases':>6}")
    T, info = tables(*sys.argv[2:4])
    for w, i in info.items():
        t = T[w]
        M = moments(t)
        M[:, 4] = 0
        n = count(M, expected(M), marked(t, M))[0]
        print(f"{w:<11}{i['circles']:>8}{i['used']:>7}{i['column']:>9.1f}{i['row']:>6.1f}{i['shift']:>9.0f}{i['difference']:>10.1f}{len(t['t']):>8}{(~t['heard']).sum():>9}{len(dives(t['t'], t['z'])):>6}{len(M):>8}{n:>6}")
