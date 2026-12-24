"""Attach voltage-matched reference peaks only after predictions are frozen."""

import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.signal import find_peaks

sys.path.insert(0, str(Path(__file__).resolve().parent))
import echo
import get

METHODS = ("spatial", "plain", "same_sign", "model", "negative", "drive")


def gate(p, d, g):
    if len(p) < 2:
        return "missing"
    if abs(p[0] - d) > 400:
        return "first"
    return "gap" if abs(p[1] - p[0] - g) > 30 else "ok"


def peaks(v, start):
    return (find_peaks(abs(v), height=0.15, distance=60)[0] + start).tolist()


def metrics(rows):
    if not rows:
        return None
    groups = {t: [] for t, _ in rows}
    for t, err in rows:
        groups[t].append(err)
    return tuple(
        mean(mean(f(x) for x in group) for group in groups.values())
        for f in (lambda e: int(e <= 10), float)
    )


def reference(tx, rx, i, t, d, g, shift=0):
    lo = 4000 if i == 0 else round(d) - 1250
    x = tx[t : t + echo.N]
    base = t + shift + lo
    scores = echo.cosines(x, rx, base, base + 2500)
    p = peaks(scores, lo)
    for j in p:
        offset = t + shift + j
        y = rx[offset : offset + len(x)]
        assert (
            abs(scores[j - lo] - (x @ y) / (np.linalg.norm(x) * np.linalg.norm(y)))
            < 1e-8
        )
    first = p[0] if p else None
    gap = p[1] - p[0] if len(p) >= 2 else None
    flip = int(scores[first - lo] * scores[p[1] - lo] < 0) if gap is not None else None
    return first, gap, gate(p, d, g), flip, len(p)


def enough(support, shams, total):
    return min(support[i] for i in (1, 4)) >= 8 and 10 * shams <= total


def passes(rates, positive, drive):
    return min(rates) >= 0.75 and mean(rates) >= max(positive, drive) + 0.10


def report(rows):
    support = {}
    results = {}
    print("ticks 10 us; within 10 inclusive; 0 pilot; 1,4 main (each omits the other)")
    print("method hits/scored hit_fraction MAE_ticks; equal windows then emissions")
    for i in get.IDS:
        data = [r for r in rows if r["id"] == i]
        valid = [r for r in data if r["status"] == "ok"]
        counts = Counter(r["start"] for r in valid)
        support[i] = sum(v >= 3 for v in counts.values())
        print(
            "id",
            i,
            "issued",
            len(data),
            "ok/missing/first/gap",
            *(
                sum(r["status"] == k for r in data)
                for k in ("ok", "missing", "first", "gap")
            ),
        )
        print(
            "any/three/four-way windows",
            len(counts),
            support[i],
            sum(r["four"] for r in data) // 4,
            "opposite",
            sum(r["flip"] for r in valid),
            "shift peaks/scorable",
            sum(r["shift_peaks"] for r in data),
            sum(r["sham"] for r in data),
        )
        results[i] = {}
        if not valid:
            continue
        for m in METHODS:
            pairs = [(r["start"], abs(r[m] - r["gap"])) for r in valid]
            rate, mae = metrics(pairs)
            results[i][m] = (rate, mae)
            print(
                m,
                f"{sum(e <= 10 for _, e in pairs)}/{len(pairs)}",
                f"{rate:.6f} {mae:.6f}",
            )
        for r in valid:
            if abs(r["spatial"] - r["gap"]) > 10:
                print(
                    "first spatial miss",
                    r["start"],
                    r["phone"],
                    "forecast/observed",
                    r["spatial"],
                    r["gap"],
                )
                break
    later = [r for r in rows if r["id"] != 0]
    valid = [r for r in later if r["status"] == "ok"]
    pair = (1, 4)
    full = all(results[i] for i in pair)
    means = {}
    print(
        "later: hits/scored, hits/issued (verification yield), mean hit_fraction MAE_ticks"
    )
    for m in METHODS:
        h = sum(abs(r[m] - r["gap"]) <= 10 for r in valid)
        means[m] = (
            [mean(results[i][m][j] for i in pair) for j in (0, 1)] if full else []
        )
        print(
            m, f"{h}/{len(valid)}", f"{h}/{len(later)}", *(f"{v:.6f}" for v in means[m])
        )
    if not full or not enough(support, sum(r["sham"] for r in later), len(later)):
        print("inconclusive: support or sham gate")
        return
    ok = passes(
        [results[i]["spatial"][0] for i in pair],
        means["same_sign"][0],
        means["drive"][0],
    )
    improved = all(results[i]["spatial"][1] < results[i]["plain"][1] for i in pair)
    print(
        "recovery",
        "pass" if ok else "fail",
        "correction",
        "pass" if improved else "fail",
    )


def fourway(refs):
    first = [r[0] for r in refs if r[2] == "ok"]
    return len(first) == 4 and max(first) - min(first) <= 36


def read_table(path):
    with path.open() as stream:
        table = [
            {k: v if k == "phone" else int(v) for k, v in r.items()}
            for r in csv.DictReader(stream)
        ]
    expected = [(i, t, k) for i in get.IDS for t in echo.TIMES for k in get.PHONES]
    if [(r["id"], r["start"], r["phone"]) for r in table] != expected:
        raise ValueError("wrong keys or order")
    return table


def attach(root, path):
    rows = read_table(path)
    pilot = [
        "sample,expected,expected_gap,top,a,b,c,gap_top,gap_a,gap_b,gap_c,shift_peaks,pass"
    ]
    pending = iter(rows)
    for i in get.IDS:
        *pressure, drive, track = get.files(root, i)
        tx = echo.band(drive)
        ys = list(map(echo.band, pressure))
        direct, extra = get.geometry(*np.fromfile(track, "<f8").reshape(3, 21))
        for t in echo.TIMES:
            d, g = direct[t // get.RATE], extra[t // get.RATE]
            a = [reference(tx, y, i, t, d, g) for y in ys]
            b = [reference(tx, y, i, t, d, g, 13700) for y in ys]
            passed = int(fourway(a))
            drive_gap = echo.votes(tx, t)[0]
            if i == 0:
                record = [
                    t,
                    round(float(d), 2),
                    round(float(g), 2),
                    *(r[0] for r in a),
                    *(r[1] for r in a),
                    sum(r[4] for r in b),
                    passed,
                ]
                pilot.append(",".join(map(str, record)))
            for x, z in zip(a, b, strict=True):
                row = next(pending)
                row.update(
                    first=x[0],
                    gap=x[1],
                    status=x[2],
                    flip=x[3],
                    four=passed,
                    shift_peaks=z[4],
                    sham=int(z[2] == "ok"),
                    drive=drive_gap,
                )
        if i == 0:
            assert (
                hashlib.sha256(("\n".join(pilot) + "\n").encode()).hexdigest()
                == "ed61cb40749a72a0c83cd3420a5f78fc21f06895d7ad00b6cee7549ec93854ba"
            )
            print("pilot: all 16 rows match #2107")
    return rows


if __name__ == "__main__":
    root, issued, dest = map(Path, sys.argv[1:])
    get.validate(issued, (get.HERE / "lock.sha256").read_text().split()[0])
    result = attach(root, issued)
    with dest.open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(result)
    report(result)
