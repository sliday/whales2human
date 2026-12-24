"""Post hoc conservative exclusion of candidate clocks touching the #1927 fault list."""

import argparse
import csv
import json
from pathlib import Path
import sys
import numpy as np
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from clock import predict, paired, groups
from cohorts import checked


def check(root, names, ticks, ticks_per_s, dates, y, x, trailing):
    sha = "0b0c6ab2e719f3957e5e0a24b25b65e72a3348939e396ac2d912b62111963585"
    f = checked(root / "faults.csv", sha)
    with f.open() as h:
        spans = list(csv.DictReader(h))
    broad = np.zeros(len(y), bool)
    exact = broad.copy()
    for span in spans:
        k = "sw" + span["tag"][-4:]
        a, b = [round(float(span[z]) * 1000) for z in ("start_s", "end_s")]
        t = ticks * 1000 // ticks_per_s
        broad |= (names == k) & (t >= a) & (t - 16000 <= b)
        step = 80 if k in ("sw133b", "sw134a") else 100
        for lag in [1500, 3500, 11500, 300, 15300]:
            sample = ((t - lag - 1) // step) * step
            exact |= (names == k) & (sample >= a) & (sample <= b)
    tab = {}
    for title, exclude in (
        ("full", np.zeros_like(exact)),
        ("intersect", broad),
        ("sample", exact),
    ):
        use = ~exclude
        fold = groups(dates[use])
        p = predict(x[use, :-trailing], y[use], fold)
        q = predict(x[use], y[use], fold)
        r = paired(y[use], dates[use], p, q, np.zeros_like(p))
        tab[title] = dict(
            points=int(exclude.sum()),
            events_lost=int(y[exclude].sum()),
            tags=dict(Counter(names[exclude])),
            brier=r["brier"],
            equal_brier=r["equal_brier"],
            nats=r["nats"],
        )
    return tab


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("root", type=Path)
    cli.add_argument("out", type=Path)
    cli.add_argument("--earlier", type=Path)
    args = cli.parse_args()
    a = np.load(args.out / "clock-private.npz")
    x = np.c_[a["train"][:, :-2], a["sensor"], a["train"][:, -2:]]
    result = {
        "200ms": check(
            args.root, a["prior_tags"], a["prior_ticks"], 5, a["days"], a["y"], x, 1
        )
    }
    if args.earlier:
        b = np.load(args.earlier / "private-grid.npz")
        with (args.earlier / "grid-forecasts.csv").open() as f:
            ix = list(csv.DictReader(f))
        assert np.array_equal(b["y"], [int(v["y"]) for v in ix])
        result["500ms"] = check(
            args.root,
            np.array([r["tag"] for r in ix]),
            np.array([int(r["half_tick"]) for r in ix]),
            2,
            b["dates"],
            b["y"],
            b["x"],
            2,
        )
    print(result)
    filename = "previous-pressure.json" if args.earlier else "pressure.json"
    (args.out / filename).write_text(
        json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
