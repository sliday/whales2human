"""T-1416 alignment audit. From root, pass the original S19A CSV."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import log1p
from pathlib import Path
from statistics import median

import numpy as np

TABLE = Path(__file__).resolve().parents[1] / "quorum-descent-rows.tsv"
TOL = Fraction(1, 10)
FIELDS = ("depth_m v_speed_60s v_speed_10s pitch_mean_10s cos_roll_10s "
          "sin_roll_10s roll_std_10s min_since_deep").split()


def read(path, digest, sep=","):
    data = path.read_bytes()
    if sep == "\t":
        data = data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=sep))


def calls(path):
    raw = read(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    refs, others = defaultdict(list), defaultdict(list)
    for line, r in enumerate(raw, 2):
        tag = r["Tag"].strip()
        ipis = [Fraction(s) for i in range(1, 41)
                if (s := r[f"IPI{i}"].strip()) and 0 < float(s) < 65535]
        if not ipis:
            continue
        pulse = median(ipis)
        if r["Focal"].strip() == "1.0":
            refs[tag].append(pulse)
        if r["Focal"].strip() != "0.0":
            continue
        n = int(float(r["nClicks"] or 0)) - 1
        if not 1 <= n <= 40:
            continue
        gaps = [float(r[f"ICI{i}"] or 0) for i in range(1, 41)]
        use = gaps[:n]
        if min(use) <= 0:
            use = [v for v in gaps if v > 0][:n]
            if len(use) < n or abs(sum(use) - float(r["Duration"] or 0)) > 1e-6:
                continue
        start = float(r["TsTo"])
        others[tag].append((start + sum(use), start, line, pulse))
    by_tag = {}
    for tag in refs:
        ref = median(refs[tag])
        by_tag[tag] = sorted(c for c in others[tag] if abs(c[3] - ref) > TOL)
    return by_tag


def features(r, seq):
    line = int(r["anchor_line"])
    j = next(i for i, c in enumerate(seq) if c[2] == line)
    win = [c for c in seq[:j+1] if c[0] >= seq[j][0] - 300]
    n = len(win)
    assert n == int(r["n_nw"]) and round(seq[j][0], 3) == float(r["t0"])
    actual = [(a[2], b[2]) for a, b in combinations(win, 2)
              if b[1] < a[0] and abs(a[3] - b[3]) > TOL]
    o = int(bool(actual))
    assert o == int(r["o_overlap"])
    hits = o
    for k in range(1, n):
        shifted = win[k:] + win[:k]
        placed = [(e[0], e[0] - (c[0] - c[1]), c[3]) for e, c in zip(win, shifted)]
        hits += any(b[1] < a[0] and abs(a[2] - b[2]) > TOL
                    for a, b in combinations(placed, 2))
    q = hits / n
    base = [log1p(n), float(r["nw_rate_min"]), log1p(float(r["n_own"])),
            float(r["own_called_60s"]), *(float(r[f]) for f in FIELDS)]
    return base + [o, q, o-q], actual


def fit(x, y, dates, train):
    counts = Counter(dates[train])
    w = np.array([sum(counts.values()) / (len(counts)*counts[d]) for d in dates[train]])
    mu = np.average(x[train], axis=0, weights=w)
    sd = np.sqrt(np.average((x[train]-mu)**2, axis=0, weights=w))
    sd[sd < 1e-12] = 1
    z = np.column_stack((np.ones(len(x)), (x-mu)/sd))
    a, b = z[train], y[train]
    if b.min() == b.max():
        return np.full(len(x), b[0]), 0.
    beta = np.zeros(a.shape[1])
    penalty = np.diag([0.] + [5.] * x.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-a @ beta))
        g = a.T @ (w * (p-b)) + penalty @ beta
        h = (a.T * (w*p*(1-p))) @ a + penalty
        if np.max(abs(g)) < 1e-10:
            break
        beta -= np.linalg.solve(h, g)
    else:
        raise ArithmeticError("No convergence")
    return 1 / (1 + np.exp(-z @ beta)), beta[-1]


def score(rows, name, detail=False):
    x = np.array([r["x"] for r in rows])
    y = np.array([int(r["y_dive"]) for r in rows])
    dates = np.array([r["date"] for r in rows])
    models = [x[:, :12], x[:, :13], x[:, [*range(12), 13]], x[:, [*range(12), 13, 14]]]
    pred = np.empty((len(x), 4))
    losses, slopes = [], []
    for day in sorted(set(dates)):
        test = dates == day
        for j, model in enumerate(models):
            p, slope = fit(model, y, dates, ~test)
            pred[test, j] = np.clip(p[test], 1e-6, 1-1e-6)
        slopes.append(slope)
        loss = -np.log(np.where(y[test, None], pred[test], 1-pred[test])).mean(axis=0)
        losses.append(loss)
        if detail:
            print(day, test.sum(), y[test].sum(), int(x[test, 12].sum()),
                  np.count_nonzero(x[test, 14]), *(f"{v:.6f}" for v in loss),
                  f"{loss[2]-loss[3]:+.6f} {slope:+.6f}")
    avg = np.mean(losses, axis=0)
    print(name, len(x), len(losses), *(f"{v:.6f}" for v in avg),
          f"{avg[2]-avg[3]:+.6f}", sum(s < 0 for s in slopes))
    if detail:
        print("misses", *((pred >= .5) != y[:, None]).sum(axis=0))
        print("tag line n O Q y M MO MQ MQres miss(MQres)")
        for r, p, a, b in zip(rows, pred, x, y):
            print(r["tag"], r["anchor_line"], r["n_nw"], int(a[12]), f"{a[13]:.8f}", b,
                  *(f"{v:.8f}" for v in p), int((p[-1] >= .5) != b))


def main():
    seq = calls(Path(sys.argv[1]))
    table = read(TABLE, "53ebfe58f73556e5646b26ba531dbc3ff8ae3fe59b3c501e184147392655a216", "\t")
    rows = sorted([r for r in table if int(r["shallow"])],
                  key=lambda r: (r["date"], r["tag"], float(r["t0"])))
    pairs, last, disjoint = Counter(), {}, []
    for r in rows:
        tag, t = r["tag"], float(r["t0"])
        r["x"], obs = features(r, seq[tag])
        pairs.update(obs)
        if t - last.get(tag, -1e10) >= 1200:
            last[tag] = t
            disjoint.append(r)
    print("pairs, multiplicity histogram", len(pairs), sorted(Counter(pairs.values()).items()))
    print("date n positive overlap variable M MO MQ MQres gain slope")
    print("subset n dates M MO MQ MQres gain negative_slopes")
    score(rows, "all", True)
    for date in sorted({r["date"] for r in rows}):
        score([r for r in rows if r["date"] != date], "omit-" + date)
    score([r for r in rows if int(r["not_descending"])], "no-descent")
    score(disjoint, "spaced")
    score([r for r in rows if not int(r["post_skip"])], "no-skip")


if __name__ == "__main__":
    main()
