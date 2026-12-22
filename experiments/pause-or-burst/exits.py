"""Two competing exits from a regular series. See plan.md."""
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from random import Random
from statistics import median

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TRAINS = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
BLOCKS = ("16_126a", "16_130a 16_131a", "16_134a 16_134b 16_135a 16_136a",
          "17_180a", "17_182a 17_182b", "17_184a", "17_186a 17_186b", "17_188a", "17_191a")
TAGS = {"sw" + tag: i for i, block in enumerate(BLOCKS) for tag in block.split()}
GROUP = ("late", "on-time")
OUTCOME = ("gap", "rapid", "short", "ordinary", "long")
MODES = ("primary", "tag", "ten", "one", "trend", "strict")


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected digest for {path.name}")


def inputs(clicks, trains):
    verify(clicks, CLICKS)
    verify(trains, TRAINS)
    starts = defaultdict(set)
    with trains.open(newline="") as f:
        for row in csv.DictReader(f):
            if float(row["duration"]) > 0:
                starts[row["ind"], row["label"]].add(float(row["sfromtot"]))
    if {t for t, _ in starts} != set(TAGS):
        raise ValueError("Check S299R roster")
    data = {f'"{tag}"'.encode(): {} for tag in TAGS}
    with clicks.open("rb") as f:
        next(f)
        for line in f:
            _, time, tag, depth = line.split()
            if tag in data:
                data[tag].setdefault(float(time), float(depth))
    for tag in TAGS:
        marks = data.pop(f'"{tag}"'.encode())
        times = sorted(marks)
        yield tag, times, [marks[t] for t in times], sorted(starts[tag, "RC"]), sorted(starts[tag, "BUZZ"])


def warning(gaps, i):
    pace = median(gaps[i-5:i])
    r = gaps[i] / pace
    group = 0 if 1.05 <= r < 1.40 else 1 if .98 <= r < 1.02 else None
    return group, pace


def outcome(gaps, i):
    d = gaps[i+1]
    if d >= 3:
        return "gap"
    if d < .2:
        if i + 10 < len(gaps) and max(gaps[i+1:i+11]) < .2:
            return "rapid"
        return "short"
    return "ordinary" if d <= 2.5 else "long"


def matches(events, marks, tolerance, shift_events=False):
    """Count events near a mark, unshifted and with one series moved -60 and +60 s."""
    result = [len(events)]
    for shift in (0, -60, 60):
        if shift_events:
            shift = -shift
        hits = 0
        for t in events:
            j = bisect_left(marks, t - shift - tolerance)
            hits += j < len(marks) and marks[j] <= t - shift + tolerance
        result.append(hits)
    return result


def analyze(tag, times, z, rc, buzz, audit=None):
    # Index i denotes the mark at the end of gaps[i].
    gaps = [0.] + [y - x for x, y in pairwise(times)]
    counts = Counter(marks=len(times))
    cells = {mode: defaultdict(lambda: [0] * 4) for mode in MODES}
    exits = {"gap": [], "rapid": []}
    examples = {}
    run = 0
    for i, d in enumerate(gaps):
        run = run + 1 if .2 <= d <= 2.5 else 0
        if run < 21:
            counts["history"] += 1
            continue
        group, pace = warning(gaps, i)
        if group is None:
            counts["abstain"] += 1
        if times[-1] - times[i] < 3:
            if group is not None:
                counts[GROUP[group], "edge"] += 1
            continue
        label = outcome(gaps, i)
        if audit is not None:
            audit.add(tag, times, buzz, gaps, i, pace, label, group)
        if group is not None:
            g = GROUP[group]
            counts[g] += 1
            counts[g, label] += 1
        if label not in exits:
            continue
        rapid = int(label == "rapid")
        if group is not None:
            exits[label].append(times[i])
            cells["tag"][tag][2 * group + rapid] += 1
            if group != rapid:
                examples.setdefault(g, counts[g])
        if not math.isfinite(z[i]):
            counts["nonfinite exits"] += 1
            continue
        key = (tag, math.floor(z[i] / 200), math.floor(pace / .2), (run > 40) + (run > 80))
        for mode, lag in (("ten", 10), ("one", 1)):
            earlier = warning(gaps, i - lag)[0]
            if earlier is not None:
                cells[mode][key][2 * earlier + rapid] += 1
        if group is None:
            continue
        col = 2 * group + rapid
        cells["primary"][key][col] += 1
        if not rapid or max(gaps[i+1:i+11]) < .1:
            cells["strict"][key][col] += 1
        trend = (z[i] - z[i-10]) / (times[i] - times[i-10])
        if math.isfinite(trend):
            cells["trend"][(*key, (trend > .5) - (trend < -.5))][col] += 1
    links = [matches(rc, times, .05, shift_events=True)] + [matches(events, buzz, 1) for events in exits.values()]
    return counts, cells, links, examples


def weights(cells):
    win = lose = 0.
    for a, b, c, d in cells.values():
        n = a + b + c + d
        win += a * d / n
        lose += b * c / n
    return win, lose


def score(parts):
    a = b = 0.
    for win, lose in parts:
        a += win
        b += lose
    return a / (a + b) if a + b else None


def uncertainty(parts):
    rng = Random(1767)
    n = len(parts)
    draws = [score(parts[rng.randrange(n)] for _ in range(n)) for _ in range(10000)]
    valid = sorted(x for x in draws if x is not None)
    if not valid:
        return 0, None, None
    return len(valid), *(valid[math.floor(p * (len(valid) - 1))] for p in (.025, .975))


def decision(totals, parts, earlier, interval):
    draws, low, high = interval
    support = (min(sum(totals[g, k] for g in GROUP) for k in ("gap", "rapid")) >= 100
               and sum(a + b > 0 for a, b in parts) >= 6 and draws >= 9500)
    if not support:
        return "open"
    if high <= .5:
        return "failed"
    if low > .5 and earlier is not None and score(parts) > earlier and all(
            score(parts[:i] + parts[i+1:]) > .5 for i in range(len(parts))):
        return "supported"
    return "open"


class Audit:
    """Count all exits, including the ones outside both warning bands."""

    def __init__(self):
        self.bands = [Counter() for _ in range(7)]
        self.blocks = [Counter() for _ in BLOCKS]
        self.overlap = Counter()

    def add(self, tag, times, buzz, gaps, i, pace, label, group):
        band = bisect_right((.6, .95, .98, 1.02, 1.05, 1.4), gaps[i] / pace)
        bins = self.bands[band]
        bins["n"] += 1
        counts = self.blocks[TAGS[tag]]
        shorter = gaps[i] < pace
        counts["n", shorter] += 1
        if label not in ("gap", "rapid"):
            return
        near = bool(matches([times[i]], buzz, 1)[1])
        bins[label] += 1
        bins[label, "near"] += near
        rapid = label == "rapid"
        if rapid and warning(gaps, i-10)[0] is not None:
            self.overlap["earlier"] += 1
            self.overlap["also now"] += group is not None
        included = {"all": True, "strict": not rapid or max(gaps[i+1:i+11]) < .1,
                    "label": rapid == near}
        for lag in (0, 1, 10):
            j = i - lag
            predicted = gaps[j] < median(gaps[j-5:j])
            for mode, ok in included.items():
                if ok:
                    counts[mode, lag, rapid, predicted] += 1

    def show(self):
        print("Exploratory: n gaps near rapid near")
        for b in self.bands:
            print(b["n"], b["gap"], b["gap", "near"], b["rapid"], b["rapid", "near"])
        print("screen overlap", self.overlap)
        total = sum(self.blocks, Counter())
        for shorter in (True, False):
            print("shorter", shorter, "n gap rapid", total["n", shorter],
                  *(total["all", 0, actual, shorter] for actual in (False, True)))
        for mode in ("all", "strict", "label"):
            for lag in (0, 1, 10):
                print(mode, lag, recalls(total, lag, mode))
        for i, block in enumerate(self.blocks):
            print(BLOCKS[i], recalls(block, 0), recalls(block, 10), "omit", difference(total - block))
        rng = Random(1767)
        draws = []
        for _ in range(10000):
            sample = Counter()
            for _ in self.blocks:
                sample.update(self.blocks[rng.randrange(len(self.blocks))])
            value = difference(sample)
            if value is not None:
                draws.append(value)
        draws.sort()
        print("difference", difference(total), "draws", len(draws),
              [draws[math.floor(p * (len(draws) - 1))] for p in (.025, .975)] if draws else None)


def recalls(counts, lag, mode="all"):
    values = []
    for actual in (True, False):
        hits = counts[mode, lag, actual, actual]
        n = hits + counts[mode, lag, actual, not actual]
        if not n:
            return None
        values.append(hits / n)
    return *values, sum(values) / 2


def difference(counts):
    now, past = recalls(counts, 0), recalls(counts, 10)
    return now[2] - past[2] if now and past else None


def report(tag, c, links, examples):
    print(tag, "marks/history/abstain", c["marks"], c["history"], c["abstain"],
          "nonfinite exits", c["nonfinite exits"], "first exceptions", examples)
    for g in GROUP:
        print(g, "edge", c[g, "edge"], "scored", c[g], "outcomes", *(c[g, k] for k in OUTCOME))
    print("RC/gap/rapid [total, nominal, -60, +60]", *links)


def main(clicks, trains):
    audit = Audit()
    totals = Counter()
    pooled = [[0] * 4 for _ in range(3)]
    parts = {mode: [Counter() for _ in BLOCKS] for mode in MODES}
    print("outcome order", *OUTCOME)
    for data in inputs(clicks, trains):
        tag = data[0]
        c, cells, links, examples = analyze(*data, audit=audit)
        report(tag, c, links, examples)
        totals.update(c)
        for row, add in zip(pooled, links):
            for i, x in enumerate(add):
                row[i] += x
        for mode, table in cells.items():
            w, l = weights(table)
            block = parts[mode][TAGS[tag]]
            block.update(win=w, lose=l)
            for a, b, cc, d in table.values():
                block.update(A=a, B=b, C=cc, D=d)
    report("ALL", totals, pooled, {})
    pairs = {m: [(p["win"], p["lose"]) for p in v] for m, v in parts.items()}
    for mode, values in pairs.items():
        counts = sum(parts[mode], Counter())
        print(mode, "A/B/C/D", *(counts[k] for k in "ABCD"), "score", score(values))
    primary = pairs["primary"]
    for i, name in enumerate(BLOCKS):
        print(name, *(parts["primary"][i][k] for k in "ABCD"),
              "score", score([primary[i]]), "omit", score(primary[:i] + primary[i+1:]))
    interval = uncertainty(primary)
    print("draws, limits", interval)
    print("decision", decision(totals, primary, score(pairs["ten"]), interval))
    audit.show()


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
