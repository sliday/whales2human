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


def calls(root, focal):
    name = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    pin = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    data, refs, count = defaultdict(list), defaultdict(list), Counter()
    with checked(root / name, pin).open() as src:
        for j, r in enumerate(csv.DictReader(src), 2):
            tag, n = r["Tag"][2:], int(r["nClicks"])
            if tag not in TAGS or r["Focal"] != ("1.0" if focal else "0.0"):
                continue
            count["panel_role"] += 1
            if not 4 <= n <= 41:
                count["count"] += 1
                continue
            gaps = tuple(round(float(r[f"ICI{i}"])*1e9) for i in range(1, n))
            if focal:
                refs[tag[:3], n].append((tag, gaps))
            if min(gaps) <= 0 or not r["Whale"] or (float(r["Whale"]) == 1) != focal:
                count["invalid"] += 1
                continue
            data[tag].append((float(r["TsTo"]), j, gaps, r))
    for tag, items in data.items():
        clean = []
        for t, j, gaps, row in sorted(items):
            if focal and any(b != tag and all(abs(a-c) <= 2_000_000
                                              for a, c in zip(gaps, other))
                             for b, other in refs[tag[:3], len(gaps)+1]):
                count["disputed"] += 1
            else:
                clean.append((t, j, np.array(gaps)/1e9, row))
        data[tag] = clean
    print("calls", dict(count))
    return data


def metric(depth, gaps, length):
    low = np.maximum(0, 2*depth-2*length-4)/1550-.002
    high = (2*depth+4)/1450+.002
    tested = (gaps[:, None] >= low) & (gaps[:, None] <= high)
    pairs = tested.all(axis=2)
    actual = pairs.diagonal().astype(int)
    control = (pairs.sum(axis=1)-actual)/(len(gaps)-1)
    return np.column_stack((tested[:, :, 0].diagonal(), actual, control, actual-control))


def main(root, compute):
    data, rows, cuts = calls(root, True), [], Counter()
    seen = set()
    print("tag scored first_fit both_fit rotated_total")
    for tag, valid, (p,) in panel(root, ["p"]):
        dd, gg, ids = [], [], []
        for t, j, gaps, _ in data[tag]:
            u = t+gaps[:2].sum()
            if not valid(t, u+gaps[2]):
                cuts["outside"] += 1
                continue
            depths = p[np.floor(np.array([t, u])*10).astype(int)]
            if not np.all(np.isfinite(depths) & (depths >= 1)):
                cuts["shallow_or_bad"] += 1
                continue
            dd.append(depths)
            gg.append(gaps[[0, 2]])
            ids.append(j)
        if len(dd) < 2:
            cuts["singleton"] += len(dd)
            print(tag, len(dd), "skip")
            continue
        a, b = (compute(np.array(dd), np.array(gg), length) for length in (15, 5))
        print(tag, len(ids), int(a[:, 0].sum()), int(a[:, 1].sum()), f"{a[:, 2].sum():.5f}")
        for j, v, w in zip(ids, a, b):
            rows.append((tag, [*v, *w]))
            key = tuple(int(x) for x in (v[0], v[1], w[1]))
            if key not in seen:
                seen.add(key)
                print("example", tag, "S19A line", j, "first both narrow", *key)
    print("cuts", dict(cuts))
    print("total", np.sum([x for _, x in rows], axis=0).round(5))
    show(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), metric)
