"""The programs of this folder, unchanged, on depth records without the sensor fault at the start.

mended.py S06 retag.csv     runs deaf_minute.py, checks.py, recount.py, after_review.py and quiet_edges.py one after the other

Fault: in six files the first pressure samples read 102 to 698 m and fall to a few metres within half a second. 134a also
jumps beyond 2,000 m twice near its end, and 078b to 239 m once, each for about a second. Rule: a stretch deeper than 10 m that passes 50 m and is over within
one second is not a dive. Its samples get the depth just before it, or just after it at the start of a file. Nothing else
is changed. Chosen after the score, prompted by the maintainer's review and by @sergey-nechaev's comment on #1606.
"""
import runpy
import sys
from pathlib import Path

import numpy as np
import scipy.io

HERE, plain = Path(__file__).resolve().parent, scipy.io.loadmat


def mended(path, *args, **more):
    out = plain(path, *args, **more)
    p, n = out["p"].ravel().astype(float), round(float(out["fs"].ravel()[0]))
    e = np.flatnonzero(np.diff(np.r_[0, (np.nan_to_num(p) >= 10).astype(int), 0]))
    for a, b in zip(e[::2], e[1::2]):
        if b - a <= n and p[a:b].max() > 50 and b < len(p):
            FAULTS[Path(path).name[2:9], a // n] = p[a:b].max()
            p[a:b] = p[a - 1] if a else p[b]
    out["p"] = p
    return out


FAULTS = {}
scipy.io.loadmat = mended
sys.path.insert(0, str(HERE))
sys.argv = sys.argv[:3]
for name in ("deaf_minute", "checks", "recount", "after_review", "quiet_edges"):
    print(f"\n=== {name}.py", flush=True)
    if name == "deaf_minute":
        import deaf_minute
        deaf_minute.main()
        print("mended, tag, second and false depth:", ", ".join(f"{t} {k} s {d:.0f} m" for (t, k), d in sorted(FAULTS.items())))
        every = [(z, r) for z, _ in deaf_minute.load(*sys.argv[1:3]).values() for r in deaf_minute.rests(z)]
        print(f"rests with or without codas: {len(every)}, {sum(b - a for _, (a, b) in every) / 3600:.1f} h")
    else:
        runpy.run_path(str(HERE / f"{name}.py"), run_name="__main__")
