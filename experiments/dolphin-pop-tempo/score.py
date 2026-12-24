"""Do two male dolphins that pop together follow each other's tempo?

Standard library only.
  python3 -I score.py --data DIR      score the released tables once
  python3 -I score.py --made-up --data DIR   false alarms and power (uses the solo trains and the lengths)
Every rule and constant is described in plan.md.
"""
import argparse, bisect, collections, csv, hashlib, html, math, os, random, re, statistics as st, zipfile

SHA_FILE = "inputs.sha256"
DRAWS = 4000          # draws of the whole table for each chance level
POOL = 1500           # accepted pairs of trains kept for each length
MAX_TRIES = 3_000_000  # gives up on a length after this many random pairs
SEED = 20261224


# ---------- reading ----------
def check(folder):
    here = os.path.dirname(os.path.abspath(__file__))
    for line in open(os.path.join(here, SHA_FILE)):
        want, name = line.split()
        got = hashlib.sha256(open(os.path.join(folder, name), "rb").read()).hexdigest()
        if got != want:
            raise SystemExit(f"{name}: another version, {got}")


def read_table(folder):
    """Localised trains: list of (dyad, male 1 intervals, male 2 intervals), in seconds."""
    out = collections.OrderedDict()
    with open(os.path.join(folder, "Multi_male_pop_analysis.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            t = out.setdefault((r["Alliance"], int(r["trains"])), ([], []))
            t[0].append(float(r["male 1"]))
            t[1].append(float(r["male 2"]))
    return [(k[0], a, b) for k, (a, b) in out.items()]


def read_solo(folder):
    """Trains of one male: list of interval lists, two or more intervals, in seconds."""
    out = collections.OrderedDict()
    with open(os.path.join(folder, "full_dataset_for_linear_regression.csv"), encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Label"] == "IPI" and r["train"].strip():
                out.setdefault(r["train"], []).append(float(r["Duration (s)"]))
    return [v for v in out.values() if len(v) >= 2]


def read_bearings(folder):
    """Bearings of trains with two males, in order of the pops: list of (dyad, [degrees], labels)."""
    z = zipfile.ZipFile(os.path.join(folder, "Moore_et_al_localised_pop_data_for_Proc_B.xlsx"))
    shared = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", m)))
              for m in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    trains, cur = [], None
    for row in re.findall(r"<row [^>]*>(.*?)</row>", z.read("xl/worksheets/sheet3.xml").decode(), re.S)[1:]:
        cell = {}
        for col, attr, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r"<v>(.*?)</v>", body or "")
            if v:
                cell[col] = shared[int(v.group(1))] if 't="s"' in attr else v.group(1)
        if cell.get("C") in ("A", "B") and "B" in cell:
            if cur is None:
                cur = (cell.get("A", "?"), [], [])
                trains.append(cur)
            cur[1].append(float(cell["B"]))
            cur[2].append(cell["C"])
        else:
            cur = None
    return trains


# ---------- statistics ----------
def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float("nan")


def parts(a, b):
    """Sums of squares of log intervals around the mean of the train."""
    x, y = [math.log(v) for v in a], [math.log(v) for v in b]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return (sum((p - mx) * (q - my) for p, q in zip(x, y)),
            sum((p - mx) ** 2 for p in x), sum((q - my) ** 2 for q in y))


def follow(pp):
    """Within-train correlation, pooled over trains: does a change in one show in the other?"""
    c, x, y = (sum(p[i] for p in pp) for i in range(3))
    return c / math.sqrt(x * y)


def raw(tt):
    """The published number: all pairs of intervals together."""
    return pearson([v for _, a, _ in tt for v in a], [v for _, _, b in tt for v in b])


def quant(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, max(0, math.ceil(q * len(v)) - 1))]


# ---------- pairs of trains that know nothing of each other ----------
def pair(src, n, how, rng, usable):
    """One random pair of windows of n intervals, or None if it breaks the rule `how`."""
    (g1, s), (g2, t) = rng.choice(usable), rng.choice(usable)
    if g1 == g2:
        return None
    i, j = rng.randrange(len(s) - n + 1), rng.randrange(len(t) - n + 1)
    a, b = s[i:i + n], t[j:j + n]
    if how == "free":
        return a, b
    pa, pb = 0.0, rng.random() * a[0]           # second male starts inside the first interval
    if how == "strict":                         # A B A B ... to the end
        for u, v in zip(a, b):
            pa += u
            if pa <= pb:
                return None
            pb += v
            if pb <= pa:
                return None
        return (a, b) if pb < pa + a[-1] else None
    ea, eb = sum(a), pb + sum(b)                # "loose": same count of pops in the same time
    return (a, b) if -b[-1] < eb - ea < a[-1] else None


class Chance:
    """Pools of accepted pairs, for each length. src is a list of (group, intervals)."""
    def __init__(self, src, how, lengths, rng, size=POOL, tries_max=MAX_TRIES):
        self.pool, self.rate = {}, {}
        for n in sorted(set(lengths)):
            usable = [x for x in src if len(x[1]) >= n]
            got, tries = [], 0
            if len({g for g, _ in usable}) >= 2:
                while len(got) < size and tries < tries_max:
                    tries += 1
                    p = pair(src, n, how, rng, usable)
                    if p:
                        got.append(p)
            if len(got) >= 50:
                self.pool[n] = [(a, b, parts(a, b)) for a, b in got]
            self.rate[n] = (len(got), tries)

    def draws(self, tt, count, rng):
        """count made-up tables with the lengths of tt: (published number, following)."""
        pools = [self.pool[len(a)] for _, a, _ in tt]
        r, f = [], []
        for _ in range(count):
            pick = [rng.choice(p) for p in pools]
            r.append(pearson([v for p in pick for v in p[0]], [v for p in pick for v in p[1]]))
            f.append(follow([p[2] for p in pick]))
        return r, f


def judge(tt, chances, rng, count=DRAWS, show=False):
    """The planned rule. chances: dict name -> Chance ('strict', 'mates', 'loose')."""
    res = {}
    for name, ch in chances.items():
        use = [t for t in tt if len(t[1]) in ch.pool]
        seen = follow([parts(a, b) for _, a, b in use])
        r, f = ch.draws(use, count, rng)
        res[name] = dict(n=len(use), seen=seen, raw=raw(use), q50=quant(f, .5), q95=quant(f, .95),
                         q975=quant(f, .975), p=(1 + sum(v >= seen for v in f)) / (1 + count),
                         r50=quant(r, .5), r95=quant(r, .95), pr=(1 + sum(v >= raw(use) for v in r)) / (1 + count))
    s, m, l = res["strict"], res["mates"], res["loose"]
    left = {}
    if s["seen"] > s["q975"] and m["seen"] > m["q975"]:
        for d in sorted({t[0] for t in tt}):
            use = [t for t in tt if t[0] != d and len(t[1]) in chances["strict"].pool]
            seen = follow([parts(a, b) for _, a, b in use])
            _, f = chances["strict"].draws(use, count, rng)
            left[d] = (seen, quant(f, .95))
        verdict = "FOLLOW" if all(a > b for a, b in left.values()) else "UNDECIDED"
    elif l["seen"] <= l["q95"]:
        verdict = "NOT SHOWN"
    else:
        verdict = "UNDECIDED"
    return verdict, res, left


# ---------- the published permutation ----------
def published(tt, solo, dyad, aligned, rng, count=10000):
    """Male 1 against random solo trains with the same number of intervals.
    aligned=False copies the released R code, where the drawn matrix (train by order) is unrolled
    by columns while male 1 stays sorted by train."""
    by = collections.defaultdict(list)
    for s in solo:
        by[len(s)].append(s)
    rows = [(a, b) for d, a, b in tt if d == dyad and by[len(a)]]
    x = [v for a, _ in rows for v in a]
    seen = pearson(x, [v for _, b in rows for v in b])
    null = []
    for _ in range(count):
        pick = [rng.choice(by[len(a)]) for a, _ in rows]
        if aligned:
            y = [v for p in pick for v in p]
        else:
            y = [p[k] for k in range(max(map(len, pick))) for p in pick if k < len(p)]
        null.append(pearson(x, y))
    return len(rows), len(x), seen, quant(null, .95), (1 + sum(v >= seen for v in null)) / (1 + count)


# ---------- one dolphin or two ----------
def zigzag(b):
    """Mean step to the next pop over mean step to the next but one. Above 1: two directions in turn."""
    one = [abs(q - p) for p, q in zip(b, b[1:])]
    two = [abs(q - p) for p, q in zip(b, b[2:])]
    return (sum(one) / len(one)) / (sum(two) / len(two))


def one_animal_limit(n, rng, count=4000):
    return quant([zigzag([rng.gauss(0, 1) for _ in range(n)]) for _ in range(count)], .95)


# ---------- made-up dolphins ----------
def made_up(solo, tt, rng, trials):
    """Half of the solo trains play the animals, the other half give the chance level."""
    lengths = [len(a) for _, a, _ in tt]
    names = [d for d, _, _ in tt]
    order = list(range(len(solo)))
    rng.shuffle(order)
    half = len(order) // 2
    actors = [(i, solo[i]) for i in order[:half]]
    others = [(i, solo[i]) for i in order[half:]]

    def restyle(src, fast, drift, jitter):
        out = []
        for i, s in src:
            x = [math.log(v) for v in s]
            m = sum(x) / len(x)
            out.append((i, [math.exp(m + math.log(fast) + drift * (v - m) + rng.gauss(0, jitter)) for v in x]))
        return out

    wild = restyle(actors, .87, 1.6, .05)
    strict, loose = Chance(others, "strict", lengths, rng), Chance(others, "loose", lengths, rng)

    def table(pool):
        return [(d, *rng.choice(pool.pool[n])[:2]) for d, n in zip(names, lengths)]

    def follower(w, src):
        """Male 2 keeps his own mean and noise but takes share w of male 1's changes in a train."""
        out = []
        for d, n in zip(names, lengths):
            ok = [s for _, s in src if len(s) >= n]
            while True:
                s, t = rng.choice(ok), rng.choice(ok)
                i, j = rng.randrange(len(s) - n + 1), rng.randrange(len(t) - n + 1)
                a, o = s[i:i + n], t[j:j + n]
                x, y = [math.log(v) for v in a], [math.log(v) for v in o]
                mx, my = sum(x) / n, sum(y) / n
                b = [math.exp(mx + w * (p - mx) + math.sqrt(1 - w * w) * (q - my)) for p, q in zip(x, y)]
                pb, pa, good = rng.random() * a[0], 0.0, True
                for u, v in zip(a, b):
                    pa += u
                    good &= pa > pb
                    pb += v
                    good &= pb > pa
                if good:
                    out.append((d, a, b))
                    break
        return out

    def halved():
        """One male popping twice as fast, every second pop given to a second animal."""
        out = []
        for d, n in zip(names, lengths):
            m = 2 * n + 1
            s = rng.choice([s for _, s in actors if len(s) >= min(m, 27)])
            i = rng.randrange(max(1, len(s) - m + 1))
            g = [v / 2 for v in (s[i:] * 3)[:m]]
            out.append((d, [g[2 * k] + g[2 * k + 1] for k in range(n)], [g[2 * k + 1] + g[2 * k + 2] for k in range(n)]))
        return out

    unlinked, unlinked_wild = Chance(actors, "strict", lengths, rng), Chance(wild, "strict", lengths, rng)
    unlinked_loose = Chance(actors, "loose", lengths, rng)
    kinds = [("strangers, one for one", lambda: table(unlinked)),
             ("strangers, same count only", lambda: table(unlinked_loose)),
             ("strangers with a livelier style than when alone", lambda: table(unlinked_wild)),
             ("male 2 takes 30% of the changes", lambda: follower(.3, actors)),
             ("male 2 takes 50% of the changes", lambda: follower(.5, actors)),
             ("male 2 takes 60% of the changes", lambda: follower(.6, actors)),
             ("male 2 takes 70% of the changes", lambda: follower(.7, actors)),
             ("male 2 takes 85% of the changes", lambda: follower(.85, actors)),
             ("one fast male counted as two", halved)]
    print(f"made-up tables: {trials} of each kind, {len(lengths)} trains, {sum(lengths)} pairs of intervals")
    print("kind | FOLLOW | NOT SHOWN | UNDECIDED | median r as published | median following")
    for name, make in kinds:
        c, rr, ff = collections.Counter(), [], []
        for _ in range(trials):
            t = make()
            mates = Chance([(k, s) for k, (_, a, b) in enumerate(t) for s in (a, b)], "strict",
                           lengths, rng, size=150, tries_max=20000)
            v, res, _ = judge(t, {"strict": strict, "mates": mates, "loose": loose}, rng, 300)
            c[v] += 1
            rr.append(raw(t))
            ff.append(res["strict"]["seen"])
        print(f"{name} | {c['FOLLOW'] / trials:.1%} | {c['NOT SHOWN'] / trials:.1%} | {c['UNDECIDED'] / trials:.1%}"
              f" | {st.median(rr):+.2f} | {st.median(ff):+.2f}", flush=True)


def made_up_bearings(rng, sizes, trials=400):
    lim = {n: one_animal_limit(n, rng) for n in set(sizes)}
    for name, gap, slope in (("one animal, still", 0, 0), ("one animal, moving 1 degree a pop", 0, 1),
                             ("two animals 4.4 degrees apart", 4.4, 0), ("two animals 2.5 degrees apart", 2.5, 0)):
        share = []
        for _ in range(trials):
            ok = 0
            for n in sizes:
                b = [slope * k + gap * (k % 2) + rng.gauss(0, 1.93 / math.sqrt(2)) for k in range(n)]
                ok += zigzag(b) > lim[n]
            share.append(ok / len(sizes))
        print(f"bearings, {name}: {st.mean(share):.1%} of trains pass, "
              f"at least 70% of trains pass in {sum(s >= .7 for s in share) / trials:.1%} of tables")


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--made-up", action="store_true")
    ap.add_argument("--trials", type=int, default=300)
    a = ap.parse_args()
    check(a.data)
    rng = random.Random(SEED)
    solo, tt = read_solo(a.data), read_table(a.data)
    if a.made_up:                       # only the lengths of the localised trains are used
        made_up(solo, tt, rng, a.trials)
        made_up_bearings(rng, [len(b) for _, b, _ in read_bearings(a.data) if len(b) >= 7])
        return
    print(f"solo trains {len(solo)}, intervals {sum(map(len, solo))}; localised trains {len(tt)}, "
          f"pairs of intervals {sum(len(x) for _, x, _ in tt)}")
    print(f"\n1. published number: r = {raw(tt):+.3f}")
    for d in ("RR", "KS", "PB", "SB", "AC"):
        for al in (False, True):
            k, n, seen, q, p = published(tt, solo, d, al, rng)
            print(f"   {d} {'rows in step' if al else 'as released '}: trains {k}, pairs {n}, r {seen:+.2f}, "
                  f"chance 95% {q:+.2f}, p {p:.4f}")
    lengths = [len(x) for _, x, _ in tt]
    src = list(enumerate(solo))
    ch = {"strict": Chance(src, "strict", lengths, rng), "loose": Chance(src, "loose", lengths, rng),
          "mates": Chance([(k, s) for k, (_, x, y) in enumerate(tt) for s in (x, y)], "strict", lengths, rng)}
    free = Chance(src, "free", lengths, rng)
    print("\n2. how often two solo trains pop one for one by luck (accepted / tried)")
    for n in sorted(set(lengths)):
        g, k = ch["strict"].rate[n]
        g2, k2 = ch["loose"].rate[n]
        print(f"   {n} intervals: {g / k:.2%} strictly, {g2 / k2:.2%} same count in the same time")
    verdict, res, left = judge(tt, ch, rng)
    print("\n3. following within a train, and the published r, against pairs that know nothing of each other")
    for name in ("strict", "mates", "loose"):
        r = res[name]
        print(f"   {name}: trains {r['n']}, following {r['seen']:+.3f}, chance median {r['q50']:+.3f} "
              f"95% {r['q95']:+.3f} 97.5% {r['q975']:+.3f}, p {r['p']:.4f} | r {r['raw']:+.3f}, "
              f"chance median {r['r50']:+.3f} 95% {r['r95']:+.3f}, p {r['pr']:.4f}")
    r, f = free.draws(tt, DRAWS, rng)
    print(f"   free pairs: following chance median {quant(f, .5):+.3f} 95% {quant(f, .95):+.3f} | "
          f"r chance median {quant(r, .5):+.3f} 95% {quant(r, .95):+.3f}")
    for d, (s, q) in left.items():
        print(f"   without {d}: following {s:+.3f}, chance 95% {q:+.3f}")
    print("   each train: dyad, intervals, own correlation of logs, spread of male 1 and male 2 (SD of logs)")
    for d, x, y in tt:
        c, u, v = parts(x, y)
        n = len(x)
        print(f"     {d} {n:2d} {c / math.sqrt(u * v):+.2f} {math.sqrt(u / (n - 1)):.3f} {math.sqrt(v / (n - 1)):.3f}")
    for lag in (-1, 0, 1):
        pp = []
        for _, x, y in tt:
            if len(x) >= 4:
                p, q = (x[1:], y[:-1]) if lag == -1 else (x[:-1], y[1:]) if lag == 1 else (x, y)
                pp.append(parts(p, q))
        print(f"   male 1 against male 2 {lag:+d} pop(s) later: {follow(pp):+.3f} ({len(pp)} trains)")
    print("\n4. one dolphin or two: step to the next pop over step to the next but one")
    lim, ok, tot = {}, 0, 0
    for d, b, lab in read_bearings(a.data):
        turn = sum(p != q for p, q in zip(lab, lab[1:]))
        if len(b) < 7:
            print(f"   {d} pops {len(b)}: too short, not counted")
            continue
        q = lim.setdefault(len(b), one_animal_limit(len(b), rng))
        z = zigzag(b)
        tot += 1
        ok += z > q
        print(f"   {d} pops {len(b)}, changes of animal {turn}/{len(b) - 1}: {z:.2f}, one animal 95% {q:.2f} "
              f"{'two' if z > q else 'not told apart'}")
    print(f"   told apart: {ok} of {tot}")
    if verdict == "FOLLOW" and ok < .7 * tot:
        verdict = "UNDECIDED"
    print(f"\nVERDICT: {verdict}")


if __name__ == "__main__":
    main()
