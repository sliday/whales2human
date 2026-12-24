"""Transfer to alternate views. Run only after preserving next-plan.md and plan.md."""

from collections import Counter
from pathlib import Path
import sys

import numpy as np
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import MAIN, read, panel
from run import eligible, fit, weights, rotations, describe


def transfer(train, test):
    # Score every alternate tag on a different-day fit. No alignment or pooling of clocks.
    predictions = np.full((len(test), 4), np.nan)
    shifted = np.empty((len(test), 999))
    moves = rotations(test, 999)[1:]
    for tag in sorted({a["tag"] for a in test}):
        ix = [i for i, a in enumerate(test) if a["tag"] == tag]
        rows = [a for a in train if eligible(a, test[ix[0]])]
        y = np.array([a["any"] for a in rows])
        if len(set(y)) != 2:
            print("no fit", tag, test[ix[0]]["day"])
            continue
        w = weights(rows)
        predictions[ix, 0] = logit((w @ y + 0.5) / (len(y) + 1))
        for j, kind in enumerate(("T", "R", "M"), 1):
            model = fit(np.asarray([a[kind] for a in rows], float), y, w)
            z = np.asarray([a[kind] for a in test], float)
            predictions[ix, j] = model(z[ix])
            if kind == "M":
                # Each column permutes only this receiver's estimates under its frozen training fit.
                shifted[ix, :] = predictions[moves[:, ix], j].T
    ok = np.isfinite(predictions[:, 0])
    kept = [a for a, b in zip(test, ok) if b]
    if not kept:
        return
    pred = predictions[ok]
    y = np.array([a["any"] for a in kept])[:, None]
    loss = np.logaddexp(0, (1 - 2 * y) * pred)
    w = weights(kept) / len(kept)
    print("tag counts", Counter(a["tag"] for a in kept))
    print("K T R M log loss", w @ loss, "Brier", w @ (expit(pred) - y) ** 2)
    for d in sorted({a["day"] for a in kept}):
        ix = [i for i, a in enumerate(kept) if a["day"] == d]
        print(
            d,
            len(ix),
            int(y[ix].sum()),
            "LL",
            loss[ix].mean(0),
            "Brier",
            ((expit(pred[ix]) - y[ix]) ** 2).mean(0),
        )
    gain = loss[:, 0] - loss[:, 3]
    if len({a["day"] for a in kept}) >= 2:
        describe(kept, gain)
    null = w @ np.logaddexp(0, shifted[ok] * (1 - 2 * y))
    print("rotations beaten", sum(null > w @ loss[:, 3] + 1e-10), len(null))
    # Inspect the largest reversal after scoring, preserving the original forecasts.
    for shallow in [True, False]:
        ix = [
            i for i, r in enumerate(kept) if r["tag"] == "106b" and bool(r["M"][-1]) == shallow
        ]
        print("106b shallow", shallow, len(ix), int(y[ix].sum()), loss[ix].mean(axis=0))
    # Post hoc check. Convolve the finite lists of weighted tag losses.
    exact = np.zeros(1)
    for tag in sorted({a["tag"] for a in kept}):
        ix = [i for i, a in enumerate(kept) if a["tag"] == tag]
        costs = [
            w[ix] @ np.logaddexp(0, np.roll(pred[ix, 3], j) * (1 - 2 * y[ix, 0]))
            for j in range(len(ix))
        ]
        exact = np.add.outer(exact, costs).ravel()
    diff = exact - w @ loss[:, 3]
    print("all shifts, worse, tied", len(diff), sum(diff > 1e-10), sum(abs(diff) <= 1e-10))
    deep = [i for i, a in enumerate(kept) if not a["M"][-1]]
    if deep:
        print(
            "already shallow excluded",
            len(deep),
            weights([kept[i] for i in deep]) @ gain[deep] / len(deep),
        )
    else:
        print("no test cases at or below 2 m depth")


if __name__ == "__main__":
    streams, bad = read(*map(Path, sys.argv[1:]))
    main = panel(streams, bad, MAIN)
    alternatives = panel(streams, bad, set(streams) - set(MAIN))
    transfer(main, alternatives)
