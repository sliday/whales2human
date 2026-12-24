"""Check 7 of plan.md: the planned score without tracks that end while the noise rises by 3 dB or more.

    python3 quiet.py DATA noise.csv SITE [SITE ...]"""
import csv
import sys

import numpy as np

import joint_silence as js


def main(data, noise, sites):
    F, _ = js.load(data, sites)
    loud = [(js.start(q["file"][5:-5]) + float(q["end"]), q["day"]) for q in csv.DictReader(open(noise)) if float(q["after"]) - float(q["before"]) >= 3]
    G, gone = [], 0
    for day, x, y, z in F:
        k = np.array([(v, day) not in loud for v in y])
        gone += (~k).sum()
        if k.sum() > 1:
            G.append((day, x[k], y[k], z[k]))
    print(f"{gone} tracks left out")
    for name, k in (("ends within 5 minutes", {}), ("ends within 2 minutes", dict(near=120.0)), ("begun 15 minutes apart or more", dict(band=(900, 1e9)))):
        print(name + ":", js.text(js.result(*js.tables(G, [f[2] for f in G], **k)[1:])))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
