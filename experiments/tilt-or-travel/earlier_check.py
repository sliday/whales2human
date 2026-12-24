"""Recount the three reverse-prediction panels using the backward rise check."""
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rise_check import episodes, read_calls, refit

TRAIN = ["14_114b", "15_061b", "15_078a", "15_085a", "15_090a"]
PANELS = {"A": ["14_106b", "14_119b", "16_133a"],
          "B": ["15_078c", "15_090b", "15_091b", "15_100a"],
          "C": ["16_133b"]}
STOPS = {"14_106b": 32145, "14_119b": 31590, "15_090b": 32455}


def report(panel, samples):
    training = [d for d in TRAIN if panel != "B" or d not in ("15_078a", "15_090a")]
    test = PANELS[panel]
    all_rows = [(d, *row) for d in training+test for row in samples[d]]
    days, ids, x, y = zip(*all_rows)
    x, y = np.array(x), np.array(y)
    fit = np.isin(days, training)
    base, _ = refit(x[:, :-1], y, fit)
    signed, slope = refit(x, y, fit)
    pred = np.maximum(0, np.column_stack([base, signed]))
    print("panel", panel, "train", fit.sum(), "test", (~fit).sum(), "slope", slope)
    errors = []
    for day in test:
        sel = np.array(days) == day
        if not sel.any():
            continue
        for i in np.flatnonzero(sel):
            print("case", day, ids[i], *(f"{v:.8f}" for v in (y[i], *pred[i])))
        mae = np.abs(pred[sel]-y[sel, None]).mean(axis=0)
        print("MAE", day, *mae)
        errors.append(mae)
    if errors:
        print("equal-date MAE", panel, *np.mean(errors, axis=0))
    else:
        print("No scored dates", panel)


if __name__ == "__main__":
    s01, folder, s19 = map(Path, sys.argv[1:])
    roster = TRAIN + sum(PANELS.values(), [])
    calls = list(read_calls(s01, False, {d[3:] for d in roster if not d.startswith("16_")}))
    calls.extend(read_calls(s19, True, {"133a", "133b"}))
    samples = {}
    for day in roster:
        samples[day] = list(episodes(day, calls, folder, np.inf, details=False,
                                     stop_seconds=STOPS.get(day, np.inf)))
        print("date", day, len(samples[day]))
    for label in PANELS:
        report(label, samples)
