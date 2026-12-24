"""Read raw spreadsheet XML and use the published #1766 programs as comparators."""

import csv
import io
import re
import runpy
import sys
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recount as c


def xml(root):
    with ZipFile(root / "Shane_Annotations.xlsx") as z:
        table = [
            "".join(x.itertext()) for x in ET.fromstring(z.read("xl/sharedStrings.xml"))
        ]
        for _, row in ET.iterparse(z.open("xl/worksheets/sheet1.xml")):
            if not row.tag.endswith("}row"):
                continue
            cells = {}
            for cell in row:
                raw = cell.findtext("{*}v")
                if not raw:
                    continue
                cells[cell.attrib["r"].rstrip("0123456789")] = (
                    table[int(raw)] if cell.get("t") == "s" else raw
                )
            if row.get("r") == "1":
                fields = cells
            elif "A" in cells and "BE" in cells:
                yield (
                    int(row.get("r")),
                    {name: cells.get(k) for k, name in fields.items()},
                )
            row.clear()


def ipis(slots):
    def number(s):
        if not s or s.lower().lstrip("+-") in ("inf", "infinity", "nan"):
            return None
        return Q(s)

    flags = set()
    absent = set()
    matches = unavailable = 0
    differences = []
    availability = []
    for i, h, field, left, right in slots:
        x, y = number(left), number(right)
        k = int(field[3:])
        if x == 65535:
            flags.add((i, k))
        if right == "Inf":
            absent.add((i, k))
        measured = [v is not None and v > 0 and v != 65535 for v in (x, y)]
        if not any(measured):
            unavailable += 1
        elif not all(measured):
            availability.append((i, h, field, left, right))
        elif x != y:
            differences.append((abs(x - y), i, h, field, left, right))
        else:
            matches += 1
    print(
        f"XML IPI exact matches {matches} differences {len(differences)} "
        f"availability discrepancies {len(availability)} both unavailable {unavailable}"
    )
    if differences:
        gap, i, h, field, left, right = max(differences, key=lambda d: d[0])
        print(
            f"XML max abs difference ms {gap} "
            f"CSV row {i} book row {h} {field} {left} vs {right}"
        )
    if availability:
        i, h, field, left, right = availability[0]
        print("XML availability CSV row", i, "book row", h, field, left, "vs", right)
    return flags, absent


def workbook(root):
    sheet = list(xml(root))
    ix = {(r["Tag"], r["codaNUM2018"]): (i, r) for i, r in sheet}
    assert len(ix) == len(sheet)
    ids = set()
    slots = []
    origins = []
    overflow = 0
    with (root / "retag.csv").open(encoding="utf-8-sig", newline="") as f:
        it = csv.reader(f)
        cols = next(it)
        for i, line in enumerate(it, 2):
            row = dict(zip(cols, line, strict=True))
            h, book = ix[row["Tag"], row["codaNUM2018"]]
            assert h not in ids
            ids.add(h)
            n = int(book["nClicks"])
            assert n == int(row["nClicks"]) and book["REC"] == row["REC"]
            if i in (3851, 3852):
                assert h == {3851: 3861, 3852: 3871}[i]
                origins.append(
                    sum(
                        Q(book[field])
                        for field in (
                            ["TsTo", "ICI1", "ICI2"] if i == 3851 else ["TsTo", "ICI1"]
                        )
                    )
                )
            for k in range(1, n + 1):
                fld = f"IPI{k}"
                if fld not in cols or fld not in book:
                    overflow += 1
                    continue
                slots.append((i, h, fld, row[fld], book[fld]))
    flags, absent = ipis(slots)
    assert flags == absent and len(origins) == 2
    delta = (origins[0] - origins[1]) * 1000000
    assert delta == Q(357, 10)
    print(
        "XML matched rows, slots, absent, beyond header, missing rows",
        len(ids),
        len(slots),
        len(flags),
        overflow,
        len({i for i, _ in flags}),
    )
    print(
        "XML A3-B2 us",
        delta,
        "both target rows all Inf",
        all((i, k) in flags for i in (3851, 3852) for k in range(1, 6)),
    )


def call(fn, *args):
    out = io.StringIO()
    with redirect_stdout(out):
        fn(*args)
    return out.getvalue().splitlines()


def reference(root):
    p = HERE.parent / "click-bend"
    for name, h in [
        ("bend", "8e2eec25dcae1f2bce91533d7865af90308c66c19c4b0374c5b3c575b1668faa"),
        ("views", "9f2faffb38d3e896360caeefc03db877708594258447884667f97139fdf3bd22"),
        (
            "fingerprint",
            "923fd8516073e54dee424c99c60acded6c5309d466b963c1c174787428a060f1",
        ),
    ]:
        assert sha256((p / (name + ".py")).read_bytes()).hexdigest() == h
    v = runpy.run_path(str(p / "views.py"))
    f = v["f"]
    rows, panels, clips, _ = f["raw"](root)
    old = (p / "views.txt").read_text().splitlines()
    print("crosswalk sensors", sorted({rows[i]["Tag"] for i in clips}), len(clips))
    for legacy in (True, False):
        d = {
            i: {
                k: (
                    ""
                    if not legacy and k.startswith("IPI") and float(s or 0) == 65535
                    else s
                )
                for k, s in row.items()
            }
            for i, row in rows.items()
        }
        bands, cases, trials, totals = c.count(rows, legacy, False)
        for name, part in panels.items():
            lines = call(f["fingerprint"], list(f["nearby"](part)), d)
            if legacy:
                assert ("S19A " + name + "\n" + "\n".join(lines) + "\n") in (
                    p / "fingerprint.txt"
                ).read_text()
            for (lo, hi), ln in zip(
                [(0, 10), (10, 100), (100, 1000), (1000, 2000), (2000, 10000)],
                lines[1:],
                strict=True,
            ):
                assert tuple(map(float, ln.split())) == (lo, *bands[name, lo, hi])
        grouped = v["calls"](d)
        valid = {
            tag: [x for x in calls if v["complete"](x, d)]
            for tag, calls in grouped.items()
        }
        observed = {}
        for group, codes in c.GROUPS.items():
            selected = []
            n = 0
            for tag in ["sw" + code for code in codes.split()]:
                pairs = list(v["cases"](grouped[tag], d))
                selected.extend(pairs)
                for tag2 in sorted(valid):
                    if tag == tag2 or tag[:5] != tag2[:5]:
                        continue
                    for e in pairs:
                        n += 1
                        u, b, k, l = e
                        out = v["trial"](e, valid[tag], valid[tag2], d)
                        if legacy:
                            assert f"{tag} {tag2} {u.i} {b.i} {k} {l} {out}" in old
                        if out.startswith("link="):
                            m = re.search(r"link=(\d+),(\d+) guards=(\d+)", out)
                            val = (
                                "link",
                                *map(int, m.groups()),
                                out.endswith("split=True"),
                            )
                        else:
                            count = int(out.split("=")[1])
                            val = ("ambiguous" if count else "unmatched", count)
                        observed[tag, tag2, u.i, b.i, k - 1, l - 1] = val
            assert (
                len(selected) == len(cases[group])
                and {(x.i, y.i, k - 1, l - 1) for x, y, k, l in selected}
                == cases[group]
            )
            eq, expected, only = map(
                sum, zip(*(v["agreement"](e, d) for e in selected))
            )
            sizes = (len(selected), eq, round(expected, 5), only, n)
            assert sizes == totals[group]
            if legacy:
                assert (
                    f"{group} total {len(selected)} {eq} {round(expected, 5)} {only} attempts {n}"
                    in old
                )
        assert observed == trials
        print(
            "legacy" if legacy else "corrected",
            "10 bands match; disjoint, equal, exclusive, attempts, links, splits",
            sum(len(g) for g in cases.values()),
            sum(vv[1] for vv in totals.values()),
            sum(vv[3] for vv in totals.values()),
            len(observed),
            sum(s[0] == "link" for s in observed.values()),
            sum(s[0] == "link" and s[-1] for s in observed.values()),
        )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    c.a.verify(root)
    workbook(root)
    reference(root)
