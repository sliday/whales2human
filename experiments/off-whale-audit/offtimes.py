"""Do the times in cut.py fit the records? The two checks of plan.md, for the 25 tags that recorded on after they had come off.

  python3 offtimes.py S06 clall.txt

S06 is the folder with the `prh` files, clall.txt the click list of S429C. Needs numpy and scipy.
"""
import csv
import re
import sys
from pathlib import Path

import numpy as np
import scipy.io

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cut

FAULTS = {"133b": 20000, "134a": 25000}                            # s, the late false spikes of pressure are passed over (#1927)


def still_rise(file, tag):
    """(last 10 s below 5 m, start of the still rise that leads to it, depth there), in seconds and metres."""
    m = scipy.io.loadmat(file, squeeze_me=True, variable_names=["p", "fs", "pitch", "roll"])
    p, pitch, roll, w = m["p"].astype(float), m["pitch"], m["roll"], int(10 * float(m["fs"]))
    n = len(p) // w
    g = np.c_[-np.sin(pitch), np.cos(pitch) * np.sin(roll), np.cos(pitch) * np.cos(roll)][:n * w].reshape(n, w, 3)
    G = np.nanmedian(g, 1)
    G /= np.linalg.norm(G, axis=1)[:, None]
    angle = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))
    spread = np.nanpercentile(angle(g, G[:, None]), 90, axis=1)
    z = np.nanmedian(p[:n * w].reshape(n, w), 1)
    deep = np.flatnonzero(z > 5)
    last = deep[deep * 10 < FAULTS.get(tag, np.inf)][-1]
    speed = np.r_[0, np.diff(z)] / 10
    mean = np.median(G[max(0, last - 5):last + 1], 0)
    mean /= np.linalg.norm(mean)
    j = last
    while j > 0 and -.45 < speed[j] < -.08 and spread[j] < 12 and angle(G[j], mean) < 25:
        j -= 1
    return last * 10, (j + 1) * 10 if j < last else None, z[min(j + 1, last)]


def main(folder, clicks):
    table = {r["tag"].split("_")[1]: float(r["off_whale_s"]) for r in csv.DictReader(open(cut.HERE.parent / "behaviour-labels/deployments.csv"))}
    off, last = cut.times(), {}
    for line in open(clicks):
        m = re.match(r'\S+ (\S+) "(sw1[456]_\d+[a-z]+)"', line)
        if m and (name := cut.CLICKS_OF.get(m[2], m[2])):
            last[name.split("_")[1]] = max(last.get(name.split("_")[1], 0), float(m[1]))
    print("tag   T-1632 s   used s | last below 5 m   still rise from   after T-1632   depth m | last click of the wearer, after T-1632")
    for file in sorted(Path(folder).glob("*prh*.mat")):
        tag = re.match(r"sw\d\d_(\d+[a-z])", file.name)[1]
        if tag in off:
            end, rise, depth = still_rise(file, tag)
            r = f"{rise:12d} {rise - table[tag]:+14.0f} {depth:9.0f}" if rise else f"{'came off at the surface':>37s}"
            c = f"{last[tag]:10.0f} {last[tag] - table[tag]:+8.0f}" if tag in last else "not listed"
            print(f"{tag} {table[tag]:9.0f} {off[tag]:8.0f} | {end:14d} {r} | {c}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    main(*sys.argv[1:])
