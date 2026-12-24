"""Reconstruct the zero-phase decisions from verified files and enumerate pairs."""

import csv
import sys
from collections import defaultdict
from itertools import accumulate, product
from pathlib import Path
from statistics import mean, quantiles

import soundfile
import xlrd

U = 1_000_000


def read(old, may):
    data = defaultdict(list)
    with (old / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        for r in csv.DictReader(f):
            tag = r["Tag"][2:]
            if tag not in {"091a", "097a", "100a", "103a", "115b", "133a", "134a"}:
                continue
            values = [round(U * float(r["TsTo"]))]
            for i in range(1, min(40, int(r["nClicks"]))):
                gap = float(r[f"ICI{i}"] or 0)
                if gap <= 0:
                    break
                values.append(round(U * gap))
            data[tag].append((int(float(r["Focal"])), list(accumulate(values))))
    for tag, calls in data.items():
        yield "old", tag, calls, max(v[0] for b, v in calls if b) + 9 * U
    for tag, clips in (
        ("140a", (2, 3, 15, 16)),
        ("140b", (11, 12, 13, 14, 25)),
        ("143a", (*range(1, 8), 9)),
    ):
        for number in clips:
            stem = may / "S04" / f"sw{tag}_Coda_{number}"
            book = xlrd.open_workbook(str(stem.with_suffix(".xls")))
            calls = []
            for row in list(book.sheet_by_index(0).get_rows())[1:]:
                calls.append(
                    (
                        int(row[1].value),
                        [round(U * x.value) for x in row[4:] if x.value != ""],
                    )
                )
            with soundfile.SoundFile(str(stem.with_suffix(".flac"))) as f:
                yield tag[:3], stem.name, calls, len(f) * U // f.samplerate


def recount(old, may):
    for panel, name, calls, limit in read(old, may):
        b = {v[0] for own, v in calls if own}
        a = {v[0] for own, v in calls if not own}
        all_clicks = {u for _, v in calls for u in v}
        schedule = set()
        for start in b:
            schedule.update(
                range((start // 200000 + 5) * 200000, start + 8 * U + 1, 200000)
            )
        for t in sorted(schedule):
            if t + 200000 > limit or not U <= t - max(u for u in b if u <= t) <= 8 * U:
                continue
            y = int(any(t < u <= t + 200000 for u in b))
            band = {u for u in all_clicks if 200000 <= t - u < 800000}
            if not band or min(band) < U:
                yield panel, None, y
                continue
            u = min(band)
            ages = {u - v for v in all_clicks if 0 < u - v <= U}
            recent = int(not any(v <= 500000 for v in ages))
            old_gap = int(not any(v > 500000 for v in ages))
            yield (
                panel,
                (name, t, y, len(band), u, int(bool(a & band)), recent, old_gap),
                y,
            )


def date_weights(pairs):
    """Post hoc sensitivity for the seven older dates, one tag each."""
    by_tag = defaultdict(list)
    for p, n in pairs:
        # For a binary flag, credit is (1 + positive - negative) / 2.
        by_tag[p[0]].append(((p[6] - n[6]) - (p[7] - n[7])) / 2)
    totals = [(sum(row), len(row)) for row in by_tag.values()]
    assert len(totals) == 7

    def pooled(sample):
        return sum(d for d, n in sample) / sum(n for d, n in sample)

    for label, sample in [
        ("pairs", totals),
        ("dates", [(d / n, 1) for d, n in totals]),
        ("dates >=100 pairs", [(d / n, 1) for d, n in totals if n >= 100]),
    ]:
        draws = (pooled(s) for s in product(sample, repeat=len(sample)))
        bounds = quantiles(draws, n=40, method="inclusive")
        print(label, pooled(sample), bounds[0], bounds[-1])


def check(old, may, path):
    expected = set()
    scores = {}
    for line in path.read_text().splitlines():
        p = line.split()
        if p[0] == "case":
            expected.add((p[1], *map(int, p[2:])))
        if p[0] == "panel" and "matched" in p:
            scores[p[1], int(p[2])] = p[3:]
    panels = defaultdict(list)
    totals = defaultdict(list)
    for panel, row, y in recount(old, may):
        totals[panel].append(y)
        if row:
            expected.remove(row)
            panels[panel].append(row)
    assert not expected
    for panel, rows in panels.items():
        print(panel, len(totals[panel]), sum(totals[panel]), len(rows))
        for target in [5, 2]:
            ref = scores.pop((panel, target))
            pos = [x for x in rows if x[target]]
            neg = [x for x in rows if not x[target]]
            pairs = [
                (p, n) for p, n in product(pos, neg) if p[0] == n[0] and p[3] == n[3]
            ]
            assert [
                len({p for p, n in pairs}),
                len({n for p, n in pairs}),
                len({p[0] for p, n in pairs}),
                len(pairs),
            ] == list(map(int, ref[11:15]))
            for k, j in enumerate([6, 7] if target == 5 else [6, 7, 5]):
                val = mean(
                    1 if p[j] > n[j] else 0 if p[j] < n[j] else 0.5 for p, n in pairs
                )
                assert abs(val - float(ref[15 + k])) < 1e-10
                if k < 2:
                    tp = sum(x[j] for x in pos)
                    fp = sum(x[j] for x in neg)
                    assert [tp, fp, len(pos) - tp, len(neg) - fp] == list(
                        map(int, ref[k * 5 : k * 5 + 4])
                    )
                    assert (
                        abs(
                            (tp / len(pos) + 1 - fp / len(neg)) / 2
                            - float(ref[k * 5 + 4])
                        )
                        < 1e-10
                    )
            print("verified", target, len(pairs))
            if panel == "old" and target == 5:
                date_weights(pairs)


if __name__ == "__main__":
    check(*map(Path, sys.argv[1:]))
