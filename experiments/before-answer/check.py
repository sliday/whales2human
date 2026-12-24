"""Second calculation. Read the verified release again, use integer ticks and sorted lists."""

import csv
import math
import statistics
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from functools import cache
from pathlib import Path

from scipy.io import loadmat

D = Path(sys.argv[1])
T = 10_000_000


def read(name):
    with (D / name).open() as f:
        return list(csv.DictReader(f))


def tick(s):
    return round(T * float(s))


credits = {
    (r["REC"][:6], tick(r["TsTo"]))
    for r in read("S01/sperm-whale-dialogues.csv")
    if r["Whale"] == "1"
}
records = defaultdict(list)
for line, r in enumerate(read("S19A/dswp-2014-2016-retagged-maor-2025.csv"), 2):
    if r["Focal"]:
        records[r["Tag"][2:]].append(
            (
                tick(r["TsTo"]),
                line,
                tick(r["Duration"]),
                int(float(r["Focal"])),
                tick(r["ICI1"]),
                tick(r["ICI2"]),
            )
        )


def rebuild(w):
    tag = w["tag"]
    name = tag[5:]
    calls = sorted(records[name])
    time = [c[0] for c in calls]
    begin = (int(w["on_whale_s"]) + 90) * T
    stop = (int(w["off_whale_s"]) - 31) * T
    mat = loadmat(
        D / "S06" / (tag + ("prh13.mat" if name == "134a" else "prh10.mat")),
        squeeze_me=True,
        variable_names=["p", "pitch", "fs"],
    )
    dt = int(T / mat["fs"])
    depth = mat["p"].tolist()
    angle = mat["pitch"].tolist()

    def before(end):
        return (end + dt - 1) // dt

    def med(end, values=depth):
        return statistics.median(values[before(end - T) : before(end)])

    @cache
    def past(a):
        if not begin <= a <= stop:
            return
        i = bisect_left(time, a)
        recent = calls[bisect_left(time, a - 60 * T) : i]
        gap = min([300 * T] + [a - c[0] - c[2] for c in calls[:i]])
        if gap < 10 * T:
            return
        water = depth[before(a - 11 * T) : before(a - T)]
        if min(water) < 2 or max(water) > 200:
            return
        h = med(a - T)
        b = sum(c[3] for c in recent)
        state = [
            h,
            (h - med(a - 5 * T)) / 4,
            (h - med(a - 21 * T)) / 20,
            med(a - T, angle),
            math.log(gap / T),
            math.log(1 + b),
            math.log(1 + len(recent) - b),
            a / T,
        ]
        assert all(map(math.isfinite, state)) and math.isfinite(med(a + T))
        return state

    def event(a):
        t = a + T
        assert t + 20 * T <= (int(w["off_whale_s"]) - 30) * T
        times = [s for s, _, _, f, _, _ in calls if f and t < s <= t + 20 * T]
        move = [t + k * T for k in range(1, 21) if abs(med(t + k * T) - med(t)) >= 3]
        return (
            int(bool(move) and (not times or min(move) < min(times))),
            int(bool(move)),
            int(bool(times)),
        )

    for a, i, _, wearer, u, v in calls:
        if wearer or min(u, v) <= 0 or u + v > T or ("sw" + name, a) in credits:
            continue
        if bisect_right(time, a + T) - bisect_left(time, a) != 1 or not past(a):
            continue
        options = []
        for q in range((a - 45 * T) // T, (a - 900 * T - 1) // T, -1):
            # All control windows end before the cue. No future starts in the lookup.
            j = bisect_left(time, q * T, 0, bisect_left(time, a))
            if time[j] <= q * T + T or not past(q * T):
                continue
            diff = [abs(x - y) for x, y in zip(past(a), past(q * T))]
            if diff[0] <= 40 and diff[1] <= 0.5 and diff[4] <= math.log(4):
                options.append(
                    (
                        math.fsum(
                            x / s
                            for x, s in zip(diff, [10, 0.15, 0.15, 0.25, 1, 1, 1, 900])
                        ),
                        -q,
                    )
                )
        if options:
            q = -min(options)[1]
            yield i, (q, *event(a), *event(q * T))


actual = {}
for wear in read("deployments.csv"):
    if wear["tag"][5:] in [
        "106a",
        "106b",
        "114b",
        "119a",
        "119b",
        "061b",
        "078a",
        "078b",
        "085a",
        "090a",
        "090b",
        "091b",
        "097a",
        "100a",
        "100b",
        "103a",
        "115b",
        "134a",
    ]:
        actual.update(rebuild(wear))


def classify(s):
    crossing, wait = map(float, s.split("/"))
    return int(crossing < wait), int(math.isfinite(crossing)), int(math.isfinite(wait))


expected = {}
for line in Path(sys.argv[2]).read_text().splitlines():
    if line.startswith("pair "):
        _, _, i, q, x, y = line.split()
        expected[int(i)] = (int(q), *classify(x), *classify(y))
assert actual == expected and len(actual) == 34, actual.items() ^ expected.items()
print(
    len(actual),
    "identical matches. First, any, B for each arm:",
    *[sum(c) for c in list(zip(*actual.values()))[1:]],
)
