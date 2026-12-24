"""Two rounds, one decision at the later onset. Integer microseconds."""

import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as F
from itertools import pairwise
from pathlib import Path

import xlrd

US = 1_000_000
EARLY = {"106a", "114b", "119a", "061b", "078a", "085a", "090a"}
MAIN = EARLY | {"091b", "097a", "100b", "115b", "133b", "134a"}
BOOKS = {
    "140b": {11, 12, 13, 14, 25},
    "140a": {2, 3, 15, 16},
    "143a": {1, 2, 3, 4, 5, 6, 7, 9},
}


def tick(v):
    return round(Decimal(str(v)) * US)


def good(times):
    return len(times) >= 3 and all(
        20_000 <= y - x <= 600_000 for x, y in pairwise(times)
    )


@dataclass(frozen=True)
class Mark:
    rec: str
    row: int
    role: int
    t: tuple[int, ...]
    complete: bool = True

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def start(self):
        return self.t[0]

    @property
    def duration(self):
        return self.t[-1] - self.start

    @property
    def usable(self):
        return self.complete and good(self.t)


def from_csv(i, d):
    n = int(Decimal(d["nClicks"]))
    role = int(d["Whale"])
    if role <= 0 or n <= 0:
        raise ValueError("invalid CSV header fields")
    ts = [tick(d["TsTo"])]
    for j in range(1, n):
        v = d.get("ICI" + str(j))
        if not v or v.lower() in {"nan", "na"} or (gap := tick(v)) <= 0:
            break
        ts.append(ts[-1] + gap)
    return Mark(d["REC"], i, role, tuple(ts), len(ts) == n)


def from_sheet(rec, i, cells):
    if not any(str(x).strip() for x in cells):
        return None
    n = int(cells[0])
    if n < 1 or cells[1] not in (0, 1):
        raise ValueError((rec, i, "uncertain count or role"))
    ts = []
    for x in cells[4 : 4 + n]:
        if x == "" or (ts and tick(x) <= ts[-1]):
            break
        ts.append(tick(x))
    if not ts:
        raise ValueError("no onset")
    return Mark(rec, i, int(cells[1]), tuple(ts), len(ts) == n)


def verified(folder):
    paths = []
    for line in Path(__file__).with_name("inputs.tsv").read_text().splitlines():
        digest, name, _ = line.split("\t")
        if not re.fullmatch(
            r"(dialogues|retag)\.csv|may/sw14[03][ab]_Coda_\d+\.xls", name
        ):
            raise ValueError(name)
        p = Path(folder) / name
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        paths.append(p)
    if (
        len(set(paths)) != 29
        or len(paths) != 29
        or [p.name for p in paths[:2]] != ["dialogues.csv", "retag.csv"]
    ):
        raise ValueError("manifest")
    return paths


def load(folder):
    paths = verified(folder)
    panels = {}
    for name, p in zip(["S01", "S19A"], paths[:2]):
        with p.open(encoding="utf-8-sig", newline="") as fh:
            panels[name] = [from_csv(i, d) for i, d in enumerate(csv.DictReader(fh), 2)]
    may = []
    for p in paths[2:]:
        if int(p.stem.split("_")[-1]) not in BOOKS[p.stem[2:6]]:
            continue
        sheet = xlrd.open_workbook(str(p)).sheet_by_name("Sheet1")
        for j in range(1, sheet.nrows):
            if (m := from_sheet(p.stem, j + 1, sheet.row_values(j))) is not None:
                may.append(m)
    alt = [m for m in panels["S01"] if m.tag not in MAIN]
    for name, records in panels.items():
        panels[name] = [m for m in records if m.tag in MAIN]
    for name, other in [("May", "140a"), ("May-alt", "140b")]:
        panels[name] = [m for m in may if m.tag != other]
    return panels, alt


@dataclass(frozen=True)
class Forecast:
    pa: int
    pb: int
    lag: int
    prior: int

    @property
    def shift(self):
        return self.lag - self.prior


def decide(w, ties):
    p, q, a, b = w
    if any(v.start in ties for v in w):
        return "tie"
    if a.role == b.role or {a.role, b.role} != {p.role, q.role}:
        return "roles"
    lag = b.start - a.start
    if not all(20_000 <= d <= 500_000 for d in (q.start - p.start, lag)):
        return "lag"
    if not US <= a.start - q.start <= 8 * US:
        return "between"
    before_a, before_b = (p, q) if p.role == a.role else (q, p)
    durations = []
    for m in (before_a, before_b):
        seen = [t for t in m.t if t <= b.start]
        if not good(seen) or b.start - seen[-1] < 600_000:
            return "history"
        durations.append(seen[-1] - m.start)
    return Forecast(*durations, lag, before_b.start - before_a.start)


@dataclass(frozen=True)
class Case:
    w: tuple[Mark, ...]
    h: Forecast
    disjoint: bool

    @property
    def a(self):
        return self.w[2]

    @property
    def b(self):
        return self.w[3]

    @property
    def group(self):
        return {"085a": "078a", "134a": "133b"}.get(self.b.tag, self.b.tag)

    @property
    def block(self):
        return self.b.rec, self.a.role, self.b.role, self.h.prior > 0

    @property
    def key(self):
        return self.b.rec, tuple(m.row for m in self.w)

    @property
    def z(self):
        return self.b.duration - self.h.pb - self.a.duration + self.h.pa


def bins(rows, key):
    result = defaultdict(list)
    for x in rows:
        result[key(x)].append(x)
    return result


def issue(rows):
    issued = []
    rejected = Counter()
    for _, seq in sorted(bins(rows, lambda x: x.rec).items()):
        seq.sort(key=lambda x: (x.start, x.row))
        ties = {k for k, n in Counter(x.start for x in seq).items() if n > 1}
        last = -1
        for i in range(3, len(seq)):
            w = tuple(seq[i - 3 : i + 1])
            h = decide(w, ties)
            if isinstance(h, str):
                rejected[h] += 1
                continue
            reserve = i - 3 > last
            if reserve:
                last = i
            issued.append(Case(w, h, reserve))
    return issued, rejected


def mean(values):
    data = list(values)
    return F(sum(data), len(data))


def weighted(rows, f):
    return mean(mean(f(c) for c in part) for part in groups(rows).values())


def groups(rows):
    return bins(rows, lambda c: c.group)


def errors(c):
    h = c.h
    half = F(h.shift, 2)
    predictions = (
        h.pb,
        h.pb - half,
        h.pb - h.shift,
        h.pb + half,
        h.pb - F(h.lag, 2),
        h.pa,
    )
    return tuple(abs(c.b.duration - max(0, v)) for v in predictions)


def gain(c):
    base, half, *_ = errors(c)
    return base - half


def losses(rows):
    return tuple(weighted(rows, lambda c, j=j: errors(c)[j]) for j in range(6))


def drift(rows):
    # Every shift gives one donor per row, including the identity.
    blocks = bins(rows, lambda c: c.block)
    donors = {key: [c.z for c in part] for key, part in blocks.items()}
    movable = sum(len(a) for a in donors.values() if len(set(a)) > 1)

    def end(c, sign):
        return abs(sign * c.h.lag + c.b.duration - c.a.duration)

    return (
        weighted(rows, lambda c: abs(c.h.shift)),
        weighted(rows, lambda c: abs(c.h.shift + c.z)),
        weighted(rows, lambda c: abs(c.h.shift - c.z)),
        weighted(rows, lambda c: mean(abs(c.h.shift + z) for z in donors[c.block])),
        weighted(rows, lambda c: end(c, 1)),
        weighted(rows, lambda c: end(c, -1)),
        sum(end(c, 1) < c.h.lag for c in rows),
        movable,
    )


def verdict(
    n,
    g,
    saving,
    reverse_margin,
    lag_margin,
    disjoint,
    stable,
    worst,
    secondary_support,
    secondary_gains,
):
    if n < 30 or g < 4:
        return "INSUFFICIENT"
    if saving < 5000 or min(reverse_margin, lag_margin, disjoint, stable, worst) <= 0:
        return "FAIL"
    if not secondary_support:
        return "UNCONFIRMED"
    return "CANDIDATE" if secondary_gains else "FAIL"


def subsets(issued):
    return {
        "all": list(issued),
        "same": [c for c in issued if c.h.prior > 0],
        "switch": [c for c in issued if c.h.prior < 0],
        "disjoint": [c for c in issued if c.disjoint],
        "early": [c for c in issued if c.b.tag in EARLY],
        "later": [c for c in issued if c.b.tag in MAIN - EARLY],
    }


def paired(part):
    return [c for c in part if c.b.usable and c.a.usable]


def account(part):
    return (
        len(part),
        sum(not c.b.usable for c in part),
        sum(c.b.usable and not c.a.usable for c in part),
        len(paired(part)),
        sum(m.t[-1] > c.b.start for c in part for m in c.w[:2]),
    )


def misses(scored):
    return [
        rec + ":" + "/".join(map(str, ids))
        for c in scored
        if gain(c) < 0
        for rec, ids in [c.key]
    ]


def ms(*values):
    return " ".join(f"{float(x / 1000):.4f}" for x in values)


def results(name, part):
    rows = [c for c in part if c.b.usable]
    if not rows:
        print(name, *account(part), "NA")
        return
    g = [gain(c) for c in rows]
    print(
        name,
        *account(part),
        len(rows),
        len(groups(rows)),
        sum(v > 0 for v in g),
        g.count(0),
        sum(v < 0 for v in g),
        ms(*losses(rows), weighted(rows, gain)),
    )


def end_results(name, part):
    rows = paired(part)
    if not rows:
        print("drift", name, "NA")
        return
    s, t, m, u, e, f, h, n = drift(rows)
    print(
        "drift",
        name,
        len(rows),
        len(groups(rows)),
        ms(s, t, m, u, s - t, u - t, weighted(rows, lambda c: c.h.lag), e, f),
        h,
        n,
    )


def report(panels):
    primary = {}
    for name, marks in panels.items():
        cases, rejected = issue(marks)
        print(
            name,
            "marks",
            len(marks),
            "excerpts",
            len({x.rec for x in marks}),
            "windows",
            len(cases) + sum(rejected.values()),
            "rejections",
            sorted(rejected.items()),
        )
        print(
            "part issued Bbad BgoodAbad both extended Bscored groups W T L repeat half full reverse current partner gain_ms"
        )
        sections = subsets(cases)
        if name.startswith("May"):
            del sections["early"], sections["later"]
        for label, part in sections.items():
            results(label, part)
            for g, rows in sorted(groups(part).items()):
                results(label + "/" + g, rows)
        for sign in [-1, 0, 1]:
            results(
                "shift" + str(sign),
                [c for c in cases if (c.h.shift > 0) - (c.h.shift < 0) == sign],
            )
        data = [c for c in cases if c.b.usable]
        primary[name] = data
        if name == "S01":
            for g in sorted(groups(data)):
                results("omit/" + g, [c for c in cases if c.group != g])
        print(
            "drift subset n groups absStartChange absEndChange mirror rotated saved shiftedMinusReal lag endpoint flipLag closer movable"
        )
        for label, part in sections.items():
            end_results(label, part)
            for g, rows in sorted(groups(part).items()):
                end_results(label + "/" + g, rows)
        bad = misses(data)
        print("first miss", bad[0] if bad else "none")
        for j in range(0, len(bad), 4):
            print("miss", *bad[j : j + 4])
    data = primary["S01"]
    g = groups(data)
    if len(data) < 30 or len(g) < 4:
        return "INSUFFICIENT"
    parts = subsets(data)
    base, half, _, reverse, lag, _ = losses(data)
    others = [primary[s] for s in ("S19A", "May")]
    support = all(len(rows) >= 10 and len(groups(rows)) >= 2 for rows in others)
    print("secondary support", support)
    return verdict(
        len(data),
        len(g),
        base - half,
        reverse - half,
        lag - half,
        weighted(parts["disjoint"], gain) if parts["disjoint"] else 0,
        weighted(parts["same"], gain) if parts["same"] else 0,
        min(weighted([c for c in data if c.group != key], gain) for key in g),
        support,
        support and all(weighted(rows, gain) > 0 for rows in others),
    )


if __name__ == "__main__":
    print("forecast", report(load(sys.argv[1])[0]))
