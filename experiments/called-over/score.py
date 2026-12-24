"""Does a whale end its coda where its rhythm says, when another whale starts calling over it? (plan.md)

python -I experiments/called-over/score.py DIR --counts     cases only, nothing about how entered codas end
python -I experiments/called-over/score.py DIR --worlds N   made-up worlds: false alarms and planted reactions
python -I experiments/called-over/score.py DIR --score      the planned test, once
DIR as in experiments/README.md. Needs xlrd==2.0.2. No labels of who called are used.
"""
import argparse, bisect, collections, csv, hashlib, math, multiprocessing as mp, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RT, TOL, NEAR, NEED = 0.15, 0.15, 5, 3       # s to react; log size of a gap; controls; fewest controls
SURE = 0.8                                   # share of controls that must agree for an expected end
MAIN, PROGRAM = ("tags 2014-16", "tags May 2018", "remote 2022-23"), "birth 2023"
# one tag for each of the 14 days, the one with most codas listed
TAGS = "sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw103a sw106a sw114b sw115b sw119a sw133b sw134a".split()
# remote files with neighbouring numbers may be one day
DAYS = ((27, 27), (37, 38), (70, 70), (86, 86), (93, 93), (104, 109), (116, 116), (131, 131), (157, 157), (163, 164),
        (181, 184), (190, 192), (203, 205), (213, 213), (221, 225), (232, 232), (239, 239))


# ---------- reading ----------
def hashes():
    out = {}
    for name in ("inputs.sha256", "paired-opening.sha256", "prolong.sha256"):
        for line in open(os.path.join(HERE, "..", name)):
            if line.strip():
                h, p = line.split()
                out[p.lstrip("*")] = h
    return out


def checked(root, rel, known):
    path = os.path.join(root, rel)
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != known[rel]:
        sys.exit("unexpected input: " + rel)
    return path


def series(first, gaps):
    t = [float(first)]
    for g in gaps:
        if not g or not float(g) > 0:      # empty, zero or "nan"
            break
        t.append(t[-1] + float(g))
    return t


def load(root):
    """{collection: {group: [recording, ...]}}, a recording being a list of (click times, end known)."""
    import xlrd
    known, out = hashes(), {c: collections.defaultdict(list) for c in MAIN + (PROGRAM,)}
    rel, tag = "S19A/dswp-2014-2016-retagged-maor-2025.csv", collections.defaultdict(list)
    for r in csv.DictReader(open(checked(root, rel, known), encoding="utf-8-sig")):
        t = series(r["TsTo"], [r["ICI%d" % i] for i in range(1, 41)])
        tag[r["Tag"]].append((t, len(t) == int(float(r["nClicks"]))))
    for t in TAGS:
        out[MAIN[0]][t].append(tag[t])
    for rel in sorted(known):
        stem = os.path.basename(rel)[:-4]
        if rel.endswith(".xls") and rel.startswith(("S04/", "Remote/")):
            sh = xlrd.open_workbook(checked(root, rel, known)).sheet_by_index(0)
            skip, off = (1, 4) if rel.startswith("S04/") else (0, 0)
            rows = [sorted(float(x) for x in sh.row_values(j)[off:] if x != "") for j in range(skip, sh.nrows)]
            rows = [(r, True) for r in rows if r]
            if skip:
                out[MAIN[1]][stem[:5]].append(rows)
            else:
                n = int(re.match(r"CETI\d\d-(\d+)", stem)[1])
                out[MAIN[2]]["%d-%d" % next(d for d in DAYS if d[0] <= n <= d[1])].append(rows)
    rec = collections.defaultdict(list)
    for r in csv.reader(open(checked(root, "S05/Haifa_annotations.csv", known), encoding="utf-8-sig")):
        if r[0] != "Recording":
            rec[r[0]].append((series(r[3], r[4:]), True))
    for k, v in rec.items():
        out[PROGRAM][k].append(v)
    return out


# ---------- screens ----------
def echo(a, b, tol):
    """One coda listed twice: at one lag, all clicks of the shorter but one (at least three) meet clicks of the other."""
    if len(a) > len(b):
        a, b = b, a
    need = max(3, len(a) - 1)
    for x in a[:2]:
        for y in b:
            lag, hit = y - x, 0
            for z in a:
                i = bisect.bisect_left(b, z + lag - tol)
                hit += i < len(b) and b[i] <= z + lag + tol
            if hit >= need:
                return True
    return False


def clean(codas, tol=.003):
    """Drop the later of two codas starting within 2 s if they share a click (1 ms) or one is an echo of the other."""
    out = []
    for c in sorted(codas):
        for d in reversed(out):
            if c[0][0] - d[0][0] > 2:
                out.append(c)
                break
            if any(abs(x - y) <= .001 for x in c[0] for y in d[0]) or echo(c[0], d[0], tol):
                break
        else:
            out.append(c)
    return out


# ---------- cases ----------
class Coda:
    """rec, start, log gaps, clicks n, delay of the first other coda that starts inside it (or None)"""
    __slots__ = "rec t g n enter rel".split()

    def __init__(self, rec, times, enter):
        self.rec, self.t, self.n, self.enter = rec, times[0], len(times), enter
        self.rel = [x - times[0] for x in times]
        self.g = [math.log(y - x) for x, y in zip(times, times[1:])]


def codas(recs, rt=RT, joined=False, screen=True):
    """Codas that begin in the clear: no other coda sounds from rt before to rt after their first click.
    joined=True gives instead those that begin while another is running (first click rt or more after its first)."""
    out = []
    for i, raw in enumerate(recs):
        cs = clean([c for c in raw if len(c[0]) >= 2]) if screen else sorted(c for c in raw if len(c[0]) >= 2)
        for j, (a, whole) in enumerate(cs):
            if not whole or len(a) < 3:
                continue
            near = [b for b, _ in cs[max(0, j - 15):j] + cs[j + 1:j + 15]]
            over = [b for b in near if b[-1] >= a[0] - rt and b[0] <= a[0] + rt]
            if joined:
                if len(over) and all(b[0] <= a[0] - rt for b in over) and any(b[-1] >= a[0] + rt for b in over):
                    out.append(Coda(i, a, -1.0))
                continue
            if over:
                continue
            starts = [b[0] - a[0] for b in near if a[0] < b[0] <= a[-1]]
            out.append(Coda(i, a, min(starts) if starts else None))
    return out


class Group:
    """All clear codas of one day. Controls of a coda at click k: clear codas that nobody has entered by click k,
    all gaps so far within tol (log), nearest in time, same recording first."""

    def __init__(self, cs, tol=TOL, near=NEAR, rt=RT):
        self.cs, self.tol, self.near, self.rt, self.memo = cs, tol, near, rt, {}
        self.pool = collections.defaultdict(list)
        for c in cs:
            for k in range(3, c.n + 1):
                if c.enter is None or c.enter > c.rel[k - 1]:
                    self.pool[k, math.floor(c.g[0] / tol)].append(c)      # by first gap, only to search faster

    def controls(self, a, k):
        key = (id(a), k)
        if key not in self.memo:
            box, hit = math.floor(a.g[0] / self.tol), []
            for c in (c for b in (box - 1, box, box + 1) for c in self.pool.get((k, b), ())):
                for i in range(k - 2, -1, -1):
                    if abs(a.g[i] - c.g[i]) > self.tol:
                        break
                else:
                    if c is not a:
                        hit.append(c)
            hit.sort(key=lambda c: (c.rec != a.rec, abs(c.t - a.t)))
            self.memo[key] = hit[:self.near]
        return self.memo[key]

    def first(self, a, delay):
        """First click, third or later, that comes rt or more after the entry."""
        return next((k for k in range(3, a.n + 1) if a.rel[k - 1] >= delay + self.rt), None)

    def walk(self, a, k0):
        """From click k0: +1 ended early, -1 ran on, 0 as expected, None if no click could be judged. And sum of O - E.
        A click is judged if there are NEED controls and at least SURE of them agree."""
        judged, oe = False, 0.0
        for k in range(k0, a.n + 1):
            c = self.controls(a, k)
            if len(c) < NEED:
                continue
            p, stop = sum(x.n == k for x in c) / len(c), a.n == k
            oe += stop - p
            if p >= SURE:
                return (0 if stop else -1), oe
            if p <= 1 - SURE + 1e-9:          # 1 - 0.8 is a hair below 0.2: found by recount.py after the score
                judged = True
                if stop:
                    return 1, oe
        return (0 if judged else None), oe

    def case(self, a, delay):
        """(k0, own walk, mean walk of its controls) or None if it cannot be compared."""
        k0 = self.first(a, delay)
        if k0 is None:
            return None
        base = self.controls(a, k0)
        if len(base) < NEED:
            return None
        own, oe = self.walk(a, k0)
        ref = [w for w, _ in (self.walk(c, k0) for c in base) if w is not None]
        if own is None or not ref:
            return None
        return (own == 1, own == -1, sum(w == 1 for w in ref) / len(ref), sum(w == -1 for w in ref) / len(ref), oe)


def tally(group, entered):
    """Sums for one group: cases, early, expected early, ran on, expected, O - E; and how many could not be compared."""
    s = [0, 0, 0.0, 0, 0.0, 0.0, 0]
    for a, d in entered:
        r = group.case(a, d)
        if r is None:
            s[6] += 1
            continue
        s[0] += 1
        s[1] += r[0]
        s[2] += r[2]
        s[3] += r[1]
        s[4] += r[3]
        s[5] += r[4]
    return s


def reactable(group):
    return [(c, c.enter) for c in group.cs if c.enter is not None and group.first(c, c.enter)]


# ---------- summary ----------
def add(rows):
    return [sum(x) for x in zip(*rows)] if rows else [0] * 7


def effect(s):
    """Percent of entered codas that ended early / ran on, beyond the matched codas, and O - E in percent."""
    n = max(s[0], 1)
    return [100 * (s[1] - s[2]) / n, 100 * (s[3] - s[4]) / n, 100 * s[5] / n]


def ranges(rows, draws=2000, seed=1, level=.975):
    """Range from redrawing whole groups. 97.5% each, because two directions are asked."""
    rng, boot = random.Random(seed), []
    for _ in range(draws):
        boot.append(effect(add([rows[rng.randrange(len(rows))] for _ in rows])))
    lo, hi = (1 - level) / 2, (1 + level) / 2
    return [(q[int(lo * draws)], q[min(draws - 1, int(hi * draws))]) for q in (sorted(b[i] for b in boot) for i in range(3))]


BAR = 5.0     # percent of entered codas


def verdict(rows):
    e, r = effect(add(rows)), ranges(rows)
    if any(r[i][0] > 0 and e[i] >= BAR / 2 for i in (0, 1)):
        return "yes"
    return "no" if r[0][1] < BAR and r[1][1] < BAR else "undecided"


# ---------- made-up worlds ----------
def swap(rng, recs, kind, q):
    """Nobody reacts: every entered coda takes over the clicks of a clear coda near it in time that lasted at least
    to the entry, and that coda is removed from its own place. Days, busy minutes, rhythms and entry times stay real.
    How the real entered codas end is thrown away. Then a share q reacts, or loses or gains a click by mistake."""
    recs = [[list(c[0]) for c in r] for r in recs]
    cs = codas([[(c, True) for c in r] for r in recs], screen=False)
    where = {(i, c[0]): j for i, r in enumerate(recs) for j, c in enumerate(r)}
    clear, gone = [c for c in cs if c.enter is None], set()
    for a in (c for c in cs if c.enter is not None):
        near = sorted((c for c in clear if (c.rec, c.t) not in gone and c.rel[-1] >= a.enter),
                      key=lambda c: (c.rec != a.rec, abs(c.t - a.t)))[:10]
        if not near:
            gone.add((a.rec, a.t))
            continue
        c = rng.choice(near)
        gone.add((c.rec, c.t))
        rel = list(c.rel)
        late = next((k for k in range(3, len(rel) + 1) if rel[k - 1] >= a.enter + RT), None)
        if late and rng.random() < q:
            if kind == "longer" or kind == "both" and rng.random() < .5:
                rel.append(rel[-1] + (rel[-1] - rel[-2]) * rng.uniform(.8, 1.25))
            elif kind in ("shorter", "both") and len(rel) > late:      # it stops at a click after it could react
                rel = rel[:rng.randrange(late, len(rel))]
            elif kind == "marker":                                     # the next click of the other coda is listed as its own
                other = next(b for b in recs[a.rec] if abs(b[0] - a.t - a.enter) < 1e-9)
                gap = rel[-1] - rel[-2]
                x = next((x for x in other if .7 * gap <= x - a.t - rel[-1] <= 1.5 * gap), None)
                if x and len(other) > 2:
                    other.remove(x)
                    rel.append(x - a.t)
        recs[a.rec][where[a.rec, a.t]] = [a.t + x for x in rel]
    return [[(c, True) for j, c in enumerate(r) if (i, c[0]) not in gone or where.get((i, c[0])) != j] for i, r in enumerate(recs)]


TYPES = [(.35, .35, .17, .17), (.2, .2, .2, .2), (.3, .3, .3, .3), (.25, .25, .25), (.33, .15, .15), (.18,) * 5, (.14,) * 6,
         (.35, .2, .2, .2), (.12,) * 7, (.1, .1, .1, .12, .15, .2, .25), (.4, .15, .15, .15, .15)]


def invent(rng, total, state):
    """Whales made up from nothing, none of which reacts. Each has its own two to four rhythms, keeps to one for a while,
    has its own pace and never overlaps itself. In lively spells (half of the time) all call three times as often.
    state is how much likelier an extra click is in a lively spell, whether or not anybody enters.
    Other whales come in more often on some rhythms than on others. Codas go unlisted, overlapped ones more often."""
    whales = [dict(types=rng.sample(TYPES, rng.randint(2, 4)), pace=rng.uniform(.9, 1.1), now=0, free=0.0)
              for _ in range(rng.randint(2, 5))]
    like, out, t = {x: rng.uniform(.05, .6) for x in TYPES}, [], 0.0

    def call(w, at, lively):
        if rng.random() < .15:
            w["now"] = rng.randrange(len(w["types"]))
        kind, pace, c = w["types"][w["now"] % len(w["types"])], w["pace"] * math.exp(rng.gauss(0, .04)), [at]
        for g in kind:
            c.append(c[-1] + g * pace * math.exp(rng.gauss(0, .03)))
        while rng.random() < (.02 * state if lively else .02):
            c.append(c[-1] + (c[-1] - c[-2]) * rng.uniform(.8, 1.25))
        w["free"] = c[-1] + rng.uniform(1.5, 3)
        out.append(c)
        return kind, c

    while len(out) < total:
        lively = int(t / 180) % 2 == 0
        t += rng.expovariate(.5 if lively else .17)
        free = [w for w in whales if w["free"] < t]
        if not free:
            continue
        w = rng.choice(free)
        kind, c = call(w, t, lively)
        for v in whales:
            if v is not w and v["free"] < t and rng.random() < like[kind] * (1.5 if lively else .7):
                call(v, t + rng.expovariate(3), lively)
    out.sort()
    keep = [c for i, c in enumerate(out)
            if rng.random() > (.15 if any(d is not c and d[0] < c[-1] and d[-1] > c[0] for d in out[max(0, i - 6):i + 6]) else .05)]
    return [[(c, True) for c in keep]]


def mirror(recs):
    return [[([-x for x in reversed(c[0])], c[1]) for c in r] for r in recs]


def world(args):
    seed, kind, q = args
    rng, res = random.Random(f"{seed}{kind}{q}"), {}
    for name, groups in CTX.items():
        res[name] = []
        for recs in groups:
            new = invent(rng, sum(map(len, recs)), q) if kind == "invented" else swap(rng, recs, kind, q)
            row = []
            for r in (new, mirror(new)):
                g = Group(codas(r, screen=False))
                row.append(tally(g, reactable(g)))
            res[name].append(row)
    out = []
    for rows in ([r for c in MAIN for r in res[c]], res[PROGRAM]):
        out.append((verdict([r[0] for r in rows]), effect(add([r[0] for r in rows])), effect(add([r[1] for r in rows]))))
    return out


CTX = {}


def show(name, rows):
    s = add(rows)
    e, r = effect(s), ranges(rows)
    n = max(s[0], 1)
    print("%-26s %5d %5d   early %5.1f%% vs %5.1f%% = %+5.1f (%+.1f to %+.1f)   ran on %5.1f%% vs %5.1f%% = %+5.1f (%+.1f to %+.1f)"
          "   O-E %+5.1f (%+.1f to %+.1f)" % ((name, s[0], s[6], 100 * s[1] / n, 100 * s[2] / n, e[0]) + r[0]
                                              + (100 * s[3] / n, 100 * s[4] / n, e[1]) + r[1] + (e[2],) + r[2]), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--counts", action="store_true")
    ap.add_argument("--worlds", type=int)
    ap.add_argument("--only", help="one kind of world")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    data = load(a.root)
    base = {c: [codas(r) for r in g.values()] for c, g in data.items()}
    if a.counts:
        for c, groups in base.items():
            gs = [Group(x) for x in groups]
            ent = [reactable(g) for g in gs]
            m = sum(len(g.controls(x, g.first(x, d))) >= NEED for g, e in zip(gs, ent) for x, d in e)
            print("%-15s groups %2d, codas %4d, begun in the clear %4d, entered %4d, time to react %4d, matched %4d in %d groups"
                  % (c, len(gs), sum(len(r) for g in data[c].values() for r in g), sum(len(x) for x in groups),
                     sum(y.enter is not None for x in groups for y in x), sum(map(len, ent)), m,
                     sum(any(len(g.controls(x, g.first(x, d))) >= NEED for x, d in e) for g, e in zip(gs, ent))))
    if a.worlds:
        CTX.update({c: [[clean([x for x in r if len(x[0]) >= 2]) for r in recs] for recs in g.values()] for c, g in data.items()})
        plans = [("none", 0), ("longer", .05), ("longer", .1), ("shorter", .05), ("shorter", .1), ("both", .1),
                 ("marker", .1), ("invented", 1), ("invented", 4)]
        with mp.get_context("fork").Pool(a.procs) as pool:
            for kind, q in plans:
                if a.only and kind != a.only:
                    continue
                res = pool.map(world, [(k, kind, q) for k in range(a.worlds)], 2)
                for i, name in ((0, "three together"), (1, "birth")):
                    v = collections.Counter(r[i][0] for r in res)
                    mean = [sum(r[i][j][m] for r in res) / len(res) for j in (1, 2) for m in range(3)]
                    print("%-8s %4g  %-14s yes %3d no %3d undecided %3d of %d   early %+.1f ran on %+.1f O-E %+.1f   "
                          "backwards: %+.1f %+.1f %+.1f" % (kind, q, name, v["yes"], v["no"], v["undecided"], len(res), *mean),
                          flush=True)
    if a.score:
        def rows_of(pick=lambda x: x, joined=False, **kw):
            out = {}
            for c, g in data.items():
                out[c] = []
                for recs in g.values():
                    grp = Group(codas(pick(recs), kw.get("rt", RT)), kw.get("tol", TOL), kw.get("near", NEAR), kw.get("rt", RT))
                    ent = [(x, -RT) for x in codas(pick(recs), joined=True)] if joined else reactable(grp)
                    out[c].append(tally(grp, ent))
            return out

        def three(rows):
            return [r for c in MAIN for r in rows[c]]

        rows = rows_of()
        print("PLANNED")
        for c in rows:
            show(c, rows[c])
        show("three together", three(rows))
        print("verdict, three together:", verdict(three(rows)), "| birth:", verdict(rows[PROGRAM]))
        print("REPORTED WITH IT, no verdict")
        for name, kw in (("backwards in time", dict(pick=mirror)), ("began over another", dict(joined=True)),
                         ("react in 0 s", dict(rt=0.0)), ("react in 0.3 s", dict(rt=.3)), ("gaps within 10%", dict(tol=.1)),
                         ("gaps within 20%", dict(tol=.2)), ("10 controls", dict(near=10))):
            r = rows_of(**kw)
            show(name + ", three", three(r))
            show(name + ", birth", r[PROGRAM])
        show("without sw061b", [r for t, r in zip(TAGS, rows[MAIN[0]]) if t != "sw061b"] + rows[MAIN[1]] + rows[MAIN[2]])
        print("BY DAY: cases, not comparable, early, expected, ran on, expected, O - E")
        for c in rows:
            for g, r in zip(data[c], rows[c]):
                print("  %-15s %-12s %4d %4d %4d %6.1f %4d %6.1f %+6.1f" % (c, g, r[0], r[6], r[1], r[2], r[3], r[4], r[5]))


if __name__ == "__main__":
    main()
