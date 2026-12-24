"""Are rare Pacific coda types common types with one click missed or added? See rare-types-plan.md.

  python -s -E rare_types.py pacific_coda_data.csv --count
  python -s -E rare_types.py pacific_coda_data.csv --supply              rows that errors at a given rate can make, added after the plan; other error models, added after the review
  python -s -E rare_types.py pacific_coda_data.csv --control [processes] [date|clan]   planted worlds only, no real fit is printed
  python -s -E rare_types.py pacific_coda_data.csv --score [processes] [date|clan]   a rare coda is compared with codas of its date (default) or of its clan

Needs NumPy and SciPy. merge(), extra_inner(), the 10% tolerance and the 5% limit come unchanged from missed_click_slope.py (T-1554).
"""
import collections
import concurrent.futures
import csv
import hashlib
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.spatial import cKDTree

from missed_click_slope import LIMIT, SHA, TOLERANCE, extra_inner, merge

RARE = .05
WORLDS, FEW, PLANTED = 2000, 400, 100  # FEW for the common types run as a control
SHARES = np.round(np.arange(0, 1.01, .1), 1)
LOW, HIGH = np.log(1 - TOLERANCE), np.log(1 + TOLERANCE)
SHIFT, RADIUS = (LOW + HIGH) / 2, (HIGH - LOW) / 2  # |b/a - 1| <= 10% as a box in ln(b/a)
APART = 100  # one unit of date in the search tree, far beyond any ln gap


def load(path):
    if hashlib.sha256(open(path, "rb").read()).hexdigest() != SHA[1]:
        sys.exit("different version of pacific_coda_data.csv")
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            n = int(r["nclicks"])
            if 3 <= n <= 10:
                g = np.array([float(r[f"ICI{i}"]) for i in range(1, n)])
                t = r["coda_type"]
                ok = t.startswith(str(n)) and (g > 0).all()  # a type of another count, or a zero gap, is left untyped
                rows.append((r["clan_name"], (r["date"], r["grpvar"]), t if ok else None, g))
    return rows


class Table:
    def __init__(self, rows, within="date"):
        self.rows = rows
        self.dates = {d: i for i, d in enumerate(sorted({r[1] for r in rows}))}
        self.date = np.array([self.dates[r[1]] for r in rows])
        self.clan = np.array([r[0] for r in rows])
        self.key = self.date if within == "date" else np.unique(self.clan, return_inverse=True)[1]
        self.count = np.array([len(r[3]) + 1 for r in rows])
        self.type = np.array([r[2] or "" for r in rows])
        size = collections.Counter(self.count.tolist())
        self.n = {t: int(self.count[self.type == t][0]) for t in sorted(set(self.type) - {""})}
        self.share = {t: (self.type == t).sum() / size[n] for t, n in self.n.items()}
        self.common = [t for t in self.n if self.share[t] >= RARE]
        self.rare = [t for t in self.n if 4 <= self.n[t] <= 9 and self.share[t] < RARE]
        self.index = {t: np.flatnonzero(self.type == t) for t in self.n}
        self.gaps = {t: np.array([rows[i][3] for i in self.index[t]]) for t in self.n}
        self.trees = {}

    def tree(self, t, click=None):
        """All codas of a type, with click number `click` (from 0) taken out, date or clan as first coordinate."""
        if (t, click) not in self.trees:
            self.trees[t, click] = cKDTree(place(self.key[self.index[t]], drop(self.gaps[t], click)))
        return self.trees[t, click]


def drop(g, click):
    """Gap rows of codas after click number `click` was missed."""
    if click is None:
        return g
    if click == 0:
        return g[:, 1:]
    if click == g.shape[1]:
        return g[:, :-1]
    return np.array([merge(x, click - 1) for x in g])


def place(key, g, shift=0):
    return np.c_[key * float(APART), np.log(g) + shift]


def search(tab, target, key, g, source=None, kinds=("missed", "added")):
    """{(kind, parent, click): which codas g equal, within 10% on every gap, a coda of the common type `parent` of their own
    date or clan with that click missed (or the reverse: equal it once their own click is left out)}. `source` is the row a planted
    coda was made from: it no longer stands in the table, so it cannot be its own match."""
    n, out = g.shape[1] + 1, {}
    for kind in kinds:
        m = n + 1 if kind == "missed" else n - 1
        for p in tab.common:
            if tab.n[p] != m or p == target:
                continue
            for click in range(max(n, m)):
                if kind == "missed":
                    tree, q = tab.tree(p, click), place(key, g, SHIFT)
                else:
                    tree, q = tab.tree(p), place(key, drop(g, click), -SHIFT)
                r = RADIUS + 1e-9
                if source is None:
                    out[kind, p, click] = np.isfinite(tree.query(q, p=np.inf, distance_upper_bound=r)[0])
                else:
                    k = tree.query_ball_point(q, r, p=np.inf, return_length=True)
                    own = np.array([s >= 0 and tab.type[s] == p for s in source])
                    if own.any():
                        at = np.searchsorted(tab.index[p], source[own])
                        k[own] -= np.abs(tree.data[at] - q[own]).max(1) <= r
                    out[kind, p, click] = k > 0
    return out


def summary(hits):
    """{kind: (share matched by the best parent and click, that parent and click, share matched by any)}"""
    out = {}
    for kind in ("missed", "added"):
        h = {k: v for k, v in hits.items() if k[0] == kind}
        if h:
            best = max(h, key=lambda k: h[k].mean())
            out[kind] = h[best].mean(), best[1:], np.any(list(h.values()), 0).mean()
    return out


# --- worlds

def ratios(g):
    x = np.log(g)
    return x - x.mean(-1, keepdims=True)


def independent(tab, t, rng):
    """The codas of a type moved to a rhythm of its own: a random point in the cloud of the other types of its count.
    Each coda keeps its date, its duration and its deviation from the type's middle."""
    others = np.array([np.median(ratios(tab.gaps[u]), 0) for u in tab.n if tab.n[u] == tab.n[t] and u != t and len(tab.index[u]) >= 20])
    mid = others.mean(0)
    centre = mid + rng.normal(size=len(others)) @ (others - mid) / len(others) ** .5
    g = tab.gaps[t]
    r = ratios(g)
    x = np.exp(r - np.median(r, 0) + centre)
    return x / x.sum(1, keepdims=True) * g.sum(1, keepdims=True)


def planted(tab, t, share, kind, rng):
    """An independent world in which a share of the codas are real codas of one common parent of the same date with one click
    missed (or added). Parents weigh by their number of codas on the type's dates. Returns gaps, sources, the pick, the true share."""
    g, date, n = independent(tab, t, rng), tab.date[tab.index[t]], tab.n[t]
    m = n + 1 if kind == "missed" else n - 1
    pools = {p: {d: tab.index[p][tab.date[tab.index[p]] == d] for d in set(date.tolist())} for p in tab.common if tab.n[p] == m}
    weight = np.array([sum(len(pools[p][d]) for d in pools[p]) for p in pools], float)
    source = np.full(len(g), -1)
    if not weight.sum():
        return g, source, None, 0
    p = list(pools)[rng.choice(len(pools), p=weight / weight.sum())]
    click = int(rng.integers(max(n, m)))
    for i in np.flatnonzero(rng.random(len(g)) < share):
        pool = pools[p][date[i]]
        if len(pool):
            s = rng.choice(pool)
            x = tab.rows[s][3]
            if kind == "missed":
                g[i] = drop(x[None], click)[0]
            elif click == 0:
                g[i] = np.r_[rng.choice(x), x]
            elif click == n - 1:
                g[i] = np.r_[x, rng.choice(x)]
            else:
                u = rng.random()
                g[i] = np.r_[x[:click - 1], x[click - 1] * u, x[click - 1] * (1 - u), x[click:]]
            source[i] = s
    return g, source, (p, click), (source >= 0).mean()


TAB = None


def begin(path, within="date"):
    global TAB
    TAB = Table(load(path), within)


def worlds(job):
    """Chance worlds of one type: [(best missed, any missed, best added, any added)]"""
    t, seed, number = job
    rng = np.random.default_rng([20261222, seed, TAB.n[t], int(t)])
    key, out = TAB.key[TAB.index[t]], []
    for _ in range(number):
        s = summary(search(TAB, t, key, independent(TAB, t, rng)))
        out.append([v for k in ("missed", "added") for v in ((s[k][0], s[k][2]) if k in s else (0, 0))])
    return t, np.array(out)


def plants(job):
    """Planted worlds of one type: rows (share asked, true share, best, any, right parent and click found)"""
    t, kind, number = job
    rng = np.random.default_rng([7, len(kind), int(t)])
    key, out = TAB.key[TAB.index[t]], []
    for share in SHARES:
        for _ in range(number):
            g, source, pick, true = planted(TAB, t, share, kind, rng)
            best, found, any_ = summary(search(TAB, t, key, g, source, (kind,)))[kind]
            out.append((share, true, best, any_, found == pick))
    return t, kind, np.array(out, float)


def run(path, within, types, processes, plant):
    chance, made = collections.defaultdict(list), {}
    with concurrent.futures.ProcessPoolExecutor(processes, initializer=begin, initargs=(path, within)) as pool:
        a = pool.map(worlds, [(t, s, (WORLDS if t in plant else FEW) // 10) for t in types for s in range(10)])
        b = pool.map(plants, [(t, k, PLANTED) for t in plant for k in ("missed", "added")])
        for t, v in a:
            chance[t].append(v)
        for t, k, v in b:
            made[t, k] = v
    return {t: np.concatenate(v) for t, v in chance.items()}, made


# --- the count of rare rows that wrong click counts can make

def budget(tab, rng):
    """If every coda had one click missed (or added), what share would sit nearest to a rare type? {(kind, place): (codas, landing rare)}"""
    out, names = collections.defaultdict(lambda: [0, 0]), {}
    for n in range(4, 10):
        of = [t for t in tab.n if tab.n[t] == n]
        names[n] = np.concatenate([[t in tab.rare] * len(tab.index[t]) for t in of]), cKDTree(np.log(np.concatenate([tab.gaps[t] for t in of])))
    codas = collections.defaultdict(list)
    for r in tab.rows:
        if (r[3] > 0).all():
            codas[len(r[3]) + 1].append(r[3])
    def land(kind, where, n, g):
        rare, tree = names[n]
        hit = rare[tree.query(np.log(g), p=np.inf)[1]]
        out[kind, where][0] += len(hit)
        out[kind, where][1] += int(hit.sum())
    for n in range(4, 10):
        g = np.array(codas[n + 1])
        for click in range(n + 1):
            land("missed", "first" if click == 0 else "last" if click == n else "inner", n, drop(g, click))
        g = codas[n - 1]
        land("added", "inner", n, np.array([extra_inner(x, None, rng) for x in g]))
        land("added", "last", n, np.array([np.r_[x, rng.choice(x)] for x in g]))
        land("added", "first", n, np.array([np.r_[rng.choice(x), x] for x in g]))
    return out, {kind: sum(len(codas[n + d]) for n in range(4, 10)) for kind, d in (("missed", 1), ("added", -1))}


def supply(tab, rng, middle=False):
    """{(kind, click, type): codas of that rare type if every coda of the table had this one error}. The error lands on the type of its
    nearest neighbour among typed codas of the resulting count, or with middle=True on the type with the nearest median."""
    out = collections.Counter()
    codas = collections.defaultdict(list)
    for r in tab.rows:
        if (r[3] > 0).all():
            codas[len(r[3]) + 1].append(r[3])
    for n in range(4, 10):
        of = [t for t in tab.n if tab.n[t] == n]
        names = np.repeat(of, [len(tab.index[t]) for t in of])
        tree = cKDTree(np.log(np.concatenate([tab.gaps[t] for t in of])))
        if middle:
            names, tree = np.array(of), cKDTree(np.array([np.median(np.log(tab.gaps[t]), 0) for t in of]))
        long, short = np.array(codas[n + 1]), codas[n - 1]
        ways = [("missed", click, drop(long, click)) for click in range(n + 1)]
        ways += [("added", "inner", np.array([extra_inner(x, None, rng) for x in short])),
                 ("added", "last", np.array([np.r_[x, rng.choice(x)] for x in short])),
                 ("added", "first", np.array([np.r_[rng.choice(x), x] for x in short]))]
        for kind, click, g in ways:
            for t, k in collections.Counter(names[tree.query(np.log(g), p=np.inf)[1]].tolist()).items():
                if t in tab.rare:
                    out[kind, click, t] += k
    return out


def alike(tab, by_click):
    """{(kind, type): the same if any click is as likely as another}. Added clicks: half inside, a quarter at each end."""
    out = collections.Counter()
    for (kind, click, t), k in by_click.items():
        out[kind, t] += k * (1 / (tab.n[t] + 1) if kind == "missed" else 1 / 2 if click == "inner" else 1 / 4)
    return out


def inside(tab, by_click):
    """{(kind, type): the same if errors fall on inner clicks only}"""
    out = collections.Counter()
    for (kind, click, t), k in by_click.items():
        if kind == "added" and click == "inner":
            out[kind, t] += k
        elif kind == "missed" and 0 < click < tab.n[t]:
            out[kind, t] += k / (tab.n[t] - 1)
    return out


def worst_place(tab, by_click):
    """{(kind, type): the same if errors fall on the first click, the last or an inner one, whichever makes most codas of this type}"""
    middle = inside(tab, by_click)
    return {(kind, t): max(middle[kind, t], by_click[kind, ends[0], t], by_click[kind, ends[1], t])
            for t in tab.rare for kind, ends in (("missed", (0, tab.n[t])), ("added", ("first", "last")))}


def worst_click(tab, by_click):
    """{(kind, type): the same if errors fall on the click that makes most codas of this type}"""
    return {(kind, t): max([k for (a, _, u), k in by_click.items() if (a, u) == (kind, t)], default=0) for kind in ("missed", "added") for t in tab.rare}


def most(tab, made, rate):
    """Largest number of rare rows if codas of each click count have errors in at most `rate` of them, split between the errors of
    `made` ({(kind, ..., type): codas}) in whatever way makes most. A type never gets more than it holds. Linear program."""
    size = np.array([len(tab.index[t]) for t in tab.rare], float)
    ways = sorted({(tab.n[k[-1]] + (1 if k[0] == "missed" else -1), *k[:-1]) for k in made}, key=str)  # (true click count, error)
    gain = np.array([[made.get((*w[1:], t), 0) if w[0] == tab.n[t] + (1 if w[1] == "missed" else -1) else 0 for w in ways] for t in tab.rare])
    counts = sorted({w[0] for w in ways})
    share = np.array([[w[0] == m for w in ways] for m in counts], float)
    fit = linprog(np.r_[np.zeros(len(ways)), -np.ones(len(size))],
                  np.block([[-gain, np.eye(len(size))], [share, np.zeros((len(counts), len(size)))]]),
                  np.r_[np.zeros(len(size)), np.full(len(counts), rate)], bounds=[(0, None)] * len(ways) + [(0, x) for x in size])
    if not fit.success:
        sys.exit("linear program failed: " + fit.message)
    return -fit.fun


def models(tab, by_click):
    """How the number of rare rows depends on what is assumed about the errors, after the review of #1682."""
    size = {t: len(tab.index[t]) for t in tab.rare}
    rows = sum(size.values())
    ways = {"any click alike": alike(tab, by_click), "inner clicks only": inside(tab, by_click),
            "first, last or inner click, worst for each type": worst_place(tab, by_click), "worst click for each type": worst_click(tab, by_click)}
    for rate in (.027, LIMIT, .1):
        for title, made in ways.items():
            one = sum(min(size[t], rate * max(made["missed", t], made["added", t])) for t in size)
            both = sum(min(size[t], rate * (made["missed", t] + made["added", t])) for t in size)
            print(f"  errors in {rate:.1%}, {title}: worse of missed and added {one:.0f} ({one / rows:.1%}), both together {both:.0f} ({both / rows:.1%})")
        for title, made in (("any click alike, missed or added split freely", ways["any click alike"]), ("split freely between clicks, missed or added", by_click)):
            k = most(tab, made, rate)
            print(f"  errors in {rate:.1%} of each click count, {title}: at most {k:.0f} ({k / rows:.1%})")
    worst = ways["worst click for each type"]
    print("  type, codas | at 5.0%: any click alike, worse of the two | worst click, both together")
    for t in tab.rare:
        a, b = LIMIT * max(ways["any click alike"][k, t] for k in ("missed", "added")), LIMIT * sum(worst[k, t] for k in ("missed", "added"))
        print(f"    {t:>4s} {size[t]:4d} | {a:5.1f} {a / size[t]:5.0%} | {b:5.1f} {b / size[t]:5.0%}")


# --- same recordings: the parent is chosen on other dates, so that sharing a date is not built in

def far_parent(tab, t):
    """Best (kind, parent, click) with codas of other dates only."""
    tab = Table(tab.rows, "date")
    g, date, n, best = tab.gaps[t], tab.date[tab.index[t]], tab.n[t], {}
    for kind, m in (("missed", n + 1), ("added", n - 1)):
        for p in tab.common:
            if tab.n[p] != m:
                continue
            for click in range(max(n, m)):
                tree = cKDTree(tab.tree(p, click if kind == "missed" else None).data[:, 1:])
                near = tab.tree(p, click if kind == "missed" else None)
                q = np.log(g if kind == "missed" else drop(g, click)) + (SHIFT if kind == "missed" else -SHIFT)
                r = RADIUS + 1e-9
                every = tree.query_ball_point(q, r, p=np.inf, return_length=True)
                same = near.query_ball_point(np.c_[date * float(APART), q], r, p=np.inf, return_length=True)
                best[kind, p, click] = (every > same).mean()
    return {kind: max((k for k in best if k[0] == kind), key=best.get, default=None) for kind in ("missed", "added")}, best


def company(tab, t, parent, near=None):
    """Rank (0 to 1) of the parent among all common types of its count: how much more often is it met on the dates of the rare type
    (near=None), or within `near` places in the list of the date, than expected from the clan (or from the date)?"""
    at = tab.index[t]
    ratio = {}
    for q in tab.common:
        if tab.n[q] != tab.n[parent]:
            continue
        is_q, seen, expected = tab.type == q, 0, 0
        for d in set(tab.date[at].tolist()):
            day = np.flatnonzero(tab.date == d)
            here = at[tab.date[at] == d]
            if near is None:
                clan = tab.clan == tab.clan[here[0]]
                seen += len(here) * is_q[day].mean()
                expected += len(here) * is_q[clan].mean()
            elif len(day) > 2 * near + 1:
                pos, q_day = np.searchsorted(day, here), is_q[day]
                for i in pos:
                    w = np.r_[max(0, i - near):i, i + 1:min(len(day), i + near + 1)]
                    seen += q_day[w].mean()
                    expected += q_day.sum() / (len(day) - 1)
        if expected > .001 * len(at):
            ratio[q] = seen / expected
    if parent not in ratio or len(ratio) < 2:
        return None
    v = np.array([ratio[q] for q in ratio if q != parent])
    return ratio[parent], ((v < ratio[parent]).sum() + .5 * (v == ratio[parent]).sum()) / len(v), len(v)


def rank_test(pairs, rng, draws=100000):
    """Mean rank against ranks drawn at random, each among its own number of types. Upper tail."""
    x, k = np.array([p[1] for p in pairs]), np.array([p[2] for p in pairs])
    null = (rng.integers(0, k + 1, (draws, len(k))) / k).mean(1)
    return x.mean(), (1 + (null >= x.mean() - 1e-12).sum()) / (draws + 1)


# --- commands

def holm(p):
    out, worst = {}, 0
    for i, k in enumerate(sorted(p, key=p.get)):
        worst = max(worst, min(1, p[k] * (len(p) - i)))
        out[k] = worst
    return out


def limits(made, seen):
    """Planted shares whose worlds give the seen share matched: (lowest, middle, highest) kept at 95%, from the true planted shares."""
    keep, middle = [], []
    for s in SHARES:
        w = made[made[:, 0] == s]
        lo, hi = np.quantile(w[:, 3], (.025, .975))
        middle.append((np.median(w[:, 3]), s))
        if lo - 1e-9 <= seen <= hi + 1e-9:
            keep.append(s)
    x, y = np.maximum.accumulate([m for m, _ in middle]), [s for _, s in middle]
    return (min(keep), max(keep)) if keep else (np.nan, np.nan), float(np.interp(seen, x, y))


def name(click, n, kind):
    last = n if kind == "missed" else n - 1
    return "first" if click == 0 else "last" if click == last else f"{click + 1} of {last + 1}"


def main():
    path, mode = sys.argv[1:3]
    processes = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    within = sys.argv[4] if len(sys.argv) > 4 else "date"
    begin(path, within)
    tab, rng = TAB, np.random.default_rng(20261222)
    if mode == "--count":
        print(f"{len(tab.rare)} rare types of 4 to 9 clicks, {sum(len(tab.index[t]) for t in tab.rare)} of {((tab.count >= 4) & (tab.count <= 9)).sum()} codas; "
              f"{len(tab.common)} common types of 3 to 10 clicks, {len(tab.dates)} dates")
        for t in tab.rare:
            at = tab.index[t]
            print(f"  {t:>4s} {tab.n[t]} clicks {len(at):4d} codas {len(set(tab.date[at])):3d} dates {tab.share[t]:.1%}")
        return
    if mode == "--supply":
        made = alike(tab, supply(tab, rng))
        size = {t: len(tab.index[t]) for t in tab.rare}
        print("type, codas | rows made by errors in 5% of all codas: missed, added | share of errors needed to make the whole type: missed, added")
        for t in tab.rare:
            m, a = made["missed", t], made["added", t]
            print(f"  {t:>4s} {size[t]:4d} | {LIMIT * m:5.1f} {LIMIT * a:5.1f} | {size[t] / max(m, 1e-9):8.1%} {size[t] / max(a, 1e-9):8.1%}")
        rows = sum(size.values())
        by_click = {}
        for rule in ("nearest coda", "nearest median"):
            by_click[rule] = supply(tab, rng, rule == "nearest median")
            made = alike(tab, by_click[rule])
            print(rule)
            for rate in (.027, LIMIT, .1, .2, .3):
                v = [sum(min(size[t], rate * x[t]) for t in tab.rare) for x in ({t: made[k, t] for t in tab.rare} for k in ("missed", "added"))]
                larger = sum(min(size[t], rate * max(made["missed", t], made["added", t])) for t in tab.rare)
                print(f"  errors in {rate:.1%} of codas, never more than a type holds: missed {v[0]:.0f} rows ({v[0] / rows:.1%}), added {v[1]:.0f} ({v[1] / rows:.1%}), the worse of the two for each type {larger:.0f} ({larger / rows:.1%})")
        for group, types in (("rare", tab.rare), ("common", [t for t in tab.common if 4 <= tab.n[t] <= 9])):
            for kind in ("missed", "added"):
                place_of, expected = collections.Counter(), 0
                for t in types:
                    s = summary(search(tab, t, tab.key[tab.index[t]], tab.gaps[t], kinds=(kind,)))
                    if kind in s and s[kind][0] > 0:
                        last = tab.n[t] - (kind == "added")
                        click = s[kind][1][1]
                        place_of["first" if click == 0 else "last" if click == last else "inner"] += 1
                        expected += 2 / (last + 1)
                print(f"  {group} types with any match, {kind}: best click {dict(place_of)}, ends expected if any click {expected:.1f}")
        print("added after the review: other assumptions about the errors")
        for rule, made in by_click.items():
            print(rule)
            models(tab, made)
        print("nothing assumed about which codas are wrong, how, or where they land: every wrong coda of the table is a rare one")
        with open(path, encoding="utf-8-sig", newline="") as f:
            every = sum(1 for _ in csv.DictReader(f))
        for rate in (.027, LIMIT, .1):
            print(f"  errors in {rate:.1%} of all {every} codas: at most {min(rows, int(rate * every))} ({min(rows, int(rate * every)) / rows:.1%})")
        print(f"  all {rows} rare rows need errors in at least {rows / every:.1%} of all codas, half of them {rows / 2 / every:.1%}")
        return
    targets = [t for t in tab.common if 4 <= tab.n[t] <= 9]
    types = tab.rare + (targets if mode == "--score" else [])
    chance, made = run(path, within, types, processes, tab.rare)
    bar = {(t, k): np.quantile(chance[t][:, 0 if k == "missed" else 2], .95) for t in types for k in ("missed", "added")}
    print(f"planted worlds, share of the {len(tab.rare)} rare types' worlds above their own 95% chance line, and with the right parent and click")
    for kind in ("missed", "added"):
        for s in SHARES:
            w = {t: made[t, kind][made[t, kind][:, 0] == s] for t in tab.rare}
            print(f"  {kind:6s} share {s:.1f}  true {np.mean([v[:, 1].mean() for v in w.values()]):.2f}  above line "
                  f"{np.mean([(v[:, 2] > bar[t, kind]).mean() for t, v in w.items()]):.2f}  right {np.mean([v[:, 4].mean() for v in w.values()]):.2f}  "
                  f"matched by any {np.mean([v[:, 3].mean() for v in w.values()]):.2f}")
    land, sizes = budget(tab, rng)
    print("one wrong click in every coda: share that lands nearest to a rare type")
    for (kind, where), (n, k) in sorted(land.items()):
        print(f"  {kind:6s} {where:5s} {k}/{n} = {k / n:.1%}; at {LIMIT:.0%} of {sizes[kind]} codas {LIMIT * sizes[kind] * k / n:.0f} rare rows")
    if mode == "--control":
        for t in tab.rare:
            q = np.quantile(chance[t], (.5, .95), axis=0)
            power = [np.mean(made[t, k][made[t, k][:, 0] == 1][:, 2] > bar[t, k]) for k in ("missed", "added")]
            print(f"  {t:>4s} chance best missed {q[0, 0]:.2f} to {q[1, 0]:.2f}  best added {q[0, 2]:.2f} to {q[1, 2]:.2f}  power at full share {power[0]:.2f} {power[1]:.2f}")
        return
    seen, p = {}, {}
    for t in types:
        seen[t] = summary(search(tab, t, tab.key[tab.index[t]], tab.gaps[t]))
        for i, k in ((0, "missed"), (2, "added")):
            if k in seen[t]:
                p[t, k] = (1 + (chance[t][:, i] >= seen[t][k][0] - 1e-12).sum()) / (len(chance[t]) + 1)
    adjusted = holm({k: v for k, v in p.items() if k[0] in tab.rare})
    total = collections.Counter()
    for kind in ("missed", "added"):
        print(f"\n{kind}: type, codas, parent, click | matched by best (chance 50%, 95%) p adjusted | matched by any | share explained [95%] | wrong rate needed in the parent | reading")
        for t in tab.rare:
            best, (parent, click), any_ = seen[t][kind]
            (lo, hi), mid = limits(made[t, kind], any_)
            n, i = len(tab.index[t]), 0 if kind == "missed" else 2
            q = np.quantile(chance[t][:, i], (.5, .95))
            on = np.isin(tab.date[tab.index[parent]], tab.date[tab.index[t]]).sum()
            rate, sure = best * n / len(tab.index[parent]), adjusted[t, kind] <= .05
            verdict = "no better than chance" if not sure else "can be errors" if rate <= LIMIT else "fits, too many"
            total[kind, verdict] += n
            total[kind, verdict, "types"] += 1
            total[kind, "low"] += 0 if np.isnan(lo) else lo * n
            total[kind, "mid"] += mid * n
            total[kind, "high"] += n if np.isnan(hi) else hi * n
            total[kind, "any"] += any_ * n
            print(f"  {t:>4s} {n:4d}  {parent:>4s} {name(click, tab.n[t], kind):>8s} | {best:.2f} ({q[0]:.2f}, {q[1]:.2f}) p {p[t, kind]:.4f} {adjusted[t, kind]:.3f} | {any_:.2f} | "
                  f"{mid:.2f} [{lo:.1f}, {hi:.1f}] | {rate:.1%} of {len(tab.index[parent])}, {best * n / max(on, 1):.1%} of {on} on its dates | {verdict}")
        rows = sum(len(tab.index[t]) for t in tab.rare)
        print(f"  all {rows}: matched by any {total[kind, 'any'] / rows:.1%}, explained {total[kind, 'mid'] / rows:.1%} [{total[kind, 'low'] / rows:.1%}, {total[kind, 'high'] / rows:.1%}]")
        size = {t: len(tab.index[t]) for t in tab.rare}
        curve = []
        for s in SHARES:
            w = [made[t, kind][made[t, kind][:, 0] == s] for t in tab.rare]
            true, match = (sum(size[t] * v[:, c] for t, v in zip(tab.rare, w)) / rows for c in (1, 3))
            curve.append((true.mean(), *np.quantile(match, (.025, .5, .975))))
        curve = np.array(curve)
        got = total[kind, "any"] / rows
        ends = [np.interp(got, np.maximum.accumulate(curve[:, c]), curve[:, 0]) for c in (3, 2, 1)]
        print(f"  all types together, planted worlds: no errors {curve[0, 2]:.1%} matched [{curve[0, 1]:.1%}, {curve[0, 3]:.1%}], "
              f"errors in {curve[-1, 0]:.0%} of rows {curve[-1, 2]:.1%} [{curve[-1, 1]:.1%}, {curve[-1, 3]:.1%}]; seen {got:.1%} "
              f"-> errors in {ends[1]:.0%} of rows [{ends[0]:.0%}, {ends[2]:.0%}]")
        for v in ("can be errors", "fits, too many", "no better than chance"):
            print(f"    {v}: {total[kind, v, 'types']} types, {total[kind, v]} rows")
        c = [t for t in targets if (t, kind) in p]
        print(f"  common types run through the same search: unadjusted p at most .05 in {sum(p[t, kind] <= .05 for t in c)} of {len(c)}, rare {sum(p[t, kind] <= .05 for t in tab.rare)} of {len(tab.rare)}; "
              f"mean matched by best {np.mean([seen[t][kind][0] for t in c]):.2f}, rare {np.mean([seen[t][kind][0] for t in tab.rare]):.2f}")
        ends = [seen[t][kind][1][1] in (0, tab.n[t] if kind == "missed" else tab.n[t] - 1) for t in tab.rare]
        print(f"  best click is the first or last: {sum(ends)} of {len(ends)}; by position {collections.Counter('first' if seen[t][kind][1][1] == 0 else 'last' if e else 'inner' for t, e in zip(tab.rare, ends))}, "
              f"expected if any click {sum(2 / (tab.n[t] + (kind == 'missed')) for t in tab.rare):.1f}")
        for label, near in (("same date", None), ("within 5 places in the list", 5)):
            pairs = [company(tab, t, far_parent(tab, t)[0][kind][1], near) for t in tab.rare]
            pairs = [x for x in pairs if x]
            mean, tail = rank_test(pairs, rng)
            print(f"  {label}: parent chosen on other dates ranks {mean:.2f} among common types of its count (chance .50, p {tail:.4f}, {len(pairs)} types), "
                  f"median ratio {np.median([x[0] for x in pairs]):.2f}")


if __name__ == "__main__":
    main()
