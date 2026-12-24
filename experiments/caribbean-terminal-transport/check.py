"Independently rebuild the primary contrast with worksheet XML and rational means."
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from pathlib import Path
from statistics import mean
from xml.etree import ElementTree
from zipfile import ZipFile


def checked(filename, checksum):
    path = Path(filename)
    if hashlib.sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError("Unexpected source version")
    return path


def canonical(code):
    return str(code).strip().upper()


def vector(records, names):
    try:
        out = tuple(round(Fraction(records[name]) * 10_000_000) for name in names)
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return ()
    return out if min(out) > 0 else ()


def old_entries(path):
    candidates = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        for item in csv.DictReader(file):
            if item["nClicks"].strip() != "5":
                continue
            try:
                d, m, y = map(int, re.split(r"[-/]", item["Date"]))
                day = date(y, m, d)
            except ValueError:
                continue
            if 2005 <= y <= 2016:
                icis = vector(item, ("ICI1", "ICI2", "ICI3", "ICI4"))
                if icis:
                    candidates.append((day, icis, canonical(item["Unit"]), item["Clan"].strip()))
    repeated = Counter((day, icis) for day, icis, _, _ in candidates)
    groups = defaultdict(list)
    for day, icis, unit, clan in candidates:
        if clan == "EC1" and unit not in {"", "UNK", "UNKNOWN", "NA"} and repeated[day, icis] == 1:
            groups[unit, day].append(icis)
    return {key: tuples for key, tuples in groups.items() if len(tuples) >= 5}


def read_xml(path):
    with ZipFile(path) as book:
        strings = [
            "".join(cell.itertext())
            for cell in ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        with book.open("xl/worksheets/sheet2.xml") as sheet:
            for _, row in ElementTree.iterparse(sheet, events=("end",)):
                if not row.tag.endswith("}row"):
                    continue
                values = {}
                for cell in row:
                    col = cell.attrib["r"].rstrip("0123456789")
                    value = cell.findtext("{*}v")
                    if value is not None:
                        values[col] = strings[int(value)] if cell.get("t") == "s" else value
                if row.attrib["r"] == "1":
                    columns = {key: values.get(key) for key in "BFGHIJMOPQR"}
                    assert list(columns.values()) == [
                        "REC", "FVUnit", "Year", "Month", "Day", "LocName", "NumClicks",
                        "ICI1", "ICI2", "ICI3", "ICI4",
                    ]
                row.clear()
                if values.get("G") in {"2019", "2020"}:
                    yield values


def survey_entries(path):
    records = defaultdict(set)
    time_views = defaultdict(set)
    pool = []
    for item in read_xml(path):
        rec = item.get("B", "").strip()
        place = item.get("J", "").strip()
        unit = canonical(item.get("F", ""))
        raw_date = [item.get(column, "") for column in "GHI"]
        try:
            day = date(*map(int, raw_date))
        except ValueError:
            day = None
        embedded = re.search(r"(?<![0-9])[0-9]{8}_[0-9]+", rec)
        stamp = embedded[0] if embedded else ""
        records[rec].add((place, day, unit))
        time_views[stamp].add(rec)
        if item.get("M") == "5" and day:
            icis = vector(item, "OPQR")
            if icis:
                pool.append((place, day, unit, rec, stamp, icis))
    repeated = Counter((day, icis) for _, day, _, _, _, icis in pool)
    groups = defaultdict(list)
    for place, day, unit, rec, stamp, icis in pool:
        if (place not in {"DOM", "MAR", "SLU"} or unit in {"", "UNK", "UNKNOWN", "NA"}
                or len(records[rec]) != 1 or stamp.split("_")[0] != day.strftime("%Y%m%d")
                or len(time_views[stamp]) != 1 or repeated[day, icis] != 1):
            continue
        groups[place, day.year, unit, day, rec].append(icis)
    return {key: tuples for key, tuples in groups.items() if len(tuples) >= 5}


def proportions(codas):
    outcomes = Counter()
    for first, second, third, terminal in codas:
        opening = Fraction(min(first, second), third) > Fraction(7, 5)
        ending = terminal > first and terminal > second and terminal > third
        outcomes[opening, ending] += 1
    return tuple(Fraction(outcomes[a, b], len(codas)) for a in (False, True) for b in (False, True))


def fold(leaves, levels):
    for _ in range(levels):
        groups = defaultdict(list)
        for key, summary in leaves.items():
            groups[key[:-1]].append(summary)
        leaves = {key: tuple(map(mean, zip(*parts))) for key, parts in groups.items()}
    return leaves


def compute(csv_path, workbook_path):
    old = old_entries(csv_path)
    new = survey_entries(workbook_path)
    p, q, r, s = fold({key: proportions(gaps) for key, gaps in old.items()}, 2)[()]
    fit = q + s, q / (p + q), s / (r + s)
    sites = {}
    stats = fold({key: proportions(gaps) for key, gaps in new.items()}, 4)
    for (site,), (_, no_longest, has_prefix, both) in sorted(stats.items()):
        flag = has_prefix + both
        seen = no_longest + both
        adjusted = fit[1] * (1 - flag) + fit[2] * flag
        residual = seen - adjusted
        sites[site] = {"flag_share": flag, "observed": seen, "adjusted": adjusted,
                       "residual": residual, "gain": abs(seen - fit[0]) - abs(residual)}
    counts = {"S01": sum(map(len, old.values())), **{
        site: sum(len(codas) for key, codas in new.items() if key[0] == site) for site in sites
    }}
    return {
        "fit": list(map(float, fit)),
        "sites": {site: {key: float(value) for key, value in parts.items()}
                  for site, parts in sites.items()},
        "remote_gain": float(mean(sites[site]["gain"] for site in ("MAR", "SLU"))),
        "calls": counts,
    }


def main():
    csv_path = checked(sys.argv[1], "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    xlsx = checked(sys.argv[2], "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8")
    result = compute(csv_path, xlsx)
    if len(sys.argv) > 3:
        other = json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
        primary = other["primary"]
        for site, values in result["sites"].items():
            for key, value in values.items():
                assert math.isclose(value, primary["sites"][site][key], abs_tol=1e-12), (site, key)
        for i, value in enumerate(result["fit"]):
            assert math.isclose(value, primary["fit"][i], abs_tol=1e-12), i
        assert math.isclose(result["remote_gain"], primary["remote_gain"], abs_tol=1e-12)
        assert result["calls"] == {site: value["calls"] for site, value in other["sample"].items()}
        result["agreement"] = True
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
