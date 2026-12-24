"""Found after a comment by @abarsegov on #2023, not planned: two cameras whose clocks differ. two_cameras.py PHOTOGRAPHS S19A S06_FOLDER

A whale cannot lift its flukes for two dives within three minutes. Two fluke photographs of one whale that far apart are one dive seen by two clocks.
"""
import datetime, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import order as od
import photographs as ph

if __name__ == "__main__":
    R = ph.rows(sys.argv[1]); team = {r["day"]: r["team"] for r in R}; shots = defaultdict(set)
    for r in R:
        if r["part"].startswith("F") and r["whale"] not in ("", "0", "UNID"):
            shots[r["whale"], r["day"]].add(r["s"])
    gaps = sorted({(d, w, b - a) for (w, d), v in shots.items() for a in v for b in v if 30 <= b - a < 400})
    h = Counter(g // 20 * 20 for d, _, g in gaps if team[d] == "AU"); print("Team AU, 2014-2016. Time between fluke photographs of one whale on one day, s:", ", ".join(f"{k}-{k + 19}: {h[k]}" for k in range(20, 400, 20) if h[k]))
    S = [(datetime.date.fromisoformat(d).toordinal() - datetime.date(2015, 2, 13).toordinal(), g, d, w) for d, w, g in gaps if team[d] == "AU" and d[:4] == "2015" and 138 <= g <= 152]
    by = defaultdict(list)
    for n, g, d, w in S: by[d].append(g)
    print("138 to 152 s, by day:", {d: sorted(v) for d, v in by.items()}, "|", len({(d, w) for _, _, d, w in S}), "whale-days")
    x, y = np.array([[datetime.date.fromisoformat(d).toordinal() - datetime.date(2015, 2, 13).toordinal(), np.median(v)] for d, v in by.items()]).T; b, a = np.polyfit(x, y, 1)
    print(f"Straight line through the days: {a:.1f} s on 13 February, {b:+.2f} s a day. Carried on:", ", ".join(f"{d} {a + b * (datetime.date.fromisoformat(d).toordinal() - datetime.date(2015, 2, 13).toordinal()):.0f} s" for d in ("2015-03-02", "2015-03-19", "2015-03-26")))
    if len(sys.argv) > 3:
        import csv
        import clocks as ck
        on = {}
        for r in csv.DictReader(open(sys.argv[2], encoding="utf-8-sig")):
            if r["TagOnTime"].count(":") == 2:
                p, m, s = (int(float(q)) for q in r["TagOnTime"].split(":")); on[r["Tag"]] = p * 3600 + m * 60 + s
        on["sw078b"] = on["sw078a"] + 3600 + 1224.22
        for tag, d, second, whale in (("sw061b", "2015-03-02", 16 * 3600 + 30 * 60 + 20, "5586"), ("sw078b", "2015-03-19", 11 * 3600 + 47 * 60, "5133"), ("sw085a", "2015-03-26", 9 * 3600 + 37 * 60 + 17, "5151")):
            assert second in shots[whale, d]; z = on[tag] + ck.starts(sys.argv[3], tag) - second; main = {"sw061b": 40, "sw078b": 194, "sw085a": 196}[tag]
            print(f"   {d} {tag}: the photograph that did not fit is {z[np.abs(z - main).argmin()] - main:+.0f} s from its dive by the clock of the others")
    g = np.random.default_rng(20261223); K = lambda J: [j for j in J if od.KNIFE in j[:2]]; rest = lambda J: [j for j in J if od.KNIFE not in j[:2] and j[2][:4] != "2015"]
    print("Order of dives with gaps of 3 to 60 s only, which two clocks 142 to 157 s apart cannot make from whales less than 80 s apart:"); J = ph.joint(R, 3, 60)
    od.tell("   all", J, g); od.tell("   without Knife and without 2015", rest(J), g); od.tell("   2015 without Knife", [j for j in J if od.KNIFE not in j[:2] and j[2][:4] == "2015"], g); print("   Knife first in", sum(j[3] if j[0] == od.KNIFE else not j[3] for j in K(J)), "of", len(K(J)))
