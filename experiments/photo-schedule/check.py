"""Independently reconstruct the primary counts from XLSX XML without openpyxl."""

from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
from zipfile import ZipFile

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PIN = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
EXCEL_EPOCH = datetime(1899, 12, 30)


def parse_cells(path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise SystemExit("Input SHA-256 differs from the registration")
    with ZipFile(path) as workbook:
        nodes = ElementTree.fromstring(workbook.read("xl/sharedStrings.xml"))
        strings = ["".join(node.itertext()) for node in nodes]
        with workbook.open("xl/worksheets/sheet1.xml") as sheet:
            for _, element in ElementTree.iterparse(sheet, events=("end",)):
                if element.tag != NS + "row" or element.get("r") == "1":
                    continue
                values = {}
                for cell in element.findall(NS + "c"):
                    value = cell.findtext(NS + "v")
                    if value is None:
                        continue
                    col = re.match(r"[A-Z]+", cell.get("r")).group()
                    values[col] = strings[int(value)] if cell.get("t") == "s" else (
                        int(value) if re.fullmatch(r"-?[0-9]+", value) else float(value))
                yield values
                element.clear()


def excel_time(value):
    days, fraction = divmod(value, 1)
    return EXCEL_EPOCH + timedelta(days=days, milliseconds=round(fraction * 86_400_000))


def records(path):
    groups = defaultdict(lambda: defaultdict(list))
    for values in parse_cells(path):
        photo_time = excel_time(values["A"])
        hms = photo_time.timetuple()[:6]
        if hms != tuple(values.get(column) for column in "KLMOPQ"):
            continue
        if photo_time.time() != excel_time(values["R"]).time():
            continue
        key = photo_time.date(), values.get("B"), values.get("C"), values.get("T")
        if key[1] in {None, ""} or key[2] in {None, ""} or key[3] not in {"AU", "DAL"}:
            continue
        identity, part, quality = (values.get(column) for column in "U H J".split())
        if not isinstance(identity, int) or identity < 1 or identity == 9999:
            continue
        if part in {"", None, "BLANK", "NOPIC", "NNF"} or str(quality) not in tuple(map(str, range(7))):
            continue
        groups[key][photo_time].append((identity, part, str(quality)))
    for key, by_time in groups.items():
        yield key, sorted((stamp, *row[0]) for stamp, row in by_time.items() if len(row) == 1)


def score(path):
    clock = set()
    windows = 0
    per_day = defaultdict(list)
    four_cells = Counter()
    for key, shots in records(path):
        for index, (start, focal_id, _, _) in enumerate(shots):
            stop = start + timedelta(seconds=30)
            early = [row for row in shots[index + 1:] if row[0] < stop]
            if not early:
                continue
            control = early[0]
            same_category = [row for row in early[1:] if row[2:] == control[2:]]
            if same_category:
                test = same_category[-1]
                break
        else:
            continue
        windows += 1
        late = [row for row in shots if stop <= row[0] < stop + timedelta(minutes=3)]
        close_triples = [(left, middle, right) for left, middle, right in combinations(late, 3)
                         if right[0] <= left[0] + timedelta(minutes=1)]
        if close_triples:
            clock.add(key)
        verified = {middle[1] for left, middle, right in close_triples
                    if left[1] == right[1] == focal_id and middle[1] != focal_id}
        if verified:
            four_cells.update((identity == control[1], identity == test[1]) for identity in verified)
            per_day[key[0]].append((Fraction(int(control[1] in verified), len(verified)),
                                    Fraction(int(test[1] in verified), len(verified))))
    print("early", windows, "late timing", len(clock), "timing dates", len({key[0] for key in clock}))
    cells = [four_cells[cell] for cell in ((False, False), (True, False), (False, True), (True, True))]
    print("four cells", cells)
    print("keys", sum(map(len, per_day.values())), "dates", len(per_day),
          "years", len({day.year for day in per_day}))
    if per_day:
        totals = [sum(sum(values) / len(values) for values in (list(zip(*scores))[i]
                  for scores in per_day.values())) / len(per_day) for i in range(2)]
        print("burst, spaced and difference", *(str(value) for value in (*totals, totals[1] - totals[0])))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -I experiments/photo-schedule/check.py PATH_TO_PINNED_XLSX")
    score(Path(sys.argv[1]))
