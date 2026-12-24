"""Binary endpoint sensitivities, not a replacement primary."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rounds as r
from carry import current, pct


def votes(c):
    lead = c.h.pa - c.h.pb
    return 0 < lead < 2 * c.h.lag, lead > 0, 0 < lead < 2 * abs(c.h.prior)


def rotated(rows):
    out = {}
    for block in r.bins(rows, lambda c: c.block).values():
        for c in block:
            y = current(c)[2]
            possible = [0 < d.h.pa - d.h.pb < 2 * c.h.lag for d in block]
            out[c.key] = (r.mean(v == y for v in possible), len(set(possible)) > 1)
    return out


def separate(x, y):
    if any(abs(a - b) <= 2000 for a in x for b in y):
        return False
    return any(abs((x[i] - x[i - 1]) - (y[i] - y[i - 1])) >= 2000 for i in (1, 2))


def distinct(c):
    return (
        all(x.usable for x in c.w)
        and all(x.t[-1] <= c.b.start for x in c.w[:2])
        and all(separate(c.w[j].t, c.w[j + 1].t) for j in (0, 2))
    )


def stats(rows):
    def right(c, j=0):
        return int(votes(c)[j] == current(c)[2])

    def accuracy(j):
        return r.weighted(rows, lambda c: right(c, j))

    exact, rank, prev = map(accuracy, range(3))
    flips = [
        sum(right(c) - right(c, j) == s for c in rows) for j in (1, 2) for s in (1, -1)
    ]
    shifts = rotated(rows)
    movable = [c for c in rows if shifts[c.key][1]]

    def control(c):
        return shifts[c.key][0]

    rot = r.weighted(rows, control)
    return (
        len(rows),
        len(r.groups(rows)),
        sum(right(c) for c in rows),
        *flips,
        exact,
        rank,
        prev,
        exact - rank,
        exact - prev,
        rot,
        exact - rot,
        len(movable),
        len(r.groups(movable)),
        r.weighted(movable, right) if movable else None,
        r.weighted(movable, control) if movable else None,
    )


def report(panels):
    print(
        "subset n groups correct overshootW L prevW L exact% rank% prev% vsRank_pp vsPrev_pp rot% vsRot_pp movable groups realMov% rotMov%"
    )
    for name, marks in panels.items():
        rows = r.paired(r.issue(marks)[0])
        parts = {"all": rows}
        if name == "S01":
            parts = r.subsets(rows)
            counts = r.groups(rows)
            parts["n5"] = [c for c in rows if len(counts[c.group]) >= 5]
            parts["distinct"] = [c for c in rows if distinct(c)]
            for g in sorted(counts):
                parts["only" + g] = counts[g]
                parts["omit" + g] = [c for c in rows if c.group != g]
        for label, subset in parts.items():
            if not subset:
                print(name, label, "NA")
                continue
            values = stats(subset)
            print(
                name,
                label,
                *values[:7],
                *map(pct, values[7:14]),
                *values[14:16],
                *(pct(v) if v is not None else "NA" for v in values[16:]),
            )


if __name__ == "__main__":
    report(r.load(sys.argv[1])[0])
