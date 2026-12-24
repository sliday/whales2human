"""Repair of the depth input of social_brake_lc02.py on sw15_091a: after 6,432.4 s its listed depth is that of
11.23 s later (theories/failed/next-click.md:50-63). Depth is read anew from sw15_091aprh10.mat with the sensor time
after the skip moved 11.23 s later. The program is unchanged. LC-02's primary panel, then T-1804's (social_brake.py).
    python -B repair_124.py REPO DATA"""
import importlib.util, io, sys, contextlib
import numpy as np
from pathlib import Path
from scipy.io import loadmat
repo, data = sys.argv[1:3]
def mod(n):
    s = importlib.util.spec_from_file_location(n, f"{repo}/experiments/{n}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
sb = mod("social_brake"); LC = sb.LC
tags = LC["read"](f"{data}/clall.txt")
p = np.asarray(loadmat(f"{data}/S06/sw15_091aprh10.mat", variable_names=["p"], squeeze_me=True)["p"], float)
ts = np.arange(len(p)) / 10; ts[ts >= 6432.4] += 11.23
old = tags["sw15_091a"]; t = np.array(list(old)); z = np.array(list(old.values()))
new = np.where((t >= 6432.4) & np.isfinite(z), np.interp(t, ts, p), z)
print("median change of the listed depth after the skip, m", round(float(np.nanmedian(abs(new - z)[t >= 6432.4])), 2))
for name, tab in (("as published", tags), ("depth on the click clock", dict(tags, sw15_091a=dict(zip(t.tolist(), new.tolist()))))):
    prim = LC["assemble"](tab, LC["NEAR"], [("p", 10, 3)])["p"]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): LC["report"]("primary", prim, True)
    out = buf.getvalue().splitlines()
    print("==", name); print("\n".join(l for l in out if l.startswith(("primary", "log loss", "gain", "groups", "omission", "criterion", "sw15_090+091"))))
    a, n = sb.score(prim, sb.ABRUPT), sb.score(prim, sb.ANNOUNCED)
    print("T-1804 abrupt rows %d pauses %d gain %+.9f slopes>0 %d | announced rows %d gain %+.9f | contrast %+.9f" % (sum(map(len, a["part"].values())), a["total"], sb.mean(a["gains"]), sum(v > 0 for v in a["slopes"].values()), sum(map(len, n["part"].values())), sb.mean(n["gains"]), sb.contrast(a, n)))
