"""After a comment by @abarsegov on #2023, not planned: how deep was the wearer when its flukes were photographed? depth_check.py PHOTOGRAPHS S19A S06_FOLDER"""
import csv, datetime, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.io import loadmat
sys.path.insert(0, str(Path(__file__).resolve().parent))
import clocks as ck
import photographs as ph

# tag clock less camera clock in seconds, middle of the fits of clocks.txt, whole hours of TagOnTime put right
CAMERA = {"2014-04-16": -3, "2014-04-24": -7, "2014-04-29": 5, "2015-03-02": 40, "2015-03-19": 194, "2015-03-26": 196, "2015-03-31": 162, "2015-04-01": 160, "2015-04-07": 165, "2015-04-10": 165}
HOUR = {"sw078a", "sw090b", "sw091a", "sw091b", "sw097a", "sw100a", "sw100b"}

if __name__ == "__main__":
    D = ph.dives(ph.rows(sys.argv[1])); on, who = {}, defaultdict(Counter)
    for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
        if r["Tag"][2:5] in ck.YEAR and r["TagOnTime"].count(":") == 2:
            h, m, s = (int(float(x)) for x in r["TagOnTime"].split(":")); on[r["Tag"]] = h * 3600 + m * 60 + s + 3600 * (r["Tag"] in HOUR)
            if r["Focal"] not in ("", "0", "0.0"):
                who[r["Tag"]][r["IDN"]] += 1
    for a, b, z in ck.SOUND:
        on[b] = on[a] + z
    count = Counter()
    for k in sorted(on):
        d = (datetime.date(ck.YEAR[k[2:5]], 1, 1) + datetime.timedelta(int(k[2:5]) - 1)).isoformat()
        if d not in CAMERA or not who[k]:
            continue
        m = loadmat(next(Path(sys.argv[3]).rglob(f"sw{ck.YEAR[k[2:5]] % 100}_{k[2:]}prh*.mat")), variable_names=["p", "fs"]); fs = float(m["fs"].ravel()[0]); p = m["p"].ravel().astype(float); b = ck.starts(sys.argv[3], k); w = who[k].most_common(1)[0][0]
        after, more = ck.LOST.get(k, (np.inf, 0))
        for q in D:
            if q[0] != w or q[1] != d:
                continue
            t = q[2] + CAMERA[d] - on[k]; at = t - more * (t > after + more)                 # second of the depth record
            if not 60 <= at <= len(p) / fs - 120:
                count["before or after the record"] += 1; continue
            near = p[int((at - 60) * fs):int((at + 60) * fs)]; gap = np.abs(b - t).min() if len(b) else np.inf
            kind = "starts a dive to 100 m within 10 s" if gap <= 10 else "all the time deeper than 20 m" if np.nanmin(near) > 20 else "near the surface, no dive to 100 m begins"
            count[kind] += 1
            if kind.startswith("all the time"):
                print(f"{d} {k} whale {w} photographed at {datetime.timedelta(seconds=q[2])}: least depth within a minute {np.nanmin(near):.1f} m, next deep dive begins {(b - t)[np.abs(b - t).argmin()]:+.0f} s away")
    print("photographed dives of wearers on the ten days:", dict(count))
