"""Second traversal. Read OOXML directly and enumerate forms before recording pairs."""
import hashlib
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import lcm
from pathlib import Path
from statistics import mean, median
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def records(path):
    pin = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError("Unexpected S28V bytes")
    with ZipFile(path) as book:
        text = ["".join(item.itertext()) for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        with book.open("xl/worksheets/sheet2.xml") as sheet:
            for _, node in ET.iterparse(sheet, events=["end"]):
                if not node.tag.endswith("}row"):
                    continue
                cells = {}
                for cell in node:
                    field = cell.attrib["r"].rstrip("0123456789")
                    value = cell.findtext("{*}v")
                    if value is not None:
                        cells[field] = text[int(value)] if cell.get("t") == "s" else value
                node.clear()
                if cells.get("G") in ("2019", "2020"):
                    yield cells


def screen(path):
    data = list(records(path))
    assert len(data) == 6181
    areas = defaultdict(set)
    prefixes = defaultdict(set)
    pool = []
    rejected = set()
    for r in data:
        day = "-".join(r[x].zfill(2) for x in "GHI")
        rec = r["B"]
        areas[rec].add(r["J"])
        digits = re.findall("[0-9]+", rec)
        j = next(i for i, word in enumerate(digits) if len(word) == 8)
        if digits[j] != day.replace("-", ""):
            rejected.add(rec)
        prefixes[digits[j], digits[j+1]].add(rec)
        length = int(r["M"])
        if 3 <= length <= 10:
            try:
                gaps = tuple(round(Q(str(float(r[k])))*10000000) for k in "OPQRSTUVW"[:length-1])
            except (ValueError, KeyError):
                continue
            if min(gaps) > 0:
                pool.append(((day, r["J"], int(r["L"])), rec, gaps))
    rejected.update(f for names in prefixes.values() if len(names) > 1 for f in names)
    rejected.update(f for f, locations in areas.items() if len(locations) > 1)
    repeats = Counter((g[0], x) for g, f, x in pool)
    return [(g, f, x, f not in rejected) for g, f, x in pool if repeats[g[0], x] == 1]


def index(data, mode):
    cells = defaultdict(list)
    for g, f, gaps, good in data:
        if mode != "all" and not good:
            continue
        mask = []
        secure = min(gaps) > 10000
        for gap in gaps:
            v = list(gaps)
            v.remove(gap)
            m = median([Q(z) for z in v])
            flag = Q(gap, 1) >= m * Q(3, 2)
            mask.append(int(flag))
            # A 1 ms error in both quantities moves the margin by at most 2.5 ms.
            margin = gap-m*Q(3, 2)
            secure &= margin >= 25000 if flag else margin < -25000
        if mode == "stable" and not secure:
            continue
        label = (1+len(gaps), () if mode.endswith("counts") else tuple(mask))
        cells[g, label, f].append(Q(sum(gaps)))
    output = defaultdict(dict)
    for (g, form, f), spans in cells.items():
        if mode == "two" and len(spans) < 2:
            continue
        output[g, form][f] = mean(spans) if mode.startswith("mean") else median(spans)
    return output


def replay(table, mode, restriction=False):
    # For every form first list its available file pairs. Only combine forms
    # from the same visit and the same unordered recording pair.
    x = []
    slices = []
    order = defaultdict(list)
    for (g, label), values in sorted(table.items()):
        starts = {}
        low = len(x)
        for name in sorted(values):
            starts[name] = len(x)
            x.append(values[name])
        slices.append((low, len(x)))
        for a, b in combinations(sorted(values), 2):
            order[g, a, b].append((label[0], starts[a], starts[b]))
    cases = defaultdict(list)
    for key, pool in order.items():
        for (n, i, j), (m, k, h) in combinations(pool, 2):
            if not restriction or n != m:
                cases[key].append((i, j, k, h))

    # Replace each rational by its exact ordinal for the randomization replay.
    ranks = {val: j for j, val in enumerate(sorted(set(x)))}
    obs = [ranks[v] for v in x]
    dates = Counter(g[0] for g, a, b in cases)
    coeff = lcm(*(len(v)*dates[k[0][0]] for k, v in cases.items()))
    terms, weights = [], []
    hist = Counter()
    pairs = []
    date_points = Counter()
    for (g, a, b), examples in cases.items():
        weight = coeff//(dates[g[0]]*len(examples))
        subtotal = 0
        for i, j, k, h in examples:
            sign = (obs[i]-obs[j])*(obs[k]-obs[h])
            score = 1+(sign > 0)-(sign < 0)
            hist[score] += 1
            subtotal += score
            terms.append((i, j, k, h, weight))
        weights.append(subtotal*weight)
        date_points[g[0]] += subtotal*weight
        pairs.append(Q(subtotal, 2*len(examples)))
    target = sum(weights)
    rates = [Q(target, 2*coeff*len(dates)), mean(pairs),
             Q(hist[2]*2+hist[1], 2*hist.total())]
    print("guard" if restriction else "all", len(dates), len(pairs), hist.total(),
          hist[2], hist[0], hist[1], *(round(float(100*u), 6) for u in rates))
    leave_one_out = [Q(target-v, 2*coeff*(len(dates)-1)) for v in date_points.values()]
    print("omit date", *(round(float(100*u), 6) for u in (min(leave_one_out), max(leave_one_out))))
    if mode == "shape":
        assert min(leave_one_out) > Q(1, 2)
    if mode == "shape" and not restriction:
        rng = random.Random(1882)
        exceed = 0
        for _ in range(1999):
            values = []
            for a, b in slices:
                v = obs[a:b]
                rng.shuffle(v)
                values.extend(v)
            trial = 0
            for i, j, k, h, weight in terms:
                sign = (values[i]-values[j])*(values[k]-values[h])
                trial += (1+(sign > 0)-(sign < 0))*weight
            exceed += trial >= target
        print("randomization", exceed)
        assert exceed == 161
    return len(dates), len(pairs), hist.total(), hist[2], round(float(100*rates[0]), 6)


if __name__ == "__main__":
    data = screen(Path(sys.argv[1]))
    assert len(data) == 6086 and sum(row[-1] for row in data) == 5786
    for mode in ("counts", "shape", "mean-counts", "mean", "stable", "two", "all"):
        print("analysis", mode)
        values = index(data, mode)
        a = replay(values, mode)
        if not mode.endswith("counts"):
            b = replay(values, mode, restriction=True)
        if mode == "shape":
            assert a == (44, 363, 1252, 766, 55.407982)
            assert b == (35, 233, 901, 574, 57.858486)
