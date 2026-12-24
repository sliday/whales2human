"""Which conflicts distinguish direction from a generic change?"""

from collections import Counter, defaultdict
from itertools import accumulate
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cases
from refit import insert_breaks
from score import assess


def exact(rows, segments, probs):
    model = probs[:, :3].argmax(1)
    y = np.array([r.y for r in rows])
    a = cases.labels(rows, segments)
    eligible = np.array([r.p for r in rows]) == model
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        if eligible[i] and a[i] >= 0:
            groups[r.key].append(i)
    c = eligible & (a >= 0) & (model != a)
    idx = np.flatnonzero(c)
    q = probs[idx].copy()
    j = np.arange(len(q))
    q[j, a[c]] *= 1.5
    q[:, :3] *= ((1 - probs[c, 3]) / q[:, :3].sum(1))[:, None]
    generic = probs[c].copy()
    generic[:, :3] *= ((1 - q[:, 3] - q[j, model[c]]) / (1 - q[:, 3] - probs[idx, model[c]]))[
        :, None
    ]
    generic[j, model[c]] = q[j, model[c]]
    print("four-way flips", sum(q.argmax(1) != generic.argmax(1)))
    info = c & (y != model) & (y != 3)
    alt_scores = probs[:, :3].copy()
    alt_scores[np.arange(len(rows)), model] = -1
    best = alt_scores.argmax(1)
    hits = int(sum(a[info] == y[info]))
    size = int(info.sum())
    print(
        "alternatives",
        size,
        "other",
        hits,
        "model",
        sum(best[info] == y[info]),
        "agree",
        sum(best[info] == a[info]),
    )
    for fixed in [False, True]:
        law = Counter({(0, 0): 1})
        moved = past = 0
        for key, ix in groups.items():
            seq = segments[key]
            codes = np.array([s[1] for s in seq])
            offsets = np.arange(len(seq))[:, None]
            rotated = codes[(offsets + [rows[i].a for i in ix]) % len(seq)]
            conflict = rotated != model[ix]
            assert np.all(conflict[0] == c[ix])
            if fixed:
                ok = np.all(conflict == conflict[0], axis=1)
                rotated, conflict = rotated[ok], conflict[ok]
            for j, i in enumerate(ix):
                if info[i]:
                    alt = 3 - a[i] - model[i]
                    moved += int(alt in rotated[:, j])
                    t = rows[i].t
                    past += any(
                        s == alt and t - u <= 30 and t - u - d >= cases.D(".1")
                        for u, s, d, _ in seq
                    )
            relevant = (y[ix] != 3) & (y[ix] != model[ix])
            n = conflict[:, relevant].sum(1)
            h = (rotated[:, relevant] == y[ix][relevant]).sum(1)
            one = Counter(zip(n.tolist(), h.tolist()))
            new = Counter()
            for (m, k), count in one.items():
                for (i, j), weight in law.items():
                    new[i + m, j + k] += count * weight
            law = new
        print(
            "fixed",
            fixed,
            "can switch",
            moved,
            "past",
            past,
            "hit tail",
            sum(v for (m, k), v in law.items() if k >= hits) / sum(law.values()),
            "fraction tail",
            sum(v for (m, k), v in law.items() if m and k * size >= hits * m)
            / sum(v for (m, k), v in law.items() if m),
        )


def collisions(src, lag):
    for panel, k, block, omit in lag["blocks"](src, "main"):
        if panel not in cases.panels:
            continue
        stamps = sorted(
            (s, i)
            for t, i, g, _, _ in block
            if lag["core"]["symbol"](g, "main") is not None
            for s in accumulate([t] + g)
        )
        bad = set()
        for (t, i), (u, j) in zip(stamps, stamps[1:]):
            if i != j and u - t <= cases.D(".001"):
                bad.update([i, j])
        if bad or panel != "S04":
            rows = src[0]["S04" if panel == "S04" else "S19A"][k]
            rows[:] = [(t, i, [] if i in bad else g, r, x) for t, i, g, r, x in rows if r <= 2]


def main(data, repo):
    for version in ("main", "barrier", "shared", "all-roles"):
        src, lag = cases.inputs(data, repo)
        if version == "barrier":
            insert_breaks(data, repo, src)
        if version == "all-roles":
            insert_breaks(data, repo, src, True)
        if version in ("shared", "all-roles"):
            collisions(src, lag)
        rows, seg = cases.make(src, lag)
        p = cases.forecast(rows)
        assess(version, rows, p, cases.labels(rows, seg))
        if version == "main":
            for panel in cases.panels + ["all"]:
                print(panel)
                ix = [j for j, r in enumerate(rows) if panel == "all" or r.panel == panel]
                exact([rows[j] for j in ix], seg, p[ix])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
