"""Second program for the plan "a whale that calls on the way down goes down more slowly afterwards".

Written from the text of plan.md alone. Numbers in brackets are the rules of the plan.
Usage: python -I second.py page68.svg clall.txt
"""
import re
import sys
from collections import Counter
from itertools import combinations
from math import comb, floor, log

HOUR0, HOUR = 92.83, 56.324
ZERO_KM = {  # height of 0 m and of 1,000 m in the drawing
    "211b": (699.01, 631.83), "222a": (605.76, 538.56), "222b": (512.49, 444.28), "226a": (419.22, 352.04),
    "228a": (325.94, 258.77), "228b": (232.68, 167.50), "230a": (142.43, 76.23)}
PIECES = {"228a": [(0, 19.5)], "230a": [(0, 3 + 46 / 60), (4 + 47 / 60, 99)]}  # hours; others 0 to 99
SURFACE, DIVE, CODA_ABOVE, TOP, BOTTOM = 22.5, 300, 200, 200, 500  # metres
LIMIT, LEVEL, FEWEST = 40, 0.0167, 10


def column(hours):
    return floor(HOUR0 + HOUR * hours)


def read_drawing(path):
    """(1) Corners of the dive line and coda circles of each whale as (column, depth), in the order of the file."""
    line, codas = {w: [] for w in ZERO_KM}, {w: [] for w in ZERO_KM}
    for tag in re.findall(r"<path\b[^>]*>", open(path, encoding="utf-8").read()):
        attr = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        colour = [round(float(v)) for v in re.findall(r"([\d.]+)%", attr.get("stroke", ""))]
        numbers = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", attr["d"])]
        xs, ys = numbers[::2], numbers[1::2]
        curved = "C" in attr["d"]
        if colour == [31, 31, 31] and attr["stroke-width"] == "0.14" and not curved:
            points, height, target = list(zip(xs, ys)), max(ys), line  # highest = nearest to the surface
        elif colour == [87, 49, 0] and curved:
            points = [((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)]
            height, target = points[0][1], codas
        else:
            continue
        if min(xs) < HOUR0 - 8 or (min(xs) > 1200 and height < 150):  # axis numbers, legend
            continue
        for whale, (zero, km) in ZERO_KM.items():
            frame = whale == "230a" and target is line and min(xs) >= HOUR0 + 210 and max(xs) <= HOUR0 + 272
            if zero - 88 <= height <= zero + 7 and not frame:
                target[whale] += [(floor(x), 1000 * (zero - y) / (zero - km)) for x, y in points]
    return line, codas


def read_clicks(path):
    """(3) Clicks with a depth of each whale as (seconds, depth), in time order."""
    clicks = {w: [] for w in ZERO_KM}
    with open(path, encoding="utf-8") as table:
        names = [n.strip('"') for n in next(table).split()]
        for row in table:
            if "pm10_" in row:
                cell = dict(zip(names, row.split()[-len(names):]))  # rows start with an extra row number
                whale = cell["tag"].strip('"').removeprefix("pm10_")
                if whale in clicks and cell["z"] != "NA":
                    clicks[whale].append((float(cell["sss"]), float(cell["z"])))
    return {w: sorted(c, key=lambda click: click[0]) for w, c in clicks.items()}


def descents(points):
    """(2) First and last column of each descent within one piece of record."""
    surface, deepest = None, None
    for col, depth in points + [(None, 0)]:  # a dive cut by the end of the piece still counts
        if depth > SURFACE:
            if surface is not None and (deepest is None or depth > deepest[1]):
                deepest = col, depth
        else:
            if deepest and deepest[1] >= DIVE:
                yield surface, deepest[0]
            surface, deepest = col, None


def speed(clicks, first, last):
    """(3) Metres per second from the first click at 200 m or deeper to the first at 500 m or deeper."""
    inside = [(t, z) for t, z in clicks if first <= column(t / 3600) <= last]
    ends = [next((c for c in inside if c[1] >= level), None) for level in (TOP, BOTTOM)]
    if None in ends or ends[0][0] == ends[1][0]:
        return None
    return (ends[1][1] - ends[0][1]) / (ends[1][0] - ends[0][0])


def changes(speeds, called):
    """(5) Change in per cent of the log for each descent in `called` (positions), against its silent neighbours."""
    silent, result = [i for i in range(len(speeds)) if i not in called], []
    for i in sorted(called) if silent else []:
        near = [j for j in silent if j < i][-1:] + [j for j in silent if j > i][:1]
        change = 100 * log(speeds[i] / (sum(speeds[j] for j in near) / len(near)))
        result.append(max(-LIMIT, min(LIMIT, change)))
    return result


def tenths(speeds, called):
    return round(10 * sum(changes(speeds, called)))


def chance(whales, turned):
    """(6) Expected mean and share of all deals (or turns) with a mean as low as ours or lower."""
    total, ours, judged = Counter({0: 1}), 0, 0
    for speeds, called in whales.values():
        n = len(speeds)
        deals = ([{(i + k) % n for i in called} for k in range(n)] if turned
                 else map(set, combinations(range(n), len(called))))
        own, before, total = Counter(tenths(speeds, d) for d in deals), total, Counter()
        for a, ways in before.items():
            for b, more in own.items():
                total[a + b] += ways * more
        ours += tenths(speeds, called)
        judged += len(changes(speeds, called))
    ways = sum(total.values())
    return sum(s * w for s, w in total.items()) / ways / judged / 10, sum(w for s, w in total.items() if s <= ours) / ways


def summary(whales):
    found = [c for speeds, called in whales.values() for c in changes(speeds, called)]
    (expected, first), (expected2, second) = chance(whales, False), chance(whales, True)
    mean = sum(found) / len(found)
    text = (f"{len(found)} with a coda, {sum(c < 0 for c in found)} slower, change {mean:.2f}, expected {expected:.2f}, "
            f"chance {first:.5f}; turned: expected {expected2:.2f}, chance {second:.5f}")
    return len(found), mean, expected, first, second, text


def main(drawing, table):
    line, codas = read_drawing(drawing)
    clicks, whales, details = read_clicks(table), {}, []
    for whale in ZERO_KM:
        speeds, called, spans = [], set(), []
        for start, end in PIECES.get(whale, [(0, 99)]):
            low, high = column(start), column(end)
            for first, last in descents([p for p in line[whale] if low <= p[0] <= high]):
                v = speed(clicks[whale], first, last)
                if v is None:
                    continue
                if any(max(first, low) <= c <= min(last, high) and SURFACE < z < CODA_ABOVE for c, z in codas[whale]):  # (4)
                    called.add(len(speeds))
                speeds.append(v)
                spans.append((first, last))
        print(f"{whale}: {len(speeds)} descents with a speed, {len(called)} with a coda")
        if called and len(called) < len(speeds):
            whales[whale] = speeds, called
            details += [f"  {whale} descent {i + 1}, columns {spans[i][0]}-{spans[i][1]}: {speeds[i]:.3f} m/s, change {c:.1f}"
                        for i, c in zip(sorted(called), changes(speeds, called))]
    count, _, _, first, second, text = summary(whales)
    print("ALL:", text)
    print("deals:", " x ".join(f"C({len(s)},{len(c)})={comb(len(s), len(c))}" for s, c in whales.values()))
    below = True
    for date in sorted({w[:3] for w in ZERO_KM}):
        rest = summary({w: v for w, v in whales.items() if w[:3] != date})
        below &= rest[1] < rest[2]
        print(f"without {date}: {rest[-1]}")
    held = first <= LEVEL and second <= LEVEL and below  # (7)
    print("DECISION:", "no decision" if count < FEWEST else "held" if held else "not held")
    print("\n".join(details))


if __name__ == "__main__":
    main(*sys.argv[1:])
