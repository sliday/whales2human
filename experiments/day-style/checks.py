"""Checks chosen AFTER the score of day_style.py. Standard library only.

  python3 -I checks.py PACIFIC.csv CARIBBEAN.xlsx MEDITERRANEAN.csv [part ...]
"""
import collections
import math
import os
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day_style as d  # noqa: E402

rows, _ = d.load(sys.argv[1:4])
table = d.tables(rows)
PARTS = sys.argv[4:] or list("12345678")
MANY = 9999
family = lambda b: b[:2] if b[0] != "PACIFIC" else (b[0], b[1][0])     # Pacific clan, or named group elsewhere
clan = lambda b: (b[0], b[1][0]) if b[0] == "PACIFIC" else (b[0],)


def rescale(X, key):
    """Values divided by the usual size within each key and length, not within each sea."""
    X = {b: [dict(v) for v in ds] for b, ds in X.items()}
    for k in {key(b) for b in X}:
        for n in d.LENGTHS:
            at = [v for b, ds in X.items() if key(b) == k for v in ds if n in v]
            s = math.sqrt(d.mean([v[n] ** 2 for v in at])) if at else 0
            for v in at:
                v[n] = v[n] / s if s else 0.
    return X


def capped(X, top):
    return {b: [{n: max(-top, min(top, x)) for n, x in v.items()} for v in ds] for b, ds in X.items()}


def line(name, t):
    print(f"   {name:58s} {t[0]:+.3f}  p {t[1]:.4f}  days {t[2]}", flush=True)


def own_scale_world(share, rng, base=table):
    """A true link as strong as `share` of the variance of EACH BLOCK, so that clans with little spread stay small."""
    X = d.values(d.deal(base, rng))
    Y = {}
    for b, ds in X.items():
        size = {}
        for n in d.LENGTHS:
            v = [day[n] ** 2 for day in ds if n in day]
            if v:
                size[n] = math.sqrt(sum(v) / max(len(v) - 1, 1))
        f = [rng.gauss(0, 1) for _ in ds]
        new = []
        for i, day in enumerate(ds):
            # .75: about a quarter of the variance of a daily mean is noise from few calls
            new.append({n: math.sqrt(1 - .75 * share) * x + math.sqrt(.75 * share) * size[n] * f[i] for n, x in day.items()})
        for n in d.LENGTHS:
            at = [day for day in new if n in day]
            if at:
                m = d.mean([day[n] for day in at])
                for day in at:
                    day[n] -= m
        Y[b] = new
    return Y


rng = random.Random(1)
X = d.values(table)
if "1" in PARTS:
    print("1. IS THE NUMBER RULED BY A FEW LOUD DAYS? other ways to weigh, lengths two clicks apart or more")
    size, all_ = collections.Counter(), 0
    for b, i, p, q in d.pairs(X):
        v = (X[b][i][p] ** 2 + X[b][i][q] ** 2) / 2
        size[clan(b)] += v
        all_ += v
    n = collections.Counter(clan(b) for b, i in {(b, i) for b, i, _, _ in d.pairs(X)})
    print("   weight in the planned number (days):", ", ".join(f"{k[-1]} {v / all_:.0%} ({n[k]})" for k, v in size.most_common()))
    line("as planned", d.test(X, rng))
    line("as planned, values capped at 2", d.test(capped(X, 2), rng))
    line("as planned, values capped at 1", d.test(capped(X, 1), rng))
    C = rescale(X, clan)
    line("values in units of each clan's own spread", d.test(C, rng))
    line("   the Pacific", d.test(C, rng, keep=lambda b: b[0] == "PACIFIC"))
    line("   Caribbean and Greece", d.test(C, rng, keep=lambda b: b[0] != "PACIFIC"))
    line("   without the Regular clan", d.test(C, rng, keep=lambda b: b[1][0] != "REG"))
    B = rescale(X, lambda b: b)
    line("values in units of each block's own spread", d.test(B, rng))
    line("   without the Regular clan", d.test(B, rng, keep=lambda b: b[1][0] != "REG"))
    lo, hi = d.interval(C, rng)
    print(f"   95% range over blocks, clan's own spread: {lo:+.3f} to {hi:+.3f}")

if "2" in PARTS:
    print("2. HOW OFTEN WOULD THE PLANNED RULE SAY YES, UNDECIDED, NO if a link is as strong in proportion in every block")
    for share in (0, .3, .4, .5, .7):
        say, r, own = collections.Counter(), [], 0
        N = 300
        for _ in range(N):
            W = own_scale_world(share, rng)
            d.scale(W)
            j = d.judge(W, rng, 299)
            r.append(j["all"][0])
            say["YES" if d.yes(j) else "NO" if r[-1] < d.PLAUSIBLE_LOW and (r[-1] <= 0 or j["all"][1] > .01) else "UNDECIDED"] += 1
            t = d.test(rescale(W, clan), rng, 299)
            own += t[0] > 0 and t[1] <= .05
        r.sort()
        print(f"   true link {share}: mean {d.mean(r):+.3f}, 5% to 95% {r[int(.05 * N)]:+.3f} to {r[int(.95 * N)]:+.3f};",
              ", ".join(f"{k} {say[k] / N:.0%}" for k in ("YES", "UNDECIDED", "NO")), f"; clan's own spread, p <= .05: {own / N:.0%}", flush=True)

REG = lambda b: b[1][0] == "REG"
if "3" in PARTS:
    print("3. THE REGULAR CLAN, the one clan with a link")
    t = d.test(X, rng, keep=REG)
    line("two clicks apart or more", t)
    print(f"   seven clans were looked at: p times 7 = {t[1] * 7:.3f}")
    R = {b: ds for b, ds in X.items() if REG(b)}
    r, part = d.link(R, d.pairs(R))
    for b, i in sorted(part, key=lambda k: -part[k])[:3]:
        line(f"without {b[1][1]} {table[b][i][0]} ({part[b, i] / r:.0%} of the link)", d.test(d.without(R, b, i), rng))
    tops = sorted(part, key=lambda k: -part[k])[:3]
    R3 = {b: [v for i, v in enumerate(ds) if (b, i) not in tops] for b, ds in R.items()}
    line("without these three", d.test(R3, rng))
    for name, keep in (("Galapagos", lambda b: b[1][1] == "GAL"), ("elsewhere", lambda b: b[1][1] != "GAL")):
        line(name, d.test({b: v for b, v in R.items() if keep(b)}, rng))
    line("inner clicks only", d.test(d.values(d.inner(table)), rng, keep=REG))
    line("halves of a day", d.move(d.halves(table), rng, keep=REG))
    line("lengths one click apart", d.test(X, rng, near=True, keep=REG))
    v = collections.defaultdict(list)
    for b, ds in table.items():
        if REG(b):
            for n in d.LENGTHS:
                m = [d.mean([g[-1] for g in day[n]]) * 1000 for _, day in ds if len(day.get(n, ())) >= 10]
                if len(m) > 1:
                    v[n] += [x - d.mean(m) for x in m]
    print("   usual change of the mean last gap between days, ms (days with 10 calls):",
          " ".join(f"{n}: {math.sqrt(d.mean([x * x for x in a])):.0f}" for n, a in sorted(v.items())))

if "4" in PARTS:
    print("4. LENGTHS ONE CLICK APART: how much do wrong counts make?")
    line("as marked", d.test(X, rng, near=True))
    for sea in d.SEAS:
        line("  " + sea, d.test(X, rng, near=True, keep=lambda b: b[0] == sea))
    line("  clan's own spread", d.test(rescale(X, clan), rng, near=True))
    S = d.spread(table)
    for where in ("any", "before", "after", "echo", "first missed", "last missed", "inner missed"):
        for rate in (.027, .048, .1, .2):
            r = sorted(d.link(W, d.pairs(W, True))[0] for W in (d.values(d.world(table, S, rng, where=where, rate=rate)) for _ in range(60)))
            print(f"   no link, {where:12s} in {rate:.1%} of calls: mean {d.mean(r):+.3f}, highest of 60 {r[-1]:+.3f}", flush=True)

if "5" in PARTS:
    print("5. LENGTHS ONE CLICK APART WITHOUT CALLS THAT COULD BE MISCOUNTS")
    print("   left out: a call that, with one inner click taken away or its first or last click taken away, equals a call of that day")
    print("   with one click less, each gap within 10%. Then the same number of calls of each day and length left out at random.")

    def like(a, b):
        return all(abs(x - y) <= .1 * max(x, y) for x, y in zip(a, b))

    def shorter(g):
        yield g[1:]
        yield g[:-1]
        for i in range(len(g) - 1):
            yield g[:i] + [g[i] + g[i + 1]] + g[i + 2:]

    by = collections.defaultdict(list)
    for r in rows:
        by[r.sea, r.group, r.date, len(r.gaps)].append(r.gaps)
    bad = []
    for r in rows:
        src = by[r.sea, r.group, r.date, len(r.gaps) - 1]
        bad.append(any(like(s, g) for s in shorter(r.gaps) for g in src))
    print(f"   {sum(bad)} of {len(rows)} calls are such")
    kept = [r for r, b in zip(rows, bad) if not b]
    line("one click apart", d.test(d.values(d.tables(kept)), rng, near=True))
    line("two clicks apart or more", d.test(d.values(d.tables(kept)), rng))
    lost = collections.Counter((r.sea, r.group, r.date, len(r.gaps)) for r, b in zip(rows, bad) if b)
    res = []
    for _ in range(20):
        idx = collections.defaultdict(list)
        for j, r in enumerate(rows):
            idx[r.sea, r.group, r.date, len(r.gaps)].append(j)
        out = {j for k, c in lost.items() for j in rng.sample(idx[k], c)}
        W = d.values(d.tables([r for j, r in enumerate(rows) if j not in out]))
        res.append(d.link(W, d.pairs(W, True))[0])
    print(f"   as many left out at random, 20 times: mean {d.mean(res):+.3f}, {min(res):+.3f} to {max(res):+.3f}")

if "6" in PARTS:
    print("6. SPEED, the comparison that did find a day")
    V = d.values(d.tables(d.moved_by(rows, lambda q: math.log(d.mean(q.gaps)))))
    line("two clicks apart or more", d.test(V, rng))
    for sea in d.SEAS:
        line("  " + sea, d.test(V, rng, keep=lambda b: b[0] == sea))
    r, part = d.link(V, d.pairs(V))
    b, i = max(part, key=lambda k: part[k])
    line(f"  without {d.name(b)} {table[b][i][0]} ({part[b, i] / r:.0%})", d.test(d.without(V, b, i), rng))
    line("  clan's own spread", d.test(rescale(V, clan), rng))
    line("  clan's own spread, without the Regular clan", d.test(rescale(V, clan), rng, keep=lambda b: b[1][0] != "REG"))
    line("  one click apart", d.test(V, rng, near=True))

if "7" in PARTS:
    print("7. HOW FAR APART IN CLICKS?")

    def step(X, lo, hi, draws=MANY):
        """Link and p for lengths lo to hi clicks apart, with the deals of the plan."""
        X = {b: [dict(v) for v in ds] for b, ds in X.items()}
        P = [(v, p, q) for ds in X.values() for v in ds for p in v for q in v if lo <= q - p <= hi]
        size = sum(v[p] ** 2 + v[q] ** 2 for v, p, q in P) / 2
        now = lambda: sum(v[p] * v[q] for v, p, q in P) / size
        r, hit = now(), 0
        cols = [(n, at, [v[n] for v in at]) for ds in X.values() for n in d.LENGTHS for at in [[v for v in ds if n in v]] if len(at) > 1]
        for _ in range(draws):
            for n, at, v in cols:
                rng.shuffle(v)
                for a, x in zip(at, v):
                    a[n] = x
            hit += abs(now()) >= abs(r) - 1e-12
        return r, (hit + 1) / (draws + 1), len({id(v) for v, _, _ in P})

    C = rescale(X, clan)
    for lo, hi in ((1, 1), (2, 2), (3, 3), (4, 7)):
        line(f"{lo}{'' if hi == lo else ' or more'} apart, as planned", step(X, lo, hi, 1999))
        line("   clan's own spread", step(C, lo, hi, 1999))
        line("   clan's own spread, without the Regular clan", step({b: v for b, v in C.items() if not REG(b)}, lo, hi, 1999))
    S = d.spread(table)
    for where in ("before", "echo", "first missed", "inner missed"):
        r = sorted(d.link(W, d.pairs(W, True))[0] for W in (d.values(d.world(table, S, rng, where=where, rate=.048, bunch=5)) for _ in range(60)))
        print(f"   no link, {where} in 4.8% of calls, all heaped on one day in five: one apart, mean {d.mean(r):+.3f}, highest of 60 {r[-1]:+.3f}", flush=True)

if "8" in PARTS:
    print("8. THE LATER WAY OF WEIGHING (clan's own spread) UNDER THE OTHER PLANNED RULES")
    C = rescale(X, clan)
    r, part = d.link(C, d.pairs(C))
    whole = collections.Counter()
    for (b, i), v in part.items():
        whole[b] += v
    b, i = max(part, key=lambda k: part[k])
    line(f"without {d.name(b)} {table[b][i][0]} ({part[b, i] / r:.0%})", d.test(d.without(C, b, i), rng))
    g = max(whole, key=lambda k: whole[k])
    line(f"without block {d.name(g)} ({whole[g] / r:.0%})", d.test(d.without(C, g), rng))
    tops = sorted(part, key=lambda k: -part[k])[:3]
    line("without the three days that add most", d.test({b: [v for i, v in enumerate(ds) if (b, i) not in tops] for b, ds in C.items()}, rng))
    for keep, name in ((lambda b: True, "all"), (lambda b: b[1][0] != "REG", "without the Regular clan")):
        line(f"inner clicks only, {name}", d.test(rescale(d.values(d.inner(table)), clan), rng, keep=keep))
    for share in (0, .1, .2, .3, .4):
        v = sorted(d.link(W, d.pairs(W))[0] for W in (rescale(own_scale_world(share, rng), clan) for _ in range(300)))
        print(f"   true link {share}: mean {d.mean(v):+.3f}, 5% to 95% {v[15]:+.3f} to {v[285]:+.3f}", flush=True)
    for where, rate in (("before", .048), ("echo", .048), ("after", .048)):
        S = d.spread(table)
        h = []
        for _ in range(200):
            t = d.test(rescale(d.values(d.world(table, S, rng, where=where, rate=rate, bunch=5)), clan), rng, 199)
            h.append(t[0] > 0 and t[1] <= .05)
        print(f"   no link, extra click {where}, {rate:.1%} heaped: p <= .05 in {d.mean(h):.1%}", flush=True)
