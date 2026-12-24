"""L030. Reverse the order of four-click prefixes. Keep the recorded spectra."""

import csv
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prefix_spectrum as base


def reverse(stream):
    return [base.Row(r.i, 5760 - r.ready, 5760 - r.start, r.ipi, r.x) for r in stream]


def later(stream, info):
    lookup = {r.i: r for r in stream}
    a = lookup[info[3]]
    b = lookup[info[6]]
    if b.start - a.ready < 3840:
        return None

    def centre(r):
        return (r.start + r.ready - 5760) / 2

    lag = centre(b) - centre(a)
    matches = []
    for r in stream:
        gap = r.start - b.ready + 5760
        offset = centre(r) - centre(b)
        if (
            9600 <= gap <= 15 * base.FS
            and 0.5 * lag <= offset <= 2 * lag
            and abs(a.ipi - r.ipi) <= 0.05
        ):
            matches.append((abs(lag - offset), r.start, r.i))
    if not matches:
        return None
    d = lookup[min(matches)[2]]
    pred = next(p[3] for v, u, _, p in base.forecasts(stream) if v.i == info[2])
    return d.i, np.mean((pred + 0.10 * (d.x - a.x) - b.x) ** 2)


def build(folder):
    pins = base.pulse.manifest("paired-opening.sha256")
    names = sorted(Path(n).stem for n in pins if n.endswith(".WAV"))
    assert len(names) == 33
    group = base.pulse.merged(set(map(base.pulse.encounter, names)))
    for f in names:
        _, streams = base.extract(folder, f, pins, Counter())
        g = group[base.pulse.encounter(f)]
        for method, source in zip(("primary", "second"), streams, strict=True):
            back = reverse(source)
            assert all(
                (a.i, a.start, a.ready) == (b.i, b.start, b.ready)
                for a, b in zip(source, reverse(back), strict=True)
            )
            for way, stream in (("F", source), ("R", back)):
                for v, c in base.trials(f, g, {}, stream):
                    donor = None if c is None or way == "R" else later(stream, v)
                    yield [
                        method,
                        way,
                        f,
                        g,
                        v[2],
                        v[3],
                        v[6],
                        *([None, None] if c is None else c[2:4]),
                        *(donor or (None, None)),
                    ]


def compare(rows):
    data = defaultdict(list)
    pairs = defaultdict(list)
    for _, way, f, g, b, a, y, base_cost, current, d, late_cost in rows:
        if y:
            data[g, f, way].append(base_cost - current)
        if d:
            pairs[g, f].append(late_cost - current)
    files = {(g, f) for g, f, _ in data}
    common = sorted(
        (g, f) for g, f in files if (g, f, "F") in data and (g, f, "R") in data
    )
    for way in ("F", "R"):
        print(
            way,
            "selected, measured, files, shared-measured",
            sum(v[1] == way for v in rows),
            sum(len(x) for (_, _, w), x in data.items() if w == way),
            sum(w == way for _, _, w in data),
            sum(len(data[g, f, way]) for g, f in common),
        )
    groups = defaultdict(list)
    for g, f in common:
        groups[g].append([np.mean(data[g, f, w]) for w in ("F", "R")])
    print("shared files", len(common), "groups", len(groups))
    summary = []
    for g, fileset in groups.items():
        forward, backward = np.mean(fileset, axis=0)
        summary.append((forward, backward, forward - backward))
        print(g, len(fileset), *summary[-1])
    if summary:
        delta = np.array(summary)[:, 2]
        null = [np.dot(delta, v) for v in product([-1, 1], repeat=len(groups))]
        print(
            "mean F R difference",
            *np.mean(summary, 0),
            "tail",
            np.mean(np.array(null) >= sum(delta) - 1e-10),
        )
        if len(groups) > 1:
            left = (sum(delta) - delta) / (len(delta) - 1)
            print("deletions", min(left), max(left))
    sub = defaultdict(list)
    for (g, f), v in pairs.items():
        sub[g].append(np.mean(v))
    if sub:
        print(
            "matched n files groups gain",
            sum(map(len, pairs.values())),
            len(pairs),
            len(sub),
            np.mean([np.mean(v) for v in sub.values()]),
        )
    else:
        print("matched 0")


if __name__ == "__main__":
    rows = list(build(Path(sys.argv[1])))
    with Path(sys.argv[2]).open("x", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(
            ["method", "way", "file", "group", "b", "a", "target", "context", "update", "donor", "later"]
        )
        writer.writerows(rows)
    for method in ("primary", "second"):
        print(method)
        compare([v for v in rows if v[0] == method])
