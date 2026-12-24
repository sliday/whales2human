"""A second program for the key numbers, sharing no code with score.py. python3 -I check.py DIR
Reads the localised intervals from the workbook, not from the csv, and decides one-for-one order
by sorting the pops of both males in time."""
import itertools, math, random, re, sys, zipfile
from statistics import correlation, fmean

D = sys.argv[1]
R = random.Random(99)
book = zipfile.ZipFile(D + "/Moore_et_al_localised_pop_data_for_Proc_B.xlsx")
words = [re.sub("<[^>]+>", "", m) for m in re.findall("<si>.*?</si>", book.read("xl/sharedStrings.xml").decode(), re.S)]
rows = []
for r in re.findall(r"<row .*?</row>", book.read("xl/worksheets/sheet5.xml").decode(), re.S)[1:]:
    c = [(words[int(v)] if 't="s"' in a else float(v)) for a, v in re.findall(r"<c ([^>]*)><v>([^<]*)</v>", r)]
    if len(c) == 5:
        rows.append(c)
real = []
for (who, k), g in itertools.groupby(rows, key=lambda c: (c[0], c[3])):
    g = list(g)
    real.append((who, [c[1] for c in g], [c[2] for c in g]))
lone, last = [], None
for l in open(D + "/full_dataset_for_linear_regression.csv", encoding="utf-8-sig"):
    c = l.rstrip("\r\n").split(",")
    if c[7] == "IPI":
        if c[8] != last:
            lone.append([])
            last = c[8]
        lone[-1].append(float(c[6]))
lone = [s for s in lone if len(s) > 1]
print("localised trains", len(real), "pairs", sum(len(a) for _, a, _ in real), "| lone trains", len(lone))


def centred(s):
    s = [math.log(v) for v in s]
    m = fmean(s)
    return [v - m for v in s]


def numbers(pp):
    a = [v for x, _ in pp for v in x]
    b = [v for _, y in pp for v in y]
    ca = [v for x, _ in pp for v in centred(x)]
    cb = [v for _, y in pp for v in centred(y)]
    d = fmean(abs(fmean(map(math.log, x)) - fmean(map(math.log, y))) for x, y in pp)
    return correlation(a, b), correlation(ca, cb), d


def stranger(n):
    while True:
        s, t = R.sample([s for s in lone if len(s) >= n], 2)
        i, j = R.randint(0, len(s) - n), R.randint(0, len(t) - n)
        a, b = s[i:i + n], t[j:j + n]
        ta = list(itertools.accumulate(a, initial=0))
        tb = list(itertools.accumulate(b, initial=R.uniform(0, a[0])))
        order = [k for _, k in sorted([(v, 0) for v in ta] + [(v, 1) for v in tb])]
        if order == [0, 1] * (n + 1):
            return a, b


pool = {n: [stranger(n) for _ in range(1000)] for n in {len(a) for _, a, _ in real}}
seen = numbers([(a, b) for _, a, b in real])
null = [numbers([R.choice(pool[len(a)]) for _, a, _ in real]) for _ in range(3000)]
for k, name in enumerate(("published r", "following", "distance of mean tempo")):
    v = sorted(x[k] for x in null)
    tail = sum(x <= seen[k] for x in v) if k == 2 else sum(x >= seen[k] for x in v)
    print(f"{name}: {seen[k]:+.3f}, strangers median {v[1500]:+.3f}, share as far out {tail / 3000:.3f}")
for who in ("RR", "KS", "PB", "SB"):
    use = [(a, b) for w, a, b in real if w == who and len(a) > 2]
    a = [v for x, _ in use for v in x]
    r = correlation(a, [v for _, y in use for v in y])
    same = {n: [s for s in lone if len(s) == n] for n in {len(x) for x, _ in use}}
    step = mixed = 0
    for _ in range(5000):
        pick = [R.choice(same[len(x)]) for x, _ in use]
        step += correlation(a, [v for s in pick for v in s]) >= r
        by_order = [v for _, _, v in sorted((k, i, v) for i, s in enumerate(pick) for k, v in enumerate(s))]
        mixed += correlation(a, by_order) >= r
    print(f"{who}: r {r:+.2f}, p as released {mixed / 5000:.4f}, p rows in step {step / 5000:.4f}")
