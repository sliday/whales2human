"""Replay the frozen within-deployment forecasts."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat


INPUTS = {
    "data": ("whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    "dive": ("diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    "echo": ("echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
}
OFFSETS = (-2, -.04, 0, .04, 2)


def read_inputs(directory):
    structs = []
    for suffix, (key, expected) in INPUTS.items():
        path = directory / f"sw17_196a_{suffix}.mat"
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected file version: {path.name}")
        value = loadmat(path, variable_names=[key])[key].ravel()
        if len(value) != 27:
            raise ValueError(f"Unexpected deployment record count: {key}")
        structs.append(value)
    return zip(*structs)


def finite(values):
    values = np.asarray(values, dtype=float).ravel()
    return values[np.isfinite(values)]


def match(times, target):
    left, right = np.searchsorted(times, [target - .001, target + .001], side="left")
    right += right < len(times) and times[right] == target + .001
    return left if right - left == 1 else None


def candidates(cells, clean, regular, excluded):
    groups = defaultdict(dict)
    for ordinal, cell in enumerate(cells.ravel(), start=1):
        if not (cell.ndim == 2 and cell.shape[0] >= 2 and cell.shape[1] >= 2):
            excluded["cell_shape"] += 1
            continue
        pair = cell[:2, :2]
        (t1, delay1), (t2, delay2) = pair
        if (not np.isfinite(pair).all() or not (0 < delay1 <= .20 and 0 < delay2 <= .20)
                or not .20 <= t2 - t1 <= 10 or t1 + delay1 >= t2 + delay2):
            excluded["native_clock"] += 1
            continue
        i, j = (match(clean, t) for t in (t1, t2))
        l, r = (match(regular, t) for t in (t1, t2))
        if (None in (i, j, l, r) or i >= j or abs(clean[i] - regular[l]) > .001
                or abs(clean[j] - regular[r]) > .001):
            excluded["click_match"] += 1
            continue
        key = (t1, delay1, t2, delay2)
        if key in groups[j]:
            excluded["duplicate_cell"] += 1
        groups[j].setdefault(key, ordinal)
    return groups


def motion(depth, pitch, start, acoustic, span):
    features = []
    grid = start + np.arange(len(depth)) / 25
    for offset in OFFSETS:
        now = acoustic - 2.04 + offset
        targets = now - np.asarray([0, 2, 6, span])
        z = np.interp(targets, grid, depth, left=np.nan, right=np.nan)
        p = np.interp(targets, grid, pitch, left=np.nan, right=np.nan)
        if not np.isfinite([z, p]).all() or z[0] <= 100:
            return None
        features.append([z[0], *(z[0] - z[1:]), p[0], *(p[0] - p[1:])])
    return features


def replay_rows(directory):
    rows = []
    excluded = Counter()
    for dive, (whale, sensors, echo) in enumerate(read_inputs(directory), start=1):
        if (any(float(a["dive_no"].item()) != dive for a in (whale, echo))
                or not np.array_equal(whale["dive_oldno"], echo["dive_oldno"], equal_nan=True)
                or sensors["name"].item() != "sw17_196a"
                or not np.array_equal(whale["CLclean"].ravel(), echo["CLclean"].ravel(), equal_nan=True)):
            raise ValueError(f"Acoustic or deployment identity mismatch in dive {dive}")
        clean = finite(whale["CLclean"])
        regular = np.sort(finite(whale["CLreg"]))
        start, end = (float(sensors[f"dive_{part}"].item()) for part in ("start", "end"))
        depth, pitch = (sensors[f"{name}_data"].ravel() for name in ("depth", "pitch"))
        if (np.any(np.diff(clean) <= 0) or len(depth) != len(pitch)
                or sensors["depth_fs"].item() != 25 or abs(len(depth) - 25 * (end - start)) > 1.00001):
            excluded["dive_clock"] += 1
            continue
        before = -np.inf
        for j, group in sorted(candidates(echo["prey"], clean, regular, excluded).items()):
            c = clean[j]
            q = c + .23
            gaps = np.diff(clean[j - 6:j + 1]) if j >= 6 else np.empty(0)
            if (len(gaps) != 6 or np.any((gaps < .15) | (gaps > 2.50))
                    or (j + 1 < len(clean) and clean[j + 1] <= q)):
                excluded["search_pace"] += 1
                continue
            pair, ordinal = min(group.items(), key=lambda item: (item[0][3], item[0][2], item[1]))
            t1, delay1, t2, delay2 = pair
            span = t2 - t1
            posture = motion(depth, pitch, start, q, span)
            if posture is None:
                excluded["motion"] += 1
                continue
            if q < start + 30 or q + 15 > min(end - 30, clean[-1]):
                excluded["coverage"] += 1
                continue
            if q < before + 15:
                excluded["overlap"] += 1
                continue
            before = q
            shared = [np.log(len(group)), 750 * delay2, span, gaps[-1], gaps.mean(),
                      gaps[3:].mean() - gaps[:3].mean(), (q - start) / (end - start)]
            rows.append({"dive": dive, "click": int(j + 1), "cell": ordinal, "q": q, "first": t1,
                         "block": int((q - start) // 120), "x": [shared + a for a in posture],
                         "rate": float(np.clip(750 * (delay1 - delay2) / span, -20, 20))})
        starts = whale["buzz_start"].ravel()
        ends = whale["buzz_end"].ravel()
        if len(starts) != len(ends):
            raise ValueError(f"Buzz interval mismatch in dive {dive}")
        for row in reversed(rows):
            if row["dive"] != dive:
                break
            q = row["q"]
            t1 = row["first"]
            row["buzz"] = int(np.any((starts > q) & (starts <= q + 15)))
            row["prior"] = int(np.any((starts > t1 - 15) & (starts <= t1)))
            row["active"] = bool(np.any(np.isfinite(starts) & np.isfinite(ends) & (starts <= q) & (q <= ends)))
    return rows, dict(excluded)


def predict(x_train, y, x_test, weights):
    center = weights @ x_train
    std = np.sqrt(weights @ ((x_train - center) ** 2))
    keep = std > 1e-12
    slopes = np.zeros(x_train.shape[1])
    x = (x_train[:, keep] - center[keep]) / std[keep]
    y_mean = weights @ y
    z = x * weights[:, None]
    slopes[keep] = np.linalg.solve(z.T @ x + np.eye(x.shape[1]) * .05, z.T @ (y - y_mean))
    p = y_mean + ((x_test[:, keep] - center[keep]) / std[keep]) @ slopes[keep]
    return np.clip(p, 0, 1), slopes


def folds(x, y, dive):
    unique, counts = np.unique(dive, return_counts=True)
    weights = 1 / counts[np.searchsorted(unique, dive)]
    fitted = np.empty(len(y))
    coefficients = []
    for group in unique:
        test = dive == group
        fitted[test], slopes = predict(x[~test], y[~test], x[test], weights[~test] / (len(unique) - 1))
        coefficients.append(float(slopes[-1]))
    loss = (y - fitted) ** 2
    return np.asarray([loss[dive == group].mean() for group in unique]), loss, fitted, coefficients


def compare(x, y, dive, rate):
    base = folds(x, y, dive)
    plus = folds(np.column_stack((x, rate)), y, dive)
    return base, plus, base[0] - plus[0]


def summarize(rows):
    x = np.asarray([r["x"] for r in rows])
    dive = np.asarray([r["dive"] for r in rows])
    y = np.asarray([r["buzz"] for r in rows])
    prior = np.asarray([r["prior"] for r in rows])
    rate = np.asarray([r["rate"] for r in rows])
    active = np.asarray([r["active"] for r in rows])
    dives = np.unique(dive)
    if len(dives) < 2:
        return {"rows": len(rows), "dives": len(dives), "verdict": "unresolved"}
    base, plus, per = compare(x[:, 2], y, dive, rate)
    observed = float(per.mean())
    cells = defaultdict(list)
    for index, row in enumerate(rows):
        cells[(row["dive"], row["block"])].append(index)
    groups = [np.asarray(cells[key]) for key in sorted(cells)]
    rng = np.random.default_rng(1906)
    as_good = 0
    moved = 0
    for _ in range(199):
        shifted = rate.copy()
        for indices in groups:
            offset = rng.integers(len(indices))
            shifted[indices] = np.roll(rate[indices], offset)
            moved += len(indices) if offset else 0
        control, *_ = folds(np.column_stack((x[:, 2], shifted)), y, dive)
        as_good += float((base[0] - control).mean()) >= observed - 1e-12
    rot = (1 + as_good) / 200
    bounds = np.quantile(np.random.default_rng(624).choice(per, (1999, len(dives))).mean(axis=1), [.025, .975])
    omission = (per.sum() - per) / (len(per) - 1)
    clocks = [float(compare(x[:, i], y, dive, rate)[2].mean()) for i in range(len(OFFSETS))]
    previous = float(compare(x[:, 2], prior, dive, rate)[2].mean())
    without_active = (float(compare(x[~active, 2], y[~active], dive[~active], rate[~active])[2].mean())
                      if len(np.unique(dive[~active])) >= 2 else None)
    positives = len(np.unique(dive[y == 1]))
    positive_slopes = sum(slope > 0 for slope in plus[3])
    supported = len(rows) >= 120 and y.sum() >= 20 and positives >= 6
    passed = (supported and observed >= .002 and positive_slopes > len(dives) / 2 and bounds[0] > 0
              and rot <= .05 and omission.min() > 0 and min(clocks) > 0 and observed > previous)
    verdict = "supported" if passed else "rejected" if supported and observed <= 0 else "unresolved"
    for row, a, b in zip(rows, base[2], plus[2]):
        row["baseline"], row["update"] = float(a), float(b)
    by_dive = {int(group): {"rows": int((dive == group).sum()), "positives": int(y[dive == group].sum()),
                           "baseline": float(a), "update": float(b), "delta_without": float(o)}
               for group, a, b, o in zip(dives, base[0], plus[0], omission)}
    return {"rows": len(rows), "dives": len(dives), "positives": int(y.sum()), "positive_dives": positives,
            "baseline": float(base[0].mean()), "update": float(plus[0].mean()), "gain": observed,
            "pooled_gain": float((base[1] - plus[1]).mean()), "interval": bounds.tolist(),
            "by_dive": by_dive, "positive_slopes": positive_slopes, "rotation_tail": rot,
            "moved_fraction": moved / (199 * len(rows)), "clock_gains": dict(zip(OFFSETS, clocks)),
            "prior_positives": int(prior.sum()), "prior_gain": previous, "overlapping_buzz": int(active.sum()),
            "gain_without_active": without_active, "verdict": verdict}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--cases", type=Path, help="Keep detailed replay rows outside the repository")
    args = parser.parse_args()
    rows, excluded = replay_rows(args.input_dir)
    result = summarize(rows)
    if args.cases:
        args.cases.write_bytes((json.dumps(rows, separators=(",", ":")) + "\n").encode("utf-8"))
    print(json.dumps({**result, "exclusions": excluded}, indent=2))


if __name__ == "__main__":
    main()
