"""Read the two ADEON forecast tables. See plan.md for the frozen comparison."""
import argparse
import csv
import sys
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1] / "adeon"
HASHES = {
    "season": "b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa",
    "later": "700c6ac4baef58defaa12a061b100b844adc01145963050d56fa465a6cac9b4b",
}
SPLIT = {"501": "fit", "508": "fit", "384": "middle", "509": "middle",
         "705": "late", "679": "late"}


def read_rows():
    rows = []
    for table, digest in HASHES.items():
        raw = (ROOT / f"{table}-forecasts.csv").read_bytes().replace(b"\r\n", b"\n")
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"Unexpected {table} table")
        for line, row in enumerate(csv.DictReader(StringIO(raw.decode())), 2):
            rows.append(dict(row, table=table, line=line, split=SPLIT[row["recording"][4:7]]))
    # Chain on the original station days, including rows we might abstain on.
    block, prev = {}, None
    for key in sorted({r["station_day"] for r in rows}):
        day = date.fromisoformat(key[3:7] + "-" + key[7:9] + "-" + key[9:])
        if prev is None or key[:3] != start[:3] or (day - prev).days > 3:
            start = key
        block[key], prev = start, day
    for row in rows:
        row["block"] = block[row["station_day"]]
    return rows


def measure(row):
    """Compute signs before converting the printed decimal inputs to floats."""
    v = {key: Decimal(row[key]) for key in (
        "own_last own_mean older pooled next neighbours_x neighbours_y axis_x axis_y"
    ).split()}
    if not all(x.is_finite() for x in v.values()):
        raise ValueError(row["line"])
    last, mean = v["own_last"], v["own_mean"]
    if not last:
        return None
    s = 1 if last > 0 else -1
    projection = sum(v["neighbours_" + k] * v["axis_" + k] for k in "xy")
    speeds = [float(s * x) for x in (last, mean, v["older"], v["pooled"], projection)]
    return (*speeds, s * (2 * mean - last) > 0, s * v["next"] < 0)


def design(speed):
    last, mean, old, pool, now = speed.T
    return np.column_stack([
        np.ones(len(last)), last, mean, abs(mean), mean < 0,
        old, pool, now, abs(old), abs(pool), abs(now), old < 0, pool < 0, now < 0
    ])


def groups(block, mask):
    return {b: np.flatnonzero(mask & (block == b)) for b in np.unique(block[mask])}


def weights(n, blocks):
    w = np.zeros(n)
    for ix in blocks.values():
        w[ix] = 1 / (len(ix) * len(blocks))
    return w


def forecast(x, y, w, widths=(5, 13, 14)):
    """Weighted ridge. Columns are nested from own history through the added step."""
    preds = []
    fit = w > 0
    for width in widths:
        a = x[fit, :width]
        penalty = np.diag([0.] + [0.001] * (width - 1))
        coeff = np.linalg.solve((a.T * w[fit]) @ a + penalty, a.T @ (w[fit] * y[fit]))
        preds.append(np.clip(x[:, :width] @ coeff, 0, 1))
    return np.column_stack(preds), coeff[-1]


def gain(pred, y):
    return (y - pred[:, -2]) ** 2 - (y - pred[:, -1]) ** 2


def interval(diff, middle, late):
    rng = np.random.default_rng(1522)
    draws = []
    for blocks in (middle, late):
        g = np.array([diff[ix].mean() for ix in blocks.values()])
        draws.append(g[rng.integers(len(g), size=(20000, len(g)))])
    return np.percentile(np.hstack(draws).mean(axis=1), [2.5, 97.5])


def decoys(speed, y, ble, diff):
    rng = np.random.default_rng(2229)
    train, middle, late = [weights(len(y), b) for b in ble]
    scores = []
    for _ in range(999):
        scrambled = speed.copy()
        for blocks in ble:
            rows = list(blocks.values())
            order = np.arange(len(rows))
            donor = rng.permutation(len(rows))
            while (order == donor).any():
                donor = rng.permutation(len(rows))
            for ix, j in zip(rows, donor):
                pool = rows[j]
                take = pool[rng.integers(len(pool), size=len(ix))]
                scrambled[ix, 2:] = speed[take, 2:]
        other, _ = forecast(design(scrambled), y, train, (13, 14))
        d = gain(other, y)
        scores.append(min(middle @ d, late @ d))
    print(f"BLE gains {middle @ diff:+.8f} {late @ diff:+.8f}, "
          f"decoy minimum p95 {np.percentile(scores, 95):+.8f}")


def cases(rows, keep, y, pred, opposed, stable, clear):
    out = csv.writer(sys.stdout, lineterminator="\n")
    keys = "table line station_day recording second split block".split()
    out.writerow(keys + "opposed stable clear switch own base step miss_base miss_step".split())
    for i in np.flatnonzero(keep):
        out.writerow([rows[i][k] for k in keys] +
                     [int(flag[i]) for flag in (opposed, stable, clear, y)] +
                     [f"{p:.10f}" for p in pred[i]] +
                     [int((p >= .5) != y[i]) for p in pred[i, 1:]])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    raw = read_rows()
    data = [(r, m) for r in raw if (m := measure(r)) is not None]
    rows, values = zip(*data)
    v = np.asarray(values, dtype=float)
    speed = np.clip(v[:, :5], -2.5, 2.5)
    stable, y = v[:, 5].astype(bool), v[:, 6]
    clear = (speed[:, 0] >= .25) & (abs(speed[:, 4]) >= .25)
    opp = speed[:, 4] < 0
    block = np.array([r["block"] for r in rows])
    split = np.array([r["split"] for r in rows])
    fit, mid, late = [split == k for k in ("fit", "middle", "late")]
    test = mid | late
    train = groups(block, fit)
    x = design(speed)
    pred, coef = forecast(x, y, weights(len(y), train))
    if args.cases:
        cases(rows, test, y, pred, opp, stable, clear)
        return

    loss = (pred - y[:, None]) ** 2
    diff = gain(pred, y)
    print(f"input {len(raw)}, abstained {len(raw)-len(rows)}, step coefficient {coef:+.8f}")
    print("group           rows files days blocks  opposed aligned/zero   own      base       step        gain")
    for label, mask in [("fit (in sample)", fit), ("middle", mid), ("late", late),
                        ("later", test), ("stable", test & stable), ("clear", test & clear)]:
        b = groups(block, mask)
        ix = np.flatnonzero(mask)
        counts = [len({rows[i][k] for i in ix}) for k in ("recording", "station_day")]
        scores = weights(len(y), b) @ loss
        rates = [f"{int(y[m].sum())}/{m.sum()}" for m in (mask & opp, mask & ~opp)]
        print(f"{label:15} {len(ix):4} {counts[0]:4} {counts[1]:4} {len(b):4} "
              f"{rates[0]:>9} {rates[1]:>9}   " + " ".join(f"{s:.8f}" for s in scores)
              + f" {scores[1] - scores[2]:+.8f}")

    print("later by row", loss[test].mean(axis=0), f"gain {diff[test].mean():+.8f}")
    print("later interval", interval(diff, groups(block, mid), groups(block, late)))
    # Descriptive interval added after scoring. This is not the opposition test.
    context = loss[:, 0] - loss[:, 1]
    print(f"context vs own {weights(len(y), groups(block, test)) @ context:+.8f}",
          interval(context, groups(block, mid), groups(block, late)))
    for j, name in enumerate(("own", "base", "step")):
        call = pred[:, j] >= .5
        print(name, "missed switches", int(sum(test & ~call & (y == 1))),
              "false alarms", int(sum(test & call & (y == 0))))
    residual = y - pred[:, 1]
    for mask in (mid, late):
        contrasts = []
        for b, ix in groups(block, mask).items():
            seen = opp[ix]
            if seen.any() and not seen.all():
                r = residual[ix]
                contrasts.append(r[seen].mean() - r[~seen].mean())
            print(f"{b} {int(y[ix].sum()):3}/{len(ix):3} opposed {seen.sum():3} gain {diff[ix].mean():+.8f}")
        print(f"residual contrast, {len(contrasts)} mixed blocks {np.mean(contrasts):+.8f}")

    later = groups(block, test)
    w = weights(len(y), later)
    for name, blocks in (("refit", train), ("omit test", later)):
        largest = max(blocks, key=lambda k: len(blocks[k]))
        results = {}
        for b in blocks:
            reduced = weights(len(y), {k: ix for k, ix in blocks.items() if k != b})
            if name == "refit":
                new, _ = forecast(x, y, reduced)
                results[b] = w @ gain(new, y)
            else:
                results[b] = reduced @ diff
        if name == "refit":
            print("positive refits", [str(k) for k, value in results.items() if value > 0])
        print(f"{name} range {min(results.values()):+.8f} to {max(results.values()):+.8f}, "
              f"without {largest} ({len(blocks[largest])}) {results[largest]:+.8f}")
    ble = np.char.startswith(block, "ble")
    decoys(speed, y, [groups(block, m & ble) for m in (fit, mid, late)], diff)


if __name__ == "__main__":
    main()
