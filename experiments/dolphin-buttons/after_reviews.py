"""Answers to the reviews of @DenisSergeevitch and @siriusfreak in #2537. python3 -I after_reviews.py TABLE   (seconds)

All of it was chosen AFTER the score. score.py and the earlier outputs stay as they were."""
import collections
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as m

tr = m.load(sys.argv[1])
w, s, k = [t["w"] for t in tr], [t["s"] for t in tr], [t["kind"] for t in tr]
PAIRS = (("both", lambda t: True), ("females", lambda t: t["pair"] == "CA"), ("males", lambda t: t["pair"] == "DR"))


def show(name, r):
    print("  %s | %.2f | %.2f to %.2f | %s | %d trials, %d blocks, %d days" % (
        name, math.exp(r["th"]), math.exp(r["ci"][0]), math.exp(r["ci"][1]), r["v"], r["trials"], r["blocks"], r["days"]))


print("1. SUCCESS WITH AND WITHOUT A WHISTLE: weighted inside blocks (Mantel-Haenszel), and plain, on the same trials")
for lab, ok in (("all trials", None), ("both pressed within 3 s", ("success", "near miss"))):
    for name, keep in PAIRS:
        b = collections.defaultdict(list)
        for i, t in enumerate(tr):
            if keep(t) and (ok is None or k[i] in ok):
                b[t["st"]].append((w[i], s[i]))
        use = [v for v in b.values() if 0 < sum(x for x, _ in v) < len(v)]
        one = [v for v in use if sum(y for _, y in v) in (0, len(v))]
        hi = lo = tot = 0.0
        for v in use:
            a, c = [y for x, y in v if x], [y for x, y in v if not x]
            q = len(a) * len(c) / len(v)
            hi, lo, tot = hi + q * sum(a) / len(a), lo + q * sum(c) / len(c), tot + q
        a, c = [y for v in use for x, y in v if x], [y for v in use for x, y in v if not x]
        print("  %s, %s: weighted %.1f%% against %.1f%% | plain %.1f%% (%d of %d) against %.1f%% (%d of %d) | %d trials, %d of them in blocks with one outcome"
              % (lab, name, 100 * hi / tot, 100 * lo / tot, 100 * sum(a) / len(a), sum(a), len(a),
                 100 * sum(c) / len(c), sum(c), len(c), len(a) + len(c), sum(map(len, one))))

print("\n2. HOW MUCH RESTS ON PHASE 3 OF THE FEMALES (mostly delays of 8 to 20 s)")
fem = lambda t: t["pair"] == "CA"
p3 = lambda t: fem(t) and t["phase"] == "3"
print("  delays in that phase:", dict(sorted(collections.Counter(t["delay"] for t in tr if p3(t)).items())), "| trials", sum(map(p3, tr)))
for name, keep in (("Q1, females, phase 3 alone", p3), ("Q1, females, without phase 3", lambda t: fem(t) and not p3(t)),
                   ("Q1, both pairs, without phase 3 of the females", lambda t: not p3(t))):
    show(name, m.q1(tr, w, s, keep=keep))
for name, keep in (("Q3, females, without phase 3", lambda t: fem(t) and not p3(t)), ("Q3, both pairs, without phase 3 of the females", lambda t: not p3(t))):
    show(name, m.q3(tr, w, s, k, keep=keep))

print("\n3. QUESTION 2, HOW MANY TRIALS COUNT")
idx = [i for i, t in enumerate(tr) if t["prev"] is not None and t["next"] is not None]
r = m.fit([(tr[i]["st"], tr[i]["day"], w[i], s[i]) for i in idx])
print("  trials with both neighbours %d; of these in blocks with both kinds of trial and both outcomes %d, in %d blocks" % (len(idx), r["trials"], r["blocks"]))
other = [sum(tr[tr[i][side]]["st"] != tr[i]["st"] for i in idx) for side in ("prev", "next")]
print("  the trial before lies in another block in %d cases, the trial after in %d" % tuple(other))
same = [t["prev"] is not None and t["next"] is not None and tr[t["prev"]]["st"] == t["st"] == tr[t["next"]]["st"] for t in tr]
for t, x in zip(tr, same):
    t["same"] = x
q = m.q2(tr, w, s, keep=lambda t: t["same"])
print("  only neighbours of the same block: %.2f | %.2f to %.2f | %s | %d trials" % (math.exp(q["th"]), math.exp(q["ci"][0]), math.exp(q["ci"][1]), q["v"], q["n"]))


def t95(df):
    """Two-sided 95% point of Student's t, by integration and halving; no rounding."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    f = lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)

    def mass(x, n=2000):
        h = x / n
        return h / 3 * (f(0) + f(x) + 4 * sum(f(h * i) for i in range(1, n, 2)) + 2 * sum(f(h * i) for i in range(2, n, 2)))
    lo, hi = 1.0, 20.0
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mass(mid) < .475 else (lo, mid)
    return lo


q = m.q2(tr, w, s, keep=lambda t: t["day"] != ("CA", "02/06/2018"))
df = q["days"] - 1
se = (q["th"] - q["ci"][0]) / m.tcrit(df)
print("  without 6 February 2018 of the females: %.2f, lower limit %.5f with t = %.3f as in score.py, %.5f with t = %.5f" % (
    math.exp(q["th"]), math.exp(q["ci"][0]), m.tcrit(df), math.exp(q["th"] - se * t95(df)), t95(df)))

print("\n4. DOES SUCCESS ON THE TRIAL BEFORE GO WITH A WHISTLE NOW? (same block)")
show("whistle now, success against failure before", m.pack(m.fit([(t["st"], t["day"], s[t["prev"]], w[i]) for i, t in enumerate(tr) if t["prev"] is not None])))

print("\n5. COLUMNS OF THE TABLE")
print("  " + "; ".join(open(sys.argv[1], encoding="utf-8-sig").readline().strip().split(",")))
