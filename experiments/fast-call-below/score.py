"""Does the start of the first call forecast whether the caller goes or stays below a boat hydrophone?

python3 score.py FOLDER OUT.csv   (FOLDER holds the WAV and XLS files of S62R)
"""
import csv
import hashlib
import os
import sys
from math import comb

from below import PULSE, recording

TEST = {  # take: day in 2023, or the days it can be from
    "037": "26 Feb", "038": "26 Feb", "070": "28 Feb-1 Mar", "086": "2 Mar", "093": "2-3 Mar", "093b": "2-3 Mar",
    "104": "3-4 Mar", "109": "4 Mar", "116": "4 Mar", "131": "5 Mar", "181": "9-10 Mar", "184": "9-10 Mar",
    "190": "9-10 Mar", "192": "9-10 Mar", "205": "13 Mar", "213": "13 Mar", "213b": "13 Mar", "221": "13 Mar",
    "222": "13 Mar", "223": "13 Mar", "224": "13 Mar", "225": "13 Mar", "232": "15 Mar", "239": "15 Mar"}
BESIDE = {"163": "7-9 Mar", "163b": "7-9 Mar", "163c": "7-9 Mar"}   # the take before one we had opened
MANIFEST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "paired-opening.sha256")


def check(folder, names):
    want = {n.split("/")[-1]: h for h, n in (line.split() for line in open(MANIFEST) if line.strip())}
    for n in names:
        for e in (".WAV", ".xls"):
            if hashlib.sha256(open(os.path.join(folder, n + e), "rb").read()).hexdigest() != want[n + e]:
                raise SystemExit(f"{n}{e} is another version")


def fisher(a, n, b, m):
    """One-sided: at least a of n fast when a + b of n + m are below."""
    k = a + b
    return sum(comb(n, i) * comb(m, k - i) for i in range(a, min(n, k) + 1)) / comb(n + m, k)


def split(units, key="stays"):
    f, s = ([u[key] for u in units if u["start"] == w] for w in ("fast", "slower"))
    return sum(f), len(f), sum(s), len(s)


def line(units, key="stays"):
    a, n, b, m = split(units, key)
    return f"fast {a} of {n}, slower {b} of {m}, p {fisher(a, n, b, m):.4f}"


def trips(cases, key="stays"):
    """Neighbouring takes with the same start and the same outcome count once."""
    out = []
    for c in cases:
        if out and c["take"] - out[-1]["take"] <= 1 and all(c[k] == out[-1][k] for k in ("start", key)):
            out[-1].update(take=c["take"], names=out[-1]["names"] + [c["name"]])
        else:
            out.append({**c, "names": [c["name"]]})
    return out


def verdict(units):
    a, n, b, m = split(units)
    if fisher(n, n, 0, m) > .05:
        return "Not testable"
    both = [u for u in units if len({v["start"] for v in units if v["date"] == u["date"]}) == 2]
    x, k, y, l = split(both)
    held = 3 * a >= 2 * n and 3 * b <= m and fisher(a, n, b, m) <= .05 and (not k or x * l > y * k)
    return "Held" if held else "Failed"


def scan(folder, names, low):
    out = {}
    for take in names:
        calls, read, cases = recording(folder, "CETI23-" + take, low)
        for c in cases:
            c.update(name=take, take=int(take[:3]), date=(TEST | BESIDE)[take])
        out[take] = calls, read, cases
    return out


def main(folder, target):
    names = sorted(TEST | BESIDE)
    check(folder, ["CETI23-" + n for n in names])
    seen = scan(folder, names, 60)
    print("FILE, start and time of its first judged call, state then, state later, goes or stays below")
    first = []
    for n in names:
        calls, read, cases = seen[n]
        long = [(t, r) for t, r in zip(calls, read) if len(t) >= 5]
        if cases:
            c = cases[0]
            a, b = (f"{c[k]:.2f}" if c[k] else "" for k in ("now_ms", "later_ms"))
            print(f"{n:5s} {c['date']:12s} {c['start']:7s} {c['at']:6.1f} s  {c['now']} {a} -> "
                  f"{c['later']} {b} at {c['later_at']:.1f} s: {c['stays']}")
            if n in TEST:
                first.append(c)
        else:
            print(f"{n:5s} no judged call; five or more clicks {len(long)}, "
                  f"with a pulse interval {sum(r is not None and r[2] >= PULSE for _, r in long)}")
    units = trips(first)
    print("\nMAIN trips:", line(units), "->", verdict(units))
    for u in units:
        print("  ", u["date"], "+".join(u["names"]), u["start"], u["stays"])
    print("files:", line(first))
    dates = {}
    for c in first:
        dates.setdefault((c["date"], c["start"]), []).append(c["stays"])
    print("dates:", {f"{d} {s}": f"{sum(v)}/{len(v)}" for (d, s), v in dates.items()})
    both = [u for u in units if len({v["start"] for v in units if v["date"] == u["date"]}) == 2]
    if both:
        a, n, b, m = split(both)
        print(f"dates with both starts: fast {a} of {n}, slower {b} of {m}")
    order = sorted(first + [seen[n][2][0] for n in BESIDE if seen[n][2]], key=lambda c: c["name"])
    print("with 163:", line(trips(order)))
    for c in first:
        c["under"] = c["later"] == "under"
        c["was"] = c["now"] == "under"
    print("under later, delay not compared:", line(trips(first, "under"), "under"))
    print("already under at the call:", line(first, "was"))
    print("state at the call as forecast:", sum(c["was"] == c["stays"] for c in first), "of", len(first),
          "| start as forecast:", sum((c["start"] == "fast") == c["stays"] for c in first), "of", len(first))
    alike = []
    for n in TEST:
        cases = seen[n][2]
        if len(cases) >= 3 and len({c["start"] for c in cases[:3]}) == 1:
            alike.append(cases[2])
    print("third judged call where the first three start alike:", line(trips(alike)))
    print("every judged call, by file (fast; slower):")
    for n in names:
        cases = seen[n][2]
        a, x, b, y = split(cases)
        print(f"   {n:5s} {a}/{x}; {b}/{y}")
    for low in (50, 80):
        again = scan(folder, list(TEST), low)
        print(f"shortest delay {low / 10} ms:", line(trips([again[n][2][0] for n in TEST if again[n][2]])))
    with open(target, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("recording date start state_at_call state_later goes_or_stays_below".split())
        for c in order:
            w.writerow([c["name"], c["date"], c["start"], c["now"], c["later"], int(c["stays"])])


if __name__ == "__main__":
    main(*sys.argv[1:3])
