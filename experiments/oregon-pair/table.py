"""Presence by date from files.csv. Run without arguments: writes dates.csv and prints output.txt. Standard library only.

A file holds a whale if the pair finds a train and hydrophone 105 alone finds one too. Trains that only the pair finds are "possible":
in summer blind judges confirmed 3 of 10 of them. Where only 105 was read, it must find a train and not hear the knocking.
A stay is a run of such files with at most 24 hours from one to the next."""

import csv
import math
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAP = timedelta(hours=24)
SAMPLES = {
    "spring": "April to June 2024, limits chosen here",
    "autumn": "October to December 2023, untouched check of the first rule, then used to correct it",
    "third": "5 July to 15 August 2024 and one file of September 2023, untouched check of the corrected rule",
}


def load(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def alone(r):
    return r["train_105"] == "1" and r["knocking_105"] == "0"


def holds(r):
    return r["whale"] == "1" == r["train_105"] if r["whale"] else alone(r)


def stays(rows):
    """{(date, time): stay} and the stays [name, first file, last file, files with a whale], in order of time."""
    out, runs = {}, []
    for r in (r for r in rows if holds(r)):
        t = datetime.fromisoformat(f"{r['date']}T{r['time']}")
        if not runs or t - runs[-1][2] > GAP:
            runs.append([f"S{len(runs) + 1:02d}", t, t, 0])
        runs[-1][2] = t
        runs[-1][3] += 1
        out[r["date"], r["time"]] = runs[-1][0]
    return out, runs


def share(a, b):
    return f"{a} of {b} ({100 * a / b:.0f}%)" if b else "none"


def poisson(n):
    """Exact 95% interval of a count, if the events are independent."""

    def solve(k, tail):  # the mean at which a count of k or less has this chance
        low, high = 0.0, 10.0 * k + 20
        for _ in range(60):
            mid = (low + high) / 2
            chance = sum(math.exp(i * math.log(mid) - mid - math.lgamma(i + 1)) for i in range(k + 1))
            low, high = (mid, high) if chance > tail else (low, mid)
        return low

    return solve(n - 1, 0.975) if n else 0.0, solve(n, 0.025)


def redraw(files, times=10000):
    """95% interval of false trains per 10 h when whole files are drawn again: copies of one file are not independent."""
    draw, out = random.Random(1), []
    for _ in range(times):
        q = draw.choices(files, k=len(files))
        out.append(10 * sum(n for n, _ in q) / sum(h for _, h in q))
    out.sort()
    return out[int(0.025 * times)], out[int(0.975 * times)]


def dates(rows, stay):
    days, out = defaultdict(list), []
    for r in rows:
        days[r["date"]].append(r)
    for date, q in sorted(days.items()):
        two = [r for r in q if r["whale"]]
        sure = [r for r in two if holds(r)]
        row = {"date": date, "sample": q[0]["sample"], "files": len(q), "files_with_whale": sum(map(holds, q))}
        row |= {"pair_files": len(two), "pair_files_with_whale": len(sure)}
        row["pair_files_possible"] = sum(int(r["whale"]) for r in two) - len(sure)
        row["minutes"] = sum(int(r["minutes"]) for r in two)
        row["whale_minutes"] = sum(int(r["whale_minutes"]) for r in sure)
        row["minutes_with_two_or_more"] = sum(int(r["two_plus"]) for r in sure)
        row["knocking_files"] = sum(int(r["knocking"]) for r in two)
        row["stay"] = " ".join(sorted({stay[r["date"], r["time"]] for r in q if holds(r)}))
        out.append(row)
    return out


def report(sample, rows, table, runs):
    q, d = [r for r in rows if r["sample"] == sample], [t for t in table if t["sample"] == sample]
    two = [r for r in q if r["whale"]]
    print(f"== {sample}: {SAMPLES[sample]}")
    print(len(q), "files on", len(d), "dates; both hydrophones in", len(two))
    print("dates with a whale", share(sum(t["files_with_whale"] >= 1 for t in d), len(d)), end="; ")
    print("in two files or more", sum(t["files_with_whale"] >= 2 for t in d))
    print("both hydrophones, files with a whale", share(sum(map(holds, two)), len(two)), end="; ")
    print("possible", sum(t["pair_files_possible"] for t in d), end="; ")
    print("whale or possible by the first rule", sum(r["first_rule"] == "1" for r in two))
    print("knocking", share(sum(r["knocking"] == "1" for r in two), len(two)), end="; ")
    print("flagged on 105 alone", share(sum(r["knocking_105"] == "1" for r in two), len(two)))
    for name, rule in (("without guard", lambda r: r["train_105"] == "1"), ("with guard", alone)):
        both = Counter((rule(r), r["whale"] == "1") for r in two)
        print(f"105 alone {name}: both {both[True, True]}, 105 only {both[True, False]}, pair only {both[False, True]}")
    m = [sum(t[k] for t in d) for k in ("minutes", "whale_minutes", "minutes_with_two_or_more")]
    print(f"whole minutes {m[0]}; with a whale {m[1]}; with two or more {share(m[2], m[1])}", end="; ")
    print("most at once", max(int(r["most"]) for r in two if holds(r)))
    print("noise, median", sorted(float(r["noise_db"]) for r in q)[len(q) // 2], "dB; files with a whale by noise", end=" ")
    for low in (40, 46, 52):
        k = [holds(r) for r in q if low <= float(r["noise_db"]) < low + 6]
        print(f"{low} to {low + 6}: {share(sum(k), len(k))}", end="; " if low < 52 else "\n")
    print("stays", len({s for t in d for s in t["stay"].split()}))
    for month in sorted({t["date"][:7] for t in d}):
        k = [t for t in d if t["date"].startswith(month)]
        print(f"  {month}: dates", share(sum(t["files_with_whale"] >= 1 for t in k), len(k)), end="; ")
        print("files", share(sum(t["files_with_whale"] for t in k), sum(t["files"] for t in k)))


def main():
    rows = load("files.csv")
    stay, runs = stays(rows)
    table = dates(rows, stay)
    with open(HERE / "dates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, table[0], lineterminator="\n")
        w.writeheader()
        w.writerows(table)
    for sample in SAMPLES:
        report(sample, rows, table, runs)
    print("== stays")
    for name, a, b, n in runs:
        print(f"  {name} {a:%Y-%m-%d %H:%M} to {b:%Y-%m-%d %H:%M}, {n} files")
    print("== planted trains found")
    for noise in dict.fromkeys(p["noise"] for p in load("planting.csv")):
        q = [p for p in load("planting.csv") if p["noise"] == noise]
        n, a, b, c = (sum(int(p[k]) for p in q) for k in ("planted", "pair_first_rule", "pair", "alone"))
        print(f"  {noise}: pair {share(b, n)}, by the first rule {a}; 105 alone {c}; pair by loudness", end=" ")
        print(", ".join(f"{p['loudness']} {p['pair']}/{p['planted']}" for p in q))
    print("== false trains in shuffled copies, pair")
    for s in load("shuffled.csv"):
        n, hours = int(s["false_trains"]), float(s["hours"])
        low, high = (10 * x / hours for x in poisson(n))
        print(f"  {s['sample']}, {s['rule']} rule, {s['noise']}: {n} in {s['hours']} h, {10 * n / hours:.2f} per 10 h", end="")
        print(f", 95% interval {low:.2f} to {high:.2f} if independent", end="")
        if s["rule"] == "corrected":
            q = [
                r
                for r in rows
                if r["sample"] == s["sample"] and r["whale"] == "0" and (r["dense"] == "1") == s["noise"].startswith("dense")
            ]
            q = [(int(r["false_trains"]), 20 * float(r["seconds"]) / 3600) for r in q]
            assert (len(q), sum(k for k, _ in q)) == (int(s["files"]), n)
            if n:
                low, high = redraw(q)
                print(f", {low:.2f} to {high:.2f} with whole files redrawn", end="")
            print(f"; from {sum(k > 0 for k, _ in q)} of {len(q)} files, most from one {max(k for k, _ in q)}", end="")
        print()
    print("== blind judges: label by judge A / judge B")
    for (kind, a, b), k in sorted(
        Counter((r["set"] + ", " + r["drawn_as"], r["judge_a"], r["judge_b"]) for r in load("judges.csv")).items()
    ):
        print(f"  {kind}: {a} / {b}: {k}")


if __name__ == "__main__":
    main()
