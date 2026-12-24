"""Does the form of a day's codas tell what the group does that day, or the next?

day_talk.py CODAS.csv STATES.csv --plan   counts and power; sound and behaviour only paired at random
day_talk.py CODAS.csv STATES.csv          the planned score
Rules: plan.md. Inputs: S03 (codas), S1645E (behaviour).
"""
import csv
import hashlib
import sys
from datetime import date, timedelta

import numpy as np

SHA = {1: "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
       2: "1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18"}
# days with one group, as far as the drone table names groups; 5 and 13 April stand alone and drop out
BLOCKS = [["0215", "0216"], ["0217", "0220", "0221", "0222", "0223"], ["0322", "0323", "0324"],
          ["0408", "0409", "0410", "0411", "0412"], ["0429", "0430", "0501", "0502", "0503", "0504"]]
FORMS = "clicks in a coda (log)", "unevenness of its gaps", "share of i among a and i"
DRAWS = 9999


def table(i):
    raw = open(sys.argv[i], "rb").read()
    assert hashlib.sha256(raw).hexdigest() == SHA[i], f"another version of {sys.argv[i]}"
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def forms():
    """date -> the three day means"""
    day = {}
    for r in table(1):
        gaps = np.array([float(r[f"ICI{i}"]) for i in range(1, 26) if r[f"ICI{i}"]])
        v = {"a": 0.0, "i": 1.0}.get(r["autovbycoda"], np.nan)
        day.setdefault(r["date"][4:], []).append((np.log(len(gaps) + 1), gaps.std() / gaps.mean() if len(gaps) > 1 else np.nan, v))
    return {d: np.nanmean(np.array(v), 0) for d, v in day.items()}, {d: len(v) for d, v in day.items()}


def social(label):
    return "Soc" in label


def states(mark=social, weight=lambda r: 1.0):
    """date -> share of labelled five-minute rows with socialising"""
    day = {}
    for r in table(2):
        if r["Behaviour.state"] != "NA":
            day.setdefault(r["Date"][5:7] + r["Date"][8:], []).append((mark(r["Behaviour.state"]), weight(r)))
    return {d: np.average([a for a, _ in v], weights=[w for _, w in v]) for d, v in day.items()}, {d: len(v) for d, v in day.items()}


def nextday(d):
    return (date(2023, int(d[:2]), int(d[2:])) + timedelta(1)).strftime("%m%d")


def centre(v, b):
    v = np.array(v, float)
    for g in np.unique(b):
        v[b == g] -= v[b == g].mean(0)
    return v


def rows(F, S, ahead):
    """forms, behaviour, block; for the forecast the behaviour of the day itself is taken out of both"""
    X, y, now, b = [], [], [], []
    for i, block in enumerate(BLOCKS):
        for d in block:
            e = nextday(d) if ahead else d
            if d in F and d in S and e in S and (not ahead or e in block or e == "0218"):
                X.append(F[d]), y.append(S[e]), now.append(S[d]), b.append(i)
    b = np.array(b)
    keep = np.isin(b, [g for g in np.unique(b) if (b == g).sum() > 1])
    b = b[keep]
    X, y, now = (centre(np.array(v)[keep], b) for v in (X, y, now))
    if ahead:
        y = y - now * (now @ y) / (now @ now)
        X = X - np.outer(now, now @ X) / (now @ now)
    return X, y, b


def shuffled(b, rng, n):
    """day orders dealt out again inside each block"""
    out = np.tile(np.arange(len(b)), (n, 1))
    for g in np.unique(b):
        k = np.flatnonzero(b == g)
        out[:, k] = k[rng.permuted(np.tile(np.arange(len(k)), (n, 1)), axis=1)]
    return out


def corr(X, Y):
    """Y: draws x days -> draws x forms"""
    return Y @ X / np.sqrt((Y * Y).sum(-1)[..., None] * (X * X).sum(0))


def test(X, y, b, rng, n=DRAWS):
    r, R = corr(X, y), corr(X, y[shuffled(b, rng, n)])
    return r, (1 + (np.abs(R).max(1) >= np.abs(r).max() - 1e-12).sum()) / (n + 1), \
        (1 + (np.abs(R) >= np.abs(r) - 1e-12).sum(0)) / (n + 1)


def power(X, y, b, rng, target, worlds=1000):
    """one form follows the behaviour with this true correlation; its noise is the real day-to-day noise, dealt at random"""
    hit = 0
    for o, m in zip(shuffled(b, rng, worlds), shuffled(b, rng, worlds)):
        k, z, W = rng.integers(3), y[o], X[m]
        W[:, k] = target * z / z.std() + np.sqrt(1 - target ** 2) * W[:, k] / W[:, k].std() * rng.choice([-1, 1])
        hit += test(W, z, b, rng, 399)[1] <= .05
    return hit / worlds


def main():
    rng = np.random.default_rng(20261222)
    (F, nF), (S, nS) = forms(), states()
    if "--plan" in sys.argv:
        print("codas a day:", " ".join(f"{d}:{nF[d]}" for d in sorted(nF)))
        print("labelled rows a day:", " ".join(f"{d}:{nS[d]}" for d in sorted(nS)))
        for name, ahead in (("same day", 0), ("next day", 1)):
            X, y, b = rows(F, S, ahead)
            print(f"{name}: {len(y)} days in {len(np.unique(b))} blocks, spread of the social share inside blocks {y.std():.2f}")
            print("   true correlation -> found:", ", ".join(f"{t:.1f} {power(X, y, b, rng, t):.0%}" for t in (0, .4, .5, .6, .7, .8)))
        return
    for name, ahead in (("1. same day", 0), ("2. next day, beyond the day itself", 1)):
        X, y, b = rows(F, S, ahead)
        r, p, each = test(X, y, b, rng)
        slope = y @ X / (y @ y)
        print(f"{name}: {len(y)} days, p {p:.4f}")
        for k, f in enumerate(FORMS):
            print(f"   {f:26s} r {r[k]:+.2f}, alone p {each[k]:.3f}, all-social less no-social day {slope[k]:+.3f}")


if __name__ == "__main__":
    main()
