"""Replay experiments/complement-rhythm-plan.md using only the standard library.

Raw CSVs stay outside Git. --gate prints eligibility without response errors;
--self-test uses synthetic codas only.
"""
import argparse
import csv
import hashlib
import itertools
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
MIN_GAP, MAX_GAP, MAX_HISTORY = Decimal("0.25"), Decimal("5"), Decimal("30")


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

    def gaps(self, transform="forward"):
        if transform == "forward":
            return self.intervals
        if transform == "reverse":
            return tuple(reversed(self.intervals))
        if transform != "complement":
            raise ValueError(transform)
        ordered = sorted(enumerate(self.intervals), key=lambda item: (item[1], item[0]))
        values = [item[1] for item in ordered]
        result = list(self.intervals)
        for rank, (original, _) in enumerate(ordered):
            result[original] = values[-1 - rank]
        return tuple(result)

    def shape(self, transform="forward"):
        gaps = [float(x) for x in self.gaps(transform)]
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
            except (ValueError, TypeError, ArithmeticError, KeyError):
                continue
            codas.append(Coda(row_number, row["REC"], role, start, count, intervals, date))
    return codas


def valid(coda):
    return (4 <= coda.clicks <= 12 and Decimal("0.1") <= coda.span <= Decimal("8")
            and all(Decimal("0.004") <= gap <= Decimal("2") for gap in coda.intervals))


def discriminative(coda):
    return math.sqrt(mse(coda.shape(), coda.shape("complement"))) >= 0.02


def decoys_for(a, panel):
    candidates = [c for c in panel if c.rec == a.rec and c.role == a.role and c.end < a.start
                  and abs(c.clicks - a.clicks) <= 1
                  and Decimal("0.5") <= c.span / a.span <= Decimal("2")]
    return sorted(candidates, key=lambda c: (c.end, c.row), reverse=True)[:10]


def select_exchanges(all_codas):
    counts = defaultdict(int)
    counts["rows"] = len(all_codas)
    panel_valid = [c for c in all_codas if valid(c)]
    counts["valid_codas"] = len(panel_valid)
    by_date = defaultdict(list)
    valid_by_date = defaultdict(list)
    for coda in all_codas:
        by_date[coda.date].append(coda)
    for coda in panel_valid:
        valid_by_date[coda.date].append(coda)
    exchanges = []
    for date in sorted(by_date):
        panel_all = by_date[date]
        panel = valid_by_date[date]
        counts[date + "_valid"] = len(panel)
        used_b = set()
        for a in sorted(panel, key=lambda c: (c.end, c.start, c.row)):
            if a.role != 2:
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
            if any(c.row != a.row and a.end <= c.start < b.start for c in panel_all):
                counts[date + "_intervening"] += 1
                continue
            if b.row in used_b:
                counts[date + "_duplicate_B"] += 1
                continue
            prior = [c for c in panel if c.role == 1 and c.end < a.start]
            if not prior:
                counts[date + "_no_history"] += 1
                continue
            previous_b = max(prior, key=lambda c: (c.end, c.row))
            if a.start - previous_b.end > MAX_HISTORY:
                counts[date + "_old_history"] += 1
                continue
            if not discriminative(a):
                counts[date + "_indistinguishable"] += 1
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
    observed = b.shape()
    e_c = mse(observed, a.shape("complement"))
    e_f = mse(observed, a.shape())
    e_r = mse(observed, a.shape("reverse"))
    e_h = mse(observed, history.shape())
    e_d = sum(mse(observed, d.shape("complement")) for d in decoys) / len(decoys)
    return e_c, e_f, e_r, e_h, e_d


def exact_sign_flip(values):
    """Two-sided exact sign-flip test using the magnitudes of the date values."""
    if not values:
        return 1.0
    observed = abs(math.fsum(values))
    extreme = sum(
        abs(math.fsum(sign * value for sign, value in zip(signs, values))) >= observed
        for signs in itertools.product((-1, 1), repeat=len(values))
    )
    return extreme / (2 ** len(values))


def role1_during_a(exchange, all_codas):
    a = exchange[0]
    return any(c.rec == a.rec and c.role == 1 and c.start < a.end and c.end > a.start
               for c in all_codas)


def aggregate(exchanges):
    by_date = defaultdict(list)
    for exchange in exchanges:
        by_date[exchange[0].date].append(errors(exchange))
    rows = []
    for date, values in sorted(by_date.items()):
        means = [sum(v[j] for v in values) / len(values) for j in range(5)]
        e_c, e_f, e_r, e_h, e_d = means
        gains = (e_f - e_c, e_h - e_c, e_d - e_c)
        rows.append({"date": date, "n": len(values), "means": means,
                     "gains": gains, "combined": sum(gains) / 3})
    if not rows:
        return rows, [0] * 5, (0, 0, 0), 0, 0
    means = [sum(row["means"][j] for row in rows) / len(rows) for j in range(5)]
    e_c, e_f, e_r, e_h, e_d = means
    gains = (e_f - e_c, e_h - e_c, e_d - e_c)
    combined = sum(gains) / 3
    p_value = exact_sign_flip([row["combined"] for row in rows])
    return rows, means, gains, combined, p_value


def report(label, exchanges, all_codas=None):
    rows, means, gains, combined, p_value = aggregate(exchanges)
    print(f"\n{label}: {len(exchanges)} exchanges, {len(rows)} informative dates")
    print("date n E_C E_F E_R E_H E_D forward_gain history_gain decoy_gain combined")
    for row in rows:
        print(row["date"], row["n"], *(f"{x:.9f}" for x in row["means"]),
              *(f"{x:.9f}" for x in row["gains"]), f'{row["combined"]:.9f}')
    print("equal-date E_C E_F E_R E_H E_D:", *(f"{x:.9f}" for x in means))
    print("gains forward/history/decoy:", *(f"{x:.9f}" for x in gains))
    print(f"combined={combined:.9f} sign_flip_p={p_value:.9f}")
    if all_codas is not None:
        strict = [exchange for exchange in exchanges if not role1_during_a(exchange, all_codas)]
        strict_rows, _, _, strict_combined, _ = aggregate(strict)
        negative = sum(row["combined"] < 0 for row in strict_rows)
        print(f"role1_during_A={len(exchanges) - len(strict)} no_role1_during_A={len(strict)}")
        print(f"no_role1_during_A combined={strict_combined:.9f} "
              f"negative_dates={negative}/{len(strict_rows)}")
    omissions = []
    for omitted in sorted({exchange[0].date for exchange in exchanges}):
        kept = [exchange for exchange in exchanges if exchange[0].date != omitted]
        _, _, _, value, _ = aggregate(kept)
        omissions.append((omitted, value))
        print(f"leave_out={omitted} combined={value:.9f}")
    passed = (len(rows) >= 2 and combined >= 0.003 and all(x > 0 for x in gains)
              and means[0] < means[2] and omissions and all(x > 0.003 for _, x in omissions)
              and p_value <= 0.05)
    print("VERDICT:", "CANDIDATE" if passed else "FAILED_OR_INCONCLUSIVE")
    return rows, means, gains, combined, p_value


def self_test():
    def coda(gaps):
        return Coda(1, "synthetic", 2, Decimal(0), len(gaps) + 1,
                    tuple(Decimal(str(x)) for x in gaps), "synthetic")
    a = coda([0.15, 0.2, 0.4, 0.9])
    assert sorted(a.gaps("complement")) == sorted(a.intervals)
    assert a.gaps("complement") == tuple(reversed(a.intervals))  # strictly increasing input
    b = coda([0.9, 0.4, 0.2, 0.15])
    assert mse(b.shape(), a.shape("complement")) < 1e-12
    assert mse(b.shape(), a.shape()) > 0.001
    history = coda([0.2, 0.2, 0.9, 0.15])
    d1, d2 = coda([0.2, 0.3, 0.7, 0.2]), coda([0.3, 0.2, 0.6, 0.2])
    exchange = (a, b, history, (d1, d2))
    e_c, e_f, e_r, e_h, e_d = errors(exchange)
    assert e_c < min(e_f, e_h, e_d)
    assert abs(e_c - e_r) < 1e-12  # monotone input makes complement and reverse identical
    irregular = coda([0.4, 0.2, 0.9, 0.15])
    assert irregular.gaps("complement") == tuple(map(Decimal, ("0.2", "0.4", "0.15", "0.9")))
    answer = coda([0.2, 0.4, 0.15, 0.9])
    assert mse(answer.shape(), irregular.shape("complement")) < 1e-12
    assert mse(answer.shape(), irregular.shape("reverse")) > 0.001
    assert exact_sign_flip([1.0] * 7) == 0.015625
    assert exact_sign_flip([1.0, -2.0, -3.0, -4.0, -5.0, -6.0, -7.0]) == 0.03125
    print("SELF_TEST_OK", e_c, e_f, e_r, e_h, e_d)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--s01", type=Path)
    parser.add_argument("--s19a", type=Path)
    parser.add_argument("--gate", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if not args.s01:
        return
    digest = hashlib.sha256(args.s01.read_bytes()).hexdigest()
    print("S01", digest, "expected", S01_SHA, "match", digest == S01_SHA)
    if digest != S01_SHA:
        raise SystemExit("S01 checksum mismatch")
    codas = []
    for tag, date in DATES.items():
        codas.extend(parse_csv(args.s01, tag, date))
    exchanges, counts = select_exchanges(codas)
    print("S01 selection counts")
    for key in sorted(counts):
        print(key, counts[key])
    if args.gate:
        return
    s01_rows = report("S01", exchanges, codas)
    transfer = []
    transfer_codas = []
    if args.s19a:
        digest = hashlib.sha256(args.s19a.read_bytes()).hexdigest()
        print("S19A", digest, "expected", S19A_SHA, "match", digest == S19A_SHA)
        if digest != S19A_SHA:
            raise SystemExit("S19A checksum mismatch")
        transfer_codas = parse_csv(args.s19a, "sw103a", "2016-04-12")
        transfer, transfer_counts = select_exchanges(transfer_codas)
        print("S19A selection counts")
        for key in sorted(transfer_counts):
            print(key, transfer_counts[key])
        report("S19A sw103a 2016-04-12 (one exchange is too few to judge)", transfer)
    if args.rows:
        with args.rows.open("w", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["source", "date", "A_row", "B_row", "history_row", "decoy_rows",
                             "A_clicks", "B_clicks", "E_C", "E_F", "E_R", "E_H", "E_D",
                             "role1_during_A"])
            for source, panel, panel_codas in (("S01", exchanges, codas),
                                               ("S19A", transfer, transfer_codas)):
                for exchange in panel:
                    a, b, history, decoys = exchange
                    writer.writerow([source, a.date, a.row, b.row, history.row,
                                     "|".join(str(d.row) for d in decoys), a.clicks, b.clicks,
                                     *(f"{x:.12f}" for x in errors(exchange)),
                                     int(role1_during_a(exchange, panel_codas))])


if __name__ == "__main__":
    main()
