"""Usage: python3 -s -E experiments/aeon-season/season.py [--noaa FOLDER] [--write]

Every number of README.md from files.csv, opened.csv, planting.csv and pictures.csv beside this file. No audio needed.
--noaa reads NOAA's daily sperm whale table (S-PACM: deployments.json and detections.csv) from FOLDER. NOAA asks for requests
for copies through its form, so nothing here downloads it. Another version of the two files stops the run. Only the dates of files.csv are counted, and no row is published. --write rewrites table.csv and season.svg.
"""

import argparse
import csv
import hashlib
import itertools
import json
from collections import Counter, defaultdict
from datetime import date as Day
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PINNED = {  # the version read on 22 December 2026
    "deployments.json": "d4a8609d5f7502e3f94fd84de75c04bf07a76d55383e3bc659582e478c7d5e21",
    "detections.csv": "ac0242a0cc3f5e660ab730206c47a7aeb0832d72b07dfc445eabbb45ca19aeb1",
}
BLOCK_ONE = "2022-01-06"  # first recording day, from which the blocks of 28 dates are counted
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
RECORDERS = {"AMAR511": "Jan 2022 to Feb 2023", "AMAR700": "Feb 2023 to Feb 2024", "AMAR370": "Apr 2024 to Apr 2025"}


def read(name):
    with (HERE / name).open(newline="") as f:
        return list(csv.DictReader(f))


def month(d):
    return int(d[5:7])


def late(d):
    return month(d) >= 6


def apart(a, b):
    return (Day.fromisoformat(b) - Day.fromisoformat(a)).days


def runs(days, gap):
    out = []
    for d in sorted(days):
        if out and apart(out[-1][-1], d) <= gap:
            out[-1].append(d)
        else:
            out.append([d])
    return out


def wilson(k, n, z=1.96):
    p = k / n
    mid, half = p + z * z / 2 / n, z * ((p * (1 - p) + z * z / 4 / n) / n) ** 0.5
    return max(0, mid - half) / (1 + z * z / n), min(1, (mid + half) / (1 + z * z / n))


def stretch(here):
    """Days count for less when neighbours agree: (1 + r) / (1 - r), r between successive days within a month."""
    cell = defaultdict(list)
    for d, v in here.items():
        cell[d[:7]].append(v)
    two = one = 0
    for d in here:
        e = Day.fromordinal(Day.fromisoformat(d).toordinal() + 1).isoformat()
        if e in here and e[:7] == d[:7]:
            m = np.mean(cell[d[:7]])
            two, one = two + (here[d] - m) * (here[e] - m), one + (here[d] - m) ** 2
    r = max(0, two / one)
    return (1 + r) / (1 - r)


def chance(parts):
    """Share of label orders with a contrast at least as large, in exact fractions. parts: (days with trains, days, June to
    December?, group). Labels change places only inside a group."""
    groups = [[p for p in parts if p[3] == g] for g in dict.fromkeys(p[3] for p in parts)]
    n = sum(p[1] for p in parts)
    k = sum(p[0] for p in parts)

    def gain(some):
        a, b = sum(p[0] for p in some), sum(p[1] for p in some)
        return Fraction(a, b) - Fraction(k - a, n - b)

    real = gain([p for p in parts if p[2]])
    every = [gain(sum(c, ())) for c in itertools.product(*(itertools.combinations(g, sum(p[2] for p in g)) for g in groups))]
    hits = sum(v >= real for v in every)
    return f"{hits} of {len(every)} orders, p {hits / len(every):.4f}"


def whole(here, blocks, group=lambda b: 0):
    """One part a run. A run with days on both sides of 1 June cannot carry one label and is left out."""
    return [(sum(v), len(v), late(b[0]), group(b)) for b in blocks if late(b[0]) == late(b[-1]) and (v := [here[d] for d in b if d in here])]


def cut(here, blocks):
    """The rule of the first version: the run across 1 June is cut there and its two parts change labels separately."""
    return [(sum(v), len(v), s, 0) for b in blocks for s in (False, True) if (v := [here[d] for d in b if d in here and late(d) == s])]


def tally(parts):
    return ", ".join(f"{name} {sum(p[0] for p in parts if p[2] == s)}/{sum(p[1] for p in parts if p[2] == s)}" for name, s in (("Jun-Dec", True), ("Jan-May", False)))


def contrast(name, here, blocks):
    """June to December against January to May; season labels change places between whole runs of dates."""
    runs_, parts = whole(here, blocks), cut(here, blocks)
    n = sum(p[2] for p in runs_)
    print(f"{name}: all {sum(p[1] for p in parts)} dates, {tally(parts)}")
    out = sum(p[1] for p in parts) - sum(p[1] for p in runs_)
    print(f"    test on whole runs {n}+{len(runs_) - n}, without {out} dates of the run across 1 June, {tally(runs_)}: {chance(runs_)}")
    print(f"    run across 1 June cut there, {len(parts)} parts (rule of the first version): {chance(parts)}")


def table_of_noaa(folder, days, trains):
    """{date: detected} for this recorder, only for our dates. The map writes y, n or na; only y and n are counted."""
    for name, sha in PINNED.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != sha:
            raise SystemExit(f"{name} is not the version we read (SHA-256 {sha}). Stopped: its counts would not be those of README.md")
    site = {d["id"]: d for d in json.loads((folder / "deployments.json").read_text()) if (d.get("site") or "").startswith("AEON1")}
    raw, written = defaultdict(list), set()
    with (folder / "detections.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            written.add(r["presence"])
            if r["id"] in site and r["date"] in days:
                raw[r["date"]].append((site[r["id"]]["deployment_code"], r["presence"]))
    print(f"\nNOAA's column `presence`: {sorted(written)} in the whole file. On our dates:")
    method = {d["deployment_code"]: f"{d['analysis_organization_code']}, {d['detection_method']}" for d in site.values()}
    for code in sorted({c for v in raw.values() for c, _ in v}):
        every, ours = (Counter(p for d in some for c, p in raw[d] if c == code) for some in (raw, raw.keys() & trains))
        print(f"{code} ({method[code]}): all dates {dict(sorted(every.items()))}, our train days {dict(sorted(ours.items()))}")
    several = sum(len(v) > 1 for v in raw.values())
    other = {d for d, v in raw.items() if {p for _, p in v} not in ({"y"}, {"n"})}
    print(f"dates with a row {len(raw)}, without {len(days.keys() - raw.keys())}, with several rows {several}, left out as neither y nor n or as contradictory {len(other)}")
    return {d: int(v[0][1] == "y") for d, v in raw.items() if d not in other}


def figure(rows, planted):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    matplotlib.rcParams["svg.hashsalt"] = "aeon-season"
    fig, (up, low) = plt.subplots(2, 1, figsize=(9, 6), sharex=True, height_ratios=[3, 1.3])
    x = np.arange(12)
    mid, bottom, top = (np.array([r[k] for r in rows], float) for k in ("percent", "low95", "high95"))
    up.errorbar(x - 0.1, mid, [mid - bottom, top - mid], fmt="o", color="#0b5cad", capsize=3, ms=7, label="This count, 298 dates, four 5-minute files a date, 95% limits")
    if rows[0]["noaa_days"]:
        up.plot(x + 0.12, [100 * r["noaa_present"] / r["noaa_days"] for r in rows], "s", mfc="none", color="#b8480f", ms=7, label="NOAA's daily table, same dates")
    for i, r in enumerate(rows):
        up.text(i - 0.1, 104, f"{r['present']}/{r['days']}", ha="center", fontsize=8, color="#0b5cad")
    up.set(ylim=(-3, 112), ylabel="Days with sperm whale trains, %")
    up.legend(frameon=False, fontsize=9, loc="lower left", bbox_to_anchor=(0, 1))
    for level, colour, shift in (("-50", "#5b84ab", -0.2), ("-46", "#b9cde0", 0.2)):
        low.bar(x + shift, [100 * np.mean([int(p[level]) for p in planted if month(p["date"]) == m]) for m in range(1, 13)], 0.36, color=colour, label=f"{level} dB")
    low.set(ylim=(0, 100), ylabel="Planted trains\nfound, %")
    low.set_xticks(x, MONTHS)
    low.legend(frameon=False, fontsize=8, ncols=2, loc="lower left", bbox_to_anchor=(0, 0.97))
    for a in (up, low):
        a.spines[["top", "right"]].set_visible(False)
        a.grid(axis="y", alpha=0.25)
        a.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(HERE / "season.svg", metadata={"Date": None})


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--noaa", type=Path)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    files, planted = read("files.csv"), read("planting.csv")
    day = defaultdict(list)
    for r in files:
        day[r["date"]].append(r)
    # the sample follows its rule: four hours six apart, the first one the date's number modulo 6
    assert all(int(r["hour"]) % 6 == Day.fromisoformat(r["date"]).toordinal() % 6 for r in files)
    grade = {d: next((r["grade"] for r in v if r["grade"]), "") for d, v in day.items()}
    here = {d: int(g in ("clear", "likely")) for d, g in grade.items()}
    blocks = runs(day, 3)
    print(f"{len(files)} files, {len(day)} dates in {len(blocks)} runs; days with a train by grade {dict(Counter(g for g in grade.values() if g))}")
    noaa = table_of_noaa(a.noaa, day, {d for d in here if here[d]}) if a.noaa else {}

    f, rows = stretch(here), []
    for m in range(1, 13):
        v, u = ([x[d] for d in x if month(d) == m] for x in (here, noaa))
        low, high = wilson(sum(v) / f, len(v) / f)
        q = [p for p in planted if month(p["date"]) == m]
        rows.append({
            "month": MONTHS[m - 1], "present": sum(v), "days": len(v), "percent": round(100 * np.mean(v)), "low95": round(100 * low), "high95": round(100 * high),
            "years": len({d[:4] for d in here if month(d) == m}), "noaa_present": sum(u) if u else "", "noaa_days": len(u) if u else "",
            "noise_db": round(np.median([float(r["noise_db"]) for r in files if month(r["date"]) == m])), "planted": len(q),
            "found_50": round(np.mean([int(p["-50"]) for p in q]), 2), "found_46": round(np.mean([int(p["-46"]) for p in q]), 2),
        })  # fmt: skip
    print(f"days divided by {f:.2f} for the limits; visits (present days at most 2 apart): {len(runs([d for d in here if here[d]], 2))}")
    print(*rows[0], sep=",")
    for r in rows:
        print(*r.values(), sep=",")

    print("\nseason")
    contrast("trains, species rule passed", here, blocks)
    contrast("clear only", {d: int(g == "clear") for d, g in grade.items()}, blocks)
    top = {d: max((float(r["loudest_db"]) for r in v if r["loudest_db"]), default=-999) for d, v in day.items()}
    for level in (-50, -46, -42):
        contrast(f"loudest train at or above {level} dB", {d: int(here[d] and top[d] >= level) for d in here}, blocks)
    for rec, when in RECORDERS.items():
        contrast(when, {d: here[d] for d in here if rec in day[d][0]["path"]}, blocks)

    print("\nplanned, first reported after review: dates without any of the 258 files that gave the hint (opened.csv)")
    opened = read("opened.csv")
    seen = {r["date"] for r in opened} & day.keys()
    fresh = {d: here[d] for d in here if d not in seen}
    print(f"{len(opened)} files on {len({r['date'] for r in opened})} dates; {len(seen)} of them in this sample, with {sum(r['date'] in seen for r in opened)} files; {len(fresh)} dates remain")
    print("dates in both:", *sorted(seen))
    contrast("dates without those files", fresh, blocks)
    contrast("dates without those files, clear only", {d: int(grade[d] == "clear") for d in fresh}, blocks)
    contrast("dates with those files", {d: here[d] for d in seen}, blocks)

    print("\nplanned, first reported after review: pairs of years")
    for pair in itertools.combinations(("2022", "2023", "2024", "2025"), 2):
        print(*pair, tally(cut({d: here[d] for d in here if d[:4] in pair}, blocks)))

    print("\npost hoc, after review: other ways to exchange whole runs, trains, species rule passed")
    recorder = lambda b: Counter(Path(day[d][0]["path"]).name[:7] for d in b).most_common(1)[0][0]  # one run spans two recorders
    print("labels change places only within the recorder of most of a run's days:", chance(whole(here, blocks, recorder)))
    most = [(sum(here[d] for d in b), len(b), 2 * sum(map(late, b)) > len(b), 0) for b in blocks]
    print(f"the run across 1 June kept whole, as June: {tally(most)}, {chance(most)}")
    first = Day.fromisoformat(BLOCK_ONE).toordinal()
    split = [list(v) for _, v in itertools.groupby(sorted(day), lambda d: (Day.fromisoformat(d).toordinal() - first) // 28)]
    print(f"{len(split)} blocks of 28 dates, two neighbours not joined:", chance(whole(here, split)))

    print("\nnoise")
    levels = [int(k) for k in planted[0] if k[0] == "-"]
    share = {s: np.array([np.mean([int(p[str(k)]) for p in planted if late(p["date"]) == s]) for k in levels]) for s in (0, 1)}
    print("found by level, Jan-May and Jun-Dec:", *(f"{k}: {x:.2f} {y:.2f}" for k, x, y in zip(levels, *share.values(), strict=True)), sep="  ")
    whale = [r for r in files if r["loudest_db"] and here[r["date"]]]
    real = np.array([float(r["loudest_db"]) for r in whale if late(r["date"])])
    print("loudest train of a file, Jun-Dec, quartiles", np.percentile(real, (25, 50, 75)))
    weight = 1 / np.maximum(np.interp(real, levels, share[1]), 0.1)
    usual = (weight * np.interp(real, levels, share[1])).sum()
    for m in range(1, 13):
        v = [bool(r["loudest_db"]) and here[r["date"]] for r in files if month(r["date"]) == m]
        found = np.array([np.mean([int(p[str(k)]) for p in planted if month(p["date"]) == m]) for k in levels])
        kept = (weight * np.interp(real, levels, found)).sum() / usual
        print(f"{MONTHS[m - 1]}: {sum(v)}/{len(v)} files {100 * np.mean(v):.1f}%, found relative to Jun-Dec {kept:.2f}, corrected {100 * np.mean(v) / kept:.1f}%")
    quiet = [r for r in files if float(r["noise_db"]) <= -70]
    for name, some in (("Jun-Dec", range(6, 13)), ("Jan-Apr", range(1, 5))):
        v = [bool(r["loudest_db"]) and here[r["date"]] for r in quiet if month(r["date"]) in some]
        print(f"files with noise at or below -70 dB, {name}: {sum(v)}/{len(v)}")

    print("\npictures: verdicts of the first and second reader")
    count = defaultdict(lambda: (Counter(), Counter()))
    for r in read("pictures.csv"):
        d = next(k for k, v in day.items() if any(r["file"] in q["path"] for q in v))
        kinds = [r["kind"]] if r["kind"] != "train" else ["train, passed" if here[d] else "train, thin"]
        if kinds == ["train, passed"] and noaa.get(d) == 0:
            kinds.append("train, passed, not detected in NOAA's table")
        for k in kinds:
            count[k][0][r["first_reader"]] += 1
            count[k][1][r["second_reader"]] += 1
    for k, v in sorted(count.items()):
        print(k, *map(dict, v))

    if noaa:
        print("\nNOAA's table, on dates with a row:", len(noaa))
        both = [d for d in here if d in noaa]
        print("ours and NOAA's, ours only, NOAA's only, none:", [sum((here[d], noaa[d]) == q for d in both) for q in ((1, 1), (1, 0), (0, 1), (0, 0))])
        for rec, when in RECORDERS.items():
            v = [d for d in both if rec in day[d][0]["path"]]
            print(f"{when}: not detected on {sum(here[d] and not noaa[d] for d in v)} of our {sum(here[d] for d in v)} train days; Jun-Dec, ours {sum(here[d] for d in v if late(d))} and NOAA's {sum(noaa[d] for d in v if late(d))} of {sum(map(late, v))} days")
        miss = []
        for b in blocks:
            v = [d for d in b if d in noaa and here[d]]
            if len(v) >= 5:
                miss.append((b[0] >= "2024-04", np.mean([1 - noaa[d] for d in v])))
                print(f"run {b[0]} to {b[-1]}: not detected {sum(1 - noaa[d] for d in v)} of {len(v)}")
        old, share_ = np.array([not m[0] for m in miss]), np.array([m[1] for m in miss])
        diff = [share_[list(c)].mean() - np.delete(share_, c).mean() for c in itertools.combinations(range(len(old)), int(old.sum()))]
        print(f"early against last deployment over runs, one-sided p {np.mean([v >= share_[old].mean() - share_[~old].mean() - 1e-12 for v in diff]):.3f}")
    if a.write and not noaa:
        raise SystemExit("--write needs --noaa: the table and the figure hold its counts")
    if a.write:
        with (HERE / "table.csv").open("w", newline="") as f:
            w = csv.DictWriter(f, rows[0], lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        figure(rows, planted)


if __name__ == "__main__":
    main()
