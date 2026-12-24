"""After two whales overlap, who calls next? Two clocks against a turn rule (T-1806).

Follows plan.md in this directory. Python standard library only, except that the
May 2018 worksheets need xlrd 2.0.2.

  python3 -I score.py --synthetic          invented whales, no input files
  python3 -I score.py DIR                  DIR/retagged.csv and DIR/S04/*.xls
  python3 -I score.py DIR --cases OUT.csv  also write one line per anchor
  add --censor to cut the newcomers' waiting time at the end of a recording (Note 6)
"""
import argparse
import csv
import hashlib
import math
import multiprocessing
import random
import statistics
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST = ["sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a",
         "sw091b", "sw097a", "sw100b", "sw103a", "sw115b", "sw134a"]
DEV = set(FIRST[:7])
SECOND = ["sw106b", "sw114b", "sw119b", "sw061b", "sw078c", "sw085a", "sw090b",
          "sw091a", "sw097a", "sw100a", "sw103a", "sw115b", "sw133a", "sw134a"]
BIN, NBIN, FOLLOW, HORIZON = 0.25, 120, 30.0, 15.0
MS2, MS10, ONE = D("0.002"), D("0.010"), D(1)
HALF_T36 = -0.52
CENSOR = False  # Note 6: the frozen rule counts 15 s without a next start
# second views of 20 May 2018, read for the screen on disputed codas only
SCREEN_ONLY = {"sw140b_Coda_19", "sw140b_Coda_21", "sw140b_Coda_26"}
# two-sided 95% and one-sided 95% Student t by degrees of freedom
T975 = {1: 12.7062, 11: 2.200985, 12: 2.178813, 13: 2.160369}
T95 = {1: 6.3138, 11: 1.795885, 12: 1.782288, 13: 1.770933}


class Coda:
    __slots__ = ("line", "date", "tag", "rec", "focal", "voice", "t", "clicks",
                 "ipi", "disputed", "prev", "recent", "clean", "span", "event")

    def __init__(self, line, date, tag, rec, focal, voice, t, clicks, ipi=None):
        self.line, self.date, self.tag, self.rec = line, date, tag, rec
        self.focal, self.voice, self.t, self.clicks = focal, voice, t, clicks
        self.ipi, self.disputed = ipi, False
        self.prev = self.recent = self.span = None
        self.clean = self.event = False


# ---------------------------------------------------------------- reading

def checked(path, name):
    want = {n: h for h, n in (x.split() for x in
            (HERE / "inputs.sha256").read_text().splitlines())}
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != want[name]:
        raise SystemExit(f"checksum differs: {name}")
    return raw


def number(text):
    try:
        x = D(text.strip())
    except ArithmeticError:
        return None
    return x if x.is_finite() else None


def read_s19a(root):
    text = checked(root / "retagged.csv", "retagged.csv").decode("utf-8-sig")
    out, skipped = [], Counter()
    for line, r in enumerate(csv.DictReader(text.splitlines()), start=2):
        tag, t, n = r["Tag"].strip(), number(r["TsTo"]), number(r["nClicks"])
        if t is None or n is None or n < 3:
            skipped[tag] += 1
            continue
        gaps = [number(r[f"ICI{k}"]) for k in range(1, min(int(n) - 1, 40) + 1)]
        if any(g is None or g <= 0 for g in gaps):
            skipped[tag] += 1
            continue
        clicks = [t]
        for g in gaps:
            clicks.append(clicks[-1] + g)
        f = number(r["Focal"])
        focal = None if f is None else int(f)
        w = number(r["Whale"])
        voice = "W" if focal == 1 else f"{focal}:{w}"
        ipis = [float(x) for x in (number(r[f"IPI{k}"] or "") for k in range(1, 41))
                if x is not None and 0 < x < 65535]
        out.append(Coda(line, tag[2:5], tag, r["REC"].strip(), focal, voice, t,
                        clicks, statistics.median(ipis) if ipis else None))
    return out, skipped


def read_s04(root):
    """The 17 scored sheets, disputed codas marked with the help of three more."""
    import xlrd
    out = []
    for row in (HERE / "inputs.sha256").read_text().splitlines():
        name = row.split()[1]
        if not name.startswith("S04/"):
            continue
        name = name[4:]
        raw = checked(root / "S04" / name, "S04/" + name)
        sheet = xlrd.open_workbook(file_contents=raw).sheet_by_index(0)
        tag, clip = name.split("_")[0], name[:-4]
        for i in range(1, sheet.nrows):
            v = sheet.row_values(i)
            clicks = [D(repr(float(x))) for x in v[4:] if isinstance(x, float)]
            if len(clicks) < 3 or int(v[0]) != len(clicks) or \
                    any(b <= a for a, b in zip(clicks, clicks[1:])):
                continue
            focal = int(v[1])
            out.append(Coda(i + 1, tag[2:5], tag, clip, focal,
                            "W" if focal == 1 else "0", clicks[0], clicks,
                            v[3] if isinstance(v[3], float) else None))
    mark_disputed(out, view=lambda c: c.rec)  # every clip has its own clock
    return [c for c in out if c.rec not in SCREEN_ONLY]


def mark_disputed(codas, view=lambda c: c.tag):
    """Wearer codas credited to both wearers on two tags of one date.

    view: codas that share one clock."""
    by = defaultdict(lambda: defaultdict(list))
    for c in codas:
        by[c.date][view(c)].append(c)
    for tags in by.values():
        names = sorted(tags)
        for i, x in enumerate(names):
            for y in names[i + 1:]:
                if tags[x][0].tag == tags[y][0].tag:
                    continue
                index = defaultdict(list)
                for b in tags[y]:
                    index[len(b.clicks)].append(b)
                pairs = []
                for a in tags[x]:
                    ga = [q - p for p, q in zip(a.clicks, a.clicks[1:])]
                    for b in index[len(a.clicks)]:
                        gb = [q - p for p, q in zip(b.clicks, b.clicks[1:])]
                        if all(abs(p - q) <= MS2 for p, q in zip(ga, gb)):
                            pairs.append((a, b, b.t - a.t))
                if not pairs:
                    continue
                mode, count = Counter(round(float(d)) for *_, d in pairs).most_common(1)[0]
                for a, b, d in pairs:
                    if a.focal == b.focal == 1 and (count < 5 or abs(d - mode) <= D("1.5")):
                        a.disputed = b.disputed = True


# ---------------------------------------------------------------- cases

class Recording:
    """Codas of one REC in time order, with each voice's own starts."""

    def __init__(self, codas):
        self.codas = sorted(codas, key=lambda c: (c.t, c.line))
        self.t = [c.t for c in self.codas]
        self.voices = defaultdict(list)
        for c in self.codas:
            self.voices[c.voice].append(c)
        for own in self.voices.values():
            for i, c in enumerate(own):
                c.prev = float(c.t - own[i - 1].t) if i else None
                gaps = []
                for q in range(i, max(i - 3, 0), -1):
                    if own[q].t - own[q - 1].t > 15:
                        break
                    gaps.append(float(own[q].t - own[q - 1].t))
                c.recent = statistics.median(gaps) if gaps else None
                gap = float(own[i + 1].t - c.t) if i + 1 < len(own) else None
                left = min(FOLLOW, float(self.t[-1] - c.t))
                c.event = gap is not None and gap < FOLLOW
                c.span = gap if c.event else (FOLLOW if gap is not None else left)
                near = self.codas[bisect_left(self.t, c.t - ONE):bisect_right(self.t, c.t + ONE)]
                c.clean = not c.disputed and all(o.voice == c.voice for o in near)

    def between(self, lo, hi):
        return self.codas[bisect_left(self.t, lo):bisect_right(self.t, hi)]

    def outcome(self, now):
        i = bisect_right(self.t, now)
        if i < len(self.t) and self.t[i] <= now + 15:
            return self.codas[i]
        return None

    def runners(self, now):
        """(class, age, last own gap, median of last three) of voices heard in 30 s."""
        out = []
        for own in self.voices.values():
            k = bisect_right([c.t for c in own], now)
            if k and own[k - 1].focal is not None and now - own[k - 1].t <= 30:
                c = own[k - 1]
                out.append((1 - c.focal, float(now - c.t), c.prev, c.recent))
        return sorted(out, key=lambda r: (r[0], r[1]))


def is_copy(a, b, now):
    x = [c for c in a.clicks if c <= now]
    y = [c for c in b.clicks if c <= now]
    if sum(any(abs(p - q) <= MS2 for q in y) for p in x) >= 2:
        return True
    if len(x) == len(y) >= 3:
        return all(abs((x[i + 1] - x[i]) - (y[i + 1] - y[i])) <= MS2
                   for i in range(len(x) - 1))
    return False


class Case:
    __slots__ = ("date", "tag", "rec", "line", "t", "cue", "y", "wait", "run",
                 "newcomer", "ipi_gap", "p", "nested", "pair", "next", "home")


def make_case(rec, opener, cue, ipi_gap=None, joiner=None, after=1):
    now = opener.t + after
    nxt = rec.outcome(now)
    k = Case()
    k.date, k.tag, k.rec, k.line, k.t = opener.date, opener.tag, opener.rec, opener.line, opener.t
    k.cue, k.ipi_gap, k.nested = cue, ipi_gap, {}
    k.y = None if nxt is None or nxt.focal is None else 1 - nxt.focal
    k.wait = float(nxt.t - now) if nxt else HORIZON
    if CENSOR and not nxt:
        k.wait = max(0.0, min(HORIZON, float(rec.t[-1] - now)))
    k.pair, k.next, k.home = (opener, joiner), nxt, rec
    k.run = rec.runners(now)
    k.newcomer = False
    if k.y == 1:
        own = rec.voices[nxt.voice]
        i = own.index(nxt)
        k.newcomer = i == 0 or now - own[i - 1].t > 30
    return k


def anchors(rec, tally):
    out = []
    for w in rec.codas:
        if w.focal != 1:
            continue
        if w.disputed:
            tally["disputed"] += 1
            continue
        if not any(o.focal == 0 for o in rec.between(w.t - 15, w.t - MS10)):
            tally["no other voice in 15 s"] += 1
            continue
        tie = [o for o in rec.between(w.t - MS10, w.t + MS10)
               if o is not w and abs(o.t - w.t) < MS10 and o.focal != 1]
        window = [o for o in rec.between(w.t + MS10, w.t + 1) if o is not w]
        if tie or any(o.focal is None for o in window):
            tally["tie or unlabelled"] += 1
            continue
        joined = [o for o in window if o.focal == 0]
        real = [o for o in joined if not is_copy(o, w, w.t + 1)]
        if joined and not real:
            tally["only copies"] += 1
            continue
        gap = None
        if real and real[0].ipi is not None and w.ipi is not None:
            gap = abs(real[0].ipi - w.ipi)
        out.append(make_case(rec, w, int(bool(real)), gap))
    return out


def who_joined(rec, tally):
    """Opener and joiner of different classes, both having just called."""
    out = []
    for x in rec.codas:
        if x.focal is None or (x.focal == 1 and x.disputed):
            continue
        if any(o is not x and o.t <= x.t for o in rec.between(x.t - 1, x.t)):
            continue
        other = 1 - x.focal
        near = [o for o in rec.between(x.t - MS10, x.t + MS10)
                if o is not x and abs(o.t - x.t) < MS10 and o.focal != x.focal]
        window = [o for o in rec.between(x.t + MS10, x.t + 1)
                  if o is not x and o.focal != x.focal]
        if near or any(o.focal is None for o in window):
            tally["tie or unlabelled"] += 1
            continue
        real = [o for o in window if not is_copy(o, x, x.t + 1)
                and not (o.focal == 1 and o.disputed)]
        if not real:
            continue
        if not any(o.focal == other for o in rec.between(x.t - 15, x.t - MS10)):
            tally["joiner silent for 15 s"] += 1
            continue
        out.append(make_case(rec, x, 0.5 if other == 0 else -0.5, joiner=real[0]))
    return out


# ---------------------------------------------------------------- clocks

def pace(prev, median):
    if prev is None or prev > 15:
        return 2
    return 0 if prev <= median else 1


class Clocks:
    def __init__(self, codas, cases, clean=True, use_pace=True):
        self.use_pace, self.median, self.rate = use_pace, {}, {}
        for cls in (0, 1):
            mine = [c for c in codas if c.focal == 1 - cls and (c.clean or not clean)
                    and not c.disputed]
            known = [c.prev for c in mine if c.prev is not None and c.prev <= 15]
            self.median[cls] = statistics.median(known)
            groups = [[], [], []]
            for c in mine:
                groups[pace(c.prev, self.median[cls]) if use_pace else 0].append(c)
            ev, risk = self.table(mine)
            base = [e / r if r > 0 else 0.0 for e, r in zip(ev, risk)]
            for g in range(3):
                e, r = self.table(groups[g])
                h = [(a + 10 * b) / (n + 10) for a, b, n in zip(e, base, r)]
                self.rate[cls, g] = [-math.log(1 - min(x, 0.99)) / BIN for x in h] + [0.0]
        plain = [k for k in cases if k.cue == 0]
        self.newcomer = sum(k.newcomer for k in plain) / sum(k.wait for k in plain)

    @staticmethod
    def table(codas):
        ev, gone, cens = [0] * NBIN, [0] * (NBIN + 1), [0] * NBIN
        for c in codas:
            b = min(int(c.span / BIN), NBIN)
            gone[b] += 1
            if b < NBIN:
                (ev if c.event else cens)[b] += 1
        risk, left = [], len(codas)
        for b in range(NBIN):
            risk.append(left - cens[b] / 2)
            left -= gone[b]
        return ev, risk

    def curve(self, cls, prev, recent):
        """Start rate by time since the last own start, for one voice."""
        return self.rate[cls, pace(prev, self.median[cls]) if self.use_pace else 0]

    def race(self, runners):
        """Chance that a non-wearer starts first, given a start within 15 s."""
        tracks, cuts = [], {0.0, HORIZON}
        for cls, age, prev, recent in runners:
            tracks.append((cls, age, self.curve(cls, prev, recent)))
            b = int(age / BIN) + 1
            while b * BIN - age < HORIZON and b <= NBIN:
                cuts.add(b * BIN - age)
                b += 1
        cuts = sorted(cuts)
        alive, won = 1.0, [0.0, 0.0]
        for lo, hi in zip(cuts, cuts[1:]):
            mid = (lo + hi) / 2
            r = [0.0, self.newcomer]
            for cls, age, rate in tracks:
                r[cls] += rate[min(int((age + mid) / BIN), NBIN)]
            total = r[0] + r[1]
            if total > 0:
                lost = alive * -math.expm1(-total * (hi - lo))
                won[0] += lost * r[0] / total
                won[1] += lost * r[1] / total
                alive -= lost
        return won[1] / (won[0] + won[1])


# ---------------------------------------------------------------- statistics

def logit(p):
    p = min(max(p, 0.01), 0.99)
    return math.log(p / (1 - p))


def expit(x):
    return 1 / (1 + math.exp(-x)) if x > -700 else 0.0


def fit(rows):
    """Newton fit of intercept and slope. rows: (weight, y, cue, offset)."""
    a = b = 0.0
    for _ in range(60):
        ga = gb = haa = hab = hbb = 0.0
        for w, y, x, o in rows:
            p = expit(o + a + b * x)
            r, v = w * (y - p), w * p * (1 - p)
            ga += r
            gb += r * x
            haa += v
            hab += v * x
            hbb += v * x * x
        det = haa * hbb - hab * hab
        if det < 1e-12:
            return a, float("nan")
        da, db = (hbb * ga - hab * gb) / det, (haa * gb - hab * ga) / det
        a += max(-2, min(2, da))
        b += max(-2, min(2, db))
        if abs(da) + abs(db) < 1e-10:
            break
        if abs(b) > 25:
            return a, float("nan")
    return a, b


def quantile(sorted_values, q):
    x = q * (len(sorted_values) - 1)
    i = int(x)
    j = min(i + 1, len(sorted_values) - 1)
    return sorted_values[i] + (x - i) * (sorted_values[j] - sorted_values[i])


def estimate(cases, offset, draws, seed=1223):
    """Slope of the cue with its interval. offset(case, deleted date or None)."""
    rows = {None: [(1, k.y, k.cue, offset(k, None)) for k in cases]}
    slope = fit(rows[None])[1]
    dates = sorted({k.date for k in cases})
    # delete one date, clocks refitted without it
    loo = [fit([(1, k.y, k.cue, offset(k, d)) for k in cases if k.date != d])[1]
           for d in dates]
    n, mean = len(loo), sum(loo) / len(loo)
    se = math.sqrt((n - 1) / n * sum((x - mean) ** 2 for x in loo))
    t2, t1 = T975.get(n - 1, 2.2), T95.get(n - 1, 1.8)
    # recordings redrawn within dates, rows with equal content pooled
    blocks = defaultdict(lambda: defaultdict(list))
    for k in cases:
        blocks[k.date][k.rec].append((k.y, k.cue, round(offset(k, None), 3)))
    rng, boot = random.Random(seed), []
    for _ in range(draws):
        pool = Counter()
        for d in dates:
            recs = sorted(blocks[d])
            for r in rng.choices(recs, k=len(recs)):
                pool.update(blocks[d][r])
        b = fit([(w, *key) for key, w in pool.items()])[1]
        if not math.isnan(b):
            boot.append(b)
    boot.sort()
    lo, hi = quantile(boot, .025), quantile(boot, .975)
    jack = (slope - t2 * se, slope + t2 * se)
    wide = max((lo, hi), jack, key=lambda i: i[1] - i[0])
    return {"slope": slope, "lo": wide[0], "hi": wide[1],
            "low1": min(quantile(boot, .05), slope - t1 * se),
            "boot": (lo, hi), "jack": jack, "loo": dict(zip(dates, loo)),
            "n": len(cases)}


def verdict(raw, beta, rho):
    if not raw["hi"] < 0:
        return "0 nothing to explain"
    if beta["lo"] > 0:
        return "3 wrong way round"
    if beta["hi"] < 0:
        return "2 something is left, " + ("turn rule supported" if rho["hi"] < 0
                                          else "order of joining does not back a turn rule")
    if beta["low1"] > HALF_T36:
        return "1 clocks are enough"
    return "4 undecided"


# ---------------------------------------------------------------- one analysis

class Study:
    """Cases, clocks learnt on other dates, and both tests for one set of views."""

    def __init__(self, codas, clean=True, use_pace=True, one_clock=False):
        if one_clock:
            for c in codas:
                if c.focal == 0:
                    c.voice = "0"
        groups = defaultdict(list)
        for c in codas:
            groups[c.date, c.tag, c.rec].append(c)
        self.recs = [Recording(v) for _, v in sorted(groups.items())]
        self.tally, self.tally2 = Counter(), Counter()
        self.all, self.pairs_all = [], []
        for r in self.recs:
            self.all += anchors(r, self.tally)
            self.pairs_all += who_joined(r, self.tally2)
        self.codas, self.opts = codas, {"clean": clean, "use_pace": use_pace}
        self.dates = sorted({c.date for c in codas})
        self.cache = {}
        for k in self.all + self.pairs_all:
            k.p = self.clocks(k.date).race(k.run)
        self.cases = [k for k in self.all if k.y is not None]
        self.pairs = [k for k in self.pairs_all if k.y is not None]

    def clocks(self, *left_out):
        key = frozenset(left_out)
        if key not in self.cache:
            self.cache[key] = Clocks([c for c in self.codas if c.date not in key],
                                     [k for k in self.all if k.date not in key], **self.opts)
        return self.cache[key]

    def offset(self, k, deleted):
        if deleted is None:
            return logit(k.p)
        if deleted not in k.nested:
            k.nested[deleted] = logit(self.clocks(k.date, deleted).race(k.run))
        return k.nested[deleted]

    def beta(self, draws, keep=lambda k: True):
        return estimate([k for k in self.cases if keep(k)], self.offset, draws)

    def raw(self, draws, keep=lambda k: True):
        return estimate([k for k in self.cases if keep(k)], lambda k, d: 0.0, draws)

    def rho(self, draws):
        return estimate(self.pairs, self.offset, draws)


def spaced(cases):
    """The published T36 sample: anchors at least 5 s apart, sw106a until release."""
    out, last = [], {}
    for k in sorted(cases, key=lambda k: (k.tag, k.t, k.line)):
        if k.t < 6 or (k.tag == "sw106a" and k.t + 6 > 30625):
            continue
        if k.tag not in last or k.t >= last[k.tag] + 5:
            last[k.tag] = k.t
            out.append(k)
    return out


def arm(cases, cue):
    mine = [k for k in cases if k.cue == cue]
    return sum(k.y for k in mine), len(mine), sum(k.p for k in mine)


def show(name, e):
    print(f"{name}: {e['slope']:+.3f}  95% {e['lo']:+.3f} to {e['hi']:+.3f}"
          f"  (recordings {e['boot'][0]:+.3f} to {e['boot'][1]:+.3f}, dates "
          f"{e['jack'][0]:+.3f} to {e['jack'][1]:+.3f}, one-sided low {e['low1']:+.3f})")


def table(cases, names):
    for cue, name in names:
        y, n, p = arm(cases, cue)
        if n:
            print(f"  {name}: other next {y}/{n} = {y / n:.3f}, clocks expect {p:.1f} = {p / n:.3f}")


ARMS = [(1, "companion joined"), (0, "nobody joined")]
SIDES = [(0.5, "companion joined the wearer"), (-0.5, "wearer joined the companion")]


def brier(study):
    """Equal-date error, each date forecast from the others."""
    sums = defaultdict(list)
    for d in study.dates:
        test = [k for k in study.cases if k.date == d]
        train = [k for k in study.cases if k.date != d]
        if not test:
            continue
        rate = sum(k.y for k in train) / len(train)
        by = {c: arm(train, c)[0] / arm(train, c)[1] for c in (0, 1)}
        a, b = fit([(1, k.y, k.cue, study.offset(k, d)) for k in train])
        ways = {"training rate": lambda k: rate,
                "training rate by overlap (T36)": lambda k: by[k.cue],
                "clocks, nothing fitted to outcomes": lambda k: k.p,
                "clocks + intercept + overlap": lambda k: expit(logit(k.p) + a + b * k.cue)}
        for name, f in ways.items():
            sums[name].append(sum((k.y - f(k)) ** 2 for k in test) / len(test))
    return {name: (sum(v) / len(v), v) for name, v in sums.items()}


# ---------------------------------------------------------------- invented whales

SIZES = {"106": (8, 105), "114": (6, 50), "119": (8, 95), "061": (21, 1270),
         "078": (8, 182), "085": (27, 427), "090": (23, 333), "091": (11, 128),
         "097": (3, 44), "100": (7, 173), "103": (14, 134), "115": (2, 45), "134": (5, 42)}


def invent(seed, held_back, joining=0.0, steady=False):
    """Independent callers. A joiner's next start has its rate times held_back.
    joining: chance that another whale, 1.5 s or more after its own last start,
    moves its next start to within a second of this one.
    steady: each voice keeps its own pace (log SD 0.25 between voices, 0.12 within)."""
    rng, normal, out, line = random.Random(seed), statistics.NormalDist(), [], 1
    for date, (nrec, ncoda) in SIZES.items():
        for r in range(nrec):
            others = rng.choices([1, 2, 3], [.5, .35, .15])[0]
            due = {v: rng.uniform(0, 8) for v in range(others + 1)}
            own = {v: 4.3 * math.exp(rng.gauss(0, .25)) if steady else 4.3 for v in due}
            last = {}
            for _ in range(max(3, round(ncoda / nrec))):
                v = min(due, key=due.get)
                t = due[v]
                joined = any(u != v and t - s <= 1 for u, s in last.items())
                u = rng.random() ** (1 / (held_back if joined else 1))
                z = normal.inv_cdf(min(max(1 - u, 1e-12), 1 - 1e-12))
                gap = own[v] * math.exp((0.12 if steady else 0.35) * z)
                if rng.random() < 1 / 8:
                    gap += rng.expovariate(1 / 30)
                last[v], due[v] = t, t + gap
                for o in due:
                    if joining and o != v and due[o] > t + 1 and t - last.get(o, -9) >= 1.5 \
                            and rng.random() < joining:
                        due[o] = t + rng.uniform(.02, 1)
                line += 1
                start = D(f"{t + 10000 * r:.4f}")
                clicks = [start]
                for _ in range(4):
                    clicks.append(clicks[-1] + D(f"{rng.uniform(.1, .3):.4f}"))
                out.append(Coda(line, date, "sw" + date, f"r{r}", int(v == 0),
                                "W" if v == 0 else f"0:{v}", start, clicks))
    return out


def rotation_p(cases, rng, turns=199):
    """T36's null: slide the overlap labels round within each tag."""
    tags = defaultdict(list)
    for k in cases:
        tags[k.tag].append(k)
    n1 = sum(k.cue for k in cases)

    def hits(shift):
        return sum(k.y * ks[(i + shift[tag]) % len(ks)].cue
                   for tag, ks in tags.items() for i, k in enumerate(ks))
    real = hits({tag: 0 for tag in tags})
    # with fixed margins the odds ratio is monotone in the number of joint hits
    as_low = sum(hits({tag: rng.randrange(len(ks)) for tag, ks in tags.items()}) <= real
                 for _ in range(turns))
    return (1 + as_low) / (1 + turns), n1


def one_world(job):
    seed, held_back, joining, draws = job
    s = Study(invent(seed, held_back, joining))
    raw, beta, rho = s.raw(draws), s.beta(draws), s.rho(draws)
    p, n1 = rotation_p(spaced(s.cases), random.Random(seed))
    return raw["slope"], beta["slope"], rho["slope"], p, n1, verdict(raw, beta, rho), \
        beta["lo"] <= 0 <= beta["hi"], rho["hi"] < 0


def censor(on):
    global CENSOR
    CENSOR = on


def synthetic(sets, draws):
    with multiprocessing.Pool(initializer=censor, initargs=(CENSOR,)) as pool:
        for name, held, joining in (
                ("independent clocks", 1.0, 0), ("joiner held back, rate x 0.35", .35, 0),
                ("joiner held back, rate x 0.59", .59, 0),
                ("clocks plus a taste for joint starts", 1.0, .15),
                ("the same, joiner held back, rate x 0.35", .35, .15)):
            res = pool.map(one_world, [(7000 + i, held, joining, draws) for i in range(sets)])
            med = [statistics.median(r[j] for r in res) for j in range(3)]
            print(f"\n{name}, {sets} data sets")
            print(f"  median raw {med[0]:+.2f}, beta {med[1]:+.2f}, rho {med[2]:+.2f}; "
                  f"median joined cases in the spaced sample {statistics.median(r[4] for r in res)}")
            print(f"  T36's rotation test gives p <= .05 in {sum(r[3] <= .05 for r in res)}, "
                  f"p <= .005 in {sum(r[3] <= .005 for r in res)}")
            print(f"  beta interval holds 0 in {sum(r[6] for r in res)}; rho below 0 in {sum(r[7] for r in res)}")
            for v, n in sorted(Counter(r[5] for r in res).items()):
                print(f"  verdict {v}: {n}")


# ---------------------------------------------------------------- real recordings

def report(root, draws, cases_out):
    codas, skipped = read_s19a(root)
    mark_disputed(codas)
    first = [c for c in codas if c.tag in FIRST]
    s = Study(first)
    print(f"S19A first views: {len(first)} valid codas, {sum(skipped[t] for t in FIRST)} invalid, "
          f"{len(s.recs)} recordings, 13 dates")
    print("Wearer codas dropped:", dict(s.tally))
    print(f"Anchors {len(s.all)}, with a next start within 15 s {len(s.cases)}")

    print("\nThe published T36 sample")
    exact = spaced(s.all)
    for label, tags in (("development", DEV), ("later", set(FIRST) - DEV)):
        part = [k for k in exact if k.tag in tags]
        known = [k for k in part if k.y is not None]
        print(f" {label}: {len(part)} anchors, {len(known)} with a next start")
        table(known, ARMS)

    print("\nTest 1. Main sample")
    table(s.cases, ARMS)
    raw, beta = s.raw(draws), s.beta(draws)
    show("raw log odds ratio", raw)
    show("beta, beyond the clocks", beta)
    print("  beta without one date:", " ".join(f"{d} {b:+.2f}" for d, b in beta["loo"].items()))

    print("\nTest 2. Who joined whom")
    print("  dropped:", dict(s.tally2), "no next start:", len(s.pairs_all) - len(s.pairs))
    table(s.pairs, SIDES)
    raw2, rho = estimate(s.pairs, lambda k, d: 0.0, draws), s.rho(draws)
    show("raw", raw2)
    show("rho, beyond the clocks", rho)
    print("\nVERDICT:", verdict(raw, beta, rho))

    print("\nBy date: joined, clocks | not joined, clocks | wearer joined, clocks")
    for d in s.dates:
        cells = []
        for cs, cue in ((s.cases, 1), (s.cases, 0), (s.pairs, -.5)):
            y, n, p = arm([k for k in cs if k.date == d], cue)
            cells.append(f"{y}/{n} {p:.1f}")
        print(f"  {d}  " + " | ".join(cells))

    print("\nForecast error (Brier, dates equal)")
    scores = brier(s)
    for name, (mean, by) in scores.items():
        print(f"  {name}: {mean:.4f}")
    clock, cue = scores["clocks, nothing fitted to outcomes"][1], scores["training rate by overlap (T36)"][1]
    print(f"  clocks beat the overlap rate on {sum(a < b for a, b in zip(clock, cue))} of {len(clock)} dates")

    print("\nTime since the companion's last start, at the forecast")
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 7), (7, 16)):
        mine = [k for k in s.cases if lo <= min((a for c, a, *_ in k.run if c == 1), default=99) < hi]
        if mine:
            print(f"  {lo}-{hi} s: {sum(k.y for k in mine)}/{len(mine)} = "
                  f"{sum(k.y for k in mine) / len(mine):.3f}, clocks {sum(k.p for k in mine) / len(mine):.3f}")

    print("\nNamed checks")
    ids = {(k.tag, k.line) for k in exact}
    show(" exact T36 sample", s.beta(draws, lambda k: (k.tag, k.line) in ids))
    show(" clocks without pace", Study(first, use_pace=False).beta(draws))
    show(" one non-wearer voice", s.beta(draws, lambda k: sum(c for c, *_ in k.run) == 1))
    show(" without 2 March 2015", s.beta(draws, lambda k: k.date != "061"))
    show(" pulse intervals differ", s.beta(draws, lambda k: not k.cue or
                                           (k.ipi_gap is not None and k.ipi_gap >= .15)))
    show(" clocks that see overlaps", Study(first, clean=False).beta(draws))
    slope = free_slope(s.cases)
    print(f" free slope: logit(p) x {slope[1]:.3f}, beta {slope[2]:+.3f}")
    show(" second tag views", Study([c for c in codas if c.tag in SECOND]).beta(draws))
    pooled = Study(first, one_clock=True)
    show(" non-wearers on one clock", pooled.beta(draws))

    may(root, pooled, draws)
    if cases_out:
        write_cases(cases_out, s)


def free_slope(cases):
    """Newton fit of intercept, slope of logit(p) and cue."""
    b = [0.0, 1.0, 0.0]
    for _ in range(50):
        g, h = [0.0] * 3, [[0.0] * 3 for _ in range(3)]
        for k in cases:
            x = (1.0, logit(k.p), k.cue)
            p = expit(sum(u * v for u, v in zip(b, x)))
            for i in range(3):
                g[i] += (k.y - p) * x[i]
                for j in range(3):
                    h[i][j] += p * (1 - p) * x[i] * x[j]
        for i in range(3):
            for r in range(i + 1, 3):
                f = h[r][i] / h[i][i]
                h[r] = [u - f * v for u, v in zip(h[r], h[i])]
                g[r] -= f * g[i]
        step = [0.0] * 3
        for i in (2, 1, 0):
            step[i] = (g[i] - sum(h[i][j] * step[j] for j in range(i + 1, 3))) / h[i][i]
        b = [u + v for u, v in zip(b, step)]
    return b


def may(root, pooled, draws):
    print("\nMay 2018 (S04), clocks from S19A, non-wearers on one clock")
    codas = read_s04(root)
    groups = defaultdict(list)
    for c in codas:
        groups[c.rec].append(c)
    clocks, tally, cases, pairs = pooled.clocks(), Counter(), [], []
    for _, v in sorted(groups.items()):
        r = Recording(v)
        cases += anchors(r, tally)
        pairs += who_joined(r, Counter())
    for k in cases + pairs:
        k.p = clocks.race(k.run)
    cases, pairs = [k for k in cases if k.y is not None], [k for k in pairs if k.y is not None]
    print(f"  {len(codas)} valid codas, dropped {dict(tally)}, {len(cases)} anchors with a next start")
    table(cases, ARMS)
    table(pairs, SIDES)
    if sum(k.cue for k in cases) < 15:
        print("  fewer than 15 joined: counts only")
        return
    for name, cs in (("beta", cases), ("rho", pairs)):
        print(f"  {name} {fit([(1, k.y, k.cue, logit(k.p)) for k in cs])[1]:+.3f}, "
              f"raw {fit([(1, k.y, k.cue, 0.0) for k in cs])[1]:+.3f}, "
              + ", ".join(f"{d} {fit([(1, k.y, k.cue, logit(k.p)) for k in cs if k.date == d])[1]:+.2f}"
                          for d in sorted({k.date for k in cs})))


def write_cases(path, s):
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["test", "tag", "line", "cue", "other_next", "p_clocks"])
        for test, cs in ((1, s.cases), (2, s.pairs)):
            for k in cs:
                out.writerow([test, k.tag, k.line, k.cue, k.y, f"{k.p:.9f}"])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", type=Path)
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--sets", type=int, default=200)
    ap.add_argument("--draws", type=int)
    ap.add_argument("--cases", type=Path)
    ap.add_argument("--censor", action="store_true", help="Note 6")
    a = ap.parse_args()
    censor(a.censor)
    if a.synthetic:
        synthetic(a.sets, a.draws or 200)
    elif a.root:
        report(a.root, a.draws or 2000, a.cases)
    else:
        ap.error("give the input directory or --synthetic")
