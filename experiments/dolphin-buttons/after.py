"""Checks chosen AFTER the score. python3 -I after.py TABLE"""
import collections
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as m

tr = m.load(sys.argv[1])
w, s, k = [t["w"] for t in tr], [t["s"] for t in tr], [t["kind"] for t in tr]
PAIRS = (("both", lambda t: True), ("females", lambda t: t["pair"] == "CA"), ("males", lambda t: t["pair"] == "DR"))


def own(items, runs, rng):
    """Second method, no code shared: difference in success inside blocks, whistles dealt again."""
    b = collections.defaultdict(list)
    for key, x, y in items:
        b[key].append((x, y))
    b = [v for v in b.values() if 0 < sum(x for x, _ in v) < len(v)]

    def diff(vs):
        top = bot = hi = lo = 0.0
        for v in vs:
            a = [y for x, y in v if x]
            c = [y for x, y in v if not x]
            q = len(a) * len(c) / len(v)
            hi += q * sum(a) / len(a)
            lo += q * sum(c) / len(c)
            bot += q
        return hi / bot, lo / bot
    hi, lo = diff(b)
    n = 0
    for _ in range(runs):
        z = []
        for v in b:
            xs = [x for x, _ in v]
            rng.shuffle(xs)
            z.append(list(zip(xs, [y for _, y in v])))
        h, l = diff(z)
        n += h - l >= hi - lo - 1e-12
    return hi, lo, (n + 1) / (runs + 1), sum(map(len, b))


print("1. SECOND METHOD: success inside blocks, whistled and silent trials (weights: Mantel-Haenszel)")
rng = random.Random(3)
for lab, ok in (("all failures", None), ("near miss only", ("success", "near miss"))):
    for name, keep in PAIRS:
        h, l, p, n = own([(t["st"], w[i], s[i]) for i, t in enumerate(tr) if keep(t) and (ok is None or k[i] in ok)], 20000, rng)
        print("  %s, %s: %.0f%% against %.0f%%, p = %.5f, %d trials" % (lab, name, 100 * h, 100 * l, p, n))

print("\n2. SHORTER BLOCKS")
pos, last = 0, None
for i, t in enumerate(tr):
    key = (t["day"], t["sess"])
    pos = pos + 1 if key == last else 0
    last = key
    t["run8"] = t["st"] + (pos // 8,)
    t["run5"] = t["st"] + (pos // 5,)
    t["pos"] = pos
    p = t["prev"]
    t["after"] = t["st"] + ((None, None) if p is None else (s[p],))
    t["afterw"] = t["st"] + ((None, None) if p is None else (s[p], w[p]))
for key, lab in (("run8", "runs of 8 trials"), ("run5", "runs of 5 trials"), ("after", "same outcome on the trial before"),
                 ("afterw", "same outcome and whistling on the trial before")):
    m.show("  Q1, " + lab, m.q1(tr, w, s, block=key))
    m.show("  Q3, " + lab, m.q3(tr, w, s, k, block=key))
m.show("  Q1, first three trials of a session left out", m.q1(tr, w, s, keep=lambda t: t["pos"] > 2))

print("\n3. WHISTLES OF OTHER TRIALS (same block and session, whistle of the trial n places away)")
key = lambda t: (t["day"], t["sess"])
for name, keep in PAIRS:
    row = []
    for lag in (-4, -3, -2, -1, 0, 1, 2, 3, 4):
        it = [(t["st"], t["day"], w[i + lag], s[i]) for i, t in enumerate(tr)
              if keep(t) and 0 <= i + lag < len(tr) and key(tr[i + lag]) == key(t)]
        r = m.pack(m.fit(it))
        row.append("%+d: %.2f (%.2f-%.2f)" % (lag, math.exp(r["th"]), math.exp(r["ci"][0]), math.exp(r["ci"][1])))
    print("  " + name, "; ".join(row))
for name, keep in PAIRS:
    q = m.q2(tr, w, s, keep=keep)
    print("  Q2", name, "this %.2f, before %.2f, after %.2f" % tuple(math.exp(x) for x in [q["same"]] + q["nb"]))
print("  Q2 leaving out one day:", end=" ")
z = []
for d in {t["day"] for t in tr}:
    q = m.q2(tr, w, s, keep=lambda t: t["day"] != d)
    z.append((math.exp(q["th"]), q["v"], d))
z.sort()
print("%.2f to %.2f" % (z[0][0], z[-1][0]), dict(collections.Counter(x[1] for x in z)), [x for x in z if x[1] != "yes"])

print("\n4. HOW LONG MUST A MOOD LAST? made-up moods with the size of Q1, 400 sets each")
W = m.World(tr)
real = m.q2(tr, w, s)
print("  memory | strength | Q1 mean | ratio Q2 mean | as high as the real %.2f | Q2 yes | verdict yes" % math.exp(real["th"]))
for memory, amp in ((0.0, 1.38), (0.3, 1.40), (0.5, 1.43), (0.7, 1.55), (0.8, 1.7), (0.9, 2.0), (0.95, 2.5)):
    rng = random.Random(int(memory * 100))
    a = b = c = 0.0
    n = y2 = yr = 0
    for _ in range(400):
        ww, ss, kk = W.mood(amp, memory, rng)
        q, r = m.q1(tr, ww, ss), m.q2(tr, ww, ss)
        if q["th"] is None or r["th"] is None:
            continue
        n += 1
        a += q["th"]
        b += r["th"]
        c += r["th"] >= real["th"]
        y2 += r["v"] == "yes"
        yr += m.rule(tr, ww, ss, kk)[0] == "yes"
    print("  %.2f | %.2f | %.2f | %.2f | %.1f%% | %.1f%% | %.1f%%" % (
        memory, amp, math.exp(a / n), math.exp(b / n), 100 * c / n, 100 * y2 / n, 100 * yr / n))
rng = random.Random(77)
a = b = c = 0.0
for _ in range(400):
    ww, ss, kk = W.helped(math.log(3.14), rng)
    r = m.q2(tr, ww, ss)
    a += r["same"]
    b += sum(r["nb"]) / 2
    c += r["th"] <= real["th"]
print("  whistle helps, 3.14: this %.2f, neighbours %.2f, ratio as low as the real one %.1f%%" % (math.exp(a / 400), math.exp(b / 400), c / 4))

print("\n5. INSIDE SUCCESSES: is the gap shorter with a whistle? (odds of a gap up to the limit; only successes)")
for name, keep in PAIRS:
    ix = [i for i, t in enumerate(tr) if s[i] and t["gap"] is not None and keep(t)]
    for cut in (0.2, 0.3, 0.5):
        r = m.pack(m.fit([(tr[i]["st"], tr[i]["day"], w[i], int(tr[i]["gap"] <= cut)) for i in ix]))
        print("  %s, up to %.1f s: %.2f (%.2f to %.2f), %d trials, %d days" % (
            (name, cut, math.exp(r["th"])) + tuple(map(math.exp, r["ci"])) + (r["trials"], r["days"])))
gaps = sorted(t["gap"] for t in tr if t["s"] and t["gap"] is not None)
print("  middle gap of a success: %.2f s" % gaps[len(gaps) // 2])

print("\n6. BY PHASE")
for name, keep in PAIRS[1:]:
    for ph in "012345678":
        kp = lambda t: keep(t) and t["phase"] == ph
        r = m.q1(tr, w, s, keep=kp)
        if r["th"] is None:
            print("  %s phase %s: no usable estimate" % (name, ph))
        else:
            print("  %s phase %s: %.2f, %s, %d trials, %d days" % (name, ph, math.exp(r["th"]),
                  "%.2f to %.2f" % tuple(map(math.exp, r["ci"])) if r["ci"] else "too few days", r["trials"], r["days"]))

print("\n7. SHARE OF TRIALS THAT COUNT")
for name, keep in PAIRS:
    r = m.q1(tr, w, s, keep=keep)
    n = sum(keep(t) for t in tr)
    print("  %s: %d of %d" % (name, r["trials"], n))

print("\n8. HOW MUCH OF THE PUBLISHED EXCESS IS TRAINING MIX")
for name, keep in PAIRS[1:]:
    x = [i for i, t in enumerate(tr) if keep(t)]
    got = sum(w[i] & s[i] for i in x)
    flat = sum(w[i] for i in x) * sum(s[i] for i in x) / len(x)
    b = collections.defaultdict(list)
    for i in x:
        b[tr[i]["st"]].append(i)
    mix = sum(sum(w[i] for i in v) * sum(s[i] for i in v) / len(v) for v in b.values())
    print("  %s: %d whistled successes; %.1f expected overall, %.1f expected with blocks kept; mix is %.0f%% of the excess" % (
        name, got, flat, mix, 100 * (mix - flat) / (got - flat)))

print("\n9. IF WHISTLES COME AT A STEADY RATE, how much shorter must a failed trial be?")
for lab, bad in (("near miss", ("near miss",)), ("all failures", ("near miss", "far miss", "one press"))):
    for name, keep in PAIRS[1:]:
        hi, lo, p, n = own([(tr[i]["st"], s[i], w[i]) for i in range(len(tr)) if keep(tr[i]) and (s[i] or k[i] in bad)], 1, rng)
        print("  %s, %s: a whistle on %.0f%% of successes and %.0f%% of failures of the same blocks; whistling time %.0f%% shorter" % (
            lab, name, 100 * hi, 100 * lo, 100 * (1 - math.log(1 - lo) / math.log(1 - hi))))

print("\n10. THE PAPER'S OTHER COUNTS")
for name, keep in PAIRS[1:]:
    x = [t for t in tr if keep(t)]
    print("  %s: whistles %d, whistled trials with both presses %d, trials with no second press %d" % (
        name, sum(t["n"] for t in x), sum(t["w"] and t["gap"] is not None for t in x), sum(t["gap"] is None for t in x)))

print("\n11. THE PAPER'S PRECISION TEST: log of the gap, whistled minus silent (published t: females -2.3, males -3.6)")


def ols(x):
    a = [math.log(t["gap"]) for t in x if t["w"]]
    b = [math.log(t["gap"]) for t in x if not t["w"]]
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    v = (sum((y - ma) ** 2 for y in a) + sum((y - mb) ** 2 for y in b)) / (len(a) + len(b) - 2)
    return ma - mb, (ma - mb) / math.sqrt(v * (1 / len(a) + 1 / len(b))), len(a), len(b)


for name, keep in PAIRS[1:]:
    x = [t for t in tr if keep(t) and t["gap"] is not None]
    print("  %s, all trials with two presses: %.2f, t = %.2f (%d whistled, %d silent)" % ((name,) + ols(x)))
    print("  %s, successes only: %.2f, t = %.2f (%d whistled, %d silent)" % ((name,) + ols([t for t in x if t["s"]])))
