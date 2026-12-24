"""Second count for the T-1443 audit. Shares no code with audit.py or T-1443.
python3 -I recount.py RETAGGED.csv
"""
import csv, pathlib, random, sys
from collections import defaultdict
KNOWN = ("1+1+3", "5R1", "4R2", "10i", "5R2")
att = {}
for d in csv.DictReader(open(pathlib.Path(__file__).resolve().parents[1] / "behaviour-labels/deployments.csv")):
    att[d["tag"]] = (float(d["on_whale_s"]), float(d["off_whale_s"]))
tab = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig"))
       if r["Tag"] not in ("sw133b", "sw114a") and r["Focal"] in ("0.0", "1.0")]
for r in tab:
    day, month, year = r["Date"].split("-")
    r["day"] = (year, {"מרץ": 3, "מאי": 5}.get(month) or int(month), int(day))
    r["a"] = float(r["TsTo"]); r["b"] = r["a"] + float(r["Duration"])
    r["g"] = [float(r[f"ICI{i}"]) for i in range(1, int(r["nClicks"])) if i <= 40]
    r["k"] = r["guy_coda_type"] and (r["guy_coda_type"] if r["guy_coda_type"] in KNOWN else "other")
    r["me"] = r["Focal"] == "1.0"


def twin(p, q):
    return p["nClicks"] == q["nClicks"] and max(map(lambda u, v: abs(u - v), p["g"], q["g"]), default=0) <= .002


cases = []
for tag in sorted({r["Tag"] for r in tab}):
    line = sorted((r for r in tab if r["Tag"] == tag), key=lambda r: r["a"])
    last, between = None, []
    for r in line:
        if not r["me"]:
            between.append(r)
            continue
        if last and 1 <= r["a"] - last["b"] <= 20:
            after = [o for o in between if o["a"] > last["b"]]
            done = [o for o in after if o["b"] <= r["a"] - .5]
            # any other voice still sounding in the last half second, whenever it began
            busy = any(not o["me"] and o["a"] < r["a"] and o["b"] > r["a"] - .5 for o in line)
            if done and not busy and last["k"] and done[-1]["k"] and r["k"]:
                on, off = att["sw" + r["day"][0][2:] + "_" + tag[2:]]
                bad = last["a"] < on or r["b"] > off
                bad |= any(o["me"] and o["Tag"] != tag and o["day"] == r["day"] and (twin(o, r) or twin(o, last)) for o in tab)
                bad |= any(o["me"] and abs(o["a"] - done[-1]["a"]) <= 2 and twin(o, done[-1]) for o in line)
                cases.append((tag, last["k"], done[-1]["k"], r["k"], bad))
        last, between = r, []
rng = random.Random(5)
for name, use in (("all", cases), ("kept", [c for c in cases if not c[4]])):
    print(name, len(use), "X=H", sum(c[2] == c[3] for c in use), "X=P", sum(c[1] == c[3] for c in use),
          "X=H but not P", sum(c[2] == c[3] != c[1] for c in use), "of", sum(c[1] != c[2] for c in use), "with H not P")
    for label, key in (("tag and P", lambda c: c[:2]), ("tag", lambda c: c[0])):
        box = defaultdict(list)
        for c in use:
            box[key(c)].append(c)
        sims = []
        for _ in range(20000):
            m = 0
            for v in box.values():
                h = [c[2] for c in v]
                rng.shuffle(h)
                m += sum(a == c[3] for a, c in zip(h, v))
            sims.append(m)
        seen = sum(c[2] == c[3] for c in use)
        print(f"   shuffled inside {label}: expected {sum(sims)/len(sims):.2f}, excess {seen-sum(sims)/len(sims):+.2f}, "
              f"p {(1+sum(s >= seen for s in sims))/20001:.3f}")
