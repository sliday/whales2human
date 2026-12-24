"""Second count of the main numbers with the standard library only. It shares no code with score.py.

python -I experiments/coda-delay/check.py TABLE.csv
"""
import csv
import random
import statistics
import sys
from collections import defaultdict


def read(path):
    tags = defaultdict(list)
    for r in csv.DictReader(open(path, newline="", encoding="utf-8-sig")):
        if r["Focal"].strip():
            on = float(r["TsTo"])
            tags[r["Tag"]].append((on, on + float(r["Duration"]), int(float(r["Focal"])), r["Whale"]))
    return tags


def pairs(rows):
    """For each coda followed by the other class: CB, A's next gap, A's previous gap."""
    rows = sorted(rows, key=lambda r: r[0])
    for i in range(len(rows) - 1):
        a, b = rows[i], rows[i + 1]
        if a[2] == b[2] or b[0] - a[0] > 7 or b[0] <= a[1]:
            continue
        nxt = next((r for r in rows[i + 1:] if r[2:] == a[2:]), None)
        old = next((r for r in reversed(rows[:i]) if r[2:] == a[2:]), None)
        yield (b[0] - a[1], nxt[0] - a[1] if nxt and nxt[0] - a[0] <= 7 else None,
               a[0] - old[1] if old and a[0] - old[0] <= 7 else None)


def count(tags):
    s2, s3, band = [], [], []
    for rows in tags.values():
        for cb, ci, was in pairs(rows):
            if ci is not None:
                s2.append(ci - cb <= 1)
                if ci - cb <= 1.2733:
                    band.append((ci, cb))
            if was is not None:
                s3.append(-.5 <= was - cb <= 1.5)
    return len(s2), sum(s2) / len(s2), len(s3), sum(s3) / len(s3), statistics.correlation(*zip(*band))


def main():
    tags = read(sys.argv[1])
    real = count(tags)
    print("real       S %d together %.3f   S' %d past %.3f   r in band %.3f" % real)
    rng = random.Random(77)
    draws = []
    for _ in range(300):
        moved = {}
        for tag, rows in tags.items():
            by = rng.choice((-1, 1)) * rng.uniform(3, 23)
            moved[tag] = [(a + by, b + by, c, w) if c == 0 else (a, b, c, w) for a, b, c, w in rows]
        draws.append(count(moved))
    print("decoupled      together %.3f          past %.3f   r in band %.3f" % (
        statistics.mean(d[1] for d in draws), statistics.mean(d[3] for d in draws), statistics.median(d[4] for d in draws)))
    print("draws at or above the real share: together %d, past %d, of %d" % (
        sum(d[1] >= real[1] for d in draws), sum(d[3] >= real[3] for d in draws), len(draws)))


if __name__ == "__main__":
    main()
