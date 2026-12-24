"""Time budget and dive cycle of the tagged Dominica whales. Runs with no arguments and prints output.txt.

It reads bouts.csv of #1632, from the folder beside this one or else from the pinned commit. dives.csv, off_whale.csv
and clock.csv are here. The whale is the unit: a whale's tags are pooled, each whale weighs the same, limits come from
drawing whales again. Give a path to use another version of bouts.csv."""
import csv, hashlib, pathlib, sys, urllib.request
import numpy as np

HERE = pathlib.Path(__file__).parent
PIN = "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7"
URL = "https://raw.githubusercontent.com/yesetsissenov/whales2human/d0b151db956e07c93fbdc77dd06849cb1accb1ce/experiments/behaviour-labels/bouts.csv"
STATES = ["upright rest", "level at surface", "surface, no label", "shallow, no label", "descent", "bottom", "ascent"]
LEAST = 2 * 3600            # a whale needs two valid hours for its shares to count


def table():
    near = HERE.parent / "behaviour-labels" / "bouts.csv"
    raw = pathlib.Path(sys.argv[1]).read_bytes() if len(sys.argv) > 1 else near.read_bytes() if near.exists() else b""
    if len(sys.argv) < 2 and hashlib.sha256(raw).hexdigest() != PIN:
        raw = urllib.request.urlopen(URL).read()
        assert hashlib.sha256(raw).hexdigest() == PIN, "not the pinned table"
    return list(csv.DictReader(raw.decode().splitlines()))


def rows(name):
    return list(csv.DictReader(open(HERE / name)))


def state(phase, behaviour):
    if behaviour == "drift_rest":
        return 0
    if phase == "surface":
        return 1 if behaviour == "level_at_surface" else 2
    return ["shallow", "descent", "bottom", "ascent"].index(phase) + 3


BOUTS, CLOCK = table(), {r["tag"]: r for r in rows("clock.csv")}
whale = lambda tag: CLOCK[tag]["whale"] or tag          # four tags have no name in S19A and count as four whales
START, S, SB, DEPTH, POS = {}, {}, {}, {}, {}                              # first second, state and tag position of every second
for r in BOUTS:
    t, n = r["tag"], int(r["end_s"]) - int(r["start_s"])
    START.setdefault(t, int(r["start_s"]))
    S.setdefault(t, []).append(np.full(n, state(r["phase"], r["behaviour"])))
    SB.setdefault(t, []).append(np.full(n, state(r["phase_b"], r["behaviour_b"])))
    DEPTH.setdefault(t, []).append(np.full(n, {"surface": 0, "shallow": 1}.get(r["phase"], 2)))
    POS.setdefault(t, []).append(np.full(n, ["ok", "moved", "unknown"].index(r["tag_position"])))
S, SB, DEPTH, POS = ({t: np.concatenate(v) for t, v in q.items()} for q in (S, SB, DEPTH, POS))
TAGS, OFF = list(S), {}
for r in rows("off_whale.csv"):
    v = OFF.setdefault((r["tag"], r["part"]), np.zeros(7))
    v[state(r["phase"], r["behaviour"])] += int(r["seconds"])
count = lambda x: np.bincount(x, minlength=7).astype(float)
valid = {t: count(S[t][POS[t] == 0]) for t in TAGS}


def pool(per_tag):
    o = {}
    for t, v in per_tag.items():
        o[whale(t)] = o.get(whale(t), 0) + v
    return o


def limits(x, f=np.mean, seed=1, n=10000):
    x = np.asarray(x, float)
    q = f(x[np.random.default_rng(seed).integers(0, len(x), (n, len(x)))], axis=1)
    return np.percentile(q, [2.5, 97.5], axis=0)


def say(x, d=1, unit=""):
    lo, hi = limits(x)
    return f"{np.mean(x):.{d}f}{unit} ({lo:.{d}f} to {hi:.{d}f}), whales {min(x):.{d}f} to {max(x):.{d}f}, SD {np.std(x, ddof=1):.{d}f}, n={len(x)}"


def shares(w, least=LEAST):
    return {k: 100 * v / v.sum() for k, v in w.items() if v.sum() >= least}


# --- 1. budget
YOUNG = ("JONAH", "sw16_115a")   # presumed young, by the card
W = pool(valid)
B = shares(W)
M = np.array(list(B.values()))
print("1. TIME BUDGET, valid hours only")
print("valid hours %.1f, %d tags, %d whales; with two valid hours or more: %d whales, %.1f h" % (
    sum(v.sum() for v in W.values()) / 3600, sum(v.sum() > 0 for v in valid.values()), sum(v.sum() > 0 for v in W.values()), len(B), sum(W[k].sum() for k in B) / 3600))
for i, k in enumerate(STATES):
    print(f"{k:18s}", say(M[:, i], 1, "%"))
print(f"{'deep dives, all':18s}", say(M[:, 4:].sum(1), 1, "%"))
print(f"{'surface, all':18s}", say(M[:, 1:3].sum(1), 1, "%"), "| without rest at the surface")
print("whales with any upright rest: %d of %d" % ((M[:, 0] > 0).sum(), len(M)))
print("\nwhale              hours tags " + " ".join(f"{k.split(',')[0][:8]:>8s}" for k in STATES))
for k, v in sorted(B.items(), key=lambda q: -q[1][4:].sum()):
    print(f"{k:18s} {W[k].sum() / 3600:5.1f} {sum(whale(t) == k and valid[t].sum() > 0 for t in TAGS):4d} " + " ".join(f"{x:8.1f}" for x in v))
print("left out, under two valid hours:", {k: round(float(v.sum() / 3600), 1) for k, v in W.items() if k not in B})
date = {t: t[2:8] for t in TAGS}
D = {}
for t in TAGS:
    D[date[t]] = D.get(date[t], 0) + valid[t]
print("same, dates as the unit:", {k: say(np.array(list(shares(D).values()))[:, c].sum(1), 1, "%") for k, c in (("rest", [0]), ("deep dives", [4, 5, 6]))})
named = np.array([v for k, v in B.items() if not k.startswith("sw")])
print("named whales only: rest %s | deep dives %s" % (say(named[:, 0], 1, "%"), say(named[:, 4:].sum(1), 1, "%")))
grown = np.array([v for k, v in B.items() if k not in YOUNG])
print("without the young whale: rest %s | level %s | deep dives %s" % tuple(say(grown[:, c].sum(1), 1, "%") for c in ([0], [1], [4, 5, 6])))
late = np.array(list(shares(pool({t: count(S[t][3600:][POS[t][3600:] == 0]) for t in TAGS})).values()))
print("without the first hour on the whale: rest %s | deep dives %s" % (say(late[:, 0], 1, "%"), say(late[:, 4:].sum(1), 1, "%")))
other = np.array(list(shares(pool({t: count(SB[t][POS[t] == 0]) for t in TAGS})).values())).mean(0)
print("by the second method:", dict(zip(STATES, other.round(1).tolist())))
print("all seconds pooled:", dict(zip(STATES, (100 * sum(W.values()) / sum(W.values()).sum()).round(1).tolist())))

# --- 2. flags
print("\n2. WHAT THE FLAGS CHANGE, mean over the same 18 whales in %")
steps, now = [("valid hours only", {t: valid[t].copy() for t in TAGS})], {t: valid[t].copy() for t in TAGS}
for name, add in (("+ position unknown", lambda t: count(S[t][POS[t] == 2])), ("+ tag moved", lambda t: count(S[t][POS[t] == 1])),
                  ("+ before attachment", lambda t: OFF.get((t, "before"), 0)), ("+ after release", lambda t: OFF.get((t, "after"), 0))):
    now = {t: now[t] + add(t) for t in TAGS}
    steps.append((name, now))
print(f"{'':20s} hours " + " ".join(f"{k.split(',')[0][:8]:>8s}" for k in STATES))
for name, q in steps:
    w = {k: v for k, v in pool(q).items() if k in B}
    m = np.mean(list(shares(w, 1).values()), 0)
    moved_most = max(B, key=lambda k: abs(shares(w, 1)[k] - B[k]).max())
    print(f"{name:20s} {sum(v.sum() for v in w.values()) / 3600:5.1f} " + " ".join(f"{x:8.1f}" for x in m),
          "" if name.startswith("valid") else f"| most changed whale {moved_most}, {abs(shares(w, 1)[moved_most] - B[moved_most]).max():.0f} points")
for part in ("before", "after"):
    z = sum(v for (t, p), v in OFF.items() if p == part)
    print(f"labels the rules give while {part} the whale, h:", dict(zip(STATES, (z / 3600).round(1).tolist())))
print("upright rest by tag, valid % -> with the hours before attachment %")
for t in TAGS:
    if (t, "before") in OFF:
        a, b = count(S[t]), count(S[t]) + OFF[t, "before"]
        print(f"  {t} {100 * a[0] / a.sum():.1f} -> {100 * b[0] / b.sum():.1f}, surface without rest {100 * a[1:3].sum() / a.sum():.1f} -> {100 * b[1:3].sum() / b.sum():.1f}")

print("surface, shallow and deep need depth only, so every second on the whale can be used:")
for name, q in (("all hours on the whale", lambda t: DEPTH[t]), ("position ok only", lambda t: DEPTH[t][POS[t] == 0])):
    d = {k: v[:3] for k, v in shares(pool({t: count(q(t)) for t in TAGS})).items()}
    print(f"  {name}:", " | ".join(f"{k} {say([v[i] for v in d.values()], 1, '%')}" for i, k in enumerate(("surface", "shallow", "deep"))))
    if "sw15_090c" in d:
        print("    sw15_090c, deep dives:", round(float(d["sw15_090c"][2]), 1), "%")

# --- 3. dive cycle
DIVES = []
for t in TAGS:
    q = [(int(r["start_s"]), int(r["end_s"]), int(r["max_depth_m"])) for r in rows("dives.csv") if r["tag"] == t]
    end = START[t] + len(S[t])
    deep = [d for d in q if d[2] >= 200]
    for a, b, z in q:
        later, i, j = [d for d in q if d[0] >= b], a - START[t], b - START[t]
        nd = [d for d in deep if d[0] >= b]
        DIVES.append(dict(tag=t, whale=whale(t), a=a, b=b, z=z, whole=a > START[t] and b < end, ok=(POS[t][i:j] == 0).all(), first=i < 1800,
                          part=[(S[t][i:j] == k).sum() / 60 for k in (4, 5, 6)], rest=((S[t][i:j] == 0) & (POS[t][i:j] == 0)).sum(), valid=(POS[t][i:j] == 0).sum(),
                          up=(later[0][0] - b) / 60 if later else None, gap=(nd[0][0] - b) / 60 if nd else None))


def per_whale(sel, f, least=1):
    o = {}
    for d in sel:
        if f(d) is not None:
            o.setdefault(d["whale"], []).append(f(d))
    return {k: np.array(v, float) for k, v in o.items() if len(v) >= least}


def icc(g):
    """Share of the variance between dives that lies between whales, one-way random effects."""
    g = [v for v in g.values() if len(v) > 1]
    n, N, k = np.array([len(v) for v in g]), sum(map(len, g)), len(g)
    m = np.concatenate(g).mean()
    b, w = sum(len(v) * (v.mean() - m) ** 2 for v in g) / (k - 1), sum(((v - v.mean()) ** 2).sum() for v in g) / (N - k)
    n0 = (N - (n ** 2).sum() / N) / (k - 1)
    return (b - w) / (b + (n0 - 1) * w)


def shuffled(g, n=2000, seed=1):
    v, cut, rng = np.concatenate(list(g.values())), np.cumsum([len(x) for x in g.values()])[:-1], np.random.default_rng(seed)
    return np.percentile([icc(dict(enumerate(np.split(rng.permutation(v), cut)))) for _ in range(n)], 95)


print("\n3. DIVE CYCLE, dives of 200 m or more seen whole; mean of whale means")
deep = [d for d in DIVES if d["z"] >= 200 and d["whole"]]
good = [d for d in deep if d["ok"]]
print("deep dives seen whole %d on %d whales, tag position ok %d on %d whales; 200 to 300 m: %d" % (
    len(deep), len({d["whale"] for d in deep}), len(good), len({d["whale"] for d in good}), sum(d["z"] < 300 for d in deep)))
long = lambda d: (d["b"] - d["a"]) / 60
for name, sel, f in (("dive, min", deep, long), ("deepest point, m", deep, lambda d: d["z"]), ("descent, min *", good, lambda d: d["part"][0]),
                     ("bottom, min *", good, lambda d: d["part"][1]), ("ascent, min *", good, lambda d: d["part"][2]),
                     ("bottom, % of dive *", good, lambda d: 100 * d["part"][1] / long(d)), ("surface until next dive over 10 m, min", deep, lambda d: d["up"]),
                     ("until next deep dive, min", deep, lambda d: d["gap"]), ("dive + time to next deep dive, min", deep, lambda d: None if d["gap"] is None else long(d) + d["gap"])):
    g = per_whale(sel, f)
    print(f"{name:40s}", say([v.mean() for v in g.values()], 1), f"| dives {sum(map(len, g.values()))}, median dive {np.median(np.concatenate(list(g.values()))):.1f}, between whales {icc(g):.2f} (shuffled, 95% under {shuffled(g):.2f})")
print("* only dives with tag position ok")
for name, f in (("dive", long), ("depth", lambda d: d["z"])):
    g = {k: v for k, v in per_whale(deep, f).items() if k not in YOUNG}
    print(f"without the two presumed young whales, {name}: {say([v.mean() for v in g.values()], 1)}, between whales {icc(g):.2f} (shuffled, 95% under {shuffled(g):.2f})")
u = np.concatenate(list(per_whale(deep, lambda d: d["gap"]).values()))
print("gaps between deep dives over 30 min: %d of %d, over 60 min: %d" % ((u > 30).sum(), len(u), (u > 60).sum()))
rd = [d for d in DIVES if d["z"] < 200 and d["whole"] and d["rest"] >= 60]
g = per_whale(rd, long)
print("shallow dives with upright rest: %d on %d whales, %s min, deepest %s m" % (len(rd), len(g), say([v.mean() for v in g.values()], 1), say([v.mean() for v in per_whale(rd, lambda d: d["z"]).values()], 1)))

# --- 4. bouts
print("\n4. BOUT LENGTH, min, valid seconds, bouts cut by a flag or the end of the record left out; mean of whale medians")
for i, k in enumerate(STATES):
    o = {}
    for t in TAGS:
        x = np.where(POS[t] == 0, S[t], -1)
        cut = np.r_[0, np.flatnonzero(np.diff(x)) + 1, len(x)]
        for a, b in zip(cut, cut[1:]):
            if x[a] == i and a > 0 and b < len(x) and x[a - 1] >= 0 and x[b] >= 0:
                o.setdefault(whale(t), []).append((b - a) / 60)
    print(f"{k:18s}", say([np.median(v) for v in o.values()], 1), f"| bouts {sum(map(len, o.values()))}, longest {max(map(max, o.values())):.1f}")

# --- 5. is a whale's budget its own?
print("\n5. HOW MUCH OF THE DIFFERENCE BELONGS TO THE WHALE")
half, H = [], {}
for t in TAGS:
    v = S[t][POS[t] == 0]
    if len(v) >= 4 * 3600:
        H[t] = [100 * count(x) / len(x) for x in np.array_split(v, 2)]
for name, c in (("deep dives", [4, 5, 6]), ("upright rest", [0]), ("surface without rest", [1, 2])):
    x = {t: [h[c].sum() for h in v] for t, v in H.items()}
    own = [abs(a - b) for a, b in x.values()]
    other = [abs(x[p][i] - x[q][j]) for p in x for q in x if whale(p) != whale(q) for i in (0, 1) for j in (0, 1)]
    print(f"{name}: two halves of one record differ by {np.mean(own):.0f} points, halves of two whales by {np.mean(other):.0f} (n={len(own)} records)")
    print("   same whale on two dates:", {k: [round(float(shares({0: valid[t]}, LEAST)[0][c].sum())) for t in TAGS if whale(t) == k and valid[t].sum() >= LEAST]
                                       for k in dict.fromkeys(map(whale, TAGS)) if sum(whale(t) == k and valid[t].sum() >= LEAST for t in TAGS) > 1})

# --- 6. day and night
# The written tag-on times contradict the calls two tags share by one hour on two dates, and nothing here says which tag is wrong.
# So every number is given for each way to mend them. 078b goes with 078c: their shared calls agree with the written times to a minute.
MEND = {"19 March: 078b/c written an hour late": {"sw15_078b": 3600, "sw15_078c": 3600}, "19 March: 078a written an hour early": {"sw15_078a": -3600}}
MEND2 = {"31 March: 090a written an hour late": {"sw15_090a": 3600}, "31 March: 090b written an hour early": {"sw15_090b": -3600}}
READINGS = {"as written (cannot be right)": {}, **{f"{m}; {n}": {**x, **y} for m, x in MEND.items() for n, y in MEND2.items()}}
print("\n6. DAY AND NIGHT, night = after sunset, valid seconds of tags with a clock")


def day_night(shift):
    sunset = {t: int(CLOCK[t]["sunset_s"]) + shift.get(t, 0) for t in TAGS if CLOCK[t]["sunset_s"]}
    night, day, hrs = {}, {}, []
    for t in TAGS:
        if t in sunset:
            k = sunset[t] - START[t]
            i, ok = np.arange(len(S[t])), POS[t] == 0
            day[t], night[t] = count(S[t][ok & (i < k)]), count(S[t][ok & (i >= k)])
            if night[t].sum():
                hrs.append((len(S[t]) - k) / 3600)
    print("valid hours by day %.1f, after sunset %.1f on %d tags; latest %.1f h after sunset; after midnight none" % (
        sum(v.sum() for v in day.values()) / 3600, sum(v.sum() for v in night.values()) / 3600, sum(v.sum() > 0 for v in night.values()), max(hrs)))
    dw, nw = pool(day), pool(night)
    pair = [k for k in nw if nw[k].sum() >= 1800 and dw[k].sum() >= 1800]
    print("whales with half an hour or more of each: %d, night hours %s" % (len(pair), {k: round(float(nw[k].sum() / 3600), 1) for k in pair}))
    for name, c in (("upright rest", [0]), ("surface without rest", [1, 2]), ("deep dives", [4, 5, 6])):
        x = np.array([[100 * q[k][c].sum() / q[k].sum() for q in (dw, nw)] for k in pair])
        print(f"{name}: day {x[:, 0].mean():.1f}%, night {x[:, 1].mean():.1f}%, night minus day {say(x[:, 1] - x[:, 0], 1)}")
    block = {}
    for t in TAGS:
        if t in sunset:
            clock = (18.3 * 3600 + START[t] + np.arange(len(S[t])) - sunset[t]) // 21600     # sunset is near 18:18
            for k in (1, 2, 3):
                m = (clock == k) & (POS[t] == 0)
                block[k] = block.get(k, 0) + np.array([(S[t][m] == 0).sum(), m.sum()])
    print("upright rest by six hours of the day, pooled:", {f"{6 * k}-{6 * k + 6} h": f"{100 * v[0] / v[1]:.1f}% of {v[1] / 3600:.1f} h" for k, v in block.items()})
    isnight = lambda d: d["tag"] in sunset and d["a"] >= sunset[d["tag"]]
    for name, f in (("deepest point, m", lambda d: d["z"]), ("dive, min", long)):
        a, b = per_whale([d for d in deep if d["tag"] in sunset and not isnight(d)], f), per_whale([d for d in deep if isnight(d)], f)
        ks = [k for k in b if k in a]
        print(f"{name}: night minus day {say([b[k].mean() - a[k].mean() for k in ks], 1)}, night dives {sum(len(b[k]) for k in ks)}")


for name, shift in READINGS.items():
    print("--", name)
    day_night(shift)

# --- 7. the published rules
print("\n7. BY THE RULES OF WATWOOD ET AL. 2006 (dives over 300 m, first dive dropped if within 30 min of the start)")
w3 = [d for d in deep if d["z"] > 300 and not d["first"]]
for name, f in (("dive, min", long), ("deepest point, m", lambda d: d["z"]), ("surface after, min", lambda d: d["up"])):
    print(f"{name:20s}", say([v.mean() for v in per_whale(w3, f).values()], 1))
everything = pool({t: count(S[t]) for t in TAGS})
cyc = {}
for d in DIVES:
    if d["z"] > 300:
        cyc[d["whale"]] = cyc.get(d["whale"], 0) + d["b"] - d["a"] + 60 * (d["up"] if d["up"] is not None else 0)
print("time in deep dives and the surface stay after them:", say([100 * cyc.get(k, 0) / v.sum() for k, v in everything.items() if v.sum() >= LEAST], 1, "%"))
sur = pool({t: np.array([sum(int(r["end_s"]) - int(r["start_s"]) for r in BOUTS if r["tag"] == t and r["phase"] == "surface"), len(S[t])]) for t in TAGS})
print("time at the surface (rest at the surface included):", say([100 * v[0] / v[1] for v in sur.values() if v[1] >= LEAST], 1, "%"))
rest = pool({t: np.array([sum(d["b"] - d["a"] for d in DIVES if d["tag"] == t and d["z"] < 200 and d["rest"] >= 60), len(S[t])]) for t in TAGS})
print("whole shallow dives that hold upright rest, of all hours on the whale:", say([100 * v[0] / v[1] for v in rest.values() if v[1] >= LEAST], 1, "%"))
rest = pool({t: np.array([sum(d["valid"] for d in DIVES if d["tag"] == t and d["z"] < 200 and d["rest"] >= 60), (POS[t] == 0).sum()]) for t in TAGS})
print("same, valid seconds of valid hours:", say([100 * v[0] / v[1] for v in rest.values() if v[1] >= LEAST], 1, "%"))
