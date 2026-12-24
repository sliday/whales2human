"""Replay the frozen W02 pre-crossing forecast on spent deployments."""
import argparse
import csv
import hashlib
import os
from collections import Counter
from decimal import Decimal, InvalidOperation
from itertools import combinations, product
from pathlib import Path
from runpy import run_path

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

TAGS = {
    "sw106a": ("2014-04-16", "sw14_106aprh10.mat", 30655),
    "sw114b": ("2014-04-24", "sw14_114bprh10.mat", 23390),
    "sw119b": ("2014-04-29", "sw14_119bprh10.mat", 31620),
    "sw061b": ("2015-03-02", "sw15_061bprh10.mat", 26830),
    "sw078a": ("2015-03-19", "sw15_078aprh10.mat", 35600),
    "sw085a": ("2015-03-26", "sw15_085aprh10.mat", 34260),
    "sw090b": ("2015-03-31", "sw15_090bprh10.mat", 32485),
    "sw097a": ("2015-04-07", "sw15_097aprh10.mat", None),
    "sw100b": ("2015-04-10", "sw15_100bprh10.mat", None),
    "sw103a": ("2016-04-12", "sw16_103aprh10.mat", None),
    "sw115b": ("2016-04-24", "sw16_115bprh10.mat", None),
}
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
FEATURES = ("depth", "speed", "pitch", "return_log", "duration_log", "fast")
MODELS = {"motion": [0, 1, 2], "cycle": [0, 1, 2, 3, 4],
          "cue": list(range(6)), "motion_fast": [0, 1, 2, 5]}


def one(value):
    try:
        return Decimal(value) == 1
    except InvalidOperation:
        return False


def clock(row):
    try:
        count = Decimal(row["nClicks"])
        t = Decimal(row["TsTo"])
        gaps = [Decimal(row[f"ICI{k}"]) for k in range(1, 5)]
        if (count.is_finite() and count == int(count) and count >= 5
                and t.is_finite() and t >= 0 and all(g.is_finite() and g > 0 for g in gaps)):
            span = sum(gaps)
            return t, t + span, int(span < Decimal(".500"))
    except InvalidOperation:
        pass
    return None


def disputed(rows):
    groups = {}
    for number, row in rows:
        tag = row["Tag"]
        if tag != "sw133b" and one(row["Focal"]):
            gaps = np.array([float(row[f"ICI{k}"] or 0) for k in range(1, 41)])
            groups.setdefault(tag[:-1], {}).setdefault(tag, []).append(
                (number, float(row["TsTo"]), np.nan_to_num(gaps, nan=0)))
    flags = set()
    for tags in groups.values():
        for first, second in combinations(tags.values(), 2):
            a = np.stack([entry[2] for entry in first])
            b = np.stack([entry[2] for entry in second])
            i, j = np.nonzero(np.max(np.abs(a[:, None, :] - b[None, :, :]), axis=2) < .002)
            if len(i):
                lags = np.array([first[k][1] - second[l][1] for k, l in zip(i, j)])
                for k, l in zip(i[np.abs(lags - np.median(lags)) < 1],
                                j[np.abs(lags - np.median(lags)) < 1]):
                    flags.update((first[k][0], second[l][0]))
    return flags


def runs(mask):
    bounds = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return zip(bounds[::2], bounds[1::2])


def sensor(folder, verify, tag):
    _, name, release = TAGS[tag]
    path = folder / name
    verify("S06/" + name, path)
    d = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    p, pitch = d["p"], d["pitch"]
    if d["fs"] != 10 or p.ndim != 1 or p.shape != pitch.shape:
        raise ValueError(f"{tag}: unexpected sensor shape or sample rate")
    if release is not None:
        p, pitch = p[:10 * (release - 30)], pitch[:10 * (release - 30)]
    windows = np.lib.stride_tricks.sliding_window_view(p, 5)
    depth = np.r_[np.full(4, np.nan),
                  np.where(np.isfinite(windows).all(axis=1), np.median(windows, axis=1), np.nan)]
    return depth, pitch


def visits(depth):
    result = {}
    for start, stop in runs(np.isfinite(depth)):
        previous_end = last_return = duration = None
        for x, y in runs(depth[start:stop] <= 10):
            a, b = start + x, start + y
            if b - a < 50:
                continue
            if previous_end is not None and np.any(depth[previous_end:a] >= 100):
                last_return, duration = a, (a - previous_end) / 10
            result[a] = (b, last_return, duration)
            previous_end = b
    return result


def select(rows, sensors, flags):
    ledger = []
    for tag, (depth, pitch) in sensors.items():
        date = TAGS[tag][0]
        shallow = visits(depth)
        starts = np.array(list(shallow), dtype=int)
        exits = np.array([a for a, b in runs(np.isfinite(depth) & (depth > 10)) if b - a >= 50])
        used = set()
        candidates = []
        for number, row in rows:
            if row["Tag"] != tag:
                continue
            record = dict(row=number, date=date, tag=tag)
            ledger.append(record)
            event = clock(row) if one(row["Focal"]) else None
            if not one(row["Focal"]):
                record["status"] = "not_focal"
            elif event is None:
                record["status"] = "bad_prefix"
            elif number in flags:
                record["status"] = "disputed"
            else:
                first, fifth, fast = event
                candidates.append((fifth, number, first, fast, record))
        for fifth, number, first, fast, record in sorted(candidates):
            i, j = int(10 * fifth), int(10 * first)
            record.update(i=i, first=j, fast=fast)
            place = np.searchsorted(starts, i, side="right") - 1
            a = starts[place] if place >= 0 else None
            if a is None or not (a + 49 <= i < shallow[a][0]) or j < a:
                record["status"] = "not_shallow"
                continue
            _, last_return, duration = shallow[a]
            if last_return is None:
                record["status"] = "no_prior_cycle"
            elif i < 60 or not np.isfinite(depth[i-60:i+1]).all() or not np.isfinite(pitch[i-20:i+1]).all():
                record["status"] = "history"
            elif a in used:
                record["status"] = "later_call"
            else:
                used.add(a)
                if i + 649 >= len(depth) or not np.isfinite(depth[i:i+650]).all():
                    record["status"] = "followup"
                    continue
                next_exit = np.searchsorted(exits, i, side="right")
                y = int(next_exit < len(exits) and exits[next_exit] <= i + 600)
                record.update(status="scored", y=y, visit=a, last_return=last_return,
                              depth=depth[i], speed=(depth[i] - depth[i-60]) / 6,
                              pitch=np.mean(np.abs(pitch[i-20:i+1])),
                              return_log=np.log1p((i - last_return) / 10),
                              duration_log=np.log1p(duration))
    return ledger


def predict(x, y, held):
    mean, scale = x.mean(axis=0), x.std(axis=0)
    scale[scale == 0] = 1
    design = np.column_stack([np.ones(len(x)), (x - mean) / scale])
    test = np.column_stack([np.ones(len(held)), (held - mean) / scale])

    def objective(w):
        linear = design @ w
        penalty = w.copy()
        penalty[0] = 0
        loss = np.sum(np.logaddexp(0, linear) - y * linear) + .5 * (penalty @ penalty)
        gradient = design.T @ (expit(linear) - y) + penalty
        return loss, gradient

    r = minimize(objective, np.zeros(design.shape[1]), jac=True, method="BFGS",
                 options={"gtol": 1e-9})
    if not r.success and np.max(np.abs(r.jac)) > 1e-6:
        raise RuntimeError(r.message)
    return expit(test @ r.x), r.x[-1]


def score(ledger, omit=None, attach=False):
    cases = [r for r in ledger if r["status"] == "scored" and r["date"] != omit]
    dates = np.array([r["date"] for r in cases])
    features = np.array([[r[k] for k in FEATURES] for r in cases])
    y = np.array([r["y"] for r in cases])
    result = {}
    for date in sorted(set(dates)):
        test = dates == date
        if len(set(y[~test])) < 2:
            continue
        summary = [int(test.sum()), int(features[test, -1].sum()), int(y[test].sum())]
        for model, cols in MODELS.items():
            x = features[:, cols]
            probs, slope = predict(x[~test], y[~test], x[test])
            summary.append(float(np.mean((probs - y[test]) ** 2)))
            if attach:
                for k, p in zip(np.flatnonzero(test), probs):
                    cases[k][model] = p
                    cases[k][model + "_miss"] = int((p >= .5) != y[k])
            if model == "cue":
                cue_slope = slope
        result[date] = summary + [cue_slope]
    return result


def gain(result):
    return float(np.mean([v[4] - v[5] for v in result.values()])) if result else float("nan")


def report(ledger, results):
    print("Dispositions:", dict(sorted(Counter(r["status"] for r in ledger).items())))
    print("date count fast exits motion cycle cue motion_fast fast_slope")
    for date, values in results.items():
        print(date, *[f"{value:.9f}" if isinstance(value, float) else value for value in values])
    if not results:
        return
    print("date mean Brier:", " ".join(f"{v:.9f}" for v in np.mean(list(results.values()), axis=0)[3:7]))
    differences = [v[4] - v[5] for v in results.values()]
    tail = sum(sum(s * d for s, d in zip(signs, differences)) >= sum(differences) - 1e-12 * len(differences)
               for signs in product((-1, 1), repeat=len(differences)))
    print("cycle minus cue:", f"{gain(results):+.9f}", "sign-flip:", f"{tail}/{2**len(differences)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    verify = run_path(str(Path(__file__).resolve().parents[1] / "check_inputs.py"))["verify"]
    path = args.data / "retag.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Wrong S19A revision")
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(enumerate(csv.DictReader(f), 2))
    sensors = {tag: sensor(args.data, verify, tag) for tag in TAGS}
    flags = disputed(rows)
    main_ledger = select(rows, sensors, set())
    main_results = score(main_ledger, attach=True)
    print("Primary")
    report(main_ledger, main_results)
    print("Date deletion and refit:")
    present = sorted({r["date"] for r in main_ledger if r["status"] == "scored"})
    for date in present:
        print(date, f"{gain(score(main_ledger, omit=date)):+.9f}")
    print("Source sensitivity: disputed rows across table =", len(flags))
    sensitivity = select(rows, sensors, flags)
    report(sensitivity, score(sensitivity))
    if args.cases:
        fields = dict.fromkeys(k for row in main_ledger for k in row)
        with args.cases.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(sorted(main_ledger, key=lambda r: r["row"]))


if __name__ == "__main__":
    main()
