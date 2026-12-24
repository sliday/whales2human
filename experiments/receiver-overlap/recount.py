"""Recount May matches and check all controlled placements from the waveform with FFT."""

from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product, combinations
from pathlib import Path
import subprocess
import sys
import csv

import numpy as np
from scipy import signal
import xlrd


def may(root, out):
    inputs = {
        p.name: p for sub in ("S04", "pair485", "receiver") for p in (root / sub).glob("sw140*")
    }
    marks = {}
    for name, p in inputs.items():
        if p.suffix != ".xls":
            continue
        sheet = xlrd.open_workbook(str(p)).sheet_by_index(0)
        for k in range(1, sheet.nrows):
            n = int(sheet.cell_value(k, 0))
            t = [round(v.value * 60000) for v in sheet.row(k)[4:] if v.value != ""]
            if n == len(t) and n >= 4 and min(np.diff(t)) > 0:
                marks[p.stem, k + 1] = np.array(t)

    def link(box):
        left = [k for k in marks if "140a" in k[0]]
        right = [
            k
            for k in marks
            if "140b" in k[0] and (not box or int(k[0].split("_")[-1]) in (19, 21, 26))
        ]
        hit = defaultdict(list)
        for u, v in product(left, right):
            if len(marks[u]) == len(marks[v]) and abs(np.diff(marks[v] - marks[u])).max() <= 120:
                hit[u].append(v)
                hit[v].append(u)
        clocks = defaultdict(dict)
        for u in left:
            if len(hit[u]) == 1:
                v = hit[u][0]
                if len(hit[v]) == 1:
                    clocks[u[0], v[0]][u, v] = marks[v][0] - marks[u][0]
        return {
            (u, v)
            for offsets in clocks.values()
            if len(offsets) >= 4
            for (u, v), d in offsets.items()
            if abs(d - np.median([w for pair, w in offsets.items() if pair != (u, v)])) <= 900
        }

    seven = link(True)
    complete = link(False)
    print("seven sheets", len(seven), "all sheets", len(complete), "lost", sorted(seven - complete))
    with (out / "S04-links.csv").open() as f:
        linked = list(csv.DictReader(f))
    assert complete == {((r["A"], int(r["rowA"])), (r["B"], int(r["rowB"]))) for r in linked}
    kept = set()
    for u, v in complete:
        offset = marks[v] - marks[u]
        if max(abs(offset - np.median(offset))) > 60:
            continue
        for j in range(len(offset)):
            assert all(
                min(abs(marks[w] - marks[a][j])) >= 1800
                for a in [u, v]
                for w in marks
                if w[0] == a[0] and a != w
            )
            kept.add((u, v, j))
    print("qualified by timing", len(kept))
    # Decode as signed 32-bit and use an independent direct numerator/denominator filter.
    bank = {}
    b, a = signal.butter(4, [1 / 15, 2 / 3], btype="bandpass")
    for s in {k[0] for pair in complete for k in pair}:
        raw = subprocess.check_output(
            ["ffmpeg", "-loglevel", "error", "-i", str(inputs[s + ".flac"]), "-f", "s32le", "-"]
        )
        bank[s] = signal.filtfilt(b, a, np.frombuffer(raw, "<i4").astype(float))

    def peak(ref, j):
        t = marks[ref][j]
        y = bank[ref[0]]
        u = t - 30 + int(np.argmax(np.abs(y[t - 30 : t + 31])))
        assert abs(y[u]) >= 8 * np.median(abs(y[u - 3000 : u + 3001]))
        return u, y[u - 720 : u + 721] / abs(y[u])

    def picks(z):
        f = np.fft.fft(z, 4096)
        ac = np.fft.ifft(f * f.conj()).real[60:601]
        return 60 + int(np.argmax(abs(ac))), 60 + int(np.argmax(ac))

    with (out / "placements.csv").open() as f:
        main = [r for r in csv.DictReader(f) if r["half"]]
    got = set()
    bycall = defaultdict(list)
    offsetcounts = defaultdict(Counter)
    n = 0
    for r in main:
        u, v = (r["A"], int(r["rowA"])), (r["B"], int(r["rowB"]))
        i, j, h = int(r["pos"]) - 1, int(r["dpos"]) - 1, int(r["ch"])
        lag = int(r["lag"])
        got.add((u, v, i, h, lag))
        target = [u, v][h]
        donor = (target[0], int(r[["donorA", "donorB"][h]]))
        t, x = peak(target, i)
        s, y = peak(donor, j)
        assert t == int(r["sample"]) and s == int(r["donor_sample"])
        clean, clean_pos = picks(x)
        delta = np.arange(-720, 721) - lag
        taper = 0.5 + 0.5 * np.cos(np.clip((abs(delta) - 300) * np.pi / 60, 0, np.pi))
        mix, pos = picks(x + taper * y[np.clip(delta + 720, 0, 1440)])
        assert mix == int(r["mixed"]) and clean == int(r["clean"])
        bycall[u].append([int(mix > 420) - int(clean > 420), int(pos > 420) - int(clean_pos > 420)])
        offsetcounts[abs(lag) > 420].update(["total"])
        if mix > 420 and clean <= 420:
            n += abs(mix - abs(lag)) <= 6
            offsetcounts[abs(lag) > 420].update(["new"])
    assert got == {
        (u, v, i, h, lag)
        for u, v, i in kept
        for h in range(2)
        for lag in range(-570, 571, 60)
        if abs(lag) >= 150
    }
    assert len(got) == len(main)
    scores = np.array([np.mean(seq, axis=0) for seq in bycall.values()])
    omit = np.array([np.delete(scores, k, axis=0).mean(axis=0) for k in range(len(scores))])
    print("FFT matches", len(got), "placements on", len(bycall), "codas. Within 0.1 ms", n)
    print("grouped by gap >7 ms", dict(offsetcounts))
    print(
        "absolute and positive lag picker change / omit range",
        scores.mean(axis=0),
        omit.min(axis=0),
        omit.max(axis=0),
    )
    print("codas with positive effect", sum(scores > 0))
    print("smallest/largest coda", scores.min(axis=0), scores.max(axis=0))


def loose(root, out):
    ticks = 10**16
    ms = ticks // 1000
    marks, day, tag, gaps = {}, {}, {}, {}
    bygroup = defaultdict(list)
    with (root / "S19A/sw103a.csv").open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            day[i] = r["Date"].replace("מרץ", "03").replace("מאי", "05")
            tag[i] = r["Tag"]
            n = int(r["nClicks"])
            times = [int(Decimal(r["TsTo"]) * ticks)]
            for k in range(1, min(41, n)):
                dt = int(Decimal(r[f"ICI{k}"]) * ticks)
                if dt <= 0:
                    break
                times.append(times[-1] + dt)
            marks[i] = times
            if len(times) == n and 3 <= n <= 40:
                gaps[i] = [y - x for x, y in zip(times, times[1:])]
                bygroup[day[i], n].append(i)
    anchors = []
    for group in bygroup.values():
        for i, j in combinations(group, 2):
            if tag[i] != tag[j] and max(abs(x - y) for x, y in zip(gaps[i], gaps[j])) <= 2 * ms:
                anchors.append((i, j))
    near = {}
    for i in {v for pair in anchors for v in pair}:
        other = [t for j in marks if tag[j] == tag[i] and i != j for t in marks[j]]
        near[i] = [min((abs(t - s) for s in other), default=1000 * ticks) for t in marks[i]]

    def opportunity(i, j, k):
        x, y = sorted((near[i][k], near[j][k]))
        return 2 * ms < x <= 10 * ms and y >= 30 * ms

    print(
        "loose S19A links / positions / one close and one distant",
        len(anchors),
        sum(len(marks[i]) for i, j in anchors),
        sum(opportunity(i, j, k) for i, j in anchors for k in range(len(marks[i]))),
    )
    # Can the eight relaxed positions establish a true change of overlap?
    partners = defaultdict(list)
    for i, j in anchors:
        partners[i, tag[j]].append(j)
        partners[j, tag[i]].append(i)
    for i, j in anchors:
        for k in range(len(marks[i])):
            if not opportunity(i, j, k):
                continue
            u, v = (i, j) if near[i][k] < near[j][k] else (j, i)
            _, w, a = min(
                (abs(x - marks[u][k]), w, b)
                for w in marks
                if w != u and tag[w] == tag[u]
                for b, x in enumerate(marks[w])
            )
            support = [
                (h, g)
                for h, g in anchors
                if tag[h] == tag[i]
                and tag[g] == tag[j]
                and h != i
                and g != j
                and max(abs(marks[h][0] - marks[i][0]), abs(marks[g][0] - marks[j][0]))
                <= 120 * ticks
                and abs(marks[h][0] - marks[i][0] - marks[g][0] + marks[j][0]) <= 100 * ms
            ]
            print(
                "loose near/far/position",
                u,
                v,
                k + 1,
                "n",
                len(marks[i]),
                "matches",
                len(partners[i, tag[j]]),
                len(partners[j, tag[i]]),
                "clock support",
                len(support),
                "competitor",
                w,
                "position",
                a + 1,
                "other links",
                partners[w, tag[v]],
            )
    with (out / "S19A-links.csv").open() as f:
        saved = list(csv.DictReader(f))
    for r in saved:
        i, j, k = int(r["rowA"]), int(r["rowB"]), int(r["position"]) - 1
        assert (min(i, j), max(i, j)) in anchors
        assert not opportunity(i, j, k)
    print(
        "Recounted all",
        len(saved),
        "S19A position pairs. No qualifying crossover among frozen links.",
    )


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    may(root, out)
    loose(root, out)
