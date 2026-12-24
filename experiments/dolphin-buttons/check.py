"""Independent recount of T-2537, written from plan.md alone (no code from score.py).

  python3 -I check.py TABLE > check-review.txt    (about a minute; check.txt is the output of score.py --check)

Standard library only. Part A follows the plan. Part B holds attacks chosen by the reviewer
after the score; they are not part of the planned rule.
"""
import csv
import math
import random
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from math import comb, exp, log, sqrt

PAIR, ID, PHASE, DATE, SESS, WHO, DELAY, OUT, GAP, WH, NWH = 0, 1, 3, 4, 5, 6, 8, 9, 11, 12, 13
with open(sys.argv[1], encoding="utf-8-sig", newline="") as fh:
    RAW = list(csv.reader(fh))[1:]


class Trial:
    pass


T = []
for r in RAW:
    t = Trial()
    t.pair, t.num, t.phase, t.date, t.sess, t.who = r[PAIR], int(r[ID]), r[PHASE], r[DATE], r[SESS], r[WHO]
    t.delay = int(r[DELAY])
    t.group = "together" if t.delay == 0 else ("1-5" if t.delay <= 5 else "6-20")
    t.ok = 1 if r[OUT] == "Success" else 0
    t.gap = float(r[GAP]) if r[GAP].replace(".", "", 1).isdigit() else None
    t.whistle, t.count = int(r[WH]), int(r[NWH])
    t.day = (t.pair, t.date)
    t.session = (t.pair, t.date, t.sess)
    t.block = (t.pair, t.date, t.sess, t.phase, t.group)
    t.near = (not t.ok) and t.gap is not None and t.gap <= 3
    T.append(t)
BYNUM = {(t.pair, t.num): t for t in T}
for t in T:
    for name, step in (("before", -1), ("after", 1)):
        u = BYNUM.get((t.pair, t.num + step))
        setattr(t, name, u if u is not None and u.session == t.session else None)
SESSIONS = defaultdict(list)
for t in T:
    SESSIONS[t.session].append(t)
for v in SESSIONS.values():
    for i, t in enumerate(v):
        t.pos = i


# --- Student t, 97.5% point, by numerical integration and bisection
def t975(df):
    c = exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / sqrt(df * math.pi)

    def area(x, n=400):
        h = x / n
        f = lambda z: c * (1 + z * z / df) ** (-(df + 1) / 2)
        return h / 3 * (f(0) + f(x) + 4 * sum(f((2 * i + 1) * h) for i in range(n // 2)) + 2 * sum(f(2 * i * h) for i in range(1, n // 2)))
    lo, hi = 1.0, 13.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if area(m) < 0.475 else (lo, m)
    return lo


TCACHE = {}


def crit(df):
    if df not in TCACHE:
        TCACHE[df] = t975(df)
    return TCACHE[df]


# --- conditional maximum likelihood by bisection on exact hypergeometric weights
def tables(rows):
    """rows of (block, day, x, y) -> informative 2x2 tables"""
    g = defaultdict(list)
    for b, d, x, y in rows:
        g[b, d].append((x, y))
    out = []
    for (b, d), v in g.items():
        n, x, y = len(v), sum(a for a, _ in v), sum(c for _, c in v)
        if 0 < x < n and 0 < y < n:
            lo, hi = max(0, x + y - n), min(x, y)
            out.append((d, sum(a * c for a, c in v), [(k, comb(x, k) * comb(n - x, y - k)) for k in range(lo, hi + 1)], n))
    return out


def mean_var(weights, psi):
    base = weights[0][0]
    w = [(k, c * psi ** (k - base)) for k, c in weights]
    z = sum(c for _, c in w)
    m = sum(k * c for k, c in w) / z
    return m, sum((k - m) ** 2 * c for k, c in w) / z


def estimate(rows):
    tab = tables(rows)
    if not tab:
        return None
    lo, hi = -7.0, 7.0
    gap = lambda th: sum(a - mean_var(w, exp(th))[0] for _, a, w, _ in tab)
    if gap(lo) <= 0 or gap(hi) >= 0:
        return None
    for _ in range(45):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if gap(m) > 0 else (lo, m)
    th = (lo + hi) / 2
    push, info = defaultdict(float), 0.0
    for d, a, w, _ in tab:
        m, v = mean_var(w, exp(th))
        push[d] += a - m
        info += v
    return dict(th=th, push={d: p / info for d, p in push.items()}, trials=sum(n for *_, n in tab), blocks=len(tab))


def ci(th, push):
    k = len(push)
    if k < 5:
        return None
    se = sqrt(k / (k - 1) * sum(p * p for p in push.values()))
    return th - crit(k - 1) * se, th + crit(k - 1) * se


def text(name, e):
    if e is None:
        return "%s | no estimate" % name
    c = ci(e["th"], e["push"])
    rng = "%.2f to %.2f" % (exp(c[0]), exp(c[1])) if c else "too few days"
    return "%s | %.2f | %s | %d trials, %d blocks, %d days" % (name, exp(e["th"]), rng, e["trials"], e["blocks"], len(e["push"]))


def own_whistle(t):
    return t.whistle


def Q(trials, x=own_whistle, block=lambda t: t.block):
    return estimate([(block(t), t.day, x(t), t.ok) for t in trials])


def neighbours(trials):
    use = [t for t in trials if t.before is not None and t.after is not None]
    e = [Q(use), Q(use, lambda t: t.before.whistle), Q(use, lambda t: t.after.whistle)]
    if any(z is None for z in e):
        return None
    th = e[0]["th"] - (e[1]["th"] + e[2]["th"]) / 2
    days = set().union(*[z["push"] for z in e])
    push = {d: e[0]["push"].get(d, 0) - (e[1]["push"].get(d, 0) + e[2]["push"].get(d, 0)) / 2 for d in days}
    return th, push, [exp(z["th"]) for z in e], len(use)


FEM, MAL = [t for t in T if t.pair == "CA"], [t for t in T if t.pair == "DR"]
SETS = (("both", T), ("females", FEM), ("males", MAL))
NEARSET = lambda v: [t for t in v if t.ok or t.near]

print("PART A: THE PLAN, RECOUNTED")
for name, v in SETS[1:]:
    print(name, len(v), "trials,", len({t.day for t in v}), "days,", sum(t.ok for t in v), "successes,",
          sum(t.whistle for t in v), "whistled; one press", sum((not t.ok) and t.gap is None for t in v),
          "near", sum(t.near for t in v), "far", sum((not t.ok) and t.gap is not None and t.gap > 3 for t in v))
    a = Counter((t.whistle, t.ok) for t in v)
    n = len(v)
    g2 = 2 * sum(o * log(o * n / ((a[x, 0] + a[x, 1]) * (a[0, y] + a[1, y]))) for (x, y), o in a.items())
    print("   deviance %.3f, plain odds ratio %.2f" % (g2, a[1, 1] * a[0, 0] / (a[1, 0] * a[0, 1])))
missing = {p: sorted(set(range(1, max(t.num for t in v) + 1)) - {t.num for t in v}) for p, v in SETS[1:]}
print("missing trial numbers", {p: len(m) for p, m in missing.items()}, "blocks", len({t.block for t in T}))
for name, v in SETS:
    print(text("Q1 " + name, Q(v)))
    r = neighbours(v)
    c = ci(r[0], r[1])
    print("Q2 %s | %.2f | %.2f to %.2f | %d trials, %d days | this %.2f before %.2f after %.2f" % (
        (name, exp(r[0]), exp(c[0]), exp(c[1]), r[3], len(r[1])) + tuple(r[2])))
    print(text("Q3 " + name, Q(NEARSET(v))))
fine = lambda t: (t.block, t.delay, t.who)
print(text("Q1 exact delay and dolphin sent second", Q(T, block=fine)))
print(text("Q3 exact delay and dolphin sent second", Q(NEARSET(T), block=fine)))


def mh(v):
    """Success with and without a whistle, exact fractions, Mantel-Haenszel weights."""
    g = defaultdict(lambda: [0, 0, 0, 0])
    for t in v:
        g[t.block][0 if t.whistle else 2] += 1
        g[t.block][1 if t.whistle else 3] += t.ok
    a = b = c = Fraction(0)
    n = same = 0
    for w, ws, s, ss in g.values():
        if w and s:
            q = Fraction(w * s, w + s)
            a, b, c = a + q * Fraction(ws, w), b + q * Fraction(ss, s), c + q
            n += w + s
            same += (w + s) * ((ws + ss) in (0, w + s))
    return float(a / c), float(b / c), n, same


for name, v in SETS:
    a, b, n, same = mh(v)
    print("in-block success %s: %.1f%% with, %.1f%% without; %d trials, of which %d in blocks with one outcome only" % (
        name, 100 * a, 100 * b, n, same))
# exact block-kept mean of whistled successes
for name, v in SETS[1:]:
    g = defaultdict(list)
    for t in v:
        g[t.block].append(t)
    got = sum(t.whistle * t.ok for t in v)
    flat = sum(t.whistle for t in v) * sum(t.ok for t in v) / len(v)
    kept = sum(sum(t.whistle for t in b) * sum(t.ok for t in b) / len(b) for b in g.values())
    print("training mix %s: %.0f%% of the extra whistled successes" % (name, 100 * (kept - flat) / (got - flat)))

print("\nPART B: ATTACKS CHOSEN BY THE REVIEWER, AFTER THE SCORE")
print("B1. Day resampling, 4,000 draws, 95% range of the odds ratio")
rng = random.Random(11)
for name, v in SETS:
    for q, sel in (("Q1", v), ("Q3", NEARSET(v))):
        e = Q(sel)
        days = defaultdict(list)
        for tab in tables([(t.block, t.day, t.whistle, t.ok) for t in sel]):
            days[tab[0]].append(tab)
        keys = list(days)
        # one-step estimate: pushes resampled around the full estimate
        z = sorted(e["th"] + sum(e["push"][rng.choice(keys)] for _ in keys) for _ in range(4000))
        print("  %s %s: %.2f to %.2f" % (q, name, exp(z[100]), exp(z[3899])))

print("B2. Shorter runs, each pair alone")
for size in (8, 5, 4):
    for name, v in SETS:
        b = lambda t: (t.block, t.pos // size)
        print("  runs of %d:" % size, text("Q1 " + name, Q(v, block=b)))
        print("  runs of %d:" % size, text("Q3 " + name, Q(NEARSET(v), block=b)))

print("B3. Whistle rows turned round inside each session (keeps bursts of whistling), 5,000 turns")


def stat(rows):
    s = 0.0
    g = defaultdict(lambda: [0, 0, 0, 0])
    for b, x, y in rows:
        c = g[b]
        c[0] += 1
        c[1] += x
        c[2] += y
        c[3] += x & y
    return sum(c[3] - c[1] * c[2] / c[0] for c in g.values())


rng = random.Random(12)
for q, near in (("Q1", False), ("Q3", True)):
    for name, v in SETS:
        keys = {t.session for t in v}
        seqs = [SESSIONS[k] for k in SESSIONS if k in keys]

        def value(turn):
            rows = []
            for s in seqs:
                k = turn(len(s))
                for i, t in enumerate(s):
                    if not near or t.ok or t.near:
                        rows.append((t.block, s[(i + k) % len(s)].whistle, t.ok))
            return stat(rows)
        real = value(lambda n: 0)
        fake = [value(lambda n: rng.randrange(n)) for _ in range(5000)]
        print("  %s %s: extra whistled successes %.1f, turned %.1f on average, p = %.4f" % (
            q, name, real, sum(fake) / len(fake), (1 + sum(f >= real - 1e-9 for f in fake)) / 5001))

print("B4. Whistle of a trial n places away in the same session")
for name, v in SETS:
    row = []
    for lag in (-3, -2, -1, 0, 1, 2, 3):
        use = [(t, SESSIONS[t.session][t.pos + lag]) for t in v if 0 <= t.pos + lag < len(SESSIONS[t.session])]
        e = estimate([(t.block, t.day, u.whistle, t.ok) for t, u in use])
        c = ci(e["th"], e["push"])
        row.append("%+d: %.2f (%.2f-%.2f)" % (lag, exp(e["th"]), exp(c[0]), exp(c[1])))
    print("  %s %s" % (name, "; ".join(row)))

print("B5. Without phases 5 and 6, where the start place changed between trials and is not in the table")
for name, v in SETS:
    u = [t for t in v if t.phase not in "56"]
    print("  " + text("Q1 " + name, Q(u)))
    print("  " + text("Q3 " + name, Q(NEARSET(u))))

print("B6. Log gap, whistled minus silent, inside blocks (t uses days as the unit)")
for lab, sel in (("two presses", lambda t: t.gap is not None), ("successes only", lambda t: t.ok and t.gap)):
    for name, v in SETS:
        g = defaultdict(list)
        for t in v:
            if sel(t):
                g[t.block, t.day].append((t.whistle, log(t.gap)))
        top, bot = defaultdict(float), defaultdict(float)
        for (_, d), z in g.items():
            m = sum(x for x, _ in z) / len(z)
            for x, y in z:
                top[d] += (x - m) * y
                bot[d] += (x - m) ** 2
        info = sum(bot.values())
        est = sum(top.values()) / info
        push = {d: (top[d] - est * bot[d]) / info for d in top if bot[d] > 0}
        c = ci(est, push)
        print("  %s, %s: %+.2f (%.2f to %.2f)" % (lab, name, est, c[0], c[1]))

print("B7. Steady whistling rate: whistling time of a near miss as a share of a success, blocks kept\n  (a free rate for every small block overstates the difference; C1 is the better guide)")
for name, v in SETS[1:]:
    for lab, sel in (("near misses", NEARSET(v)), ("all failures", v)):
        g = defaultdict(list)
        for t in sel:
            g[t.block].append(t)
        g = [b for b in g.values() if 0 < sum(t.ok for t in b) < len(b) and 0 < sum(t.whistle for t in b) < len(b)]

        def best(ratio):
            """log likelihood with a free whistling rate for each block"""
            total = 0.0
            for b in g:
                a = [sum(1 for t in b if t.ok == o and t.whistle == x) for o in (1, 0) for x in (1, 0)]
                f = lambda h: (a[0] * log(-math.expm1(-h)) - a[1] * h + a[2] * log(-math.expm1(-h * ratio)) - a[3] * h * ratio)
                lo, hi = -8.0, 4.0
                for _ in range(50):
                    p, q = lo + (hi - lo) / 3, hi - (hi - lo) / 3
                    lo, hi = (p, hi) if f(exp(p)) < f(exp(q)) else (lo, q)
                total += f(exp((lo + hi) / 2))
            return total
        r = max((best(x / 100), x) for x in range(5, 151))[1]
        print("  %s, %s: %d%% (so %d%% shorter)" % (name, lab, r, 100 - r))

print("B7b. In-block success when both dolphins pressed (success against near miss)")
for name, v in SETS:
    a, b, n, _ = mh(NEARSET(v))
    print("  %s: %.1f%% with, %.1f%% without, %d trials" % (name, 100 * a, 100 * b, n))
print("B8. Leaving out one day: smallest lower limit")
for name, v in SETS:
    for q, sel in (("Q1", v), ("Q3", NEARSET(v))):
        z = []
        for d in Q(sel)["push"]:
            e = Q([t for t in sel if t.day != d])
            z.append((exp(ci(e["th"], e["push"])[0]), exp(e["th"]), d[1]))
        z.sort()
        print("  %s %s: lower limit %.2f with odds ratio %.2f, without %s; below 1 for %d of %d days" % (
            (q, name) + z[0] + (sum(x[0] < 1 for x in z), len(z))))

print("\nPART C: MADE-UP WHISTLES, OWN CODE")
sig = lambda z: 1 / (1 + exp(-max(-500.0, min(500.0, z))))
BL = defaultdict(list)
for t in T:
    BL[t.block].append(t)


def rate(get):
    """share in the block, pulled to the share of the pair and phase by two pretend trials"""
    phase = defaultdict(list)
    for t in T:
        phase[t.pair, t.phase].append(get(t))
    out = {}
    for b, v in BL.items():
        p = phase[v[0].pair, v[0].phase]
        out[b] = (sum(map(get, v)) + 2 * (sum(p) + 0.5) / (len(p) + 1)) / (len(v) + 2)
    return out


PW, PS = rate(lambda t: t.whistle), rate(lambda t: t.ok)
logit = lambda p: log(p / (1 - p))


def wander(memory, rng):
    out = {}
    for v in SESSIONS.values():
        x = rng.gauss(0, 1)
        for t in v:
            out[t.pair, t.num] = x
            x = memory * x + sqrt(1 - memory * memory) * rng.gauss(0, 1)
    return out


print("C1. A near miss has only a share of the whistling time of a success; real outcomes, whistles do nothing. Q3 odds ratio, mean of 300")
for name, v in SETS[1:]:
    sel = NEARSET(v)
    inb = defaultdict(list)
    for t in sel:
        inb[t.block].append(t.ok)
    for share in (0.75, 0.67, 0.56, 0.5):
        rng = random.Random(21)
        h = {}
        for b, oks in inb.items():
            lo, hi = 1e-6, 30.0
            for _ in range(50):
                m = (lo + hi) / 2
                e = sum(-math.expm1(-m * (1 if o else share)) for o in oks) / len(oks)
                lo, hi = (m, hi) if e < PW[b] else (lo, m)
            h[b] = m
        z = []
        for _ in range(300):
            e = estimate([(t.block, t.day, int(rng.random() < -math.expm1(-h[t.block] * (1 if t.ok else share))), t.ok) for t in sel])
            if e:
                z.append(e["th"])
        print("  %s, share %.2f: %.2f" % (name, share, exp(sum(z) / len(z))))

print("C2. Whistles wander on their own, real outcomes kept, 400 sets: how often Q1 and Q3 say yes (should be about 2.5%)")
for amp in (1.0, 2.5):
    for memory in (0.95, 0.8, 0.5):
        rng = random.Random(22)
        a = b = 0
        for _ in range(400):
            x = wander(memory, rng)
            w = {t: int(rng.random() < sig(logit(PW[t.block]) + amp * x[t.pair, t.num])) for t in T}
            e, f = Q(T, w.get), Q(NEARSET(T), w.get)
            a += bool(e) and ci(e["th"], e["push"])[0] > 0
            b += bool(f) and ci(f["th"], f["push"])[0] > 0
        print("  strength %.1f, memory %.2f: Q1 %.1f%%, Q3 %.1f%%" % (amp, memory, a / 4, b / 4))

print("C3. One slow mood drives both, 400 sets: is memory 0.95 strong enough to give 3.14?")
for memory, amp in ((0.95, 2.5), (0.95, 3.5), (0.95, 5.0), (0.9, 2.0), (0.9, 2.5)):
    rng = random.Random(23)
    q1 = yes = n = high = 0
    for _ in range(400):
        x = wander(memory, rng)
        w = {t: int(rng.random() < sig(logit(PW[t.block]) + amp * x[t.pair, t.num])) for t in T}
        s = {t: int(rng.random() < sig(logit(PS[t.block]) + amp * x[t.pair, t.num])) for t in T}
        use = [t for t in T if t.before is not None and t.after is not None]
        e = [estimate([(t.block, t.day, g(t), s[t]) for t in u]) for u, g in (
            (T, w.get), (use, w.get), (use, lambda t: w[t.before]), (use, lambda t: w[t.after]))]
        if any(k is None for k in e):
            continue
        n += 1
        q1 += e[0]["th"]
        th = e[1]["th"] - (e[2]["th"] + e[3]["th"]) / 2
        push = {d: e[1]["push"].get(d, 0) - (e[2]["push"].get(d, 0) + e[3]["push"].get(d, 0)) / 2
                for d in set().union(*[k["push"] for k in e[1:]])}
        yes += ci(th, push)[0] > 0
        high += th >= log(1.92)
    print("  memory %.2f, strength %.1f: Q1 mean %.2f, Q2 yes %.1f%%, lead as large as 1.92 %.1f%%" % (
        memory, amp, exp(q1 / n), 100 * yes / n, 100 * high / n))
