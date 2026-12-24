"""Inspect the closest calls on other sensors and at finite waveform landmarks."""

import argparse
from collections import Counter, defaultdict
import csv
import json
import sys
from pathlib import Path
from statistics import median
import numpy as np
from scipy.signal import butter, sosfiltfilt, resample_poly

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohorts import checked, manifest, may, U, sheets, load
from acoustics import decode
from wavecheck import raw_peak, align, index


def measurements(root, stem, output):
    pins = manifest("may-audio.sha256")
    pins.update(manifest("third-pulse-views.sha256"))
    name = "S04/" + stem + ".flac"
    fs, x = decode(checked(root / name, pins[name]))
    for a, b in ((2000, 20000), (4000, 18000)):
        y = abs(
            sosfiltfilt(butter(4, [a, b], fs=fs, btype="bandpass", output="sos"), x)
        )
        floor = 8 * np.median(y)
        for k in output:
            right = round(fs * k)
            w = round(fs * 0.002)
            if right - w < 1 or right + w >= len(y):
                continue
            j = right - w + int(np.argmax(y[right - w : right + w + 1]))
            h = round(fs * 0.0005)
            output[k].append(
                (
                    j / fs,
                    bool(y[j] >= floor),
                    bool(max(abs(x[j - h : j + h + 1])) >= 0.999),
                )
            )


def compare(root):
    cases = may(root)
    book = {
        s["stem"]: {
            r["line"]: np.array(sorted(map(float, r["times"])))
            for r in s["rows"]
            if r["times"]
        }
        for s in sheets(root, True)
    }
    tasks = defaultdict(list)
    shifts = [i / 1000 for i in range(-50, 51, 5)]
    for i, k in enumerate(cases.first):
        t = cases.times[k]
        choice = [n for marks, n in cases.other[cases.idx[k]] if t - U <= marks[0] < t]
        if len(choice) == 1:
            tasks[cases.idx[k]].append((choice[0], int(cases.target[i])))
    result = defaultdict(Counter)
    for stem, work in tasks.items():
        requests = {
            m + d: []
            for a, b in work
            for m in [*book[stem][a][:3], book[stem][b][0]]
            for d in shifts
        }
        measurements(root, stem, requests)
        rec = stem[:5]
        for a, b in work:
            for order in [2, 3]:
                u = book[stem][a]
                if len(u) < order:
                    continue
                marks = [(a, u[0]), (a, u[order - 1]), (b, book[stem][b][0])]
                r = result[f"{rec}_{order}"]
                r["joins"] += 1
                if marks[1][1] <= marks[2][1]:
                    continue
                r["early"] += 1
                if any(
                    any(abs(t - v) < 0.010 for v in ts)
                    for n, t in marks
                    for m, ts in book[stem].items()
                    if n != m
                ):
                    r["ambiguous"] += 1
                    continue
                r["isolated"] += 1
                for d in shifts:
                    hits = [requests[t + d] for n, t in marks]
                    if any(len(h) != 2 for h in hits):
                        continue
                    if not all(
                        ha[0] - hb[0] > 0.020 for ha, hb in zip(hits[1], hits[2])
                    ):
                        continue
                    if not all(v[1] for h in hits for v in h):
                        continue
                    pfx = "moved" if d else "real"
                    r[pfx + "_allow_clip"] += 1
                    if all(not v[2] for h in hits for v in h):
                        r[pfx + "_strict"] += 1
    clips = {}
    for a, b, offset in [(15, 19, 1.19), (16, 21, 18.28)]:
        left, right = f"sw140a_Coda_{a}", f"sw140b_Coda_{b}"
        views = [book[left], book[right]]

        def link(x, y, mask=0, ref=None):
            if len(x) != len(y):
                return False
            d = y[mask:] - x[mask:]
            if ref is None:
                return (
                    len(d) >= 2
                    and abs(abs(d[0]) - offset) <= 0.100
                    and np.max(abs(np.diff(d))) <= 0.002
                )
            return (
                len(d) >= 2 and abs(np.median(d) - ref) <= 0.020 and np.ptp(d) <= 0.004
            )

        def relations(mask=0, ref=None):
            return {
                i: [j for j, z in views[1].items() if link(x, z, mask, ref)]
                for i, x in views[0].items()
            }

        matches = relations()
        events = []
        for A, B in tasks[left]:
            offsets = [
                float(views[1][rr[0]][0] - views[0][i][0])
                for i, rr in matches.items()
                if i not in (A, B) and len(rr) == 1
            ]
            ref = median(offsets) if len(offsets) >= 3 else None
            muted = (
                [relations(k, ref)[j] for k, j in ((3, A), (1, B))]
                if ref is not None
                else [[], []]
            )
            item = {
                "A": A,
                "B": B,
                "anchors": len(offsets),
                "lag": ref,
                "left_ms": [
                    float((v - views[0][B][0]) * 1000) for v in views[0][A][1:3]
                ],
            }
            for lab, links in (("whole", [matches[A], matches[B]]), ("masked", muted)):
                res = {"candidates": [len(q) for q in links]}
                if all(len(q) == 1 for q in links) and links[0] != links[1]:
                    ar, br = [q[0] for q in links]
                    x, y = views[1][ar], views[1][br]
                    spread = abs((x[0] - views[0][A][0]) - (y[0] - views[0][B][0]))
                    res.update(
                        a=ar,
                        b=br,
                        offset_spread_ms=1000 * spread,
                        pass_offset=bool(spread <= 0.020),
                    )
                    if spread <= 0.020:
                        p = {v: [] for v in [*x[:3], y[0]]}
                        measurements(root, right, p)
                        res.update(
                            right_ms=[1000 * (v - y[0]) for v in x[1:3]],
                            right_peak_ms=[
                                [1000 * (q[0] - r[0]) for q, r in zip(p[v], p[y[0]])]
                                for v in x[1:3]
                            ],
                            strong=[all(q[1] for q in p[v]) for v in (*x[:3], y[0])],
                            clipped=[any(q[2] for q in p[v]) for v in (*x[:3], y[0])],
                        )
                item[lab] = res
            events.append(item)
        clips[left] = dict(
            unique=sum(len(v) == 1 for v in matches.values()), events=events
        )
    return dict(checks=result, two_tags=clips)


def independent_delay(x, bands):
    # A different delay estimator on the first mark only.
    k = 60000
    y = sosfiltfilt(
        butter(4, [2000, 45000], fs=120000, btype="bandpass", output="sos"),
        x.astype(float) / 32768,
        axis=0,
    )
    peak = k - 240 + int(np.argmax(abs(y[k - 240 : k + 241]).sum(axis=1)))
    ar = resample_poly(
        y[peak - 120 : peak + 120] * np.hanning(240)[:, None], 8, 1, axis=0
    )
    left = ar[40:-40, 0]
    lags = range(-38, 39)
    vals = [
        (left @ ar[40 + j : len(ar) - 40 + j, 1])
        / (np.linalg.norm(left) * np.linalg.norm(ar[40 + j : len(ar) - 40 + j, 1]))
        for j in lags
    ]
    i = int(np.argmax(vals))
    if i in [0, len(vals) - 1] or vals[i] < 0.7:
        return None
    offset = (
        0.5 * (vals[i - 1] - vals[i + 1]) / (vals[i - 1] + vals[i + 1] - 2 * vals[i])
    )
    return (i - 38 + offset) * 1e6 / (8 * 120000)


def check12(root, out):
    src = load("stereo_caller_label")
    src.verify(root)
    rows = src.load_rows(root / src.S19A_NAME)
    clips = {r["line"]: (n, r) for n, r in src.join_clips(rows)}
    found = []
    with (out / "sample-audit.csv").open() as f:
        for row in csv.DictReader(f):
            if row["k"] != "2" or row["strong"] != "1":
                continue
            i, j = int(row["A"]), int(row["B"])
            (a, ra), (b, rb) = clips[i], clips[j]
            x, ax = raw_peak(root / "S07" / f"{a}.wav")
            y, ay = raw_peak(root / "S07" / f"{b}.wav")
            off, n = align(x, y)

            # Re-index the timing from mic two without a filter-derived common peak.
            def mic2(raw, k):
                return (
                    k
                    + int(np.argmax(abs(raw[k - 240 : k + 241, 1].astype(float))))
                    - 240
                )

            shift = (mic2(x, index(ra, 1)) - mic2(y, index(rb, 0)) - off) / 120
            t1, t2 = independent_delay(x, ax), independent_delay(y, ay)
            found.append(
                dict(
                    a=i,
                    b=j,
                    difference=None if t1 is None or t2 is None else abs(t1 - t2),
                    mic2_ms=shift,
                )
            )
    return dict(
        n=len(found),
        confirmed4=sum((r["difference"] or 0) > 4 for r in found),
        confirmed8=sum((r["difference"] or 0) > 8 for r in found),
        mic2=sum(r["mic2_ms"] > 20 for r in found),
        cases=found,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    val = {"stereo": check12(args.data, args.out), "may": compare(args.data)}
    print(
        val["stereo"]["n"],
        val["stereo"]["confirmed4"],
        val["stereo"]["confirmed8"],
        val["stereo"]["mic2"],
    )
    print(val["may"])
    (args.out / "views.json").write_text(
        json.dumps(
            val, indent=2, sort_keys=True, default=lambda v: v.item(), allow_nan=False
        )
        + "\n"
    )
