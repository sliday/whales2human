import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat


TAGS = """106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a
          090a 090b 091a 091b 097a 100a 100b 103a 115b 133a""".split()
STEP = {"091a": 6432, "078c": 16346}
LABELS = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def checked(path, pin):
    with path.open("rb") as src:
        if hashlib.file_digest(src, "sha256").hexdigest() != pin:
            raise ValueError(f"Unexpected version of {path.name}")
    return path


def panel(root, fields):
    pins = {s[1]: s[0] for line in Path("experiments/inputs.sha256").read_text().splitlines()
            if len(s := line.split()) == 2 and s[1].startswith("S06/")}
    ledger = checked(Path("experiments/behaviour-labels/deployments.csv"), LABELS)
    with ledger.open() as src:
        spans = {r["tag"][-4:]: r for r in csv.DictReader(src)}
    for tag in TAGS:
        row = spans[tag]
        lo, hi = int(row["on_whale_s"]) + 30, int(row["off_whale_s"]) - 30
        name = "S06/" + row["tag"] + "prh10.mat"
        mats = loadmat(checked(root / name, pins[name]), squeeze_me=True,
                       variable_names=["fs", *fields])
        if mats["fs"] != 10 or min(len(mats[k]) for k in fields) < 10*hi:
            raise ValueError(name)
        step = STEP.get(tag, -100)
        def valid(start, end):
            return ((start >= lo) & (end < hi)
                    & ((end < step - 30) | (start > step + 30)))
        yield tag, valid, [mats[k] for k in fields]


def show(rows):
    dates = defaultdict(list)
    for tag, values in rows:
        dates[tag[:3]].append(values)
    groups = defaultdict(list)
    for date, vals in sorted(dates.items()):
        x = np.mean(vals, axis=0)
        print("date", date, len(vals), *(f"{a:.7f}" for a in x))
        groups[{"091": "090", "100": "097"}.get(date, date)].append(x)
    means = [np.mean(v, axis=0) for v in groups.values()]
    print("groups", len(means), "units", len(rows))
    if len(means) < 2:
        return
    drop = [np.mean(means[:i]+means[i+1:], axis=0) for i in range(len(means))]
    for k, vals in [("mean", np.mean(means, axis=0)), ("drop_min", np.min(drop, axis=0)),
                    ("drop_max", np.max(drop, axis=0))]:
        print(k, *(f"{x:.7f}" for x in vals))


def marks(root):
    pin = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    with checked(Path("experiments/behaviour-labels/deployments.csv"), LABELS).open() as f:
        tags = {('"' + r["tag"] + '"').encode(): r["tag"][-4:]
                for r in csv.DictReader(f) if r["tag"][-4:] in TAGS}
    counts, data = Counter(), defaultdict(list)
    with checked(root / "S429C/clall.txt", pin).open("rb") as f:
        next(f)
        for line in f:
            _, sss, label, z = line.split()
            if label not in tags:
                continue
            counts["rows"] += 1
            if sss == b"NA" or not np.isfinite(float(sss)):
                counts["invalid"] += 1
                continue
            data[tags[label]].append((float(sss), np.nan if z == b"NA" else float(z)))
    print("clicks", dict(counts))
    return data


def metric(a, centres):
    diff = np.linalg.norm(np.diff(a, axis=0), axis=1)
    def peak(c):
        amplitudes = [diff[c+k-2:c+k+1].max() for k in (0, -10, 10)]
        return (amplitudes[0]>amplitudes[1]) & (amplitudes[0]>amplitudes[2])
    return np.array([(peak(i), peak(i-30)) for i in centres], dtype=int).reshape(-1, 2)


def main(root, compute, report=show):
    data, rows, cuts = marks(root), [], Counter()
    examples = set()
    for tag, valid, (p, a) in panel(root, ["p", "A"]):
        t = np.unique([r[0] for r in data[tag]])
        cuts["repeats"] += len(data[tag])-len(t)
        cuts["edge_gaps"] += min(6, len(t)-1)
        gaps = np.lib.stride_tricks.sliding_window_view(np.diff(t), 7)
        sides = gaps[:, [0, 1, 2, 4, 5, 6]]
        h = np.median(sides, axis=1)
        good = (h >= .4) & (h <= 1) & (abs(sides-h[:, None]) <= .1*h[:, None]).all(axis=1)
        cuts["reference"] += int((~good).sum())
        normal, double = [], []
        for j in np.flatnonzero(good):
            ratio = gaps[j, 3]/h[j]
            if 1.9 <= ratio <= 2.1:
                dest = double
            elif .95 <= ratio <= 1.05:
                dest = normal
            else:
                cuts["other_ratio"] += 1
                continue
            l, r = t[j], t[j+7]
            if tag == "091a" and l <= 6432 <= r:
                cuts["step"] += 1
                continue
            sub = 11.23 if tag == "091a" and l > 6432 else 0.
            mid = (t[j+3]+t[j+4])/2-sub
            i = int(mid*10)
            if not valid(min(l-sub, (i-42)/10), max(r-sub, (i+11)/10)):
                cuts["outside"] += 1
                continue
            if not np.isfinite(p[i]) or not np.isfinite(a[i-42:i+12]).all():
                cuts["invalid"] += 1
                continue
            dest.append((mid, h[j], p[i], i, j+4))
        positions = np.array([x[0] for x in normal])
        used, pairs = set(), []
        for d in double:
            start, end = np.searchsorted(positions, [d[0]-181, d[0]+181])
            options = [x for x in normal[start:end] if x[4] not in used
                       and 10 <= abs(x[0]-d[0]) <= 180 and abs(x[2]-d[2]) <= 25
                       and abs(x[1]-d[1]) <= .05]
            if options:
                ctrl = min(options, key=lambda x: (abs(x[0]-d[0]), x[0]))
                pairs.append((d, ctrl))
                used.add(ctrl[4])
        print(tag, "doubles normal matched", len(double), len(normal), len(pairs))
        peaks = compute(a, [x[3] for pair in pairs for x in pair])
        for (d, c), (x, y) in zip(pairs, peaks.reshape(-1, 2, 2)):
            rows.append((tag, [x[0], y[0], x[0]-y[0], x[1], y[1], x[1]-y[1]]))
            if x[0]-y[0] not in examples:
                examples.add(x[0]-y[0])
                print("example", tag, "one-based central gaps", d[4], c[4],
                      "peak", x[0], y[0])
    print("cuts", dict(cuts))
    print("double normal diff earlier_double earlier_normal earlier_diff")
    print("totals", np.sum([x for _, x in rows], axis=0))
    report(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), metric)
