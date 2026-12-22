"""Conditional partner-gap forecast on the seven S01 development dates (stdlib)."""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from statistics import mean

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
# One prespecified tag per day, regardless of how many opportunities it has.
DAYS = {"sw106a": "2014-04-16", "sw114a": "2014-04-24",
        "sw119a": "2014-04-29", "sw061b": "2015-03-02",
        "sw078a": "2015-03-19", "sw085a": "2015-03-26", "sw090a": "2015-03-31"}


@dataclass(frozen=True)
class Call:
    row: int       # 1 = first data row after header
    role: int      # local to this recording
    clicks: tuple[Decimal, ...]  # absolute recorder times, including the start

    @property
    def start(self):
        return self.clicks[0]

    @property
    def gap(self):
        return self.clicks[1] - self.start if len(self.clicks) >= 2 else None

    def through(self, time):
        return Call(self.row, self.role, tuple(t for t in self.clicks if t <= time))


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != S01:
        raise ValueError("Unexpected S01 checksum; see SOURCES.md")
    groups = defaultdict(list)
    raw_counts = Counter()
    with path.open(newline="", encoding="utf-8-sig") as f:
        for i, r in enumerate(csv.DictReader(f), 1):
            tag = r["REC"][:6]
            if tag not in DAYS:
                raw_counts["other tags/dates"] += 1
                continue
            raw_counts["selected rows"] += 1
            # Decode the annotation once. nClicks separates real ICIs from padding.
            intervals = [Decimal(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"]))]
            start = Decimal(r["TsTo"])
            if not start.is_finite() or any(not g.is_finite() or g <= 0 for g in intervals):
                raise ValueError(f"invalid S01 mark on line {i + 1}")
            c = Call(i, int(r["Whale"]), tuple(accumulate(intervals, initial=start)))
            groups[DAYS[tag], r["REC"]].append(c)
    return groups, raw_counts


def issue(ordered, i, counts):
    """Use only marks through the cue's second click. Return status and log predictions."""
    if i < 2:
        return "lack history", None
    old, b, a = ordered[i-2:i+1]
    if not (old.role == a.role != b.role and min(a.role, b.role) > 0):
        return "role sequence", None
    # All three starts are already known, so ties at those starts are visible.
    if a.gap is None or any(counts[c.start] > 1 for c in (old, b, a)):
        return "ambiguous history or cue", None
    t = a.clicks[1]
    old, b = old.through(t), b.through(t)
    if old.gap is None or b.gap is None:
        return "ambiguous history or cue", None
    # An unseen continuation cannot veto a forecast. Equality counts as overlap.
    if old.clicks[-1] >= b.start or b.clicks[-1] >= a.start:
        return "visible history overlap", None
    if a.start - old.start > 16:
        return "history too old", None
    if i + 1 < len(ordered) and ordered[i+1].start <= t:
        return "next start by landmark", None
    logb, loga, logo = map(math.log, (b.gap, a.gap, old.gap))
    return "issued", (logb, (logb + loga) / 2, (logb + logo) / 2)


def gaps(calls):
    """Classify the immediate next start only after freezing all three predictions."""
    ordered = sorted(calls, key=lambda c: (c.start, c.row))
    counts = Counter(c.start for c in ordered)
    for i, a in enumerate(ordered):
        status, preds = issue(ordered, i, counts)
        if preds is None:
            yield status, None
            continue
        old, b = ordered[i-2:i]
        nxt = ordered[i+1] if i+1 < len(ordered) else None
        if nxt is None:
            yield "issued: record ends", None
        elif nxt.start - a.clicks[1] > 5:
            yield "issued: beyond five seconds", None
        elif nxt.role != b.role:
            yield "issued: different role", None
        elif counts[nxt.start] > 1 or nxt.gap is None:
            yield "issued: ambiguous return", None
        else:
            logy = math.log(nxt.gap)
            errs = tuple(abs(p-logy) for p in preds)
            yield "scored", (errs, (old.row, b.row, a.row, nxt.row),
                             tuple(float(c.gap) for c in (old, b, a, nxt)))


def run(path):
    groups, source = read(path)
    sums = Counter()
    issued = Counter()
    dates = defaultdict(list)
    records = defaultdict(set)
    for (day, rec), calls in sorted(groups.items()):
        for status, observation in gaps(calls):
            sums[status] += 1
            if status.startswith("issued:") or status == "scored":
                issued[day] += 1
            if observation is not None:
                dates[day].append(observation)
                records[day].add(rec)
    print("Selected rows, other rows:", source["selected rows"], source["other tags/dates"])
    print("Status (one per selected row):", dict(sorted(sums.items())))
    print("Issued, scored, distinct scored REC:", sum(issued.values()), sums["scored"],
          sum(map(len, records.values())))
    print("date  records  issued  returns  own  current-blend  previous-blend (mean absolute log error)")
    day_means = []
    for day in sorted(DAYS.values()):
        obs = dates[day]
        if not obs:
            print(day, 0, issued[day], 0, "NA")
            continue
        vals = tuple(mean(o[0][j] for o in obs) for j in range(3))
        day_means.append(vals)
        print(day, len(records[day]), issued[day], len(obs), *(f"{v:.5f}" for v in vals))
    if not day_means:
        print("No scored dates")
        return
    print("Macro:", *(f"{mean(col):.5f}" for col in zip(*day_means)))
    # Gains > 0 favor the current caller over that comparator.
    gains = [(p-c,h-c) for p,c,h in day_means]
    for i, name in enumerate(("own", "previous-blend")):
        vals = [g[i] for g in gains]
        loo = [mean(vals[:j] + vals[j+1:]) for j in range(len(vals))] if len(vals)>1 else []
        print("Gain vs", name, f"{mean(vals):.5f}", "LODO range",
              f"{min(loo):.5f} to {max(loo):.5f}" if loo else "NA")
    best_miss = max((o for obs in dates.values() for o in obs),
                    key=lambda o: o[0][1]-o[0][0])
    print("Largest loss to own history: rows, gaps(seconds), errors =", best_miss[1:],
          tuple(round(e, 5) for e in best_miss[0]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dialogues", type=Path)
    run(p.parse_args().dialogues)
