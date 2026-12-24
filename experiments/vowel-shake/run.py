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


def metric(first, second):
    return tuple(int(np.sign(second[k]-first[k]))*(second[2]-first[2]) for k in (0, 1))


def table(root, name, pin):
    with checked(root / "S58B" / name, pin).open() as src:
        items = list(csv.DictReader(src))
    vals = {r["codanum"]: r for r in items}
    if len(vals) != len(items):
        raise ValueError("Duplicate coda numbers")
    return vals


def rms(a):
    return np.sqrt(np.mean(np.sum(np.diff(a, axis=0)**2, axis=1)))


def main(root, compute):
    hand = table(root, "codamd.csv", "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899")
    auto = table(root, "codasp.csv", "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b")
    data, rows, cuts = calls(root, True), [], Counter()
    examples = set()
    for tag, valid, (p, a) in panel(root, ["p", "A"]):
        groups = defaultdict(list)
        for t, j, _, r in data[tag]:
            code = r["codaNUM2018"]
            h, z = hand.get(code), auto.get(code)
            if not h or not z or h["focal"] != "True" or z["focal"] != "True":
                cuts["join_or_role"] += 1
                continue
            v, w = h["handv"], z["autovbycoda"]
            if v not in ("a", "i") or w not in ("a", "i"):
                cuts["unclassified"] += 1
                continue
            d = float(r["Duration"])
            if d < .3 or abs(d-float(h["Duration"])) > .001:
                cuts["duration"] += 1
                continue
            i, end = int(t*10), int((t+d)*10)
            if not valid(t-5, t+d):
                cuts["outside"] += 1
                continue
            q = (rms(a[i:end+1]), rms(a[i-50:end-49]), int(v != w))
            if not np.isfinite([*q, p[i]]).all():
                cuts["invalid"] += 1
                continue
            groups[h["codatype"], v, int(p[i]//25)].append((t, j, t+d, q))
        n = len(rows)
        for candidates in groups.values():
            cuts["odd"] += len(candidates)%2
            for left, right in zip(candidates[::2], candidates[1::2]):
                if right[0] < left[2] or right[0]-left[0] > 300:
                    cuts["time_pairs"] += 1
                    continue
                x, y = left[-1], right[-1]
                if x[0] == y[0] or x[1] == y[1]:
                    cuts["tie_pairs"] += 1
                    continue
                now, prev = compute(x, y)
                total = x[2]+y[2]
                if now not in examples:
                    examples.add(now)
                    print("example", tag, "S19A lines", left[1], right[1], "signed", now)
                rows.append((tag, [(total+now)/2, (total-now)/2, now, prev, now-prev]))
        print(tag, "pairs", len(rows)-n)
    print("cuts", dict(cuts))
    print("higher lower contrast earlier diff", np.sum([x for _, x in rows], axis=0))
    show(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), metric)
