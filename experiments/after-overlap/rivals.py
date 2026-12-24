"""Attempts to break the first result of T-1806 (plan.md, Note 2). Post hoc.

  python3 -I rivals.py --synthetic    invented whales
  python3 -I rivals.py DIR            the recordings, as for score.py
  python3 -I rivals.py DIR --last-look    Note 3
  python3 -I rivals.py DIR --new-dates    Note 4
  python3 -I rivals.py DIR --note5        Note 5 (--synthetic --note5: invented whales)
  add --censor to cut the newcomers' waiting time at the end of a recording (Note 6)
"""
import argparse
import importlib.util
import math
import multiprocessing
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("score", HERE / "score.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
WIDTHS = (0.05, 0.1, 0.2, 0.4)


def censor(on):
    """Note 6, also for the worker processes."""
    S.censor(on)


class SharpClocks(S.Clocks):
    """Each voice against intervals that began at a similar own pace."""

    def __init__(self, codas, cases, width, **opts):
        super().__init__(codas, cases, **opts)
        self.width, self.known = width, {}
        self.lib = {cls: [(math.log(c.recent), min(int(c.span / S.BIN), S.NBIN), c.event)
                          for c in codas if c.focal == 1 - cls and c.clean
                          and not c.disputed and c.recent is not None] for cls in (0, 1)}
        self.base = {}
        for cls in (0, 1):
            ev, risk = self.table([c for c in codas if c.focal == 1 - cls and c.clean
                                   and not c.disputed])
            self.base[cls] = [e / r if r > 0 else 0.0 for e, r in zip(ev, risk)]

    def curve(self, cls, prev, recent):
        if recent is None:
            return self.rate[cls, 2]
        x = round(math.log(recent), 2)
        if (cls, x) not in self.known:
            ev, cens, gone = [0.0] * S.NBIN, [0.0] * S.NBIN, [0.0] * (S.NBIN + 1)
            left = 0.0
            for y, b, event in self.lib[cls]:
                w = math.exp(-((y - x) / self.width) ** 2 / 2)
                left += w
                gone[b] += w
                if b < S.NBIN:
                    if event:
                        ev[b] += w
                    else:
                        cens[b] += w
            out = []
            for b in range(S.NBIN):
                risk = max(left - cens[b] / 2, 0.0)
                h = (ev[b] + 10 * self.base[cls][b]) / (risk + 10)
                out.append(-math.log(1 - min(h, 0.99)) / S.BIN)
                left -= gone[b]
            self.known[cls, x] = out + [0.0]
        return self.known[cls, x]


class SharpStudy(S.Study):
    width = None

    def clocks(self, *left_out):
        if self.width is None:
            return super().clocks(*left_out)
        key = (self.width, frozenset(left_out))
        if key not in self.cache:
            self.cache[key] = SharpClocks(
                [c for c in self.codas if c.date not in left_out],
                [k for k in self.all if k.date not in left_out], self.width, **self.opts)
        return self.cache[key]

    def use(self, width, *more):
        self.width = width
        for k in [*self.all, *self.pairs_all, *more]:
            k.p, k.nested = self.clocks(k.date).race(k.run), {}


def interval_score(study, width):
    """Held-out log likelihood per clean interval, in 0.25 s bins."""
    study.width = width
    total = n = 0
    for c in study.codas:
        if c.clean and c.focal is not None:
            rate = study.clocks(c.date).curve(1 - c.focal, c.prev, c.recent)
            b = min(int(c.span / S.BIN), S.NBIN)
            total -= sum(rate[:b]) * S.BIN
            if c.event:
                total += math.log(max(-math.expm1(-rate[b] * S.BIN), 1e-12))
            n += 1
    return total / n


def area(rate, lo, hi):
    """Expected starts between two times since the last own start."""
    total, b = 0.0, int(lo / S.BIN)
    while lo < hi and b < S.NBIN:
        edge = min((b + 1) * S.BIN, hi)
        total += rate[b] * (edge - lo)
        lo, b = edge, b + 1
    return total


def own_timing(k, clocks, after):
    """For opener and joiner: class, role, own start came first, expected."""
    now = k.pair[0].t + after
    stop = k.next.t if k.next else min(now + 15, k.home.t[-1])
    out = []
    for role, c in enumerate(k.pair):
        rate = clocks.curve(1 - c.focal, c.prev, c.recent)
        e = area(rate, float(now - c.t), max(float(stop - c.t), float(now - c.t)))
        out.append((c.focal, role, int(k.next is not None and k.next.voice == c.voice), e))
    return out


def rate_ratio(rows):
    """Log ratio joiner / opener of observed over expected: both, wearer, other."""
    o, e = Counter(), defaultdict(float)
    for w, focal, role, hit, expected in rows:
        o[focal, role] += w * hit
        e[focal, role] += w * expected
    logs, weights = {}, {}
    for f in (1, 0):
        if o[f, 0] <= 0 or o[f, 1] <= 0:
            return None
        logs[f] = math.log(o[f, 1] / e[f, 1]) - math.log(o[f, 0] / e[f, 0])
        weights[f] = 1 / (1 / o[f, 0] + 1 / o[f, 1])
    both = sum(logs[f] * weights[f] for f in logs) / sum(weights.values())
    return both, logs[1], logs[0], o, e


def timing_test(study, pairs, draws, after=1):
    def rows(deleted):
        return [(1, *r) for k in pairs if k.date != deleted for r in
                own_timing(k, study.clocks(*({k.date, deleted} - {None})), after)]
    full = rate_ratio(rows(None))
    dates = sorted({k.date for k in pairs})
    per = defaultdict(lambda: defaultdict(list))
    for k in pairs:
        per[k.date][k.rec] += own_timing(k, study.clocks(k.date), after)
    rng, boot = random.Random(1223), []
    for _ in range(draws):
        got = []
        for d in dates:
            recs = sorted(per[d])
            for r in rng.choices(recs, k=len(recs)):
                got += [(1, *x) for x in per[d][r]]
        got = rate_ratio(got)
        if got:
            boot.append(got[:3])
    loo = [rate_ratio(rows(d))[:3] for d in dates]
    out = []
    for i in range(3):
        b = sorted(x[i] for x in boot)
        m = sum(x[i] for x in loo) / len(loo)
        se = math.sqrt((len(loo) - 1) / len(loo) * sum((x[i] - m) ** 2 for x in loo))
        t = S.T975.get(len(loo) - 1, 2.2)
        spans = [(S.quantile(b, .025), S.quantile(b, .975)), (full[i] - t * se, full[i] + t * se)]
        out.append((full[i], *max(spans, key=lambda s: s[1] - s[0])))
    return out, full[3], full[4]


def second_not_overlap(rec):
    """Test C: the other class starts 1 to 2 s after the opener, nobody else near."""
    out = []
    for i, x in enumerate(rec.codas[:-1]):
        y = rec.codas[i + 1]
        if x.focal is None or y.focal is None or y.focal == x.focal:
            continue
        if x.disputed or y.disputed or not S.ONE < y.t - x.t <= 2:
            continue
        if i and rec.codas[i - 1].t >= x.t - 1:
            continue
        if S.is_copy(y, x, x.t + 2):
            continue
        if not any(o.focal == y.focal for o in rec.between(x.t - 15, x.t - S.MS10)):
            continue
        out.append(S.make_case(rec, x, 0.5 if y.focal == 0 else -0.5, joiner=y, after=2))
    return out


def real_companion(k):
    x = k.pair[0]
    other = next(c for c in k.pair if c.focal == 0)
    return sum(x.t - 30 <= c.t < x.t for c in k.home.voices[other.voice]) >= 2


def pulse_gap(k):
    a, b = k.pair
    return a.ipi is not None and b.ipi is not None and abs(a.ipi - b.ipi) >= .15


def analyse(codas, draws):
    s = SharpStudy(codas)
    later = [k for r in s.recs for k in second_not_overlap(r)]
    scores = {w: interval_score(s, w) for w in (None, *WIDTHS)}
    best = max(scores, key=scores.get)
    s.use(best, *later)
    later = [k for k in later if k.y is not None]
    return {"study": s, "scores": scores, "best": best, "later": later,
            "beta": s.beta(draws), "rho": s.rho(draws),
            "time": timing_test(s, s.pairs_all, draws),
            "rho_later": S.estimate(later, s.offset, draws)}


BANDS = ((0, 4), (4, 8), (8, 30))


def own_returns(study):
    """Test E: own next starts by time since the own start, whoever calls between."""
    o, e = Counter(), defaultdict(float)
    for k in study.pairs_all:
        now = k.pair[0].t + 1
        for role, c in enumerate(k.pair):
            rate = study.clocks(k.date).curve(1 - c.focal, c.prev, c.recent)
            begin = float(now - c.t)
            for i, (lo, hi) in enumerate(BANDS):
                a, b = max(lo, begin), min(hi, c.span)
                if b > a:
                    e[c.focal, role, i] += area(rate, a, b)
                if c.event and max(lo, begin) < c.span <= hi:
                    o[c.focal, role, i] += 1
    return o, e


def nearer(codas, seconds):
    """Non-wearer starts as they would be without the way to the wearer's tag."""
    shift = S.D(seconds)
    return [S.Coda(c.line, c.date, c.tag, c.rec, c.focal, c.voice, c.t - shift,
                   [x - shift for x in c.clicks], c.ipi) if c.focal == 0 else c for c in codas]


def last_look(root, draws):
    codas, _ = S.read_s19a(root)
    S.mark_disputed(codas)
    codas = [c for c in codas if c.tag in S.FIRST]
    s = SharpStudy(codas)
    s.use(0.2)
    o, e = own_returns(s)
    print("E. Own next starts, observed / expected, by time since the own start")
    for f, who in ((1, "wearer"), (0, "non-wearer")):
        for role, name in ((0, "opener"), (1, "joiner")):
            print(f"   {who} {name}: " + ", ".join(
                f"{lo}-{hi} s {o[f, role, i]}/{e[f, role, i]:.1f} = {o[f, role, i] / e[f, role, i]:.2f}"
                for i, (lo, hi) in enumerate(BANDS)))
    print("\nF. Companion's starts moved earlier")
    for seconds in ("0.1", "0.2", "0.3"):
        t = S.Study(nearer(codas, seconds))
        print(f"  {seconds} s")
        S.table(t.cases, S.ARMS)
        S.show("   beta", t.beta(draws))
        S.table(t.pairs, S.SIDES)
        S.show("   rho ", t.rho(draws))


def early(clock_of, recs, pairs, focal, company=False):
    """Per recording: observed and expected own starts up to 4 s, joint and clean."""
    out = defaultdict(lambda: [0, 0.0, 0, 0.0])
    joint = [(k.home, c, float(k.pair[0].t + 1 - c.t)) for k in pairs for c in k.pair
             if c.focal == focal]
    clean = [(r, c, 1.0) for r in recs for c in r.codas if c.clean and c.focal == focal
             and (not company or any(o.focal == 1 - focal
                                     for o in r.between(c.t - 15, c.t - S.MS10)))]
    for at, group in ((0, joint), (2, clean)):
        for r, c, begin in group:
            rate = clock_of(c.date).curve(1 - focal, c.prev, c.recent)
            row = out[c.date, c.tag, c.rec]
            row[at] += c.event and begin < c.span <= 4
            row[at + 1] += area(rate, begin, max(begin, min(4, c.span)))
    return out


def early_ratio(name, rows, draws):
    def ratio(keys):
        t = [sum(rows[k][i] for k in keys) for i in range(4)]
        return (t[0] / t[1]) / (t[2] / t[3]) if min(t) > 0 else None, t
    rr, t = ratio(list(rows))
    dates = sorted({k[0] for k in rows})
    rng, boot = random.Random(1223), []
    for _ in range(draws):
        keys = []
        for d in dates:
            mine = sorted(k for k in rows if k[0] == d)
            keys += rng.choices(mine, k=len(mine))
        boot.append(ratio(keys)[0])
    boot = sorted(b for b in boot if b)
    lo, hi = S.quantile(boot, .025), S.quantile(boot, .975)
    print(f"   {name}: joint {t[0]}/{t[1]:.1f}, clean {t[2]}/{t[3]:.1f}, "
          f"RR {rr:.2f} (95% {lo:.2f} to {hi:.2f})")
    one = {d: ratio([k for k in rows if k[0] == d]) for d in dates}
    print("      by date:", " ".join(f"{d} {v[1][0]}/{v[1][1]:.1f}" + (f" x{v[0]:.2f}" if v[0] else "")
                                      for d, v in one.items()))
    return rr, lo


def within_dates(rows, draws=0):
    """Note 5: Mantel-Haenszel ratio over dates, with a bootstrap of recordings."""
    dates = defaultdict(list)
    for key in sorted(rows):
        dates[key[0]].append(rows[key])

    def ratio(sample):
        up = down = 0.0
        for group in sample:
            o1, e1, o0, e0 = (sum(r[i] for r in group) for i in range(4))
            if e1 + e0 > 0:
                up += o1 * e0 / (e1 + e0)
                down += o0 * e1 / (e1 + e0)
        return up / down if down else None
    rng = random.Random(1223)
    boot = [ratio([rng.choices(g, k=len(g)) for g in dates.values()]) for _ in range(draws)]
    boot = sorted(b for b in boot if b is not None)
    span = (S.quantile(boot, .025), S.quantile(boot, .975)) if boot else (None, None)
    return ratio(dates.values()), *span


def fit_dates(rows):
    """Newton fit of one slope with an intercept per date. rows: (date, w, y, cue, offset)."""
    groups = defaultdict(list)
    for d, *row in rows:
        groups[d].append(row)
    # a date with one outcome only says nothing about the slope
    groups = [g for g in groups.values() if len({y for _, y, _, _ in g}) == 2]
    level, b = [0.0] * len(groups), 0.0
    for _ in range(80):
        gb = hbb = 0.0
        parts = []
        for a, g in zip(level, groups):
            ga = haa = hab = 0.0
            for w, y, x, o in g:
                p = S.expit(o + a + b * x)
                v = w * p * (1 - p)
                ga += w * (y - p)
                gb += w * (y - p) * x
                haa += v
                hab += v * x
                hbb += v * x * x
            parts.append((ga, max(haa, 1e-12), hab))
        det = hbb - sum(h * h / aa for _, aa, h in parts)
        if det < 1e-9 or abs(b) > 25:
            return float("nan")
        db = (gb - sum(h * g / aa for g, aa, h in parts)) / det
        db = max(-2, min(2, db))
        level = [a + max(-2, min(2, (g - h * db) / aa)) for a, (g, aa, h) in zip(level, parts)]
        b += db
        if abs(db) < 1e-9:
            break
    return b


def slope_dates(study, cases, draws):
    full = fit_dates([(k.date, 1, k.y, k.cue, study.offset(k, None)) for k in cases])
    dates = sorted({k.date for k in cases})
    loo = [fit_dates([(k.date, 1, k.y, k.cue, study.offset(k, d)) for k in cases if k.date != d])
           for d in dates]
    m = sum(loo) / len(loo)
    se = math.sqrt((len(loo) - 1) / len(loo) * sum((x - m) ** 2 for x in loo))
    t = S.T975.get(len(loo) - 1, 2.2)
    blocks = defaultdict(lambda: defaultdict(list))
    for k in cases:
        blocks[k.date][k.rec].append((k.date, k.y, k.cue, round(study.offset(k, None), 3)))
    rng, boot = random.Random(1223), []
    for _ in range(draws):
        pool = Counter()
        for d in dates:
            recs = sorted(blocks[d])
            for r in rng.choices(recs, k=len(recs)):
                pool.update(blocks[d][r])
        b = fit_dates([(d, w, y, x, o) for (d, y, x, o), w in pool.items()])
        if not math.isnan(b):
            boot.append(b)
    boot.sort()
    spans = [(S.quantile(boot, .025), S.quantile(boot, .975)), (full - t * se, full + t * se)]
    return full, *max(spans, key=lambda s: s[1] - s[0])


def note5_world(job):
    codas = S.invent(*job)
    s = SharpStudy(codas)
    s.use(max((None, *WIDTHS), key=lambda w: interval_score(s, w)))
    return [within_dates(early(s.clocks, s.recs, s.pairs_all, f, True), 200) for f in (1, 0)]


def note5_synthetic(sets):
    with multiprocessing.Pool(initializer=censor, initargs=(S.CENSOR,)) as pool:
        for name, *world in (("independent clocks", 1.0, 0, False),
                             ("clocks plus joint starts", 1.0, .15, False),
                             ("own steady paces plus joint starts", 1.0, .15, True),
                             ("joiner held back, rate x 0.35", .35, 0, False)):
            res = pool.map(note5_world, [(9000 + i, *world) for i in range(sets)])
            print(f"{name}, {sets} data sets: " + "; ".join(
                f"{who} median ratio {statistics.median(r[i][0] for r in res):.2f}, interval above 1 in "
                f"{sum(r[i][1] > 1 for r in res)}, below 1 in {sum(r[i][2] < 1 for r in res)}"
                for i, who in enumerate(("wearer", "non-wearer"))))


def note5(root, draws):
    codas, _ = S.read_s19a(root)
    S.mark_disputed(codas)
    codas = [c for c in codas if c.tag in S.FIRST]
    s = SharpStudy(codas)
    kept = []
    for width in (None, 0.2):
        s.use(width)
        for name, cases in (("beta", s.cases), ("rho", s.pairs)):
            b, lo, hi = slope_dates(s, cases, draws)
            print(f"{'planned' if width is None else width} clocks, {name} with an intercept per date: "
                  f"{b:+.3f}  95% {lo:+.3f} to {hi:+.3f}")
            kept += [hi < 0] if name == "beta" else []
    may = S.read_s04(root)
    groups = defaultdict(list)
    for c in may:
        groups[c.rec].append(c)
    recs = [S.Recording(v) for _, v in sorted(groups.items())]
    pairs = [k for r in recs for k in S.who_joined(r, Counter())]

    def lines(where, clock_of, recs, pairs):
        for f, who in ((1, "wearer"), (0, "non-wearer")):
            for company in (False, True):
                rows = early(clock_of, recs, pairs, f, company)
                t = [sum(r[i] for r in rows.values()) for i in range(4)]
                r, lo, hi = within_dates(rows, draws)
                print(f"  {where} {who}, clean codas {'in company' if company else 'all'}: joint "
                      f"{t[0]}/{t[1]:.1f}, clean {t[2]}/{t[3]:.1f}, within dates x{r:.2f} "
                      f"(95% {lo:.2f} to {hi:.2f})")
                if f and company:
                    out = lo > 1
        return out
    print("Early returns, up to 4 s")
    lead = lines("S19A", s.clocks, s.recs, s.pairs_all)
    pooled = SharpStudy(codas, one_clock=True)
    pooled.use(0.2)
    clocks = pooled.clocks()
    lines("May 2018", lambda d: clocks, recs, pairs)
    print("READING:", "something is left" if all(kept) else "'something is left' withdrawn", "/",
          "early return stays a lead" if lead else "early return not robust")


def own_next(k, c):
    """The coda with which a voice of the pair returns within 4 s, if it does."""
    if c.event and c.span <= 4 and c.t + S.D(c.span) > k.pair[0].t + 1:
        own = k.home.voices[c.voice]
        return own[own.index(c) + 1]


def new_dates(root, draws):
    codas, _ = S.read_s19a(root)
    S.mark_disputed(codas)
    codas = [c for c in codas if c.tag in S.FIRST]
    s = SharpStudy(codas)
    s.use(0.2)
    print("S19A, where the lead was found")
    for f, name in ((1, "wearer"), (0, "non-wearer")):
        early_ratio(name, early(s.clocks, s.recs, s.pairs_all, f), draws)

    print("\nWhose are the early returns? Pulse interval within 0.15 ms of the tag's median")
    middle = {t: statistics.median(c.ipi for c in codas if c.tag == t and c.focal == 1 and c.ipi)
              for t in S.FIRST}
    quick = set()
    for k in s.pairs_all:
        for c in k.pair:
            if c.focal == 1 and c.event and c.span <= 4:
                own = k.home.voices["W"]
                quick.add(own[own.index(c) + 1].line)
    for name, group in (("early returns", [c for c in codas if c.line in quick]),
                        ("other wearer codas", [c for c in codas if c.focal == 1 and c.line not in quick])):
        known = [c for c in group if c.ipi]
        near = sum(abs(c.ipi - middle[c.tag]) <= .15 for c in known)
        print(f"   {name}: {near}/{len(known)} = {near / len(known):.3f}, no pulse interval {len(group) - len(known)}")

    back = [n for n in (own_next(k, c) for k in s.pairs_all for c in k.pair if c.focal == 1) if n]
    print(f"   early returns that are disputed codas: {sum(n.disputed for n in back)} of {len(back)}")

    pooled = SharpStudy(codas, one_clock=True)
    pooled.use(0.2)
    clocks = pooled.clocks()
    may = S.read_s04(root)
    groups = defaultdict(list)
    for c in may:
        groups[c.rec].append(c)
    recs = [S.Recording(v) for _, v in sorted(groups.items())]
    pairs = [k for r in recs for k in S.who_joined(r, Counter())]
    print(f"\nMay 2018 (S04), {len(pairs)} joint starts")
    print(f"   wearer codas disputed: {sum(c.disputed for c in may)}")
    back = [n for n in (own_next(k, c) for k in pairs for c in k.pair if c.focal == 1) if n]
    print(f"   early returns that are disputed codas: {sum(n.disputed for n in back)} of {len(back)}")
    rr, lo = early_ratio("wearer", early(lambda d: clocks, recs, pairs, 1), draws)
    print("READING:", "held" if lo > 1 else "failed" if rr <= 1 else "undecided")
    early_ratio("non-wearer", early(lambda d: clocks, recs, pairs, 0), draws)


def reading(r):
    if not (r["beta"]["hi"] < 0 and r["rho"]["hi"] < 0):
        return "A not robust to sharper clocks"
    both, wearer, _ = r["time"][0]
    if not (both[2] < 0 and wearer[0] < 0):
        return "B fails: something left, no turn rule shown"
    if not r["rho_later"]["slope"] > r["rho"]["slope"]:
        return "C fails: something left, no turn rule shown"
    return "a turn rule stays possible"


def one_world(job):
    seed, held, joining, steady = job
    codas = S.invent(seed, held, joining, steady)
    first = S.Study(codas)
    r = analyse(codas, 200)
    return (r["best"], r["beta"]["slope"], r["rho"]["slope"], r["time"][0][0][0],
            r["time"][0][1][0], r["rho_later"]["slope"], reading(r), first.beta(200)["hi"] < 0, first.rho(200)["hi"] < 0)


def synthetic(sets):
    with multiprocessing.Pool(initializer=censor, initargs=(S.CENSOR,)) as pool:
        for name, held, joining, steady in (
                ("independent clocks", 1.0, 0, False),
                ("joiner held back, rate x 0.35", .35, 0, False),
                ("independent clocks, each whale with its own steady pace", 1.0, 0, True),
                ("the same with a taste for joint starts", 1.0, .15, True),
                ("steady paces, joiner held back, rate x 0.35", .35, 0, True)):
            res = pool.map(one_world, [(7000 + i, held, joining, steady) for i in range(sets)])
            med = [statistics.median(x[j] for x in res) for j in range(1, 6)]
            print(f"\n{name}, {sets} data sets")
            print("  clocks chosen:", dict(Counter(str(x[0]) for x in res)))
            print("  median beta {:+.2f}, rho {:+.2f}, joiner/opener rate x {:.2f} (wearers "
                  "x {:.2f}), rho 1-2 s {:+.2f}".format(med[0], med[1], math.exp(med[2]),
                                                       math.exp(med[3]), med[4]))
            print(f"  planned clocks: beta below 0 in {sum(x[7] for x in res)}, rho in {sum(x[8] for x in res)}")
            for v, n in sorted(Counter(x[6] for x in res).items()):
                print(f"  {v}: {n}")


def report(root, draws):
    codas, _ = S.read_s19a(root)
    S.mark_disputed(codas)
    r = analyse([c for c in codas if c.tag in S.FIRST], draws)
    s = r["study"]
    print("A. Held-out log likelihood per clean interval:",
          ", ".join(f"{'planned' if w is None else w} {v:.4f}" for w, v in r["scores"].items()))
    print("   chosen:", r["best"])
    S.table(s.cases, S.ARMS)
    S.show("   beta", r["beta"])
    S.table(s.pairs, S.SIDES)
    S.show("   rho ", r["rho"])
    print(f"\nB. Starts of one's own before anyone else calls, observed / expected, {len(s.pairs_all)} pairs")
    spans, o, e = r["time"]
    for f, name in ((1, "wearer"), (0, "non-wearer")):
        print(f"   {name}: opener {o[f, 0]}/{e[f, 0]:.1f} = {o[f, 0] / e[f, 0]:.2f}, "
              f"joiner {o[f, 1]}/{e[f, 1]:.1f} = {o[f, 1] / e[f, 1]:.2f}")
    for name, (x, lo, hi) in zip(("both classes", "wearer", "non-wearer"), spans):
        print(f"   joiner/opener, {name}: x {math.exp(x):.2f} (95% {math.exp(lo):.2f} to {math.exp(hi):.2f})")
    print("\nC. Second whale 1 to 2 s after the first")
    S.table(r["later"], [(.5, "companion second"), (-.5, "wearer second")])
    S.show("   rho", r["rho_later"])
    print("\nD. Real companions")
    for name, keep in (("pulse intervals differ", pulse_gap), ("voice heard twice before", real_companion)):
        mine = [k for k in s.pairs if keep(k)]
        S.table(mine, S.SIDES)
        S.show(f"   rho, {name}", S.estimate(mine, s.offset, draws))
    print("\nREADING:", reading(r))
    print("\nEvery width, for comparison")
    for w in (None, *WIDTHS):
        s.use(w, *r["later"])
        S.show(f"   {'planned' if w is None else w}: beta", s.beta(draws))
        S.show(f"   {'planned' if w is None else w}: rho ", s.rho(draws))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", type=Path)
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--last-look", action="store_true", help="Note 3, tests E and F")
    ap.add_argument("--new-dates", action="store_true", help="Note 4, May 2018")
    ap.add_argument("--note5", action="store_true", help="Note 5, with or without --synthetic")
    ap.add_argument("--sets", type=int, default=50)
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--censor", action="store_true", help="Note 6")
    a = ap.parse_args()
    censor(a.censor)
    if a.synthetic and a.note5:
        note5_synthetic(a.sets)
    elif a.synthetic:
        synthetic(a.sets)
    elif a.root and a.note5:
        note5(a.root, a.draws)
    elif a.root and a.new_dates:
        new_dates(a.root, a.draws)
    elif a.root and a.last_look:
        last_look(a.root, a.draws)
    elif a.root:
        report(a.root, a.draws)
    else:
        ap.error("give the input directory or --synthetic")
