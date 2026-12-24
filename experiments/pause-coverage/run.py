"""Archived forecasts, with no scores from the additional transfer test."""

import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import EARLY, LATE, MAIN, S, panel, read


def weights(rows):
    n = Counter(r["day"] for r in rows)
    return np.array([len(rows) / (len(n) * n[r["day"]]) for r in rows])


def eligible(a, b):
    return abs((a["day"] - b["day"]).days) > 1 and (
        a["wearer"] == "9999" or a["wearer"] != b["wearer"]
    )


def fit(x, y, w):
    """Return a fitted predictor on the logit scale. Learn location and spread only from x."""
    m = w @ x / w.sum()
    scale = np.sqrt(w @ ((x - m) ** 2) / w.sum())
    scale[scale < 1e-8] = 1

    def matrix(v):
        return np.column_stack([np.ones(len(v)), (v - m) / scale])

    z = matrix(x)
    penalty = np.diag([0.0] + [5.0] * x.shape[1])
    b = np.zeros(z.shape[1])
    b[0] = logit((w @ y + 0.5) / (w.sum() + 1))

    def value(a):
        return w @ np.logaddexp(0, (1 - 2 * y) * (z @ a)) + 0.5 * a @ penalty @ a

    if np.ptp(y):
        for _ in range(80):
            prob = expit(z @ b)
            gradient = z.T @ (w * (prob - y)) + penalty @ b
            if np.max(abs(gradient)) < 1e-8:
                break
            hessian = z.T @ ((w * prob * (1 - prob))[:, None] * z) + penalty
            step = np.linalg.solve(hessian, gradient)
            last = value(b)
            while value(b - step) > last + 1e-11:
                step /= 2
            b -= step
        else:
            raise ArithmeticError("Logistic fit did not converge")
    return lambda v: matrix(v) @ b


def rotations(rows, n):
    rng = np.random.default_rng(1268)
    out = np.tile(np.arange(len(rows)), (n + 1, 1))
    tags = sorted({r["tag"] for r in rows})
    groups = [[i for i, r in enumerate(rows) if r["tag"] == k] for k in tags]
    for column in out[1:]:
        for ids in groups:
            column[ids] = np.roll(ids, rng.integers(len(ids)))
    return out


def offset(h, y, w, train, test):
    mean = w @ train / w.sum()
    x = train - mean
    beta = np.zeros(train.shape[1])
    for _ in range(50):
        p = expit(h[:, None] + x * beta)
        step = (w @ ((p - y[:, None]) * x) + 5 * beta) / (w @ (p * (1 - p) * x * x) + 5)
        beta -= step
        if max(abs(step)) < 1e-12:
            return beta, beta * (test - mean)
    raise ArithmeticError("Offset fit did not converge")


def describe(rows, delta):
    days = sorted({a["day"] for a in rows})
    scores = np.array(
        [np.mean([g for a, g in zip(rows, delta) if a["day"] == d]) for d in days]
    )
    draws = np.random.default_rng(1268).choice(scores, (9999, len(days))).mean(1)
    retained = (scores.sum() - scores) / (len(scores) - 1)
    by_id = []
    for identity in {a["wearer"] for a in rows} - {"9999"}:
        ids = [i for i, a in enumerate(rows) if a["wearer"] != identity]
        if ids:
            by_id.append(weights([rows[i] for i in ids]) @ delta[ids] / len(ids))
    print(
        "  gain / positive dates",
        round(scores.mean(), 8),
        sum(scores > 0),
        len(scores),
        "resampled",
        np.quantile(draws, [0.025, 0.975]).round(7),
        "drop date",
        np.round([min(retained), max(retained)], 7),
        "drop wearer",
        np.round([min(by_id), max(by_id)], 7) if by_id else "NA",
    )


def score(rows, target, label, forward=False, n=0):
    """Test the overlap update on both roles, or pressure versus constant on any listing."""
    both = target == "both"
    cols = ["K", "C", "H", "J"] if both else ["K", "T", "R", "M"]
    y = np.array([r[target] for r in rows])
    designs = {k: np.array([r[k] for r in rows], float) for k in ("M", "R", "T", "H")}
    designs["C"] = designs["H"][:, :12]
    moves = rotations(rows, n)
    q = np.array([r["q"] for r in rows])[moves].T
    pred = np.full((len(y), 4), np.nan)
    shuffled = np.zeros((len(y), n))
    slopes = []
    for tag in sorted({r["tag"] for r in rows}):
        if forward and tag not in LATE:
            continue
        te = [i for i, r in enumerate(rows) if r["tag"] == tag]
        tr = [
            i
            for i, r in enumerate(rows)
            if eligible(r, rows[te[0]]) and (not forward or r["tag"] in EARLY)
        ]
        w = weights([rows[i] for i in tr])
        pred[te, 0] = logit((w @ y[tr] + 0.5) / (w.sum() + 1))
        for c, name in enumerate(cols[1:3] if both else cols[1:], 1):
            x = designs[name]
            model = fit(x[tr], y[tr], w)
            pred[te, c] = model(x[te])
            if name == "H":
                beta, add = offset(model(x[tr]), y[tr], w, q[tr], q[te])
                slopes.append(beta[0])
                pred[te, 3] = pred[te, 2] + add[:, 0]
                shuffled[te] = pred[te, 2][:, None] + add[:, 1:]
            if name == "M":
                for j, ix in enumerate(moves[1:]):
                    shuffled[te, j] = fit(x[ix[tr]], y[tr], w)(x[ix[te]])
    ok = np.isfinite(pred[:, 0])
    kept = [a for i, a in enumerate(rows) if ok[i]]
    w = weights(kept) / len(kept)
    pred, y = pred[ok], y[ok, None]
    loss = np.logaddexp(0, pred * (1 - 2 * y))
    print(
        label,
        target,
        "n hits",
        len(y),
        sum(y[:, 0]),
        " ".join(cols),
        "LL",
        (w @ loss).round(8),
        "Brier",
        (w @ (expit(pred) - y) ** 2).round(8),
    )
    if both:
        print("  beta", np.round([min(slopes), max(slopes)], 7))
    ref = 2 if both else 0
    describe(kept, loss[:, ref] - loss[:, 3])
    if n:
        null = np.logaddexp(0, shuffled[ok] * (1 - 2 * y))
        errors = w @ null
        print("  rotations beaten", sum(errors > w @ loss[:, 3] + 1e-10), "of", n)
        print(
            "  pooled rotations beaten", sum(null.mean(0) > loss[:, 3].mean() + 1e-10), "of", n
        )
    if label == "all":
        for day in sorted({a["day"] for a in kept}):
            at = [i for i, a in enumerate(kept) if a["day"] == day]
            print(day, len(at), sum(y[at, 0]), loss[at].mean(0).round(7))
    return loss


def pooled(rows, target, label, loss):
    # Same predictions. Only how much each test window counts changes.
    ref = 2 if target == "both" else 0
    delta = loss[:, ref] - loss[:, 3]
    days = np.array([r["day"] for r in rows])
    print(
        label,
        target,
        "pooled",
        len(rows),
        loss.mean(0).round(8),
        "gain",
        round(delta.mean(), 8),
    )
    if label == "all":
        deleted = [delta[days != d].mean() for d in sorted(set(days))]
        print("  pooled omit test date, fixed fits", np.round([min(deleted), max(deleted)], 8))


def run(rows):
    print(
        "overlap,mask (0 none, 1 others, 2 wearer, 3 both)",
        sorted(Counter((r["q"], r["mask"]) for r in rows).items()),
    )
    print(
        "depth,mask",
        sorted(
            Counter(
                ("shallow" if r["M"][-1] else "approach" if r["R"][0] else "other", r["mask"])
                for r in rows
            ).items()
        ),
    )
    greedy, last = [], {}
    largest = Counter(a["day"] for a in rows).most_common(1)[0][0]
    for r in rows:
        if r["t"] >= last.get(r["tag"], -(10**14)) + 55 * S:
            greedy.append(r)
            last[r["tag"]] = r["t"]
    counts = Counter(a["day"] for a in rows)
    print("windows per day", sorted((str(day), n) for day, n in counts.items()))
    large = [a for a in rows if counts[a["day"]] > 3]
    keep = np.array([counts[r["day"]] > 3 for r in rows])
    without = [a for a in rows if a["day"] != largest]
    for target in ("both", "any"):
        full = score(rows, target, "all", n=999)
        pooled(rows, target, "all", full)
        pooled(large, target, "omit small test dates only", full[keep])
        score(rows, target, "later", forward=True)
        score(greedy, target, "disjoint")
        for name, sample in [("omit largest", without), ("omit small dates", large)]:
            pooled(sample, target, name, score(sample, target, name))
        score([a for a in rows if a["deep"]], target, "whole span >=2m")
        score([a for a in rows if a["strict"]], target, "strict attachment")


if __name__ == "__main__":
    run(panel(*read(*map(Path, sys.argv[1:])), MAIN))
