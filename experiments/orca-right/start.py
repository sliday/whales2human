"""After the score: the first minutes of the older records left out. Usage: start.py DIR"""
import pathlib

import numpy as np

g = {"__name__": "first"}
exec(pathlib.Path(__file__).with_name("first.py").read_text(), g)
full = dict(g["T"])
for skip in (0, 600, 1800):
    g["T"].clear()
    g["T"].update({t: tuple(x[skip * 5:] for x in v) for t, v in full.items()})
    W = {t: g["windows"](t) for t in full}
    for word, kw in (("below 30 m", {}), ("below 100 m", {"deep": (100, 1e9)})):
        x = [v[0] for w in W.values() if (v := g["share"](w, **kw))]
        print(f"first {skip // 60} min left out, {word}: {100 * np.mean(x):.0f}% on the right, {sum(v > .5 for v in x)} of {len(x)} tags, two-sided p {g['flips'](x):.4f}")
