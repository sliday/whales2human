"""No repair is claimed for size_reply.py. This only shows how much the strict reading would matter: the count
of finished non-wearer codas (experiments/size_reply.py:180, :219) knows that a coda with clicks on both sides
of t0 is still going on. Here such a coda is counted too (its known clicks are a coda for all one knows at t0).

    python check_103.py REPO DATA"""
import importlib.util, sys
from pathlib import Path

s = importlib.util.spec_from_file_location("a", Path(__file__).resolve().parent.parent / "adapters" / "103.py")
A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
T = A.load(*sys.argv[1:3]); m = T["m"]
for name in ("published", "strict"):
    cases, moved = [], 0
    for k in sorted(T["streams"]):
        if T["tagdate"][k[0]] not in m.DEV: continue
        for e in m.build(T["streams"][k]):
            if e["reason"]: continue
            e["date"] = T["tagdate"][k[0]]
            if name == "strict":
                more = sum(c.focal == 0 and c.complete and c.start <= e["t0"] < c.end for c in T["streams"][k] if c is not e["c"])
                e["x"][3] += more; moved += more > 0 and e["y"] is not None
            cases.append(e)
    bd = m.known(cases); dates = [d for d in m.DEV if bd.get(d)]; res = m.lodo(bd, dates); dom = max(dates, key=lambda d: len(bd[d]))
    rest = [d for d in dates if d != dom]
    print(name, "rows", sum(map(len, bd.values())), "changed", moved, "gain %+.9f" % m.mean_gain(res), "coef>0", sum(r["coef"] > 0 for r in res.values()),
          "MH %+.9f" % m.mh_tag(bd, dates), "verdict", m.verdict(bd, dates, res, 0.0, m.lodo(bd, rest)))
