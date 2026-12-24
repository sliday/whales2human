"""How often do two dates off Dominica hold the same whales, by days between them, and what does that do to a p value?

    python -s -E experiments/encounter-gap/encounter_gap.py [DATA_DIR]
Fetches four public tables into DATA_DIR (default data/encounter-gap) if they are not there and checks their SHA-256.
Prints everything; writes curve.csv beside this file. Python 3.11+, NumPy, openpyxl. About two minutes.
"""
import collections
import csv
import datetime as dt
import hashlib
import itertools
import sys
import urllib.request
from pathlib import Path

import numpy as np
import openpyxl

HERE = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/Project-CETI/"
FILES = {  # name: (address, SHA-256)
    "log.csv": (RAW + "Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/"
                "547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/Unit_presence_absence.csv",
                "e51b2361abfebf0857cee7e579634df2d68068fe67d6e52c778bc6ec3283a664"),
    "codas.csv": (RAW + "sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv",
                  "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    "ipi.xlsx": (RAW + "Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/"
                 "547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx",
                 "8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e"),
    "photo.xlsx": ("https://zenodo.org/api/records/4937636/files/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx/content",
                   "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f")}
BINS = [(1, 1), (2, 3), (4, 7), (8, 14), (15, 30), (31, 75), (300, 9999)]
SETS = {"seven": "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31",
        "later": "2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13",
        "april16": "2016-04-12", "may": "2018-05-20 2018-05-23", "birth": "2023-07-08",
        "remote": "2023-03-04 2023-03-07 2023-03-10 2023-03-13 2023-03-15"}
SETS = {k: [dt.date.fromisoformat(x) for x in v.split()] for k, v in SETS.items()}
SETS["ten"] = [d for d in SETS["seven"] + SETS["later"] if d.isoformat() not in ("2014-04-29", "2016-05-12", "2016-05-13")]

LISTENED = {f"CETI23-{n}" for n in (109, 157, 184, 205, 225, 232)}  # dated recordings with a listener, remote-shortage.md


def fetch(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for name, (address, sha) in FILES.items():
        path = folder / name
        if not path.exists():
            with urllib.request.urlopen(address, timeout=120) as answer:
                path.write_bytes(answer.read())
        if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{path} differs from the version used")


def one(unit):
    """Units F and U travel together and are one here."""
    return "F+U" if unit in ("F", "U", "F&U") else unit


def tables(folder):
    """{date: units in the field log}, {date: unit of the recorded codas}, {date: whales photographed, no mature males}
    and {date: units of the remote recordings with a listener}"""
    log, codas, photo, remote = (collections.defaultdict(set) for _ in range(4))
    with open(folder / "log.csv", newline="") as f:
        for r in csv.DictReader(f):
            for unit, there in r.items():
                if unit not in ("", "Date", "Male", "UNK", "NoUnit") and there == "1":
                    log[dt.date.fromisoformat(r["Date"])].add(one(unit))
    with open(folder / "codas.csv", newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Unit"] != "ZZZ":
                day, month, year = map(int, r["Date"].replace("-", "/").split("/"))
                codas[dt.date(year, month, day)].add(one(r["Unit"]))
    rows = openpyxl.load_workbook(folder / "photo.xlsx", read_only=True).worksheets[0].iter_rows(values_only=True)
    head = next(rows)
    for r in rows:
        r = dict(zip(head, r))
        if str(r["IDN"]).isdigit() and int(r["IDN"]) and r["Class"] != "M":
            photo[dt.date(r["Year"], r["Month"], r["Day"])].add(int(r["IDN"]))
    for sheet in openpyxl.load_workbook(folder / "ipi.xlsx", read_only=True).worksheets:
        rows = sheet.iter_rows(values_only=True)
        head = next(rows)
        for r in (dict(zip(head, r)) for r in rows):
            if str(r.get("Name")) in LISTENED:
                remote[r["Date"].date()].add(one(sheet.title))
    return dict(log), dict(codas), dict(photo), dict(remote)


def curve(name, who, rng, draws=2000):
    """Share of date pairs with anyone in common. Range: calendar years redrawn."""
    pairs = [((b - a).days, bool(who[a] & who[b]), a.year, b.year) for a, b in itertools.combinations(sorted(who), 2)]
    lag, hit, first, second = map(np.array, zip(*pairs))
    years = np.unique(np.r_[first, second])
    weight = rng.multinomial(len(years), np.ones(len(years)) / len(years), draws)
    i, j = np.searchsorted(years, first), np.searchsorted(years, second)
    print(f"\n{name}: {len(who)} dates")
    out = []
    for low, high in BINS:
        k = (lag >= low) & (lag <= high)
        cell = collections.Counter(zip(i[k], j[k], hit[k]))      # pairs of one year, or of two, share their weight
        top = total = 0
        for (a, b, h), n in cell.items():
            w = n * (weight[:, a] if a == b else weight[:, a] * weight[:, b])
            total, top = total + w, top + w * h
        range_ = np.percentile(top[total > 0] / total[total > 0], [2.5, 97.5])
        out.append([name, low, high, int(k.sum()), *(round(float(x), 2) for x in (hit[k].mean(), *range_))])
        print("  %4d to %-4d days %7d pairs  %.2f (%.2f to %.2f)" % tuple(out[-1][1:]))
    return out


def groups(days, together):
    """Dates joined whenever two of them are together."""
    left, n = set(days), 0
    while left:
        n, todo = n + 1, [left.pop()]
        while todo:
            a = todo.pop()
            near = {b for b in left if together(a, b)}
            left -= near
            todo += near
    return n


def splits(log, codas, photo, remote):
    unit = lambda d: codas.get(d) or remote.get(d) or log.get(d, set())
    share = lambda a, b: bool(unit(a) & unit(b))
    days = SETS["seven"] + SETS["later"] + SETS["april16"] + SETS["may"] + SETS["remote"]
    print("\ndate, unit (of the recorded codas, else from the field log), units in the field log, whales photographed, also photographed on an earlier listed date")
    for n, d in enumerate(days):
        old = set().union(*(photo.get(x, set()) for x in days[:n]))
        print(" ", d, "+".join(sorted(unit(d))) or "not named", "/", "+".join(sorted(log.get(d, ()))) or "none", "/", len(photo.get(d, ())), len(photo.get(d, set()) & old))
    for name, some in (("seven development dates", SETS["seven"]), ("thirteen dates of S01", days[:13])):
        print(f"{name}: {groups(some, lambda a, b: abs((a - b).days) <= 3)} encounters at 3 days,",
              f"{groups(some, share)} by recorded unit,", *(f"{groups(some, lambda a, b: bool(who.get(a, set()) & who.get(b, set())))} by {what}{end}"
              for who, what, end in ((log, "any unit in the field log", ","), (photo, "photographed whale", ""))))
    met = sum(any(log.get(d, set()) & log.get(t, set()) for t in SETS["seven"] if t != d) for d in SETS["seven"])
    print(f"seven development dates, one left out: {met} of 7 share a unit of the field log with another")
    known, later = (set().union(*(photo.get(d, set()) for d in SETS[k])) for k in ("seven", "later"))
    print(f"six later dates: {len(later)} different whales photographed, {len(later & known)} of them also on a development date")
    print("\npage, design, held-out dates, of them with a unit that training holds, unit not named")
    with open(HERE / "pages.csv", newline="") as f:
        for r in csv.DictReader(f):
            train, test = ([d for s in r[k].split() for d in SETS[s]] for k in ("train", "test"))
            same = sum(any(share(d, t) for t in train if t != d) for d in test)
            print("  ", r["page"].split("/")[-1], "|", r["design"], "|", *((len(test), same, sum(not unit(d) for d in test)) if test else ("-", r["note"])))


def false_alarms(sizes, rho, rng, runs=20000):
    """Exact two-sided sign flips over dates, nothing to find. Dates of one group share a part rho of the variance."""
    n, group = sum(sizes), np.repeat(np.arange(len(sizes)), sizes)
    signs = np.array(list(itertools.product((1, -1), repeat=n - 1)), dtype=np.float32)
    signs = np.c_[np.ones(len(signs), np.float32), signs].T
    x = np.sqrt(rho) * rng.normal(size=(runs, len(sizes)))[:, group] + np.sqrt(1 - rho) * rng.normal(size=(runs, n))
    x = x.astype(np.float32)
    p = np.concatenate([(np.abs(b @ signs) >= np.abs(b.sum(1))[:, None] - 1e-4).mean(1) for b in np.array_split(x, 20)])
    return (p <= .05).mean()


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/encounter-gap")
    fetch(folder)
    log, codas, photo, remote = tables(folder)
    rng = np.random.default_rng(1)
    rows = [r for name, who in (("unit in the field log", log), ("unit of the recorded codas", codas), ("photographed whale", photo))
            for r in curve(name, who, rng)]
    with open(HERE / "curve.csv", "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([["shared", "from_days", "to_days", "pairs", "share", "low", "high"], *rows])
    splits(log, codas, photo, remote)
    print("\nshare of tests that say 'found' at .05 with nothing there, by how much of a date's score its unit sets")
    for name, sizes in (("14 separate dates", [1] * 14), ("14 dates, 4 repeat one other date each", [2] * 4 + [1] * 6),
                        ("14 dates, 4 repeat the same date", [5] + [1] * 9), ("seven dates as recorded: units 3, 2, 1, 1", [3, 2, 1, 1]),
                        ("thirteen dates as recorded: units 4, 3, 3, 3", [4, 3, 3, 3])):
        print(f"  {name}:", ", ".join(f"{rho:.0%}: {false_alarms(sizes, rho, rng):.3f}" for rho in (.1, .3, .6, 1.)))


if __name__ == "__main__":
    main()
