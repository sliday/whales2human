"""aeon.py for several recorders together, each with its own middle pace. inner-plan.md    python3 inner.py tracks.csv.gz pace.csv [tracks.csv.gz pace.csv ...]"""
import sys

import numpy as np

import aeon as A
import far as F
import pace as P

if __name__ == "__main__":
    found, tables = [{} for _ in range(7)], []
    for t, p in zip(sys.argv[1::2], sys.argv[2::2]):
        for all_files, more in zip(found, F.read(t)):
            all_files.update(more)
        tables.append(P.read([p]))
    d = {k: np.concatenate([t[k] for t in tables]) for k in tables[0]}
    d["season"] = np.array([a.split(".")[0] + b[:-8] for a, b in zip(d["recording"], d["station_day"])])
    sites = sorted(set(d["season"]))
    for name in ("all together", *sites):
        use = lambda r, day: name == "all together" or r.split(".")[0] + day[:-8] == name
        k = np.array([use(a, b) for a, b in zip(d["recording"], d["station_day"])])
        files = [{q: v for q, v in f.items() if use(*q)} for f in found]
        print(name, "·", sum(len(v) > 1 for v in files[0].values()), "recordings with two whales or more,", k.sum(), "whales with a pace")
        A.course(files[0])
        A.pace({c: v[k] for c, v in d.items()})
