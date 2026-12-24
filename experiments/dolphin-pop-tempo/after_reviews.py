"""Answers to the reviews of @DenisSergeevitch and @siriusfreak in #2526. python3 -I after_reviews.py --data DIR   (about 15 seconds)

All of it was chosen AFTER the score. score.py, posthoc.py, followup.py and review_check.py stay as they were.
1  the chance levels under each reading of the end of a train: five fresh sets of random pairs each, 4,000 tables a set
2  how often two lone trains go one for one by luck, with the rule as the plan words it
3  pops in the table against pops in the sheet of directions, for every train of the pairs SB and RR
4  where male 2 calls against male 1 in train 14, before and after the odd interval
5  the lines of the released R program behind our remarks on it
6  a Python port of that program: as released, with its own fixed limits, and with the rows in step
7  how much of the spread of the intervals lies between trains and not inside them
"""
import argparse, collections, html, importlib.util, os, random, re, statistics as st, zipfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(here, "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
folder = ap.parse_args().data
S.check(folder)
rng = random.Random(25262)
solo, tt = S.read_solo(folder), S.read_table(folder)
lone = list(enumerate(solo))
mates = [(k, s) for k, (_, x, y) in enumerate(tt) for s in (x, y)]
lengths = sorted({len(x) for _, x, _ in tt})


def one_for_one(a, b, x):
    pa, pb = 0.0, x
    for u, v in zip(a, b):
        pa += u
        if pa <= pb:
            return False
        pb += v
        if pb <= pa:
            return False
    return True


def late(a, b, x):
    """How long after the last pop of male 1 the last pop of male 2 comes."""
    return x + sum(b) - sum(a)


RULES = [("one for one, lone males: plan as written", lone, one_for_one),
         ("one for one, lone males: score.py, with its extra line", lone, lambda a, b, x: one_for_one(a, b, x) and late(a, b, x) < a[-1]),
         ("one for one, other shared trains: plan as written", mates, one_for_one),
         ("one for one, other shared trains: score.py, with its extra line", mates, lambda a, b, x: one_for_one(a, b, x) and late(a, b, x) < a[-1]),
         ("same count, 'one interval' = last interval of the male who ends first: score.py", lone, lambda a, b, x: -b[-1] < late(a, b, x) < a[-1]),
         ("same count, 'one interval' = last interval of male 1", lone, lambda a, b, x: abs(late(a, b, x)) < a[-1]),
         ("same count, 'one interval' = the shorter of the two last intervals", lone, lambda a, b, x: abs(late(a, b, x)) < min(a[-1], b[-1])),
         ("no rule, as in the paper", lone, lambda a, b, x: True)]


def pool(src, n, rule, want=1500, most=3_000_000):
    ok, got, tries = [s for s in src if len(s[1]) >= n], [], 0
    if len({g for g, _ in ok}) < 2:
        return None, 0
    while len(got) < want and tries < most:
        tries += 1
        (g, s), (h, t) = rng.choice(ok), rng.choice(ok)
        if g == h:
            continue
        i, j = rng.randrange(len(s) - n + 1), rng.randrange(len(t) - n + 1)
        a, b = s[i:i + n], t[j:j + n]
        if rule(a, b, rng.random() * a[0]):
            got.append((a, b, S.parts(a, b)))
    return (got if len(got) >= 50 else None), len(got) / tries


print("1. chance levels under each reading; middle, 95% point and p are means of five sets, in brackets the lowest and highest p")
rate = {}
for name, src, rule in RULES:
    out = collections.defaultdict(list)
    for k in range(5):
        made = {n: pool(src, n, rule, most=3_000_000 if src is lone else 400_000) for n in lengths}
        if k == 0:
            rate[name] = {n: v[1] for n, v in made.items()}
        use = [t for t in tt if made[len(t[1])][0]]
        seen = (S.raw(use), S.follow([S.parts(a, b) for _, a, b in use]))
        r, f = [], []
        for _ in range(4000):
            pick = [rng.choice(made[len(t[1])][0]) for t in use]
            r.append(S.pearson([v for p in pick for v in p[0]], [v for p in pick for v in p[1]]))
            f.append(S.follow([p[2] for p in pick]))
        for key, null, real in (("published r", r, seen[0]), ("following", f, seen[1])):
            out[key].append((real, S.quant(null, .5), S.quant(null, .95), (1 + sum(v >= real for v in null)) / 4001, S.quant(null, .975)))
    print(f"   {name} ({len(use)} trains)")
    for key, v in out.items():
        p = [x[3] for x in v]
        print(f"      {key}: real {v[0][0]:+.3f}, chance middle {st.mean(x[1] for x in v):+.3f}, 95% {st.mean(x[2] for x in v):+.3f}, "
              f"p {st.mean(p):.4f} [{min(p):.4f} to {max(p):.4f}]; real above the 95% point in {sum(x[0] > x[2] for x in v)} of 5, above the 97.5% point in {sum(x[0] > x[4] for x in v)} of 5", flush=True)

print("\n2. two lone trains that go one for one to the end by luck: plan as written / with the extra line of score.py")
a, b = rate[RULES[0][0]], rate[RULES[1][0]]
for n in lengths:
    print(f"   {n} intervals: {a[n]:.1%} / {b[n]:.1%}")

src = open(os.path.join(here, "followup.py"), encoding="utf-8").read()
part = src[src.index("def blocks():"):src.index("bl = blocks()")]          # the reader of the sheet of directions
exec(part)
bl = blocks()
print("\n3. intervals in the table / intervals of male A, male B in the sheet of directions, in the order of the two sheets")
for d in ("SB", "RR"):
    for n, (_, _, lab, row) in zip([len(x) for e, x, _ in tt if e == d], [x for x in bl if x[0] == d]):
        na, nb = lab.count("A") - 1, lab.count("B") - 1
        print(f"   {d} row {row}: {n} / {na}, {nb}" + (f"   <- table has {n - min(na, nb)} more than the directions give one male" if n > min(na, nb) else ""))

print("\n4. train 14, pops of male 2 against the nearest pop of male 1, if he starts 0.1 to 12.4 ms after him (the range that goes one for one)")
_, m1, m2 = tt[13]
t1, t2 = [0.0], [0.0]
for u, v in zip(m1, m2):
    t1.append(t1[-1] + u)
    t2.append(t2[-1] + v)
for k, v in enumerate(t2):
    near = [min((s + v - w for w in t1), key=abs) * 1000 for s in (.0001, .0124)]
    print(f"   pop {k + 1}: {near[0]:+.1f} to {near[1]:+.1f} ms" + ("   <- the long interval ends here" if k == 2 else ""))

print("\n5. lines of 2._R_code_individual_and_multi_male_pop_analysis.R (Moore and others 2020, CC0)")
code = open(os.path.join(folder, "2._R_code_individual_and_multi_male_pop_analysis.R"), encoding="utf-8", errors="replace").read().splitlines()
for want in (495, 496, 497, 505, 506, 511, 518, 520, 523, 524, 535, 536, 563, 640, 688, 689, 690, 719, 793):
    print(f"   {want}: {code[want - 1].strip()}")

print("\n6. a Python port of the released permutation, 10,000 draws. The original in R was not run")
by = collections.defaultdict(list)
for s in solo:
    by[len(s)].append(s)
null, info = {}, {}
for d in ("RR", "KS", "PB", "SB"):
    use = [(a, b) for e, a, b in tt if e == d and by[len(a)]]
    x = [v for a, _ in use for v in a]
    seen = S.pearson(x, [v for _, b in use for v in b])
    rel, step = [], []
    for _ in range(10000):
        pick = [rng.choice(by[len(a)]) for a, _ in use]
        rel.append(S.pearson(x, [p[k] for k in range(max(map(len, pick))) for p in pick if k < len(p)]))      # R reads a matrix column by column
        step.append(S.pearson(x, [v for p in pick for v in p]))
    null[d], info[d] = rel, seen
    share = lambda v: (1 + sum(q >= seen for q in v)) / 10001
    print(f"   {d}: {len(use)} trains, r {seen:+.2f} | rows as released: chance middle {S.quant(rel, .5):+.2f}, 95% {S.quant(rel, .95):+.2f}, p {share(rel):.4f}"
          f" | in step: middle {S.quant(step, .5):+.2f}, 95% {S.quant(step, .95):+.2f}, p {share(step):.4f}")
print("   the four p values as the program prints them, with its own fixed limits: " + ", ".join(
    f"{d} {sum(v > c for v in null[e]) / 10000:.4f}" for d, e, c in (("RR", "RR", .9), ("KS", "KS", .67), ("PB, read from KS,", "KS", .71), ("SB", "SB", .61))))

print("\n7. share of the spread (sum of squares, seconds) that lies between trains")
for name, k in (("male 1", 1), ("male 2", 2)):
    every = [v for t in tt for v in t[k]]
    m = st.mean(every)
    print(f"   {name}: {sum(len(t[k]) * (st.mean(t[k]) - m) ** 2 for t in tt) / sum((v - m) ** 2 for v in every):.0%}")
print(f"   correlation of the train averages of the two males: {S.pearson([st.mean(t[1]) for t in tt], [st.mean(t[2]) for t in tt]):+.3f}")
