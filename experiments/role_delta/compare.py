"""Rebuild T02 opening changes on S19A. See PLAN.md. No external libraries."""
import argparse
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from statistics import correlation, fmean, StatisticsError

CONTEXT = Path(__file__).resolve().parents[1] / "galapagos-ocean/extensions/dominica"
SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEPLOY = "17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304"
QUALITY = "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda"


def read_table(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as fp:
        yield from csv.DictReader(fp)


@dataclass(frozen=True)
class Mark:
    row: int
    t: Decimal
    end: Decimal
    role: int
    opening: float | None
    issue: str
    risk: bool


def recording_data(source, context):
    """Date from the ledger. Keep the source row numbers before sorting."""
    deployments = list(read_table(context / "deployments.csv", DEPLOY))
    counts = {x["tag"]: int(x["s19_marks"]) for x in deployments}
    day = {x["tag"]: x["date"] for x in deployments}
    tags = {}
    for tag in sorted(day, key=lambda k: (-counts[k], k)):
        tags.setdefault(day[tag], tag)
    recordings = defaultdict(list)
    seen = Counter()
    ledger = read_table(context / "retag_context.csv", QUALITY)
    for i, (m, q) in enumerate(zip(read_table(source, SOURCE), ledger, strict=True), 2):
        tag = m["Tag"]
        if q["tag"] != tag or int(q["row"]) != i or not m["REC"]:
            raise ValueError(f"Bad alignment at row {i}")
        seen[tag] += 1
        n = int(m["nClicks"])
        gaps = [float(m[f"ICI{k}"] or 0) for k in range(1, min(n, 41))]
        t, duration, role = Decimal(m["TsTo"]), Decimal(m["Duration"]), int(m["Whale"])
        opening = None
        if n >= 4 and all(x > 0 for x in gaps[:3]):
            opening = fmean(map(math.log, gaps[:3]))
        issue = ""
        if m["Focal"] != ("1.0" if role == 1 else "0.0"):
            issue = "focal"
        elif q["motion"] != "ok":
            issue = "motion"
        elif q["dual_credit"] != "0":
            issue = "credit"
        elif n > 41 or not gaps or min(gaps) <= 0 or abs(math.fsum(gaps) - float(duration)) > 1e-4:
            issue = "intervals"
        recordings[day[tag], tag, m["REC"]].append(
            Mark(i, t, t + duration, role, opening, issue, q["view_risk"] != "0")
        )
    if seen != counts:
        raise ValueError("Deployment counts differ")
    return recordings, tags


@dataclass
class Case:
    key: tuple
    b: Mark
    b0: Mark
    a1: Mark
    a0: Mark
    future: float | None = None
    rotation: float | None = None
    group: float | None = None
    shrink10: float | None = None
    shrink25: float | None = None

    @property
    def marks(self):
        return self.b, self.b0, self.a1, self.a0

    @property
    def change(self):
        return self.a1.opening - self.a0.opening

    @property
    def truth(self):
        return self.b.opening - self.b0.opening

    @property
    def repeat(self):
        return abs(self.truth)

    @property
    def test(self):
        return abs(self.truth - 0.25 * self.change)

    @property
    def gain(self):
        return self.repeat - self.test


def select(key, marks, counts):
    """Read starts once. The last acoustic mark stays last even if it fails quality."""
    ties = Counter(x.t for x in marks)
    last, previous = {}, {}
    for b in sorted(marks, key=lambda x: (x.t, x.row)):
        if b.opening is None:
            counts["short or invalid opening"] += 1
            continue
        b0 = last.get(b.role)
        a1 = max((x for r, x in last.items() if r != b.role), key=lambda x: x.t, default=None)
        a0 = previous.get(a1.role) if a1 else None
        previous[b.role], last[b.role] = b0, b
        if not b0:
            counts["no B0"] += 1
        elif not a1:
            counts["no A1"] += 1
        elif not a0:
            counts["no A0"] += 1
        else:
            c = Case(key, b, b0, a1, a0)
            ordered = sorted(c.marks, key=lambda x: x.t)
            issue = next((x.issue for x in c.marks if x.issue), "")
            if any(ties[x.t] > 1 for x in c.marks):
                counts["tied onset"] += 1
            elif a1.t < b0.end:
                counts["A1 not after B0"] += 1
            elif b.t - b0.end > 180 or b.t - a1.t > 120 or a1.t - a0.end > 180:
                counts["lag"] += 1
            elif any(x.end > y.t for x, y in zip(ordered, ordered[1:])):
                counts["overlap"] += 1
            elif issue:
                counts[issue] += 1
            else:
                counts["scored"] += 1
                yield c


def controls(cases, marks):
    times = Counter(x.t for x in marks)
    usable = sorted(
        (x for x in marks if x.opening is not None and not x.issue and times[x.t] == 1),
        key=lambda x: x.t,
    )
    for c in cases:
        b, b0, a1, _ = c.marks
        past = [x for x in usable if x.end <= b.t]
        delta = fmean(x.opening for x in past) - b0.opening
        c.shrink10 = abs(c.truth - 0.10 * delta)
        c.shrink25 = abs(c.truth - 0.25 * delta)
        others = [x for x in past if x.role != b.role]
        recent = [x.opening for x in others if x.t >= max(b0.end, b.t - 120)]
        older = [x.opening for x in others if x.t >= b0.t - 120 and x.end <= b0.t]
        if recent and older:
            c.group = abs(c.truth - 0.25 * (fmean(recent) - fmean(older)))
        later = [x for x in usable if x.role == a1.role and b.end <= x.t and x.end <= b.t + 60]
        if len(later) >= 2 and later[-2].end <= later[-1].t:
            c.future = abs(c.truth - 0.25 * (later[-1].opening - later[-2].opening))


def rotate(cases):
    pools = defaultdict(list)
    audit = Counter()
    for c in cases:
        pools[c.key, c.a1.role, c.b.role].append(c)
    for pool in pools.values():
        pool.sort(key=lambda c: c.b.t)
        if len({c.change for c in pool}) == 1:
            audit["singleton" if len(pool) == 1 else "constant"] += len(pool)
            continue
        for c, n in zip(pool, pool[1:] + pool[:1]):
            c.rotation = abs(c.truth - 0.25 * n.change)
            audit["same value"] += c.change == n.change
            audit["shared cue"] += bool({c.a0, c.a1} & {n.a0, n.a1})
    return audit


def group_by_day(cases):
    days = defaultdict(list)
    for c in cases:
        days[c.key[0]].append(c)
    return dict(sorted(days.items()))


def bootstrap(days):
    """Pooled gain, retaining the full weight of each resampled date."""
    sizes = [(len(v), math.fsum(c.gain for c in v)) for v in days.values()]
    rng = random.Random(20261222)
    draws = []
    for _ in range(10000):
        draw = rng.choices(sizes, k=len(sizes))
        draws.append(sum(s for _, s in draw) / sum(n for n, _ in draw))
    draws.sort()
    return draws[249], draws[9749]


def summary(label, cases, rival="repeat"):
    subset = [c for c in cases if getattr(c, rival) is not None]
    if not subset:
        print(label, 0)
        return
    base = fmean(getattr(c, rival) for c in subset)
    test = fmean(c.test for c in subset)
    print(label, len(subset), len(group_by_day(subset)), f"{base:.7f} {test:.7f} {base-test:+.7f}")


def run(source, context, show=False):
    recordings, tags = recording_data(source, context)
    chosen = {k: v for k, v in recordings.items() if k[1] == tags[k[0]]}
    total = sum(map(len, recordings.values()))
    counts = Counter({"other tag": total - sum(map(len, chosen.values()))})
    cases = []
    for key, marks in sorted(chosen.items()):
        selected = list(select(key, marks, counts))
        controls(selected, marks)
        cases.extend(selected)
    rotations = rotate(cases)
    days = group_by_day(cases)
    assert sum(counts.values()) == total and len({c.b.row for c in cases}) == len(cases)
    print(
        "marks, tags, recordings, days:",
        total,
        len({k[1] for k in recordings}),
        len(recordings),
        len(tags),
    )
    print("selected / scored recordings:", len(chosen), len({c.key for c in cases}))
    print("first failure or scored:", dict(counts))
    print("rotation checks:", dict(rotations))
    print("label n days reference_MAE test_MAE gain")
    summary("pooled", cases)
    for d, tag in sorted(tags.items()):
        summary(d + " " + tag, days.get(d, []))
    for name in ("future", "rotation", "group", "shrink10", "shrink25"):
        summary(name, cases, name)
    summary("focal B", [c for c in cases if c.b.role == 1])
    summary("no view risk", [c for c in cases if not any(x.risk for x in c.marks)])
    print(
        "better, worse, equal:",
        sum(c.gain > 0 for c in cases),
        sum(c.gain < 0 for c in cases),
        sum(c.gain == 0 for c in cases),
    )
    if not days:
        return cases
    large = [v for v in days.values() if len(v) >= 3]
    if large:
        print(
            "equal day (n>=3):",
            len(large),
            *(
                round(fmean(fmean(getattr(c, k) for c in v) for v in large), 7)
                for k in ("repeat", "test", "gain")
            ),
        )
    if len(days) > 1:
        loo = {d: fmean(c.gain for c in cases if c.key[0] != d) for d in days}
        print("drop date:", {d: round(v, 7) for d, v in loo.items()})
        print("date bootstrap 2.5%, 97.5%:", *(round(x, 7) for x in bootstrap(days)))
    try:
        print("correlation:", round(correlation([c.change for c in cases], [c.truth for c in cases]), 7))
    except StatisticsError:
        print("correlation unavailable")
    if show:
        print("case B B0 A1 A0 baseline update gain")
        for c in cases:
            print("case", *(x.row for x in c.marks), f"{c.repeat:.9f} {c.test:.9f} {c.gain:+.9f}")
    return cases


DIALOGUES = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
LIMIT = Decimal("0.001")


def gap_index(rows):
    """Count all starts before checking the first three gaps, including short rows."""
    index, vectors = {}, {}
    for i, row in enumerate(rows, 2):
        key = (row.get("Tag") or row["REC"][:6], Decimal(row["TsTo"]))
        index[key] = None if key in index else i
        if int(row["nClicks"]) >= 4:
            values = tuple(Decimal(row.get(f"ICI{k}") or "0") for k in range(1, int(row["nClicks"])))
            if min(values[:3]) > 0:
                vectors[i] = values
    return index, vectors


def cue_links(index, vectors, other, alternatives):
    return {
        i: other[key] for key, i in index.items()
        if i in vectors and other.get(key) in alternatives
    }


def short_opening(values):
    return min(values[:3]) <= LIMIT


def gap_audit(cases, source, dialogues):
    """Post hoc. Never filter on B's outcome or rematch the histories."""
    s19 = list(read_table(source, SOURCE))
    s01 = list(read_table(dialogues, DIALOGUES))
    index, gaps = gap_index(s19)
    alt_index, alt = gap_index(s01)
    links = cue_links(index, gaps, alt_index, alt)
    tiny = {i for i, v in gaps.items() if short_opening(v)}

    def cue(c):
        return {c.a1.row, c.a0.row}

    flagged = [c for c in cases if tiny & cue(c)]
    clean = [c for c in cases if not tiny & cue(c)]
    locators = {i for c in flagged for i in cue(c) if i in tiny}
    print("cue rows at most 1 ms:", sorted(locators))
    print("affected target rows:", sorted(c.b.row for c in flagged))
    summary("flagged cue", flagged)
    summary("other cues", clean)
    summary("all predictors above 1 ms", [c for c in clean if c.b0.row not in tiny])
    excess = -math.fsum(c.gain for c in cases)
    part = -math.fsum(c.gain for c in flagged)
    print("excess flagged / total:", f"{part:.7f} {excess:.7f}", "share", part / excess if excess else None)
    recordings = defaultdict(list)
    for c in cases:
        recordings[c.key].append(c.gain)
    print("equal recording gain:", len(recordings), f"{fmean(map(fmean, recordings.values())):.7f}")

    pairs = [c for c in cases if cue(c) <= links.keys()]
    used = {i for c in pairs for i in cue(c)}
    changed = {i for i in used if gaps[i][:3] != alt[links[i]][:3]}
    print("unpaired starts:", len(cases) - len(pairs), "paired distinct cues:", len(used))
    print("changed S19A/S01 row pairs:", [(i, links[i]) for i in sorted(changed)])

    # Follow-up after seeing the paired scores. No filtering or score changes.
    print("different cue role numbers:", sum(
        int(s19[i-2]["Whale"]) != int(s01[links[i]-2]["Whale"]) for i in used
    ))
    # Unlike three-gap matching, the REC diagnostic accepts short B rows too.
    rec = {i: s01[alt_index[key]-2]["REC"] for key, i in index.items()
           if i is not None and alt_index.get(key) is not None}
    records = Counter()
    for c in cases:
        names = [rec.get(x.row) for x in c.marks]
        if None in names:
            records["unmatched"] += 1
        else:
            records["one REC" if len(set(names)) == 1 else "crossing"] += 1
    print("S01 recording check:", dict(records))
    for i in sorted(changed):
        complete = min(gaps[i]) > 0 and min(alt[links[i]]) > 0
        same = complete and tuple(g for g in gaps[i] if g > LIMIT) == alt[links[i]]
        distance = max(abs(x - y) for x, y in zip(gaps[i][:3], alt[links[i]][:3]))
        print("cue", i, "matches after removing short gaps:", same, "max opening difference:", distance)
    print("unpaired by tag:", dict(Counter(c.key[1] for c in cases if not cue(c) <= links.keys())))

    def replacement_error(c):
        def opening(i):
            return fmean(map(math.log, alt[links[i]][:3]))
        return abs(c.truth - 0.25 * (opening(c.a1.row) - opening(c.a0.row)))

    for label, subset in [
        ("paired", pairs),
        ("changed", [c for c in pairs if cue(c) & changed]),
    ]:
        summary(label, subset)
        if subset:
            print(label, "update using S01 cues:", f"{fmean(map(replacement_error, subset)):.7f}")
    loss = -math.fsum(c.gain for c in pairs)
    reduction = math.fsum(c.test - replacement_error(c) for c in pairs)
    print("fraction of paired excess removed:", reduction / loss if loss else None)
    for c in pairs:
        if cue(c) & changed:
            print("changed B", c.b.row, "repeat, update, S01 update:",
                  f"{c.repeat:.7f} {c.test:.7f} {replacement_error(c):.7f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--context", type=Path, default=CONTEXT)
    parser.add_argument(
        "--cases", action="store_true", help="print every target and its history by source row"
    )
    parser.add_argument("--dialogues", type=Path, help="run the post hoc S01 and short-gap audit")
    args = parser.parse_args()
    cases = run(args.source, args.context, args.cases)
    if args.dialogues and cases:
        gap_audit(cases, args.source, args.dialogues)
