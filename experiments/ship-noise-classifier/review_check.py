"""Reviewer's program for T-2495, written from the text of plan.md. It shares no code with
noise_codas.py, posthoc.py or check.py. Needs numpy and openpyxl.

  python3 -I review_check.py Results.xlsx counts
  python3 -I review_check.py Results.xlsx main  [draws] [deals]
  python3 -I review_check.py Results.xlsx dates [draws] [deals]
  python3 -I review_check.py Results.xlsx false [invented data sets]
  python3 -I review_check.py Results.xlsx depth [draws] [deals] <folder with the S06 sw*prh*.mat files>

main   the planned comparison: each tag record's bouts turned on their own
dates  what the plan's moved marks leave out: two or three tags on one date hear the same ship
       and the same codas. Here all tags of a date sit on one clock and are turned together.
false  how often the planned rule says YES when no whale reacts, if tags of one date that
       call in the same minutes also share their forms of coda
depth  marks turned only among bouts of like depth and vertical speed, at several cuts, and a
       placebo: classes of the same sizes dealt to the bouts at random (needs scipy)
"""
import collections
import glob
import sys

import numpy as np
import openpyxl

SEED = 88


def read(path):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True)["allcodas"].iter_rows(values_only=True)
    col = {n: i for i, n in enumerate(next(ws))}
    num = lambda v: float(v) if isinstance(v, (int, float)) else 0.0
    rows = []
    for r in ws:
        if r[col["Focal"]] == 1 and r[col["URN"]] in (0, 1):
            c = r[col["TagOnTime"]]
            rows.append((str(r[col["Date"]])[:10], r[col["Tag"]], num(r[col["TsTo"]]), int(r[col["URN"]]),
                         c.hour * 3600 + c.minute * 60 + c.second,
                         [num(r[col[k]]) for k in ("nClicks", "Duration", "ICI1", "ICI2", "ICI3", "ICI4")]))
    rows.sort(key=lambda r: r[:3])
    return rows


class Data:
    def __init__(s, rows):
        s.date, s.tag = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
        s.t, s.y = np.array([r[2] for r in rows]), np.array([r[3] for r in rows])
        s.on, s.X = np.array([r[4] for r in rows], float), np.array([r[5] for r in rows])
        s.n = len(rows)
        s.twins = [(a, b) for a in range(s.n) for b in range(a + 1, s.n)
                   if s.date[a] == s.date[b] and s.tag[a] != s.tag[b] and s.X[a, 0] == s.X[b, 0]
                   and max(abs(s.X[a, 2:] - s.X[b, 2:])) <= .002]
        s.clock()

    def clock(s):
        """One clock per date. Twins give the offset of a tag against the date's first tag, else the tag-on times do."""
        s.abs, s.offsets = s.on + s.t, []
        for d in dict.fromkeys(s.date):
            tags = list(dict.fromkeys(s.tag[s.date == d]))
            for g in tags[1:]:
                best = None
                for h in tags[:tags.index(g)]:
                    diff = [s.abs[a] - s.abs[b] for a, b in s.twins if s.tag[a] == h and s.tag[b] == g]
                    if diff:
                        # the shift shared by most twin pairs, within 3 s
                        diff = np.array(diff)
                        votes = (abs(diff[:, None] - diff) <= 3).sum(1)
                        k = votes.argmax()
                        if best is None or votes[k] > best[0]:
                            best = votes[k], np.median(diff[abs(diff - diff[k]) <= 3]), len(diff), h
                use = best is not None and best[0] >= 3
                s.offsets.append((d, g, best, use))
                if use:
                    s.abs[s.tag == g] += best[1]


def groups(key, t, gap):
    """Runs of codas with one key and no hole longer than gap. Returns lists of indices in time order."""
    out = []
    for k in dict.fromkeys(key):
        ix = np.flatnonzero(key == k)
        ix = ix[np.argsort(t[ix], kind="stable")]
        cut = np.flatnonzero(np.diff(t[ix]) > gap) + 1
        out.append((k, np.split(ix, cut)))
    return out


def turned(y, rings, rng):
    """In each ring bout j takes the marks of bout j+k; a change inside a bout moves as a share."""
    z = y.copy()
    for _, bouts in rings:
        k = int(rng.integers(len(bouts)))
        for j, b in enumerate(bouts):
            src = y[bouts[(j + k) % len(bouts)]]
            z[b] = src[np.floor((np.arange(len(b)) + .5) * len(src) / len(b)).astype(int)]
    return z


def fit_predict(G, Y, fold, drop):
    """Least-squares support vector machine: solve [[0, 1'], [1, G + I/10]] for every set of marks at once."""
    hit = np.zeros(Y.shape, bool)
    for f in range(fold.max() + 1):
        te = np.flatnonzero(fold == f)
        gone = set(te.tolist())
        for i in te:
            gone.update(drop[i])
        tr = np.array([i for i in range(len(fold)) if i not in gone])
        m = len(tr)
        A = np.ones((m + 1, m + 1))
        A[0, 0] = 0
        A[1:, 1:] = G[np.ix_(tr, tr)] + np.eye(m) / 10
        w = np.linalg.solve(A, np.vstack([np.zeros(Y.shape[1]), 2.0 * Y[tr] - 1]))
        hit[te] = (G[np.ix_(te, tr)] @ w[1:] + w[0] > 0) == (Y[te] == 1)
    return hit


def balanced(hit, Y):
    return 50 * ((hit & (Y == 1)).sum(0) / (Y == 1).sum(0) + (hit & (Y == 0)).sum(0) / (Y == 0).sum(0))


def parts(unit, k, rng):
    """Whole units into k parts of about equal size."""
    size = collections.Counter(unit.tolist())
    order = sorted(size, key=lambda u: (-size[u], rng.random()))
    load, where = [0] * k, {}
    for u in order:
        j = min(range(k), key=lambda q: (load[q], q))
        where[u] = j
        load[j] += size[u]
    return np.array([where[u] for u in unit.tolist()])


def gram(X):
    sd = X.std(0)
    Z = (X - X.mean(0)) / np.where(sd > 0, sd, 1)
    return np.exp(-((Z[:, None] - Z[None]) ** 2).sum(2))


def label(groups_, n):
    u = np.zeros(n, int)
    for i, b in enumerate(b for _, bouts in groups_ for b in bouts):
        u[b] = i
    return u


def test(name, X, Y, unit, drop_random, drop_unit, k, deals, seed=0, quiet=False):
    G, res = gram(X), []
    for d in range(deals):
        rng = np.random.default_rng([SEED, seed, d])
        res.append((balanced(fit_predict(G, Y, rng.permutation(len(Y)) % k, drop_random), Y),
                    balanced(fit_predict(G, Y, parts(unit, k, rng), drop_unit), Y)))
    r = np.mean(res, 0)
    p = [(1 + (v[1:] >= v[0] - 1e-9).sum()) / v.size for v in r]
    if not quiet:
        cells = [f"true {v[0]:.1f}  moved {np.median(v[1:]):.1f} ({np.quantile(v[1:], .025):.1f} to {np.quantile(v[1:], .975):.1f})  p {q:.3f}" for v, q in zip(r, p)]
        print(f"{name}\n  random test codas   {cells[0]}\n  whole units out     {cells[1]}", flush=True)
    return p


def main():
    rows, mode = read(sys.argv[1]), sys.argv[2]
    D = Data(rows)
    per_tag, per_tag_300 = groups(D.tag, D.t, 60), groups(D.tag, D.t, 300)
    none, twin = [[] for _ in range(D.n)], [[] for _ in range(D.n)]
    for a, b in D.twins:
        twin[a].append(b)
        twin[b].append(a)
    stretch = label(per_tag_300, D.n)
    joint = groups(D.date, D.abs, 60)
    joint_stretch = label(groups(D.date, D.abs, 300), D.n)
    a3 = int(sys.argv[3]) if len(sys.argv) > 3 else None
    deals = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    if mode == "counts":
        same = [D.y[a] == D.y[b] for a, b in D.twins]
        runs = sum(1 + int((np.diff(D.y[D.tag == g]) != 0).sum()) for g in dict.fromkeys(D.tag))
        pairs = [np.diff(D.y[D.tag == g]) == 0 for g in dict.fromkeys(D.tag)]
        print(f"codas {D.n}, noise {D.y.sum()}, quiet {(D.y == 0).sum()}, dates {len(set(D.date))}, records {len(set(D.tag))}, runs of one mark {runs}")
        print(f"bouts {sum(len(b) for _, b in per_tag)}, with both marks {sum(len(set(D.y[i])) > 1 for _, b in per_tag for i in b)}, stretches {stretch.max() + 1}, "
              f"next coda has the same mark {100 * np.concatenate(pairs).mean():.1f}%")
        print(f"codas with a twin on another tag {sum(map(bool, twin))}, twin pairs {len(same)}, same mark in {sum(same)}")
        multi = [d for d in dict.fromkeys(D.date) if len(set(D.tag[D.date == d])) > 1]
        print(f"dates with two or three tags {len(multi)}: {np.isin(D.date, multi).sum()} codas, {D.y[np.isin(D.date, multi)].sum()} of the {D.y.sum()} noise codas")
        for d, g, best, use in D.offsets:
            print(f"  clock of {g} on {d}:", f"{best[0]} of {best[2]} twin pairs with {best[3]} agree on {best[1]:+.0f} s" if best else "no twins", "" if use else "-> tag-on time kept")
        clocked = [(d, [g for g in dict.fromkeys(D.tag[D.date == d]) if g == D.tag[D.date == d][0] or any(o[1] == g and o[3] for o in D.offsets)]) for d in multi]
        real = [(a, b) for a, b in D.twins if any(D.tag[a] in g and D.tag[b] in g for _, g in clocked) and abs(D.abs[a] - D.abs[b]) <= 3]
        print(f"twin pairs at the same time on a clock set by twins {len(real)}, different marks in {sum(D.y[a] != D.y[b] for a, b in real)}")
        for wide in (10, 60):
            near = agree = chance = 0
            for d, tags in clocked:
                if len(tags) < 2:
                    continue
                ix = np.flatnonzero((D.date == d) & np.isin(D.tag, tags))
                got = []
                for i in ix:
                    o = ix[(D.tag[ix] != D.tag[i])]
                    o = o[abs(D.abs[o] - D.abs[i]) <= wide]
                    if len(o):
                        got.append((D.tag[i] == tags[0], D.y[i], D.y[o[np.argmin(abs(D.abs[o] - D.abs[i]))]]))
                got = np.array(got, int)
                n, same_ = len(got), int((got[:, 1] == got[:, 2]).sum())
                ex = 0
                for side in (0, 1):
                    q = got[got[:, 0] == side]
                    p1, p2 = q[:, 1].mean(), q[:, 2].mean()
                    ex += len(q) * (p1 * p2 + (1 - p1) * (1 - p2))
                near, agree, chance = near + n, agree + same_, chance + ex
                print(f"  {d} {'/'.join(tags)}, codas with a coda on the other tag within {wide} s: {n}, same mark {same_}, if the marks were unrelated {ex:.0f}")
            print(f"  all three dates: {near}, same mark {agree} ({100 * agree / near:.0f}%), if unrelated {chance:.0f}")
        print(f"bouts on one clock per date {sum(len(b) for _, b in joint)}, stretches {joint_stretch.max() + 1}")
    if mode in ("main", "dates"):
        draws = a3 or 999
        rng = np.random.default_rng([SEED, 1])
        own = np.column_stack([D.y] + [turned(D.y, per_tag, rng) for _ in range(draws)])
        tog = np.column_stack([D.y] + [turned(D.y, joint, rng) for _ in range(draws)])
    if mode == "main":
        test("planned: each record turned on its own, twins dropped only with stretches out", D.X, own, stretch, none, twin, 10, deals)
    if mode == "dates":
        test("each record turned on its own, twins dropped in both", D.X, own, joint_stretch, twin, twin, 10, deals)
        test("tags of a date turned together, planned splits", D.X, tog, stretch, none, twin, 10, deals)
        test("tags of a date turned together, twins dropped in both, stretches cut on the date's clock", D.X, tog, joint_stretch, twin, twin, 10, deals)
        test("tags of a date turned together, second score with whole dates out", D.X, tog, np.unique(D.date, return_inverse=True)[1], twin, none, 13, 1)
    if mode == "depth":
        by_depth(D, per_tag, stretch, none, twin, a3 or 999, deals, sys.argv[5])
    if mode == "false":
        invented(D, per_tag, joint, stretch, none, twin, a3 or 200)


def by_depth(D, per_tag, stretch, none, twin, draws, deals, folder):
    from scipy.io import loadmat
    P = np.zeros((D.n, 2))
    for g in dict.fromkeys(D.tag):
        ix = np.flatnonzero(D.tag == g)
        m = loadmat(glob.glob(f"{folder}/sw{D.date[ix[0]][2:4]}_{g[2:]}prh*.mat")[0], variable_names=["p", "fs"])
        fs, p = float(m["fs"].flat[0]), m["p"].ravel()
        for i in ix:
            j = min(int(D.t[i] * fs), len(p) - 1)
            a, b = max(0, int(j - fs)), min(len(p) - 1, int(j + fs))
            P[i] = p[j], abs(p[b] - p[a]) * fs / (b - a)
    bouts = [b for _, bs in per_tag for b in bs]
    dep, spd = (np.array([np.median(P[b, c]) for b in bouts]) for c in (0, 1))

    def rings(cls):
        out, q = [], 0
        for g, bs in per_tag:
            c = cls[q:q + len(bs)]
            q += len(bs)
            out += [(g, [b for b, x in zip(bs, c) if x == k]) for k in sorted(set(c.tolist()))]
        return out

    def run(name, cls, n, d, seed=0, quiet=False):
        rng = np.random.default_rng([SEED, 5, seed])
        Y = np.column_stack([D.y] + [turned(D.y, rings(cls), rng) for _ in range(n)])
        return test(name, D.X, Y, stretch, none, twin, 10, d, seed, quiet)

    run("like depth, cut 25 m", (dep >= 25).astype(int), draws, deals)
    fine = (dep >= 25) + 2 * (spd >= .5)
    run("like depth and speed, cuts 25 m and 0.5 m/s", fine, draws, deals)
    for a, b in ((25, .3), (25, .7), (25, 1.), (10, .5), (50, .5), (100, .5)):
        run(f"like depth and speed, cuts {a} m and {b} m/s", (dep >= a) + 2 * (spd >= b), draws, deals)
    ps = []
    for w in range(100):
        rng, c, q = np.random.default_rng([SEED, 6, w]), fine.copy(), 0
        for _, bs in per_tag:
            c[q:q + len(bs)] = rng.permutation(c[q:q + len(bs)])
            q += len(bs)
        ps.append(run("", c, 199, 1, w, True))
    ps = np.array(ps)
    print(f"placebo classes of the same sizes, 100 dealings: median p {np.median(ps[:, 0]):.3f} and {np.median(ps[:, 1]):.3f}; both at most .05 in {(ps.max(1) <= .05).sum()}; "
          f"both above .05 in {(ps.min(1) > .05).sum()}")


def invented(D, per_tag, joint, stretch, none, twin, worlds):
    """No reaction to anything. A bout has a mix of six forms and its own fine timing."""
    form = np.array([[5, .28, .29, .19, .14], [5, .08, .08, .08, .08], [5, .19, .19, .20, .20], [4, .2, .2, .2, 0], [8, .09, .09, .09, .09], [6, .12, .13, .16, .2]])
    for name, rings in (("tags of a date have their own habits", per_tag), ("tags calling in the same minutes share their habits", joint)):
        count = collections.Counter()
        for w in range(worlds):
            rng = np.random.default_rng([SEED, 9, w])
            X, habit = np.zeros((D.n, 6)), {}
            for key, bouts in rings:
                h = habit.setdefault(D.date[bouts[0][0]], rng.dirichlet(np.full(6, .7)))
                for b in bouts:
                    f = form[rng.choice(6, len(b), p=rng.dirichlet(h * .1 + 1e-3))]
                    gaps = f[:, 1:] * np.exp(rng.normal(0, .05, 4) + rng.normal(0, .01, (len(b), 4)))
                    X[b] = np.column_stack([f[:, 0], gaps.sum(1) * np.maximum(1, (f[:, 0] - 1) / 4), gaps])
            for a, b in D.twins:
                X[b] = X[a]
            for turn, r in (("own", per_tag), ("together", joint)):
                Y = np.column_stack([D.y] + [turned(D.y, r, rng) for _ in range(199)])
                p = test("", X, Y, stretch, none, twin, 5, 1, w, True)
                count[turn, "yes"] += max(p) <= .05
                count[turn, "random"] += p[0] <= .05
                count[turn, "stretch"] += p[1] <= .05
        print(f"{name}, {worlds} data sets without any reaction")
        for turn, text in (("own", "records turned on their own (the plan)"), ("together", "tags of a date turned together")):
            print(f"  {text}: YES {count[turn, 'yes']}, random part alone {count[turn, 'random']}, stretch part alone {count[turn, 'stretch']}", flush=True)


main()
