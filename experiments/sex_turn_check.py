"""Independent T-535 recount from the workbook and uncompressed WAV samples."""
import argparse
import csv
import hashlib
import itertools
import math
import statistics
import sys
import wave
from array import array
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import openpyxl


def records(folder, years):
    book = folder / "Results.xlsx"
    assert hashlib.sha256(book.read_bytes()).hexdigest() == (
        "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")
    w = openpyxl.load_workbook(book, data_only=True, read_only=True)
    data = w["allcodas"].values
    h = next(data)
    calls, ids, dates, recs = {}, {}, {}, {}
    for i, line in enumerate(itertools.islice(data, 4930), 1):
        r = dict(zip(h, line))
        if r["Unit"] not in ("F", "U") or r["Date"].year > max(years):
            continue
        assert r["codaNUM2018"] == i
        dates[i] = r["Date"].date()
        ids[i] = str(r["IDN"])
        recs[i] = r["REC"]
        calls[i] = [Fraction(str(r[f"ICI{j}"]))*1000 for j in range(1, r["nClicks"])]
    w.close()
    return calls, ids, dates, recs


def links(folder, years):
    groups = defaultdict(dict)
    index = folder / "borrow-links.csv"
    if hashlib.sha256(index.read_bytes()).hexdigest() != (
            "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466"):
        raise ValueError("Check the #486 index revision")
    with index.open() as f:
        for r in csv.DictReader(f):
            key = int(r["key"])
            if r["clip"] and (key in (1, 4, 10, 11) or (2010 in years and key in (2, 3, 9))):
                groups[int(r["group"])][int(r["uid"])] = int(r["clip"])
    return groups


def align(clips, unit, rate):
    """Solve for relative frame positions without consulting the index clock."""
    start = {min(clips): 0}
    edges = {}
    for i, j in itertools.permutations(clips, 2):
        needle = clips[j][:unit*(rate//100)]
        pos = clips[i].find(needle)
        if pos < 0:
            continue
        assert pos % unit == 0 and clips[i].find(needle, pos+1) == -1
        n = min(len(clips[i])-pos, len(clips[j]))
        assert clips[i][pos:pos+n] == clips[j][:n]
        edges[i, j] = pos//unit
    while len(start) < len(clips):
        old = len(start)
        for (i, j), delta in edges.items():
            if i in start:
                start[j] = start[i]+delta
            elif j in start:
                start[i] = start[j]-delta
        assert len(start) > old, f"Unresolved PCM group {list(clips)}"
    assert all(start[j]-start[i] == d for (i, j), d in edges.items())
    return {i: Fraction(t*1000, rate) for i, t in start.items()}


def archive(folder, groups, scored):
    """Look for a missing or differently grouped view touching a scored fragment."""
    audio, starts = {}, defaultdict(list)
    digest = hashlib.sha256()
    for i in range(1, 1502):
        path = folder / "S07" / f"{i}.wav"
        digest.update(hashlib.sha256(path.read_bytes()).digest())
        with wave.open(str(path)) as f:
            rate, size = f.getframerate(), f.getnchannels()*f.getsampwidth()
            x = f.readframes(f.getnframes())
        audio[i] = rate, size, x
        # A 10 ms overlap includes a point on the other file's 5 ms grid.
        for p in range(0, (rate//200)*size, size):
            key = x[p:p+8*size]
            if len(set(key)) >= 4:  # ignore flat padding
                starts[rate, size, key].append((i, p))
    assert digest.hexdigest() == "69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea"
    label = {clip: g for g in scored for clip in groups[g].values()}
    edges = defaultdict(set)
    for i, (rate, size, x) in audio.items():
        for t in range(0, len(x)-8*size+1, (rate//200)*size):
            for j, p in starts.get((rate, size, x[t:t+8*size]), ()):
                offset = t-p
                if i == j or offset < 0:
                    continue
                y = audio[j][2]
                n = min(len(y), len(x)-offset)
                if n >= rate//100*size and x[offset:offset+n] == y[:n] and len(set(y[:n])) >= 16:
                    edges[i].add(j)
                    edges[j].add(i)
                    assert label.get(i) == label.get(j), (i, j)
    print("Scored groups without an outside match", len(scored))
    for a, b in [(577, 678), (634, 636)]:
        print("Shared neighbors", a, b, sorted(edges[a] & edges[b]))


def peaks(raw, channels, rate, gaps):
    x = array("h", raw)
    if sys.byteorder != "little":
        x.byteswap()
    x = x[::channels]
    out = []
    for t in itertools.accumulate(gaps[:2], initial=500):
        heights = []
        for shift in range(-150, 151, 15):
            c = Fraction((t+shift)*rate, 1000)
            radius = Fraction(rate, 500)
            heights.append(max(abs(x[m]-x[m-1])
                               for m in range(math.ceil(c-radius), math.floor(c+radius)+1)))
        out.append([sum(y < h for y in heights) >= 19 and
                    h > 3*statistics.median(heights[:k]+heights[k+1:])
                    for k, h in enumerate(heights)])
    return out


def rescue(raw, rate, channels, a, b, gaps):
    """Post hoc. Search all translations on the frame grid, even using B3."""
    import numpy as np

    found = [False, False]
    width, radius = round(rate/250), rate//500
    for ch in range(channels):
        near = {}
        for i in (a, b):
            x = np.frombuffer(raw[i], dtype="<i2")[ch::channels].astype(int)
            dx = np.abs(np.diff(x, prepend=x[0]))
            background = np.median(dx[:len(dx)//width*width].reshape(-1, width).max(axis=1))
            # At every frame, is there a loud sample within 2 ms?
            acc = np.cumsum(np.pad(dx > 3*background, (radius+1, radius)))
            near[i] = acc[2*radius+1:] > acc[:-2*radius-1]
        for scale in (1, Fraction(147, 160), Fraction(160, 147)):
            for rev in (0, 1):
                # Each file has nominal onset at 500 ms, so a common shift
                # corresponds to the same frame index in both files.
                tracks = []
                for i in (a, b):
                    x, y = gaps[i][:2]
                    for t in (0, y if rev else x, x+y):
                        tracks.append(near[i][round(t*rate*scale/1000):])
                n = min(map(len, tracks))
                found[rev] |= bool(np.logical_and.reduce([v[:n] for v in tracks]).any())
    return tuple(found)


def rebuild(folder, years, groups):
    gaps, ids, dates, recs = records(folder, years)
    male = {"5727", "5703", "6035"}
    roster = male | set("5130 5560 5561 5563 5722 5151 5562 6058".split())
    eligible = {i for i in ids if ids[i] in roster}
    bad = {i for i in eligible for j in eligible
           if ids[i] != ids[j] and dates[i] == dates[j] and len(gaps[i]) == len(gaps[j]) >= 3
           and all(abs(x-y) <= 2 for x, y in zip(gaps[i], gaps[j]))}
    eligible -= bad
    cases, support, spans, digests, possible = {}, {}, Counter(), {}, {}
    for group, mapping in groups.items():
        assert len({recs[i] for i in mapping}) == 1
        raw = {}
        formats = set()
        for i, clip in mapping.items():
            path = folder / "S07" / f"{clip}.wav"
            digests[clip] = hashlib.sha256(path.read_bytes()).digest()
            with wave.open(str(path)) as f:
                channels, rate = f.getnchannels(), f.getframerate()
                formats.add((channels, rate))
                assert f.getsampwidth() == 2
                raw[i] = f.readframes(f.getnframes())
                err = abs(f.getnframes() - (1 + sum(gaps[i])/1000)*rate)
                spans[dates[i].year, err <= 1 + rate/10000] += 1
        assert len(formats) == 1
        if len({ids[i] for i in mapping if i in eligible}) < 2:
            continue  # No pair of roster IDs in this fragment, regardless of offsets.
        begin = align(raw, channels*2, rate)
        clicks = {i: list(itertools.accumulate(gaps[i], initial=t)) for i, t in begin.items()}
        for b in mapping:
            # Work back from B and take the unique nearest predecessor, including unknowns.
            earlier = [i for i in mapping if begin[i] < begin[b]]
            if not earlier or b not in eligible or len(gaps[b]) < 2:
                continue
            a = max(earlier, key=begin.get)
            if a not in eligible or ids[a] == ids[b] or begin[b]-begin[a] > 2000:
                continue
            if any(list(begin.values()).count(begin[i]) > 1 for i in (a, b)):
                continue
            if len(gaps[a]) < 2 or min(gaps[a][:2]+gaps[b][:1]) < 15:
                continue
            if clicks[b][1] - clicks[a][2] < 100:
                continue
            known = [(i, x) for i in mapping for x in clicks[i] if x <= clicks[b][1]]
            if any(i != j and abs(x-y) <= 2 for i, x in known for j, y in known
                   if (i == a and x <= clicks[a][2]) or i == b):
                continue
            hist = sorted((j for j in eligible if dates[j] < dates[b] and ids[j] == ids[b]),
                          key=lambda j: (abs(gaps[j][0]-gaps[b][0]), j))[:15]
            first, target = gaps[b][:2]
            base = statistics.median(gaps[j][1] for j in hist) if len(hist) >= 5 else first
            same = (ids[a] in male) == (ids[b] in male)
            stage = same != ("6058" in (ids[a], ids[b]))
            ratio = gaps[a][1]/gaps[a][0]
            d = first * (ratio-1)/(2*ratio+2)
            forecasts = (first, first+d*same, first+d, first+d*(not same),
                         first+d*stage, base, max(0, base+d*same))
            cases[a, b] = (group, dates[b], target, forecasts, ids[a], ids[b], begin[b]-clicks[a][2])
            marks = peaks(raw[a], channels, rate, gaps[a])+peaks(raw[b], channels, rate, gaps[b])
            support[a, b] = list(zip(*marks))
            possible[a, b] = rescue(raw, rate, channels, a, b, gaps)
    for year in years:
        subset = [c for c in digests if (c <= 292) == (year == 2005)]
        digest = hashlib.sha256(b"".join(digests[i] for i in sorted(subset))).hexdigest()
        assert digest == {2005: "219fb6a7eea06c4029fca74b5bc09ce6c479397be2d380ff4b8b5fc897df9591",
                          2010: "763999c81ba18cb89ccf01decba80b31d911eeae2240cfe26d6a279dd44e34f7"}[year]
    print("duration checks by year", dict(spans))
    return cases, support, possible


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--all", action="store_true")
    p.add_argument("--archive", action="store_true", help="audit all 1,501 S07 files")
    p.add_argument("--list", action="store_true", help="print required WAV numbers and exit")
    args = p.parse_args()
    years = [2005, 2010] if args.all else [2005]
    groups = links(args.folder, years)
    if args.list:
        clips = sorted(c for m in groups.values() for c in m.values())
        print(*(range(1, 1502) if args.archive else clips), sep="\n")
        return
    if not __debug__:
        raise RuntimeError("Run without -O so checks are enabled")
    cases, tests, possible = rebuild(args.folder, years, groups)

    # Only now compare with the CSV/index scorer.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import sex_turn as primary
    rows = primary.select(primary.inputs(args.folder, args.all))
    assert len(cases) == len(rows)
    for t in rows:
        key = t.a.key, t.b.key
        group, date, y, preds, a, b, lead = cases[key]
        assert (t.a.whale, t.b.whale) == (a, b) and abs(lead*1_000_000 - t.lead) <= 1
        assert t.group == group and str(date) == t.b.day and y*1_000_000 == t.b.gaps[1]
        assert max(abs(x - f/1e6) for x, f in zip(preds, t.forecasts())) < 1e-8
        print(date, group, *key, "".join(str(int(v)) for v in tests[key][10]),
              "any shift, reversed", *possible[key])
    print("verified", len(cases), "forecasts")
    losses = defaultdict(list)
    for _, day, y, preds, *_ in cases.values():
        losses[day].append([abs(f-y) for f in preds])
    by_day = [list(map(statistics.mean, zip(*v))) for v in losses.values()]
    means = [statistics.mean(col) for col in zip(*by_day)]
    assert all(abs(x-y) < 1e-8 for x, y in zip(means, primary.scores(rows)))
    print("workbook MAE", *(f"{float(x):.6f}" for x in means))
    for day in sorted({t.b.day for t in rows}):
        sample = [t for t in rows if t.b.day == day]
        grids = [tests[t.a.key, t.b.key] for t in sample]
        print(day, "any shift, reversed", *map(sum, zip(*(possible[t.a.key, t.b.key] for t in sample))))
        for n in (5, 6):
            good = [t for t, g in zip(sample, grids) if all(g[10][:n])]
            shifted = sum(all(v[:n]) for g in grids for k, v in enumerate(g) if k != 10)
            print(day, n, "marks", len(good), "/", len(sample), "shifted", shifted, "/", 20*len(sample))
    for n in (5, 6):
        primary.report(f"supported {n}", [t for t in rows if all(tests[t.a.key, t.b.key][10][:n])])
    if args.archive:
        archive(args.folder, groups, {t.group for t in rows})


if __name__ == "__main__":
    main()
