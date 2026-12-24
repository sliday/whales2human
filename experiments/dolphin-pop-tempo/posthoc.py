"""Checks chosen after the score. python3 -I posthoc.py --data DIR"""
import argparse, collections, importlib.util, math, os, random, statistics as st

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(here, "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
folder = ap.parse_args().data
S.check(folder)
rng = random.Random(7)
solo, tt = S.read_solo(folder), S.read_table(folder)
src = list(enumerate(solo))
mates = [(k, s) for k, (_, a, b) in enumerate(tt) for s in (a, b)]
lengths = [len(a) for _, a, _ in tt]
levels = {"strict": S.Chance(src, "strict", lengths, rng), "mates": S.Chance(mates, "strict", lengths, rng),
          "loose": S.Chance(src, "loose", lengths, rng)}


def compare(stat, trains, ch, count=4000, low=False):
    use = [t for t in trains if len(t[1]) in ch.pool]
    seen = stat([(a, b) for _, a, b in use])
    null = [stat([rng.choice(ch.pool[len(a)])[:2] for _, a, _ in use]) for _ in range(count)]
    hit = sum(v <= seen if low else v >= seen for v in null)
    return seen, S.quant(null, .5), S.quant(null, .05 if low else .95), (1 + hit) / (1 + count)


def line(name, stat, trains=tt, low=False):
    print(f"   {name}")
    for k, ch in levels.items():
        s, m, q, p = compare(stat, trains, ch, low=low)
        print(f"      {k}: {s:+.3f}, chance median {m:+.3f}, {'5%' if low else '95%'} {q:+.3f}, p {p:.4f}")


follow = lambda pp: S.follow([S.parts(a, b) for a, b in pp])


def follow_raw(pp):
    x = [v - sum(a) / len(a) for a, _ in pp for v in a]
    y = [v - sum(b) / len(b) for _, b in pp for v in b]
    return sum(p * q for p, q in zip(x, y)) / math.sqrt(sum(p * p for p in x) * sum(q * q for q in y))


def equal(pp):
    """Every train counts the same: mean of Fisher's z."""
    z = []
    for a, b in pp:
        c, x, y = S.parts(a, b)
        z.append(math.atanh(max(-.99, min(.99, c / math.sqrt(x * y)))))
    return sum(z) / len(z)


def slope(v):
    n = len(v)
    x = [k - (n - 1) / 2 for k in range(n)]
    return sum(p * math.log(q) for p, q in zip(x, v)) / sum(p * p for p in x)


def slopes(pp):
    return S.pearson([slope(a) for a, _ in pp], [slope(b) for _, b in pp])


def gap(pp):
    """Mean distance between the two males' mean tempo in a train, in logs."""
    return st.mean(abs(st.mean(map(math.log, a)) - st.mean(map(math.log, b))) for a, b in pp)


print("1. following measured in other ways")
line("as planned", follow)
line("seconds instead of logs", follow_raw)
line("trains of 5 or more intervals", follow, [t for t in tt if len(t[1]) >= 5])
line("trains of 5 or more intervals, each counts the same", equal, [t for t in tt if len(t[1]) >= 5])
line("trains of 3 or more: does the slope of the train agree?", slopes, [t for t in tt if len(t[1]) >= 3])
print("\n2. each pair of males alone, following against strict")
for d in ("RR", "KS", "PB", "SB", "AC"):
    s, m, q, p = compare(follow, [t for t in tt if t[0] == d], levels["strict"])
    print(f"   {d}: {s:+.2f}, chance median {m:+.2f}, 95% {q:+.2f}, p {p:.4f}")
print("\n3. is the mean tempo of the two males closer than one for one requires? (distance in logs, low = close)")
line("all trains", gap, low=True)
for d in ("RR", "KS", "PB", "SB", "AC"):
    use = [t for t in tt if t[0] != d]
    print(f"   without {d}: " + ", ".join("%s p %.4f" % (k, compare(gap, use, ch, low=True)[3]) for k, ch in levels.items()))

print("\n4. is it rare that two trains go one for one? Share of steps that change animal while both pop")


def both(lab):
    """Steps from the last pop before the second animal starts to the first pop after one has stopped."""
    lo = max(lab.index("A"), lab.index("B"))
    hi = min(len(lab) - 1 - lab[::-1].index("A"), len(lab) - 1 - lab[::-1].index("B"))
    return lab[lo - 1:hi + 2]


obs = []
for d, b, lab in S.read_bearings(folder):
    if len(b) >= 7 and len(set(lab)) == 2:
        w = both(lab)
        obs.append((d, len(w) - 1, sum(p != q for p, q in zip(w, w[1:]))))
print("   real:", sum(c for *_, c in obs), "of", sum(n for _, n, _ in obs), "steps;",
      sum(n == c for _, n, c in obs), "of", len(obs), "trains one for one throughout")
pop = {}
for need in {n for _, n, _ in obs}:
    got = []
    ok = [s for s in solo if len(s) + 1 >= min(need / 2, 14)]
    while len(got) < 1500:
        s, t = rng.choice(ok), rng.choice(ok)
        if s is t:
            continue
        pa = [0.0]
        for v in s:
            pa.append(pa[-1] + v)
        pb = [rng.uniform(-sum(t), pa[-1])]
        for v in t:
            pb.append(pb[-1] + v)
        lab = [k for _, k in sorted([(x, "A") for x in pa] + [(x, "B") for x in pb])]
        w = both(lab)
        if len(w) - 1 >= min(need, 14):
            i = rng.randrange(len(w) - min(need, 14))
            w = w[i:i + min(need, 14) + 1]
            got.append(sum(p != q for p, q in zip(w, w[1:])) / (len(w) - 1))
    pop[need] = got
tot, full = [], []
for _ in range(4000):
    pick = [(n, rng.choice(pop[n])) for _, n, _ in obs]
    tot.append(sum(n * v for n, v in pick) / sum(n for n, _ in pick))
    full.append(sum(v == 1 for _, v in pick))
real = sum(c for *_, c in obs) / sum(n for _, n, _ in obs)
rf = sum(n == c for _, n, c in obs)
print(f"   lone trains laid over each other at random: share of steps median {S.quant(tot, .5):.1%}, 95% {S.quant(tot, .95):.1%}, "
      f"real {real:.1%}, p {(1 + sum(v >= real for v in tot)) / 4001:.4f}")
print(f"   trains one for one throughout: chance median {S.quant(full, .5)}, 95% {S.quant(full, .95)}, real {rf}, "
      f"p {(1 + sum(v >= rf for v in full)) / 4001:.4f}")

print("\n5. partners from the same pair of males, but from another of their trains, one for one")


def same_pair(n, d, k, size=400):
    """Male 1 of train k is replaced by a run from another train of the same pair, and so is male 2."""
    left = [(j, a) for j, (e, a, _) in enumerate(tt) if e == d and len(a) >= n]
    right = [(j, b) for j, (e, _, b) in enumerate(tt) if e == d and len(b) >= n]
    if len({j for j, _ in left}) < 2:
        return []
    got = []
    for _ in range(200000):
        p = S.pair(left + [(j, b) for j, b in right], n, "strict", rng, left + right)
        if p:
            got.append(p)
            if len(got) == size:
                break
    return got


pools = [same_pair(len(a), d, k) for k, (d, a, _) in enumerate(tt)]
use = [(t, p) for t, p in zip(tt, pools) if len(p) >= 50]
print("   trains used:", len(use), dict(collections.Counter(t[0] for t, _ in use)))
for name, stat, low in (("published r", lambda pp: S.pearson([v for a, _ in pp for v in a], [v for _, b in pp for v in b]), False),
                        ("following", follow, False), ("distance of mean tempo", gap, True)):
    seen = stat([(a, b) for (_, a, b), _ in use])
    null = [stat([rng.choice(p) for _, p in use]) for _ in range(4000)]
    hit = sum(v <= seen if low else v >= seen for v in null)
    print(f"   {name}: {seen:+.3f}, chance median {S.quant(null, .5):+.3f}, "
          f"{'5%' if low else '95%'} {S.quant(null, .05 if low else .95):+.3f}, p {(1 + hit) / 4001:.4f}")

print("\n6. would the planned rule notice males who share only the slow trend of a train? 500 made-up tables each")


def trend_only(share):
    out = []
    for d, n in zip([t[0] for t in tt], lengths):
        ok = [s for s in solo if len(s) >= n]
        while True:
            s, t = rng.choice(ok), rng.choice(ok)
            i, j = rng.randrange(len(s) - n + 1), rng.randrange(len(t) - n + 1)
            a, o = s[i:i + n], t[j:j + n]
            sa, so = slope(a), slope(o)
            m = st.mean(map(math.log, a)) - st.mean(map(math.log, o))
            b = [math.exp(math.log(v) + m + share * (sa - so) * (k - (n - 1) / 2)) for k, v in enumerate(o)]
            pa, pb, good = 0.0, rng.random() * a[0], True
            for u, v in zip(a, b):
                pa += u
                good &= pa > pb
                pb += v
                good &= pb > pa
            if good:
                out.append((d, a, b))
                break
    return out


for share in (1, .7):
    c, ff, ss = collections.Counter(), [], []
    for _ in range(500):
        t = trend_only(share)
        m = S.Chance([(k, s) for k, (_, a, b) in enumerate(t) for s in (a, b)], "strict", lengths, rng, size=150, tries_max=20000)
        v, r, _ = S.judge(t, {"strict": levels["strict"], "mates": m, "loose": levels["loose"]}, rng, 300)
        c[v] += 1
        ff.append(r["strict"]["seen"])
        ss.append(slopes([(a, b) for _, a, b in t if len(a) >= 3]))
    print(f"   male 2 takes {share:.0%} of the trend: " + ", ".join(f"{k} {c[k] / 500:.1%}" for k in ("FOLLOW", "NOT SHOWN", "UNDECIDED"))
          + f"; median following {st.median(ff):+.2f}, median agreement of slopes {st.median(ss):+.2f}")

print("\n7. does a cleaner one-for-one order explain the close mean tempo? No two pops nearer than a set time")
import csv
with open(os.path.join(folder, "full_dataset_for_linear_regression.csv"), encoding="utf-8-sig") as f:
    sub = [float(r["Duration (s)"]) for r in csv.DictReader(f) if r["Label"].strip() in ("SIPI", "SIPI1", "SIPI2")]
print(f"   time to the next pop in all {len(sub)} steps of trains of two males: 1% {S.quant(sub, .01) * 1000:.0f} ms, "
      f"5% {S.quant(sub, .05) * 1000:.0f} ms, median {S.quant(sub, .5) * 1000:.0f} ms")


def clean(source, n, sep, size=1000, tries=1500000):
    ok, got = [x for x in source if len(x[1]) >= n], []
    for _ in range(tries):
        (g, s), (h, t) = rng.choice(ok), rng.choice(ok)
        if g == h:
            continue
        i, j = rng.randrange(len(s) - n + 1), rng.randrange(len(t) - n + 1)
        a, b = s[i:i + n], t[j:j + n]
        pa, pb = 0.0, rng.random() * a[0]
        good = pb >= sep and a[0] - pb >= sep
        for u, v in zip(a, b):
            if not good:
                break
            pa += u
            good = pa - pb >= sep
            pb += v
            good = good and pb - pa >= sep
        if good:
            got.append((a, b))
            if len(got) == size:
                break
    return got


for sep in (.01, .02, .03):
    for name, source in (("lone males", src), ("mates", mates)):
        pools = {n: clean(source, n, sep) for n in set(lengths)}
        use = [(a, b) for _, a, b in tt if len(pools[len(a)]) >= 50]
        out = []
        for stat, low in ((gap, True), (follow, False), (lambda pp: S.pearson([v for a, _ in pp for v in a], [v for _, b in pp for v in b]), False)):
            seen = stat(use)
            null = [stat([rng.choice(pools[len(a)]) for a, _ in use]) for _ in range(4000)]
            hit = sum(v <= seen if low else v >= seen for v in null)
            out.append(f"{seen:+.3f} against {S.quant(null, .5):+.3f}, p {(1 + hit) / 4001:.4f}")
        print(f"   {sep * 1000:.0f} ms, {name}, {len(use)} trains: distance {out[0]} | following {out[1]} | published r {out[2]}")

print("\n8. the program's strict rule has a line that the plan does not name: the last pop of male 2 comes less than one interval"
      "\n   of male 1 after his last pop. With and without that line, five fresh pools of 1,500 each, 4,000 tables a pool")


def as_written(n):
    """A B A B to the end and nothing more, as the plan says."""
    ok = [x for x in src if len(x[1]) >= n]
    while True:
        (g, s), (h, t) = rng.choice(ok), rng.choice(ok)
        i, j = rng.randrange(len(s) - n + 1), rng.randrange(len(t) - n + 1)
        a, b = s[i:i + n], t[j:j + n]
        pa, pb, good = 0.0, rng.random() * a[0], g != h
        for u, v in zip(a, b):
            pa += u
            good = good and pa > pb
            pb += v
            good = good and pb > pa
        if good:
            return a, b


stats = (("published r", lambda pp: S.pearson([v for a, _ in pp for v in a], [v for _, b in pp for v in b]), False),
         ("following", follow, False), ("distance of mean tempo", gap, True))
real = [(a, b) for _, a, b in tt]
for name in ("program", "plan as written"):
    rows = collections.defaultdict(list)
    for _ in range(5):
        if name == "program":
            c = S.Chance(src, "strict", lengths, rng)
            pools = {n: [p[:2] for p in c.pool[n]] for n in c.pool}
        else:
            pools = {n: [as_written(n) for _ in range(1500)] for n in set(lengths)}
        tables = [[rng.choice(pools[n]) for n in lengths] for _ in range(4000)]
        for k, stat, low in stats:
            seen = stat(real)
            v = [stat(x) for x in tables]
            rows[k].append((sum(x <= seen if low else x >= seen for x in v) / 4000, S.quant(v, .5), S.quant(v, .05 if low else .95)))
    for k, v in rows.items():
        print(f"   {name}, {k}: share as far out {st.mean(x[0] for x in v):.3f} (pools {min(x[0] for x in v):.3f} to {max(x[0] for x in v):.3f}), "
              f"median {st.mean(x[1] for x in v):+.3f}, limit {st.mean(x[2] for x in v):+.3f}")
