"""Second count of the faults, from the text of plan.md: plain loops, nothing shared with faults.py.
second.py S06        compares with faults.csv beside this file. About a minute. SciPy is used only to open the files."""
import csv
import math
import sys
from bisect import bisect_left, insort
from multiprocessing import Pool
from pathlib import Path

from scipy.io import loadmat


def find(path):
    v = loadmat(path, variable_names=["p", "fs"])
    p, fs = v["p"].ravel().tolist(), float(v["fs"].ravel()[0])
    n, half, step = len(p), (int(5 * fs) | 1) // 2, round(fs)
    x = [z if math.isfinite(z) else 0.0 for z in p]
    at = lambda i: x[-1 - i] if i < 0 else x[2 * n - 1 - i] if i >= n else x[i]
    window = sorted(at(i) for i in range(-half, half + 1))
    times, until = [], -1
    for i in range(n):
        if i:
            del window[bisect_left(window, at(i - half - 1))]
            insort(window, at(i + half))
        if i + step < n and abs(x[i + step] - x[i]) > 10:
            until = i + step
        if i <= until or not math.isfinite(p[i]) or x[i] < -5 or x[i] > 2000 or abs(x[i] - window[half]) > 5:
            if times and i - times[-1][1] < 10 * fs:
                times[-1][1] = i
            else:
                times.append([i, i])
    deep = near = 0            # dives: below 10 m without a break, somewhere below 200 m
    for z in p + [0.0]:
        if z > 10:
            near = max(near, z)
        else:
            deep, near = deep + (near > 200), 0
    return path.name[:9], [(round(a / fs, 1), round(b / fs, 1)) for a, b in times], deep


if __name__ == "__main__":
    first, before = {}, {}
    with open(Path(__file__).resolve().parent / "faults.csv", newline="") as f:
        for r in csv.DictReader(f):
            first.setdefault(r["tag"], []).append((float(r["start_s"]), float(r["end_s"])))
            before[r["tag"]] = int(r["dives_before"])
    with Pool(6) as pool:
        mine = pool.map(find, sorted(Path(sys.argv[1]).glob("sw*prh*.mat")), chunksize=1)
    print(len(mine), "files,", sum(len(m[1]) for m in mine), "faults,", sum(m[2] for m in mine), "dives before mending")
    print("files with other faults than faults.csv:", [(t, m, first.get(t, [])) for t, m, _ in mine if m != first.get(t, [])])
    print("files with another number of dives:", [(t, d, before[t]) for t, _, d in mine if t in before and d != before[t]])
