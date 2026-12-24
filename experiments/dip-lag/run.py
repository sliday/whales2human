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


def metric(a, m):
    a = a / np.linalg.norm(a, axis=2, keepdims=True)
    m = m / np.linalg.norm(m, axis=2, keepdims=True)
    medians = []
    for k in (0, -1, 1, -5, 5):
        dot = (a[:, 5:595] * m[:, 5+k:595+k]).sum(axis=2)
        angle = np.degrees(np.arcsin(np.clip(dot, -1, 1)))
        mad = np.median(abs(angle-np.median(angle, axis=1)[:, None]), axis=1)
        medians.append(np.median(mad))
    return medians


def main(root, compute):
    rows = []
    print("tag total_minutes attached deep_and_valid MAD_0 -1 +1 -5 +5 win1 win5")
    for tag, valid, (p, a, m) in panel(root, ["p", "A", "M"]):
        if tag in ("106b", "114b", "119b"):
            m[:, 0] *= -1
        minute = np.arange(len(p)//600)*60
        ok = valid(minute, minute+59.9)
        sample = np.isfinite(p+a.sum(axis=1)+m.sum(axis=1)) & (p >= 100)
        sample &= (np.linalg.norm(a, axis=1)>0) & (np.linalg.norm(m, axis=1)>0)
        keep = ok & sample[:len(ok)*600].reshape(-1, 600).all(axis=1)
        print(tag, len(ok), ok.sum(), keep.sum(), end=" ")
        if keep.sum() < 10:
            print("skip")
            continue
        vals = compute(*(x[:len(keep)*600].reshape(-1, 600, 3)[keep] for x in (a, m)))
        wins = [int(vals[0]<min(vals[i:i+2])) for i in (1, 3)]
        rows.append((tag, [*vals, *wins]))
        print(*(f"{v:.7f}" for v in vals), *wins)
    show(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), metric)
