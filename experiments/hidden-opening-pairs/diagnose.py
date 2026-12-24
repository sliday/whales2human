"""After-score error breakdown. See checks.md. No edits to the blind search."""
import runpy
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import numpy as np

run = runpy.run_path(str(Path(__file__).with_name("run.py")))
io, model = run["io"], run["model"]


def parent(x, times):
    """Alignment check only. Recount T-587's May scores with all ten times supplied."""
    # Keep each mark's window mean fixed here, as in ../pulse_partition.py.
    levels, shapes = [], []
    for t in times:
        z = x[t-120:t+121].astype(float)
        h = abs(z-z.mean())
        levels.append(h.max())
        shapes.append(model["snippet"](x, t-120+int(h.argmax()), 60))
    pairs = list(combinations(range(10), 2))
    similarity = np.array([
        (abs(np.correlate(shapes[i], shapes[j], "full")[105:136]).max(),
         -abs(np.log(levels[i])-np.log(levels[j]))) for i, j in pairs])
    # Fix index zero to remove duplicate splits. The first split is the worksheet.
    totals = []
    for four in combinations(range(1, 10), 4):
        group = {0, *four}
        same = [(i in group) == (j in group) for i, j in pairs]
        totals.append(similarity[same].sum(axis=0))
    return totals[0] > np.max(totals[1:], axis=0)+1e-9


def prune(x, tracks, positions, peaks, ms):
    """Keep original candidates near either mark. Reuse their original scoring rule."""
    options = [[p for p in seq if min(abs(p-t) for t in positions) <= 2*ms] for seq in peaks]
    pairs = [(p, q) for p, q in product(*options) if abs(p-q) >= 6*ms]
    if len(pairs) < 2:
        return pairs, {}
    assert len(pairs) == 2  # the same target cannot support two separated guesses
    level, shape = model["anchors"](x, tracks, ms)
    bank = [np.lib.stride_tricks.sliding_window_view(
        np.pad(row, ((0, 0), (ms//4, ms//4))), 2*ms+1, axis=1) for row in shape]
    values = []
    for j in range(2):
        seq = [(p, model["heights"](x, p, p, ms)[0], model["snippet"](x, p, ms))
               for p in options[j]]
        values.append(model["scores"](seq, tracks[j], level[j], bank[j], bank[1-j]))
    return pairs, model["winners"](*map(np.array, options), *values, ms)


def classify(x, ms, trial, r, counts):
    a, b = sorted(trial[2:], key=lambda row: row[1:])
    targets = a[0], b[0]
    peaks = r["record"][4]  # the two blind lists, before the separate control
    pairs, guesses = prune(x, [a[1:], b[1:]], sorted(targets), peaks, ms)

    def exact(pq):
        return all(abs(p-t) <= 2*ms for p, t in zip(pq, targets))

    assert any(map(exact, pairs)) == r["possible"]
    hit = r["status"]["H"] == "both"
    counts["gap outside"] += int(any(not 25*ms <= row[1]-row[0] <= 600*ms for row in (a, b)))
    counts["order reversed"] += int(not r["earlier"])
    counts["order fixed"] += int(r["order"] and not r["earlier"])
    counts["order broken"] += int(r["earlier"] and not r["order"])
    if not r["possible"]:
        assert not hit
        missing = sum(not any(abs(p-t) <= 2*ms for p in seq) for seq, t in zip(peaks, targets))
        counts[("spacing", "one absent", "two absent")[missing]] += 1
        return
    if len(pairs) == 1:
        counts["forced"] += 1
        won = True
    else:
        counts["both ways"] += 1
        for key in ("L", "H"):
            counts["choice "+key] += int(exact(guesses[key]))
        counts["choice second"] += int(r["earlier"])
        counts["H tie"] += int(guesses["H"] == model["NONE"])
        won = exact(guesses["H"])
        if not won:
            print("failed after pruning", r["name"], *r["ids"], r["status"]["H"],
                  "level correct", exact(guesses["L"]))
    assert not hit or won
    counts["full hit" if hit else "rescued" if won else "still wrong"] += 1


def ceiling(rows, k):
    control = [r["control"][k][2] for r in rows]
    tests = [(r["hidden"][k][2], r["status"][k] == "both") for r in rows]

    def at(t):
        return sum(v > t for v in control), sum(hit and v > t for v, hit in tests)

    cutoff = sorted(control, reverse=True)[len(rows)//10]
    limits = {-2, *control, *(v for v, _ in tests)}
    feasible = [hits for extra, hits in map(at, limits) if 10*extra <= len(rows)]
    assert max(feasible) == at(cutoff)[1]
    return cutoff, *at(cutoff)


if __name__ == "__main__":
    data = Path(sys.argv[1])
    for panel, ms in run["MS"].items():
        rows, counts = [], Counter()
        for name, trials in run["cases"](io["sheets"](data, panel), panel).items():
            raw = io["pcm"](data, panel, name)
            if raw.shape[1] == 2:
                print(name, "identical PCM channels", np.array_equal(*raw.T))
            for trial in trials:
                if panel == "S04":
                    shape, level = parent(raw[:, 0], trial[2]+trial[3])
                    counts["T-587 shape"] += int(shape)
                    counts["T-587 level"] += int(level)
                    if not shape:
                        print("T-587 shape miss", name, *trial[:2])
                r = run["score_case"](raw[:, 0], ms, name, trial, 1)
                rows.append(r)
                classify(raw[:, 0], ms, trial, r, counts)
        print(panel, dict(sorted(counts.items())))
        if panel == "Remote":
            for k in ("H", "B"):
                print(k, "Remote in-sample cutoff, extras, maximum hits", *ceiling(rows, k))
