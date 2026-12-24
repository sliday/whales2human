"""After the vote: the score for each group by itself, and how much louder a call is on the tag of its marked caller.

Usage: python3 -I experiments/hump-answer/groups.py DIR LAGS      (NumPy, pandas)   LAGS: folder with <tag A>_<tag B>.csv from peaks.py
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
d = s.table(sys.argv[1])
for g, x in d.groupby("group"):
    r, mean, ci, p, _ = s.score({g: s.trains(*s.calls(x), True)})
    own, at = [], {(a, round(t, 1)): w for a, t, w in zip(x.tag, x.t, x.who)}
    for f in pathlib.Path(sys.argv[2]).glob(f"{g}*.csv"):
        a, b = f.stem[:9], f.stem[10:]
        for ta, tb, l in pd.read_csv(f)[["t_a", "t_b", "louder_a"]].to_numpy():
            fa, fb = (at.get((k, round(t, 1))) in ("focal", "pfocal") for k, t in ((a, ta), (b, tb)))
            if fa != fb:
                own.append(l if fa else -l)
    own = np.array(own)
    print(f"{g}: {r} answers against {mean:.1f} by chance ({ci[0]:.0f} to {ci[1]:.0f}), p {p:.4f} | marked caller louder by {np.median(own):.1f} dB in the median, by 6 dB or more in {100 * np.mean(own >= 6):.0f}% of {len(own)}, softer in {100 * np.mean(own < 0):.0f}%")
