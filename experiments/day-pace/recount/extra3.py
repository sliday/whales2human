import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, recount as R
tags = R.used(); Z = np.load(R.P('minutes.npz')); M = {g: Z[g] for g in tags}
H, bc, _ = R.hunt_table(M, tags)
def res(h, cols):
    h = h.copy()
    if len(h) >= 2 + len(cols):
        X = np.c_[np.ones(len(h)), h[:, cols], ]; h[:, 2] -= X @ np.linalg.lstsq(X, h[:, 2], rcond=None)[0]
    return h
def order(h):
    h = h.copy(); h[:, 5] = np.arange(len(h)); return h
for nm, cols in (('hunt mean depth', [3]), ('hunt mean depth and hunt order', [3, 5])):
    # whales with too few hunts for the line are left out as strangers and as pairs alike (need 6)
    G = {g: (res(order(H[g]), cols) if len(H[g]) >= 6 else H[g][:0]) for g in tags}
    print('== pace after a line on', nm, 'in each whale (6+ hunts)')
    for s, S in (('A', R.SETA), ('B', R.SETB)): R.report(s, R.make_pairs(S, G, verbose=False), G, tags)
G = {g: (H[g] if len(H[g]) >= 6 else H[g][:0]) for g in tags}
print('== same whales, no line'); 
for s, S in (('A', R.SETA), ('B', R.SETB)): R.report(s, R.make_pairs(S, G, verbose=False), G, tags)
