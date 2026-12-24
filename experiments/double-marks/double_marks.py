"""Do clicks marked for two whales make the joint coda starts of T-737?

Implements plan.md in this folder. Python 3.11+ and numpy.

    python3 -I experiments/double-marks/double_marks.py "$D" counts
    python3 -I experiments/double-marks/double_marks.py "$D" worlds [--n 200] [--procs 3]
    python3 -I experiments/double-marks/double_marks.py "$D" score

D holds S19A/dswp-2014-2016-retagged-maor-2025.csv and S01/DominicaCodas.csv.
Loading, silences and flags come from experiments/wearer_join.py (T-737), unchanged.
`counts` and `worlds` never print a joint-start number of the real table.
"""
import argparse
import csv
import importlib.util
import math
import multiprocessing as mp
import os
from collections import Counter, defaultdict
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
SEED = 20261224
P = 10 ** 10                    # T-737 counts in 1e-22 s; here whole picoseconds
S = 10 ** 12
MS = S // 1000
LAM = 1.0
NEAR = 40 * MS                  # a near miss: clicks 1 to 40 ms apart
DRAWS = 500                     # removals of near misses in the score
DRAWS_W = 60                    # the same in a made-up world
FLOOR = 1.5
SAME, LESS = .97, .93         # doubles dropped over near misses dropped
T13, T14 = 2.1604, 2.1448       # Student t, 97.5%, 13 and 14 degrees of freedom


def t737():
    spec = importlib.util.spec_from_file_location("wearer_join", HERE.parent / "wearer_join.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


WJ = t737()


# ---------------------------------------------------------------- input

def load(root):
    rows = WJ.load(root, WJ.manifest())
    lab, idn = {}, defaultdict(Counter)
    with (root / WJ.S19A).open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            lab[line] = (r["Tag"], r["REC"], r["Whale"])
            if r["Focal"].strip() == "1.0":
                idn[r["Tag"]][r["IDN"].strip()] += 1
    for r in rows:
        r["label"] = lab[r["line"]]
    whale = {t: c.most_common(1)[0][0] for t, c in idn.items()}
    return rows, whale


def with_clicks(r, clicks):
    """Copy of a row with other click times (exact units of T-737)."""
    q = dict(r)
    q["clicks"] = clicks
    q["start"], q["last"] = clicks[0], clicks[-1]
    q["n"] = r["n"] + len(clicks) - len(r["clicks"])
    q["end"] = clicks[-1] if r["complete"] else None
    return q


# ---------------------------------------------------------------- double marks

def click_table(rows):
    """Per tag: sorted click times (ps) of the wearer and of the others, with owners."""
    out = {}
    by = defaultdict(lambda: ([], []))
    for i, r in enumerate(rows):
        if r["focal"] in (0, 1):
            for k, c in enumerate(r["clicks"]):
                by[r["tag"]][1 - r["focal"]].append((c // P, i, k))
    for t, (w, o) in by.items():
        out[t] = tuple(np.array(sorted(x), dtype=np.int64).reshape(-1, 3) for x in (w, o))
    return out


def nearest(a, b):
    """Distance of every time in a to the nearest in b (b sorted)."""
    if not len(b):
        return np.full(len(a), 10 * S)
    k = np.searchsorted(b, a)
    lo = np.abs(a - b[np.clip(k - 1, 0, len(b) - 1)])
    hi = np.abs(a - b[np.clip(k, 0, len(b) - 1)])
    return np.minimum(lo, hi)


def marks(rows):
    """Double marks: {row index: set of click indices within 1 ms of the other side};
    and per other-voice row its smallest distance to a wearer click."""
    dbl, gap = defaultdict(set), {}
    for w, o in click_table(rows).values():
        for a, b in ((w, o), (o, w)):
            d = nearest(a[:, 0], b[:, 0])
            for (_, i, k), x in zip(a.tolist(), d.tolist()):
                if x <= MS:
                    dbl[i].add(k)
                if a is o:
                    gap[i] = min(gap.get(i, x), x)
    return dbl, gap


def classes(rows, gap):
    """Other-voice rows: marked double, near miss, by tag."""
    d, n = defaultdict(list), defaultdict(list)
    for i, x in sorted(gap.items()):
        if x <= MS:
            d[rows[i]["tag"]].append(i)
        elif x <= NEAR:
            n[rows[i]["tag"]].append(i)
    return d, n


def repaired(rows, dbl, only=None):
    """Delete double marks from both codas (or only the listed (row, click))."""
    out, dropped = [], 0
    for i, r in enumerate(rows):
        bad = dbl.get(i, ()) if only is None else {k for k in dbl.get(i, ()) if (i, k) in only}
        if bad:
            left = [c for k, c in enumerate(r["clicks"]) if k not in bad]
            if len(left) < 2:
                dropped += 1
                continue
            r = with_clicks(r, left)
        out.append(r)
    return out, dropped


# ---------------------------------------------------------------- the model of T-737

class Model:
    """Joint starts: every start of the wearer against the silences still open."""

    def __init__(self, rows, tdate, flagged, whale):
        ivs, self.why, ctx, _ = WJ.build(rows, tdate, flagged)
        self.rows = rows
        T, ev, tag_of, e = [], [], [], 0
        cols, cue_r, cue_c, lead_r, lead_c = [], [], [], [], []
        obs, base = [], 0
        by = defaultdict(list)
        for v in ivs:
            by[v["tag"]].append(v)
        oth = defaultdict(list)
        own = defaultdict(list)
        for i, r in enumerate(rows):
            if r["focal"] == 0:
                oth[r["tag"]].append(i)
            elif r["focal"] == 1 and r["complete"] and r["line"] not in flagged:
                own[r["tag"]].append(r["end"] // P)
        for tag in sorted(by):
            E = np.array([v["E"] // P for v in by[tag]])
            # start minus end, both rounded first, so a shared click stays exactly shared
            L = np.array([(v["E"] + v["L"]) // P for v in by[tag]]) - E
            ons_i = sorted(oth[tag], key=lambda i: (rows[i]["start"], i))
            ons = np.array([rows[i]["start"] // P for i in ons_i], dtype=np.int64)
            ends = np.array(sorted(rows[i]["end"] // P for i in oth[tag] if rows[i]["complete"]),
                            dtype=np.int64)
            mine = np.array(sorted(own[tag]), dtype=np.int64)

            def n(a, lo, hi):
                return np.searchsorted(a, hi, "right") - np.searchsorted(a, lo, "right")
            for j, v in enumerate(by[tag]):
                if not v["event"]:
                    continue
                risk = np.flatnonzero(L >= L[j])
                t = E[risk] + L[j]
                cols.append(np.column_stack([
                    n(ends, t - 2 * S, t) > 0,
                    np.log1p(n(ends, t - 60 * S, t - 2 * S)),
                    np.log1p(n(ons, t - 60 * S, t - S)),
                    np.log1p(n(mine, t - 60 * S, t))]).astype(float))
                for lo, hi, R, C in ((t - S, t, cue_r, cue_c), (t, t + S, lead_r, lead_c)):
                    a, b = np.searchsorted(ons, lo, "right"), np.searchsorted(ons, hi, "right")
                    for q in np.flatnonzero(b > a):
                        for z in range(a[q], b[q]):
                            R.append(base + q)
                            C.append(ons_i[z])
                obs.append(base + int(np.flatnonzero(risk == j)[0]))
                ev.append(np.full(len(risk), e))
                tag_of.append(tag)
                base += len(risk)
                e += 1
        self.X4 = np.concatenate(cols)
        self.ev = np.concatenate(ev)
        self.first = np.flatnonzero(np.r_[True, self.ev[1:] != self.ev[:-1]])
        self.obs = np.array(obs)
        self.inc = {"cue": (np.array(cue_r), np.array(cue_c)),
                    "lead": (np.array(lead_r, dtype=int), np.array(lead_c, dtype=int))}
        self.n = e
        self.groups = {"date": [tdate[t] for t in tag_of], "whale": [whale[t] for t in tag_of]}

    def flag(self, kind, drop=()):
        r, c = self.inc[kind]
        if len(drop):
            m = np.ones(len(self.rows), bool)
            m[list(drop)] = False
            r = r[m[c]]
        z = np.zeros(len(self.ev))
        z[r] = 1
        return z

    def parts(self, X, b):
        eta = X @ b
        top = np.maximum.reduceat(eta, self.first)
        w = np.exp(eta - top[self.ev])
        w /= np.add.reduceat(w, self.first)[self.ev]
        mean = np.add.reduceat(w[:, None] * X, self.first)
        return w, mean

    def fit(self, drop=(), lead=False, start=None):
        X = np.column_stack([self.flag("cue", drop)] +
                            ([self.flag("lead", drop)] if lead else []) + [self.X4])
        p = X.shape[1]
        b = np.zeros(p) if start is None else start.copy()
        for _ in range(60):
            w, mean = self.parts(X, b)
            H = (w[:, None] * X).T @ X - mean.T @ mean + LAM * np.eye(p)
            step = np.linalg.solve(H, (X[self.obs] - mean).sum(0) - LAM * b)
            b += step
            if np.abs(step).max() < 1e-6:
                break
        return b, X, H

    def range(self, b, X, H):
        """Widest of: independent starts, leave out one date, leave out one whale."""
        w, mean = self.parts(X, b)
        se = [1.96 * math.sqrt(np.linalg.inv(H)[0, 0])]
        p = X.shape[1]
        score = X[self.obs] - mean
        for key, tq in (("date", T13), ("whale", T14)):
            g = np.array(self.groups[key])
            names = sorted(set(g))
            left = []
            for x in names:
                on = g == x
                r = on[self.ev]
                Hg = (w[r, None] * X[r]).T @ X[r] - mean[on].T @ mean[on]
                left.append(b[0] + np.linalg.solve(
                    H - Hg, -score[on].sum(0))[0])       # one Newton step without the group
            left = np.array(left)
            k = len(left)
            se.append(tq * math.sqrt((k - 1) / k * ((left - left.mean()) ** 2).sum()))
        h = max(se)
        assert p == len(b)
        return math.exp(b[0] - h), math.exp(b[0] + h)

    def count(self, drop=()):
        z = self.flag("cue", drop)
        tot = np.add.reduceat(z, self.first) / np.diff(np.r_[self.first, len(z)])
        return int(z[self.obs].sum()), float(tot.sum())


def draw_near(rng, d, near):
    """As many near misses as double-marked rows, tag by tag; what a tag lacks is
    filled from the near misses left on all tags."""
    out, left, short = [], [], 0
    for t in sorted(set(d) | set(near)):
        have, want = list(near.get(t, [])), len(d.get(t, []))
        rng.shuffle(have)
        out += have[:want]
        left += have[want:]
        short += max(0, want - len(have))
    if short:
        out += [left[i] for i in rng.permutation(len(left))[:short]]
    return out


def verdict(r1r, r2r):
    """From the ranges of the repaired table and of the table without the double-marked rows."""
    if r1r[1] < FLOOR or r2r[1] < FLOOR:
        return "falls"
    return "stands" if r1r[0] > FLOOR and r2r[0] > 1 else "undecided"


def size(r2, r3):
    """Second reading: are double-marked rows joint starts more often than near misses?"""
    x = r2 / np.median(r3)
    return "alike" if x >= SAME else "inflated" if x < LESS else "between"


def analyse(rows, tdate, flagged, whale, rng, draws, full=False):
    dbl, gap = marks(rows)
    d, near = classes(rows, gap)
    D = [i for v in d.values() for i in v]
    M = Model(rows, tdate, flagged, whale)
    b0, X, H = M.fit()
    r0r = M.range(b0, X, H)
    fixed, lost = repaired(rows, dbl)
    M1 = Model(fixed, tdate, flagged, whale)
    b1, X1, H1 = M1.fit()
    r1r = M1.range(b1, X1, H1)
    b2, X2, H2 = M.fit(D)
    r2r = M.range(b2, X2, H2)
    r3 = np.array([math.exp(M.fit(draw_near(rng, d, near), start=b0)[0][0])
                   for _ in range(draws)])
    e = math.exp
    v = verdict(r1r, r2r)
    out = dict(v=v, size=size(e(b2[0]), r3), r0=e(b0[0]), r0r=r0r, r1=e(b1[0]), r1r=r1r, r2=e(b2[0]), r2r=r2r, r3=r3,
               n=len(D), near=sum(map(len, near.values())))
    if full:
        out.update(M=M, M1=M1, D=D, dbl=dbl, near_by=near, d=d, lost=lost)
    return out


# ---------------------------------------------------------------- made-up worlds

def rotate(rows, tdate, flagged, rng):
    """Everybody but the wearer moves together round each spell of calling, by one draw."""
    _, _, ctx, _ = _W["ctx"]
    out = {r["line"]: r for r in rows}
    for tag in sorted(ctx):
        for a, b, members in ctx[tag]["clusters"]:
            L = b - a
            if L <= 0:
                continue
            u = int(rng.integers(0, 10 ** 6)) * (L // 10 ** 6)
            for r in members:
                if r["focal"] == 0:
                    m = u - (L if r["start"] + u >= b else 0)
                    out[r["line"]] = with_clicks(r, [c + m for c in r["clicks"]])
    return [out[r["line"]] for r in rows]


def move(r, start):
    m = start - r["start"]
    return with_clicks(r, [c + m for c in r["clicks"]])


def link(rows, rng, f):
    """A share f of the wearer's codas gets another whale's coda begun up to 1 s before:
    the nearest one within 4 s is moved there, unless it would overlap its own whale."""
    rows = list(rows)
    by = defaultdict(lambda: ([], []))
    lab = defaultdict(list)
    for i, r in enumerate(rows):
        if r["focal"] in (0, 1):
            by[r["tag"]][1 - r["focal"]].append(i)
        if r["focal"] == 0:
            lab[r["label"]].append(i)
    U = WJ.U
    for tag in sorted(by):
        w, o = by[tag]
        used = set()
        for i in w:
            if rng.random() >= f:
                continue
            s = rows[i]["start"]
            c = sorted((abs(rows[j]["start"] - s), j) for j in o if j not in used
                       and abs(rows[j]["start"] - s) < 4 * U)
            for _, j in c[:2]:
                q = move(rows[j], s - int(rng.integers(1, 10 ** 6)) * (U // 10 ** 6))
                if all(q["start"] > rows[k]["last"] or q["last"] < rows[k]["start"]
                       for k in lab[rows[j]["label"]] if k != j):
                    rows[j] = q
                    used.add(j)
                    break
    return rows


def plant(rows, rng, kind, want):
    """Double marks, `want[tag]` rows on each tag.
    merge: two clicks that fall within 20 ms are marked at one time (no start moves by more).
    extra: one whale's click is also entered for the other: in 36% as a false first click
           (the partner clicked up to 0.5 s before), else inside the coda.
    false: the other coda is no whale: it lies on a random coda of the wearer, one click shared.
    posed: the same, but always placed to begin with the wearer's coda or up to 1 s before it,
           meant as the worst case. (After review: many lie on codas that are not counted
           starts, so it is not the worst. See the notes at the end of plan.md.)
    half: half of the rows posed, the others merged."""
    if kind == "half":
        some = {t: n // 2 for t, n in want.items()}
        return plant(plant(rows, rng, "posed", some), rng, "merge",
                     {t: n - some[t] for t, n in want.items()})
    rows = list(rows)
    by = defaultdict(lambda: ([], []))
    for i, r in enumerate(rows):
        if r["focal"] in (0, 1):
            by[r["tag"]][1 - r["focal"]].append(i)
    for tag in sorted(want):
        w, o = by[tag]
        n = want[tag]
        if not n or not w or not o:
            continue
        if kind in ("false", "posed"):
            for j in rng.permutation(o)[:n]:
                b = rows[j]["clicks"]
                for _ in range(200):
                    a = rows[w[rng.integers(len(w))]]["clicks"]
                    k = a[rng.integers(len(a))] - b[rng.integers(len(b))]
                    if kind == "false" or 0 <= a[0] - b[0] - k < WJ.U:
                        break
                rows[j] = with_clicks(rows[j], [c + k for c in b])
            continue
        side = [np.array(sorted((c // P, i, k) for i in g for k, c in enumerate(rows[i]["clicks"])),
                         dtype=np.int64) for g in (w, o)]
        if kind == "merge":
            a, b = side[1], side[0]
            d = nearest(a[:, 0], b[:, 0])
            seen = set()
            for q in rng.permutation(np.flatnonzero(d <= 20 * MS)):
                _, i, k = a[q]
                if i in seen or len(seen) >= n:
                    continue
                z = b[np.argmin(np.abs(b[:, 0] - a[q, 0]))]
                c = list(rows[i]["clicks"])
                c[k] = rows[z[1]]["clicks"][z[2]]
                if all(x < y for x, y in zip(c, c[1:])):
                    rows[i] = with_clicks(rows[i], c)
                    seen.add(i)
            continue
        done = 0
        for i in rng.permutation(w + o).tolist():
            if done >= n:
                break
            mine = rows[i]["focal"]
            part = side[mine]                       # clicks of the other side
            if rng.random() < .36:
                s = rows[i]["start"] // P
                q = np.flatnonzero((part[:, 0] < s - 50 * MS) & (part[:, 0] >= s - S // 2))
                q = q[-1:]
            else:
                q = np.flatnonzero((part[:, 0] > rows[i]["start"] // P + 5 * MS)
                                   & (part[:, 0] < rows[i]["last"] // P - 5 * MS))
            if len(q):
                z = part[rng.choice(q)]
                c = sorted(set(rows[i]["clicks"]) | {rows[z[1]]["clicks"][z[2]]})
                rows[i] = with_clicks(rows[i], c)
                done += 1
    return rows


WORLDS = [                       # name, share of wearer codas linked, kind of double mark
    ("no link, no fault", 0, None),
    ("no link, merged clicks", 0, "merge"),
    ("no link, extra clicks", 0, "extra"),
    ("no link, false codas", 0, "false"),
    ("no link, false codas, worst case", 0, "posed"),
    ("link, no fault", .34, None),
    ("link, merged clicks", .34, "merge"),
    ("link, extra clicks", .325, "extra"),
    ("weaker link, false codas", .305, "false"),
    ("weaker link, half worst, half merged", .27, "half"),
    ("weaker link, worst case", .20, "posed"),
]
_W = {}


def one_world(args):
    k, s, draws = args
    name, f, kind = WORLDS[k]
    rows, tdate, flagged, whale, want = (_W[x] for x in ("rows", "tdate", "flagged", "whale", "want"))
    rng = np.random.default_rng([SEED, 100 + k, s])
    r = rotate(rows, tdate, flagged, rng)
    if f:
        r = link(r, rng, f)
    if kind:
        r = plant(r, rng, kind, want)
    a = analyse(r, tdate, flagged, whale, rng, draws)
    return (k, a["v"], a["r0"], a["r1"], a["r2"], float(np.median(a["r3"])), a["n"], a["near"],
            a["size"])


def setup(root):
    rows, whale = load(root)
    tdate = WJ.tag_dates(rows)
    flagged = WJ.flag_duplicates(rows, tdate)
    dbl, gap = marks(rows)
    d, near = classes(rows, gap)
    _W.update(rows=rows, tdate=tdate, flagged=flagged, whale=whale,
              want={t: len(v) for t, v in d.items()}, ctx=WJ.build(rows, tdate, flagged))
    return rows, whale, tdate, flagged, dbl, gap, d, near


# ---------------------------------------------------------------- does the click belong?

def fit_dist(gaps, refs):
    """Smallest mean gap difference to a reference coda with as many clicks, over the mean gap."""
    best = math.inf
    for g in refs.get(len(gaps), ()):
        best = min(best, sum(abs(x - y) for x, y in zip(gaps, g)) / sum(g))
    return best


def foreign(clicks, k, refs):
    """True if the coda looks more like other codas of its tag without click k."""
    def gaps(c):
        return [float(y - x) / WJ.U for x, y in zip(c, c[1:])]
    a, b = fit_dist(gaps(clicks), refs), fit_dist(gaps(clicks[:k] + clicks[k + 1:]), refs)
    if math.isinf(a) and math.isinf(b):
        return None
    return b < a


def place(k, n):
    return "first" if k == 0 else "last" if k == n - 1 else "inside"


def belong(rows, dbl, rng):
    """Share of double marks that do not fit the coda they stand in, beside true clicks
    and planted extra clicks of clean codas. References: every
    clean coda on the same tag, of any whale."""
    clean = defaultdict(list)
    for i, r in enumerate(rows):
        if r["focal"] in (0, 1) and r["complete"] and i not in dbl:
            clean[r["tag"]].append(i)

    def refs(lab, but):
        out = defaultdict(list)
        for i in clean[lab]:
            if i != but:
                c = rows[i]["clicks"]
                out[len(c)].append([float(y - x) / WJ.U for x, y in zip(c, c[1:])])
        return out
    res = {k: defaultdict(Counter) for k in ("double", "true", "extra")}
    which = set()
    for i, ks in sorted(dbl.items()):
        r = rows[i]
        if len(r["clicks"]) < 4 or not r["complete"]:
            continue
        R = refs(r["tag"], i)
        for k in sorted(ks):
            p = (("wearer" if r["focal"] else "other"), place(k, len(r["clicks"])))
            v = foreign(r["clicks"], k, R)
            res["double"][p][v] += 1
            if v:
                which.add((i, k))
            pool = [j for j in clean[r["tag"]] if len(rows[j]["clicks"]) >= 4]
            for j in (rng.permutation(pool)[:5].tolist() if pool else []):
                c = rows[j]["clicks"]
                Rj = refs(r["tag"], j)
                m = {"first": 0, "last": len(c) - 1}.get(p[1], int(rng.integers(1, len(c) - 1)))
                res["true"][p][foreign(c, m, Rj)] += 1
                if p[1] == "inside":
                    x = c[0] + int((c[-1] - c[0]) * rng.uniform(.03, .97))
                else:
                    g = int(rng.uniform(.05, .5) * WJ.U)
                    x = c[0] - g if p[1] == "first" else c[-1] + g
                e = sorted(set(c) | {x})
                res["extra"][p][foreign(e, e.index(x), Rj)] += 1
    return res, which


# ---------------------------------------------------------------- commands

def fmt(x, r=None):
    return f"{x:.2f}" + (f" ({r[0]:.2f} to {r[1]:.2f})" if r else "")


def counts(root):
    rows, whale, tdate, flagged, dbl, gap, d, near = setup(root)
    print("other-voice rows", len(gap), "| marked double", sum(map(len, d.values())),
          "| near miss (1 to 40 ms)", sum(map(len, near.values())))
    by = defaultdict(lambda: [0, 0, 0])
    for i in gap:
        by[tdate[rows[i]["tag"]]][0] += 1
    for q, x in ((1, d), (2, near)):
        for t, v in x.items():
            by[tdate[t]][q] += len(v)
    for k in sorted(by):
        print("  ", k, *by[k])
    c = Counter()
    for i, ks in dbl.items():
        for k in ks:
            c[("wearer" if rows[i]["focal"] else "other", place(k, len(rows[i]["clicks"])))] += 1
    print("place of the double mark in each coda:", dict(sorted(c.items())))


def worlds(root, n, procs):
    setup(root)
    jobs = [(k, s, DRAWS_W) for k in range(len(WORLDS)) for s in range(n)]
    with mp.get_context("fork").Pool(procs) as pool:
        res = pool.map(one_world, jobs, chunksize=4)
    print(f"{n} worlds a row. Medians: as listed / repaired / double-marked dropped / near misses dropped")
    for k, (name, *_) in enumerate(WORLDS):
        a = [r for r in res if r[0] == k]
        v = Counter(r[1] for r in a) + Counter(r[8] for r in a)
        med = [np.median([r[q] for r in a]) for q in range(2, 8)]
        q0 = np.quantile([r[2] for r in a], [.025, .975])
        print(f"{name:37s} " + " / ".join(f"{x:.2f}" for x in med[:4])
              + f" | as listed 95% of worlds {q0[0]:.2f} to {q0[1]:.2f} | double {med[4]:.0f} near {med[5]:.0f} | "
              + ", ".join(f"{w} {100 * v[w] / n:.1f}%" for w in ("stands", "falls", "undecided"))
              + " | size: " + ", ".join(f"{w} {100 * v[w] / n:.1f}%" for w in ("alike", "inflated", "between")))


def score(root):
    rows, whale, tdate, flagged, dbl, gap, d, near = setup(root)
    rng = np.random.default_rng([SEED, 999])
    a = analyse(rows, tdate, flagged, whale, rng, DRAWS, full=True)
    M, M1, D = a["M"], a["M1"], a["D"]
    print("as listed", fmt(a["r0"], a["r0r"]), "starts", M.n, "O, E", M.count())
    print("repaired, every double mark deleted from both codas", fmt(a["r1"], a["r1r"]),
          "starts", M1.n, "O, E", M1.count(), "rows lost", a["lost"])
    print("double-marked rows dropped as cue", fmt(a["r2"], a["r2r"]), "O, E", M.count(D))
    q = np.quantile(a["r3"], [.05, .5, .95])
    print(f"as many near misses dropped: median {q[1]:.2f}, 90% of {DRAWS} draws {q[0]:.2f} to {q[2]:.2f}; "
          f"doubles over near misses {a['r2'] / q[1]:.3f}; share of draws at or below the doubles "
          f"{np.mean(a['r3'] <= a['r2']):.3f}")
    print("VERDICT:", a["v"], "| size:", a["size"])
    print("-- also planned")
    for nm, m, dr in (("as listed", M, ()), ("repaired", M1, ()), ("dropped", M, D)):
        b = m.fit(dr, lead=True)[0]
        print(f"{nm}: begun in the second before {math.exp(b[0]):.2f}, in the second after "
              f"{math.exp(b[1]):.2f}, ratio {math.exp(b[0] - b[1]):.2f}")
    keep = [i for i, r in enumerate(rows) if tdate.get(r["tag"]) != "2015-03-02"]
    sub = analyse([rows[i] for i in keep], tdate, flagged, whale, rng, DRAWS)
    q = np.quantile(sub["r3"], [.05, .5, .95])
    print("without 2 March 2015: as listed", fmt(sub["r0"], sub["r0r"]), "| repaired",
          fmt(sub["r1"], sub["r1r"]), "| dropped", fmt(sub["r2"], sub["r2r"]),
          f"| near misses dropped {q[1]:.2f} ({q[0]:.2f} to {q[2]:.2f}) |", sub["v"], "| size:", sub["size"])
    res, which = belong(rows, dbl, rng)
    print("does the click belong? share that fits better without it (testable)")
    for p in sorted(res["double"]):
        def sh(k):
            c = res[k][p]
            n = c[True] + c[False]
            return f"{c[True]}/{n}" + (f" = {100 * c[True] / n:.0f}%" if n else "")
        print("  ", *p, "| double", sh("double"), "| true click", sh("true"), "| planted extra", sh("extra"),
              "| not testable", res["double"][p][None])
    fx, lost = repaired(rows, dbl, which)
    M3 = Model(fx, tdate, flagged, whale)
    b, X, H = M3.fit()
    print("repaired only where the click does not belong", fmt(math.exp(b[0]), M3.range(b, X, H)),
          "clicks deleted", len(which), "rows lost", lost)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("what", choices=("counts", "worlds", "score"))
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--procs", type=int, default=3)
    a = ap.parse_args()
    {"counts": lambda: counts(a.root), "worlds": lambda: worlds(a.root, a.n, a.procs),
     "score": lambda: score(a.root)}[a.what]()


if __name__ == "__main__":
    main()
