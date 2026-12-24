"""Can motion identify the tag listing a search train? See click-motion-plan.md."""

import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "click-maker")]
import click_maker as edge
import next_click

LABELS = HERE / "behaviour-labels"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
PAIRS = [edge.CLOSE[i] for i in (0, 1, 3, 4)] + [("sw15_078a", "sw15_078b", 1224.22)]


def sensors(folder):
    path = LABELS / "deployments.csv"
    assert hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == WEAR
    with path.open(encoding="utf8") as f:
        wear = {
            r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
            for r in csv.DictReader(f)
        }
    pins = {
        file: h
        for h, file in map(
            str.split, (LABELS / "inputs.sha256").read_text().splitlines()
        )
    }
    out = {}
    for pair in PAIRS:
        for tag in pair[:2]:
            p = Path(folder) / f"{tag}prh10.mat"
            with p.open("rb") as f:
                assert hashlib.file_digest(f, "sha256").hexdigest() == pins[p.name]
            data = loadmat(p, squeeze_me=True, variable_names=["A", "fs"])
            assert data["fs"] == 10 and data["A"].shape[1] == 3
            out[tag] = (*wear[tag], np.diff(data["A"].astype(float), 2, axis=0))
    return out


def unit(x):
    norm = np.linalg.norm(x, axis=2, keepdims=True)
    return x / np.where(norm > 0, norm, 1)


def strength(v):
    h = v.shape[1] // 2
    return (v[:, :h].mean(1) * v[:, h:].mean(1)).sum(1)


def score(tag, record, t, plant):
    on, off, d = record
    if tag == "sw15_091a":
        if t[0] - 18 > 6443.23:
            t = t - 11.23
        elif t[-1] + 18 >= 6432:
            return "skip"
    if t[0] < on + 48 or t[-1] > off - 48:
        return "wear"
    # Row i-1 of d is the difference centered at sample i.
    center = np.floor(
        10 * (t + np.array([0, -17, 17, -0.25, 0.25])[:, None]) + 0.5
    ).astype(int)
    ix = center[:, :, None] + np.arange(-3, 2)
    if ix.min() < 0 or ix.max() >= len(d) or not np.isfinite(d[ix]).all():
        return "sensor"
    x = d[ix].reshape(5, len(t), 15)
    v = unit(x)
    if plant:
        x[0, :, 6] += 0.5 * np.linalg.norm(x[0], axis=1)
    return np.r_[strength(v[:3]), strength(unit(x[:1]))], v.mean(1)


def compare(tags, records, times, owner=None):
    a, b = (
        score(tag, records[tag], t, j == owner)
        for j, (tag, t) in enumerate(zip(tags, times))
    )
    for s in (a, b):
        if isinstance(s, str):
            return s
    return a[0] - b[0], a[1] - b[1]


def blocks(tags, records, t, offset, spans, owner):
    loss, rows = Counter(), []
    gaps = np.diff(t)
    for run in np.split(t, np.where((gaps < 0.25) | (gaps > 1.5))[0] + 1):
        n, r = divmod(len(run), 48)
        loss["remainder_marks"] += r
        for block in run[: 48 * n].reshape(n, 48):
            if any(block[0] <= hi and block[-1] >= lo for lo, hi in spans):
                loss["near"] += 1
                continue
            v = compare(tags, records, (block, block - offset), owner)
            if isinstance(v, str):
                loss[v] += 1
            else:
                rows.append(v if owner == 0 else (-v[0], -v[1]))
    rejected = sum(loss[k] for k in ("near", "wear", "skip", "sensor"))
    assert loss["remainder_marks"] + 48 * (rejected + len(rows)) == len(t)
    print(tags[owner], len(t), dict(loss), len(rows), "blocks")
    if len(rows) < 20:
        raise ValueError(f"insufficient support for {tags[owner]}")
    return tuple(np.stack(part) for part in zip(*rows))


def observations(pair, clicks, records, expected):
    a, b, offset = pair
    ta, tb = clicks[a], clicks[b] + offset
    shared = edge.bouts(ta, tb)
    names = [edge.maker(ta, tb, x) for x in shared]
    if expected is not None:
        assert (len(names), sum(v is not None for v in names)) == expected
    spans = [(x[0, 0] - 60, x[-1, 0] + 60) for x in shared]
    by_tag = [
        blocks((a, b), records, t, offset, spans, j) for j, t in enumerate((ta, tb))
    ]
    chains = []
    for i, (x, name) in enumerate(zip(shared, names), 1):
        data = compare((a, b), records, (x[:, 0], x.sum(1) - offset))
        if isinstance(data, str):
            print("lost", a, i, len(x), name, data)
            continue
        chains.append((i, len(x), name, data))
    return by_tag, chains


def votes(data, template):
    within, means = data
    return 0.5 + 0.5 * np.sign(np.concatenate((within, means @ template), axis=-1))


def main(table, folder):
    with Path(table).open("rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == edge.SHA256
    clicks = next_click.read(table, [tag for a, b, _ in PAIRS for tag in (a, b)])
    records = sensors(folder)
    counts = [(1, 0), (2, 2), (3, 3), (3, 2), None]
    days = [
        observations(p, clicks, records, c) for p, c in zip(PAIRS, counts, strict=True)
    ]
    training = [
        np.mean([means[:, 0].mean(0) for _, means in blocks_], axis=0)
        for blocks_, _ in days[:4]
    ]
    dates, named = [], []
    print(
        "Within: true, -17, +17, plant (blocks only). Signed: true, -17, +17, -.25, +.25."
    )
    for j, (by_tag, chains) in enumerate(days):
        a, b, _ = PAIRS[j]
        template = np.mean([v for k, v in enumerate(training) if k != j], axis=0)
        rates = []
        for tag, data in zip((a, b), by_tag):
            hits = votes(data, template)
            print(tag, len(hits), "hits", *hits.sum(0))
            rates.append(hits.mean(0))
        dates.append(np.mean(rates, axis=0))
        print("transfer" if j == 4 else "date", a, dates[-1])
        for i, n, name, data in chains:
            call = {"a": a, "b": b, None: None}[name]
            v = np.delete(votes(data, template), 3)
            print(
                "shared",
                a,
                i,
                n,
                call,
                "votes",
                *[a if s == 1 else b if s == 0 else "tie" for s in v],
            )
            if call and j < 4:
                named.append(v if call == a else 1 - v)
    print("named", len(named), np.array(named).reshape(-1, 8).sum(0))
    print("equal dates", np.mean(dates[:4], axis=0))
    for i, pair in enumerate(PAIRS[:4]):
        print("without", pair[0], np.mean(dates[:i] + dates[i + 1 : 4], axis=0))


if __name__ == "__main__":
    main(*sys.argv[1:])
