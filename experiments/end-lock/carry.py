"""Post-score bounds and endpoint controls; see carry.md."""

import sys
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rounds as r


def best(rows):
    # Between floor/target crossings the weighted gain is linear.
    knots = {F(0), F(1)}
    for c in rows:
        h = c.h
        if h.shift:
            for x in (0, c.b.duration):
                k = F(h.pb - x, h.shift)
                if 0 < k < 1:
                    knots.add(k)

    def gain(k):
        def saved(c):
            p = c.h.pb
            return abs(c.b.duration - p) - abs(c.b.duration - max(0, p - k * c.h.shift))

        return r.weighted(rows, saved)

    value, k = min((-gain(k), k) for k in knots)
    return k, -value


def metric(lag, d):
    sep = abs(lag + d)
    return sep, abs(d - lag) - sep, int(sep < lag)


def old(c):
    return metric(c.h.lag, c.h.pb - c.h.pa)


def current(c):
    return metric(c.h.lag, c.b.duration - c.a.duration)


def reference(rows, ordered):
    def block(c):
        roles = (c.a.role, c.b.role)
        return c.b.rec, roles if ordered else tuple(sorted(roles))

    lookup = r.bins(rows, block)
    values = {}
    moving = [0, 0, 0]
    for target in rows:
        table = []
        for donor in lookup[block(target)]:
            d = donor.b.duration - donor.a.duration
            if donor.b.role != target.b.role:
                d = -d
            _, adv, hit = metric(target.h.lag, d)
            table.append((d, adv, hit))
        diff, advantage, closer = zip(*table, strict=True)
        for i, vals in enumerate((diff, advantage, closer)):
            moving[i] += len(set(vals)) > 1
        values[target.key] = (r.mean(advantage), r.mean(closer))
    return (
        r.weighted(rows, lambda c: values[c.key][0]),
        r.weighted(rows, lambda c: values[c.key][1]),
        *moving,
    )


def pct(x):
    return f"{float(100 * x):.3f}"


def describe(name, cases):
    valid = [c for c in cases if c.b.usable]
    if not valid:
        print(name, "NA")
        return
    k, bound = best(valid)
    print(name, "B", len(valid), "k", k, "max_gain_ms", r.ms(bound))
    rows = r.paired(valid)
    if not rows:
        print("no complete pairs")
        return

    def avg(f):
        return r.weighted(rows, f)

    both, pred, actual, neither = [
        sum((old(c)[2], current(c)[2]) == cell for c in rows)
        for cell in [(1, 1), (1, 0), (0, 1), (0, 0)]
    ]
    yes = avg(lambda c: current(c)[2])
    acc = avg(lambda c: old(c)[2] == current(c)[2])
    print(
        "dual",
        len(rows),
        len(r.groups(rows)),
        "table",
        both,
        pred,
        actual,
        neither,
        "correct% prior always never",
        pct(acc),
        pct(yes),
        pct(1 - yes),
    )
    actual_adv = avg(lambda c: current(c)[1])
    print(
        "separation start prior actual; advantage prior actual",
        r.ms(
            avg(lambda c: c.h.lag),
            avg(lambda c: old(c)[0]),
            avg(lambda c: current(c)[0]),
            avg(lambda c: old(c)[1]),
            actual_adv,
        ),
    )
    loose, tight = reference(rows, False), reference(rows, True)
    for label, (adv, hits, *mov) in zip(
        ("roles", "order"), (loose, tight), strict=True
    ):
        print(
            label,
            "movable",
            *mov,
            "adv_ms hit% realMinusRef_ms pp",
            r.ms(adv),
            pct(hits),
            r.ms(actual_adv - adv),
            pct(yes - hits),
        )
    print("orderMinusRoles_ms pp", r.ms(tight[0] - loose[0]), pct(tight[1] - loose[1]))


def report(panels):
    for name, marks in panels.items():
        print(name)
        cases, _ = r.issue(marks)
        for label, rows in r.subsets(cases).items():
            if label in ("all", "same", "switch", "disjoint"):
                describe(label, rows)
        if name == "S01":
            for g in sorted(r.groups([c for c in cases if c.b.usable])):
                describe("omit/" + g, [c for c in cases if c.group != g])
            miss = next(c for c in cases if c.b.usable and r.gain(c) < 0)
            print(
                "first miss",
                miss.key,
                "errors_ms",
                r.ms(*r.errors(miss)[:2]),
                "separations_ms start prior actual",
                r.ms(miss.h.lag, old(miss)[0]),
                r.ms(current(miss)[0]) if miss.a.usable else "NA",
            )


if __name__ == "__main__":
    report(r.load(sys.argv[1])[0])
