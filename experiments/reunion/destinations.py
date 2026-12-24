"""Post-score accounting only. Not simulated calling behaviour or a null distribution."""

import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.optimize import linear_sum_assignment

m = runpy.run_path(str(Path(__file__).with_name("reunion.py")))
focus = "1+1+3"


class Side(NamedTuple):
    rec: str
    role: int
    ids: tuple
    span: int
    before: str
    after: str


def legal(f, s, level):
    if f.rec[:6] != s.rec[:6] or f.before == s.before or 10 * s.span < 11 * f.span:
        return False
    if f.rec == s.rec and set(f.ids) & set(s.ids):
        return False
    return level == "day" or f.rec == s.rec


def certificate(cost, allowed, assigned):
    # Integer dual attained on every chosen edge proves the cost minimum.
    n = len(assigned)
    i = np.arange(n)
    assert sorted(assigned) == list(range(n)) and allowed[i, assigned].all()
    chosen = cost[i, assigned]
    v = np.zeros(n, dtype=np.int64)
    for _ in range(n):
        u = chosen - v[assigned]
        ok = (u[:, None] + v <= cost) | ~allowed
        if ok.all():
            assert chosen.sum() == u.sum() + v.sum()
            return
        v = np.minimum(v, np.where(allowed, cost - u[:, None], 10**12).min(axis=0))
    raise AssertionError("negative cost cycle")


def bounds(pairs, level, kind):
    n = len(pairs)
    i = np.arange(n)

    def keep(a, b):
        f, s = pairs[a]
        u, v = pairs[b]
        return (
            legal(f, v, level)
            and (level == "day" or (f.role, s.role) == (u.role, v.role))
            and (level != "typed" or (f.before, s.before) == (u.before, v.before))
        )

    ok = np.array([[keep(a, b) for b in i] for a in i])
    assert ok.diagonal().all()
    hit = np.array(
        [
            [int(f.after == s.after and kind in (None, f.after)) for _, s in pairs]
            for f, _ in pairs
        ]
    )
    move = np.array(
        [[(s.rec, s.ids) != (v.rec, v.ids) for _, s in pairs] for _, v in pairs]
    )

    def solve(sign, priority):
        cost = sign * hit - priority * (n + 1) * move
        _, j = linear_sum_assignment(np.where(ok, cost, np.inf))
        certificate(cost, ok, j)
        return (
            int(hit[i, j].sum()),
            int(move[i, j].sum()),
            int((hit[i, j] * (~move[i, j])).sum()),
            j,
        )

    low = solve(1, 0)
    high = solve(-1, 0)
    changed = solve(1, 1)
    reverse = solve(-1, 1)
    assert changed[1] == reverse[1] and low[0] <= np.trace(hit) <= high[0]
    return (
        int(np.trace(hit)),
        low[0],
        high[0],
        changed[1],
        changed[0],
        reverse[0],
        changed[2],
    ), changed[3]


def collect(bundle, guard):
    clips, labels, _strict = bundle
    ix = {u.id: u for seq in clips for u in seq}
    pairs = []
    for v in m["build"](*bundle, space=guard == "spaced"):
        if v.y is None or v.dest == "same-start":
            continue
        if guard in ["strict", "clean"] and not getattr(v, guard):
            continue

        def side(j, v=v):
            u, w = [ix[v.cue.rec, v.ids[t]] for t in (j, j + 2)]
            assert u.r == w.r
            return Side(u.rec, u.r, (u.i, w.i), u.span, labels[u.id], labels[w.id])

        f, s = side(0), side(1)
        assert (f.after == s.after) == v.y and f.before != s.before
        pairs.append((f, s))
    return pairs


def floor_count(pairs, kind):
    counts = Counter(u.after for pair in pairs for u in pair)
    return sum(
        max(0, v - len(pairs)) for k, v in counts.items() if kind is None or k == kind
    )


def summarize(name, pairs):
    groups = defaultdict(list)
    for f, s in pairs:
        groups[f.rec[:6]].append((f, s))
    counts = [
        Counter(getattr(v[j], part) for v in pairs)
        for part in ("before", "after")
        for j in (0, 1)
    ]
    hits = Counter(f.after for f, s in pairs if f.after == s.after)
    print(
        "\n#",
        name,
        len(pairs),
        "meetings",
        sum(hits.values()),
        dict(sorted(hits.items())),
    )
    for label in sorted(set().union(*counts)):
        print("label", label, *(d[label] for d in counts), hits[label])
    print(
        "distinct initial-fast and initial-slow transitions",
        *(len({row[k] for row in pairs}) for k in (0, 1)),
    )
    for level in ("day", "local", "typed"):
        partitions = defaultdict(list)
        for f, s in pairs:
            key = (f.rec[:6],) if level == "day" else (f.rec, f.role, s.role)
            if level == "typed":
                key += (f.before, s.before)
            partitions[key].append((f, s))
        if name == "later" and level != "day":
            for key, p in sorted(partitions.items()):
                if floor_count(p, None):
                    print(
                        "forced-in",
                        level,
                        *key,
                        "size",
                        len(p),
                        "target-margins",
                        *[sum(t[k].after == focus for t in p) for k in (0, 1)],
                        "floor-any",
                        floor_count(p, None),
                    )
        for kind in [None, focus]:
            total = np.zeros(7, int)
            for day, panel in sorted(groups.items()):
                values, order = bounds(panel, level, kind)
                total += values
                if name == "later" and kind == focus:
                    print("day", level, day, len(panel), *values)
                    if level == "local":
                        for (f, s), k in zip(panel, order, strict=True):
                            alt = panel[k][1]
                            if f.after == kind and kind in (s.after, alt.after):
                                print(
                                    "witness",
                                    f.rec,
                                    *f.ids,
                                    *s.ids,
                                    "->",
                                    *alt.ids,
                                    "was/now",
                                    int(s.after == kind),
                                    int(alt.after == kind),
                                )
            floor = sum(floor_count(p, kind) for p in partitions.values())
            assert floor <= total[1]
            print(level, kind or "any", *total, "count-floor", floor)


def main(root):
    if not __debug__:
        raise RuntimeError("assertions required")
    p = dict(m["panels"](root))
    print("label: initial fast/slow, return of initially fast/slow, meetings")
    print(
        "bounds: observed min max max-moved min@move max@move unchanged-hits-in-min@move"
    )
    print(
        "witness: fast before/after rows, slow before/after rows -> substitute slow rows in same excerpt"
    )
    for tag, src in p.items():
        summarize(tag, collect(src, None))
    for tag in ["strict", "clean", "spaced"]:
        summarize(tag, collect(p["later"], tag))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
