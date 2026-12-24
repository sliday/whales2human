"""Reconstruct T-1416's acoustic witnesses without reading its dive outcomes."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
from statistics import median

SOURCE_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TABLE_HASH = "b84920743e8df47cd88ca281087c22dc243f7c839cad8f2ec057476b2ffeb985"
TABLE = Path(__file__).resolve().parents[1] / "quorum-descent-rows.tsv"
TOL = Fraction(1, 10)
SKIP = {"sw091a": 6432, "sw078c": 16346}
RELEASE = {
    "sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
    "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470,
    "sw119b": 31620,
}
ANCHOR_COLUMNS = (
    "tag", "date", "anchor_line", "t0", "n_nw", "o_overlap", "shallow",
    "not_descending", "post_skip",
)


def finite(raw):
    if not raw.strip():
        return None
    value = float(raw)
    return value if isfinite(value) else None


@dataclass(frozen=True)
class Coda:
    line: int
    date: str
    tag: str
    rec: str
    focal: str
    start: float
    gaps: tuple
    ipi: Fraction | None

    @property
    def clicks(self):
        return tuple(self.start + sum(self.gaps[:i]) for i in range(len(self.gaps) + 1))

    @property
    def end(self):
        return self.start + sum(self.gaps)


def load_codas(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("wrong S19A checksum")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            day, month, year = row["Date"].strip().split("-")
            month = {"מרץ": "03", "מאי": "05"}.get(month, month)
            values = [finite(row[f"ICI{i}"]) for i in range(1, 41)]
            count = finite(row["nClicks"])
            gaps = ()
            if count is not None and 2 <= count <= 41 and count.is_integer():
                need = int(count) - 1
                gaps = tuple(values[:need])
                if not all(gap is not None and gap > 0 for gap in gaps):
                    positive = tuple(v for v in values if v is not None and v > 0)
                    duration = finite(row["Duration"])
                    gaps = (
                        positive[:need]
                        if len(positive) >= need and duration and duration > 0
                        and abs(sum(positive[:need]) - duration) <= 0.000001
                        else ()
                    )
            ipis = []
            for i in range(1, 41):
                raw = row[f"IPI{i}"].strip()
                value = finite(raw)
                if value is not None and 0 < value < 65535:
                    ipis.append(Fraction(raw))
            tag = row["Tag"].strip()
            groups[tag].append(Coda(
                line, f"{year}-{month}-{day}", tag, row["REC"].strip(),
                row["Focal"].strip(), float(row["TsTo"]), gaps,
                median(ipis) if ipis else None,
            ))
    return groups


def load_anchors():
    data = TABLE.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != TABLE_HASH:
        raise ValueError("wrong T-1416 anchor checksum")
    header, *rows = csv.reader(data.decode("utf-8").splitlines(), delimiter="\t")
    columns = [header.index(name) for name in ANCHOR_COLUMNS]
    return [dict(zip(ANCHOR_COLUMNS, (row[i] for i in columns))) for row in rows]


def get_windows(codas):
    windows = {}
    for rows in codas.values():
        wearer_ipis = [row.ipi for row in rows if row.focal == "1.0" and row.ipi is not None]
        if not wearer_ipis:
            continue
        ref = median(wearer_ipis)
        clean = sorted(
            (row for row in rows if row.focal == "0.0" and row.gaps
             and row.ipi is not None and abs(row.ipi - ref) > TOL),
            key=lambda row: (row.end, row.start, row.line),
        )
        last = float("-inf")
        for i, row in enumerate(clean):
            if row.end - last < 60:
                continue
            history = [candidate for candidate in clean[:i + 1] if candidate.end >= row.end - 300]
            if len(history) >= 2:
                windows[row.line] = row, history
                last = row.end
    return windows


def shares_marks(a, b):
    left, right = a.clicks, b.clicks
    j = 0
    hits = 0
    for click in left:
        while j < len(right) and right[j] < click - 0.001:
            j += 1
        if j < len(right) and abs(click - right[j]) <= 0.001:
            hits += 1
            j += 1
    return hits >= 2


def translated(a, b):
    """Return classification and median lag of the tightest fit."""
    if min(len(a), len(b)) < 4 or abs(len(a) - len(b)) > 1:
        return 0, None
    if len(a) == len(b):
        alternatives = [(a, b)]
    elif len(a) > len(b):
        alternatives = [(a[:i] + a[i + 1:], b) for i in range(len(a))]
    else:
        alternatives = [(a, b[:i] + b[i + 1:]) for i in range(len(b))]
    fits = []
    for deletion, (left, right) in enumerate(alternatives):
        lags = [y - x for x, y in zip(left, right)]
        if min(lags) > 0.001 and max(lags) - min(lags) <= 0.003:
            fits.append((max(lags) - min(lags), deletion, median(lags)))
    if not fits:
        return 0, None
    return (1 if len(a) == len(b) else 2), min(fits)[2]


def reciprocal_links(codas):
    by_date = defaultdict(lambda: defaultdict(list))
    for tag, rows in codas.items():
        for row in rows:
            if len(row.gaps) >= 4:
                by_date[row.date][tag].append(row)
    linked = {}
    for by_tag in by_date.values():
        for a, b in combinations(sorted(by_tag), 2):
            candidates_a = defaultdict(list)
            candidates_b = defaultdict(list)
            for x in by_tag[a]:
                for y in by_tag[b]:
                    if len(x.gaps) == len(y.gaps) and all(
                        abs(i - j) <= 0.002 for i, j in zip(x.gaps, y.gaps)
                    ):
                        candidates_a[x].append(y)
                        candidates_b[y].append(x)
            pairs = [
                (x, ys[0]) for x, ys in candidates_a.items()
                if len(ys) == 1 and len(candidates_b[ys[0]]) == 1
            ]
            linked[a, b] = pairs
            linked[b, a] = [(y, x) for x, y in pairs]
    return linked


def before_skip(row):
    return row.end < SKIP.get(row.tag, float("inf"))


def offset_supported(row, donor, pairs, tested):
    if not row.rec or not donor.rec or not before_skip(row) or not before_skip(donor):
        return False
    refs = [
        (x.start, y.start - x.start)
        for x, y in pairs if x not in tested and y not in tested
        and x.rec == row.rec and y.rec == donor.rec and before_skip(x) and before_skip(y)
        and 0 < abs(row.start - x.start) <= 120
    ]
    if not refs or not min(t for t, _ in refs) < row.start < max(t for t, _ in refs):
        return False
    low, high = min(v for _, v in refs), max(v for _, v in refs)
    return high - low <= 0.10 and low - 0.10 <= donor.start - row.start <= high + 0.10


def credit_status(a, b, linked, codas):
    donors = [tag for tag, rows in codas.items() if tag != a.tag and rows[0].date == a.date]
    if len(donors) < 2:
        return "fewer_than_two_tags"
    fits = {a: set(), b: set()}
    any_links = set()
    any_clock = set()
    for donor_tag in donors:
        pairs = linked.get((a.tag, donor_tag), [])
        tested = {a, b}
        tested.update(y for x, y in pairs if x in (a, b))
        for x, y in pairs:
            if x not in fits:
                continue
            any_links.add(x)
            if offset_supported(x, y, pairs, tested):
                any_clock.add(x)
                if y.focal == "1.0" and y.end < RELEASE.get(y.tag, float("inf")) - 30:
                    fits[x].add(y.tag)
    if any(len(tags) > 1 for tags in fits.values()) or fits[a] & fits[b]:
        return "credit_conflict"
    if fits[a] and fits[b]:
        return "two_focal"
    if len(any_links) < 2:
        return "no_unique_link"
    if len(any_clock) < 2:
        return "no_local_clock"
    return "no_separate_focal_credit"


def timing(a, b):
    reverse = tuple(b.start + sum(b.gaps[::-1][:i]) for i in range(len(b.gaps) + 1))
    copy, lag = translated(a.clicks, b.clicks)
    return {
        "different_rec": not a.rec or a.rec != b.rec,
        "shared_marks": bool(a.rec and a.rec == b.rec and shares_marks(a, b)),
        "whole_416": len(a.gaps) == len(b.gaps) and all(
            abs(x - y) <= 0.002 + 1e-9 for x, y in zip(a.gaps, b.gaps)
        ),
        "copy": copy,
        "median_lag_s": lag,
        "decoy": translated(a.clicks, reverse)[0],
    }


def audit(codas, anchors):
    windows = get_windows(codas)
    links = reciprocal_links(codas)
    pairs = {}
    anchor_rows = []
    for anchor in anchors:
        line = int(anchor["anchor_line"])
        target, history = windows[line]
        witnesses = [
            tuple(sorted((a, b), key=lambda row: (row.start, row.line)))
            for a, b in combinations(history, 2)
            if a.start < b.end and b.start < a.end and abs(a.ipi - b.ipi) > TOL
        ]
        want = (anchor["tag"], anchor["date"], int(anchor["n_nw"]), bool(int(anchor["o_overlap"])))
        have = (target.tag, target.date, len(history), bool(witnesses))
        if have != want or round(target.end, 3) != float(anchor["t0"]):
            raise ValueError(f"anchor mismatch at source row {line}: {have} != {want}")
        kept = kept_whole_only = credited = 0
        details = []
        for a, b in witnesses:
            pair = (a.line, b.line)
            if pair not in pairs:
                pairs[pair] = timing(a, b) | {"date": target.date, "credit": credit_status(a, b, links, codas)}
            result = pairs[pair]
            wearer_conflict = any(
                other.focal == "1.0" and other.gaps and other.end <= target.end
                and any(row.rec and row.rec == other.rec and shares_marks(row, other)
                        for row in (a, b))
                for other in codas[target.tag]
            )
            compatible = not (result["different_rec"] or result["shared_marks"] or wearer_conflict)
            kept_whole_only += compatible and result["copy"] != 1
            survives = compatible and not result["copy"]
            kept += survives
            credited += survives and result["credit"] == "two_focal"
            details.append([a.line, b.line, wearer_conflict])
        anchor_rows.append({**anchor, "witnesses": details, "kept": kept,
                            "kept_whole_only": kept_whole_only, "credited": credited})
    return anchor_rows, pairs


def report(label, anchors, pairs):
    ids = {tuple(witness[:2]) for anchor in anchors for witness in anchor["witnesses"]}
    dated_pairs = [pairs[pair] for pair in sorted(ids)]
    positives = [anchor for anchor in anchors if anchor["witnesses"]]
    print(label, "anchors", len(anchors), "positive", len(positives), "pairs", len(ids),
          "survive", sum(a["kept"] > 0 for a in positives),
          "survive_without_partial", sum(a["kept_whole_only"] > 0 for a in positives),
          "double_focal", sum(a["credited"] > 0 for a in positives))
    count = Counter((pair["copy"], pair["decoy"]) for pair in dated_pairs)
    print("  copy/decoy (0 neither, 1 full, 2 partial):", sorted(count.items()))
    print("  flags (whole #416, cross-REC, shared marks, wearer shared anchors):",
          *(sum(p[key] for p in dated_pairs) for key in ("whole_416", "different_rec", "shared_marks")),
          sum(any(w[2] for w in a["witnesses"]) for a in positives))
    print("  credit:", sorted(Counter(p["credit"] for p in dated_pairs).items()))
    by_date = Counter(a["date"] for a in positives)
    if by_date:
        dominant = min(by_date, key=lambda day: (-by_date[day], day))
        print("  date profile (date: positive, surviving, pairs):", [
            (date, by_date[date], sum(a["date"] == date and a["kept"] > 0 for a in positives),
             sum(p["date"] == date for p in dated_pairs)) for date in sorted(by_date)
        ])
        print("  dominant:", dominant)
        for name, rows, keep in (
            ("anchor survival", positives, lambda a: a["kept"] > 0),
            ("pair delay-compatible", dated_pairs, lambda p: p["copy"] > 0),
        ):
            rates = [
                sum(keep(row) for row in rows if row["date"] != day)
                / sum(row["date"] != day for row in rows)
                for day in by_date if any(row["date"] != day for row in rows)
            ]
            if rates:
                print(f"  {name} omit-date range {min(rates):.6f}–{max(rates):.6f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--s19a", required=True, type=Path)
    parser.add_argument("--check-input", type=Path, help="optional private locator output for independent check")
    args = parser.parse_args()
    anchors, pairs = audit(load_codas(args.s19a), load_anchors())
    shallow = [a for a in anchors if a["shallow"] == "1"]
    report("shallow", shallow, pairs)
    report("all depths", anchors, pairs)
    report("shallow, not descending", [a for a in shallow if a["not_descending"] == "1"], pairs)
    report("shallow, excluding clock skips", [a for a in shallow if a["post_skip"] == "0"], pairs)
    locators = [
        {"rows": pair, **result} for pair, result in sorted(pairs.items())
        if result["copy"] or result["decoy"] or result["different_rec"] or result["shared_marks"]
        or result["credit"] in ("two_focal", "credit_conflict")
    ]
    print("acoustic exceptions:", locators)
    print("wearer mark conflict anchors:", [
        (a["anchor_line"], [w[:2] for w in a["witnesses"] if w[2]])
        for a in anchors if any(w[2] for w in a["witnesses"])
    ])
    if args.check_input:
        args.check_input.write_text(json.dumps({
            "anchors": anchors,
            "pairs": [{"rows": pair, **p} for pair, p in sorted(pairs.items())],
        }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
