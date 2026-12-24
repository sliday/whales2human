"""screen.py DATES OUT.csv WORKERS: in how many hours of each date does a hunting train occur between minute 10 and 12?

Only two minutes of each hour are fetched, so empty dates need no full download. Dates with at least one such hour are used.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from detect import fetch, wide
from score import trains


def look(task):
    x = fetch(task[0], task[1] * 3600 + 595, task[1] * 3600 + 725)
    if x is None:
        return None
    p = wide(x)
    p = p[(p[:, 0] >= 5) & (p[:, 0] < 125)]
    return len(p) <= 2000 and len(trains(p)) > 0  # more pulses than that is a dropout


if __name__ == "__main__":
    dates = open(sys.argv[1]).read().split()
    with ProcessPoolExecutor(int(sys.argv[3])) as pool:
        found = list(pool.map(look, [(d, h) for d in dates for h in range(24)]))
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "hours"])
        for i, d in enumerate(dates):
            day = found[24 * i : 24 * i + 24]
            w.writerow([d, "no file" if None in day else sum(day)])
