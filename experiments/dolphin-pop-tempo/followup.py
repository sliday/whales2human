"""Corrections and checks after the review. python3 -I followup.py --data DIR   (about 1 minute)

Chosen after the score and after the reviewer's recount (review_check.py). score.py and posthoc.py stay as they were.
1  the directions again, with trains split where a row number is missing (score.py joined two trains)
2  the share of one-for-one steps again, with that split
3  the odd interval of train 14: what the tables say about a missed pop
4  the planned rule with the missed pop put back
5  the two looks that favour the authors, without train 14
"""
import argparse, html, importlib.util, math, os, random, re, statistics as st, zipfile

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("score", os.path.join(here, "score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
folder = ap.parse_args().data
S.check(folder)
rng = random.Random(2526)
solo, tt = S.read_solo(folder), S.read_table(folder)
ODD = 13                                        # train 14 of 21


def blocks():
    """As score.read_bearings, but a missing row number also ends a train."""
    z = zipfile.ZipFile(os.path.join(folder, "Moore_et_al_localised_pop_data_for_Proc_B.xlsx"))
    shared = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", m)))
              for m in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    out, last = [], None
    for num, row in re.findall(r'<row [^>]*?r="(\d+)"[^>]*?(?:/>|>(.*?)</row>)', z.read("xl/worksheets/sheet3.xml").decode(), re.S):
        cell = {}
        for col, attr, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r"<v>(.*?)</v>", body or "")
            if v:
                cell[col] = shared[int(v.group(1))] if 't="s"' in attr else v.group(1)
        if cell.get("C") in ("A", "B") and "B" in cell:
            if last != int(num) - 1:
                out.append((cell.get("A", "?"), [], [], int(num)))
            out[-1][1].append(float(cell["B"]))
            out[-1][2].append(cell["C"])
            last = int(num)
    return out


bl = blocks()
print("1. one dolphin or two, trains split by row number")
lim, ok, long = {}, 0, [b for b in bl if len(b[1]) >= 7]
for d, b, lab, row in long:
    q = lim.setdefault(len(b), S.one_animal_limit(len(b), rng))
    ok += S.zigzag(b) > q
    if row in (123, 156):
        print(f"   {d} from row {row}: pops {len(b)}, {S.zigzag(b):.2f}, one animal 95% {q:.2f}")
print(f"   told apart: {ok} of {len(long)} (score.py printed 15 of 17)")

print("\n2. share of steps that change animal while both pop")


def both(lab):
    lo = max(lab.index("A"), lab.index("B"))
    hi = min(len(lab) - 1 - lab[::-1].index("A"), len(lab) - 1 - lab[::-1].index("B"))
    return lab[lo - 1:hi + 2]


obs = []
for d, _, lab, _ in long:
    w = both(lab)
    obs.append((len(w) - 1, sum(p != q for p, q in zip(w, w[1:]))))
pop = {}
for need in sorted({n for n, _ in obs}):
    cut, got = min(need, 14), []
    ok_ = [s for s in solo if len(s) + 1 >= min(need / 2, 14)]
    while len(got) < 1500:
        s, t = rng.choice(ok_), rng.choice(ok_)
        if s is t:
            continue
        pa, x = [0.0], rng.uniform(-sum(t), sum(s))
        for v in s:
            pa.append(pa[-1] + v)
        pb = [x]
        for v in t:
            pb.append(pb[-1] + v)
        w = both([k for _, k in sorted([(v, "A") for v in pa] + [(v, "B") for v in pb])])
        if len(w) - 1 >= cut:
            i = rng.randrange(len(w) - cut)
            w = w[i:i + cut + 1]
            got.append(sum(p != q for p, q in zip(w, w[1:])) / cut)
    pop[need] = got
share, full = [], []
for _ in range(4000):
    pick = [(n, rng.choice(pop[n])) for n, _ in obs]
    share.append(sum(n * v for n, v in pick) / sum(n for n, _ in pick))
    full.append(sum(v == 1 for _, v in pick))
a, b = sum(c for _, c in obs), sum(n for n, _ in obs)
f = sum(n == c for n, c in obs)
print(f"   real {a} of {b} steps, {a / b:.1%}; lone trains at random: median {S.quant(share, .5):.1%}, 95% {S.quant(share, .95):.1%}, "
      f"p {(1 + sum(v >= a / b for v in share)) / 4001:.4f}")
print(f"   one for one throughout: real {f} of {len(obs)}; at random median {S.quant(full, .5)}, 95% {S.quant(full, .95)}, "
      f"p {(1 + sum(v >= f for v in full)) / 4001:.4f}")

print("\n3. the odd interval of train 14")
_, m1, m2 = tt[ODD]
k = max(range(len(m2)), key=lambda i: m2[i])
rest = m2[:k] + m2[k + 1:]
print(f"   interval {k + 1} of male 2: {m2[k]:.4f} s, {m2[k] / st.median(rest):.2f} times the middle of his others "
      f"({min(rest):.4f} to {max(rest):.4f} s)")
rr = [x for x in bl if x[0] == "RR"]
rt = [len(x) for d, x, _ in tt if d == "RR"]
print("   RR trains in the order of the two sheets: pairs of intervals in the table / intervals of male A, male B from the directions")
for n, (_, _, lab, row) in zip(rt, rr):
    na, nb = lab.count("A") - 1, lab.count("B") - 1
    print(f"      row {row}: {n} / {na}, {nb}" + ("" if n == min(na, nb) else "   <- one interval too many for one male"))
ta, tb = [0.0], [0.0]
for u, v in zip(m1, m2):
    ta.append(ta[-1] + u)
    tb.append(tb[-1] + v)
for name in ("male 1 first", "male 2 first"):
    fit = []
    for step in range(-9000, 9000):
        s = step / 100000                       # start of male 2 against male 1, steps of 0.01 ms
        t = [s + v for v in tb]
        if name == "male 1 first":
            good = all(p < q for p, q in zip(ta, t)) and all(p < q for p, q in zip(t, ta[1:]))
        else:
            good = all(p < q for p, q in zip(t, ta)) and all(p < q for p, q in zip(ta, t[1:]))
        if good:
            mid = s + (tb[k] + tb[k + 1]) / 2
            fit.append((s, min(abs(mid - v) for v in ta)))
    if fit:
        print(f"   {name}: goes one for one if male 2 starts at {fit[0][0] * 1000:+.1f} to {fit[-1][0] * 1000:+.1f} ms; "
              f"then the middle of the odd interval is at most {max(g for _, g in fit) * 1000:.1f} ms from a pop of male 1")

lengths = [len(x) for _, x, _ in tt]
src = list(enumerate(solo))


def levels(trains):
    ls = [len(x) for _, x, _ in trains]
    return {"strict": S.Chance(src, "strict", ls, rng), "loose": S.Chance(src, "loose", ls, rng),
            "mates": S.Chance([(i, s) for i, (_, x, y) in enumerate(trains) for s in (x, y)], "strict", ls, rng)}


print("\n4. the planned rule, 4,000 made-up tables")
fixed = m2[:k] + [m2[k] / 2] * 2 + m2[k + 1:]
put = tt[:ODD] + [("RR", m1, fixed[:len(m1)])] + tt[ODD + 1:]
for name, trains in (("as released", tt), ("missed pop put back, later intervals move by one", put)):
    v, res, _ = S.judge(trains, levels(trains), rng)
    print(f"   {name}: " + "; ".join(f"{n} {r['seen']:+.3f} against {r['q50']:+.3f}, 95% {r['q95']:+.3f}, p {r['p']:.4f}" for n, r in res.items())
          + f" -> {v}")

print("\n5. without train 14: average tempo and slow trend")
use = tt[:ODD] + tt[ODD + 1:]


def slope(v):
    x = [i - (len(v) - 1) / 2 for i in range(len(v))]
    return sum(p * math.log(q) for p, q in zip(x, v)) / sum(p * p for p in x)


gap = lambda pp: st.mean(abs(st.mean(map(math.log, x)) - st.mean(map(math.log, y))) for x, y in pp)
slopes = lambda pp: S.pearson([slope(x) for x, _ in pp], [slope(y) for _, y in pp])
lv = levels(use)
for name, stat, low, need in (("distance of average tempo", gap, True, 2), ("agreement of slopes", slopes, False, 3)):
    for n, ch in lv.items():
        t = [(x, y) for _, x, y in use if len(x) >= need and len(x) in ch.pool]
        seen = stat(t)
        null = [stat([rng.choice(ch.pool[len(x)])[:2] for x, _ in t]) for _ in range(4000)]
        hit = sum(v <= seen if low else v >= seen for v in null)
        print(f"   {name}, {n}: {seen:+.3f}, chance median {S.quant(null, .5):+.3f}, p {(1 + hit) / 4001:.4f}")
