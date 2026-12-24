"""Independent standardized Newton fit and by-date ledger, including training leverage."""
import collections
import csv
import hashlib
import math
import statistics
from pathlib import Path

import numpy as np


def fit(train, test, enhanced, decoy):
    fields = "m trend cv age since rate activity deep cue".split()
    columns = [[float(r[f]) for r in train] for f in fields]
    levels = [statistics.mean(c) for c in columns]
    scales = [statistics.pstdev(c) or 1 for c in columns]

    def vector(r, angle):
        a = [1.] + [(float(r[f])-m)/s for f, m, s in zip(fields, levels, scales)]
        return a + [math.cos(math.radians(float(angle)))] if enhanced else a

    X = np.array([vector(r, r["angle"]) for r in train])
    y = np.array([int(r["y"] == "?") for r in train])
    b = np.zeros(X.shape[1])
    penalty = np.eye(len(b))
    penalty[0, 0] = 0
    for step in range(50):
        p = 1/(1+np.exp(-X.dot(b)))
        g = X.T.dot(p-y)+penalty.dot(b)
        if np.max(abs(g)) < 1e-8:
            break
        h = X.T.dot((p*(1-p))[:, None]*X)+penalty
        b -= np.linalg.solve(h, g)
    else:
        raise ArithmeticError("No convergence")

    by_file = collections.defaultdict(list)
    for r in test:
        by_file[r["file"]].append(r)
    errors = collections.defaultdict(list)
    for cases in by_file.values():
        for j, r in enumerate(cases):
            angle = cases[(j+int(decoy)) % len(cases)]["angle"]
            value = sum(u*v for u, v in zip(vector(r, angle), b))
            errors[r["group"]].append((int(r["y"] == "?")-1/(1+math.exp(-value)))**2)
    return b[-1], statistics.mean(statistics.mean(v) for v in errors.values())


def main():
    loc = Path(__file__).resolve().parents[1] / "adeon-onsets/results/decisions.csv"
    assert hashlib.sha256(loc.read_bytes()).hexdigest() == "e3f9e9b61bc4aba29828d6342627af0c37b5afb09e7b914612a91304d1d29b70"
    cases = [r for r in csv.DictReader(loc.read_text().splitlines()) if int(r["calibrated"])]
    train = [r for r in cases if r["split"] == "train"]
    test = [r for r in cases if r["split"] == "test"]
    assert len(train) == 380 and len(test) == 64
    for removed in [None]+sorted({r["group"] for r in train}):
        rows = [r for r in train if r["group"] != removed]
        _, base = fit(rows, test, False, False)
        coef, loss = fit(rows, test, True, False)
        _, shifted = fit(rows, test, True, True)
        print("omit training", removed, "slope", coef, "losses", base, loss, shifted, "gain", base-loss)
        if removed is None:
            np.testing.assert_allclose([coef, base, loss, shifted], [-.14273082, .25153310, .25569065, .25509970], atol=1e-7)

    credit = collections.defaultdict(list)
    for a in test:
        for b in test:
            if a["y"] == "?" and b["y"] != "?" and (a["file"], a["B"]) == (b["file"], b["B"]):
                near, far = map(float, [a["angle"], b["angle"]])
                credit[a["group"]].append(int(near < far)+.5*int(near == far))
    print({k: (sum(v), len(v)) for k, v in credit.items()})
    assert sum(map(len, credit.values())) == 9


if __name__ == "__main__":
    main()
