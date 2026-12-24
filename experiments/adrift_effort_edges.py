"""Compare regular-click endpoints at ADRIFT full-effort run edges."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean
import warnings

import rdata

HOUR = 3_600_000
DAY = 24 * HOUR
ENTRANCE, EXIT = 1, -1
PINS = {
    "pmBin_adrift.rdata": "e677f5a57f8f0118bec95f1a7040551a43fa60bd7545165080174e85049fd656",
    "ADRIFT_pmLogs.rds": "52fc23b56a3e1d2f689bbc782bfddd91ea454b7aa16f984bc16aa6c3ef3fd2b3",
    "PmMasking.rds": "8fb0be0aaa8b0d4283359ccccca38eed82a43ee14987b2d373a28b62ad26fb4a",
}
CASE_HEADER = "drifter\tday\tdirection\tedge_hour_ms\tneighbor\tstart_e\tstart_i1\tstart_i2\tend_e\tend_i1\tend_i2\n"


@dataclass(frozen=True)
class Case:
    drifter: str
    hour: int
    direction: int
    neighbor: str
    starts: tuple[int, int, int]
    ends: tuple[int, int, int]

    @property
    def day(self):
        return self.hour // DAY

    def line(self):
        fields = self.drifter, self.day, self.direction, self.hour, self.neighbor, *self.starts, *self.ends
        return "\t".join(map(str, fields))

    def measures(self):
        start_inner = mean(self.starts[1:])
        end_inner = mean(self.ends[1:])
        oriented = self.direction * (self.starts[0] - start_inner - self.ends[0] + end_inner)
        return self.starts[0], start_inner, self.ends[0], end_inner, oriented


def milliseconds(seconds):
    return round(seconds * 1000)


def load(folder):
    for name, digest in PINS.items():
        if sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"mismatched input: {name}")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "Missing constructor for R class")
        bins = rdata.read_rda(folder / "pmBin_adrift.rdata")
        logs = rdata.read_rds(folder / "ADRIFT_pmLogs.rds")
        masking = rdata.read_rds(folder / "PmMasking.rds")
    by_kind = []
    for name in ("pmBinClick_adrift", "pmBinSlow_adrift"):
        table = {}
        for row in bins[name].itertuples(index=False):
            hour = milliseconds(row.UTC)
            key = row.DriftName, hour
            if hour % HOUR or key in table or not 0 <= row.pctEff <= 1:
                raise ValueError(f"invalid hourly key or fraction: {key}")
            table[key] = row.pctEff
        by_kind.append(table)
    if by_kind[0] != by_kind[1]:
        raise ValueError("single-category effort tables disagree")
    intervals = {
        (row.DriftName, milliseconds(row.UTC), milliseconds(row.end))
        for row in logs.itertuples(index=False)
        if row.species == "Pm" and row.call == "Clicks"
    }
    starts, ends, masks = defaultdict(list), defaultdict(list), defaultdict(list)
    for drifter, start, end in intervals:
        if start >= end:
            raise ValueError("nonpositive regular-click interval")
        starts[drifter].append(start)
        ends[drifter].append(end)
    for row in masking.itertuples(index=False):
        start, end = milliseconds(row.UTC), milliseconds(row.end)
        if row.call != "Masking" or start >= end:
            raise ValueError("invalid mask")
        masks[row.DriftName].append((start, end))
    for times in (*starts.values(), *ends.values()):
        times.sort()
    return by_kind[0], masks, starts, ends


def count_hour(times, hour, bisect):
    return bisect(times, hour + HOUR) - bisect(times, hour)


def collect(effort, masks, starts, ends):
    full = {key for key, value in effort.items() if value == 1}
    flow = Counter()
    cases = []
    for drifter, hour in sorted(full):
        for direction in (ENTRANCE, EXIT):
            neighbor = drifter, hour - direction * HOUR
            if neighbor in full:
                continue
            kind = "incomplete" if neighbor in effort else "unknown"
            hours = [hour + direction * offset * HOUR for offset in range(3)]
            low, high = min(hours), max(hours) + HOUR
            if any((drifter, candidate) not in full for candidate in hours):
                flow[direction, "short-run"] += 1
            elif low // DAY != (high - 1) // DAY:
                flow[direction, "cross-date"] += 1
            elif any(max(low, a) < min(high, b) for a, b in masks.get(drifter, ())):
                flow[direction, "mask-overlap"] += 1
            else:
                first = tuple(count_hour(starts.get(drifter, ()), h, bisect_left) for h in hours)
                last = tuple(count_hour(ends.get(drifter, ()), h, bisect_right) for h in hours)
                cases.append(Case(drifter, hour, direction, kind, first, last))
                flow[direction, kind] += 1
    return cases, flow


def average_measures(values):
    return tuple(mean(column) for column in zip(*values))


def by_date(cases):
    drifter_dates = defaultdict(list)
    for case in cases:
        drifter_dates[case.drifter, case.day, case.direction].append(case.measures())
    dates = defaultdict(list)
    for (_, day, direction), values in drifter_dates.items():
        dates[day, direction].append(average_measures(values))
    return {key: average_measures(values) for key, values in dates.items()}


def per_direction(values):
    return {
        direction: average_measures(rows)
        for direction in (ENTRANCE, EXIT)
        if (rows := [value for (_, sign), value in values.items() if sign == direction])
    }


def overall(metrics):
    if len(metrics) == 2:
        return mean(values[-1] for values in metrics.values())
    return None


def components(cases):
    drifter_days, day_drifters = defaultdict(set), defaultdict(set)
    for case in cases:
        drifter_days[case.drifter].add(case.day)
        day_drifters[case.day].add(case.drifter)
    unseen = set(day_drifters)
    while unseen:
        first = min(unseen)
        block, pending = {first}, [first]
        while pending:
            for drifter in sorted(day_drifters[pending.pop()]):
                new_days = drifter_days[drifter] - block
                pending.extend(sorted(new_days))
                block.update(new_days)
        unseen.difference_update(block)
        yield sorted(block)


def quantile(values, probability):
    position = (len(values) - 1) * probability
    left = int(position)
    right = min(left + 1, len(values) - 1)
    return values[left] + (position - left) * (values[right] - values[left])


def bootstrap(blocks, date_measures):
    block_totals = []
    for block in blocks:
        values = [
            [date_measures[day, direction][-1] for day in block if (day, direction) in date_measures]
            for direction in (ENTRANCE, EXIT)
        ]
        block_totals.append([(sum(rows), len(rows)) for rows in values])
    rng = Random(397)
    result, skipped = [], 0
    for _ in range(10_000):
        selected = [block_totals[rng.randrange(len(blocks))] for _ in blocks]
        entrance, exit_ = zip(*selected)
        n_in = sum(count for _, count in entrance)
        n_out = sum(count for _, count in exit_)
        if n_in and n_out:
            result.append((sum(total for total, _ in entrance) / n_in
                           + sum(total for total, _ in exit_) / n_out) / 2)
        else:
            skipped += 1
    result.sort()
    interval = tuple(quantile(result, p) for p in (.025, .975)) if result else None
    return interval, skipped


def omit_one(cases, field):
    results = [
        overall(per_direction(by_date(case for case in cases if getattr(case, field) != removed)))
        for removed in sorted({getattr(case, field) for case in cases})
    ]
    finite = [value for value in results if value is not None]
    return (min(finite), max(finite)) if finite else None, len(results) - len(finite)


def formatted(values):
    return " ".join(f"{value:+.9f}" for value in values) if values else "NA"


def report(cases, flow):
    dates = by_date(cases)
    metrics = per_direction(dates)
    point = overall(metrics)
    endpoints = {direction: {case.day for case in cases if case.direction == direction
                             and any(case.starts + case.ends)} for direction in (ENTRANCE, EXIT)}
    blocks = list(components(cases))
    any_info = sum(bool(set(block) & (endpoints[ENTRANCE] | endpoints[EXIT])) for block in blocks)
    direction_info = [sum(bool(set(block) & endpoints[direction]) for block in blocks)
                      for direction in (ENTRANCE, EXIT)]
    interval, skipped = bootstrap(blocks, dates)
    omissions = [omit_one(cases, field) for field in ("day", "drifter")]
    print(f"cases {len(cases)}, dates {len({case.day for case in cases})}, "
          f"drifters {len({case.drifter for case in cases})}, blocks {len(blocks)}")
    print(f"informative blocks {any_info}; entrance {direction_info[0]}; exit {direction_info[1]}")
    for direction, label in ((ENTRANCE, "entrance"), (EXIT, "exit")):
        print(label, "flow", {reason: count for (sign, reason), count in sorted(flow.items()) if sign == direction})
        print(label, "start edge/inner, end edge/inner, net", formatted(metrics.get(direction)))
        for neighbor in ("incomplete", "unknown"):
            subset = [case for case in cases if case.direction == direction and case.neighbor == neighbor]
            print(label, neighbor, len(subset), formatted(per_direction(by_date(subset)).get(direction)))
        adverse = sum(case.measures()[-1] < 0 for case in cases if case.direction == direction)
        favorable = sum(case.measures()[-1] > 0 for case in cases if case.direction == direction)
        print(label, "favorable/adverse/tied cases", favorable, adverse,
              sum(case.direction == direction for case in cases) - favorable - adverse)
    print("primary", formatted(None if point is None else (point,)))
    print("95% interval", formatted(interval), "skipped", skipped)
    for label, (span, missed) in zip(("date", "drifter"), omissions):
        print("leave one", label, formatted(span), "missing direction", missed)
    if any_info < 10 or min(direction_info) < 4:
        verdict = "insufficient support"
    elif (point >= .05 and interval[0] > 0 and all(values[-1] > 0 for values in metrics.values())
          and all(span and span[0] > 0 and missed == 0 for span, missed in omissions)):
        verdict = "supports planned endpoint concentration"
    elif interval[1] < 0:
        verdict = "supports reverse contrast and rules out planned size"
    elif interval[1] < .05:
        verdict = "rules out planned size"
    else:
        verdict = "inconclusive"
    print("verdict", verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--cases", type=Path, help="optional local case table")
    args = parser.parse_args()
    cases, flow = collect(*load(args.data_dir))
    report(cases, flow)
    case_bytes = (CASE_HEADER + "".join(line + "\n" for line in sorted(case.line() for case in cases))).encode("utf-8")
    print("case SHA-256", sha256(case_bytes).hexdigest())
    if args.cases:
        args.cases.write_bytes(case_bytes)


if __name__ == "__main__":
    main()
