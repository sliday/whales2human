"""Reference reads, clock guards and matches adapt #1889 (double-jolt)."""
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
        raise ValueError('Too few groups')
    drop = [np.mean(means[:i]+means[i+1:], axis=0) for i in range(len(means))]
    for k, vals in [("mean", np.mean(means, axis=0)), ("drop_min", np.min(drop, axis=0)),
                    ("drop_max", np.max(drop, axis=0))]:
        print(k, *(f"{x:.7f}" for x in vals))
    return np.mean(means, axis=0), np.min(drop, axis=0)


def marks(root):
    pin = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
    with checked(Path("experiments/behaviour-labels/deployments.csv"), LABELS).open() as f:
        tags = {('"' + r["tag"] + '"').encode(): r["tag"][-4:]
                for r in csv.DictReader(f) if r["tag"][-4:] in TAGS}
    counts, data = Counter(), defaultdict(list)
    with checked(root / "S429C/clall.txt", pin).open("rb") as f:
        next(f)
        for line in f:
            _, sss, label, _ = line.split()
            if label not in tags:
                continue
            counts["rows"] += 1
            if sss == b"NA" or not np.isfinite(float(sss)):
                counts["invalid"] += 1
                continue
            data[tags[label]].append(float(sss))
    print("clicks", dict(counts))
    return data


def metric(a, centres):
    diff = np.linalg.norm(np.diff(a, axis=0), axis=1)
    def peak(c):
        amplitudes = [diff[c+k-2:c+k+1].max() for k in (0, -10, 10)]
        return (amplitudes[0]>amplitudes[1]) & (amplitudes[0]>amplitudes[2])
    return np.array([(peak(i), peak(i-30)) for i in centres], dtype=int).reshape(-1, 2)


def match(tag, times, valid, p, series):
    t = np.unique(times[np.isfinite(times)])
    cuts = Counter()
    if len(t) < 8:
        return []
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
        i = int(np.floor(mid*10))
        if not valid(min(l-sub, (i-42)/10), max(r-sub, (i+11)/10)):
            cuts["outside"] += 1
            continue
        if not np.isfinite(p[i]) or any(not np.isfinite(x[i-42:i+12]).all() for x in series):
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
    print(tag, "double ordinary matched", len(double), len(normal), len(pairs), dict(cuts))
    return [x[3] for pair in pairs for x in pair]


def score(a, centres, compute):
    z = compute(a.reshape(len(a), -1), centres).reshape(-1, 2, 2)
    d, c = z[:, 0], z[:, 1]
    return np.column_stack((d[:, 0], c[:, 0], d[:, 0]-c[:, 0],
                            d[:, 1], c[:, 1], d[:, 1]-c[:, 1]))


def reference(root, pair, compute):
    data, accel, pitch = marks(root), [], []
    for tag, valid, (p, a, q) in panel(root, ["p", "A", "pitch"]):
        centres = pair(tag, np.array(data[tag]), valid, p, [a, q])
        for signal, rows in [(a, accel), (q, pitch)]:
            rows.extend((tag, x) for x in score(signal, centres, compute))
    sums = np.sum([x for _, x in accel], axis=0)
    if len(accel) != 54 or list(sums[:2]) != [22, 16]:
        raise ValueError("Reference did not match #1889")
    print("A", len(accel), sums)
    show(accel)
    print("pitch", len(pitch), np.sum([x for _, x in pitch], axis=0))
    mean, low = show(pitch)
    print("retain proxy", mean[2] >= .05 and low[2] > 0 and mean[2] > abs(mean[5]))


def azores(folder, pair, compute):
    def read(suffix, key, pin):
        path = checked(folder / f"sw17_196a_{suffix}.mat", pin)
        return loadmat(path, squeeze_me=True, struct_as_record=False)[key]
    whale = read("data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    diving = read("dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6")
    if len(whale) != 27 or len(diving) != 27:
        raise ValueError("Check dive total")
    shifts = (0, -1, 1)
    groups = {s: [] for s in shifts}
    for n, (w, d) in enumerate(zip(whale, diving), 1):
        duration = d.dive_end-d.dive_start
        size = len(d.depth_data)
        if (w.dive_no != n or d.name != "sw17_196a" or d.depth_fs != 25
                or len(d.pitch_data) != size):
            raise ValueError(f"Unexpected dive {n}")
        if abs(size-(round(25*duration)+1)) > 1:
            print("omit", n, "observed", size, "expected", round(25*duration)+1)
            continue
        # A 10 Hz tick corresponds to 2.5 samples in the native file.
        native = np.arange(size)
        grid = np.arange((size-1)*2//5+1)*2.5
        def sample(x, s):
            return np.interp(grid+s, native, x, left=np.nan, right=np.nan)
        def valid(l, r):
            return l >= 30 and r < duration-30
        pitch = [sample(d.pitch_data, s) for s in shifts]
        depth = sample(d.depth_data, 0)
        centres = pair(str(n), w.CLclean-d.dive_start, valid, depth, pitch)
        if not centres:
            continue
        for s, x in zip(shifts, pitch):
            counts = score(x, centres, compute)
            row = np.r_[len(counts), counts.sum(axis=0)]
            groups[s].append(row)
            print("dive", n, "shift", s, *row)
    for s, rows in groups.items():
        if not rows:
            print("no pairs")
            break
        totals = np.sum(rows, axis=0)
        print("Azores", s, *totals, "fractions", totals[1:]/totals[0])
        if len(rows)>1:
            left = totals-np.array(rows)
            diffs = left[:, 3]/left[:, 0]
            print("drop dive", diffs.min(), diffs.max())


def main(root, folder, pair=match, compute=metric):
    print("Scores are double ordinary difference early_double early_ordinary early_difference")
    reference(root, pair, compute)
    azores(folder, pair, compute)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
