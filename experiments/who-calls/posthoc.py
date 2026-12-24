"""Checks chosen AFTER the score. python3 -I posthoc.py FILE.xlsx (keep beside score.py)"""
import importlib.util, itertools, os, random, sys
spec = importlib.util.spec_from_file_location("score", os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"))
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
T = s.read(sys.argv[1], True); half = s.implied(T) / 2
# hunting for food before the sound, read from the free-text notes ("foraging", also "travel/forage")
FORAGE = {f"PB{i}" for i in (3, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 27, 28, 29, 30, 33, 34, 35, 36, 39)}


def line(name, sub, y="seconds"):
    g = s.gates(sub, y)
    a = [t[y] for t in sub if t["ally"] and t[y] is not None]; b = [t[y] for t in sub if not t["ally"] and t[y] is not None]
    print(f"{name}: plain {s.mean(a):.1f} (n {len(a)}) against {s.mean(b):.1f} (n {len(b)}); "
          + "; ".join(f"{n} {s.span(d)[0]:+.1f} [{s.span(d)[1]:+.1f}, {s.span(d)[2]:+.1f}] n {len(d)} p {s.flip(d):.3f}" if len(d) > 1 else f"{n} n {len(d)}" for n, d in zip(("G1", "G2", "G3"), g)) + (f" -> {s.verdict(sub, half, y)}" if y == "seconds" else ""))


def change(f):
    return [{**t, "seconds": None if t["seconds"] is None else f(t)} for t in T]


line("as planned", T)
print("-- long values")
line("no reaction counted beyond 60 s", change(lambda t: min(60, t["seconds"])))
line("without PB26 (swam to a female)", [t for t in T if t["id"] != "PB26"])
line("without PB9 and PB26, the two longest", [t for t in T if t["id"] not in ("PB9", "PB26")])
line("without PB17 (no video)", [t for t in T if t["id"] != "PB17"])
v = sorted(t["seconds"] for t in T if t["seconds"] is not None)
line("ranks 1-37 instead of seconds", change(lambda t: s.mean([i + 1 for i, q in enumerate(v) if q == t["seconds"]])))
print("-- state of the listener")
line("hunting before the sound", [t for t in T if t["id"] in FORAGE])
line("not hunting", [t for t in T if t["id"] not in FORAGE])
line("no female", [t for t in T if not t["female"]])
line("no female, first of the day", [t for t in T if not t["female"] and t["order"] == 1])
line("no female, not beyond 60 s", [t for t in change(lambda t: min(60, t["seconds"])) if not t["female"]])
line("with a female", [t for t in T if t["female"]])
print("-- listeners, first playback of the day only")
d = s.paired([t for t in T if t["order"] == 1], "unit", "seconds"); print("  ", {k: round(q, 1) for k, q in d.items()}, "p", round(s.flip(d), 3))
print("-- KS counted once; whole teams counted once")
for lab, f in (("five groups", lambda t: "KS" if t["team"] == "KS" else t["unit"]), ("three teams", lambda t: t["team"])):
    d = s.paired([{**t, "g": f(t)} for t in T], "g", "seconds"); print("  ", lab, {k: round(q, 1) for k, q in d.items()}, "mean %.1f" % s.mean(list(d.values())), "p", round(s.flip(d), 3))
print("-- two callers left out at a time")
names = sorted(s.gates(T)[0]); bad = []
for a, b in itertools.combinations(names, 2):
    w = s.verdict([t for t in T if t["caller"] not in (a, b)], half)
    if w != "YES":
        bad.append((a, b, w))
print("  ", len(bad), "of", len(names) * (len(names) - 1) // 2, "pairs lose the YES:", bad)
print("-- scorer who leans: seconds taken off every team-mate trial before the YES is lost")
for off in range(1, 41):
    if s.verdict(change(lambda t: max(0, t["seconds"] - off) if t["ally"] else t["seconds"]), half) != "YES":
        print("  ", off, "s"); break
for y in (0.9, 0.8, 0.7, 0.6, 0.5, 0.4):
    print("   team-mate values times", y, s.verdict(change(lambda t: t["seconds"] * (y if t["ally"] else 1)), half))


def additive(sub, y, extra, n=4000):
    use = [t for t in sub if t["unit"] and t[y] is not None]
    U = sorted({t["unit"] for t in use})[1:]; C = sorted({t["caller"] for t in use})[1:]
    Z = [[1.0] + [float(t["unit"] == u) for u in U] + [float(t["caller"] == c) for c in C] + [float(t[k]) for k in extra] for t in use]
    basis = []
    def rest(v):
        for b in basis:
            k = sum(p * q for p, q in zip(v, b)); v = [p - k * q for p, q in zip(v, b)]
        return v
    for col in zip(*Z):
        r = rest(list(col)); nn = sum(p * p for p in r) ** .5
        if nn > 1e-8:
            basis.append([p / nn for p in r])
    a = rest([float(t["ally"]) for t in use]); e = rest([t[y] for t in use]); den = sum(p * p for p in a)
    tstat = lambda e: (lambda b: b / (sum((q - b * p) ** 2 for p, q in zip(a, e)) ** .5))(sum(p * q for p, q in zip(a, e)) / den)
    est = sum(p * q for p, q in zip(a, e)) / den; obs = tstat(e); rng = random.Random(3); hit = 0
    for _ in range(n):
        q = e[:]; rng.shuffle(q); hit += tstat(rest(q)) >= obs
    df = len(use) - len(basis) - 1
    se = (sum((q - est * p) ** 2 for p, q in zip(a, e)) / df / den) ** .5
    print(f"   {y}, extra {extra}: {est:+.1f} (SE {se:.1f}, df {df}), one-sided p = {(hit + 1) / (n + 1):.4f}")


print("-- one model with a level for each listener group AND each caller at once")
additive(T, "seconds", []); additive(T, "seconds", ["order", "female"]); additive(change(lambda t: min(60, t["seconds"])), "seconds", ["order", "female"]); additive(T, "metres", ["order", "female"])
print("-- delay")
for a in (1, 0):
    q = sorted(t["latency"] for t in T if t["ally"] == a and t["latency"] is not None); print("  ", "team mate" if a else "other ally", q, "within 5 s:", sum(x <= 5 for x in q))
