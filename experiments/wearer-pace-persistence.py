"""Replay the frozen wearer pace-persistence forecast with Python 3.11+."""
import argparse
import csv
import hashlib
import json
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, getcontext
from itertools import combinations, pairwise
from math import log, sqrt
from pathlib import Path
from statistics import mean, median

getcontext().prec = 80
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOYMENTS = Path(__file__).with_name("galapagos-ocean") / "extensions/dominica/deployments.csv"
PRIMARY = frozenset("106a 114b 119b 061b 078a 085a 090b 091b 097a 100b 103a 115b 133a 134a".split())
SWAP = dict(zip("106a 119b 078a 090b 091b 100b".split(), "106b 119a 078c 090a 091a 100a".split()))
RELEASE = dict(zip("061b 078a 085a 090b 106a 106b 114b 119a 119b".split(),
                   (26830, 35600, 34260, 32485, 30655, 32175, 23390, 33470, 31620)))
EPS = Decimal(".002")
PREFIX_LIMIT = Decimal("1.5")
MARGIN = Decimal(".5")


@dataclass(frozen=True)
class Coda:
    line: int
    tag: str
    rec: str
    focal: Decimal | None
    role: Decimal | None
    count: int
    marks: tuple
    gaps: tuple

    @property
    def start(self):
        return self.marks[0]

    @property
    def pace(self):
        if len(self.gaps) >= 3 and self.marks[3] - self.start <= PREFIX_LIMIT:
            return log(float(median(self.gaps[:3])))
        return None


@dataclass(frozen=True)
class Case:
    date: str
    tag: str
    lines: tuple
    base: tuple
    ordered: float
    crossed: float
    second_crossed: float
    target: float


def decimal(raw):
    try:
        value = Decimal(raw.strip())
        return value if value.is_finite() else None
    except InvalidOperation:
        return None


def integral(value):
    return value is not None and value == value.to_integral_value()


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S19A SHA-256 mismatch")
    with DEPLOYMENTS.open(newline="", encoding="utf-8") as stream:
        dates = {r["tag"]: r["date"] for r in csv.DictReader(stream)}
    codas = []
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"].strip()
            if tag not in dates:
                continue
            start = decimal(r["TsTo"])
            if start is None:
                raise ValueError(f"Invalid start at CSV line {line}")
            count = decimal(r["nClicks"])
            count = int(count) if integral(count) else 0
            marks, gaps = [start], []
            for index in range(1, min(41, count)):
                gap = decimal(r[f"ICI{index}"])
                if gap is None or gap <= 0:
                    break
                marks.append(marks[-1] + gap)
                gaps.append(gap)
            codas.append(Coda(line, tag, r["REC"].strip(), decimal(r["Focal"]),
                              decimal(r["Whale"]), count, tuple(marks), tuple(gaps)))
    return dates, codas


def near(a, b):
    return all(abs(x - y) <= EPS for x, y in zip(a, b))


def tag_duplicates(codas, dates):
    groups = defaultdict(list)
    for coda in codas:
        if 4 <= coda.count <= 41 and len(coda.marks) == coda.count:
            groups[dates[coda.tag], coda.count].append(coda)
    blocked = set()
    for group in groups.values():
        for x, y in combinations(group, 2):
            if x.tag != y.tag and 1 in (x.focal, y.focal) and near(x.gaps, y.gaps):
                blocked.update((x.line, y.line))
    return blocked


class Recorder:
    def __init__(self, rows):
        self.rows = sorted(rows, key=lambda c: (c.start, c.line))
        owners = sorted((mark, c.line) for c in rows for mark in c.marks)
        self.times, self.owners = zip(*owners)
        self.starts = tuple(c.start for c in self.rows)

    def conflict(self, coda, mark, cutoff, restrict=None):
        i = bisect_left(self.times, mark - EPS)
        end = min(cutoff, mark + EPS)
        while i < len(self.times) and self.times[i] <= end:
            owner = self.owners[i]
            if owner != coda.line and (restrict is None or owner in restrict):
                return True
            i += 1
        return False

    def features(self, k, bout_start, issue_only=None):
        rows = self.rows
        b2 = rows[k]
        t = b2.start
        if t >= RELEASE.get(b2.tag[2:], float("inf")) - 30:
            return "release", None
        if k < 4:
            return "short history", None
        b0, a0, b1, a1 = previous = rows[k - 4:k]
        if [c.focal for c in previous] != [1, 0, 1, 0]:
            return "role order", None
        if not integral(a0.role) or a0.role <= 0 or a0.role != a1.role:
            return "nonfocal labels", None
        if (k >= 5 and rows[k - 5].start == b0.start) or (
                k + 1 < len(rows) and rows[k + 1].start == t):
            return "tied start", None
        window = (*previous, b2)
        onset_gaps = tuple(y.start - x.start for x, y in pairwise(window))
        if any(not 0 < gap <= 8 for gap in onset_gaps) or t - b0.start > 24:
            return "start spacing", None
        marks = {c.line: c.marks for c in rows} if issue_only is None else issue_only
        for c, next_c in pairwise(window):
            track = marks[c.line]
            if (len(track) < 4 or track[3] - c.start > PREFIX_LIMIT or
                    track[3] >= next_c.start):
                return "historical fourth mark", None
        if marks[a1.line][3] > t - MARGIN:
            return "last cue margin", None
        lines = tuple(c.line for c in window)
        line_set = set(lines)
        for c in window:
            for mark in marks[c.line]:
                if mark > t:
                    break
                if self.conflict(c, mark, t, line_set):
                    return "shared window mark", None
            mark = c.start if c is b2 else marks[c.line][3]
            if self.conflict(c, mark, t):
                return "conflicting boundary mark", None
        if any(near(a.gaps[:3], b.gaps[:3]) for a in (a0, a1) for b in (b0, b1)):
            return "possible prefix copy", None
        bout = rows[bout_start:k]
        local = [[], []]
        for c in bout:
            observed = marks[c.line]
            if len(observed) < 4 or observed[3] >= t or c.pace is None:
                continue
            if c.focal == 1:
                local[0].append(c.pace)
            elif c.focal == 0 and c.role == a1.role:
                local[1].append(c.pace)
        activity = Counter(c.focal for c in rows[bisect_left(self.starts, t - 10):k])
        other = sum(activity.values()) - activity[1] - activity[0]
        b0p, a0p, b1p, a1p = (c.pace for c in previous)
        base = (b0p, a0p, b1p, a1p, abs(b1p - b0p), abs(a1p - a0p), abs(a1p - b1p),
                median(local[0]), median(local[1]), *map(float, onset_gaps),
                activity[1], activity[0], other)
        return "issued", (lines, base, abs(a0p - b0p), abs(a0p - b1p), abs(a1p - b0p))


def collect(codas, dates, tags, blocked=None, omit_collapsed=False, audit=False):
    groups = defaultdict(list)
    attrition = defaultdict(Counter)
    cases = []
    for c in codas:
        if c.tag[2:] not in tags:
            continue
        if not c.rec or omit_collapsed and c.rec == "sw061b00":
            if c.focal == 1:
                attrition[dates[c.tag]]["excluded REC"] += 1
            continue
        groups[c.tag, c.rec].append(c)
    for (tag, _), group in sorted(groups.items()):
        recorder = Recorder(group)
        date = dates[tag]
        count = attrition[date]
        bout_start = 0
        for k, coda in enumerate(recorder.rows):
            if k and coda.start - recorder.starts[k - 1] > 8:
                bout_start = k
            if coda.focal != 1:
                continue
            count["wearer starts"] += 1
            reason, fields = recorder.features(k, bout_start)
            if audit:
                clipped = {c.line: tuple(m for m in c.marks if m <= coda.start)
                           for c in group}
                assert (reason, fields) == recorder.features(k, bout_start, clipped)
            count[reason] += 1
            if fields is None:
                continue
            lines, base, ordered, crossed, second = fields
            band = "low discrepancy" if ordered <= log(1.25) else "high discrepancy"
            count[f"issued {band}"] += 1
            if coda.pace is None:
                count[f"unscored {band}"] += 1
                continue
            if blocked is not None and blocked.intersection(lines):
                count["cross-tag duplicate excluded"] += 1
                continue
            if blocked is not None and any(
                    recorder.conflict(coda, m, m + EPS) for m in coda.marks[:4]):
                count["target prefix conflict excluded"] += 1
                continue
            target = abs(coda.pace - base[2])
            cases.append(Case(date, tag, lines, base, ordered, crossed, second, target))
            count["scored"] += 1
    return cases, attrition


def solve(matrix, rhs):
    """Solve the positive-definite ridge system by Cholesky factorization."""
    n = len(rhs)
    lower = [[0.0] * n for _ in rhs]
    for i in range(n):
        for j in range(i + 1):
            x = matrix[i][j] - sum(lower[i][k] * lower[j][k] for k in range(j))
            lower[i][j] = sqrt(x) if i == j else x / lower[j][j]
    forward = []
    for i, value in enumerate(rhs):
        forward.append((value - sum(lower[i][j] * forward[j] for j in range(i))) / lower[i][i])
    answer = [0.0] * n
    for i in reversed(range(n)):
        answer[i] = (forward[i] - sum(lower[j][i] * answer[j]
                                     for j in range(i + 1, n))) / lower[i][i]
    return answer


def models(case):
    return (case.base, (*case.base, case.ordered), (*case.base, case.crossed),
            (*case.base, case.second_crossed))


def predict(train, test, index):
    columns = list(zip(*(models(row)[index] for row in train)))
    center = tuple(map(mean, columns))
    scale = tuple(sqrt(mean((x - m) ** 2 for x in column)) or 1.0
                  for column, m in zip(columns, center))
    z = tuple(tuple((x - m) / s for x in col)
              for col, m, s in zip(columns, center, scale))
    center_y = mean(r.target for r in train)
    y = [r.target - center_y for r in train]
    gram = [[sum(a * b for a, b in zip(ci, cj)) + (10 if i == j else 0)
             for j, cj in enumerate(z)] for i, ci in enumerate(z)]
    slope = solve(gram, [sum(a * b for a, b in zip(c, y)) for c in z])
    forecast = [center_y + sum(b * (x - m) / s for b, x, m, s in
                               zip(slope, models(row)[index], center, scale)) for row in test]
    return forecast, slope[-1]


def evaluate(cases):
    dates = sorted({c.date for c in cases})
    errors, slopes, details = {}, {}, []
    if len(dates) < 2:
        return errors, slopes, details
    for date in dates:
        train = [c for c in cases if c.date != date]
        test = [c for c in cases if c.date == date]
        expected = [predict(train, test, i) for i in range(4)]
        slopes[date] = expected[1][1]
        predictions = zip(*(e[0] for e in expected))
        for case, predicted in zip(test, predictions):
            loss = tuple((p - case.target) ** 2 for p in predicted)
            details.append(dict(date=date, tag=case.tag, lines=case.lines, target=case.target,
                                forecast=predicted, loss=loss))
        errors[date] = tuple(mean(row["loss"][i] for row in details if row["date"] == date)
                             for i in range(4))
    return errors, slopes, details


def averages(errors):
    return tuple(map(mean, zip(*errors.values()))) if errors else ()


def gains(scores):
    return tuple(scores[i] - scores[1] for i in (0, 2)) if scores else ()


def support(cases):
    counts = Counter(row.date for row in cases)
    contrasts = [r for r in cases if abs(r.ordered - r.crossed) >= log(1.1)]
    enough = (len(cases) >= 30 and sum(n >= 3 for n in counts.values()) >= 4 and
              len(contrasts) >= 15 and len({r.date for r in contrasts}) >= 3)
    return counts, len(contrasts), len({r.date for r in contrasts}), enough


def panel(cases, attrition):
    errors, slopes, details = evaluate(cases)
    counts, contrasts, contrast_dates, enough = support(cases)
    scores = averages(errors)
    largest = min(counts, key=lambda d: (-counts[d], d)) if counts else None
    refit = averages(evaluate([c for c in cases if c.date != largest])[0])
    omissions = {d: gains(averages({k: v for k, v in errors.items() if k != d}))
                 for d in errors}
    wins = Counter(("win" if r["loss"][1] < r["loss"][0] else
                    "loss" if r["loss"][1] > r["loss"][0] else "tie") for r in details)
    passes = (enough and all(scores[1] <= .99 * scores[i] for i in (0, 2)) and
              all(delta > 0 for values in omissions.values() for delta in values) and
              bool(refit) and all(x > 0 for x in gains(refit)) and
              2 * sum(s > 0 for s in slopes.values()) > len(slopes))
    summary = dict(cases=dict(sorted(counts.items())), contrasts=contrasts,
                   contrast_dates=contrast_dates, enough=enough, passes=passes,
                   attrition=attrition, score_order=["base", "ordered", "crossed", "second crossed"],
                   mse=scores, date_mse=errors, ordered_slopes=slopes, gains=gains(scores),
                   gains_date_omissions=omissions, refit_omit=largest, refit_mse=refit, wins=wins)
    return summary, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    dates, codas = read(args.data)
    alternate = {SWAP.get(tag, tag) for tag in PRIMARY}
    blocked = tag_duplicates(codas, dates)
    panels = {}
    for name, tags, flags, omit in (("primary", PRIMARY, None, False),
                                   ("alternate", alternate, None, False),
                                   ("conservative", PRIMARY, blocked, False),
                                   ("omit_collapsed", PRIMARY, None, True)):
        cases, attrition = collect(codas, dates, tags, flags, omit, audit=name == "primary")
        summary, details = panel(cases, attrition)
        if args.details:
            summary["details"] = details
        panels[name] = summary
    primary = panels["primary"]
    reversal = any(panels[name]["enough"] and any(g < 0 for g in panels[name]["gains"])
                   for name in ("alternate", "conservative"))
    verdict = "insufficient support"
    if primary["enough"]:
        verdict = ("retire forecast" if not primary["passes"] else
                   "inconclusive source sensitivity" if reversal else "exploratory gain")
    print(json.dumps(dict(verdict=verdict, cross_tag_flagged=len(blocked), panels=panels), indent=2))


if __name__ == "__main__":
    main()
