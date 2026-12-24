"""T-2648. Can the same tag distinguish the original and reversed gaps?"""

import csv
import hashlib
import sys
from itertools import product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import reversed_gaps, source, template, vector

DAYS = (
    ("sw14_106a", "sw14_106b"),
    ("sw14_114a", "sw14_114b"),
    ("sw15_085a",),
    ("sw15_097a",),
    ("sw15_100a", "sw15_100b"),
    ("sw16_103a",),
    ("sw16_115b",),
    ("sw16_133a",),
    ("sw16_134a",),
)


def blocks(t, on, off):
    early, late = [], []
    mid = (on + off) / 2
    remainder = wear = buffer = 0
    g = np.diff(t)
    for run in np.split(t, np.flatnonzero((g < 0.25) | (g > 1.5)) + 1):
        n, r = divmod(len(run), 48)
        remainder += r
        for x in run[: 48 * n].reshape(n, 48):
            if x[0] < on + 48 or x[-1] > off - 48:
                wear += 1
            elif x[-1] < mid - 60:
                early.append(x)
            elif x[0] > mid + 60:
                late.append(x)
            else:
                buffer += 1
    assert len(t) == remainder + 48 * (wear + buffer + len(early) + len(late))
    print(
        "marks/remainder/wear/buffer/train/test",
        len(t),
        remainder,
        wear,
        buffer,
        len(early),
        len(late),
    )
    return early, late


def adjacent(t):
    decoy = t.copy()
    decoy[1:46:2] = t[:46:2] + t[2:48:2] - t[1:46:2]
    return decoy


def compare(data, rate, early, late, alternative=reversed_gaps):
    d = np.diff(data.astype(float), 2, axis=0)
    w = template(np.stack([vector(d, t, rate) for t in early]))
    votes = []
    for t in late:
        decoy = alternative(t)
        diff = vector(d, t, rate)[:3] @ w - vector(d, decoy, rate)[:3] @ w
        votes.append(0.5 + 0.5 * np.sign(diff))
    return np.array(votes)


def check(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(path.name)


def inputs(table):
    if not __debug__:
        raise RuntimeError("Enable assertions for the sample checks")
    check(Path(table), source.edge.SHA256)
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
        tag: tag + "d" if tag == "sw16_134a" else tag for day in DAYS for tag in day
    }
    clicks = source.next_click.read(table, aliases.values())
    return {tag: clicks[name] for tag, name in aliases.items()}, bounds, pins


def record(tag, folder, clicks, bounds, pins):
    rate, ext = (12.5, 13) if tag == "sw16_134a" else (10, 10)
    path = Path(folder) / f"{tag}prh{ext}.mat"
    check(path, pins[path.name])
    raw = loadmat(path, variable_names=["A", "M", "fs"], squeeze_me=True)
    assert raw["fs"] == rate and raw["A"].shape == raw["M"].shape
    print(tag, end=" ")
    early, late = blocks(clicks[tag], *bounds[tag])
    return raw, rate, early, late


def main(table, folder):
    data = inputs(table)
    scores, all_rows = {}, []
    print(
        "Each triple: true, -17, +17. Reversal: A, M, length of M, direction of M. Adjacent: A, M."
    )
    for day in DAYS:
        rates = []
        for tag in day:
            raw, rate, early, late = record(tag, folder, *data)
            if min(len(early), len(late)) < 20:
                print("  abstain")
                continue
            m = raw["M"]
            strength = np.linalg.norm(m, axis=1, keepdims=True)
            assert np.all(strength > 0)
            rows = np.column_stack(
                [
                    compare(x, rate, early, late)
                    for x in (raw["A"], m, strength, m / strength)
                ]
                + [compare(x, rate, early, late, adjacent) for x in (raw["A"], m)]
            )
            offsets = [np.median(np.abs((t - adjacent(t))[1:46:2])) for t in late]
            print(
                "  median within-block displacement (ms)",
                round(1000 * np.median(offsets), 3),
            )
            misses = np.flatnonzero(rows[:, 0] == 0) + 1
            print(
                "  hits",
                rows.sum(0),
                "ties",
                (rows == 0.5).sum(0),
                "first miss",
                next(iter(misses), None),
            )
            all_rows.append(rows)
            rates.append(rows.mean(0))
        if rates:
            scores[day[0][:-1]] = np.mean(rates, 0)
    print("dates", scores)
    rows = np.vstack(all_rows)
    print("pooled hits", rows.sum(0), "of", len(rows))
    x = np.array(list(scores.values()))
    print("equal date", x.mean(0))
    by_sensor = x.reshape(len(x), -1, 3)
    diff = by_sensor[:, :, 0] - by_sensor[:, :, 1:].mean(2)
    print("above shifts", (diff > 0).sum(0), "of", len(x))
    print("without each", (x.sum(0) - x) / (len(x) - 1))
    null = np.array(
        [(diff.T * signs).mean(1) for signs in product((-1, 1), repeat=len(x))]
    )
    print("date flips", np.sum(null >= null[-1], axis=0), "of", len(null))
    both = [v for k, v in scores.items() if k in ("sw16_133", "sw16_134")]
    if len(both) == 2:
        print("May together", (x.sum(0) - np.mean(both, 0)) / (len(x) - 1))


if __name__ == "__main__":
    np.set_printoptions(precision=8, linewidth=180)
    main(*sys.argv[1:])
