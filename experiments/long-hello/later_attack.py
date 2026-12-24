"""After the second score: attempts to break it. Usage: later_attack.py S62R_DIR"""
import glob
import pathlib
import re
import sys

import numpy as np
import pandas as pd

src = pathlib.Path(__file__).with_name("later.py").read_text()


def world(echo=.025, near=5):
    g = {"__name__": "x"}
    exec(compile(src.replace("> .025", f"> {echo}").replace("np.diff(number) > 5", f"np.diff(number) > {near}"), "later.py", "exec"), g)
    return g


def say(word, g, E):
    E = [(e, v) for e, v in E if len(v) >= 6]
    m, p, q, d = g["test"](E)
    print(f"{word}: {len(E)} exchanges, {len(m)} encounters, {m.mean():+.2f} clicks, above zero on {(m > 0).sum()}, one-sided p {p:.4f} and {q:.4f}", flush=True)


g = world()
E, _ = g["load"]()
say("as scored", g, E)
for echo in (0, .015, .04):
    h = world(echo)
    say(f"marks within {1000 * echo:.0f} ms taken as one", h, h["load"]()[0])
for near in (1, 15):
    h = world(near=near)
    say(f"files within {near} numbers as one encounter", h, h["load"]()[0])
usual = lambda v: np.bincount(v.astype(int)).argmax()
say("calls one click longer than the usual one of the exchange left out", g, [(e, v[v != usual(v) + 1]) for e, v in E])
say("clicks above 7 counted as 7", g, [(e, np.minimum(v, 7)) for e, v in E])
say("exchanges of 10 calls or more", g, [(e, v) for e, v in E if len(v) >= 10])
say("exchanges of fewer than 20 calls", g, [(e, v) for e, v in E if len(v) < 20])
say("the first call left out, the second against the rest", g, [(e, v[1:]) for e, v in E])
n = [int(v[0]) for _, v in E]
print("clicks of the first calls: " + " ".join(map(str, n)) + "; usual call of each exchange: " + " ".join(str(usual(v)) for _, v in E))
a = np.concatenate([v[1:] for _, v in E])
print("share of calls of 7 clicks or more: first " + f"{100 * np.mean(np.array(n) >= 7):.0f}%, later {100 * np.mean(a >= 7):.0f}%")
# is a long first call a run of usual clicks? the longest gap in it, in seconds
for f in sorted(glob.glob(sys.argv[1] + "/*.xls")):
    d = pd.read_excel(f, sheet_name=0, header=None).apply(pd.to_numeric, errors="coerce").values
    r = min((np.sort(x[np.isfinite(x)]) for x in d if np.isfinite(x).sum() >= 3), key=lambda t: t[0])
    r = r[np.r_[True, np.diff(r) > .025]]
    if len(r) >= 6:
        print(f"   {re.search('CETI[^/]*(?=.xls)', f)[0]}: first call of {len(r)} clicks, gaps {np.diff(r).min():.2f} to {np.diff(r).max():.2f} s")
