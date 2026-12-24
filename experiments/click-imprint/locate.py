"""Recover the listed clock for a single train and for a whole deployment."""

import csv
import hashlib
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import order  # noqa: E402
from score import reversed_gaps, source, template, unit, vector  # noqa: E402

GRID = np.arange(-170, 171)
ZERO = 170


def profiles(data, fs, early, late):
    d = np.diff(data.astype(float), 2, axis=0)
    w = template(np.stack([vector(d, t, fs) for t in early]))
    # Each row starts at d[i-3], the first of five differences centered around i.
    windows = np.lib.stride_tricks.sliding_window_view(d, (5, 3)).reshape(-1, 15)

    def scan(marks, grid):
        at = (marks + grid[:, None] / 10) * fs
        i = np.floor(at).astype(int)
        assert i.min() >= 3 and i.max() - 2 < len(windows)
        f = (at - i)[..., None]
        x = windows[i - 3] * (1 - f) + windows[i - 2] * f
        return unit(x).mean(axis=1)

    def features(blocks, grid):
        return np.array([[scan(t, grid), scan(reversed_gaps(t), grid)] for t in blocks])

    test = features(late, GRID)
    rows = test @ w
    # Each hypothesis uses its own comparison with placements 17 s to either side.
    train = features(early, np.arange(-340, 341))
    mean = test.mean(axis=0)
    blind = np.empty((2, len(GRID)))
    for j in range(2):
        for i in range(len(GRID)):
            control = train[:, j][:, i + np.array([170, 0, 340])]
            blind[j, i] = mean[j, i] @ template(control)
    assert np.isfinite(rows).all() and np.isfinite(blind).all()
    np.testing.assert_allclose(
        blind[0, ZERO], rows[:, 0, ZERO].mean(), rtol=1e-9, atol=1e-10
    )
    return rows, blind


def rank(values):
    return (values >= values[..., ZERO, None]).sum(axis=-1)


def describe(rows):
    ranks = rank(rows)
    hits = ranks == 1
    close = abs(GRID) <= 1
    near = rows[..., close].max(-1) > rows[..., ~close].max(-1)
    ties = (rows == rows.max(-1, keepdims=True)).sum(-1) > 1
    first = []
    for j in range(2):
        missed = np.flatnonzero(~hits[:, j])
        first.append(
            (int(missed[0] + 1), int(GRID[rows[missed[0], j].argmax()]))
            if len(missed)
            else None
        )
    joint = rows.mean(axis=0)
    votes = rows[:, 0, ZERO] - rows[:, 1, ZERO]
    print(
        "n",
        len(rows),
        "exact",
        hits.sum(0),
        "near",
        near.sum(0),
        "ties",
        ties.sum(0),
        "median rank",
        np.median(ranks, 0),
        "first miss",
        first,
        "pooled k",
        GRID[joint.argmax(-1)],
        "rank",
        rank(joint),
    )
    return (
        np.r_[hits.sum(0), near.sum(0)],
        rank(joint) == 1,
        np.sum(0.5 + 0.5 * np.sign(votes)),
    )


def main(table, folder):
    assert __debug__
    order.check(Path(table), source.edge.SHA256)
    wear = source.LABELS / "deployments.csv"
    assert (
        hashlib.sha256(wear.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        == source.WEAR
    )
    with wear.open() as f:
        bounds = {
            r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in csv.DictReader(f)
        }
    pins = {
        name: h
        for h, name in map(
            str.split, (source.LABELS / "inputs.sha256").read_text().splitlines()
        )
    }
    aliases = {
        tag: tag + "d" if tag == "sw16_134a" else tag
        for day in order.DAYS
        for tag in day
    }
    clicks = source.next_click.read(table, aliases.values())
    totals, shared, parent, dates, complete = [], [], [], [], []
    refit, refit_dates = [], []
    n = 0
    print("Columns within each sensor: original, reversed. k in tenths of a second.")
    for day in order.DAYS:
        rates = []
        for tag in day:
            fs, ext = (12.5, 13) if tag == "sw16_134a" else (10, 10)
            path = Path(folder) / f"{tag}prh{ext}.mat"
            order.check(path, pins[path.name])
            raw = loadmat(path, variable_names=["A", "M", "fs"], squeeze_me=True)
            assert raw["fs"] == fs and raw["A"].shape == raw["M"].shape
            early, late = order.blocks(clicks[aliases[tag]], *bounds[tag])
            if min(len(early), len(late)) < 20:
                raise ValueError("Insufficient blocks for " + tag)
            summary, models = [], []
            for sensor in ("A", "M"):
                rows, blind = profiles(raw[sensor], fs, early, late)
                print(tag, sensor, end=" ")
                summary.append(describe(rows))
                close = abs(GRID) <= 1
                near = blind[:, close].max(1) > blind[:, ~close].max(1)
                print(
                    tag,
                    sensor,
                    "refit k",
                    GRID[blind.argmax(-1)],
                    "rank",
                    rank(blind),
                    "near",
                    near,
                )
                models.append(np.r_[rank(blind) == 1, near])
            refit.append(models)
            counts, success, votes = map(np.array, zip(*summary))
            totals.append(counts)
            shared.append(success)
            parent.append(votes)
            n += len(late)
            rates.append(counts / len(late))
        complete.append(np.all(shared[-len(day) :], axis=0))
        refit_dates.append(np.all(refit[-len(day) :], axis=0))
        dates.append(np.mean(rates, axis=0))
        print(day[0][:-1], dates[-1].ravel())
    assert n == 2445 and len(shared) == 12
    print("A then M, exact then near, original then reversed")
    x = np.array(dates)
    print("pooled", np.sum(totals, 0), "of", n, "two-choice", np.sum(parent, 0))
    print("equal date", x.mean(0))
    print("May together", np.vstack([x[:-2], x[-2:].mean(0, keepdims=True)]).mean(0))
    print(
        "shared offset tags", np.sum(shared, 0), "complete dates", np.sum(complete, 0)
    )
    print("refit tags", np.sum(refit, 0), "complete dates", np.sum(refit_dates, 0))
    diff = x[:, :, 0] - x[:, :, 1]
    flips = np.array(
        [
            np.mean(diff * np.array(signs)[:, None], axis=0)
            for signs in product((-1, 1), repeat=9)
        ]
    )
    print("positive dates", np.sum(diff > 0, 0), "flips", np.sum(flips >= flips[-1], 0))
    print("omit each day, A then M then exact differences")
    print((np.sum(x, axis=0) - x).reshape(9, -1) / 8)
    print((diff.sum(0) - diff) / 8)


if __name__ == "__main__":
    np.set_printoptions(precision=6, linewidth=180)
    main(*sys.argv[1:])
