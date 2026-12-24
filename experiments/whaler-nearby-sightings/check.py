"""Independent S1834W replay of coverage, matches and equal-voyage score."""
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import asin, cos, radians, sin, sqrt
from pathlib import Path
from sys import argv
from xml.parsers import expat
from zipfile import ZipFile
import json


def table(zipped, name):
    """Read XLSX value and text elements with a streaming Expat handler."""
    parser = expat.ParserCreate()
    output, values, text = [], {}, None
    address, cell_type = None, None

    def start(tag, attrs):
        nonlocal address, cell_type, text, values
        if tag in {"row", "si"}:
            values = {}
        if tag == "c":
            address, cell_type = attrs["r"].rstrip("0123456789"), attrs.get("t")
        if tag in {"v", "t"}:
            text = ""

    def characters(s):
        nonlocal text
        if text is not None:
            text += s

    def end(tag):
        nonlocal text
        if tag == "v":
            values[address] = (cell_type, text)
        if tag == "t":
            values[None] = values.get(None, "") + text
        if tag in {"v", "t"}:
            text = None
        if tag in {"row", "si"}:
            output.append(values)

    parser.StartElementHandler, parser.CharacterDataHandler, parser.EndElementHandler = start, characters, end
    with zipped.open("xl/" + name) as f:
        parser.ParseFile(f)
    return output


def km(a, b):
    lat, other = map(radians, (a[3], b[3]))
    hav = sin((lat - other) / 2) ** 2 + cos(lat) * cos(other) * sin(radians(a[4] - b[4]) / 2) ** 2
    return 12734 * asin(sqrt(min(hav, 1)))


def replay(path):
    digest = sha256(Path(path).read_bytes()).hexdigest()
    if digest != "a7b23351d555c43bb43b784a42fae5785cdd9696beffc4633408d1cd891a2d70":
        raise ValueError("unregistered workbook")
    with ZipFile(path) as archive:
        strings = [entry.get(None, "") for entry in table(archive, "sharedStrings.xml")]
        source = table(archive, "worksheets/sheet1.xml")[1:]
    segments, status = defaultdict(lambda: defaultdict(list)), defaultdict(Counter)
    for row in source:
        vals = {k: strings[int(n)] if typ == "s" else n for k, (typ, n) in row.items()}
        segment = vals["B"]
        status[segment.split(":")[0]][vals["I"]] += 1
        day = Fraction(vals["H"])
        if day.denominator == 1:
            segments[segment][int(day)].append(vals)
    excluded = {v for v, n in status.items() if n.total() - n["NoEnc"] >= 10 and n["Strike"] == 0}
    day_counts = Counter((seg.split(":")[0], day) for seg, rr in segments.items() for day in rr)
    dates, views, targets = defaultdict(dict), defaultdict(dict), []
    for seg, rr in segments.items():
        v = seg.split(":")[0]
        for t, rows in rr.items():
            first = rows[0]
            if day_counts[v, t] > 1 or (len(rows) == 1 and t - 1 not in rr and t + 1 not in rr):
                continue
            lat, lon = float(first["C"]), float(first["D"])
            if (first["M"] != "Unspecified" or first["N"] not in {"CoML", "Maury"}
                    or not (10 < lat < 50 and -180 <= lon <= 180)):
                continue
            sperm = {r["I"] for r in rows if r.get("J") == "Sperm"}
            d = (t, v, seg, lat, lon, first["N"], int(bool(sperm & {"Sight", "Strike"})), "Strike" in sperm)
            dates[t][v] = d
            views[v][t] = d
            if d[6] and v not in excluded:
                targets.append(d)

    options = {}
    for v, logs in views.items():
        for t, left in logs.items():
            for k in range(1, 8):
                right = logs.get(t + 2 * k)
                if not right or left[2] != right[2] or left[5] != right[5]:
                    continue
                options.setdefault(t + k, []).append((k, left, right))

    potential = []
    for event in targets:
        t, v = event[:2]
        for k, left, right in options.get(t, []):
            if v == left[1]:
                continue
            a, b = km(event, left), km(event, right)
            if max(a, b) <= 250 and abs(a - b) <= 100:
                potential.append(((k, a + b, abs(a - b), t, v, left[1]), event, left, right))
    used_events, used_days = set(), set()
    allocated = defaultdict(list)
    n_allocated = 0
    for rank, event, left, right in sorted(potential):
        endpoints = {left[:2], right[:2]}
        if event[:2] in used_events or not used_days.isdisjoint(endpoints):
            continue
        allocated[event[2], event[5], left[5]].append((event, left, right, rank[0]))
        used_events.add(event[:2])
        used_days.update(endpoints)
        n_allocated += 1

    candidates = []
    for collection in allocated.values():
        for a, b in combinations(collection, 2):
            if a[0][7] == b[0][7]:
                continue
            s, c = (a, b) if a[0][7] else (b, a)
            gap, spatial, offset = abs(s[0][0] - c[0][0]), km(s[0], c[0]), abs(s[3] - c[3])
            if gap <= 30 and spatial <= 250 and offset <= 2:
                candidates.append(((gap, spatial, offset, s[0][0], c[0][0], s[0][1]), s, c))
    used, year_set, per_voyage, dist = set(), set(), defaultdict(list), Counter()
    receiver_set = set()
    raw = [0, 0, 0, 0]
    for _, s, c in sorted(candidates):
        event_ids = {s[0][:2], c[0][:2]}
        if not used.isdisjoint(event_ids):
            continue
        used.update(event_ids)
        year_set.add(date.fromordinal(date(1599, 12, 31).toordinal() + s[0][0]).year)
        receiver_set.update((s[1][1], c[1][1]))
        counts = [s[1][6], s[2][6], c[1][6], c[2][6]]
        raw = [a + b for a, b in zip(counts, raw)]
        d = counts[1] - counts[0] - counts[3] + counts[2]
        dist[d] += 1
        per_voyage[s[0][1]].append(d)
    means = [Fraction(sum(ds), len(ds)) for ds in per_voyage.values()]
    return {
        "covered days": sum(map(len, dates.values())), "sightings-only voyages": len(excluded),
        "eligible focal sightings": len(targets), "candidate windows": len(potential),
        "candidate focal days": len({event[:2] for _, event, _, _ in potential}),
        "assigned focal windows": n_allocated,
        "matches": len(used) // 2, "voyages": len(means), "receiver voyages": len(receiver_set),
        "years": len(year_set), "strike before/after reports": raw[:2],
        "control before/after reports": raw[2:], "pair contrast counts": {str(i): dist[i] for i in range(-2, 3)},
        "score": float(sum(means) / len(means)) if means else None,
    }


if __name__ == "__main__":
    result = replay(argv[1])
    if len(argv) == 3:
        report = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
        reference = report["coverage"] | report["primary"]
        for key, value in result.items():
            if key == "score" and value is not None:
                assert abs(value - reference[key]) <= 1e-12, key
            else:
                assert value == reference[key], (key, value, reference[key])
    print(json.dumps(result, indent=2, sort_keys=True))
