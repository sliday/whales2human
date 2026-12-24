"""Primary recount. Pass S19A as a third path to switch from 0.8 s to click three."""
import csv
import hashlib
import sys
from decimal import Decimal
from itertools import accumulate
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat

T = 10_000_000
EARLY = dict(zip("14_106a 14_114b 14_119a 15_061b 15_078a 15_085a 15_090a".split(),
                 [30625, 23360, 33440, 26800, 35570, 34230, np.inf]))
LATE = "15_091a 15_097a 15_100b 16_115b 16_134a".split()
EXTRA = ["16_103a", "16_133a"]


def verify(path, key):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    root = Path(__file__).parents[1]
    pins = [h for name in ("inputs.sha256", "recipient-pace.sha256")
            for h, f in map(str.split, (root / name).read_text().splitlines()) if f == key]
    if set(pins) != {digest}:
        raise ValueError(key)
    return path


def sample(day, data, folder, third=False):
    suffix = "13" if day == "16_134a" else "10"
    name = f"sw{day}prh{suffix}.mat"
    mat = loadmat(verify(folder/name, "S06/"+name), squeeze_me=True, variable_names=["p", "pitch", "fs"])
    step = round(T/mat["fs"])
    assert step == (800000 if suffix == "13" else 1000000)
    values = np.column_stack([mat["p"], mat["pitch"]]).astype(float)
    stop = min(len(values)*step, EARLY.get(day, np.inf)*T)
    ticks = np.arange(len(values), dtype=np.int64)*step

    def read(end, depth_only=False):
        first, after = np.searchsorted(ticks, [end-T//2, end])
        block = values[first:after, :1 if depth_only else 2]
        if end-T//2 < 0 or end > stop or not np.isfinite(block).all():
            return np.full(block.shape[1], np.nan)
        return np.median(block, axis=0)

    calls = [(i, rec, role, marks) for i, rec, role, marks in data if rec[2:6] == day[3:]]
    for i, rec, role, marks in calls:
        if role <= 1 or len(marks) < 3:
            continue
        t = marks[0]
        issue = marks[2] if third else t+8_000_000
        g, h = marks[1]-t, marks[2]-marks[1]
        if min(g, h) < 100000 or marks[2] > issue or issue >= stop:
            continue
        if any(t-20000 <= m <= issue for j, _, _, seq in calls if j != i for m in seq):
            continue
        d, p = read(t)
        d2, p2 = read(t-2*T)
        d5, p5 = read(t-5*T)
        di, pi = read(issue)
        if not (p*(d-d2) > 0):
            continue
        n = -1 if p > 0 else 1
        q = (g-h)/(g+h)
        prior = [r for _, segment, r, seq in calls if segment == rec and t-10*T <= seq[0] < t]
        x = [n, d, d-d2, d-d5, p, p2, p5, di-d, pi-p, prior.count(1), sum(r > 1 for r in prior),
             log((g+h)/T), abs(q), q, n*q]
        y = read(issue+5*T, True)[0]-di
        if np.isfinite([*x, y]).all():
            yield day, i, x, y


def refit(x, y, train):
    center, sd = x[train].mean(axis=0), x[train].std(axis=0)
    z = (x-center)/np.where(sd > 0, sd, 1)
    z[:, np.ptp(x[train], axis=0) == 0] = 0
    design = np.column_stack([np.ones(len(z)), z])
    reg = np.sqrt(10)*np.eye(design.shape[1])[1:]
    coef = np.linalg.lstsq(np.vstack([design[train], reg]), np.r_[y[train], np.zeros(len(reg))], rcond=None)[0]
    return design @ coef, coef[-1]


def read_calls(source, extra, tags=None):
    key = "S14/dswp-2014-2016-retagged-maor-2025.csv" if extra else "S01/sperm-whale-dialogues.csv"
    if tags is None:
        tags = {d[3:] for d in (EXTRA if extra else [*EARLY, *LATE])}
    with verify(source, key).open(newline="", encoding="utf-8-sig") as stream:
        for i, row in enumerate(csv.DictReader(stream), 2):
            if row["REC"][2:6] not in tags:
                continue
            role = int(row["Whale"])
            if extra and row["REC"][2:6] == "133b":
                if row["Focal"]:
                    raise ValueError(f"Unexpected credit for anonymous S19A line {i}")
                role = 2  # Include every start as anonymous, never a wearer assignment.
            elif extra and float(row["Focal"]) != (role == 1):
                raise ValueError(f"Disputed Focal at S19A line {i}")
            fields = ["TsTo"] + [f"ICI{k}" for k in range(1, int(row["nClicks"]))]
            marks = tuple(accumulate(round(T*Decimal(row[f])) for f in fields))
            yield i, row["REC"], role, marks


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit("check.py S01.csv S06_FOLDER [S19A.csv]")
    source, folder = map(Path, sys.argv[1:3])
    third = len(sys.argv) == 4
    data = list(read_calls(source, False))
    panels = [LATE]
    if third:
        data.extend(read_calls(Path(sys.argv[3]), True))
        panels.append(EXTRA)
    tags = [*EARLY, *LATE] + (EXTRA if third else [])
    days, ids, x, y = zip(*(r for day in tags for r in sample(day, data, folder, third)))
    x, y = np.array(x), np.array(y)
    train = np.isin(days, list(EARLY))
    base, _ = refit(x[:, :-1], y, train)
    augmented, slope = refit(x, y, train)
    print("train", train.sum(), "test", (~train).sum(), "interaction", slope)
    for day in EARLY:
        sel = np.array(days) == day
        print("date", day, sel.sum(), "down", sum(x[sel, 0] == 1))
    for panel in panels:
        if third:
            print("panel", "S01" if panel == LATE else "S19A")
        errors = []
        for day in panel:
            sel = np.array(days) == day
            print("date", day, sel.sum(), "down", sum(x[sel, 0] == 1))
            if not sel.any():
                continue
            for j in np.flatnonzero(sel):
                info = ["down" if x[j, 0] == 1 else "up", f"q={x[j, -2]:.6f}"] if third else []
                print("case", day, ids[j], *(f"{v:.10f}" for v in (y[j], base[j], augmented[j])), *info)
            models = (base, augmented)
            if third:
                models += (np.zeros_like(y), x[:, 3])  # zero, prior five-second travel
            mse = [np.mean((p[sel]-y[sel])**2) for p in models]
            print("mse", day, *mse)
            errors.append(mse)
        if errors:
            print("equal-date MSE", *np.mean(errors, axis=0))
        else:
            print("No eligible test cases")
