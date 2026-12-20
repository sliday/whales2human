"""Replay the exploratory 20-second forecast on four pairs of tags."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from math import log
from pathlib import Path
from runpy import run_path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
pressure = run_path(str(HERE / "departure.py"))["pressure"]
NS = 10**9
STEP = NS // 10
PAIRS = [
    ("2014-04-29", "sw119a", "sw119b", -1870160400000),
    ("2015-03-19", "sw078a", "sw078c", -2466838300000),
    ("2015-03-31", "sw090a", "sw090b", -1449754300000),
    ("2015-04-01", "sw091a", "sw091b", -2000202000000),
]
TAGS = {tag for _, a, b, _ in PAIRS for tag in (a, b)}


class Call(NamedTuple):
    row: int
    tag: str
    rec: str
    start: int
    gaps: tuple
    role: str

    @property
    def fifth(self):
        return self.start + sum(self.gaps[:4])

    @property
    def usable(self):
        return len(self.gaps) >= 4 and min(self.gaps[:4]) > 0


class Case(NamedTuple):
    date: str
    start: int
    caller: str
    decision: int
    lead: int
    rows: tuple
    full: bool
    features: tuple
    h: float
    speed: float
    change: float
    caller_change: float


def calls(path):
    def ns(t):
        return round(Decimal(t or "0") * NS)

    table = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][:6]
            if tag not in TAGS:
                continue
            gaps = tuple(ns(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            role = ({"0.0": "N", "1.0": "W"}.get(r["Focal"], "?") if "Focal" in r
                    else "W" if r["Whale"] == "1" else "N")
            table[tag].append(Call(i, tag, r["REC"], ns(r["TsTo"]), gaps, role))
    for rows in table.values():
        rows.sort(key=lambda c: (c.start, c.row))
    return table


def inputs(root):
    hashes = {name: digest for digest, name in
              (line.split() for line in (HERE / "inputs.sha256").read_text().splitlines())}

    def checked(name):
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
            raise ValueError(f"Wrong release: {name}")
        return path

    motion = {}
    for day, left, right, _ in PAIRS:
        for tag in (left, right):
            path = checked(f"S06/sw{day[2:4]}_{tag[2:]}prh10.mat")
            depth, hz = pressure(path, tag)
            fields = ["p", "pitch", "A", "roll", "head"]
            data = loadmat(path, squeeze_me=True, variable_names=fields)
            if hz != 10:
                raise ValueError(f"Expected 10 Hz on {tag}")
            finite = np.isfinite(np.column_stack([data[k] for k in fields])).all(axis=1)
            motion[tag] = depth, data["pitch"], finite[:len(depth)]
    return (calls(checked("S01/sperm-whale-dialogues.csv")),
            calls(checked("S22/dswp-2014-2016-retagged-maor-2025.csv")), motion)


def similar(x, y, full=False):
    a, b = (x.gaps, y.gaps) if full else (x.gaps[:4], y.gaps[:4])
    return len(a) == len(b) and all(abs(u-v) < 2_000_000 for u, v in zip(a, b))


def match(table, left, right, offset):
    possible = [(x, y) for x in table[left] if x.usable for y in table[right]
                if y.usable and similar(x, y)]

    def unique(shift):
        pairs = [(x, y) for x, y in possible if abs(y.start-x.start-offset-shift*NS) <= NS//2]
        counts = Counter(c.row for pair in pairs for c in pair)
        return [(x, y) for x, y in pairs if counts[x.row] == counts[y.row] == 1]

    decoys = [len(unique(k)) for k in range(-10, 11) if k]
    return unique(0), sum(decoys), max(decoys)


def counterpart(x, table):
    hits = [y for y in table[x.tag] if y.rec == x.rec and y.usable
            and abs(y.start-x.start) <= 5_000_000 and similar(x, y)]
    return hits[0] if len(hits) == 1 else None


def clear(call, table):
    return not any(x != call and call.start <= x.start <= call.fifth for x in table[call.tag])


def covered(call, motion):
    valid = motion[call.tag][2]
    lo, hi = call.start//STEP - 100, call.fifth//STEP + 600
    return lo >= 4 and hi < len(valid) and valid[lo:hi+1].all()


def features(c, table, motion):
    depth, pitch, _ = motion[c.tag]
    i, j = (c.start-1)//STEP, (c.fifth-1)//STEP
    count = sum(x.role == "W" and c.start-10*NS <= x.start < c.start for x in table[c.tag])
    pre = (depth[i], pitch[i], depth[i]-depth[i-20], pitch[i]-pitch[i-20],
           depth[i]-depth[i-80], pitch[i]-pitch[i-80], count)
    during = (depth[j]-depth[i], pitch[j]-pitch[i])
    return pre, during, 10*(depth[j]-depth[j-20]), depth[j+200]-depth[j]


def select(primary, second, motion):
    cases = []
    for date, left, right, offset in PAIRS:
        pairs, total, peak = match(primary, left, right, offset)
        other, total2, peak2 = match(second, left, right, offset)
        print(date, "links and displaced total/max", "S01", len(pairs), total, peak,
              "S22", len(other), total2, peak2)
        cuts = Counter()
        for x, y in pairs:
            if x.role == y.role:
                cuts[x.role+y.role] += 1
                continue
            u, v = counterpart(x, second), counterpart(y, second)
            if u is None or v is None or (u, v) not in other or x.role != u.role or y.role != v.role:
                cuts["assignment"] += 1
                continue
            if not (clear(x, primary) and clear(y, primary) and clear(u, second) and clear(v, second)):
                cuts["competing"] += 1
                continue
            if not (covered(x, motion) and covered(y, motion)):
                cuts["coverage"] += 1
                continue
            a, b = (x, y) if x.role == "W" else (y, x)
            history_a, _, _, dy_a = features(a, primary, motion)
            history_b, current, speed, dy_b = features(b, primary, motion)
            span = b.fifth-b.start
            h = sum(b.gaps[:2]) / span
            lead = b.fifth-a.start - (offset if b.tag == right else -offset)
            if lead <= 0:
                raise ValueError("Check clock alignment before using caller history")
            predictors = history_a + history_b + (abs(history_a[0]-history_b[0]), log(span/NS)) + current
            full = similar(x, y, True) and similar(u, v, True)
            cases.append(Case(date, x.start, a.tag, b.fifth, lead, (x.row, y.row, u.row, v.row),
                              full, predictors, h, speed, dy_b, dy_a))
            cuts["kept"] += 1
        print("  selection", dict(cuts))
    return cases


def ridge(x, y, test):
    train = x[~test]
    scale = train.std(axis=0)
    z = (x-train.mean(axis=0)) / np.where(scale > 0, scale, 1)
    center = y[~test].mean()
    design = z[~test]
    beta = np.linalg.solve(design.T @ design + 5*np.eye(x.shape[1]), design.T @ (y[~test]-center))
    return center + z[test] @ beta


def score(label, cases, relative=False, rotations=0, details=False):
    dates = np.array([c.date for c in cases])
    masks = [dates == d for d in np.unique(dates)]
    if len(masks) < 2:
        print(label, "insufficient dates")
        return
    x = np.array([c.features for c in cases])
    h = np.array([c.h for c in cases])
    y = np.array([c.change - (c.caller_change if relative else 0) for c in cases])

    def forecast(inputs):
        pred = np.empty_like(y)
        for mask in masks:
            pred[mask] = ridge(inputs, y, mask)
        return pred

    def losses(pred):
        return np.array([np.mean((pred[mask]-y[mask])**2) for mask in masks])

    base = forecast(x)
    aug = forecast(np.column_stack((x, h)))
    movement, updated = losses(base), losses(aug)
    gain = (movement-updated).mean()
    print(label, len(cases), "dates", len(masks), "MSE", movement.mean(), updated.mean(), "gain", gain)
    if not rotations:
        return
    flat = losses(np.zeros_like(y))
    speed = losses(np.array([c.speed for c in cases]))
    print("date n no-change speed movement augmented gain")
    for i, mask in enumerate(masks):
        print(dates[mask][0], mask.sum(), flat[i], speed[i], movement[i], updated[i], movement[i]-updated[i])
    print("date means", flat.mean(), speed.mean(), movement.mean(), updated.mean())
    if details:
        print("date caller S01(first second) S22(first second) full h observed speed baseline augmented")
        for i, c in enumerate(cases):
            print(c.date, c.caller, *c.rows, int(c.full), c.h, y[i], c.speed, base[i], aug[i])
    groups = defaultdict(list)
    for i, c in enumerate(cases):
        groups[c.date, c.caller].append(i)
    intervals = [gap for idx in groups.values() for gap in np.diff([cases[i].decision for i in idx])]
    print("minimum aligned lead (s)", min(c.lead for c in cases)/NS,
          "overlap", sum(gap < 20*NS for gap in intervals), "of", len(intervals))
    rng = np.random.default_rng(0)
    count = 0
    for _ in range(rotations):
        rotated = h.copy()
        for key in sorted(groups):
            idx = groups[key]
            rotated[idx] = np.roll(h[idx], rng.integers(len(idx)))
        dummy = losses(forecast(np.column_stack((x, rotated))))
        count += (movement-dummy).mean() >= gain
    print("movable", sum(len(g) for g in groups.values() if len(g) > 1),
          "as good", count, "of", rotations, "fraction", (1+count)/(1+rotations))


def main(args):
    cases = select(*inputs(args.root))
    score("primary", cases, rotations=999, details=args.details)
    for date, *_ in PAIRS:
        score("omit " + date, [c for c in cases if c.date != date])
    runs = [c for i, c in enumerate(cases) if not i or c.date != cases[i-1].date
            or c.start-cases[i-1].start > 60*NS]
    score("first in run", runs)
    score("complete match", [c for c in cases if c.full])
    score("relative movement", cases, relative=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    main(parser.parse_args())
