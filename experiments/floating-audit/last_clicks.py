"""Do the wearer's marked clicks stop when the tag comes off? last_clicks.py clall.txt   prints times relative to the moments only"""
import sys

import numpy as np

import floating

c = {t: [] for t in floating.OFF}
with open(sys.argv[1]) as f:
    next(f)
    for line in f:
        _, s, tag, _ = line.split()
        if tag.strip('"') in c:
            c[tag.strip('"')].append(float(s))
near = 0
for t, off in floating.OFF.items():
    s = np.sort(c[t])
    near += abs(s[-1] - off) <= 70
    print(f"{t}: last marked click {s[-1] - off:+6.0f} s from the moment, {((s > off - 600) & (s <= off)).sum():5d} clicks in the ten minutes before, {(s > off).sum():4d} after")
print(f"within 70 s on {near} of {len(c)} tags")
