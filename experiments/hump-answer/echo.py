"""After the vote: is the other lag, after a jump within a run, a lesser peak of the same call? Usage: python3 -I echo.py LAGS/A_B.csv      (NumPy, pandas)

Calls less than 4 s apart whose lags differ by 3 to 25 ms. Control: a lag as far away on the other side.
"""
import sys

import numpy as np
import pandas as pd

d = pd.read_csv(sys.argv[1]).sort_values("t_a")
d = d[~d.t_a.duplicated() & (d.h2 < .85)]
w = lambda v: (v + 50) % 100 - 50
L, t = d[["lag1", "lag2", "lag3", "lag4"]].to_numpy(), d.t_a.to_numpy()
near = lambda row, v: np.abs(w(row[1:] - v)).min() < .7
n = same = control = 0
for i in range(len(t) - 1):
    j = w(L[i + 1, 0] - L[i, 0])
    if t[i + 1] - t[i] <= 4 and 3 <= abs(j) < 25:
        n += 1
        same += near(L[i + 1], L[i, 0]) or near(L[i], L[i + 1, 0])
        control += near(L[i + 1], L[i + 1, 0] + j) or near(L[i], L[i, 0] - j)
print(f"{n} jumps: the other lag is a lesser peak of the same call in {same}, the control in {control}")
