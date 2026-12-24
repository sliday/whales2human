"""T-1704. Predict the share up to the third mark at the first mark of X."""

import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, combinations, pairwise
from math import fsum
from pathlib import Path
from statistics import fmean

import xlrd

DEV = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]
LATER = ["097a", "100a", "103a", "115b", "133a", "134a"]
MAY = {"sw140b": {11, 12, 13, 14, 25}, "sw143a": {1, 2, 3, 4, 5, 6, 7, 9}}
GROUP = {"2015-04-10": "2015-04-07", "2016-05-13": "2016-05-12", "2018-05-23": "2018-05-20"}
# Missing at source, then additional losses at microsecond precision.
INCOMPLETE = {110, 156, 182, 396, 465, 555, 1637, 1644, 1645, 1802, 2860, 3313, 3368, 3641}
INCOMPLETE |= {106, 1843, 3137, 3165, 3462}
S = 1_000_000


@dataclass(frozen=True)
class Row:
    line: int
    b: bool | None
    n: int
    marks: tuple

    @property
    def t(self):
        return self.marks[0]

    @property
    def gaps(self):
        return tuple(v - u for u, v in pairwise(self.marks))


def micros(v):
    return round(Decimal(str(v)) * S)


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"wrong input: {path.name}")
    return data


def retagged(path):
    records = defaultdict(list)
    raw = checked(path, "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    incomplete = set()
    for i, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), 2):
        date = r["Date"].replace("מרץ", "03").replace("מאי", "05")
        day = datetime.strptime(date, "%d-%m-%Y").date().isoformat()
        n = int(Decimal(r["nClicks"]))
        gaps = []
        for j in range(1, n):
            gap = micros(r.get(f"ICI{j}") or 0)
            if gap <= 0:
                incomplete.add(i)
                break
            gaps.append(gap)
        marks = tuple(accumulate(gaps, initial=micros(r["TsTo"])))
        b = {"1.0": True, "0.0": False, "": None}[r["Focal"]]
        records[day, r["Tag"], r["REC"]].append(Row(i, b, n, marks))
    if incomplete != INCOMPLETE:
        raise ValueError("unexpected incomplete rows")
    return records


def inputs(path, may):
    manifest = Path(__file__).resolve().parents[1] / "inputs.sha256"
    hashes = {
        name: h
        for h, name in (
            s.split() for s in manifest.read_text().splitlines() if s.strip() and " S04/" in s
        )
    }
    if len(hashes) != 27:
        raise ValueError("expected 27 S04 hashes")
    books = {Path(k).stem: checked(may / Path(k).name, h) for k, h in hashes.items()}
    records = retagged(path)
    for rec, data in books.items():
        tag = rec.split("_")[0]
        day = "2018-05-23" if tag == "sw143a" else "2018-05-20"
        sheet = xlrd.open_workbook(file_contents=data).sheet_by_name("Sheet1")
        if [v.strip() for v in sheet.row_values(0)[:5]] != [
            "Coda size",
            "Focal",
            "Intensity [V]",
            "IPI [ms]",
            "ToA [sec]",
        ]:
            raise ValueError(rec)
        for i in range(1, sheet.nrows):
            v = sheet.row_values(i)
            if all(x == "" for x in v):
                continue
            n = int(v[0])
            b = {1: True, 0: False, "": None}[v[1]]
            marks = tuple(map(micros, v[4 : 4 + n]))
            if len(marks) != n or any(v <= u for u, v in pairwise(marks)):
                raise ValueError((rec, i + 1))
            records[day, tag, rec].append(Row(i + 1, b, n, marks))
    return records


def panel(key):
    _, tag, rec = key
    if tag[2:] in DEV:
        return "primary"
    if tag[2:] in LATER:
        return "later"
    if tag in MAY and int(rec.split("_")[-1]) in MAY[tag]:
        return "May"
    return "omit"


def disputed(records):
    candidates = defaultdict(list)
    for key, rows in records.items():
        for row in rows:
            if row.b and row.n == len(row.marks) and row.n >= 5:
                candidates[key[0], row.n].append((key, row))
    flagged = set()
    for rows in candidates.values():
        for (k, r), (j, s) in combinations(rows, 2):
            if k[1] != j[1] and all(abs(x - y) < 2000 for x, y in zip(r.gaps, s.gaps)):
                flagged.update([(k, r.line), (j, s.line)])
    return flagged


def share(marks):
    return Fraction(100 * (marks[2] - marks[0]), marks[4] - marks[0])


def forecast(rows, t):
    """Only starts, their provisional roles and marks through t are accessible."""
    earlier = [r for r in rows if t - 30 * S <= r.t < t and r.b]
    if len(earlier) < 2:
        return "history"
    q, p = earlier[-2:]
    if any(len(r.marks) < 5 or r.marks[4] >= t for r in (q, p)):
        return "short_B"
    other = [r for r in rows if p.t < r.t < t and r.b is False]
    if not other:
        return "no_A"
    a = other[-1]
    if len(a.marks) < 5 or a.marks[4] > t - S // 10:
        return "short_late_A"
    if any(sum(r.t == u for r in rows) > 1 for u in (q.t, p.t, a.t, t)):
        return "tied"
    return (q.line, p.line, a.line), tuple(share(r.marks) for r in (q, p, a))


def prefix(rows, t):
    return [
        Row(r.line, r.b, 0, tuple(v for v in r.marks if v <= t))
        for r in rows
        if t - 30 * S <= r.t <= t
    ]


def collision(rows, quartet):
    return any(
        abs(u - v) <= 2000
        for r in quartet
        for s in rows
        if s.line != r.line
        for u in r.marks[:5]
        for v in s.marks
    )


@dataclass(frozen=True)
class Case:
    block: tuple
    lines: tuple
    q: Fraction
    p: Fraction
    a: Fraction
    x: Fraction
    before: bool
    complete_run: bool
    gap_floor: bool
    both_before: bool

    def losses(self):
        return (
            abs(self.p - self.x),
            abs((3 * self.p + self.q) / 4 - self.x),
            abs((3 * self.p + self.a) / 4 - self.x),
        )


def issue(key, rows, flags, counts, detail):
    rows = sorted(rows, key=lambda r: (r.t, r.line))
    lookup = {r.line: r for r in rows}
    runs, run, prev = {}, 0, None
    for r in rows:
        run += prev is None or r.t - prev > 30 * S
        runs[r.line], prev = run, r.t
    bad = {runs[r.line] for r in rows if len(r.marks) < r.n}
    for x in rows:
        if not x.b:
            continue
        ans = forecast(prefix(rows, x.t), x.t)
        # Replacing every later mark and start by nothing must be immaterial.
        if ans != forecast(rows, x.t):
            raise AssertionError((key, x.line, "forecast used future information"))
        if isinstance(ans, str):
            counts[ans] += 1
            continue
        ids, (q, p, a) = ans
        side = "+" if a > p else "-" if a < p else "="
        counts["issued" + side] += 1
        series = [lookup[i] for i in ids] + [x]
        reason, c = "kept", None
        if len(x.marks) < 5 or x.marks[4] > x.t + 2 * S:
            reason = "no_fifth"
        else:
            c = Case(
                (*key, runs[x.line]),
                (*ids, x.line),
                q,
                p,
                a,
                share(x.marks),
                series[1].marks[4] < series[2].t,
                runs[x.line] not in bad,
                all(min(r.gaps[:4]) >= 15000 for r in series),
                max(r.marks[4] for r in series[:2]) < series[2].t,
            )
            if any(len(r.marks) != r.n for r in series):
                reason = "incomplete"
            elif any(r.b and (key, r.line) in flags for r in series):
                reason = "dual"
            elif collision(rows, series):
                reason = "near"
        counts[reason + side] += 1
        if detail:
            print(
                "case",
                *key,
                runs[x.line],
                *ids,
                x.line,
                reason,
                side,
                *(f"{float(v):.9f}" for v in (q, p, a)),
                *(f"{float(v):.9f}" for v in (c.x, *c.losses())) if c else ("-",),
            )
        if c:
            yield c, reason == "kept"


def weights(cases):
    """Each group gets equal weight and splits it equally among its dates."""
    dates = Counter(c.block[0] for c in cases)
    groups = Counter(GROUP.get(d, d) for d in dates)
    return [
        1 / (dates[c.block[0]] * groups[GROUP.get(c.block[0], c.block[0])] * len(groups))
        for c in cases
    ]


def score(label, cases):
    if not cases:
        print(label, 0)
        return ()
    w = weights(cases)
    values = tuple(
        fsum(float(v) * k for v, k in zip(col, w)) for col in zip(*(c.losses() for c in cases))
    )
    print(
        label,
        len(cases),
        *(f"{x:.8f}" for x in values),
        "savings",
        *(f"{x - values[2]:+.8f}" for x in values[:2]),
    )
    return values


def challenge(cases, observed):
    # Precompute weighted errors by each possible offset within each run.
    by_run = defaultdict(list)
    for c, k in zip(cases, weights(cases)):
        by_run[c.block].append((float(c.p), float(c.a), float(c.x), k))
    blocks = []
    for _, rows in sorted(by_run.items()):
        n = len(rows)
        blocks.append(
            [
                fsum(
                    k * abs((3 * p + rows[(i + j) % n][1]) / 4 - x)
                    for i, (p, a, x, k) in enumerate(rows)
                )
                for j in range(n)
            ]
        )
    rng = random.Random(817)
    null = [fsum(b[rng.randrange(len(b))] for b in blocks) for _ in range(1999)]
    count = sum(z <= observed + 1e-12 for z in null)
    print(
        "runs",
        len(blocks),
        "movable",
        sum(len(b) for b in blocks if len(b) > 1),
        "shift mean",
        round(fmean(null), 8),
        "as good",
        count,
        "tail",
        (1 + count) / 2000,
    )

    # Convex piecewise-linear error. Only the kinks and endpoints are needed.
    opts = {Fraction(0), Fraction(1)}
    opts.update((c.x - c.p) / (c.a - c.p) for c in cases if c.a != c.p)
    w = weights(cases)

    def loss(alpha):
        return fsum(k * float(abs(c.p + alpha * (c.a - c.p) - c.x)) for c, k in zip(cases, w))

    best = min((loss(a), a) for a in opts if 0 <= a <= 1)
    print(
        "hindsight weight, loss, saving over P",
        *(round(float(x), 9) for x in (best[1], best[0], loss(0) - best[0])),
    )


def report(name, records, flags, detail):
    counts, raw, cases = Counter(), [], []
    dates = sorted({key[0] for key in records if panel(key) == name})
    for key, rows in sorted(records.items()):
        if panel(key) == name:
            for c, keep in issue(key, rows, flags, counts, detail):
                raw.append(c)
                if keep:
                    cases.append(c)
    print(name, "exclusions and follow-up", dict(sorted(counts.items())))
    print("subset n repeat smooth cue")
    for day in dates:
        score(day, [c for c in cases if c.block[0] == day])
    score("unscreened", raw)
    values = score("screened", cases)
    if not cases:
        return
    print("already nearer", sum(abs(c.p - c.a) < abs(c.q - c.a) for c in cases))
    print(
        "scored records",
        len({c.block[:3] for c in cases}),
        "distinct series",
        len({(c.block[:3], n) for c in cases for n in c.lines}),
    )
    for j in range(2):
        pairs = [(r[2], r[j]) for r in map(Case.losses, cases)]
        print(
            "vs",
            ("repeat", "smooth")[j],
            "win tie miss",
            sum(a < b for a, b in pairs),
            sum(a == b for a, b in pairs),
            sum(a > b for a, b in pairs),
        )
    score("prior fifth before A", [c for c in cases if c.before])
    score("complete runs", [c for c in cases if c.complete_run])
    score("15 ms floor", [c for c in cases if c.gap_floor])
    for g in sorted({GROUP.get(c.block[0], c.block[0]) for c in cases}):
        score("omit " + g, [c for c in cases if GROUP.get(c.block[0], c.block[0]) != g])
    challenge(cases, values[2])
    if name == "primary":
        early = [c for c in cases if c.both_before]
        shift_audit("all", cases)
        shift_audit("early", early)
        shift_audit("backward", early, backward=True)


def shift_audit(label, cases, backward=False):
    """Post hoc, primary panel only. Each run shift puts each A at each slot once."""
    donors = defaultdict(list)
    for c in cases:
        donors[c.block].append(c.a)
    by_day = defaultdict(list)
    for c in cases:
        start, end = (c.q, c.p) if backward else (c.p, c.x)
        real = abs((3 * start + c.a) / 4 - end)
        shifted = fmean(abs((3 * start + a) / 4 - end) for a in donors[c.block])
        by_day[c.block[0]].append((float(real), shifted))
    gains = []
    for day, rows in sorted(by_day.items()):
        real, shifted = map(fmean, zip(*rows))
        print(
            "audit",
            label,
            day,
            len(rows),
            f"{real:.8f}",
            f"{shifted:.8f}",
            f"{shifted - real:+.8f}",
        )
        gains.append(shifted - real)
    if len(gains) > 1:
        drops = [fmean(gains[:i] + gains[i + 1 :]) for i in range(len(gains))]
        print(
            "audit",
            label,
            "mean, deletion range",
            len(cases),
            *(f"{x:+.8f}" for x in (fmean(gains), min(drops), max(drops))),
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("may", type=Path)
    parser.add_argument(
        "--cases", action="store_true", help="print every issued forecast and exclusion"
    )
    args = parser.parse_args()
    records = inputs(args.csv, args.may)
    flagged = disputed(records)
    for key, rows in sorted(records.items()):
        print(
            "view",
            panel(key),
            *key,
            "rows/marks/B/dual",
            len(rows),
            sum(len(r.marks) for r in rows),
            sum(bool(r.b) for r in rows),
            sum((key, r.line) in flagged for r in rows),
            "first/last known us",
            min(r.t for r in rows),
            max(r.marks[-1] for r in rows),
        )
    for name in ("primary", "later", "May", "omit"):
        rows = [r for key, rs in records.items() if panel(key) == name for r in rs]
        print(
            name,
            "rows marks focal",
            len(rows),
            sum(len(r.marks) for r in rows),
            sum(bool(r.b) for r in rows),
        )
    for name in ("primary", "later", "May"):
        report(name, records, flagged, args.cases)


if __name__ == "__main__":
    main()
