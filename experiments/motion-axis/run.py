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


def metric(a):
    d = np.diff(a, axis=0)
    e = np.sum(d*d)
    return (np.linalg.eigvalsh(d.T @ d)[-1]/e if e > 0 else np.nan), e


def main(root, compute):
    data, rows, cuts = calls(root, False), [], Counter()
    examples = set()
    for tag, valid, (p, a) in panel(root, ["p", "A"]):
        controls, cues = [], []
        for t, j, gaps, _ in data[tag]:
            span = gaps[0]+gaps[1]
            if span > 1:
                cuts["long"] += 1
                continue
            decision = t+span
            i = int(decision*10)
            if not valid((i-90)/10, (i+40)/10):
                cuts["outside"] += 1
                continue
            q, e = compute(a[i-50:i-10])
            future, _ = compute(a[i+1:i+41])
            past, _ = compute(a[i-90:i-50])
            if not np.isfinite([past, q, future, e, p[i]]).all():
                cuts["invalid"] += 1
                continue
            dest = cues if gaps[1] < gaps[0] else controls
            dest.append((decision, j, p[i], q, e, span, future-q, q-past))
        n = len(rows)
        for c in sorted(cues):
            candidates = [x for x in controls if 10 <= abs(c[0]-x[0]) <= 300
                          and abs(c[2]-x[2]) <= 25 and abs(c[3]-x[3]) <= .15
                          and .5 <= c[4]/x[4] <= 2 and abs(c[5]-x[5]) <= .25]
            if not candidates:
                continue
            r = min(candidates, key=lambda x: (abs(c[0]-x[0]), x[1]))
            controls.remove(r)
            delta, early = c[6]-r[6], c[7]-r[7]
            gain = delta**2-(delta-.05)**2
            rows.append((tag, [delta, early, delta**2, (delta-.05)**2, gain]))
            if (gain > 0) not in examples:
                examples.add(gain > 0)
                print("example", tag, "S19A lines", c[1], r[1], f"delta {delta:.6f}")
        matched = len(rows)-n
        print(tag, "cues controls pairs", len(cues), len(controls)+matched, matched)
        cuts["unmatched_cue"] += len(cues)-matched
        cuts["unused_control"] += len(controls)
    print("cuts", dict(cuts))
    print("updated better", sum(int(x[-1] > 0) for _, x in rows))
    print("delta prior baseline_loss cue_loss gain")
    show(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), metric)
