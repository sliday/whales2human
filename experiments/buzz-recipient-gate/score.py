"""Fixed recipient-state gate on the spent T-1208 forecast opportunities."""

import argparse
import csv
import itertools
import runpy
from collections import Counter
from dataclasses import replace
from pathlib import Path

import numpy as np

placement = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-placement/score.py"))
parent = placement["parent"]
MODELS = ("H", "C", "uniform", "active", "quiet")
SHIFTS = (-15, 0, 15)
BETA = np.log(1.5)


def opportunities(tags, members, offset):
    data, earlier, screen = {}, {}, Counter()
    for a, b in itertools.permutations(members):
        donor, rec = tags[a], tags[b]
        shift = offset if a == members[1] else -offset
        guard = 300 + shift * 10
        for i, t in enumerate(rec.t):
            j = donor.before(t, guard)
            if not parent["complete"](rec, i) or not np.isfinite(rec.z[i]):
                screen["B history"] += 1
                continue
            if rec.z[i] < 20:
                screen["shallow"] += 1
                continue
            if not parent["complete"](donor, j + 1) or t - donor.t[j] >= guard + 1200:
                screen["A history"] += 1
                continue
            build = placement["forecast_inputs"]
            features, x = build(rec, donor, i, j, shift)
            # Availability check: all later annotated starts disappear.
            hidden = build(replace(rec, mark=rec.mark[:i]),
                           replace(donor, mark=donor.mark[:j+1]), i, j, shift)
            assert hidden == (features, x)
            active = int(bool(features[5] or features[6]))
            if not rec.base[i] or not np.isfinite(rec.mark[i]):
                screen["off mask" if not rec.base[i] else "missing", active, x] += 1
                continue
            key = (b, int(rec.row[i]), a)
            data[key] = features, x, int(rec.mark[i]), int(donor.row[j])
            h = rec.before(donor.t[j] + shift * 10, 0)
            if h >= 0:
                earlier[key] = (b, int(rec.row[h]), a)
    assert sum(screen.values()) + len(data) == sum(len(tags[b].t) for b in members)
    if offset == 0:
        assert data == parent["trials"](tags, members, 300)
    print("screen", members, offset, dict(screen), "eligible", len(data))
    return data, earlier


def forecasts(data, train):
    fit = parent["fit"]
    columns = np.array([v[0] for v in data.values()])
    x = np.array([v[1] for v in data.values()])
    y = np.array([v[2] for v in data.values()])
    active = np.any(columns[:, 5:7], axis=1)
    h = fit(train, data, 8, 2)
    c = fit(train, data, 17, 2)
    q = parent["logistic"](fit(train, data, 17, 1))
    delta = BETA * (x - q)
    logits = np.column_stack((h, c, c + delta, c + active * delta, c + (~active) * delta))
    losses = np.logaddexp(0, (1 - 2 * y[:, None]) * logits)
    return {key: (logits[i], losses[i], q[i], active[i]) for i, key in enumerate(data)}


def report(group, offset, data, earlier, forecasts, keys, writer):
    all_loss, active_loss, quiet_loss, placebo = [], [], [], []
    cells, misses = Counter(), np.zeros(len(MODELS), dtype=int)
    supported = True
    for key in sorted(keys):
        b, br, a = key
        _, x, y, ar = data[key]
        logits, loss, q, active = forecasts[key]
        flags = (logits >= 0) != y
        misses += flags
        all_loss.append(loss)
        (active_loss if active else quiet_loss).append(loss)
        cells[int(active), x, y] += 1
        matched = earlier.get(key)
        pre_fields = [""] * 5
        if matched in data:
            pre_logits, _, pre_q, pre_active = forecasts[matched]
            pre_y = data[matched][2]
            delta = BETA * (x - pre_q)
            base = pre_logits[1]
            old = np.logaddexp(0, (1 - 2 * pre_y) *
                               np.array([base + delta, base + pre_active * delta]))
            placebo.append((loss[2] - loss[3], old[0] - old[1]))
            pre_fields = [matched[1], pre_y, int(pre_active), base, pre_q]
        writer.writerow([group, offset, a, ar, b, br, x, y, int(active), q, *logits,
                         *map(int, flags), *pre_fields])
    mean = np.mean(all_loss, axis=0)
    print("group", group, offset, "common", len(keys), "loss", *mean, "misses", *misses)
    print("cells active/X/Y", sorted(cells.items()))
    for state, errors in enumerate((quiet_loss, active_loss)):
        counts = [sum(n for cell, n in cells.items() if cell[0] == state and cell[j] == k)
                  for j in (1, 2) for k in (0, 1)]
        supported &= min(counts) >= 10
        if errors:
            print("state", state, "X0/X1/Y0/Y1", *counts, "loss", *np.mean(errors, axis=0))
    pre = np.mean(placebo, axis=0) if placebo else (float("nan"),) * 2
    print("paired placebo/omitted/forward/earlier", len(placebo), len(keys) - len(placebo), *pre)
    return mean, bool(supported), len(placebo) >= 20 and pre[0] > pre[1]


def main(directory, output):
    tags = parent["source"]["read"](directory, False)
    train = {k: v for members in parent["EARLY"].values()
             for k, v in parent["trials"](tags, members, 300).items()}
    print("training pairs/targets", len(train), len({k[:2] for k in train}), "models", *MODELS)
    results = []
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["group", "offset", "a", "a_row", "b", "b_row", "x", "y", "active",
                         "q", *["logit_" + model for model in MODELS],
                         *["miss_" + model for model in MODELS],
                         "pre_row", "pre_y", "pre_active", "pre_C", "pre_q"])
        for group, members in parent["LATE"].items():
            views = [opportunities(tags, members, offset) for offset in SHIFTS]
            common = set.intersection(*(set(data) for data, _ in views))
            print("shift-specific exclusions", group, *[len(data) - len(common) for data, _ in views])
            nominal = views[1][0]
            print("nominal before shift intersection", group, len(nominal),
                  sum(row[2] for row in nominal.values()))
            results.append([report(group, offset, data, earlier, forecasts(data, train), common, writer)
                            for offset, (data, earlier) in zip(SHIFTS, views)])
    nominal = np.array([group[1][0] for group in results])
    gain = nominal[:, [1, 2]] - nominal[:, 3, None]
    support = [group[1][1] for group in results]
    placebo = [group[1][2] for group in results]
    print("equal deployment loss", *nominal.mean(0))
    print("saving vs C/uniform", *gain.mean(0), "support", support, "placebo", placebo)
    omitted = [(gain.sum(0) - row) / (len(gain) - 1) for row in gain]
    print("omit deployments", omitted)
    resamples = list(itertools.product(range(len(gain)), repeat=len(gain)))
    print("deployment resample 95% C/uniform", np.quantile(gain[resamples, :].mean(1), [.025, .975], axis=0))
    clock_losses = np.array([[group[s][0] for group, s in zip(results, setting)]
                             for setting in itertools.product(range(len(SHIFTS)), repeat=len(results))])
    clock_gains = (clock_losses[:, :, [1, 2]] - clock_losses[:, :, 3, None]).mean(1)
    print("clock stress min/max C/uniform", clock_gains.min(0), clock_gains.max(0))
    if not support[0] or sum(support) < 3:
        verdict = "inconclusive: insufficient support"
    elif np.any(gain.mean(0) <= 0):
        verdict = "retire"
    elif (np.all(gain.mean(0) >= .001) and nominal[:, 3].mean() < nominal[:, [0, 4]].mean(0).min()
          and gain[0, 1] > 0 and all(row[1] > 0 for row in omitted)
          and np.all(clock_gains > 0) and sum(placebo) >= 3):
        verdict = "exploratory lead"
    else:
        verdict = "inconclusive: missed candidate criteria"
    print("verdict", verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", required=True, type=Path)
    args = parser.parse_args()
    main(args.data, args.rows)
