"""Post hoc diagnostics for #2021 suggested by @siriusfreak. Same four days."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import linear_sum_assignment

sys.path.insert(0, str(Path(__file__).resolve().parent))
import grid
from score import marks, outcomes


def metadata(data, repo):
    path = data / "S06/sw15_090cprh10.mat"
    assert [path.name, hashlib.sha256(path.read_bytes()).hexdigest()] in [
        line.split()[:2]
        for line in (repo / "experiments/frame-qc/files.tsv").read_text().splitlines()
    ]
    wear = data / "deployments.csv"
    assert (
        hashlib.sha256(wear.read_bytes()).hexdigest()
        == "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
    )
    with wear.open() as stream:
        for r in csv.DictReader(stream):
            if r["tag"][-4:] in {"090c", "090b", "119b"}:
                print("wear", r["tag"], r["on_whale_s"], r["off_whale_s"])
    groups = defaultdict(list)
    for name, (file, digest) in grid.hashes.items():
        assert hashlib.sha256((data / file).read_bytes()).hexdigest() == digest
        tags = Counter()
        with (data / file).open(encoding="utf-8-sig") as stream:
            for r in csv.DictReader(stream):
                tag = r.get("Tag", r["REC"])[2:6]
                tags[tag] += 1
                if name == "S01" and tag in grid.tags:
                    groups[tag, r["REC"][:9]].append(float(r["TsTo"]))
        print(name, "090c labels", tags["090c"])
    spans = defaultdict(list)
    for (a, _), onsets in groups.items():
        spans[a].append((min(onsets), max(onsets)))
    return spans


def coverage(spans, view, blocks, pairs, m):
    for a in ("119a", "078a"):
        eligible = [
            (int(i), int(start))
            for tag, i, start, y, z in blocks
            if tag == a and y == 1
        ]
        print(
            a,
            "first/last label",
            min(x for x, y in spans[a]),
            max(y for x, y in spans[a]),
            "S descents contributing complete blocks",
            sorted({start for i, start in eligible}),
            "first matched S (block start, descent start)",
            min((int(s[1]), int(s[2])) for s, j in pairs if s[0] == a),
            "first complete S block",
            min(i for i, start in eligible),
        )

    def covered(b):
        a, i, *_ = b
        return any(x <= i and i + 10 <= y for x, y in spans[a])

    print(
        "original pairs both fully inside a span each",
        sum(covered(s) and covered(j) for s, j in pairs),
    )
    print(
        "rematched both fully inside a span each",
        len(rematch([b for b in blocks if covered(b)], 5)),
    )
    for state in [1, 2]:
        seconds = Counter()
        for a, row in view.items():
            t = np.flatnonzero(row["y"] == state)
            inside = np.zeros(t.shape, dtype=bool)
            for x, y in spans[a]:
                inside |= (x <= t) & (t <= y)
            seconds.update({"inside": int(inside.sum()), "total": len(t)})
        print("SJ"[state - 1], "seconds", dict(seconds))
        for label, part in [
            ("all", [b for b in blocks if b[3] == state]),
            ("matched", [p[state - 1] for p in pairs]),
        ]:
            hit = outcomes(part, m)[:, 2] > 0
            use = np.array(list(map(covered, part)))
            print(
                "SJ"[state - 1],
                label,
                "in span",
                use.sum(),
                len(part),
                "hits",
                sum(hit & use),
                hit.sum(),
            )


def units(pairs, m):
    for day in [*sorted({s[0][:3] for s, j in pairs}), "all"]:
        take = [(s, j) for s, j in pairs if day in (s[0][:3], "all")]
        counts = [len({(u[0], u[2]) for u in side}) for side in zip(*take)]
        combos = {(s[0], s[2], j[2]) for s, j in take}
        occ = outcomes([j for s, j in take], m) > 0
        print(
            day,
            "A",
            sorted({s[0] for s, j in take}),
            "pairs",
            len(take),
            "S J descents",
            *counts,
            "combinations",
            len(combos),
            "J hits",
            *occ.sum(0),
        )
    hits = outcomes([j for s, j in pairs], m)[:, 1] > 0
    print(
        "other J counts",
        Counter((j[0], int(j[2])) for (s, j), hit in zip(pairs, hits) if hit),
    )


def rematch(blocks, mid):
    cells = defaultdict(lambda: [[], []])
    for b in blocks:
        a, i, s, y, z = b
        cells[a, int(z // 25), i + mid - s < 60][y - 1].append(b)
    pairs = []
    for solo, joint in cells.values():
        if solo and joint:
            cost = [
                [abs(s[1] - j[1]) + abs(s[4] - j[4]) / 100000 for j in joint]
                for s in solo
            ]
            u, v = linear_sum_assignment(cost)
            pairs.extend((solo[x], joint[y]) for x, y in zip(u, v))
    return pairs


def recount(pairs, m):
    def summary(matches):
        return [
            len(matches),
            *((outcomes(bs, m) > 0).sum(0).tolist() for bs in zip(*matches)),
        ]

    def order(p):
        s, j = p
        return abs(s[1] - j[1]), abs(s[4] - j[4]), s[0], s[1], j[1]

    used = set()
    keep = []
    dist = [Fraction(1)]
    for s, j in sorted(pairs, key=order):
        ids = {(s[0], s[2]), (j[0], j[2])}
        if len(ids) < 2 or used & ids:
            continue
        used.update(ids)
        keep.append((s, j))
        choices = [y for x, y in pairs if (x[0], x[2], y[2]) == (s[0], s[2], j[2])]
        p = Fraction(int((outcomes(choices, m)[:, 2] > 0).sum()), len(choices))
        dist = [(1 - p) * a + p * b for a, b in zip(dist + [0], [0] + dist)]
    assert sum(dist) == 1
    print(
        "pairs S J",
        summary(pairs),
        "nearest",
        summary(keep),
        "E[J]",
        sum(i * w for i, w in enumerate(dist)),
        "P(<=1)",
        sum(dist[:2]),
    )


def main(data, repo):
    spans = metadata(data, repo)
    trace = grid.sensors(data, repo)
    calls, offsets = grid.read(data, repo)
    view = grid.assign(trace, offsets)
    blocks, pairs = grid.subsets(view)
    m = marks(view, calls, set())
    coverage(spans, view, blocks, pairs, m)
    units(pairs, m)
    assert rematch(blocks, 5) == pairs
    for mid in [5, 4.5]:
        test = rematch(blocks, mid)
        print("midpoint", mid, "changed", len(set(pairs) - set(test)))
        recount(test, m)

    print("Omit March 31")
    recount([(s, j) for s, j in pairs if s[0][:3] != "090"], m)
    # grid.sensors already replaces p[0] for motion. Change the wear bound alone.
    p = loadmat(data / "S06/sw15_090bprh10.mat", squeeze_me=True, variable_names=["p"])[
        "p"
    ]
    print(
        "090b first pressure",
        p[0],
        "first two >20 m (s)",
        np.flatnonzero(p > 20)[:2] / 10,
    )
    p[0] = p[1]
    changed = dict(trace)
    changed["090b"] = (np.flatnonzero(p > 20)[0], *trace["090b"][1:])
    revised = grid.assign(changed, offsets)
    print(
        "090b corrected S seconds", sum((r["y"] == 1).sum() for r in revised.values())
    )
    recount(grid.subsets(revised)[1], marks(revised, calls, set()))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
