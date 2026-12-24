"""Replay the frozen mirror-rhythm plan in experiments/mirror-rhythm-plan.md.

Only the Python standard library is used. Raw CSV inputs stay outside Git.
--gate reports eligibility without scoring B's rhythm; --self-test uses no data.
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

S01_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
MIN_GAP, MAX_GAP = Decimal("0.25"), Decimal("5")
MAX_HISTORY = Decimal("30")


@dataclass(frozen=True)
class Coda:
    row: int
    rec: str
    role: int
    start: Decimal
    clicks: int
    intervals: tuple
    date: str

    @property
    def span(self):
        return sum(self.intervals, Decimal(0))

    @property
    def end(self):
        return self.start + self.span

    @property
    def shape(self):
        # Decimal input is converted only after eligibility is decided.
        gaps = [float(x) for x in self.intervals]
        total = sum(gaps)
        cumulative = [0.0]
        for gap in gaps:
            cumulative.append(cumulative[-1] + gap)
        result = []
        for j in (1, 2, 3):
            u = self.clicks - 1
            x = u * j / 4
            left = int(math.floor(x))
            fraction = x - left
            if left >= u:
                value = cumulative[-1]
            else:
                value = cumulative[left] * (1 - fraction) + cumulative[left + 1] * fraction
            result.append(value / total)
        return tuple(result)


def reverse(shape):
    return tuple(1.0 - shape[2 - j] for j in range(3))


def mse(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b)) / 3


def parse_csv(path, selected_tag, date):
    codas = []
    with open(path, newline="", encoding="utf-8-sig") as handle:
        for row_number, row in enumerate(csv.DictReader(handle), 2):
            if selected_tag:
                if "Tag" in row:
                    if row["Tag"] != selected_tag:
                        continue
                elif not row["REC"].startswith(selected_tag):
                    continue
            try:
                count = int(row["nClicks"])
                start = Decimal(row["TsTo"])
                intervals = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, count))
                role = int(row["Whale"])
            except (ValueError, TypeError, ArithmeticError):
                continue
            codas.append(Coda(row_number, row["REC"], role, start, count, intervals, date))
    return codas


def load_s01(path):
    result = []
    for tag, date in DATES.items():
        result.extend(parse_csv(path, tag, date))
    return result


def valid(coda):
    if not 4 <= coda.clicks <= 12:
        return False
    if not Decimal("0.1") <= coda.span <= Decimal("8"):
        return False
    return all(Decimal("0.004") <= gap <= Decimal("2") for gap in coda.intervals)


def discriminative(coda):
    return math.sqrt(mse(coda.shape, reverse(coda.shape))) >= 0.02


def decoys_for(a, valid_codas):
    candidates = []
    for coda in valid_codas:
        if coda.rec != a.rec or coda.role != a.role or coda.end >= a.start:
            continue
        if abs(coda.clicks - a.clicks) > 1:
            continue
        ratio = coda.span / a.span
        if not Decimal("0.5") <= ratio <= Decimal("2"):
            continue
        candidates.append(coda)
    return sorted(candidates, key=lambda c: (c.end, c.row), reverse=True)[:10]


def select_exchanges(all_codas, strict_history=False):
    counts = defaultdict(int)
    counts["rows"] = len(all_codas)
    valid_codas = [c for c in all_codas if valid(c)]
    counts["valid_codas"] = len(valid_codas)
    by_date = defaultdict(list)
    for coda in all_codas:
        by_date[coda.date].append(coda)
    valid_by_date = defaultdict(list)
    for coda in valid_codas:
        valid_by_date[coda.date].append(coda)
    exchanges = []
    for date in sorted(DATES.values()) + (["2016-04-12"] if any(c.date == "2016-04-12" for c in all_codas) else []):
        panel_all = by_date[date]
        panel = valid_by_date[date]
        if not panel:
            continue
        counts[date + "_valid"] = len(panel)
        used_b = set()
        for a in sorted(panel, key=lambda c: (c.end, c.start, c.row)):
            if a.role == 1:
                continue
            counts[date + "_A"] += 1
            following = [b for b in panel if b.role == 1 and b.start > a.end]
            if not following:
                counts[date + "_no_B"] += 1
                continue
            b = min(following, key=lambda c: (c.start, c.row))
            delay = b.start - a.end
            if not MIN_GAP <= delay <= MAX_GAP:
                counts[date + "_delay"] += 1
                continue
            intervening = [c for c in panel_all if c.row != a.row and a.end <= c.start < b.start]
            if intervening:
                counts[date + "_intervening"] += 1
                continue
            if b.row in used_b:
                counts[date + "_duplicate_B"] += 1
                continue
            if strict_history:
                # Literal plan rule 3: B's immediately preceding role-1 coda
                # must have ended before A started; do not skip an overlap.
                prior = [c for c in panel if c.role == 1 and c.start < b.start]
                if not prior:
                    counts[date + "_no_history"] += 1
                    continue
                previous_b = max(prior, key=lambda c: (c.start, c.row))
                if previous_b.end >= a.start:
                    counts[date + "_history_overlaps_A"] += 1
                    continue
            else:
                # Published implementation: latest role-1 coda that ended
                # before A, even when a later role-1 coda overlapped A.
                prior = [c for c in panel if c.role == 1 and c.end < a.start]
                if not prior:
                    counts[date + "_no_history"] += 1
                    continue
                previous_b = max(prior, key=lambda c: (c.end, c.row))
            if a.start - previous_b.end > MAX_HISTORY:
                counts[date + "_old_history"] += 1
                continue
            if not discriminative(a):
                counts[date + "_palindrome"] += 1
                continue
            decoys = decoys_for(a, panel)
            if len(decoys) < 2:
                counts[date + "_few_decoys"] += 1
                continue
            exchanges.append((a, b, previous_b, tuple(decoys)))
            used_b.add(b.row)
            counts[date + "_scored"] += 1
    return exchanges, counts


def errors(exchange):
    a, b, history, decoys = exchange
    observed = b.shape
    e_h = mse(observed, history.shape)
    e_f = mse(observed, a.shape)
    e_r = mse(observed, reverse(a.shape))
    e_d = sum(mse(observed, reverse(d.shape)) for d in decoys) / len(decoys)
    return e_h, e_f, e_r, e_d


def aggregate(exchanges):
    rows = []
    by_date = defaultdict(list)
    for exchange in exchanges:
        by_date[exchange[0].date].append(errors(exchange))
    for date, values in sorted(by_date.items()):
        means = [sum(v[j] for v in values) / len(values) for j in range(4)]
        gains = (means[1] - means[2], means[0] - means[2], means[3] - means[2])
        rows.append((date, len(values), *means, *gains, sum(gains) / 3))
    informative = len(rows)
    means = [sum(row[2 + j] * 1 for row in rows) / informative for j in range(4)] if rows else [0] * 4
    gains = (means[1] - means[2], means[0] - means[2], means[3] - means[2])
    return rows, means, gains, sum(gains) / 3


def print_counts(counts):
    print("selection counts (outcomes not scored by --gate)")
    for key in sorted(counts):
        print(key, counts[key])


def report(label, exchanges):
    rows, means, gains, combined = aggregate(exchanges)
    print(f"\n{label}: {len(exchanges)} exchanges, {len(rows)} informative dates")
    print("date n E_H E_F E_R E_D mirror_direction beyond_history cue_specificity combined")
    for row in rows:
        print(row[0], row[1], *(f"{x:.8f}" for x in row[2:]))
    if rows:
        print("equal_date", len(exchanges), *(f"{x:.8f}" for x in (*means, *gains, combined)))
        print("leave_one_date_out combined")
        for omitted in rows:
            remaining = [x for x in exchanges if x[0].date != omitted[0]]
            if remaining:
                print(omitted[0], f"{aggregate(remaining)[3]:.8f}")
    return combined


def self_test():
    a = Coda(2, "synthetic", 2, Decimal(0), 5, tuple(map(Decimal, ("0.2", "0.3", "0.8", "0.4"))), "synthetic")
    mirror = Coda(3, "synthetic", 1, Decimal(3), 5, tuple(reversed(a.intervals)), "synthetic")
    forward = Coda(4, "synthetic", 1, Decimal(3), 5, a.intervals, "synthetic")
    history = Coda(5, "synthetic", 1, Decimal(-2), 5, (Decimal("0.4"),) * 4, "synthetic")
    decoys = (Coda(6, "synthetic", 2, Decimal(-3), 5, (Decimal("0.3"),) * 4, "synthetic"),
              Coda(7, "synthetic", 2, Decimal(-4), 5, (Decimal("0.5"),) * 4, "synthetic"))
    planted_mirror = errors((a, mirror, history, decoys))
    assert planted_mirror[1] > 1e-6 and planted_mirror[2] < 1e-15
    planted_forward = errors((a, forward, history, decoys))
    assert planted_forward[2] > 1e-6 and planted_forward[1] < 1e-15
    same_session = errors((a, forward, history, (a, a)))
    assert same_session[3] == same_session[2]
    palindrome = Coda(8, "synthetic", 2, Decimal(0), 5, (Decimal("0.2"), Decimal("0.4"), Decimal("0.4"), Decimal("0.2")), "synthetic")
    assert not discriminative(palindrome)
    print("SELF_TEST_OK planted_mirror planted_forward shared_session palindrome_abstain")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dominica")
    parser.add_argument("--retagged")
    parser.add_argument("--gate", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--strict-history", action="store_true",
                        help="Apply plan rule 3 literally instead of the published history lookup")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.dominica or not args.retagged:
        parser.error("provide --dominica and --retagged, or --self-test")
    for path, expected in ((args.dominica, S01_SHA), (args.retagged, S19A_SHA)):
        digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        print(Path(path).name, digest)
        if digest != expected:
            raise SystemExit(f"SHA-256 mismatch for {path}")
    s01 = load_s01(args.dominica)
    s19a = parse_csv(args.retagged, "sw103a", "2016-04-12")
    s01_exchanges, s01_counts = select_exchanges(s01, args.strict_history)
    s19a_exchanges, s19a_counts = select_exchanges(s19a, args.strict_history)
    print_counts(s01_counts)
    print_counts(s19a_counts)
    if args.gate:
        print("S01 eligible", len(s01_exchanges), "S19A eligible", len(s19a_exchanges))
        return
    suffix = " strict-history" if args.strict_history else " published-history"
    report("S01 development" + suffix, s01_exchanges)
    report("S19A transfer" + suffix, s19a_exchanges)
    if args.details:
        print("\nsource rows: panel A_row B_row previous_B_row decoy_rows E_H E_F E_R E_D")
        for panel, exchanges in (("S01", s01_exchanges), ("S19A", s19a_exchanges)):
            for exchange in exchanges:
                a, b, history, decoys = exchange
                values = errors(exchange)
                print(panel, a.row, b.row, history.row,
                      ",".join(str(d.row) for d in decoys), *(f"{x:.10f}" for x in values))


if __name__ == "__main__":
    main()
