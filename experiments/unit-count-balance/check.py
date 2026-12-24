"""Check the scorer using worksheet XML and separate two-recording expectations."""

from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, permutations, product
from math import isclose
from pathlib import Path
import json
import re
from statistics import mean
from subprocess import check_output
import sys
from xml.etree import ElementTree as ET
from zipfile import ZipFile

DIGEST = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def workbook_rows(path):
    # The checksum pins FULL to sheet2 and its shared-string table.
    with ZipFile(path) as book:
        strings = ["".join(text.text or "" for text in item.iter(NS + "t"))
                   for item in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        with book.open("xl/worksheets/sheet2.xml") as sheet:
            for _, row in ET.iterparse(sheet, events=("end",)):
                if row.tag != NS + "row":
                    continue
                values = {}
                for cell in row:
                    content = cell.findtext(NS + "v")
                    if content is not None:
                        column = cell.attrib["r"].rstrip("0123456789")
                        values[column] = strings[int(content)] if cell.get("t") == "s" else content
                yield values
                row.clear()


def integer(value):
    try:
        number = F(value)
    except (ValueError, ZeroDivisionError):
        return None
    return number.numerator if number.denominator == 1 else None


def get_panels(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S28V workbook checksum mismatch")
    raw = iter(workbook_rows(path))
    headers = {name: col for col, name in next(raw).items()}
    labels = defaultdict(set)
    places = defaultdict(set)
    recordings = defaultdict(set)
    rows = defaultdict(list)
    audit = Counter()
    for row in raw:
        audit["workbook_rows"] += 1
        def read(key):
            return row.get(headers[key], "").strip()
        try:
            day = date(*(integer(read(key)) for key in ("Year", "Month", "Day")))
        except (TypeError, ValueError):
            audit["invalid_dates"] += 1
            continue
        rec = read("REC")
        if rec:
            recordings[rec].add(day)
        if day.year != 2010:
            continue
        audit["2010_rows"] += 1
        unit, place = read("FVUnit"), read("LocName")
        labels[day].add(unit)
        places[day].add(place)
        if place == "DOM":
            rows[day].append((rec, integer(read("NumClicks"))))

    audit["2010_dates"] = len(labels)
    audit["cross_date_rec_labels"] = sum(len(days) > 1 for days in recordings.values())
    blocks = defaultdict(list)
    last = {}
    for day in sorted(labels):
        if "DOM" not in places[day]:
            audit["dates_no_dom"] += 1
            continue
        if len(labels[day]) != 1 or not re.fullmatch("[A-Z]", unit := next(iter(labels[day]))):
            audit["dates_ambiguous_unit"] += 1
            continue
        if unit not in last or (day - last[unit]).days > 3:
            blocks[unit].append([])
        last[unit] = day
        counts = defaultdict(Counter)
        for rec, clicks in rows[day]:
            audit["eligible_dom_rows"] += 1
            if len(recordings[rec]) != 1:
                audit["rows_invalid_rec"] += 1
            elif clicks not in range(2, 12):
                audit["rows_invalid_count"] += 1
            else:
                counts[rec][clicks] += 1
        vectors = [tuple(hist[k] for k in range(2, 12))
                   for hist in counts.values() if sum(hist.values()) >= 10]
        audit["recordings_below_10"] += len(counts) - len(vectors)
        if len(vectors) >= 2:
            blocks[unit][-1].append((day, vectors))
        else:
            audit["dates_below_two_recordings"] += 1
    coverage, panels = {}, {}
    for unit, groups in sorted(blocks.items()):
        dates = [group[0] for group in groups if group]
        coverage[unit] = [len(groups), len(dates)]
        if len(dates) >= 2:
            panels[unit] = dates[0], dates[-1]
    return audit, coverage, panels


def draw_moments(counts):
    total = sum(counts)
    probabilities = [F(n, total) for n in counts]
    # Squaring a frequency counts ordered pairs of positions, including diagonal pairs.
    squares = [F(n, 10 * total) + F(9 * n * (n - 1), 10 * total * (total - 1))
               for n in counts]
    return probabilities, squares


def recording_pair_moments(recs):
    for (p, p2), (q, q2) in combinations(map(draw_moments, recs), 2):
        mu = [(x + y) / 2 for x, y in zip(p, q)]
        squares = [(xx + yy + 2 * x * y) / 4 for x, y, xx, yy in zip(p, q, p2, q2)]
        yield mu, squares


def distance(a, b):
    return mean(sum(xx + yy - 2 * x * y for x, y, xx, yy in zip(p, q, p2, q2))
                for (p, p2), (q, q2) in product(recording_pair_moments(a), recording_pair_moments(b)))


def pooled_distance(a, b):
    counts_a, counts_b = [list(map(sum, zip(*recs))) for recs in (a, b)]
    return sum((F(x, sum(counts_a)) - F(y, sum(counts_b))) ** 2
               for x, y in zip(counts_a, counts_b))


def assignments(indices, matrix, gap):
    obs = mean(matrix[i][i] for i in indices)
    observed_gap = sum(gap[i][i] for i in indices)
    rows = []
    for perm in permutations(indices):
        rows.append((mean(matrix[i][j] for i, j in zip(indices, perm)),
                     sum(gap[i][j] for i, j in zip(indices, perm))))
    nearest_gap = min(g for _, g in rows)
    nearest = [d for d, g in rows if g == nearest_gap]
    calendar = [d for d, g in rows if g <= observed_gap]
    scores = sorted(d for d, _ in rows)
    n = len(scores)
    expected = mean(scores)
    return {
        "observed": obs,
        "mean": expected,
        "reduction": (expected - obs) / expected if expected else 0,
        "range": [scores[0], scores[-1]],
        "central_95": [scores[(n * p - 1) // 40] for p in (1, 39)],
        "unrestricted_tail": [sum(d <= obs for d in scores), n],
        "calendar_tail": [sum(d <= obs for d in calendar), len(calendar)],
        "observed_gap": observed_gap,
        "minimum_gap": nearest_gap,
        "minimum_gap_mean": mean(nearest),
        "minimum_gap_count": len(nearest),
    }


def compare(expected, reported, label=""):
    if isinstance(expected, dict):
        assert expected.keys() == reported.keys(), (label, sorted(expected), sorted(reported))
        for key in expected:
            compare(expected[key], reported[key], f"{label}.{key}")
    elif isinstance(expected, list):
        assert len(expected) == len(reported), label
        for i, (left, right) in enumerate(zip(expected, reported)):
            compare(left, right, f"{label}[{i}]")
    elif isinstance(expected, F):
        assert isclose(expected, reported, rel_tol=0, abs_tol=1e-12), (label, expected, reported)
    else:
        assert expected == reported, (label, expected, reported)


def main(path):
    audit, coverage, panels = get_panels(path)
    result = json.loads(check_output([
        sys.executable, "-I", "-X", "utf8", str(Path(__file__).with_name("run.py")), str(path),
    ], encoding="utf-8"))
    compare(audit, result["audit"], "audit")
    compare(coverage, result["blocks_by_unit"], "coverage")
    units = list(panels)
    if len(units) < 5:
        assert result["verdict"] == "insufficient coverage"
        print("Verified insufficient coverage")
        return
    compare(units, result["units"], "units")
    compare({
        unit: [[day.isoformat(), len(recs), sum(map(sum, recs))] for day, recs in panels[unit]]
        for unit in units
    }, result["panels"], "panels")

    early, late = zip(*(panels[unit] for unit in units))
    gaps = [[abs((a - b).days) for b, _ in late] for a, _ in early]
    indices = tuple(range(len(units)))
    omissions = {}
    for tag, formula in [("balanced", distance), ("pooled", pooled_distance)]:
        matrix = [[formula(a, b) for _, b in late] for _, a in early]
        compare(matrix, result[tag + "_distances"], tag + " distance matrix")
        stats = assignments(indices, matrix, gaps)
        compare(stats, result[tag], tag)
        leave_one_out = {}
        for i, unit in enumerate(units):
            current = assignments(tuple(j for j in indices if i != j), matrix, gaps)
            compare(current, result["omit"][unit][tag], f"{tag} without {unit}")
            leave_one_out[unit] = current
        if tag == "balanced":
            gates = {
                "reduction": stats["reduction"] >= F(1, 10),
                "unrestricted_tail": F(*stats["unrestricted_tail"]) <= F(1, 20),
                "calendar_tail": F(*stats["calendar_tail"]) <= F(1, 20),
                "omissions": all(record["reduction"] > 0 for record in leave_one_out.values()),
            }
            compare(gates, result["gates"], "decision gates")
            assert result["verdict"] == ("passes" if all(gates.values()) else "does not pass")

    print(f"Verified {len(units)} units, {2 * len(units)} encounter dates, "
          f"{2 * len(units)**2} distances, reassignment summaries and decision gates.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
