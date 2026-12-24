"""Second calculation for T-1806. Shares no code with score.py or rivals.py.

Plain scans over every coda instead of bisection, times as fractions, the race
stepped in 1 ms instead of solved between bin edges, and the regression solved by
nested bisection instead of Newton steps.

  python3 -I check.py DIR CASES.csv     CASES.csv from score.py DIR --cases CASES.csv
"""
import csv
import hashlib
import math
import sys
from fractions import Fraction as F
from pathlib import Path

root, cases_file = Path(sys.argv[1]), Path(sys.argv[2])
VIEWS = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 134a".split()
raw = (root / "retagged.csv").read_bytes()
assert hashlib.sha256(raw).hexdigest() == \
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def good(text):
    try:
        x = float(text)
    except ValueError:
        return False
    return math.isfinite(x)


codas = []
for line, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), 2):
    if not good(r["TsTo"]) or not good(r["nClicks"]) or float(r["nClicks"]) < 3:
        continue
    gaps = [r["ICI%d" % k] for k in range(1, 41)][:int(float(r["nClicks"])) - 1]
    if not all(good(g) and float(g) > 0 for g in gaps):
        continue
    gaps = [F(g) for g in gaps]
    clicks = [F(r["TsTo"]) + sum(gaps[:i]) for i in range(len(gaps) + 1)]
    f = r["Focal"].strip()
    codas.append(dict(line=line, tag=r["Tag"].strip()[2:], rec=r["REC"].strip(), t=clicks[0],
                      clicks=clicks, gaps=gaps, wearer=None if not f else float(f) == 1,
                      who="tag" if f and float(f) == 1 else r["Whale"].strip(), bad=False))

# wearer codas claimed on two tags of one day
days = sorted({c["tag"][:3] for c in codas})
for day in days:
    tags = sorted({c["tag"] for c in codas if c["tag"][:3] == day})
    for x in tags:
        for y in tags:
            if x >= y:
                continue
            same = [(a, b) for a in codas if a["tag"] == x for b in codas if b["tag"] == y
                    and len(a["gaps"]) == len(b["gaps"])
                    and max(abs(p - q) for p, q in zip(a["gaps"], b["gaps"])) <= F(2, 1000)]
            if not same:
                continue
            whole = [round(float(b["t"] - a["t"])) for a, b in same]
            top = max(whole.count(w) for w in whole)
            common = next(w for w in whole if whole.count(w) == top)
            for a, b in same:
                if a["wearer"] and b["wearer"] and (
                        top < 5 or abs(b["t"] - a["t"] - common) <= F(3, 2)):
                    a["bad"] = b["bad"] = True

codas = [c for c in codas if c["tag"] in VIEWS]
recs = {}
for c in codas:
    recs.setdefault((c["tag"], c["rec"]), []).append(c)
for group in recs.values():
    group.sort(key=lambda c: (c["t"], c["line"]))
    end = group[-1]["t"]
    for c in group:
        before = [o["t"] for o in group if o["who"] == c["who"] and
                  (o["t"], o["line"]) < (c["t"], c["line"])]
        after = [o["t"] for o in group if o["who"] == c["who"] and
                 (o["t"], o["line"]) > (c["t"], c["line"])]
        c["last_gap"] = float(c["t"] - max(before)) if before else None
        c["back"] = bool(after) and min(after) - c["t"] < 30
        c["span"] = float(min(after) - c["t"]) if c["back"] else \
            30.0 if after else min(30.0, float(end - c["t"]))
        c["alone"] = not c["bad"] and not any(
            o["who"] != c["who"] and abs(o["t"] - c["t"]) <= 1 for o in group)


def copied(a, b, now):
    x, y = [t for t in a["clicks"] if t <= now], [t for t in b["clicks"] if t <= now]
    shared = len([1 for p in x if min((abs(p - q) for q in y), default=9) <= F(1, 500)])
    dx, dy = [q - p for p, q in zip(x, x[1:])], [q - p for p, q in zip(y, y[1:])]
    return shared >= 2 or (len(dx) == len(dy) >= 2 and
                           all(abs(p - q) <= F(1, 500) for p, q in zip(dx, dy)))


def situation(group, first, mark, test):
    now = first["t"] + 1
    later = [c for c in group if now < c["t"] <= now + 15]
    out = dict(test=test, tag=first["tag"], line=first["line"], cue=mark, t=first["t"],
               day=first["tag"][:3], next=later[0] if later else None, voices=[], fresh=False)
    for who in {c["who"] for c in group}:
        own = [c for c in group if c["who"] == who and c["t"] <= now]
        if own and now - own[-1]["t"] <= 30:
            out["voices"].append((own[-1]["wearer"], float(now - own[-1]["t"]), own[-1]["last_gap"]))
    if later and not later[0]["wearer"]:
        own = [c for c in group if c["who"] == later[0]["who"] and c["t"] <= now]
        out["fresh"] = not own or now - own[-1]["t"] > 30
    out["wait"] = float(later[0]["t"] - now) if later else 15.0
    return out


tests = []
C10 = F(1, 100)
for group in recs.values():
    for c in group:
        rest = [o for o in group if o is not c]
        lag = {id(o): o["t"] - c["t"] for o in rest}
        if c["wearer"] and not c["bad"]:
            others = [o for o in rest if not o["wearer"]]
            if any(-15 <= lag[id(o)] <= -C10 for o in others) and \
                    not any(abs(lag[id(o)]) < C10 for o in others):
                came = [o for o in others if C10 <= lag[id(o)] <= 1]
                true = [o for o in came if not copied(o, c, c["t"] + 1)]
                if true or not came:
                    tests.append(situation(group, c, 1 if true else 0, 1))
        if c["wearer"] and c["bad"]:
            continue
        if any(-1 <= lag[id(o)] <= 0 for o in rest):
            continue
        across = [o for o in rest if o["wearer"] != c["wearer"]]
        if any(abs(lag[id(o)]) < C10 for o in across):
            continue
        true = [o for o in across if C10 <= lag[id(o)] <= 1 and not copied(o, c, c["t"] + 1)
                and not o["bad"]]
        if true and any(-15 <= lag[id(o)] <= -C10 for o in across):
            tests.append(situation(group, c, 0.5 if c["wearer"] else -0.5, 2))
            tests[-1]["pair"] = (c, true[0])


def clock(rows, base=None):
    out = []
    for k in range(120):
        lo, hi = k / 4, (k + 1) / 4
        inside = [c for c in rows if lo <= c["span"] < hi]
        events = sum(c["back"] for c in inside)
        risk = sum(c["span"] >= lo for c in rows) - (len(inside) - events) / 2
        out.append((events / risk if risk > 0 else 0.0) if base is None
                   else (events + 10 * base[k]) / (risk + 10))
    return out


def middle(values):
    v = sorted(values)
    return (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2


clocks = {}
for day in {c["tag"][:3] for c in codas}:
    learn = [c for c in codas if c["tag"][:3] != day and c["alone"]]
    for wearer in (True, False):
        mine = [c for c in learn if c["wearer"] == wearer]
        cut = middle([c["last_gap"] for c in mine if c["last_gap"] is not None and c["last_gap"] <= 15])
        base = clock(mine)
        sort = {"fast": [], "slow": [], "new": []}
        for c in mine:
            g = c["last_gap"]
            sort["new" if g is None or g > 15 else "fast" if g <= cut else "slow"].append(c)
        clocks[day, wearer] = cut, {
            n: [-4 * math.log(1 - min(h, .99)) for h in clock(v, base)] + [0.0] for n, v in sort.items()}
    plain = [s for s in tests if s["test"] == 1 and s["cue"] == 0 and s["day"] != day]
    clocks[day] = sum(s["fresh"] for s in plain) / sum(s["wait"] for s in plain)

for s in tests:
    tracks = []
    for wearer, age, g in s["voices"]:
        cut, sets = clocks[s["day"], wearer]
        tracks.append((wearer, age, sets["new" if g is None or g > 15 else "fast" if g <= cut else "slow"]))
    alive, first = 1.0, {True: 0.0, False: 0.0}
    for ms in range(15000):
        x = (ms + .5) / 1000
        rate = {True: 0.0, False: clocks[s["day"]]}
        for wearer, age, curve in tracks:
            rate[wearer] += curve[min(int(4 * (age + x)), 120)]
        both = rate[True] + rate[False]
        if both:
            go = alive * (1 - math.exp(-both / 1000))
            first[True] += go * rate[True] / both
            first[False] += go * rate[False] / both
            alive -= go
    s["p"] = first[False] / (first[True] + first[False])


def slope(rows, use_clock):
    """Maximum likelihood by bisection on the two score equations."""
    data = [(not s["next"]["wearer"], s["cue"],
             math.log(min(max(s["p"], .01), .99) / (1 - min(max(s["p"], .01), .99))) if use_clock else 0)
            for s in rows]

    def level(b):
        lo, hi = -10.0, 10.0
        for _ in range(60):
            a = (lo + hi) / 2
            if sum(y - 1 / (1 + math.exp(-(o + a + b * x))) for y, x, o in data) > 0:
                lo = a
            else:
                hi = a
        return a
    lo, hi = -5.0, 5.0
    for _ in range(45):
        b = (lo + hi) / 2
        a = level(b)
        if sum(x * (y - 1 / (1 + math.exp(-(o + a + b * x)))) for y, x, o in data) > 0:
            lo = b
        else:
            hi = b
    return b


def say(name, rows):
    y = sum(not s["next"]["wearer"] for s in rows)
    print(f"  {name}: other next {y}/{len(rows)}, clocks expect {sum(s['p'] for s in rows):.1f}")


scored = [s for s in tests if s["next"]]
one, two = [s for s in scored if s["test"] == 1], [s for s in scored if s["test"] == 2]
print("Test 1")
say("companion joined", [s for s in one if s["cue"] == 1])
say("nobody joined", [s for s in one if s["cue"] == 0])
print(f"  raw {slope(one, False):+.3f}, beta {slope(one, True):+.3f}")
print("Test 2")
say("companion joined the wearer", [s for s in two if s["cue"] > 0])
say("wearer joined the companion", [s for s in two if s["cue"] < 0])
print(f"  raw {slope(two, False):+.3f}, rho {slope(two, True):+.3f}")

print("T36's own sample")
picked, last = [], {}
for s in sorted((s for s in tests if s["test"] == 1), key=lambda s: (s["tag"], s["t"])):
    if s["t"] >= 6 and not (s["tag"] == "106a" and s["t"] + 6 > 30625) and \
            s["t"] - last.get(s["tag"], -9) >= 5:
        last[s["tag"]] = s["t"]
        if s["next"]:
            picked.append(s)
for name, tags in (("development", VIEWS[:7]), ("later", VIEWS[7:])):
    for cue in (1, 0):
        say(f"{name}, cue {cue}", [s for s in picked if s["tag"] in tags and s["cue"] == cue])

print("Own next start within 4 s of one's own last start (joint starts, all pairs)")
for wearer in (True, False):
    for role in (0, 1):
        mine = [s["pair"][role] for s in tests if s["test"] == 2 and s["pair"][role]["wearer"] == wearer]
        fast = sum(c["back"] and c["span"] <= 4 for c in mine)
        print(f"  {'wearer' if wearer else 'non-wearer'} {'joiner' if role else 'opener'}: "
              f"{fast}/{len(mine)} = {fast / len(mine):.3f}")
    calm = [c for c in codas if c["alone"] and c["wearer"] == wearer]
    fast = sum(c["back"] and c["span"] <= 4 for c in calm)
    print(f"  {'wearer' if wearer else 'non-wearer'} after a coda alone: {fast}/{len(calm)} = {fast / len(calm):.3f}")

theirs = {(int(r["test"]), r["tag"][2:], int(r["line"])): r for r in csv.DictReader(cases_file.open())}
mine = {(s["test"], s["tag"], s["line"]): s for s in scored}
assert theirs.keys() == mine.keys(), "different cases"
assert all(float(theirs[k]["cue"]) == mine[k]["cue"] and
           int(theirs[k]["other_next"]) == (not mine[k]["next"]["wearer"]) for k in mine), "different labels"
print(f"Same {len(mine)} cases, cues and outcomes as score.py. Largest difference in p "
      f"{max(abs(float(theirs[k]['p_clocks']) - mine[k]['p']) for k in mine):.6f}")
