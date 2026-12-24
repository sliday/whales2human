"""Reviewer's recount of T-2618, written from plan.md and the pages of T-129, T-1752 and T-765, without rerun.py, after.py or check.py.
Standard library only.  python3 -I experiments/number-two/review.py D"""
import csv, pathlib, random, sys
from bisect import bisect_left
from collections import Counter, defaultdict

D = pathlib.Path(sys.argv[1])


def read(p):
    with open(D / p, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


A = read("S01/sperm-whale-dialogues.csv")
B = read("S19A/dswp-2014-2016-retagged-maor-2025.csv")

# --- conversation of each row, as in the plan
bouts, tagged = defaultdict(set), defaultdict(list)
for r in B:
    r["k"] = int(float(r["Bout"]))
    bouts[r["REC"]].add(r["k"])
    tagged[r["Tag"]].append((float(r["TsTo"]), r["k"]))
for v in tagged.values():
    v.sort()
far = 0
for r in A:
    ks = bouts.get(r["REC"], set())
    if len(ks) == 1:
        r["k"] = min(ks)
        continue
    v, t = tagged[r["REC"][:6]], float(r["TsTo"])
    i = bisect_left(v, (t,))
    d, r["k"] = min((abs(v[j][0] - t), v[j][1]) for j in (i - 1, i) if 0 <= j < len(v))
    far += d > .002
for r in A + B:
    n = int(r["nClicks"])
    r["g"] = [float(r[f"ICI{j}"] or 0) for j in range(1, n) if f"ICI{j}" in r]
    r["t"], r["n"], r["d"], r["w"] = float(r["TsTo"]), n, sum(r["g"]), r["Whale"].strip()

print("1. Structure")
for name, T in (("S01", A), ("S19A", B)):
    f = defaultdict(set)
    for r in T:
        f[r["REC"]].add(r["k"])
    print(f"   {name}: {len(T)} rows, {len(f)} files, several conversations in {({x: len(v) for x, v in f.items() if len(v) > 1})}")
rows = defaultdict(list)
for r in A:
    if r["w"] != "1":
        rows[r["REC"], r["w"]].append(r)
steps = cross = day = short = 0
for v in rows.values():
    v.sort(key=lambda r: r["t"])
    for a, b in zip(v, v[1:]):
        steps += 1
        if a["k"] != b["k"]:
            cross += 1
            day += b["REC"][:5] == "sw061"
            short += b["t"] - a["t"] <= 60
print(f"   S01, other whales: {steps} steps from a number to its next coda, {cross} cross a conversation, {day} of them on 2 March, {short} are 60 s or shorter; {far} rows matched by time are over 2 ms off")

# --- T-129
SEVEN = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
S = [r for r in A if r["REC"][:6] in SEVEN]


def copy(a, b):
    return abs(a["t"] - b["t"]) <= 1 and a["n"] == b["n"] and all(abs(x - y) <= .002 for x, y in zip(a["g"], b["g"]))


def overlap(voice, unit, skip=None):
    """voice(r): who called. unit(r): the stretch over which a voice could have called at any time."""
    u = defaultdict(list)
    for r in S:
        if r["REC"][:6] != skip:
            u[unit(r)].append(r)
    got = want = 0.
    for v in u.values():
        L = max(r["t"] + r["d"] for r in v) - min(r["t"] for r in v)
        if L <= 0:
            continue
        for a in v:
            for b in v:
                if voice(a) != voice(b) and not copy(a, b):
                    want += a["d"] / L
                    got += a["t"] < b["t"] < a["t"] + a["d"]
    return got, want


def named(r):
    return r["w"] if r["w"] == "1" else (r["k"], r["w"])


print("\n2. T-129: codas that start inside another whale's coda. Effect = ratio - 1")
base = None
for name, voice, unit in (("number in a file, chance over the file (published)", lambda r: r["w"], lambda r: r["REC"]),
                          ("number in a conversation, chance over the file (the study)", named, lambda r: r["REC"]),
                          ("number in a conversation, chance over the conversation", named, lambda r: (r["REC"], r["k"]))):
    g, w = overlap(voice, unit)
    o = [x / y for x, y in (overlap(voice, unit, s) for s in SEVEN)]
    base = base or g / w - 1
    print(f"   {name}: {g:.0f} against {w:.2f}, ratio {g / w:.3f} (one date out {min(o):.2f} to {max(o):.2f}), effect left {(g / w - 1) / base:.0%}")

files = defaultdict(list)
for r in S:
    files[r["REC"]].append(r)
draws = []
for seed in range(40):
    rng = random.Random(seed)
    for v in files.values():
        v.sort(key=lambda r: r["t"])
        cut = [i for i in range(1, len(v)) if v[i]["k"] != v[i - 1]["k"]]
        s = rng.randrange(3, len(v) - 3) if cut else 0
        new, p = {(c + s) % len(v) for c in cut}, 0
        for i, r in enumerate(v):
            p += i in new
            r["p"] = p
    g, w = overlap(lambda r: r["w"] if r["w"] == "1" else (r["p"], r["w"]), lambda r: (r["REC"], r["p"]))
    g2, w2 = overlap(lambda r: r["w"] if r["w"] == "1" else (r["p"], r["w"]), lambda r: r["REC"])
    draws.append((g / w, g2 / w2))
for j, name in ((1, "chance over the file"), (0, "chance over the piece")):
    x = sorted(q[j] for q in draws)
    print(f"   40 sets of wrong cuts, {name}: ratio {x[0]:.3f} to {x[-1]:.3f}, middle {x[20]:.3f}")

# --- T-1752, number of pairs
print("\n3. T-1752: pairs of steps of two voices that share more than half of the shorter one")
kept, near = [], defaultdict(list)
for r in A:
    if r["n"] < 3 or min(r["g"]) <= 0:
        continue
    same = near[r["REC"][:5], r["n"]]
    if any(max(abs(x - y) for x, y in zip(r["g"], s["g"])) < .002 and (s["REC"][:6] != r["REC"][:6] or s["REC"] == r["REC"] and abs(s["t"] - r["t"]) < .5) for s in same):
        continue
    same.append(r)
    kept.append(r)
for name, voice, unit in (("as published", lambda r: r["w"], lambda r: r["REC"]), ("others cut", named, lambda r: r["REC"]),
                          ("everybody cut", lambda r: r["w"], lambda r: (r["REC"], r["k"]))):
    v = defaultdict(lambda: defaultdict(list))
    for r in kept:
        v[unit(r)][voice(r)].append(r["t"])
    n = 0
    for u in v.values():
        s = [list(zip(sorted(t), sorted(t)[1:])) for t in u.values() if len(t) > 3]
        for i in range(len(s)):
            for j in range(i):
                n += sum(2 * (min(a[1], b[1]) - max(a[0], b[0])) > min(a[1] - a[0], b[1] - b[0]) for a in s[i] for b in s[j])
    print(f"   {name}: {n} pairs")

# --- T-1852, steps of test 2a (click counts, repeats taken out) and T-765 idle time
print("\n4. T-765, idle time: which whale silent now, heard in the last 10 s, calls next")
busy = defaultdict(Counter)
for r in B:
    busy[r["Tag"][:5]][r["Tag"]] += 1
use = {sorted(c, key=lambda t: (-c[t], t))[0] for c in busy.values()}
for name, voice in (("number in a file", lambda r: r["w"]), ("number in a conversation", named)):
    u = defaultdict(list)
    for r in B:
        if r["Tag"] in use and r["n"] >= 3 and len(r["g"]) == r["n"] - 1 and min(r["g"]) > 0:
            u[r["REC"]].append((r["t"], r["t"] + r["d"], voice(r)))
    hit = defaultdict(list)
    for rec, v in u.items():
        v.sort(key=lambda x: x[0])
        c = Counter(x[0] for x in v)
        for i, (t, _, who) in enumerate(v):
            last, end = {}, {}
            for s, e, w in v[:i]:
                if s < t:
                    last[w], end[w] = s, max(e, end.get(w, 0))
            free = [w for w in last if t - last[w] <= 10 and end[w] <= t]
            if c[t] == 1 and len(free) > 1:
                hit[rec[:6]].append((min(free, key=end.get) == who, max(free, key=end.get) == who))
    m = [sum(sum(x[j] for x in v) / len(v) for v in hit.values()) / len(hit) for j in (0, 1)]
    print(f"   {name}: {sum(map(len, hit.values()))} cases on {len(hit)} dates, idle longer {m[0]:.4f}, called last {m[1]:.4f}")
