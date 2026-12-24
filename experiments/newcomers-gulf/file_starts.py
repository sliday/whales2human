"""After review by @DenisSergeevitch: whales are followed in each file separately, so a whale that clicks across the edge of two files gets a second track.
How many newcomers may be such whales, and does the test depend on them?   python3 file_starts.py"""
import csv
from datetime import datetime, timezone

import numpy as np

import join

names = [r["file"] for s in join.SITES for r in csv.DictReader(open(join.GULF / f"whales-{s}.csv"))]
D = join.Data()
assert len(names) == len(D.G.first)
opened = np.array([datetime.strptime(x[:16], "%Y_%m%d_%H%M%S").replace(tzinfo=timezone.utc).timestamp() for x in names])
since = D.G.first - opened                                                     # s from the start of the file, in steps of 30
new = np.unique(D.pairs()[:, 2]).astype(int)
print(f"{(since[D.G.good] <= 60).sum()} of {D.G.good.sum()} usable tracks begin within a minute of the start of a file")
print(f"{(since[new] <= 600).sum()} of {len(new)} newcomers begin within ten minutes of it, {(since[new] <= 120).sum()} within two")
D.P = D.P[since[D.P[:, 0]] > 600]
print("without these newcomers")
join.score(D)
