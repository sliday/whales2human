"""Second implementation: lists every assignment, floats, the plan's own formula with 1e-9. Shares no code with controls_core."""
import itertools
import numpy as np

class Lister:
    def __init__(self, C=25, m=11):
        self.C, self.m = C, m
        self.idx = np.fromiter(itertools.chain.from_iterable(itertools.combinations(range(C), m)),
                               dtype=np.uint8).reshape(-1, m)
    def count(self, shares, east_idx):
        s = np.asarray(shares, float); tot = s.sum(); C, m = self.C, self.m
        def diff(e): return e / m - (tot - e) / (C - m)
        D = diff(s[list(east_idx)].sum()); n = 0
        for a in range(0, len(self.idx), 500000):
            n += int((np.abs(diff(s[self.idx[a:a + 500000]].sum(1))) >= abs(D) - 1e-9).sum())
        return n, D
