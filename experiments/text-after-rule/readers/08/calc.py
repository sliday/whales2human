"""Packet 08: could both opening pairs of a marked coda be surface reflections? Usage: calc.py DATA_FOLDER"""
import csv, hashlib, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.io import loadmat

DATA, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent
PANEL = ("106a 106b 114a 114b 119a 119b 061b 078a 078b 078c 085a 090a 090b 091a 091b 097a 100a 100b 103a 115b 133a").split()
YEAR = {"106": 14, "114": 14, "119": 14, "103": 16, "115": 16, "133": 16}
GROUP = {"091": "090", "100": "097"}                       # neighbouring dates share one group
SKIP = {"091a": 6432.0, "078c": 16346.0}
CSV = DATA / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"

assert hashlib.sha256(CSV.read_bytes()).hexdigest() == "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
pins = dict(reversed(l.split()) for l in open(HERE / "tables/experiments__inputs.sha256") if l.strip())
span = {r["tag"].split("_")[1]: (float(r["on_whale_s"]) + 30, float(r["off_whale_s"]) - 30)
        for r in csv.DictReader(open(HERE / "tables/experiments__behaviour-labels__deployments.csv"))}

focal, not_focal = [], Counter()
for line, r in enumerate(csv.DictReader(open(CSV, newline="", encoding="utf-8")), start=2):
    tag, n = r["Tag"].strip()[2:], int(r["nClicks"])
    if not (r["Focal"] == "1.0" and r["Whale"] == "1"):
        continue
    if not 4 <= n <= 41:
        not_focal[tag in PANEL and "focal row outside 4-41 clicks"] += 1
        continue
    focal.append(dict(line=line, tag=tag, day=tag[:3], n=n, t=float(r["TsTo"]), g=[float(r[f"ICI{k}"]) for k in range(1, n)]))
partners = defaultdict(list)
for r in focal:
    partners[r["day"], r["n"]].append(r)


def duplicate(r):
    return any(q["tag"] != r["tag"] and all(abs(a - b) <= 0.002 for a, b in zip(q["g"], r["g"]))
               for q in partners[r["day"], r["n"]])


fate, calls = Counter(), defaultdict(list)
fate["focal row outside 4-41 clicks"] = not_focal["focal row outside 4-41 clicks"]
for tag in PANEL:
    name = f"sw{YEAR.get(tag[:3], 15)}_{tag}prh10.mat"
    path = DATA / "S06" / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pins["S06/" + name], name
    m = loadmat(path, variable_names=["p", "fs"])
    p = np.asarray(m["p"], float).ravel()
    assert float(np.ravel(m["fs"])[0]) == 10
    lo, hi = span[tag]
    for r in (r for r in focal if r["tag"] == tag):
        g = r["g"]
        t1 = r["t"]; t2 = t1 + g[0]; t3 = t2 + g[1]; t4 = t3 + g[2]
        i1, i3 = math.floor(10 * t1), math.floor(10 * t3)
        if not all(math.isfinite(x) and x > 0 for x in g):
            fate["gap not positive"] += 1
        elif duplicate(r):
            fate["same focal coda on another tag"] += 1
        elif not (t1 >= lo and t4 < hi):
            fate["outside attached span"] += 1
        elif tag in SKIP and t4 >= SKIP[tag] - 30 and t1 <= SKIP[tag] + 30:
            fate["touches a clock skip"] += 1
        elif not (i3 < len(p) and math.isfinite(p[i1]) and math.isfinite(p[i3])):
            fate["no pressure"] += 1
        elif p[i1] < 1 or p[i3] < 1:
            fate["shallower than 1 m"] += 1
        else:
            fate["eligible"] += 1
            calls[tag].append(dict(r, p1=float(p[i1]), p3=float(p[i3]), d1=g[0], d3=g[2]))


def band_fit(d, p, L):
    return max(0.0, 2 * p - 2 * L - 4) / 1550 - 0.002 <= d <= (2 * p + 4) / 1450 + 0.002


def depth_fit(d, p, L):
    return 725 * (d - 0.002) - 2 <= p <= L + 2 + 775 * (d + 0.002)


def score(L):
    rows, disagree, singles = [], 0, 0
    for tag in PANEL:
        c = sorted(calls[tag], key=lambda r: (r["t"], r["line"]))
        n = len(c)
        if n < 2:
            singles += n
            continue
        one = np.array([[band_fit(a["d1"], b["p1"], L) for b in c] for a in c])
        three = np.array([[band_fit(a["d3"], b["p3"], L) for b in c] for a in c])
        alt = np.array([[depth_fit(a["d1"], b["p1"], L) and depth_fit(a["d3"], b["p3"], L) for b in c] for a in c])
        both = one & three
        disagree += int((both != alt).sum())
        for i, r in enumerate(c):
            rows.append(dict(r, both=bool(both[i, i]), first=bool(one[i, i]),
                             c_both=(int(both[i].sum()) - int(both[i, i])) / (n - 1),
                             c_first=(int(one[i].sum()) - int(one[i, i])) / (n - 1)))
    out = dict(openings=len(rows), tags=len({r["tag"] for r in rows}), singleton_calls_dropped=singles, depth_check_disagreements=disagree)
    for name in ("both", "first"):
        dates = defaultdict(list)
        for r in rows:
            dates[r["day"]].append((r[name], r["c_" + name]))
        dates = {d: np.mean(v, axis=0) for d, v in dates.items()}
        groups = defaultdict(list)
        for d, v in dates.items():
            groups[GROUP.get(d, d)].append(v)
        groups = {k: np.mean(v, axis=0) for k, v in groups.items()}
        gain = {k: float(v[0] - v[1]) for k, v in groups.items()}
        vals = list(gain.values())
        logo = {k: float(np.mean([x for q, x in gain.items() if q != k])) for k in gain}
        tot = np.mean(list(groups.values()), axis=0)
        out[name] = dict(hits=sum(r[name] for r in rows), expected_hits=sum(r["c_" + name] for r in rows),
                         fraction=float(tot[0]), control=float(tot[1]), gain=float(np.mean(vals)),
                         leave_one_group_out=[min(logo.values()), max(logo.values())], groups=len(gain),
                         group_fraction={k: float(v[0]) for k, v in groups.items()}, group_control={k: float(v[1]) for k, v in groups.items()},
                         group_gain=gain)
    out["calls_by_date"] = dict(Counter(r["day"] for r in rows))
    return out, rows


res = dict(fate=dict(fate), eligible_by_tag={t: len(calls[t]) for t in PANEL})
res["L15"], rows15 = score(15.0)
res["L5"], rows5 = score(5.0)
show = lambda r, L: dict(line=r["line"], tag=r["tag"], t=r["t"], n=r["n"], ICI1=r["d1"], ICI3=r["d3"], p1=round(r["p1"], 3), p3=round(r["p3"], 3),
                         band1=[round(max(0, 2 * r["p1"] - 2 * L - 4) / 1550 - .002, 6), round((2 * r["p1"] + 4) / 1450 + .002, 6)],
                         band3=[round(max(0, 2 * r["p3"] - 2 * L - 4) / 1550 - .002, 6), round((2 * r["p3"] + 4) / 1450 + .002, 6)])
res["example_failing"] = show(next(r for r in rows15 if not r["both"]), 15)
res["hits_L15"] = [show(r, 15) for r in rows15 if r["both"]][:12]
b = res["L15"]["both"]
rule = dict(size=res["L15"]["openings"] >= 100 and b["groups"] >= 6, gain=b["gain"] >= 0.02,
            leave_one_out=b["leave_one_group_out"][0] > 0, positive_at_5m=res["L5"]["both"]["gain"] > 0)
res["rule"] = rule
res["verdict"] = "inconclusive" if not rule["size"] else ("prediction met" if all(rule.values()) else "Fail")
print(json.dumps(res, indent=1))
