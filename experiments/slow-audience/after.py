"""Made after the scores.    python3 after.py        all three seasons, from the tables

1. Loud and faint slow clicks: a faint caller is far, and its audience may be whales we do not hear.
2. Callers that also hunt near the recorder: usual clicks from their direction in the same recording.
3. Only the first recording with slow clicks in six hours, and heavy weeks left out.
4. Hours: the trap of the first hour of a series."""
import csv

import numpy as np

import audience as A
import hours as H
from hours import slow

SEASONS = ("2022", "2023", "2024")


def main():
    R = {s: A.read(s) for s in SEASONS}
    loud, own = {}, {}
    for s in SEASONS:
        for r in csv.DictReader(open(slow.HERE / f"{s}-bouts.csv")):
            loud[r["recording"]] = max(loud.get(r["recording"], 0), float(r["snr"]))
        for r in csv.DictReader(open(slow.HERE / f"{s}-listeners.csv")):
            if r["who"] == "caller":
                own[r["recording"]] = max(own.get(r["recording"], 0), sum(c != "0" for c in r["clicks_in_5s"]))
    middle = np.median(list(loud.values()))

    def show(name, keep):
        M = []
        for s in SEASONS:
            Q = [r if not r[3] or keep(r, R[s]) else None for r in R[s]]
            M += A.sets([q for q in Q if q])
        e, lo, hi, weeks = A.interval(M)
        print(f"  {name:52s} x{e:.2f} ({lo:.2f} to {hi:.2f}), {len(M)} recordings, {weeks} weeks")
    print("Odds of slow clicks for each other whale more than 90 degrees from the caller, 2022 to 2025")
    show("all", lambda r, q: True)
    show("loud half of the callers", lambda r, q: loud[r[0]] >= middle)
    show("faint half", lambda r, q: loud[r[0]] < middle)
    show("caller also hunts, usual clicks for 25 s or more", lambda r, q: own.get(r[0], 0) >= 5)
    show("caller does not hunt in that recording", lambda r, q: own.get(r[0], 0) < 5)
    show("first recording with slow clicks in six hours", lambda r, q: not any(x[3] and 0 < r[1] - x[1] <= 360 for x in q))
    week = lambda r: r[0].split(".")[0] + str(r[1] // 10080)
    n = {}
    for s in SEASONS:
        for r in R[s]:
            if r[3]:
                n[week(r)] = n.get(week(r), 0) + 1
    top = sorted(n, key=n.get)[-3:]
    for w in top[::-1]:
        show(f"without the week with {n[w]} recordings", lambda r, q: week(r) != w)
    print("Others 1 to 3 hours after less before, share of their mean, by the choice of the hour")
    for name, choose in (("every hour with slow clicks", lambda h, c: True), ("only the first in six hours", lambda h, c: not any(h - k in c for k in range(1, 7))),
                         ("only the last in six hours", lambda h, c: not any(h + k in c for k in range(1, 7)))):
        d = m = 0
        for s in SEASONS:
            around, calls = H.read(s)
            for h in calls:
                if choose(h, calls):
                    x = [H.others(around, h + k, calls[h]) for k in (-3, -2, -1, 1, 2, 3)]
                    d, m = d + sum(x[3:]) - sum(x[:3]), m + sum(x) / 2
        print(f"  {name:52s} {d / m:+.0%}")


if __name__ == "__main__":
    main()
