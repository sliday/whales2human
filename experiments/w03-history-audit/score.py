"""Replay W03's prior-history gate on two annotations, using the frozen plan."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path


EXPERIMENTS = Path(__file__).resolve().parents[1]
RECS = {
    "sw078a001_688": "2015-03-19",
    "sw085a002_9376": "2015-03-26",
    "sw085a003_20590": "2015-03-26",
    "sw090a001_587": "2015-03-31",
}


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def number(value):
    try:
        result = Decimal(value)
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def milliseconds(value):
    result = number(value)
    return None if result is None else 1000 * result


def whole_positive(value):
    return int(value) if value is not None and value > 0 and value == int(value) else None


@dataclass(frozen=True)
class Call:
    row: int
    start: Decimal
    role: int | None
    gaps: tuple | None

    @property
    def valid(self):
        return self.gaps is not None and all(gap is not None and gap > 0 for gap in self.gaps)

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))


def read(path, pinned_name):
    manifest = dict(line.split()[::-1] for line in
                    (EXPERIMENTS / "inputs.sha256").read_text().splitlines()
                    if len(line.split()) == 2)
    if sha256(path.read_bytes()).hexdigest() != manifest[pinned_name]:
        raise ValueError(f"Checksum mismatch for {pinned_name}")
    recordings = defaultdict(list)
    for i, row in enumerate(rows(path), 2):
        rec = row["REC"]
        if rec not in RECS:
            continue
        start = milliseconds(row["TsTo"])
        if start is None:
            raise ValueError(f"{pinned_name} row {i}: missing start blocks {rec}")
        count = whole_positive(number(row["nClicks"]))
        gaps = (tuple(milliseconds(row.get(f"ICI{j}", "")) for j in range(1, count))
                if count is not None else None)
        recordings[rec].append(Call(i, start, whole_positive(number(row["Whale"])), gaps))
    return {rec: sorted(recordings[rec], key=lambda call: (call.start, call.row))
            for rec in RECS}


def regular(call):
    gaps = call.gaps[:4]
    return len(gaps) == 4 and 360 <= sum(gaps) <= 600 and 2 * max(gaps) <= 3 * min(gaps)


def split(call):
    gaps = call.gaps
    return (len(gaps) == 4 and all(200 <= g <= 320 for g in gaps[:2])
            and all(100 <= g <= 200 for g in gaps[2:])
            and 5 * sum(gaps[:2]) >= 7 * sum(gaps[2:]))


def history_status(old, target, first, ties):
    if old is None:
        return "missing prior"
    if not old.valid or old.start in ties:
        return "abstain prior marks or tie"
    if old.marks[-1] >= first.start:
        return "prior still active"
    if target.start - old.start > 16000:
        return "prior too old"
    return "regular" if regular(old) else "prior irregular"


def examine(calls, a, b):
    """Return eligibility, selected histories and per-track gate results."""
    positions = {c.row: i for i, c in enumerate(calls)}
    ties = {t for t, n in Counter(c.start for c in calls).items() if n > 1}
    if not a.valid or not b.valid or a.start in ties or b.start in ties:
        return "abstain target marks or tie", (), ()
    if not a.gaps or not b.gaps:
        return "target lacks second click", (), ()
    if a.role is None or b.role is None:
        return "abstain target role", (), ()
    if positions[b.row] != positions[a.row] + 1:
        return "order or adjacency", (), ()
    if a.role == b.role or b.start - a.start > 1500:
        return "same role or lag", (), ()
    prefix = [c for c in calls[:positions[a.row]] if c.start < a.start]
    latest = {c.role: c for c in prefix}
    prior = tuple(latest.get(c.role) for c in (a, b))
    history = tuple(history_status(old, c, a, ties) for old, c in zip(prior, (a, b)))
    if None in latest and (None in prior or latest[None].start >= min(c.start for c in prior)):
        return "abstain unknown prior role", prior, history
    if any(status.startswith("abstain") for status in history):
        return "abstain history", prior, history
    status = "eligible" if history == ("regular", "regular") else "history loss"
    return status, prior, history


def first_gap(call):
    return call.gaps[0] if call.gaps else None


def link(left, right):
    links = defaultdict(list)
    reverse = Counter()
    for a in left:
        ga = first_gap(a)
        if ga is None or ga <= 0:
            continue
        for b in right:
            gb = first_gap(b)
            if (gb is not None and gb > 0 and abs(a.start - b.start) <= 1
                    and abs(ga - gb) <= 1):
                links[a.row].append(b)
                reverse[b.row] += 1
    return {k: v[0] for k, v in links.items() if len(v) == 1 and reverse[v[0].row] == 1}


def contains(old, calls):
    marks = old.marks[:5]
    matches = []
    for c in calls:
        if not c.valid:
            continue
        for i in range(len(c.gaps) - 3):
            error = max(abs(x - y) for x, y in zip(marks, c.marks[i:i + 5]))
            if error <= Decimal("0.1"):
                matches.append((c, i + 1, error))
    return matches


def native(recordings):
    for rec, calls in recordings.items():
        for a, b in pairwise(calls):
            if examine(calls, a, b)[0] == "eligible":
                yield rec, a, b


def summary(label, data):
    for day in ("all", *sorted(set(RECS.values()))):
        subset = [item[1:] for item in data if day == "all" or RECS[item[0]] != day]
        results = []
        for near in (True, False):
            outcomes = [split(a) and split(b) for a, b in subset if (b.start - a.start <= 250) == near]
            results.append(f"{sum(outcomes)}/{len(outcomes)}")
        print(label, "all" if day == "all" else f"omit {day}", *results)


def display_history(calls, states):
    return "/".join(f"{c.row if c else '?'}:{s}" for c, s in zip(calls, states)) or "-"


def replay(left, right):
    saved = [r for r in rows(EXPERIMENTS / "paired-starts.csv") if r["earlier"].isdigit()]
    lookup = {c.row: c for calls in left.values() for c in calls}
    links = {rec: link(left[rec], right[rec]) for rec in RECS}
    s01 = list(native(left))
    expected = {(r["recording"], int(r["earlier"]), int(r["later"])): (
        Decimal(r["lag_ms"]), Decimal(r["margin_ms"]), int(r["both_split"])) for r in saved}
    actual = {(rec, a.row, b.row): (b.start - a.start, b.start - a.start - a.gaps[0],
                                  split(a) and split(b)) for rec, a, b in s01}
    if actual != expected:
        raise ValueError("S01 does not reproduce the frozen anchor manifest")

    fixed = []
    matched_pairs = set()
    for r in saved:
        rec = r["recording"]
        a, b = (lookup[int(r[key])] for key in ("earlier", "later"))
        aa, bb = (links[rec].get(c.row) for c in (a, b))
        if aa is None or bb is None:
            print("pair", rec, f"{a.row}/{b.row}", "abstain link")
            for old in (a, b):
                if old.row not in links[rec] and old.valid and len(old.gaps) >= 4:
                    print("unlinked target first five", old.row,
                          [(c.row, i, str(err)) for c, i, err in contains(old, right[rec])])
            continue
        matched_pairs.add((rec, aa.row, bb.row))
        _, prior, kinds = examine(left[rec], a, b)
        state, alt_prior, alt_kinds = examine(right[rec], aa, bb)
        lag = bb.start - aa.start
        print("pair", rec, f"{a.row}/{b.row}", f"{aa.row}/{bb.row}", state,
              display_history(prior, kinds), display_history(alt_prior, alt_kinds),
              f"lag {lag:.5f}", f"margin {lag - aa.gaps[0]:.5f}",
              f"joint {int(aa.valid and bb.valid and split(aa) and split(bb))}")
        if state == "eligible":
            fixed.append((rec, aa, bb))
        for old, target, source_target, alt in zip(prior, (aa, bb), (a, b), alt_prior):
            matches = contains(old, right[rec])
            if len(matches) != 1:
                print("history link unresolved", old.row, len(matches))
                continue
            c, i, error = matches[0]
            if alt is None or i != 1 or c.row != alt.row or c.marks != old.marks:
                print("history map", old.row, c.row, f"marks {i}-{i+4}",
                      f"error {error:.5f}", "same role as target S01/S19A",
                      old.role == source_target.role, c.role == target.role,
                      "whole regular", regular(c))

    s19a = list(native(right))
    for rec, a, b in s19a:
        if (rec, a.row, b.row) not in matched_pairs:
            print("native gain", rec, a.row, b.row, f"lag {b.start-a.start:.5f}",
                  f"joint {int(split(a) and split(b))}")
    print("anchors", len(saved), "linked", len(matched_pairs), "eligible", len(fixed))
    summary("S01", s01)
    summary("S19A fixed", fixed)
    summary("S19A native", s19a)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    args = parser.parse_args()
    replay(read(args.s01, "S01/sperm-whale-dialogues.csv"), read(args.s19a, "retag.csv"))
