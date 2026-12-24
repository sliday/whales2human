"""Numbers of the discovery pages that no command prints, computed again. Plan: plan.md, step 4.

python3 -I experiments/discovery-numbers/recount.py INPUTS      standard library, shares no code with the programs of the pages
"""
import csv
import hashlib
import html
import io
import random
import re
import statistics
import sys
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

csv.field_size_limit(10 ** 9)
D = Path(sys.argv[1])
SHA = {"S01/sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
       "S01/DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       "S02/pacific_coda_data.csv": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "S03/codasp.galapagos.20260423.csv": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
       "S05/Haifa_annotations.csv": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
       "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       "S28V/rsos211737_si_002.xlsx": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
       "S19/IDcallR_SpermWhaleCodas.csv": "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"}


def pinned(name):
    raw = (D / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA[name]:
        sys.exit(f"refused: {name} is not the pinned file")
    return raw


def table(name):
    raw = pinned(name)
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def gaps(r, n):
    return [float(r[f"ICI{k}"] or 0) for k in range(1, n)]


# W01 on one call: None if not eligible, else click of the forecast (0 without one)
def w01(g):
    if len(g) < 8 or min(g[:8]) < .015 - 1e-8 or max(g[:2]) > .23 + 1e-7:
        return None
    k = int(g[1] > g[0])
    pace = statistics.median(g[k + 1:k + 7] if g[k] >= .1 - 1e-10 else g[:6])
    if not .03 <= pace <= .06:
        return None
    return next((i + 1 for i in range(8, len(g) + 1) if g[i - 1] >= .1 - 1e-10), 0)


print("## ending-2005-2012")
rows = table("S01/DominicaCodas.csv")
part = [r["Date"].replace("-", "/").split("/") for r in rows]
print("rows", len(rows), "| years 2005 to 2012:", sum(2005 <= int(p[2]) <= 2012 for p in part), "| other years:", sum(int(p[2]) > 2012 for p in part))
print("both leading parts 12 or less, slash dates:", sum(int(p[0]) <= 12 and int(p[1]) <= 12 and "/" in r["Date"] for p, r in zip(part, rows)),
      "| with dash dates:", sum(int(p[0]) <= 12 and int(p[1]) <= 12 for p in part))
for old in (True, False):
    c = Counter(int(r["nClicks"]) for r, p in zip(rows, part) if (int(p[2]) <= 2012) == old and w01(gaps(r, int(r["nClicks"]))) is not None)
    print("eligible by clicks", "2005-2012" if old else "later", dict(sorted(c.items())))
dates = {tuple(map(int, d.split("-"))) for d in ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31")}
dev = [r for r, p in zip(rows, part) if (int(p[2]), int(p[1]), int(p[0])) in dates]
talk = table("S01/sperm-whale-dialogues.csv")
near = defaultdict(list)
for r in talk:
    near[int(r["nClicks"])].append(gaps(r, int(r["nClicks"])))
for limit in (1e-9, 1e-6, 1e-4, 1e-3):
    print(f"development-date rows {len(dev)}, with the same clicks and gaps in the dialogue table within {limit}:",
          sum(any(max(map(lambda a, b: abs(a - b), gaps(r, int(r["nClicks"])), h)) <= limit for h in near[int(r["nClicks"])]) for r in dev if int(r["nClicks"]) > 1))
print("rows of 26/03/2015:", sum(r["Date"] == "26/03/2015" for r in rows))
MAP = {"sw106": "16 Apr", "sw114": "24 Apr", "sw119": "29 Apr", "sw061": "2 Mar", "sw078": "19 Mar", "sw085": "26 Mar", "sw090": "31 Mar"}
LAUNCH = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b", "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"}
seen, tally, short, miss = defaultdict(list), Counter(), Counter(), []
for r in talk:
    n = int(r["nClicks"])
    t = [0.]
    for x in gaps(r, n):
        t.append(t[-1] + x)
    g = [b - a for a, b in zip(t, t[1:])]
    k = w01(g)
    tag = r["REC"][:6]
    if k is None:
        continue
    twin = any(tag != q and max(abs(a - b) for a, b in zip(g, h)) < .002 for q, h in seen[tag[:5], n])
    seen[tag[:5], n].append((tag, g))
    if k:
        hit = n - k <= 2
        if n >= 12:
            tally["triggers"] += 1
            tally["hits"] += hit
            if not twin:
                where = "launch tags" if tag in LAUNCH else "other tags"
                tally[where] += 1
                tally[where + " hits"] += hit
            if not hit:
                miss.append((r["REC"], n, k, n - k, round(float(r["TsTo"]))))
        else:
            short["fired"] += 1
            short["hits"] += hit
print("12 clicks or more:", dict(tally), "| 9 to 11 clicks:", dict(short))
print("misses (recording, clicks, forecast at, left, TsTo):", miss)

print("## closing")


def pace(g):
    k = int(g[1] > g[0])
    return statistics.median(g[k + 1:k + 7] if g[k] >= .1 - 1e-10 else g[:6])


def matched(calls, loose_pace=False, loose_gap=False):
    """W01 against up to three peers of the date. loose_pace lets peers in that miss the pace range, loose_gap those whose own
    gap at the forecast click is long already. Returns forecasts, hits, matched, matched hits, expected."""
    out, days = [0, 0, 0, 0, 0.], defaultdict(list)
    for day, g in calls:
        days[day].append(g)
    for group in days.values():
        for g in group:
            k = w01(g)
            if not k:
                continue
            k -= 1                                          # gaps up to the forecast
            hit = len(g) - k <= 2
            out[0] += 1
            out[1] += hit
            peers = []
            for h in group:
                if h is g:                                  # a call is not its own peer
                    continue
                if w01(h) is None and not (loose_pace and len(h) >= 8 and min(h[:8]) >= .015 - 1e-8 and max(h[:2]) <= .23 + 1e-7):
                    continue
                if len(h) < k or max(h[7:k - 1] if loose_gap else h[7:k], default=0) >= .1:
                    continue
                dt, dp = abs(sum(h[:k]) - sum(g[:k])), abs(pace(h) - pace(g))
                if dt <= .1 and dp <= .01:
                    peers.append((dt + 4 * dp, len(h) - k <= 2))
            near = [x for _, x in sorted(peers, key=lambda x: x[0])[:3]]
            if near:
                out[2] += 1
                out[3] += hit
                out[4] += sum(near) / len(near)
    return f"{out[1]}/{out[0]}, matched {out[3]}/{out[2]} against {out[4]:.2f}"


def trimmed(r):
    g = [float(v or 0) for k, v in r.items() if k.startswith("ICI")]
    while g and not g[-1]:
        g.pop()
    return g


pac = table("S02/pacific_coda_data.csv")
sea = [(r["date"], trimmed(r)) for r in pac]
print("Pacific as published:", matched(sea))
print("Pacific, a peer may miss the pace range:", matched(sea, loose_pace=True))
print("Pacific, a peer's own gap at the forecast click may be long:", matched(sea, loose_gap=True))
birth, times = [], defaultdict(Counter)
for r in table("S05/Haifa_annotations.csv"):
    t, g = [Decimal(r["TfS"])], []
    for k in range(1, 40):
        g.append(Decimal(r[f"ICI{k}"]))
    while g and not g[-1]:
        g.pop()
    for x in g:
        t.append(t[-1] + x)
    birth.append((r["Recording"], t, [round(float(x), 7) for x in g]))
    times[r["Recording"]].update(set(t))
print("birth as published:", matched([("birth", g) for _, _, g in birth]))
print("birth without rows that share a time with another row:",
      matched([("birth", g) for rec, t, g in birth if all(times[rec][x] == 1 for x in t)]))

print("## closing-retagged")
again, seen = [], defaultdict(list)
for r in table("S19A/retag.csv"):
    n = int(r["nClicks"])
    if r["Tag"] not in LAUNCH or n < 9 or any((r.get(f"ICI{k}") or "").strip().lower() in ("", "nan") for k in range(1, n)):
        continue
    g = gaps(r, n)
    if any(r["Tag"] != q and max(abs(a - b) for a, b in zip(g, h)) < .002 for q, h in seen[r["Tag"][:5], n]):
        continue
    seen[r["Tag"][:5], n].append((r["Tag"], g))
    again.append(g)
for name, group in (("before the check for later zero gaps", again), ("after it", [g for g in again if min(g) > 0])):
    k = [w01(g) for g in group]
    print(name + ":", sum(x is not None for x in k), "eligible,", sum(bool(x) for x in k), "forecasts")

print("## paired-starts")
line = {k: r for k, r in enumerate(talk, 2)}
one, two = line[1917], line[1918]
lag = 1000 * (float(two["TsTo"]) - float(one["TsTo"]))
late = 1000 * float(one["ICI1"]) - lag
print(f"rows 1917/1918: lag {lag:.2f} ms, earlier voice's second click {late:.2f} ms after the later start")
before = max((r for r in talk if r["REC"][:6] == two["REC"][:6] and r["Whale"] == two["Whale"] and float(r["TsTo"]) < float(two["TsTo"])
              and float(two["TsTo"]) - float(r["TsTo"]) < 16), key=lambda r: float(r["TsTo"]))
g = [1000 * x for x in gaps(before, int(before["nClicks"]))]
print(f"previous call of the later voice: first gap {g[0]:.2f} ms, longest of the first four {max(g[:4]):.2f}, cue late by {late - g[0]:.2f} and {late - max(g[:4]):.2f} ms")

own = next(r for r in table("S19A/retag.csv") if r["REC"] == "sw085a002_9376" and r["nClicks"] == "5" and abs(float(r["IPI2"]) - float(r["IPI1"])) > 1)
print("clicks of row 1784 with an IPI, ms:", *(f"{float(own[f'IPI{k}']):.2f}" for k in range(1, 6)))

print("## smooth-cut")
for k in (477, 1844, 3056, 3219):
    print("S01 line", k, line[k]["REC"], line[k]["nClicks"], "clicks")

print("## galapagos-clan-mixture")
n3 = Counter(sum(float(v or 0) > 0 for k, v in r.items() if k.startswith("ICI")) + 1 for r in table("S03/codasp.galapagos.20260423.csv"))
whole = sum(n3.values())
print("S03 share with 3, 4, 5 clicks:", *(f"{n3[k] / whole:.4f}" for k in (3, 4, 5)), "of", whole)
y = Counter(r["clan_name"] for r in pac if r["loc"] == "GAL" and r["date"].startswith("1999"))
print("1999 Galapagos:", dict(y), f"SI {y['SI'] / sum(y.values()):.3f}")

print("## fourth-click-new-encounters")
z = zipfile.ZipFile(io.BytesIO(pinned("S28V/rsos211737_si_002.xlsx")))
words = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", x))) for x in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
head, kept, copies, bad, days = None, [], 0, 0, defaultdict(set)
views = defaultdict(list)
for row in re.findall(r"<row .*?</row>", z.read("xl/worksheets/sheet2.xml").decode(), re.S):
    got = {c: words[int(v)] if 't="s"' in o else v for c, o, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)><v>([^<]*)</v>', row)}
    if head is None:
        head = got
        continue
    r = {name: got.get(c, "") for c, name in head.items()}
    y = int(r["Year"])
    if 2005 <= y <= 2016:
        continue
    era, n = y >= 2018, int(r["NumClicks"])
    days[era].add((y, r["Month"], r["Day"], r["LocName"]))
    g = [float(r.get(f"ICI{k}") or 0) for k in range(1, 12)]
    while g and not g[-1]:
        g.pop()
    if len(g) != n - 1 or min(g) <= 0:
        bad += 1
        continue
    key = y, r["Month"], r["Day"], r["LocName"], n
    if any(rec != r["REC"] and max(abs(a - b) for a, b in zip(g, h)) < .002 for rec, h in views[key]):
        copies += 1
        continue
    views[key].append((r["REC"], g))
    kept.append((era, r["LocName"], n, [round(x, 7) for x in g], r["CodaType"] if "CodaType" in r else ""))
print("date keys", len(days[False]), len(days[True]), "| bad", bad, "copies", copies, "| kept", sum(not k[0] for k in kept), sum(k[0] for k in kept))
mild = [k for k in kept if k[2] > 3 and min(k[3][:2]) >= .22 and .015 <= k[3][2] < .16 and k[3][2] >= (k[3][0] + k[3][1]) / 6]
print("mild", len(mild), "with exactly five clicks", sum(k[2] == 5 for k in mild), "| 11 or 12 clicks kept", sum(k[2] > 10 for k in kept))
print("mild by place, reaching seven:", {p: f"{sum(k[2] >= 7 for k in mild if k[1] == p)}/{sum(k[1] == p for k in mild)}" for p in sorted({k[1] for k in mild})})

print("## balearic-pace")
# weights of the model as the committed training lock gives them
m = dict(b=(-.25792574635445126, 1.0235172507637038, .16341935957077008), x=(.3133533495410966, -.01261100946930025),
         sx=(.15765602589517727, .04007800018335505), y=.1719625, sy=.05846455910657242)
rows = [r for r in table("S19/IDcallR_SpermWhaleCodas.csv") if r["recloc"] == "BAL"]
link = {}


def root(x):
    while link.setdefault(x, x) != x:
        x = link[x]
    return x


for r in rows:
    link[root(("day", r["date"]))] = root(("group", r["grpvar"]))
print("rows", len(rows), "| days", len({r["date"] for r in rows}), "| components", len({root(("day", r["date"])) for r in rows}))
same = defaultdict(list)
for r in rows:
    same[tuple(v for k, v in r.items() if k != "codanum")].append(int(r["codanum"]))
print("equal rows, first and second copy:", *(f"{a}={b}" for a, b in (v for v in same.values() if len(v) == 2)))
for name in ("all", "without the second copy of 31 July 2004"):
    seen, days, n = set(), defaultdict(list), 0
    for r in rows:
        key = tuple(v for k, v in r.items() if k != "codanum")
        if name != "all" and key in seen and r["date"] == "7/31/2004":
            continue
        seen.add(key)
        if int(r["nclicks"]) < 5:
            continue
        a, b, c, d = gaps(r, 5)
        n += 1
        new = max(0, m["y"] + m["sy"] * (m["b"][0] + m["b"][1] * ((a + b) / 2 - m["x"][0]) / m["sx"][0] + m["b"][2] * (b - a - m["x"][1]) / m["sx"][1]))
        days[r["date"]].append([1000 * abs(f - (c + d) / 2) for f in (b, (a + b) / 2, m["y"], max(0, 2 * b - a), new)])
    day = {k: [statistics.fmean(x) for x in zip(*v)] for k, v in days.items()}
    for label, of in (("component", lambda k: root(("day", k))), ("year", lambda k: k[-4:])):
        block = defaultdict(list)
        for k, v in day.items():
            block[of(k)].append(v)
        block = [[statistics.fmean(x) for x in zip(*v)] for v in block.values()]
        print(f"{name}: {n} codas, {len(block)} {label}s; second gap, early mean, median, old rule, new model:", *(f"{statistics.fmean(x):.2f}" for x in zip(*block)))
        if label == "component":
            gain = [v[2] - v[4] for v in block]
            draw = random.Random(1)
            many = sorted(statistics.fmean(draw.choices(gain, k=len(gain))) for _ in range(20000))
            print(f"  gain of the new model {statistics.fmean(gain):.2f} ({many[500]:.2f} to {many[19500]:.2f}), better in {sum(x > 0 for x in gain)}")
