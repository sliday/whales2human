"""Cross-fit the order of arrivals on the two Norwegian tags. See plan.md."""
import hashlib
import sys
from pathlib import Path

import numpy as np

PARENT = Path(__file__).resolve().parents[1] / "click-maker"
if hashlib.sha256((PARENT / "click_maker.py").read_bytes()).hexdigest() != (
        "1ff333b88ec549818d28f7851844977b204e38efd28d469a57858a02b2a2760c"):
    raise ValueError("Check the #1338 scorer at 87a5b4d13")
sys.path.insert(0, str(PARENT))
import click_maker as m

sys.path.insert(0, str(PARENT.parent / "reciprocal"))
import envelope

C = 1500
GRID = np.array([(k/100, d*1e-6) for k in range(-100, 101) for d in range(-50, 51)])


def chains(a, b):
    """Match as in #1338. Keep the discarded stretches and both mark indices."""
    ga, gb = np.diff(a), np.diff(b)
    rows = set()
    for i, (lo, hi) in enumerate(zip(np.searchsorted(b, a-3), np.searchsorted(b, a+3))):
        if hi <= lo or i+4 >= len(a) or min(ga[i:i+4]) <= .2:
            continue
        for j in range(lo, min(hi, len(b)-4)):
            if all(abs(ga[i+k]-gb[j+k]) < .002 for k in range(4)):
                rows.update((i+k, j+k) for k in range(5))
    groups = []
    for i, j in sorted(rows):
        for g in reversed(groups):
            u, v = g[-1]
            if a[i]-a[u] <= 60 and abs((b[j]-a[i])-(b[v]-a[u])) < .02:
                g.append((i, j))
                break
        else:
            groups.append([(i, j)])
    groups.sort(key=lambda g: np.median(a[[i for i, _ in g]]))
    long = [g for g in groups if len(g) >= 12]
    used = {(tag, k) for g in long for pair in g for tag, k in enumerate(pair)}
    short = [g for g in groups if len(g) < 12 and
             not any((tag, k) in used for pair in g for tag, k in enumerate(pair))]
    return long, short, len(groups)-len(long)-len(short)


def summarize(groups, a, b, za, zb):
    rows = []
    for group in groups:
        i, j = np.array(group).T
        rows.append(np.column_stack((a[i], b[j]-a[i], abs(za[i]-zb[j]))))
    summaries = np.array([np.nanmedian(r, axis=0) for r in rows]).reshape(-1, 3)
    if not np.isfinite(summaries).all():
        raise ValueError("missing summary")
    return summaries, rows


def blocks(times):
    return np.split(np.arange(len(times)), np.flatnonzero(np.diff(times) > 600)+1) if len(times) else []


def signed(x, clocks):
    return C*(x[:, 1, None]-clocks[:, 0]-x[:, 0, None]*clocks[:, 1])


def fit(x, error=30, speed=10, clocks=GRID):
    """Check all lower cones against all upper bounds with two linear sweeps."""
    if not len(x):
        return clocks
    x = x[np.argsort(x[:, 0])]
    if not np.isfinite(x).all():
        raise ValueError("nonfinite data")
    travel = np.abs(signed(x, clocks))
    low = np.maximum(travel-error, x[:, 2, None])
    if speed is not None:
        for i, change in enumerate(np.diff(x[:, 0])*speed):
            low[i+1] = np.maximum(low[i+1], low[i]-change)
        for i in range(len(x)-2, -1, -1):
            low[i] = np.maximum(low[i], low[i+1]-speed*(x[i+1, 0]-x[i, 0]))
    return clocks[np.all(low <= travel+error+1e-7, axis=0)]


def score(y, labels, clocks, error):
    if not len(clocks):
        return "?"*len(y), None
    r = signed(y, clocks)
    order = np.where(r.min(1) > error, 1, np.where(r.max(1) < -error, -1, 0))
    code = "".join("-" if not lab else "?" if not s else "+" if lab == s else "x"
                   for lab, s in zip(labels, order))
    counts = (r*labels[:, None] > 0).sum(0)
    return code, (int(counts.min()), int(counts.max()))


def evaluate(x, y, labels, name, error=30, speed=10, rows=None, drops=False):
    def train(keep):
        data = x[keep]
        if rows is not None and keep.any():
            data = np.vstack([rows[k] for k in np.flatnonzero(keep)])
        return fit(data, error, speed)
    full = train(np.ones(len(x), bool))
    print(name, "full", len(full), *score(y, labels, full, error))
    results = []
    for k, ix in enumerate(blocks(y[:, 0]), 1):
        keep = (x[:, 0] < y[ix[0], 0]-600) | (x[:, 0] > y[ix[-1], 0]+600)
        clocks = train(keep) if not keep.all() else full
        code, span = score(y[ix], labels[ix], clocks, error)
        results.append(code)
        if name == "joint":
            print("test", k, "first", ix[0]+1, "train", keep.sum(), "fit", len(clocks), code, span)
    print(name, "buffered", "".join(results))
    if drops:
        for k, ix in enumerate(blocks(x[:, 0]), 1):
            clocks = train(~np.isin(np.arange(len(x)), ix))
            print("omit", k, "first", ix[0]+1, "n", len(ix), "fit", len(clocks),
                  *score(y, labels, clocks, error))
    return full


def main(path):
    clicks = m.read(path)
    (a, za), (b, zb) = (clicks[t] for t in m.TEST[:2])
    b = b + 4230
    long, short, excluded = chains(a, b)
    print("marks", len(a), len(b), "long", len(long), "short", len(short), "shared", excluded)
    y, marks = summarize(long, a, b, za, zb)
    x, rows = summarize(short, a, b, za, zb)
    labels = np.array([{"a": 1, "b": -1, None: 0}[m.maker(a, b, r[:, :2])] for r in marks])
    pivot = (y[:, 0].min()+y[:, 0].max())/2
    for data in [x, y, *rows]:
        data[:, 0] -= pivot
    print("labels a b unresolved", *(sum(labels == k) for k in [1, -1, 0]))
    print("grid", len(GRID), *score(y, labels, GRID, 30))
    evaluate(x, y, labels, "depth", speed=None)
    evaluate(x*[1, 1, 0], y, labels, "speed")
    evaluate(x, y, labels, "loose", 100, 20)
    full = evaluate(x, y, labels, "joint", drops=True)
    if not len(full):
        raise ValueError("need a grid witness for continuous checks")
    evaluate(x, y, labels, "marks", rows=rows)
    outside = {(tag, g[end][tag]+step) for g in long for tag in (0, 1)
               for end, step in [(0, -1), (-1, 1)]}
    clean = [not any((tag, j) in outside for pair in g for tag, j in enumerate(pair)) for g in short]
    print("edge exclusions", len(clean)-sum(clean))
    evaluate(x[clean], y, labels, "edges")
    envelope.checks(x, y, labels, blocks(y[:, 0]))
    for n in (6, 7):
        use = [len(g) >= n for g in short]
        print("minimum", n, "retained", sum(use))
        evaluate(x[use], y, labels, f"minimum-{n}")
    for wide, drop in [(1, False), (1, True), (2, False)]:
        envelope.witnesses(x, y, labels, blocks(y[:, 0]), fit, signed, wide, drop)
    envelope.audit(x, y, labels, blocks(y[:, 0]))
    for shift in (-2400, -1800, -1200, -600, 600, 1200, 1800, 2400):
        lg, sm, drop = chains(a, b+shift)
        print("decoy", shift, len(lg), len(sm), drop)


if __name__ == "__main__":
    main(sys.argv[1])
