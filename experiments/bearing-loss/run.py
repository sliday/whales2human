"""Can crowding predict detector follow-up on a known decision set?"""
import csv
import hashlib
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

SOURCE = Path(__file__).resolve().parents[1] / "adeon-onsets/results/decisions.csv"
SHA = "e3f9e9b61bc4aba29828d6342627af0c37b5afb09e7b914612a91304d1d29b70"


def predict(x, loss, train):
    d = np.column_stack((np.ones(len(x)), x))
    fit, y = d[train], loss[train]

    def objective(b):
        z = fit @ b
        penalty = b.copy()
        penalty[0] = 0
        ll = np.logaddexp(0, z).sum() - y @ z + penalty @ penalty / 2
        return ll, fit.T @ (expit(z)-y) + penalty

    model = minimize(objective, np.zeros(d.shape[1]), jac=True, method="BFGS",
                     options={"gtol": 1e-8})
    if np.max(abs(model.jac)) > 1e-5:
        raise ArithmeticError(model.message)
    return expit(d @ model.x), model.x


def main():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SHA:
        raise ValueError("Decision table changed")
    data = [r for r in csv.DictReader(SOURCE.open()) if r["calibrated"] == "1"]
    train = np.array([r["split"] == "train" for r in data])
    loss = np.array([r["y"] == "?" for r in data]).astype(float)
    keys = "m trend cv age since rate activity deep cue".split()
    raw = np.array([[float(r[k]) for k in keys] for r in data])
    features = (raw-raw[train].mean(0))/(np.where(raw[train].std(0) > 0, raw[train].std(0), 1))
    angle = np.array([float(r["angle"]) for r in data])
    extra = np.cos(np.deg2rad(angle))
    base, _ = predict(features, loss, train)
    enhanced, weights = predict(np.column_stack((features, extra)), loss, train)
    decoy = extra.copy()
    for f in sorted({r["file"] for r in data if r["split"] == "test"}):
        ix = [i for i, r in enumerate(data) if r["file"] == f and not train[i]]
        decoy[ix] = np.roll(extra[ix], -1)
    shifted = expit(np.column_stack((np.ones(len(data)), features, decoy)) @ weights)
    errors = (np.column_stack((base, enhanced, shifted))-loss[:, None])**2
    print("cosine slope", weights[-1])
    groups, totals, concordance = [], [], []
    for day in sorted({r["group"] for r in data}):
        ix = [i for i, r in enumerate(data) if r["group"] == day]
        print(day, data[ix[0]]["split"], len(ix), "unknown", int(loss[ix].sum()),
              Counter(data[i]["reason"] for i in ix))
        if train[ix[0]]:
            continue
        score = errors[ix].mean(0)
        groups.append(day)
        totals.append(score)
        pairs = []
        for i, j in combinations(ix, 2):
            if loss[i] == loss[j] or any(data[i][k] != data[j][k] for k in ("B", "file")):
                continue
            pairs.append(.5-.5*np.sign((angle[i]-angle[j])*(loss[i]-loss[j])))
        if pairs:
            concordance.append(np.mean(pairs))
        print("losses", score, "closer unknown", sum(pairs), "of", len(pairs))
        for i in ix:
            print(data[i]["event"], int(loss[i]), angle[i], base[i], enhanced[i], shifted[i])
    print("equal-group losses", np.mean(totals, axis=0))
    print("within B", len(concordance), np.mean(concordance) if concordance else None)
    for i, g in enumerate(groups):
        b0, b1, _ = np.delete(totals, i, axis=0).mean(0)
        print("omit", g, "gain", b0-b1)


if __name__ == "__main__":
    main()
