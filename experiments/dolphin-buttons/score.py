"""Do two dolphins press together more often on a trial with a whistle?

Rules are written out in plan.md. Standard library only.
  python3 -I score.py --check TABLE    counts of trials, no link between whistle and outcome
  python3 -I score.py --worlds TABLE   made-up dolphins on the real trial list
  python3 -I score.py --score TABLE    the planned score
"""
import collections
import csv
import hashlib
import math
import random
import sys

SHA = "85ed68d65fccc06bfa125f0a565e8c4743ad9082ac12091b387fe34c350dfe4b"
PUBLISHED = {"CA": 2.21, "DR": 2.70}      # odds ratios implied by Table S2 and the margins
FULL = 0.5 * (math.log(2.21) + math.log(2.70))
HALF = FULL / 2
NEAR = 3.0                                 # seconds between presses: both dolphins came
NAMES = {"CA": "females", "DR": "males"}
# two-sided 95% points of Student's t for 1..60 degrees of freedom
T95 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179,
       2.160, 2.145, 2.131, 2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064,
       2.060, 2.056, 2.052, 2.048, 2.045, 2.042, 2.040, 2.037, 2.035, 2.032, 2.030, 2.028,
       2.026, 2.024, 2.023, 2.021]


def tcrit(df):
    return T95[df - 1] if 1 <= df <= len(T95) else 2.0


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("table differs from the version in plan.md")
    rows = list(csv.reader(raw.decode("utf-8-sig").splitlines()))[1:]
    out = []
    for r in rows:
        try:
            gap = float(r[11])
        except ValueError:
            gap = None
        delay = int(r[8])
        out.append(dict(pair=r[0], id=int(r[1]), phase=r[3], date=r[4], sess=r[5], who=r[6],
                        delay=delay, dcls=0 if delay == 0 else 1 if delay <= 5 else 2,
                        s=int(r[9] == "Success"), gap=gap, w=int(r[12]), n=int(r[13])))
    for t in out:
        t["day"] = (t["pair"], t["date"])
        t["kind"] = kind(t["s"], t["gap"])
        t["st"] = (t["pair"], t["date"], t["sess"], t["phase"], t["dcls"])
        t["fine"] = (t["pair"], t["date"], t["sess"], t["phase"], t["delay"], t["who"])
    for i, t in enumerate(out):
        t["prev"] = t["next"] = None
        for j, side in ((i - 1, "prev"), (i + 1, "next")):
            if 0 <= j < len(out):
                u = out[j]
                if (u["pair"], u["date"], u["sess"]) == (t["pair"], t["date"], t["sess"]) \
                        and abs(u["id"] - t["id"]) == 1:
                    t[side] = j
    return out


def kind(success, gap, near=NEAR):
    if success:
        return "success"
    if gap is None:
        return "one press"
    return "near miss" if gap <= near else "far miss"


# ---------- the estimate: whistled and silent trials compared inside a block ----------

def moments(n, s, w, theta):
    lo, hi = max(0, w + s - n), min(w, s)
    lw = [math.lgamma(w + 1) - math.lgamma(a + 1) - math.lgamma(w - a + 1)
          + math.lgamma(n - w + 1) - math.lgamma(s - a + 1) - math.lgamma(n - w - s + a + 1)
          + a * theta for a in range(lo, hi + 1)]
    m = max(lw)
    p = [math.exp(x - m) for x in lw]
    z = sum(p)
    e = sum(q * a for q, a in zip(p, range(lo, hi + 1))) / z
    v = sum(q * (a - e) ** 2 for q, a in zip(p, range(lo, hi + 1))) / z
    return e, v


def fit(items):
    """items: (block, day, x, y). Returns log odds ratio, day influences, tables used."""
    tab = {}
    for b, d, x, y in items:
        c = tab.setdefault(b, [d, 0, 0, 0, 0])
        c[1] += 1
        c[2] += y
        c[3] += x
        c[4] += x & y
    use = [c for c in tab.values() if 0 < c[2] < c[1] and 0 < c[3] < c[1]]
    if not use:
        return None
    th = 0.0
    for _ in range(60):
        u = v = 0.0
        for d, n, s, w, a in use:
            e, vv = moments(n, s, w, th)
            u += a - e
            v += vv
        if v < 1e-9:
            return None
        step = max(-1.0, min(1.0, u / v))
        th += step
        if abs(th) > 8:
            return None
        if abs(step) < 1e-7:
            break
    inf = collections.defaultdict(float)
    for d, n, s, w, a in use:
        inf[d] += (a - moments(n, s, w, th)[0]) / v
    return dict(th=th, inf=dict(inf), blocks=len(use), trials=sum(c[1] for c in use))


def interval(th, inf):
    k = len(inf)
    if k < 5:
        return None
    se = math.sqrt(sum(x * x for x in inf.values()) * k / (k - 1))
    c = tcrit(k - 1)
    return th - c * se, th + c * se


def read(ci):
    if ci is None:
        return "undecided"
    if ci[0] > 0:
        return "yes"
    if ci[1] < HALF:
        return "no"
    return "undecided"


# ---------- the three planned questions ----------

def q1(tr, w, s, block="st", keep=lambda t: True):
    f = fit([(t[block], t["day"], w[i], s[i]) for i, t in enumerate(tr) if keep(t)])
    return pack(f)


def pack(f):
    if f is None:
        return dict(th=None, ci=None, v="undecided", days=0, blocks=0, trials=0, inf={})
    ci = interval(f["th"], f["inf"])
    return dict(th=f["th"], ci=ci, v=read(ci), days=len(f["inf"]), blocks=f["blocks"],
                trials=f["trials"], inf=f["inf"])


def q2(tr, w, s, keep=lambda t: True, sides=("prev", "next")):
    """This trial's whistle against the whistle of the trials just before and after it."""
    idx = [i for i, t in enumerate(tr) if t["prev"] is not None and t["next"] is not None and keep(t)]
    same = fit([(tr[i]["st"], tr[i]["day"], w[i], s[i]) for i in idx])
    nb = [fit([(tr[i]["st"], tr[i]["day"], w[tr[i][k]], s[i]) for i in idx]) for k in sides]
    if same is None or any(f is None for f in nb):
        return dict(th=None, ci=None, v="undecided", same=None, nb=[None] * len(sides))
    th = same["th"] - sum(f["th"] for f in nb) / len(nb)
    days = set(same["inf"])
    for f in nb:
        days |= set(f["inf"])
    inf = {d: same["inf"].get(d, 0) - sum(f["inf"].get(d, 0) for f in nb) / len(nb) for d in days}
    ci = interval(th, inf)
    return dict(th=th, ci=ci, v="yes" if ci and ci[0] > 0 else "undecided",
                same=same["th"], nb=[f["th"] for f in nb], days=len(days), n=len(idx))


def q3(tr, w, s, kinds, block="st", keep=lambda t: True, fail=("near miss",)):
    """Success against near misses only: both dolphins came to the buttons."""
    ok = ("success",) + tuple(fail)
    f = fit([(t[block], t["day"], w[i], s[i]) for i, t in enumerate(tr)
             if kinds[i] in ok and keep(t)])
    return pack(f)


def rule(tr, w, s, kinds):
    a, b, c = q1(tr, w, s), q2(tr, w, s), q3(tr, w, s, kinds)
    if a["v"] == "no":
        v = "no"
    elif a["v"] == "yes" and b["v"] == "yes" and c["v"] == "yes":
        v = "yes"
    else:
        v = "undecided"
    return v, a, b, c


# ---------- made-up dolphins ----------

def expit(x):
    return 1 / (1 + math.exp(-x)) if x > -500 else 0.0


def solve(target, xs, eff):
    """Intercept so that the mean chance over the block equals target."""
    lo, hi = -15.0, 15.0
    for _ in range(40):
        m = (lo + hi) / 2
        if sum(expit(m + eff * x) for x in xs) < target * len(xs):
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def smooth(tr, val, prior=2.0):
    """Block rate pulled towards the rate of the pair and phase by two pretend trials."""
    big = collections.defaultdict(list)
    small = collections.defaultdict(list)
    for t, v in zip(tr, val):
        big[t["pair"], t["phase"]].append(v)
        small[t["st"]].append(v)
    out = {}
    for t in tr:
        b, x = big[t["pair"], t["phase"]], small[t["st"]]
        top = (sum(b) + 0.5) / (len(b) + 1)
        out[t["st"]] = (sum(x) + prior * top) / (len(x) + prior)
    return out


def drift(tr, rho, rng):
    x, out, last = 0.0, [], None
    for t in tr:
        key = (t["pair"], t["date"], t["sess"])
        x = rng.gauss(0, 1) if key != last else rho * x + math.sqrt(1 - rho * rho) * rng.gauss(0, 1)
        last = key
        out.append(x)
    return out


class World:
    def __init__(self, tr):
        self.tr = tr
        self.w = [t["w"] for t in tr]
        self.idx = collections.defaultdict(list)
        for i, t in enumerate(tr):
            self.idx[t["st"]].append(i)
        self.ps = smooth(tr, [t["s"] for t in tr])
        self.pw = smooth(tr, self.w)
        self.pm = smooth(tr, [int(t["kind"] in ("success", "near miss")) for t in tr])
        self.fails = collections.defaultdict(list)
        for t in tr:
            if not t["s"]:
                self.fails[t["pair"], t["dcls"]].append(t["kind"])
        self.cache = {}

    def base(self, name, rate, eff):
        k = (name, eff)
        if k not in self.cache:
            self.cache[k] = {st: solve(rate[st], [self.w[i] for i in ix], eff)
                             for st, ix in self.idx.items()}
        return self.cache[k]

    def kinds(self, s, rng):
        return ["success" if y else rng.choice(self.fails[t["pair"], t["dcls"]])
                for t, y in zip(self.tr, s)]

    def helped(self, eff, rng):
        b = self.base("s", self.ps, eff)
        s = [int(rng.random() < expit(b[t["st"]] + eff * w)) for t, w in zip(self.tr, self.w)]
        return self.w, s, self.kinds(s, rng)

    def overheard(self, eff, rng, rate=0.3):
        """Helped, but whistles between the two presses of a near miss are counted too."""
        w, s, k = self.helped(eff, rng)
        gaps = [t["gap"] for t in self.tr if t["kind"] == "near miss"]
        w = [1 if x or (kk == "near miss" and rng.random() < 1 - math.exp(-rate * rng.choice(gaps)))
             else 0 for x, kk in zip(w, k)]
        return w, s, k

    def rhythms(self, amp, rho, rng):
        """No link: whistling and success each wander on their own."""
        a, b = drift(self.tr, rho, rng), drift(self.tr, rho, rng)
        w = [int(rng.random() < expit(logit(self.pw[t["st"]]) + amp * x)) for t, x in zip(self.tr, a)]
        s = [int(rng.random() < expit(logit(self.ps[t["st"]]) + amp * x)) for t, x in zip(self.tr, b)]
        return w, s, self.kinds(s, rng)

    def mood(self, amp, rho, rng):
        """Artefact: one hidden mood drives both; a whistle does nothing."""
        a = drift(self.tr, rho, rng)
        w = [int(rng.random() < expit(logit(self.pw[t["st"]]) + amp * x)) for t, x in zip(self.tr, a)]
        s = [int(rng.random() < expit(logit(self.ps[t["st"]]) + amp * x)) for t, x in zip(self.tr, a)]
        return w, s, self.kinds(s, rng)

    def came(self, eff, rng):
        """Artefact: a whistle goes with both dolphins coming; pressing together is then luck."""
        b = self.base("m", self.pm, eff)
        s, k = [], []
        for t, w in zip(self.tr, self.w):
            if rng.random() < expit(b[t["st"]] + eff * w):
                y = int(rng.random() < min(1.0, self.ps[t["st"]] / self.pm[t["st"]]))
                k.append("success" if y else "near miss")
            else:
                y = 0
                k.append("one press")
            s.append(y)
        return self.w, s, k


def logit(p):
    return math.log(p / (1 - p))


def luck(tr, pair, rate, ends_at_one, rng, before=5.0):
    """Made-up whistles that ignore the presses: how often is the last one after press one?"""
    tab = [[0, 0], [0, 0]]
    for t in tr:
        if t["pair"] != pair or t["gap"] is None:
            continue
        g = min(t["gap"], 1.0) if ends_at_one else t["gap"]
        n_after = rng.random() < 1 - math.exp(-rate * g)
        n_before = rng.random() < 1 - math.exp(-rate * before)
        if n_after or n_before:
            tab[t["s"]][int(n_after)] += 1
    (a, b), (c, d) = tab
    n = a + b + c + d
    den = (a + b) * (c + d) * (a + c) * (b + d)
    return tab, (n * (a * d - b * c) ** 2 / den if den else 0.0)


def worlds(tr, runs):
    W = World(tr)
    todo = [("no link, block rates kept", lambda r: W.helped(0.0, r)),
            ("no link, both wander (memory 0.9)", lambda r: W.rhythms(1.0, 0.9, r)),
            ("no link, both wander (memory 0.5)", lambda r: W.rhythms(1.0, 0.5, r)),
            ("whistle helps, half size (1.56)", lambda r: W.helped(HALF, r)),
            ("whistle helps, published size (2.44)", lambda r: W.helped(FULL, r)),
            ("same, whistles in the gap counted", lambda r: W.overheard(FULL, r)),
            ("artefact: slow mood (memory 0.95)", lambda r: W.mood(1.3, 0.95, r)),
            ("artefact: mood (memory 0.8)", lambda r: W.mood(1.3, 0.8, r)),
            ("artefact: mood of one trial (memory 0)", lambda r: W.mood(1.3, 0.0, r)),
            ("artefact: whistle marks that both came", lambda r: W.came(1.6, r))]
    print("world | Q1 mean odds ratio | Q1 yes | Q1 no | Q2 yes | Q3 mean | Q3 yes | rule yes | rule no"
          " | females Q1 yes | males Q1 yes | females Q3 yes | males Q3 yes")
    for k, (name, make) in enumerate(todo):
        rng = random.Random(1000 + k)
        c = collections.Counter()
        m1 = m3 = 0.0
        for _ in range(runs):
            w, s, kk = make(rng)
            v, a, b, q = rule(tr, w, s, kk)
            m1 += a["th"] or 0
            m3 += q["th"] or 0
            c["1y"] += a["v"] == "yes"
            c["1n"] += a["v"] == "no"
            c["2y"] += b["v"] == "yes"
            c["3y"] += q["v"] == "yes"
            c["ry"] += v == "yes"
            c["rn"] += v == "no"
            for p in ("CA", "DR"):
                c[p] += q1(tr, w, s, keep=lambda t: t["pair"] == p)["v"] == "yes"
                c[p + "3"] += q3(tr, w, s, kk, keep=lambda t: t["pair"] == p)["v"] == "yes"
        pct = lambda x: "%.1f%%" % (100 * c[x] / runs)
        print(" | ".join([name, "%.2f" % math.exp(m1 / runs), pct("1y"), pct("1n"), pct("2y"),
                          "%.2f" % math.exp(m3 / runs), pct("3y"), pct("ry"), pct("rn"),
                          pct("CA"), pct("DR"), pct("CA3"), pct("DR3")]), flush=True)
    print("\nlast whistle against first press, whistles that ignore the presses")
    print("pair | whistles per s | trial ends | last whistle after press one: failures | successes | chi-square")
    for p in ("DR", "CA"):
        for rate in (0.1, 0.3, 0.6, 1.0):
            for one in (False, True):
                rng = random.Random(7)
                f = s = x = 0.0
                for _ in range(200):
                    t, chi = luck(tr, p, rate, one, rng)
                    f += t[0][1] / max(1, sum(t[0]))
                    s += t[1][1] / max(1, sum(t[1]))
                    x += chi
                print(NAMES[p], "|", rate, "|", "1 s after press one" if one else "second press", "|",
                      "%.0f%% | %.0f%% | %.1f" % (f / 2, s / 2, x / 200))


# ---------- output ----------

def check(tr):
    print("trials", len(tr), "pair-days", len({t["day"] for t in tr}))
    for p in ("CA", "DR"):
        x = [t for t in tr if t["pair"] == p]
        print(NAMES[p], len(x), "days", len({t["day"] for t in x}), "success", sum(t["s"] for t in x),
              "whistled", sum(t["w"] for t in x), dict(collections.Counter(t["kind"] for t in x)))
    for name, keep in (("Q1", lambda t: True), ("Q3", lambda t: t["kind"] in ("success", "near miss"))):
        for p in ("CA", "DR", "both"):
            b = collections.defaultdict(list)
            for t in tr:
                if keep(t) and p in (t["pair"], "both"):
                    b[t["st"]].append(t)
            u = [v for v in b.values() if 0 < sum(t["w"] for t in v) < len(v) and 0 < sum(t["s"] for t in v) < len(v)]
            print(name, p, "blocks", len(b), "usable", len(u), "trials", sum(map(len, u)),
                  "days", len({v[0]["day"] for v in u}))
    print("Q2 trials with both neighbours", sum(t["prev"] is not None and t["next"] is not None for t in tr))


def show(name, r):
    if r["th"] is None or r["ci"] is None:
        print(name, "| no estimate |", r["v"])
        return
    print(name, "| %.2f | %.2f to %.2f | %s" % (math.exp(r["th"]), math.exp(r["ci"][0]), math.exp(r["ci"][1]), r["v"]),
          "|", r.get("trials", r.get("n")), "trials,", r["days"], "days")


def deviance(tr, p):
    c = collections.Counter((t["w"], t["s"]) for t in tr if t["pair"] == p)
    n = sum(c.values())
    g = 0.0
    for a in (0, 1):
        for b in (0, 1):
            e = (c[a, 0] + c[a, 1]) * (c[0, b] + c[1, b]) / n
            g += 2 * c[a, b] * math.log(c[a, b] / e)
    return c, g, c[1, 1] * c[0, 0] / (c[1, 0] * c[0, 1])


def score(tr):
    w, s, k = [t["w"] for t in tr], [t["s"] for t in tr], [t["kind"] for t in tr]
    print("reproduction (published deviance: females 11.89, males 19.789)")
    for p in ("CA", "DR"):
        c, g, o = deviance(tr, p)
        print(NAMES[p], "whistled %d of %d, silent %d of %d" % (c[1, 1], c[1, 1] + c[1, 0], c[0, 1], c[0, 1] + c[0, 0]),
              "deviance %.3f" % g, "odds ratio %.2f" % o)
        # what training mix alone would give: whistles dealt again inside each block
        rng = random.Random(5)
        ix = collections.defaultdict(list)
        for i, t in enumerate(tr):
            if t["pair"] == p:
                ix[t["st"]].append(i)
        ors = []
        for _ in range(2000):
            q = collections.Counter()
            for b in ix.values():
                z = [w[i] for i in b]
                rng.shuffle(z)
                q.update(zip(z, [s[i] for i in b]))
            ors.append(q[1, 1] * q[0, 0] / max(1, q[1, 0] * q[0, 1]))
        ors.sort()
        print("  whistles dealt again inside blocks: odds ratio %.2f (95%% %.2f to %.2f)" % (ors[1000], ors[50], ors[1949]))
    v, a, b, c = rule(tr, w, s, k)
    print("\nquestion | odds ratio | 95% interval | reading | data")
    show("Q1 same block", a)
    show("Q2 this trial against its neighbours (ratio of odds ratios)", b)
    print("   this trial %.2f, previous %.2f, next %.2f" % tuple(math.exp(x) for x in [b["same"]] + b["nb"]))
    show("Q3 success against near miss", c)
    print("VERDICT", v)
    print("\nsecondary rows")
    for p in ("CA", "DR"):
        keep = lambda t, p=p: t["pair"] == p
        show(NAMES[p] + " Q1", q1(tr, w, s, keep=keep))
        show(NAMES[p] + " Q2", q2(tr, w, s, keep=keep))
        show(NAMES[p] + " Q3", q3(tr, w, s, k, keep=keep))
    show("success against far miss or one press", q3(tr, w, s, k, fail=("far miss", "one press")))
    show("Q1, exact delay and who was sent second", q1(tr, w, s, block="fine"))
    show("Q3, exact delay and who was sent second", q3(tr, w, s, k, block="fine"))
    for lim in (2.0, 5.0):
        show("Q3, near miss up to %g s" % lim, q3(tr, w, s, [kind(t["s"], t["gap"], lim) for t in tr]))
    for d, n in enumerate(("sent together", "delay 1 to 5 s", "delay 6 to 20 s")):
        show("Q1, " + n, q1(tr, w, s, keep=lambda t: t["dcls"] == d))
    for nm, r in (("Q1", a), ("Q3", c)):
        worst = []
        for d in r["inf"]:
            keep = lambda t, d=d: t["day"] != d
            q = q1(tr, w, s, keep=keep) if nm == "Q1" else q3(tr, w, s, k, keep=keep)
            worst.append((math.exp(q["th"]), q["v"], d))
        worst.sort()
        print(nm, "leaving out one day: odds ratio %.2f (%s, %s) to %.2f (%s, %s)" % (
            worst[0][0], worst[0][1], worst[0][2], worst[-1][0], worst[-1][1], worst[-1][2]),
            dict(collections.Counter(x[1] for x in worst)))
        print("  days above and below no link:", sum(x > 0 for x in sc(tr, w, s, k, nm)), sum(x < 0 for x in sc(tr, w, s, k, nm)))


def sc(tr, w, s, k, nm):
    """Day by day: whistled successes minus the number expected with no link."""
    tab = {}
    for i, t in enumerate(tr):
        if nm == "Q3" and k[i] not in ("success", "near miss"):
            continue
        c = tab.setdefault(t["st"], [t["day"], 0, 0, 0, 0])
        c[1] += 1
        c[2] += s[i]
        c[3] += w[i]
        c[4] += w[i] & s[i]
    d = collections.defaultdict(float)
    for day, n, ss, ww, a in tab.values():
        if 0 < ss < n and 0 < ww < n:
            d[day] += a - ss * ww / n
    return [x for x in d.values() if abs(x) > 1e-9]


if __name__ == "__main__":
    mode, path = sys.argv[1], sys.argv[2]
    data = load(path)
    if mode == "--check":
        check(data)
    elif mode == "--worlds":
        worlds(data, int(sys.argv[3]) if len(sys.argv) > 3 else 1000)
    elif mode == "--score":
        score(data)
    else:
        sys.exit(__doc__)
