"""T-535. Conditional next-click forecast. Standard library, no network."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from itertools import accumulate, combinations, islice
from pathlib import Path
from statistics import fmean, median

# Historical field roster and coarse age classes from #196. Times in ns.
UNIT = {i: u for u, ids in {"F": "5130 5560 5561 5563 5722 5703 5727",
                            "U": "5151 5562 6058 6035"}.items() for i in ids.split()}
MALE = {"5703", "5727", "6035"}
YOUNG = MALE | {"6058"}
MS = 1_000_000
LABELS = "repeat sex all mixed stage history history+sex".split()


def check(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(f"Unexpected version of {path.name}")


@dataclass(frozen=True)
class Call:
    key: int
    day: str
    whale: str
    gaps: tuple


def inputs(folder, later):
    source = folder / "S01/DominicaCodas.csv"
    index = folder / "borrow-links.csv"
    check(source, "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    check(index, "75e311fa035b751639f2c059e75b8bceae54cd90f30a138d79abc33cc378a466")
    calls, by_date = {}, defaultdict(list)
    with source.open(encoding="utf-8-sig") as f:
        for row in islice(csv.DictReader(f), 4930):
            day = datetime.strptime(row["Date"], "%d/%m/%Y").date().isoformat()
            if not later and day > "2005-12-31":
                continue
            key = int(row["codaNUM2018"])
            gaps = tuple(round(float(row[f"ICI{i}"]) * 1e9)
                         for i in range(1, int(row["nClicks"])))
            whale = row["IDN"]
            calls[key] = Call(key, day, whale, gaps)
            if whale in UNIT:
                assert UNIT[whale] == row["Unit"]
                if len(gaps) >= 3:
                    by_date[day, len(gaps)].append(calls[key])

    disputed = set()
    for group in by_date.values():
        for a, b in combinations(group, 2):
            if a.whale != b.whale and all(abs(x-y) <= 2*MS for x, y in zip(a.gaps, b.gaps)):
                disputed.update((a.key, b.key))
    history = defaultdict(list)
    for call in calls.values():
        if call.key not in disputed and call.whale in UNIT and len(call.gaps) >= 2:
            history[call.whale].append(call)

    groups, inventory = defaultdict(list), Counter()
    with index.open() as f:
        for r in csv.DictReader(f):
            if int(r["key"]) not in (1, 2, 3, 4, 9, 10, 11):
                continue
            key = int(r["uid"])
            if key not in calls:
                continue
            call = calls[key]
            inventory["indexed"] += 1
            inventory["clicks"] += 1 + len(call.gaps)
            if not r["clip"]:
                inventory["unlinked"] += 1
                continue
            groups[int(r["group"])].append((int(r["relative_ns"]), key))
            inventory["mapped clicks"] += 1 + len(call.gaps)
    return calls, disputed, history, groups, inventory


@dataclass(frozen=True)
class Trial:
    group: int
    a: Call
    b: Call
    lead: int  # B1 minus A3
    clash: bool  # retrospective B3 ambiguity
    hist: float
    used: int

    @property
    def same(self):
        return (self.a.whale in MALE) == (self.b.whale in MALE)

    @property
    def change(self):
        x, y = self.a.gaps[:2]
        return (y-x) / (x+y)

    def forecasts(self):
        b = self.b.gaps[0]
        delta = 0.5 * b * self.change
        stage = (self.a.whale in YOUNG) == (self.b.whale in YOUNG)
        return (b, b + self.same*delta, b + delta, b + (not self.same)*delta,
                b + stage*delta, self.hist, max(0, self.hist + self.same*delta))

    def errors(self):
        return tuple(abs(x - self.b.gaps[1])/MS for x in self.forecasts())


def select(data):
    calls, disputed, history, groups, inventory = data
    counts, out = Counter(), []
    for group, members in sorted(groups.items()):
        seq = sorted(members)
        assert len({calls[k].day for _, k in seq}) == 1
        starts = Counter(t for t, _ in seq)
        times = {k: list(accumulate(calls[k].gaps, initial=t)) for t, k in seq}
        counts["first"] += 1
        for (ta, i), (tb, j) in zip(seq, seq[1:]):
            a, b = calls[i], calls[j]
            if starts[ta] != 1 or starts[tb] != 1:
                counts["tie"] += 1
            elif tb-ta > 2000*MS:
                counts["late"] += 1
            elif a.whale not in UNIT or b.whale not in UNIT:
                counts["ID"] += 1
            elif a.whale == b.whale:
                counts["repeat"] += 1
            elif {i, j} & disputed:
                counts["disputed"] += 1
            elif len(a.gaps) < 2 or not b.gaps or min(*a.gaps[:2], b.gaps[0]) < 15*MS:
                counts["prefix"] += 1
            elif times[i][2] > times[j][1] - 100*MS:
                counts["margin"] += 1
            elif any(abs(u-v) <= 2*MS for k, n in [(i, 3), (j, 2)] for u in times[k][:n]
                     for other in times if other != k for v in times[other] if v <= times[j][1]):
                counts["competing"] += 1
            elif len(b.gaps) < 2:
                counts["unknown"] += 1
            else:
                prior = sorted((p for p in history[b.whale] if p.day < b.day),
                               key=lambda p: (abs(p.gaps[0]-b.gaps[0]), p.key))[:15]
                h = median(p.gaps[1] for p in prior) if len(prior) >= 5 else b.gaps[0]
                clash = any(abs(v-times[j][2]) <= 2*MS for k in times if k != j for v in times[k])
                out.append(Trial(group, a, b, tb-times[i][2], clash, h, len(prior)))
                counts["scored"] += 1
    assert sum(counts.values()) + inventory["unlinked"] == inventory["indexed"]
    print("inventory", dict(inventory), "disputed", sorted(disputed), "screens", dict(counts))
    return out


def weights(rows):
    n = Counter(t.b.day for t in rows)
    return [1/(len(n)*n[t.b.day]) for t in rows]


def scores(rows):
    w = weights(rows)
    return [sum(a*b for a, b in zip(w, col)) for col in zip(*(t.errors() for t in rows))]


def numbers(seq):
    return " ".join(f"{x:.6f}" for x in seq)


def report(label, rows):
    print(label, len(rows), sum(t.same for t in rows), numbers(scores(rows)) or "unavailable")


def challenges(rows):
    if not rows:
        return
    report("earlier than B1", [t for t in rows if t.lead >= 100*MS])
    report("clear B3", [t for t in rows if not t.clash])
    if any(t.b.day.startswith("2010") for t in rows):
        # Canopener is the only younger female, so these pairs separate the two rules.
        report("sex != stage", [t for t in rows if "6058" in (t.a.whale, t.b.whale)])
        report("sex == stage", [t for t in rows if "6058" not in (t.a.whale, t.b.whale)])
        report("omit March 2010", [t for t in rows if t.b.day != "2010-03-04"])
        report("omit 1609 -> 1681", [t for t in rows if (t.a.key, t.b.key) != (1609, 1681)])
    print("history fallback", sum(t.used < 5 for t in rows))
    for field, ids in [("day", lambda t: {t.b.day}), ("group", lambda t: {t.group}),
                       ("decision", lambda t: {t.b.key}),
                       ("whale", lambda t: {t.a.whale, t.b.whale})]:
        drop = []
        for key in sorted(set.union(*(ids(t) for t in rows))):
            kept = [t for t in rows if key not in ids(t)]
            if kept:
                r, s, a, *_ = scores(kept)
                drop.append((r-s, a-s))
        for ref, col in zip(["repeat", "all"], zip(*drop)):
            print("omit", field, "gain vs", ref, numbers([min(col), max(col)]))

    # The absolute loss is piecewise linear. Check endpoints and all exact fits.
    r, s, *_ = scores(rows)
    w = weights(rows)
    residuals = [t.b.gaps[1] - t.b.gaps[0] for t in rows]
    scales = [t.b.gaps[0]*0.5*t.same for t in rows]
    changes = [t.change for t in rows]
    slope = [x*y for x, y in zip(scales, changes)]
    points = {0, 2} | {x/y for x, y in zip(residuals, slope) if y and 0 <= x/y <= 2}
    best = min((sum(v*abs(x-m*y)/MS for v, x, y in zip(w, residuals, slope)), m)
               for m in points)
    print("oracle error, multiplier, saving", numbers([*best, r-best[0]]))
    columns = list(zip(*(t.errors() for t in rows)))
    print("equal-case repeat, sex, all", numbers(fmean(c) for c in columns[:3]))

    # Secondary pace control. A filter can remove breakpoints but adds none.
    ratios = [max(t.a.gaps[0], t.b.gaps[0])/min(t.a.gaps[0], t.b.gaps[0]) for t in rows]

    def filtered(limit, m, deltas=slope):
        return sum(v*abs(x - (m*y if z <= limit else 0))/MS
                   for v, x, y, z in zip(w, residuals, deltas, ratios))

    print("factor two n same, loss", sum(t.same and z <= 2 for t, z in zip(rows, ratios)),
          numbers([filtered(2, 1)]))
    everyone = [t.b.gaps[0]*t.change/2 for t in rows]
    print("factor two everyone", numbers([filtered(2, 1, everyone)]))
    low = min(filtered(z, m) for z in set(ratios) | {1} for m in points)
    print("oracle ratio + multiplier error, saving", numbers([low, r-low]))

    blocks = defaultdict(list)
    for i, t in enumerate(rows):
        blocks[t.b.day, t.a.whale].append(i)
    rng = random.Random(48)
    tail = 1
    for _ in range(9999):
        rotated = changes.copy()
        for block in blocks.values():
            shift = rng.randrange(len(block))
            for i, j in zip(block, block[shift:]+block[:shift]):
                rotated[i] = changes[j]
        loss = sum(v*abs(x-b*c)/MS for v, x, b, c in zip(w, residuals, scales, rotated))
        tail += loss <= s + 1e-10
    print("rotation <= sex loss", tail, "/ 10000")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--all", action="store_true", help="include both 2010 dates")
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    rows = select(inputs(args.folder, args.all))
    print("scored groups, codas, whales, unordered pairs",
          len({t.group for t in rows}), len({c.key for t in rows for c in (t.a, t.b)}),
          len({c.whale for t in rows for c in (t.a, t.b)}),
          len({frozenset((t.a.whale, t.b.whale)) for t in rows}))
    print("sample n same", *LABELS, "(MAE in ms)")
    for day in sorted({t.b.day for t in rows}):
        report(day, [t for t in rows if t.b.day == day])
    for era in ("2005", "2010", "pooled"):
        sample = [t for t in rows if t.b.day.startswith(era) or era == "pooled"]
        if not sample or (era == "pooled" and not args.all):
            continue
        report(era, sample)
        for label in ["FF", "MM", "FM", "MF"]:
            subset = [t for t in sample if label == "".join(
                "M" if i in MALE else "F" for i in (t.a.whale, t.b.whale))]
            report(label, subset)
        print("same, mixed coverage (n, dates)", [
            (sum(t.same == v for t in sample), len({t.b.day for t in sample if t.same == v}))
            for v in (True, False)])
        for ref in [0, 2, 4]:
            delta = [t.errors()[1]-t.errors()[ref] for t in sample]
            print("sex vs", LABELS[ref], "wins ties losses",
                  sum(x < 0 for x in delta), delta.count(0), sum(x > 0 for x in delta))
        challenges(sample)
    if args.details:
        print("group A B ID_A ID_B A3_to_B1_ms clash history_n observed_ms forecasts_ms errors_ms")
        for t in rows:
            print(t.group, t.a.key, t.b.key, t.a.whale, t.b.whale, t.lead/MS, int(t.clash),
                  t.used, t.b.gaps[1]/MS, numbers(x/MS for x in t.forecasts()), numbers(t.errors()))


if __name__ == "__main__":
    main()
