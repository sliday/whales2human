"""Would the program find fewer whales if they clicked more slowly? Every second file of 2018 with whales, clicks taken out or time stretched.

    python3 thin.py CLICKS [--jobs 4]       CLICKS: folder of gulf-pace/scan.py for Canyon 2018. Not published, see experiments/README.md"""
import csv
import sys
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

import numpy as np

GULF = Path(__file__).resolve().parents[1] / "gulf-pace"
sys.path.insert(0, str(GULF))
import tracks  # noqa: E402

real = np.load


def run(a):
    path, how, x = a
    z = real(path)
    d, t, seconds = z["d"], z["t"], int(z["seconds"])
    if how == "clicks left out":
        k = np.random.default_rng(0).random(len(t)) >= x
        d, t = d[k], t[k]
    elif how == "time stretched":
        t = t * (1 + x)
        d, t = d[t < seconds], t[t < seconds]
    tracks.np.load = lambda _: dict(d=d, t=t, seconds=seconds)
    n = len(tracks.one(path)[3])
    tracks.np.load = real
    return how, x, n


if __name__ == "__main__":
    F = [f"{sys.argv[1]}/SHRU_{f}.npz" for f in sorted({r["file"] for r in csv.DictReader(open(GULF / "whales-rest2018.csv"))})][::2]
    J = [(f, h, x) for f in F for h, x in (("as it is", 0), ("clicks left out", 0.05), ("clicks left out", 0.1), ("clicks left out", 0.2), ("time stretched", 0.1), ("time stretched", 0.2))]
    n = Counter()
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as p:
        for h, x, k in p.map(run, J, chunksize=3):
            n[h, x] += k
    base = n["as it is", 0]
    for (h, x), k in n.items():
        slower = 1 / (1 - x) if h == "clicks left out" else 1 + x
        print(f"{h}, {100 * x:.0f}%: {k} whales" + (f", {np.log(base / k) / np.log(slower):.1f}% fewer for each 1% of slower clicking" if x else ""))
