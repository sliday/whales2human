"""Recount the primary rise forecast by walking backward from each third mark."""
import sys
from functools import cache
from math import log, log1p
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import EARLY, LATE, T, read_calls, refit, verify


def episodes(day, data, folder, cap, *, stop_seconds=np.inf, details=True):
    high_rate = day in ("16_133b", "16_134a")
    name = f"sw{day}prh{13 if high_rate else 10}.mat"
    mat = loadmat(verify(folder/name, "S06/"+name), squeeze_me=True, variable_names=["p", "pitch", "fs"])
    step = 800000 if high_rate else 1000000
    assert step*mat["fs"] == T
    stop = min(len(mat["p"])*step, EARLY.get(day, np.inf)*T, stop_seconds*T)

    @cache
    def read(t, field="p"):
        if t < T or t > stop:
            return np.nan
        # Half-open window on ticks at multiples of step.
        block = mat[field][(t-T+step-1)//step:(t+step-1)//step].astype(float)
        return np.median(block) if np.isfinite(block).all() else np.nan

    @cache
    def rising(t):
        d, before = read(t), read(t-2*T)
        if not np.isfinite(d+before):
            return None
        return bool(d > 1 and before-d >= .20)

    calls = [c for c in data if c[1][2:6] == day[3:]]
    ordered = sorted((m[2], i, rec, m) for i, rec, r, m in calls if r > 1 and len(m) >= 3)
    used = set()
    for t, i, rec, marks in ordered:
        start, second = marks[:2]
        a, b = second-start, t-second
        if min(a, b) < 100000 or t >= stop:
            continue
        if any(start-20000 <= v <= t for j, _, _, seq in calls if j != i for v in seq):
            continue
        if not (rising(start) and rising(t)):
            continue
        k = t//T
        while k >= 3 and rising(k*T):
            k -= 1
        if k >= start//T or (k >= 3 and rising(k*T) is None) or k+1 in used:
            continue
        depth = [read(t-j*T) for j in range(6)]
        pitch, earlier = read(t, "pitch"), read(t-2*T, "pitch")
        if not np.isfinite([*depth, pitch, earlier]).all():
            continue
        v = (depth[2]-depth[0])/2
        q = (a-b)/(a+b)
        prior = [r for _, seg, r, seq in calls if seg == rec and start-10*T <= seq[0] < start]
        x = [log(depth[0]), v, (depth[5]-depth[0])/5, pitch, pitch-earlier, log1p((t-(k+1)*T)/T),
             min(cap, (depth[0]-1)/v), np.abs(np.diff(depth)).sum(), prior.count(1),
             sum(r > 1 for r in prior), log((a+b)/T), abs(q), q]
        used.add(k+1)  # Keep the first decision even if the outcome is censored.
        end = (t//T+1)*T
        while end <= t+cap*T and rising(end):
            end += T
        if end > t+cap*T:
            if t+cap*T <= stop and np.isfinite(read(t+cap*T)):
                yield i, x, float(cap)
        elif rising(end) is False:
            if details and cap == np.inf:
                print("endpoint", day, i, end//T, "elapsed", (t-(k+1)*T)/T,
                      "gap order stable", abs(a-b) > 40000)
            yield i, x, (end-t)/T
        elif cap == np.inf:
            print("missing endpoint", day, i)


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5) or sys.argv[4:] not in ([], ["--full"]):
        sys.exit("rise_check.py S01.csv S06_FOLDER S19A.csv [--full]")
    cap = np.inf if sys.argv[4:] else 60
    s01, folder, s19 = map(Path, sys.argv[1:4])
    calls = list(read_calls(s01, False))
    calls.extend(c for c in read_calls(s19, True) if c[1][2:6] == "103a")
    rows = []
    for day in [*EARLY, *sorted(LATE+["16_103a"])]:
        group = list(episodes(day, calls, folder, cap))
        print("date", day, len(group))
        rows.extend((day, *r) for r in group)
    days, ids, x, y = zip(*rows)
    x, y = np.array(x), np.array(y)
    train = np.isin(days, list(EARLY))
    base, _ = refit(x[:, :-1], y, train)
    aug, slope = refit(x, y, train)
    print("train", train.sum(), "test", (~train).sum(), "slope", slope)
    pred = np.clip(np.column_stack([base, aug]), 0, cap)
    errors = []
    for day in sorted(set(days)-EARLY.keys()):
        sel = np.array(days) == day
        for j in np.flatnonzero(sel):
            print("case", day, ids[j], *(f"{v:.8f}" for v in (y[j], *pred[j])))
            if cap == np.inf:
                print("absolute errors", day, ids[j], *abs(y[j]-pred[j]))
        mae = np.abs(y[sel, None]-pred[sel]).mean(axis=0)
        print("MAE", day, *mae)
        errors.append(mae)
    if errors:
        print("equal-date MAE", *np.mean(errors, axis=0))
