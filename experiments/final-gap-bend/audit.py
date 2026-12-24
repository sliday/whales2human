"""Frozen S19A timing audit, without a fitted or live prediction."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from itertools import accumulate
from pathlib import Path
from statistics import median


D = Decimal
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = "sw106a sw114b sw119b sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw115b sw133a sw134a".split()
MARGINS = tuple(map(D, (".005", ".010", ".025")))


def number(value):
    try:
        n = D(value)
    except InvalidOperation:
        return None
    return n if n.is_finite() else None


def integer(value):
    n = number(value)
    return int(n) if n is not None and n == n.to_integral_value() else None


@dataclass
class Mark:
    line: int
    tag: str
    rec: str
    start: Decimal | None
    duration: Decimal | None
    gaps: tuple
    clicks: tuple
    focal: bool

    @property
    def extent(self):
        if self.clicks:
            return self.clicks[-1]
        if self.duration is not None and self.duration >= 0:
            return self.start + self.duration
        return D("Infinity")


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("S19A checksum mismatch")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag, rec = row["Tag"].strip(), row["REC"].strip()
            start, duration = number(row["TsTo"]), number(row["Duration"])
            count = integer(row["nClicks"])
            role, focal = integer(row["Whale"]), integer(row["Focal"])
            gaps = tuple(number(row[f"ICI{i}"]) for i in range(1, count)) if count and 2 <= count <= 41 else ()
            clicks = ()
            if (start is not None and start >= 0 and role and role > 0
                    and focal == int(role == 1) and gaps
                    and all(gap is not None and gap > 0 for gap in gaps)
                    and duration is not None and abs(sum(gaps) - duration) <= D(".0005")):
                clicks = tuple(accumulate(gaps, initial=start))
            yield Mark(line, tag, rec, start, duration, gaps, clicks, focal == 1)


def disputes(marks):
    by_view = defaultdict(list)
    for mark in marks:
        if mark.focal and len(mark.clicks) >= 3:
            by_view[mark.tag[:-1], len(mark.clicks)].append(mark)
    blocked = set()
    for group in by_view.values():
        for i, a in enumerate(group):
            for b in group[:i]:
                if a.tag != b.tag and all(abs(x - y) <= D(".002") for x, y in zip(a.gaps, b.gaps)):
                    blocked.update((a.line, b.line))
    return blocked


def bent(mark):
    first, second = mark.gaps[:2]
    return second <= D(".80") * first and first - second >= D(".010")


def prior(rows, a, blocked):
    matches = [b for b in rows if b.focal and len(b.clicks) >= 3 and b.extent < a.start
               and b.start >= a.start - 60 and b.line not in blocked]
    if not matches:
        return "missing"
    latest = max(b.start for b in matches)
    last = [b for b in matches if b.start == latest]
    if len(last) > 1:
        return "tied"
    b, = last
    if b.clicks[2] - b.start > 1:
        return "long"
    return "shortened" if bent(b) else "did not shorten"


def pairs(marks):
    blocked = disputes(marks)
    records = defaultdict(list)
    funnel = Counter()
    for mark in marks:
        if mark.tag in TAGS and mark.rec and mark.rec.startswith(mark.tag):
            records[mark.tag, mark.rec].append(mark)
        elif mark.tag in TAGS:
            funnel["invalid REC"] += 1
    kept = []
    for rows in records.values():
        callers = [a for a in rows if not a.focal and len(a.clicks) >= 4 and a.extent - a.start <= D("1.500")]
        bad_clock = any(row.start is None for row in rows)
        for b in rows:
            if bad_clock or not b.clicks:
                funnel["blocked REC or invalid mark"] += 1
            elif not b.focal:
                funnel["nonfocal inventory"] += 1
            elif len(b.clicks) < 3 or b.clicks[2] - b.start > 1:
                funnel["short or long B prefix"] += 1
            elif any(b.start in (a.start, a.extent) for a in callers):
                funnel["tied endpoints"] += 1
            else:
                candidates = [a for a in callers if a.start < b.start < a.extent]
                if not candidates:
                    funnel["no qualifying A"] += 1
                    continue
                if len(candidates) > 1:
                    funnel["multiple A"] += 1
                    continue
                a, = candidates
                if b.line in blocked:
                    funnel["disputed B"] += 1
                elif any(row.line not in (a.line, b.line) and row.extent >= a.start
                         and row.start <= max(a.extent, b.clicks[2]) for row in rows):
                    funnel["other overlapping mark"] += 1
                elif any(abs(x - y) <= D(".002") for x in a.clicks for y in b.clicks[:3]):
                    funnel["shared click"] += 1
                else:
                    kept.append((a, b, prior(rows, a, blocked)))
                    funnel["retained"] += 1
    return kept, funnel


def phase(point, first_three, margin):
    if any(abs(point - click) <= margin for click in first_three):
        return "near"
    return str(sum(click < point for click in first_three))


def report(kept, funnel):
    for reason, count in funnel.items():
        print("funnel", reason, count)
    print("distinct retained A", len({a.line for a, _, _ in kept}))
    print("stretch short, penult and final phases (0 before B1; 1 through 3 count earlier B clicks)")
    dates = Counter()
    history = Counter()
    support = Counter()
    for margin in MARGINS:
        cells, leads = Counter(), Counter()
        for a, b, old in kept:
            stretch = a.gaps[-1] >= D("1.5") * median(a.gaps[:-1])
            short = bent(b)
            penult, final = a.clicks[-2:]
            b_prefix = b.clicks[:3]
            cells[stretch, short, phase(penult, b_prefix, margin), phase(final, b_prefix, margin)] += 1
            penult_lead, final_lead = penult - b_prefix[-1], final - b_prefix[-1]
            if margin == D(".010"):
                support[b.tag, stretch, short] += 1
                if stretch or short:
                    print("case", b.tag, a.line, b.line, stretch, short,
                          penult_lead, final_lead, old)
            if not short:
                continue
            before_gap, before_final = penult_lead > margin, final_lead > margin
            for label, passed in (("all", True), ("before-gap", before_gap),
                                  ("before-final", before_final)):
                if passed:
                    leads[stretch, label] += 1
                    if margin == D(".010"):
                        dates[b.tag, stretch, label] += 1
            if margin == D(".010") and stretch and before_gap:
                history[old] += 1
        for cell, n in sorted(cells.items()):
            print("phase", margin, *cell, n)
        for stretch in (False, True):
            print("leads", margin, stretch, *(leads[stretch, label] for label in ("all", "before-gap", "before-final")))
    counts = []
    for tag in TAGS:
        row = [dates[tag, stretch, label] for stretch in (True, False)
               for label in ("all", "before-gap", "before-final")]
        print("date", tag, *row)
        print("support", tag, *(support[tag, s, b] for s, b in
                                ((False, False), (False, True), (True, False), (True, True))))
        counts.append(row[:2])
    print("prior", dict(sorted(history.items())))
    total = [sum(values) for values in zip(*counts)]
    drops = [(total[1] - n) / (total[0] - d) for d, n in counts if total[0] > d]
    if drops:
        print("leave-date-out", f"{min(drops):.9f}", f"{max(drops):.9f}")
    ids = sorted((a.line, b.line) for a, b, _ in kept)
    print("retained-locators", " ".join(f"{a}:{b}" for a, b in ids))


if __name__ == "__main__":
    report(*pairs(list(read(Path(sys.argv[1])))))
