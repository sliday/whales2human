"""T-1804 social-brake interaction on LC-02's unchanged opportunities.

python3 -I experiments/social_brake.py clall.txt --gate
python3 -I experiments/social_brake.py clall.txt

The vendored social_brake_lc02.py is LC-02 at abarsegov/1bf35fc, unchanged.
"""
import runpy
import sys
from pathlib import Path

import numpy as np

LC = runpy.run_path(str(Path(__file__).with_name("social_brake_lc02.py")))
Y = 14
ELL = 8
ABRUPT = "abrupt"
ANNOUNCED = "announced"


def mask(rows, state):
    if state == ABRUPT:
        return (rows[:, ELL] >= np.log(.98) - 1e-12) & (rows[:, ELL] <= np.log(1.02) + 1e-12)
    return (rows[:, ELL] >= np.log(1.05) - 1e-12) & (rows[:, ELL] <= np.log(1.4) + 1e-12)


def state_data(data, state):
    return {d: rows[mask(rows, state)] for d, rows in data.items() if mask(rows, state).any()}


def coverage(data, state):
    part = state_data(data, state)
    counts = {d: int(rows[:, Y].sum()) for d, rows in part.items()}
    total = sum(counts.values())
    enough = sum(n >= 5 for n in counts.values())
    return part, counts, total, len(part) >= 6 and total >= 50 and enough >= 6


def fit_two(rows):
    return [LC["fit"](rows[:, :k], rows[:, Y]) for k in (13, 14)]


def score(data, state):
    part, counts, total, cov = coverage(data, state)
    keys = sorted(part)
    gains, slopes, losses = {}, {}, {}
    for d in keys:
        train = np.concatenate([part[k] for k in keys if k != d])
        models = fit_two(train)
        test = part[d]
        z = np.stack([test[:, :len(w)] @ w for w in models], axis=1)
        y = test[:, Y:Y+1]
        ll = np.logaddexp(0, z * (1 - 2 * y)).mean(axis=0)
        gains[d] = (ll[0] - ll[1]) * 1000
        slopes[d] = models[1][-1]
        losses[d] = ll
    return dict(part=part, counts=counts, total=total, coverage=cov, gains=gains,
                slopes=slopes, losses=losses, keys=keys)


def mean(v):
    return sum(v.values()) / len(v)


def omissions(v):
    if len(v) < 2:
        return []
    return [(sum(v.values()) - x) / (len(v) - 1) for x in v.values()]


def report(name, result):
    print(f"\n{name}: groups {len(result['keys'])}, pauses {result['total']}, "
          f"coverage {result['coverage']}")
    print("group opportunities pauses gain/1000 current-A-slope S-loss N-loss")
    for d in result["keys"]:
        print(f"  {d} {len(result['part'][d])} {result['counts'][d]} "
              f"{result['gains'][d]:+.6f} {result['slopes'][d]:+.6f} "
              f"{result['losses'][d][0]:.9f} {result['losses'][d][1]:.9f}")
    if result["keys"]:
        print(f"  mean gain {mean(result['gains']):+.6f}; positive slopes "
              f"{sum(x > 0 for x in result['slopes'].values())}/{len(result['keys'])}; "
              f"gain omissions {min(omissions(result['gains'])):+.6f} to "
              f"{max(omissions(result['gains'])):+.6f}")


def contrast(a, n, omit=None):
    av = {d: v for d, v in a["gains"].items() if d != omit}
    nv = {d: v for d, v in n["gains"].items() if d != omit}
    return mean(av) - mean(nv) if av and nv else float("nan")


def evaluate(data, label, shifts=None):
    a, n = score(data, ABRUPT), score(data, ANNOUNCED)
    report(label + " / abrupt", a)
    report(label + " / announced", n)
    if not a["keys"] or not n["keys"]:
        return a, n, None
    diff = contrast(a, n)
    groups = sorted(set(a["keys"]) | set(n["keys"]))
    od = [contrast(a, n, d) for d in groups]
    print(f"  abrupt-minus-announced {diff:+.6f}; omission range {min(od):+.6f} to {max(od):+.6f}")
    return a, n, diff


def main(path, gate=False):
    tags = LC["read"](path)
    settings = [("primary", 10, 3), ("long", 21, 3), ("unbuffered", 10, 0), ("older", 10, 15)]
    data = LC["assemble"](tags, LC["NEAR"], settings)
    if gate:
        for state in (ABRUPT, ANNOUNCED):
            part, counts, total, cov = coverage(data["primary"], state)
            print(f"{state}: groups {len(part)}, opportunities {sum(map(len, part.values()))}, "
                  f"pauses {total}, groups>=5pauses {sum(x >= 5 for x in counts.values())}, "
                  f"coverage {cov}")
            print("  " + ", ".join(f"{d} {counts[d]}" for d in sorted(counts)))
        return
    a, n, diff = evaluate(data["primary"], "PRIMARY")
    qa = math_ceil_three_quarters(len(a["keys"]))
    g1 = (a["coverage"] and mean(a["gains"]) >= 1 and
          sum(x > 0 for x in a["gains"].values()) >= qa and min(omissions(a["gains"])) > 0)
    g2 = a["coverage"] and sum(x > 0 for x in a["slopes"].values()) >= qa
    g3 = (a["coverage"] and n["coverage"] and diff >= 1 and
          min(contrast(a, n, d) for d in set(a["keys"]) | set(n["keys"])) > 0)
    shifted = {}
    for lag in (23, 33, 43, 53, 63):
        sd = LC["assemble"](tags, LC["NEAR"], [("shift", 10, lag)])["shift"]
        sa = score(sd, ABRUPT)
        shifted[lag] = mean(sa["gains"])
        print(f"  shifted A lag {lag}: abrupt gain {shifted[lag]:+.6f}")
    g4 = a["coverage"] and mean(a["gains"]) > max(shifted.values())
    print(f"Gates: coverage {a['coverage'] and n['coverage']}; G1 {g1}; G2 {g2}; G3 {g3}; G4 {g4}")
    if a["coverage"] and n["coverage"] and (mean(a["gains"]) <= 0 or diff <= 0):
        verdict = "failed on these groups"
    elif a["coverage"] and n["coverage"] and g1 and g2 and g3 and g4:
        verdict = "social-brake interaction supported (exploratory)"
    else:
        verdict = "inconclusive"
    print(f"VERDICT: {verdict}")
    for key in ("long", "unbuffered", "older", "one"):
        evaluate(data[key], key.upper())


def math_ceil_three_quarters(n):
    return (3 * n + 3) // 4


if __name__ == "__main__":
    main(sys.argv[1], "--gate" in sys.argv)
