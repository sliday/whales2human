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


def metric(p, t, z):
    x = 10*t
    j = np.floor(x).astype(int)
    f = x-j
    estimates = [p[j]+f*(p[j+1]-p[j]), p[j], p[j+(f >= .5)],
                 p[j-1]+f*(p[j]-p[j-1])]
    return [np.count_nonzero(abs(a-z) <= 1e-6) for a in estimates]


def main(root, compute):
    data, rows, cuts = marks(root), [], Counter()
    print("tag raw eligible hits_linear floor nearest early pass")
    for tag, valid, (p,) in panel(root, ["p"]):
        t, z = np.array(data[tag]).reshape(-1, 2).T
        j = np.floor(10*t).astype(int)
        keep = valid((j-1)/10, (j+1)/10) & np.isfinite(z)
        cuts["outside_or_invalid"] += len(t)-keep.sum()
        j, x, y = j[keep], t[keep], z[keep]
        live = np.isfinite(p[j-1]+p[j]+p[j+1]) & (abs(p[j+1]-p[j]) >= .01)
        n = np.count_nonzero(live)
        cuts["flat_or_bad"] += len(x)-n
        cuts["eligible"] += n
        hits = compute(p, x[live], y[live])
        if n < 100:
            print(tag, len(t), n, *hits, "skip")
            continue
        rates = np.array(hits)/n
        win = hits[0]*10 >= 9*n and 2*(hits[0]-max(hits[1:])) >= n
        rows.append((tag, [*rates, int(win)]))
        print(tag, len(t), n, *hits, int(win))
    print("cuts", {k: int(v) for k, v in cuts.items()})
    show(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]), metric)
