"""T-2475. Test #1153 on a fixed pressure grid through breaks in marking."""

import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from click_brake import history, window
from pace_transfer import BIN, BLOCK, PAIRS, S, read, ridge, shared

DAYS = {
    "sw14_119": "ab",
    "sw15_061": "bc",
    "sw15_078": "ab",
    "sw15_090": "ab",
    "sw15_091": "ab",
}
GROUP = np.array([1, 2, 3, 4, 4])
LABELS = HERE / "behaviour-labels"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
STEP = S // 10


def sensors(folder):
    path = LABELS / "deployments.csv"
    assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == WEAR
    with path.open(encoding="utf8") as f:
        wear = {
            r["tag"]: (int(r["on_whale_s"]) + 30, int(r["off_whale_s"]) - 30)
            for r in csv.DictReader(f)
        }
    pins = {
        file: h
        for h, file in map(
            str.split, (LABELS / "inputs.sha256").read_text().splitlines()
        )
    }
    out = {}
    for day, letters in DAYS.items():
        for letter in letters:
            tag = day + letter
            p = Path(folder) / f"{tag}prh10.mat"
            with p.open("rb") as f:
                assert hashlib.file_digest(f, "sha256").hexdigest() == pins[p.name]
            d = loadmat(p, variable_names=["p", "fs"], squeeze_me=True)
            assert d["fs"] == 10 and d["p"].ndim == 1
            out[tag] = (*wear[tag], d["p"])
    return out


def depths(tag, sensor, start, end):
    on, off, p = sensor
    if tag == "sw15_091a":
        if start > 644323 * S // 100:
            start -= 1123 * S // 100
            end -= 1123 * S // 100
        elif end >= 6432 * S:
            return None
    edges = np.arange(start, end + 1, 5 * S, dtype=np.int64)
    # Half-open sampling, also for boundaries between frames.
    ix = (edges[:, None] + STEP - 1) // STEP + np.arange(-5, 0)
    if (
        ix.min() < on * 10
        or end > off * S
        or ix.max() >= len(p)
        or not np.isfinite(p[ix]).all()
    ):
        return None
    return np.median(p[ix], axis=1)


def bend(z):
    return abs(z[1::2] - (z[:-1:2] + z[2::2]) / 2)


def cases(data, records, shift=0, strict=False):
    rows = []
    for day_id, (day, letters) in enumerate(DAYS.items()):
        cs = PAIRS[day][letters]
        tags = [day + c for c in letters]
        offsets = [0, cs * (S // 100) + shift * S]
        streams = [(data[k][0] + off, *data[k][1:]) for k, off in zip(tags, offsets)]
        counts = Counter()
        for t in range(0, int(min(s[0][-1] for s in streams)) + 1, BLOCK):
            stop = t + 3 * BIN
            past = [history(s, t) for s in streams]
            if None in past:
                counts["history"] += 2
                continue
            peak, n = shared(past[0][1], past[1][1])
            if (peak >= 4 and 5 * peak >= n) or (
                strict and peak >= 3 and 10 * peak >= n
            ):
                counts["shared"] += 2
                continue
            zz = [
                depths(k, records[k], t - off, stop - off)
                for k, off in zip(tags, offsets)
            ]
            if any(z is None for z in zz):
                counts["pressure"] += 2
                continue
            for i, (h, z, s) in enumerate(zip(past, zz, streams)):
                if shift == 0 and not strict:
                    limit = s[0].searchsorted(stop)
                    cut = history(tuple(x[:limit] for x in s), t)
                    assert all(np.array_equal(x, y) for x, y in zip(h, cut))
                    k, off = tags[i], offsets[i]
                    on, until, p = records[k]
                    native = (
                        stop
                        - off
                        - (
                            1123 * S // 100
                            if k == "sw15_091a" and stop > 644323 * S // 100
                            else 0
                        )
                    )
                    p = p[: (native + STEP - 1) // STEP]
                    assert np.array_equal(
                        z, depths(k, (on, until, p), t - off, stop - off)
                    )
                h[0][:, :3] = np.column_stack(
                    (z[2::2], np.diff(z[::2]) / 10, np.log1p(bend(z)))
                )
            for j, k in enumerate(tags):
                x, y = past[1 - j][0], past[j][0]
                features = np.r_[y.ravel(), x[:, :6].ravel(), x[0, 6]]
                future = depths(
                    k, records[k], stop - offsets[j], stop + BIN - offsets[j]
                )
                if future is None:
                    counts["lost"] += 1
                    continue
                assert future[0] == zz[j][-1]
                regular = window(streams[j], stop) is not None
                rows.append((day_id, j, features, x[1, 6], bend(future)[0], regular))
                counts["scored"] += 1
        print(day, dict(counts), "total", counts.total())
    return tuple(np.array(x) for x in zip(*rows))


def report(loss):
    b, ctx, added, _ = loss
    return (
        " ".join(f"{x:.8f}" for x in loss)
        + f" gain (%) {100 * (1 - added / b):.5f} {100 * (1 - added / ctx):.5f}"
    )


def evaluate(label, rows):
    d, j, x, c, metres, regular = rows
    y = np.log1p(metres)
    groups = GROUP[d]
    pred = np.zeros((len(y), 4))
    high = np.zeros(len(y), bool)
    for g in np.unique(GROUP):
        train = groups != g
        test = ~train
        base = ridge(x, y, train)
        pred[test, 0] = ridge(x[:, :21], y, train)
        pred[test, 1:] = base[:, None]
        high[test] = c[test] >= np.median(c[train])
        aug = np.column_stack((x, c))
        estimate = ridge(aug, y, train)
        aug[test, -1] += c[train].std()
        slope = (ridge(aug, y, train) - estimate)[0]
        print("group", g, "train", train.sum(), "slope", round(slope, 8))
        if slope > 0:
            pred[test, 2] = estimate
            for day in np.unique(d[test]):
                for side in (0, 1):
                    q = (d == day) & (j == side)
                    aug[q, -1] = np.roll(c[q], 1)
            pred[test, 3] = ridge(aug, y, train)
    loss = (pred - y[:, None]) ** 2
    dates = []
    for day, name in enumerate(DAYS):
        part = [loss[(d == day) & (j == side)] for side in (0, 1)]
        if min(map(len, part)) == 0 or sum(map(len, part)) < 40:
            print("incomplete support", name)
        dates.append(np.mean([a.mean(0) for a in part], axis=0))
        print(name, *map(len, part), report(dates[-1]))
    means = np.array(
        [np.mean(np.array(dates)[GROUP == g], axis=0) for g in np.unique(GROUP)]
    )
    change = loss[:, 2] - loss[:, 1]
    print(
        label,
        len(y),
        report(means.mean(0)),
        "help hurt same",
        sum(change < 0),
        sum(change > 0),
        sum(change == 0),
    )
    if label == "primary":
        print(
            "mean raw change on helped, hurt",
            change[change < 0].mean(),
            change[change > 0].mean(),
        )
        for i in range(4):
            print("without", i + 1, report(np.delete(means, i, axis=0).mean(0)))
        for day, name in enumerate((*DAYS, "pooled")):
            for keep in (True, False):
                mask = (regular == keep) & ((day == len(DAYS)) | (d == day))
                if mask.any():
                    print(
                        name,
                        "regular",
                        keep,
                        "low high",
                        sum(~high[mask]),
                        sum(high[mask]),
                        "m",
                        round(metres[mask].mean(), 6),
                        report(loss[mask].mean(0)),
                    )
                else:
                    print(name, "regular", keep, "none")


if __name__ == "__main__":
    table, folder = sys.argv[1:]
    data = read(Path(table))
    records = sensors(folder)
    print("MSE: B, context, cue, rotated. Gain against B and context.")
    for label, shift, strict in (
        ("primary", 0, False),
        ("earlier", -2, False),
        ("later", 2, False),
        ("strict", 0, True),
    ):
        evaluate(label, cases(data, records, shift, strict))
