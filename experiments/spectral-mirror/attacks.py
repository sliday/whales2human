"""python3 -I attacks.py OUT   The attacks named in plan.md, then a recount that shares no code with score.py."""
import importlib.util, math, pickle, sys
from collections import defaultdict
from pathlib import Path
sp = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py")); s = importlib.util.module_from_spec(sp); sp.loader.exec_module(s)
f = s.F["spectrum"]; R = s.load("Remote"); T = s.triples(R)
def line(label, T, adj=True):
    e = s.summary(T, f, adj); print(f"{label:34s} n {len(T):3d}  {e[0]:+.3f} [{e[1]:+.3f}, {e[2]:+.3f}]")
line("score", T); line("no waiting-time term", T, False)
line("without 222 and 223", [t for t in T if t["enc"] not in ("CETI23-222", "CETI23-223")])
day = {f"CETI23-{n}" for n in (213, 222, 223, 224, 225)}
line("213, 222-225 as one day", [dict(t, enc="day" if t["enc"] in day else t["enc"]) for t in T])
for w in (5, 30): line(f"waits up to {w} s", s.triples(R, w))
for g in sorted({t["enc"] for t in T}): line("without " + g, [t for t in T if t["enc"] != g])
line("2018 and 2022-23 together", T + s.triples(s.load("S04")))
# recount in plain Python
num = den = xn = xd = xx = 0.0; count = 0
for rec, v in pickle.load(open(f"{sys.argv[1]}/Remote.pkl", "rb")).items():
    v = sorted((c for c in v if c["rel"] and c["snr"] >= 10), key=lambda c: c["t"])
    for i, p in enumerate(v):
        q = next((c for c in v[i + 1:] if abs(c["ipi"] - p["ipi"]) < .1), None)
        if q is None or abs(q["ipi"] - p["ipi"]) > .05: continue
        mid = [a for a in v if p["end"] <= a["t"] and a["end"] <= q["t"] and min(abs(a["ipi"] - p["ipi"]), abs(a["ipi"] - q["ipi"])) >= .1
               and a["t"] - p["end"] <= 15 and q["t"] - a["end"] <= 15]
        for a in mid:
            n = d = 0.0
            for x, y, z in zip(map(float, p["s"]), map(float, q["s"]), map(float, a["s"])): g = z - (x + y) / 2; n += (y - x) * g; d += g * g
            w1, w2 = a["t"] - p["end"], q["t"] - a["end"]; h = (w1 - w2) / (w1 + w2 + 1e-9); n /= len(mid); d /= len(mid)
            num += n; den += d; xn += h * n; xd += h * d; xx += h * h * d; count += 1
print("recount", count, "triples, k %+.6f" % ((num * xx - xn * xd) / (den * xx - xd * xd)), "score %+.6f" % s.est(*s.parts(T, f)))
