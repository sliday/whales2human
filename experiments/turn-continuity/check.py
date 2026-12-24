"""Replay scored locators and decision counts without importing the scorer."""
import argparse
import cmath
import csv
import hashlib
import math
import os
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import mean

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.io import loadmat

RELEASE = {"106a": 30625, "061b": 26800, "078a": 35570, "085a": 34230, "090b": 32455}
CLOCKS = {"nominal": (".5", "0"), "guard25": (".25", "0"), "guard100": ("1", "0"),
          "minus10": (".5", "-.1"), "plus10": (".5", ".1")}


def verify(path, pin):
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == pin, path.name
    return path


def angle(left, right):
    return math.degrees(cmath.phase(cmath.exp(1j * (right-left))))


def verify_group(root, tape, rows, counts):
    tag = rows[0]["tag"]
    pins = Path(__file__).resolve().parents[1] / "translator" / "sensors.sha256"
    pin, name = next(s.split() for s in pins.read_text().splitlines() if f"_{tag}prh" in s)
    data = loadmat(verify(root / name, pin), squeeze_me=True)
    fs = Decimal(str(data["fs"]))
    heading, pitch, depth = data["head"], data["pitch"], data["p"]
    if tag in RELEASE:
        stop = int(fs * RELEASE[tag])
    else:
        stop = 1 + np.flatnonzero(np.isfinite(depth) & (depth > 5))[-1]

    def index(t):
        return math.floor(t * fs)

    for row in rows:
        guard, shift = map(Decimal, CLOCKS[row["variant"]])
        t, u = (Decimal(row[key]) for key in ("t", "u"))
        locator = int(row["row"])
        raw = tape[locator-2]
        assert raw["Tag"][2:] == tag and raw["REC"] == row["rec"]
        assert Decimal(raw["TsTo"]) == t and float(raw["Focal"]) == 0 and int(raw["Whale"]) > 1
        gaps = [Decimal(raw[f"ICI{k}"]) for k in (1, 2)]
        assert int(raw["nClicks"]) >= 3 and min(gaps) >= Decimal(".015") and sum(gaps) <= 1
        assert t-u in {6, 9, 12, 15, 18, 21, 24}
        group = counts[row["variant"], tag]
        group["pairs"] += 1

        def read(v, kind):
            left, right = index(v+shift-3), index(v+shift+3)
            assert 0 <= left <= right < stop
            for channel in (heading, pitch, depth):
                assert np.isfinite(channel[left:right+1]).all()
            assert np.max(np.abs(pitch[left:right+1])) <= math.pi/3
            a, b, c, d, e = (index(v+shift+x) for x in
                             (-guard-2, -guard-1, -guard, guard, Decimal(3)))
            offsets = list(zip((a, b, c, d), (b, c, d, e)))
            first, second, bridge, post = (angle(heading[j], heading[k]) for j, k in offsets)
            for key, value in zip(("1", "2", "bridge", "post"), (first, second, bridge, post)):
                assert math.isclose(value, float(row[f"{kind}_{key}"]), abs_tol=1e-10), row

            # The directional history is identical when all samples after the
            # last pre-guard index are physically omitted.
            prefix = heading[:c+1]
            assert first == angle(prefix[a], prefix[b]) and second == angle(prefix[b], prefix[c])

            def assess(mode, delta):
                if abs(delta) >= 10:
                    group[mode] += 1
                    if min(abs(first), abs(second)) >= 2:
                        group[mode + "_unsigned"] += 1
                    if min(math.copysign(1, delta)*x for x in (first, second)) >= 2:
                        group[mode + "_directional"] += 1
                        group[mode + "_bridge"] += math.copysign(1, delta)*bridge >= 1

            assess(kind, post)
            if kind == "anchor" and abs(post) < 10:
                for direction, key in ((-1, "minus"), (1, "plus")):
                    def ramp(sample):
                        after = max(Decimal(0), Decimal(int(sample))/fs-v-Decimal(".5"))
                        return math.radians(direction*float(6*after))

                    planted = angle(heading[d]+ramp(d), heading[e]+ramp(e))
                    assert math.isclose(planted, float(row[f"plant_{key}"]), abs_tol=1e-10)
                    assess("plant", planted)

        read(t, "call")
        read(u, "anchor")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("scorer_csv", type=Path)
    args = parser.parse_args()
    pin = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    with verify(args.inputs / "retag.csv", pin).open(encoding="utf-8-sig", newline="") as stream:
        tape = list(csv.DictReader(stream))
    groups, counts = defaultdict(list), defaultdict(Counter)
    by_excerpt, all_starts = defaultdict(list), defaultdict(list)
    for mark in tape:
        tag, rec = mark["Tag"][2:], mark["REC"]
        ts = Decimal(mark["TsTo"])
        by_excerpt[tag, rec].append(ts)
        all_starts[tag].append(ts)

    keys = set()
    with args.scorer_csv.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            tag, rec, variant = (row[k] for k in ("tag", "rec", "variant"))
            key = variant, tag, row["row"]
            assert key not in keys
            keys.add(key)
            t, u = Decimal(row["t"]), Decimal(row["u"])
            span = by_excerpt[tag, rec]
            assert min(span) <= u-3 and t+3 <= max(span)
            assert all(abs(v-u) > 1 for v in all_starts[tag])
            groups[tag].append(row)
    for rows in groups.values():
        verify_group(args.inputs, tape, rows, counts)

    for mode in CLOCKS:
        batch = {tag: c for (variant, tag), c in counts.items() if variant == mode}
        dates = [c for c in batch.values() if c["anchor"] >= 3 and c["plant"] >= 3]
        print(mode, "pairs", sum(c["pairs"] for c in batch.values()),
              "call/anchor/plant alerts", [sum(c[key] for c in batch.values())
                                          for key in ("call", "anchor", "plant")],
              "informative dates", len(dates))
        if dates:
            print("  suppression, retention, unsigned retention gain",
                  mean(c["anchor_directional"]/c["anchor"] for c in dates),
                  mean((c["plant"]-c["plant_directional"])/c["plant"] for c in dates),
                  mean((c["plant_unsigned"]-c["plant_directional"])/c["plant"] for c in dates))
    print("Independent angular calculation verified", len(keys), "paired locators across clock variants.")


if __name__ == "__main__":
    main()
