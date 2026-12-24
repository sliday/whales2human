"""Independent T-1704 recount from the original CSV and workbooks.

Enumerate consecutive focal triples and search backwards for the cue. Compare
every retained locator and error to an independent run of score.py.
"""

import csv
import hashlib
import subprocess
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import pairwise
from pathlib import Path
from statistics import mean

import xlrd


def read_files(csv_path, folder):
    src = Path(__file__).resolve().parents[1]
    dates = {
        v[5:]: r["date"]
        for r in csv.DictReader((src.parent / "tools/encounters.csv").read_text().splitlines())
        for v in r["views"].split()
        if v.startswith("S19A:")
    }
    pinned = {
        s.split()[1]: s.split()[0]
        for s in (src / "inputs.sha256").read_text().splitlines()
        if " S19A/" in s or " S04/" in s
    }
    if len(pinned) != 28:
        raise ValueError("check manifest")
    for name, sha in pinned.items():
        if folder is None and name.startswith("S04/"):
            continue
        path = csv_path if name.startswith("S19A/") else folder / Path(name).name
        with path.open("rb") as binary:
            if hashlib.file_digest(binary, "sha256").hexdigest() != sha:
                raise ValueError(name)
        if path == csv_path:
            with path.open(encoding="utf-8-sig") as f:
                for i, r in enumerate(csv.DictReader(f), 2):
                    if not r["Focal"]:
                        continue
                    key = (dates[r["Tag"][2:]], r["Tag"], r["REC"])
                    n = int(float(r["nClicks"]))
                    t = [int(Decimal(r["TsTo"]).scaleb(6).to_integral_value())]
                    for j in range(1, min(n, 41)):
                        g = int(Decimal(r[f"ICI{j}"] or "0").scaleb(6).to_integral_value())
                        if g <= 0:
                            break
                        t.append(t[-1] + g)
                    yield key, i, int(float(r["Focal"])), n, t
        else:
            tag = path.stem[:6]
            date = "2018-05-20" if tag.startswith("sw140") else "2018-05-23"
            sheet = xlrd.open_workbook(str(path)).sheet_by_name("Sheet1")
            for i in range(1, sheet.nrows):
                if sheet.cell_value(i, 1) == "":
                    continue
                n = int(sheet.cell_value(i, 0))
                t = [
                    int(Decimal(str(z.value)).scaleb(6).to_integral_value())
                    for z in sheet.row_slice(i, 4, n + 4)
                ]
                yield (date, tag, path.stem), i + 1, int(sheet.cell_value(i, 1)), n, t


def selected(tag, rec):
    if tag == "sw140b":
        return int(rec.rsplit("_", 1)[1]) in {11, 12, 13, 14, 25}
    if tag == "sw143a":
        return int(rec.rsplit("_", 1)[1]) in {1, 2, 3, 4, 5, 6, 7, 9}
    early = {"sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a"}
    later = {"sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"}
    return tag in early or tag in later


def recount(files, choose=selected):
    records = defaultdict(dict)
    credits = defaultdict(list)
    for (date, tag, rec), i, role, n, t in files:
        key = date, tag, rec
        if role and len(t) == n:
            credits[date, n].append((tag, [y - x for x, y in pairwise(t)]))
        if choose(tag, rec):
            records[key][i] = role, n, t

    for key, rows in records.items():
        date, tag, rec = key
        start = {i: t[0] for i, (role, n, t) in rows.items()}
        count = Counter(start.values())
        times = sorted((v, i) for i, (_, _, t) in rows.items() for v in t)
        bad = set()
        for i, (role, n, t) in rows.items():
            gaps = [b - a for a, b in pairwise(t)]
            if (
                n != len(t)
                or n < 5
                or (
                    role
                    and any(
                        other != tag and max(abs(a - b) for a, b in zip(gaps, trial)) < 2000
                        for other, trial in credits[date, n]
                    )
                )
            ):
                bad.add(i)
            for u in t[:5]:
                lo = bisect_left(times, (u - 2000,))
                hi = bisect_left(times, (u + 2001,))
                if any(j != i for _, j in times[lo:hi]):
                    bad.add(i)

        ordered = sorted(rows, key=lambda i: (start[i], i))
        bs = [i for i in ordered if rows[i][0]]
        for q, p, x in zip(bs, bs[1:], bs[2:]):
            if start[x] - start[q] > 30_000_000:
                continue
            a = next(
                (i for i in reversed(ordered) if start[p] < start[i] < start[x] and not rows[i][0]),
                None,
            )
            ids = q, p, a, x
            if a is None or any(i in bad or count[start[i]] != 1 for i in ids):
                continue
            clicks = [rows[i][2] for i in ids]
            if (
                max(clicks[0][4], clicks[1][4]) >= start[x]
                or start[x] - clicks[2][4] < 100_000
                or clicks[3][4] - start[x] > 2_000_000
            ):
                continue
            # Reconstruct the complement from the two final gaps.
            u, v, h, y = [100 - 100 * (t[4] - t[2]) / (t[4] - t[0]) for t in clicks]
            yield (
                (*key, *ids),
                (u, v, h, y, abs(y - v), abs(y - v - (u - v) / 4), abs(y - v - (h - v) / 4)),
            )


def bound(dates):
    """Primary-panel check. In absolute loss each knot weighs |A-P| / date size."""
    points = []
    for d, rows in dates.items():
        if d < "2015-04":
            for _, p, a, x, *_ in rows:
                if a != p:
                    points.append(((x - p) / (a - p), abs(a - p) / len(rows)))
    alpha = 0
    half = sum(w for _, w in points) / 2
    for slope, weight in sorted(points):
        half -= weight
        if half <= 0:
            alpha = max(0, min(1, slope))
            break
    loss = mean(
        mean(abs(p + alpha * (a - p) - x) for _, p, a, x, *_ in rows)
        for d, rows in dates.items()
        if d < "2015-04"
    )
    print("primary weighted median and minimum error:", round(alpha, 9), round(loss, 9))


def main():
    cases = {}
    for key, values in recount(read_files(*map(Path, sys.argv[1:]))):
        if key in cases:
            raise ValueError(key)
        cases[key] = values
    primary = subprocess.check_output(
        [sys.executable, "-I", str(Path(__file__).with_name("score.py")), *sys.argv[1:], "--cases"],
        text=True,
    )
    observed = {}
    for line in primary.splitlines():
        if line.startswith("case "):
            s = line.split()
            if s[9] == "kept":
                k = (*s[1:4], *map(int, s[5:9]))
                if k in observed:
                    raise ValueError(k)
                observed[k] = tuple(map(float, s[11:]))
    if cases.keys() != observed.keys():
        raise ValueError(cases.keys() ^ observed.keys())
    for k, v in cases.items():
        if any(abs(a - b) > 1e-8 for a, b in zip(v, observed[k], strict=True)):
            raise ValueError(k)
    print("exact locator agreement and errors within 1e-8:", len(cases))
    dates = defaultdict(list)
    for k, v in cases.items():
        dates[k[0]].append(v)
    bound(dates)
    for name, groups in {
        "primary": [[d] for d in sorted(dates) if d < "2015-04"],
        "later": [
            ["2015-04-07", "2015-04-10"],
            ["2016-04-12"],
            ["2016-04-24"],
            ["2016-05-12", "2016-05-13"],
        ],
        "May": [["2018-05-20", "2018-05-23"]],
    }.items():
        totals = []
        for g in groups:
            days = [[mean(z) for z in list(zip(*dates[d]))[-3:]] for d in g if dates[d]]
            if days:
                totals.append(list(map(mean, zip(*days))))
        print(
            name,
            sum(len(dates[d]) for g in groups for d in g),
            len(totals),
            *(f"{mean(z):.8f}" for z in zip(*totals)),
        )


if __name__ == "__main__":
    main()
