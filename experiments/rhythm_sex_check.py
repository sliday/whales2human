"""Independent T-776 calculation from workbook, WAV overlap and source rows.

Pipe the --historical --tags --details run to stdin. No imports from the scorer.
"""
import argparse
import csv
import sys
import wave
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, islice, permutations
from pathlib import Path
from statistics import mean, median

import numpy as np
import openpyxl

FAMILY = {5130, 5560, 5561, 5563, 5722, 5703, 5727}
OTHER = {5151, 5562, 6035, 6058}
M = {5703, 5727, 6035, 6070}
JUNIOR = M | {6058}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def links(d):
    index = read(d / "borrow-links.csv")
    return {int(r["uid"]): (int(r["clip"]), int(r["group"])) for r in index
            if r["key"] in ("2", "3", "9") and r["clip"]}


def intervals(r):
    return [round(Decimal(str(r[f"ICI{i}"]))*10**9) for i in range(1, int(r["nClicks"]))]


def workbook(d):
    path = d / "Results.xlsx"
    assert sha256(path.read_bytes()).hexdigest() == "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    raw = book["allcodas"].values
    names = next(raw)
    data = {}
    for i, row in enumerate(islice(raw, 4930), 1):
        r = dict(zip(names, row))
        assert i == r["codaNUM2018"]
        data[i] = (r["Date"].date().isoformat(), r["REC"], r["IDN"], intervals(r))
    book.close()
    ok = {i for i, (_, _, w, _) in data.items() if w in FAMILY | OTHER}
    by_date = defaultdict(list)
    for i in ok:
        day, _, w, gaps = data[i]
        if len(gaps) >= 3:
            by_date[day, len(gaps)].append((i, w, gaps))
    for seq in by_date.values():
        for (i, a, x), (j, b, y) in combinations(seq, 2):
            if a != b and max(map(abs, np.subtract(x, y))) <= 2_000_000:
                ok -= {i, j}
    return data, ok


def clock(d, mapping, data):
    """Rebuild relative times by matching PCM, without using the link file's offsets."""
    hashes, blocks = [], defaultdict(dict)
    for k, (number, block) in sorted(mapping.items(), key=lambda x: x[1]):
        file = d / "S07" / f"{number}.wav"
        hashes.append(sha256(file.read_bytes()).digest())
        with wave.open(str(file)) as f:
            assert f.getsampwidth() == 2
            blocks[block][k] = (f.getframerate(), f.getnchannels(), f.readframes(f.getnframes()))
    assert sha256(b"".join(hashes)).hexdigest() == "763999c81ba18cb89ccf01decba80b31d911eeae2240cfe26d6a279dd44e34f7"
    # Two disconnected pairs in unscored fragments, as in T-535. Negative keys
    # denote unindexed audio used only to measure elapsed time.
    for block, number, pin in [
        (577, 1466, "77935d2f28a10da063e50c962973f4a15219e1d5e9b2087645d0be7a27c09c70"),
        (634, 1472, "5e8c6a7a3dd014276665f270b50f146023c81d8445aa52079f42949b19444f87")
    ]:
        path = d / "S07" / f"{number}.wav"
        assert sha256(path.read_bytes()).hexdigest() == pin
        with wave.open(str(path)) as f:
            blocks[block][-number] = f.getframerate(), f.getnchannels(), f.readframes(f.getnframes())
    times, peaks = {}, {}
    durations = Counter()
    for block, pieces in blocks.items():
        assert len({data[k][:2] for k in pieces if k > 0}) == 1
        (rate, ch), = {(r, c) for r, c, _ in pieces.values()}
        edge = []
        for i, j in permutations(pieces, 2):
            a, b = pieces[i][2], pieces[j][2]
            head = b[:2*ch*(rate//100)]
            start = a.find(head)
            if start >= 0:
                assert a.count(head) == 1 and start % (2*ch) == 0
                n = min(len(a)-start, len(b))
                assert a[start:start+n] == b[:n]
                edge.append((i, j, start//(2*ch)))
        pos = {min(pieces): 0}
        for _ in pieces:
            for i, j, delta in edge:
                if i in pos:
                    pos[j] = pos[i]+delta
                if j in pos:
                    pos[i] = pos[j]-delta
        assert set(pos) == set(pieces) and all(pos[j]-pos[i] == dt for i, j, dt in edge)
        for k, p in pos.items():
            if k < 0:
                continue
            times[k] = round((p-min(pos.values()))*1e9/rate)
            raw = np.frombuffer(pieces[k][2], "<i2").reshape(-1, ch).astype(int)
            assert ch == 2
            target = (1+sum(data[k][3])/1e9)*rate
            durations[abs(len(raw)-target) <= 1] += 1
            dx = np.abs(np.diff(raw, axis=0, prepend=raw[:1]))
            peaks[k] = []
            for t in np.cumsum([500_000_000] + data[k][3][:3]):
                windows = []
                for j in range(-10, 11):
                    z = t + j*15_000_000
                    left = ((z-2_000_000)*rate+999_999_999)//10**9
                    right = (z+2_000_000)*rate//10**9+1
                    windows.append(dx[left:right].max(axis=0))
                # Evaluate every position against the other 20, including the nominal centre.
                scores = np.array(windows)
                other = np.array([np.delete(scores, j, axis=0) for j in range(21)])
                peaks[k].append((scores > np.sort(other, axis=1)[:, -2]) &
                                (scores > 3*np.median(other, axis=1)))
    print("duration within one sample", dict(durations))
    expected = {int(r["uid"]): int(r["relative_ns"]) for r in read(d / "borrow-links.csv")
                if int(r["uid"]) in mapping}
    for block in blocks.values():
        offsets = [expected[k]-times[k] for k in block if k > 0]
        assert max(offsets)-min(offsets) <= 1
    print("verified clocks", len(blocks), len(times))
    return times, peaks


def templates(data, ok):
    train = sorted(k for k in ok if data[k][0].startswith("2005") and data[k][2] in FAMILY
                   and len(data[k][3]) >= 3 and min(data[k][3][:3]) >= 15_000_000)
    x = np.array([data[i][3][:3] for i in train])
    people = np.array([data[i][2] for i in train])
    features = np.column_stack((x/x.sum(1)[:, None], x.sum(1)))
    means = {w: features[people == w].mean(0) for w in set(people)}
    female, male = (np.mean([v for w, v in means.items() if (w in M) == m], axis=0)
                    for m in (False, True))

    def predict(gaps):
        s = sum(gaps[:3])
        f = np.array([v/s for v in gaps[:3]] + [s])
        projection = (f-(female+male)/2)*(male-female)
        return int(sum(projection[:3]) > 0), int(projection[3] > 0)

    def history(g):
        nearest = np.argsort(np.abs(x[:, :2]-g[:2]).sum(1), kind="stable")[:15]
        return np.median(x[nearest, 2])/1e6

    return predict, history


def tags(d):
    roster = {"114b": (5987, "2014-04-24", 23360), "119b": (5759, "2014-04-29", 31590),
              "061b": (5586, "2015-03-02", 26800), "078c": (6070, "2015-03-19", 10**6),
              "085a": (5151, "2015-03-26", 34230), "090a": (5560, "2015-03-31", 10**6)}
    index = defaultdict(list)
    for r in read(d / "retag.csv"):
        if r["Tag"][2:] in roster:
            index[r["Tag"]].append((round(Decimal(r["TsTo"])*10**9),
                                    intervals_prefix(r), float(r["Focal"]), int(r["IDN"])))
    data, times, ok = {}, {}, set()
    source = read(d / "S01/sperm-whale-dialogues.csv")
    credits = defaultdict(list)
    for r in source:
        if r["Whale"] == "1" and int(r["nClicks"]) >= 4 and r["REC"][2:5] in {t[:3] for t in roster}:
            credits[r["REC"][2:5]].append((r["REC"][:6], intervals(r)))
    for k, r in enumerate(source, 2):
        rec = r["REC"]
        if rec[2:6] not in roster:
            continue
        w, day, end = roster[rec[2:6]]
        onset = round(Decimal(r["TsTo"])*10**9)
        g = intervals(r)
        focal = r["Whale"] == "1"
        data[k] = day, rec, w if focal else -int(r["Whale"]), g
        times[k] = onset
        n = 2 if focal else 3
        if len(g) < n or min(g[:n]) < 15_000_000 or onset+sum(g[:n]) >= (end-int(focal))*10**9:
            continue
        if focal and len(g) >= 3 and any(
                rec[:6] != tag and len(v) == len(g) and all(abs(u-z) <= 2_000_000 for u, z in zip(g, v))
                for tag, v in credits[rec[2:5]]):
            continue
        flags = [(f, i) for t, v, f, i in index[rec[:6]] if abs(t-onset) <= 10**6 and len(v) >= n
                 and max(abs(x-y) for x, y in zip(g[:n], v)) <= 10**6]
        if flags == [(focal, w if focal else 0)]:
            ok.add(k)
    return data, times, ok


def intervals_prefix(row):
    return [round(Decimal(row[f"ICI{i}"])*10**9) for i in range(1, min(4, int(row["nClicks"])))]


def pairings(data, times, ok, groups, tagged):
    found = {}
    for keys in groups.values():
        arrivals = {i: np.cumsum([times[i]]+data[i][3]) for i in keys}
        starts = Counter(times[i] for i in keys)

        def clean(i, n, decision):
            return not any(j != i and t <= decision and np.min(np.abs(arrivals[i][:n]-t)) <= 2_000_000
                           for j in keys for t in arrivals[j] if times[i]-2_000_000 <= t <= decision)

        for b in keys:
            _, _, wb, y = data[b]
            if b not in ok or wb <= 0 or len(y) < 3 or min(y[:2]) < 15_000_000:
                continue
            candidates = [a for a in keys if 0 < times[b]-times[a] <= 2*10**9]
            if not candidates:
                continue
            a = max(candidates, key=times.get)
            _, _, wa, x = data[a]
            if a not in ok or wa == wb or (tagged and wa > 0) or len(x) < 3 or min(x[:3]) < 15_000_000:
                continue
            t = arrivals[b][2]
            if starts[times[a]] + starts[times[b]] != 2 or t-arrivals[a][3] < 10**8:
                continue
            if clean(a, 4, t) and clean(b, 3, t):
                past = [i for i in keys if i in ok and data[i][2] == wb and len(arrivals[i]) >= 4
                        and min(data[i][3][:3]) >= 15_000_000 and arrivals[i][3] < times[a]
                        and times[a]-times[i] <= 30*10**9 and clean(i, 4, times[a])]
                found[a, b] = max(past, key=times.get, default=0)
    return found


def recount(data, ok, expected, predict, tagged):
    marks = {}
    recs = defaultdict(lambda: defaultdict(list))
    for k in sorted(ok):
        day, rec, w, g = data[k]
        if w <= 0 or len(g) < 3 or min(g[:3]) < 15_000_000:
            continue
        label = "wearer" if tagged else ("fit" if day.startswith("2005") else "U" if w in OTHER else "later-F")
        votes = predict(g)
        marks[label, k] = (day, w, *votes)
        if label == "U":
            recs[day, rec][w].append(votes[0])
    assert marks == expected
    for (day, _), block in sorted(recs.items()):
        if 6035 in block and len(block) > 1:
            print("shared", day, [(i, sum(v), len(v)) for i, v in sorted(block.items())])
    for label in sorted(set(z for z, _ in marks)):
        s = defaultdict(list)
        for (z, _), (day, w, a, b) in marks.items():
            if z == label:
                s[w].append(a == (w in M))
        print("verified", label, sum(map(len, s.values())),
              float(mean(mean(mean(v) for i, v in s.items() if (i in M) == m) for m in (True, False))))


def verify(data, pairs, cases, predict, history, peaks=None):
    assert set(pairs) == set(cases), set(pairs) ^ set(cases)
    results = defaultdict(list)
    support = defaultdict(list)
    for (a, b), prior in pairs.items():
        row = cases[a, b]
        day, _, u, x = data[a]
        _, _, v, y = data[b]
        assert day == row[1] and [u, v, prior] == list(map(int, row[5:8]))
        h = history(y)
        if prior:
            h = (3*h + data[prior][3][2]/1e6)/4
        p = (3*h + sum(y[:2])*x[2]/sum(x[:2])/1e6)/4
        r, s = predict(x)
        match = r == (v in M)
        assert int(row[10]) == match
        estimates = [h, y[1]/1e6, p, p if match else h, h if match else p, p if s == (v in M) else h]
        if peaks is not None:
            estimates.extend(p if (u in g) == (v in g) else h for g in (M, JUNIOR))
            support[day].append(peaks[a]+peaks[b])
        obs = y[2]/1e6
        errors = [abs(z-obs) for z in estimates]
        np.testing.assert_allclose([obs, *estimates, *errors], list(map(float, row[11:])), rtol=0, atol=6e-9)
        results[day].append(errors+[min(errors[0], errors[2])])
    print("dates", {k: len(v) for k, v in results.items()}, "losses and oracle",
          np.mean([np.mean(v, axis=0) for v in results.values()], axis=0))
    if peaks is not None:
        for day, block in support.items():
            hits = np.array(block)
            print(day, "supported marks by channel", hits[:, :, 10].sum(axis=(0, 1)),
                  "mean displaced", np.delete(hits, 10, axis=2).sum(axis=(0, 1, 2))/20,
                  "all inputs", hits[:, :7, 10].all(axis=1).sum(axis=0),
                  "all marks", hits[:, :, 10].all(axis=1).sum(axis=0))


def main():
    if not __debug__:
        raise ValueError("Run without -O")
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--list", action="store_true")
    args = p.parse_args()
    d = args.root
    mapping = links(d)
    if args.list:
        print(*(i for i, _ in sorted(mapping.values())), 1466, 1472, sep="\n")
        return
    labels = [{}, {}]
    cases = [{}, {}]
    for line in sys.stdin:
        r = line.split()
        if r[0] == "mark":
            k = r[1], int(r[2])
            labels[r[1] == "wearer"][k] = (r[3], *map(int, r[4:]))
        if r[0] == "case":
            block = cases[r[2].startswith("sw")]
            k = int(r[3]), int(r[4])
            assert k not in block, "Use --tags without --context"
            block[k] = r
    data, ok = workbook(d)
    predict, history = templates(data, ok)
    recount(data, ok, labels[0], predict, False)
    times, peaks = clock(d, mapping, data)
    groups = defaultdict(list)
    for k, (_, fragment) in mapping.items():
        groups[fragment].append(k)
    verify(data, pairings(data, times, ok, groups, False), cases[0], predict, history, peaks)
    data, times, ok = tags(d)
    recount(data, ok, labels[1], predict, True)
    groups.clear()
    for k, (_, rec, _, _) in data.items():
        groups[rec].append(k)
    verify(data, pairings(data, times, ok, groups, True), cases[1], predict, history)


if __name__ == "__main__":
    main()
