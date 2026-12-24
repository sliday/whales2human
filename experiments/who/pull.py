"""Mean cepstra of the clicks of every whale of a recorder, recordings with company first. adeon/length.py does the same for whales with company only.

    python3 pull.py OUT WORK pace-table.csv [--jobs 4]      WORK holds clicks/, far.pkl and index.json of far.py. Streams the recordings"""
import argparse
import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "adeon"))
import length
import pace as P

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("out", type=Path)
    a.add_argument("work", type=Path)
    a.add_argument("table")
    a.add_argument("--jobs", type=int, default=4)
    a = a.parse_args()
    d = P.read([a.table])
    company = set(d["recording"][np.unique(P.pairs(d))])
    far = pickle.load(open(a.work / "far.pkl", "rb"))
    full = {Path(x[0]).stem: x[0] for x in json.loads((a.work / "index.json").read_text())["files"]}
    want = {}
    for r, s, w in zip(d["recording"], d["station_day"], d["whale"]):
        if (r, s) in far["found"][0] and r in full:
            want.setdefault((r, s), []).append(int(w))
    a.out.mkdir(exist_ok=True)
    todo = [(a.out / (r + ".npz"), full[r], a.work / "clicks" / (r + ".npz"), far["cal"], [(n, far["found"][0][r, s][n]) for n in v])
            for (r, s), v in sorted(want.items(), key=lambda x: (x[0][0] not in company, x[0]))]
    print(a.out, len(todo), "recordings,", len(company & {k[0] for k in want}), "with company", flush=True)
    with Pool(a.jobs) as pool:
        for i, r in enumerate(pool.imap_unordered(length.one, todo)):
            if r:
                print(r, flush=True)
            if i % 50 == 49:
                print(i + 1, flush=True)
    print("done", a.out, flush=True)
