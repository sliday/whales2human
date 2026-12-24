"""T-196 recount from the workbook alone, using exact fractions and a moving calendar."""

import hashlib
import sys
from collections import defaultdict
from fractions import Fraction as F
from itertools import islice
from pathlib import Path
from statistics import mean

from openpyxl import load_workbook


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
        "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"
    ):
        raise ValueError("Expected S82R Results.xlsx")
    book = load_workbook(path, read_only=True, data_only=True)
    records = book["allcodas"].values
    header = next(records)
    calendar = defaultdict(list)
    signatures = defaultdict(list)
    for row in islice(records, 4930):
        r = dict(zip(header, row))
        b, d, n, key = r["IDN"], r["Date"].date(), r["nClicks"], r["codaNUM2018"]
        assert r["TsTo"] is None
        if r["Unit"] not in ("F", "U") or not isinstance(b, int) or b < 1000:
            continue
        if n >= 4:
            gaps = tuple(round(x * 10**6) for x in row[4:3+n])
            signatures[d, gaps].append((key, b))
        calendar[d].append((key, b, r["REC"], n == 5))
    book.close()
    omit = {k for v in signatures.values() if len({b for _, b in v}) > 1 for k, b in v}
    assert omit == {3381, 3386}
    for d in sorted(calendar):
        yield d, [(b, rec, five) for k, b, rec, five in calendar[d] if k not in omit]


def rebuild(path):
    # Unit, sex and broad stage. Each label stays fixed throughout the scan.
    labels = {5130: "FFA", 5560: "FFA", 5561: "FFA", 5563: "FFA", 5722: "FFA",
              5703: "FMY", 5727: "FMY", 5151: "UFA", 5562: "UFA",
              6035: "UMY", 6058: "UFY"}
    past = {i: [] for i in labels}
    pending = {}
    for day, rows in read(path):
        daily = defaultdict(list)
        for b, rec, five in rows:
            daily[b].append(five)
        for b, sample in daily.items():
            if b in pending:
                issue, predictions = pending.pop(b)
                yield b, issue, day, sum(sample), len(sample), predictions
            unit, sex, stage = labels[b]
            files = {rec for i, rec, _ in rows if i == b}
            current = defaultdict(list)
            for a, rec, five in rows:
                if a != b and rec in files and labels[a][0] == unit:
                    current[a].append(five)
            if not current:
                continue
            history = [x for a in past if a != b and labels[a][0] == unit for x in past[a]]
            u = F(1 + sum(history), 2 + len(history))
            p = (4 * F(1 + sum(past[b]), 2 + len(past[b])) + sum(sample)) / (4 + len(sample))
            base = 3 * p / 4
            same = other = age = 0
            for a, new in current.items():
                q = (5 * u + sum(past[a])) / (5 + len(past[a]))
                base += q / (4 * len(current))
                delta = (sum(new) - len(new)*q) / ((len(new)+5) * 4 * len(current))
                if labels[a][1] == sex:
                    same += delta
                else:
                    other += delta
                if labels[a][2] == stage:
                    age += delta
            pending[b] = day, (p, base, base+same+other, base+(same+other)/2,
                               base+other, base+age, base+same)
        for b, sample in daily.items():
            past[b].extend(sample)
    assert len(pending) == 10


if __name__ == "__main__":
    # Match every forecast in --details, including the target keyed by both dates.
    expected = {}
    for line in sys.stdin:
        parts = line.split()
        if parts and parts[0].isdigit():
            key = tuple(parts[:3])
            assert key not in expected
            expected[key] = parts[4:12]
    losses = defaultdict(lambda: defaultdict(list))
    for b, issued, day, hits, n, predictions in rebuild(Path(sys.argv[1]) / "Results.xlsx"):
        actual = F(hits, n)
        detail = expected.pop((str(b), str(issued), str(day)))
        assert detail == [f"{hits}/{n}", *(f"{float(x):.8f}" for x in predictions)]
        losses[day.year >= 2008][day].append([(x - actual)**2 for x in predictions])
    assert not expected and set(losses) == {False, True}
    for late, dates in losses.items():
        daily = [[mean(col) for col in zip(*group)] for group in dates.values()]
        print("late" if late else "early", sum(map(len, dates.values())), len(dates),
              *(f"{float(mean(col)):.8f}" for col in zip(*daily)))
