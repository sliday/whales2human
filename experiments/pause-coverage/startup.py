"""Exclude the first five seconds only as evidence for the >20 m wear bracket."""

import sys
from pathlib import Path

import numpy as np

repo, data, clicks = map(Path, sys.argv[1:])
sys.path.insert(0, str(repo.resolve() / "experiments/pause-coverage"))
from run import score
from views import compare
from windows import MAIN, S, Stream, panel, read


class AfterStartup(Stream):
    def inside_deep_bounds(self, left, right):
        # At 12.5 Hz the first allowed index is 63. Keep the raw values.
        start = (5 * self.rate2 + 1) // 2
        indices = np.flatnonzero(self.pressure[start:] > 20) + start
        return bool(
            len(indices)
            and left * self.rate2 >= 2 * S * indices[0]
            and right * self.rate2 <= 2 * S * indices[-1]
        )


streams, bad = read(repo, data, clicks)
original = panel(streams, bad, MAIN)
guarded = {key: AfterStartup(*v) for key, v in streams.items()}
updated = panel(guarded, bad, MAIN)
for a, b in zip(original, updated, strict=True):
    if a | {"strict": b["strict"]} != b:
        raise ValueError("A case changed outside the wear sensitivity")
    if a["strict"] != b["strict"]:
        print("bracket changed", a["tag"], a["line"], a["strict"], b["strict"])

for label, rows in [("original", original), ("after-startup", updated)]:
    strict = [r for r in rows if r["strict"]]
    for target in ("any", "both"):
        score(strict, target, label)
    print("paired views", label)
    compare(streams if label == "original" else guarded, rows)
