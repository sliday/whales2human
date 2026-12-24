"""Post hoc regional control for T-2126. See region-plan.md."""

import sys
from pathlib import Path
from statistics import fmean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import movement as m

REGIONS = {
    "Azores": ("222", "228", "215"),
    "Dominica": ("119", "061", "078", "090", "091", "140", "106", "114", "100"),
    "US Atlantic": ("197", "206"),
    "Mediterranean": ("253",),
}
LINKS = {**m.LINKS, "2014-04-16": "2015-03-02"}  # S19A unit A


def errors(days, pool, *, center=fmean, earlier=False, unlink=False, from_own=False):
    """One score per held-out date. Pool dives, then weight test dates equally."""
    out = {}
    for day, cases in sorted(days.items()):
        values = [
            y
            for other, depths in pool.items()
            if other != day and (not earlier or other < day)
            if not unlink or LINKS.get(other, other) != LINKS.get(day, day)
            for y in depths
        ]
        if not values:
            continue
        local = center(values)
        own = fmean(abs(p.own - y) for p, y, _ in cases)
        region = fmean(abs(p.own + (local - (p.own if from_own else p.prior)) / 4 - y) for p, y, _ in cases)
        history = fmean(abs(p.h - y) for p, y, _ in cases)
        out[day] = own, region, history, region - history
    return out


def report(days, group, scored, openings):
    print("comparison, dives, dates, errors O R H, R minus H (metres)")

    def show(label, table):
        if table:
            n = sum(len(days[d]) for d in table)
            print(label, n, len(table), *(f"{fmean(col):.6f}" for col in zip(*table.values())))

        else:
            print(label, "no reference")

    for label, pool in [("scored", scored), ("all openings", openings)]:
        print(label, "available by date before exclusion", {d: len(v) for d, v in sorted(pool.items())})
        if len(pool) < 2:
            print("no other date in this pool")
            continue
        within = {d: v for d, v in pool.items() if d in group}
        for scope, source in [("within set", within), ("both sets", pool)]:
            if source is pool and within.keys() == pool.keys():
                continue
            show(scope, errors(days, source))
            show(scope + " median", errors(days, source, center=median))
            show(scope + " from O", errors(days, source, from_own=True))
            show(scope + " median from O", errors(days, source, center=median, from_own=True))
        if any(d in LINKS for d in pool):
            show("both sets excluding linked dates", errors(days, pool, unlink=True))
        # The initial control used scored dives within set. The review used all openings across sets.
        source = within if pool is scored else pool
        show("earlier dates only", errors(days, source, earlier=True))
        for day, row in errors(days, source).items():
            show(day, {day: row})
        for drop in sorted(source):
            kept = {d: rows for d, rows in days.items() if d != drop}
            show("omit " + drop, errors(kept, {d: v for d, v in source.items() if d != drop}))


def main(path):
    tracks = m.read(path)
    sets = {}
    for label, group in [("original", m.OLD), ("extra", m.NEW)]:
        issued = m.combine(tracks, m.screen(tracks, group))
        rows = [r for r in m.evaluate(tracks, issued) if r[1] is not None]
        sets[label] = m.by_day(rows)
        previous = {(p.b, p.j - 1) for p, _, _ in rows}
        histories = [(f.a, f.history) for p, _, _ in rows for f in p.legs if f.history is not None]
        print(label, "A depths also used as B prior", sum(h in previous for h in histories), "/", len(histories))
        for p, y, _ in sets[label].get("2015-04-10", []):
            (f,) = p.legs
            gain = abs(y - p.own) - abs(y - p.h)
            print("mirror B / previous / A / history / gain", p.b, p.j, f.a, f.history + 1, round(gain, 6))
    for region, tags in REGIONS.items():
        dates = {d: names for d, names in (m.OLD | m.NEW).items() if next(iter(names))[-4:-1] in tags}
        openings = {
            d: [y for tag in names for op in tracks[tag].opens if (y := tracks[tag].target(op)) is not None]
            for d, names in dates.items()
        }
        scored = {d: [y for _, y, _ in rows] for days in sets.values() for d, rows in days.items() if d in dates}
        for label, days in sets.items():
            subset = {d: rows for d, rows in days.items() if d in dates}
            if subset:
                print(label, region)
                report(subset, m.OLD if label == "original" else m.NEW, scored, openings)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
