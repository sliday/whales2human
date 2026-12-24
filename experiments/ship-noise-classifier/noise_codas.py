"""Does a coda tell that a ship is near, or only which stretch of recording it is from?

Read experiments/ship-noise-classifier/plan.md first. Needs numpy, scipy, scikit-learn, openpyxl.

  python3 -I noise_codas.py structure Results.xlsx
  python3 -I noise_codas.py simulate  Results.xlsx --worlds 400 --jobs 3
  python3 -I noise_codas.py score     Results.xlsx codasp_w_urn.csv

"structure" and "simulate" never read a click interval, a duration or a pulse interval
except to find codas that were entered twice.
"""
import argparse
import collections
import csv
import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.linalg import cho_factor, cho_solve

SHA = {
    "xlsx": "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29",
    "csv": "7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a",
}
SEG_GAP, STRETCH_GAP = 60.0, 300.0      # seconds
C, GAMMA = 10.0, 1.0                    # fixed before scoring, features standardised
SIX = ["nClicks", "Duration", "ICI1", "ICI2", "ICI3", "ICI4"]
PULSE = ["IPI1", "IPI2", "IPI3", "IPI4"]
SEED = 20261223
DEALS = 2                               # ways to deal codas into ten parts, same for true and sham labels


def check(path, key):
    got = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if got != SHA[key]:
        sys.exit(f"{path}: checksum {got} is not the version in the plan")


def number(x):
    """The file marks a missing gap or pulse interval with 0; text cells become 0 too."""
    return float(x) if isinstance(x, (int, float)) else 0.0


def load(path):
    import openpyxl
    check(path, "xlsx")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)

    def rows(sheet):
        it = book[sheet].iter_rows(values_only=True)
        head = next(it)
        for r in it:
            yield dict(zip(head, r))
    ais = {}
    for r in rows("codaswithouturn"):
        ais.setdefault(r["codaNUM2018"], r["AIS_Data"])
    out = []
    for r in rows("allcodas"):
        if r["URN"] in (0, 1) and r["Focal"] == 1:
            out.append(dict(
                key=r["codaNUM2018"], date=str(r["Date"])[:10], tag=r["Tag"], whale=r["Name"],
                t=float(r["TsTo"]), noise=int(r["URN"]), ais=int(ais.get(r["codaNUM2018"]) == 1),
                f=[number(r[k]) for k in SIX + PULSE]))
    out.sort(key=lambda d: (d["date"], d["tag"], d["t"], d["key"]))
    return out


class Layout:
    """Who, when and which label. Nothing about how a coda sounds, except the list of twins."""

    def __init__(self, rows, label):
        self.y = np.array([r["noise"] if label == "audio" else int(r["noise"] or r["ais"]) for r in rows])
        self.tag = np.array([r["tag"] for r in rows])
        self.date = np.array([r["date"] for r in rows])
        self.t = np.array([r["t"] for r in rows])
        n = len(rows)
        new_tag = np.r_[True, self.tag[1:] != self.tag[:-1]]
        gap = np.r_[np.inf, np.diff(self.t)]
        self.seg = np.cumsum(new_tag | (gap > SEG_GAP) | np.r_[True, self.y[1:] != self.y[:-1]]) - 1
        self.bout = np.cumsum(new_tag | (gap > SEG_GAP)) - 1
        self.stretch = np.cumsum(new_tag | (gap > STRETCH_GAP)) - 1
        first = np.r_[True, self.seg[1:] != self.seg[:-1]]
        self.seg_y, self.seg_tag = self.y[first], self.tag[first]     # counts only
        # twins: one coda entered on two tags of one date (same clicks, first four gaps within 2 ms)
        f = np.array([r["f"][:6] for r in rows])
        self.twin = [[] for _ in range(n)]
        for d in set(self.date):
            ix = np.flatnonzero(self.date == d)
            for a in ix:
                for b in ix[self.tag[ix] != self.tag[a]]:
                    if f[a, 0] == f[b, 0] and np.abs(f[a, 2:6] - f[b, 2:6]).max() <= 0.002:
                        self.twin[a].append(b)

        # turn[tag][k]: for each coda of the tag, the coda whose mark it takes when each bout
        # takes over the marks of the bout k places later. A bout in which the noise starts or
        # stops hands on the point of change as a share of its codas.
        self.turn = {}
        for g in dict.fromkeys(self.tag):
            ix = np.flatnonzero(self.tag == g)
            parts = [ix[self.bout[ix] == b] for b in np.unique(self.bout[ix])]
            self.turn[g] = ix, [np.concatenate([
                src[((np.arange(len(p)) + .5) / len(p) * len(src)).astype(int)]
                for p, src in zip(parts, parts[k:] + parts[:k])]) for k in range(len(parts))]

    def sham(self, rng):
        """Turn the row of bouts of each tag by its own random number of places (0 included)."""
        s = self.y.copy()
        for ix, maps in self.turn.values():
            s[ix] = self.y[maps[rng.integers(len(maps))]]
        return s

    def step(self, k):
        s = self.y.copy()
        for ix, maps in self.turn.values():
            s[ix] = self.y[maps[k % len(maps)]]
        return s


def random_folds(n, k, rng):
    return rng.permutation(n) % k


def stretch_folds(groups, k, rng):
    """Whole stretches, largest first (ties at random), each into the emptiest part."""
    size = collections.Counter(groups.tolist())
    ids = rng.permutation(np.unique(groups)).tolist()
    room, where = np.zeros(k), {}
    for g in sorted(ids, key=lambda g: -size[g]):
        j = int(np.argmin(room))
        where[g] = j
        room[j] += size[g]
    return np.array([where[g] for g in groups.tolist()])


def kernel(X):
    sd = X.std(0)
    Z = (X - X.mean(0)) / np.where(sd == 0, 1, sd)
    q = (Z ** 2).sum(1)
    return np.exp(-GAMMA * np.maximum(q[:, None] + q[None] - 2 * Z @ Z.T, 0))


def predict(K, Y, fold, twin=None):
    """Least-squares support vector machine. Y: codas x label sets. One solve serves them all."""
    out = np.zeros(Y.shape, int)
    K, S = K.astype(np.float32), (2 * Y - 1).astype(np.float32)
    for j in np.unique(fold):
        te = fold == j
        tr = ~te
        if twin is not None:
            for a in np.flatnonzero(te):
                tr[twin[a]] = False
        A = K[np.ix_(tr, tr)]
        A[np.diag_indices_from(A)] += 1 / C
        one = np.ones((tr.sum(), 1), np.float32)
        sol = cho_solve(cho_factor(A, lower=True, overwrite_a=True, check_finite=False), np.hstack([one, S[tr]]), check_finite=False)
        bias = sol[:, 1:].sum(0) / sol[:, 0].sum()
        alpha = sol[:, 1:] - sol[:, :1] * bias
        out[te] = K[np.ix_(te, tr)] @ alpha + bias > 0
    return out


def predict_svm(X, Y, fold, twin=None):
    from sklearn.svm import SVC
    out = np.zeros(Y.shape, int)
    sd = X.std(0)
    Z = (X - X.mean(0)) / np.where(sd == 0, 1, sd)
    for j in np.unique(fold):
        te = fold == j
        tr = ~te
        if twin is not None:
            for a in np.flatnonzero(te):
                tr[twin[a]] = False
        for m in range(Y.shape[1]):
            out[te, m] = SVC(C=C, gamma=GAMMA).fit(Z[tr], Y[tr, m]).predict(Z[te])
    return out


def rates(Y, P):
    """Per label set: share right among noise codas, among quiet codas, and their mean."""
    hit = Y == P
    tp = 100 * (hit & (Y == 1)).sum(0) / (Y == 1).sum(0)
    tn = 100 * (hit & (Y == 0)).sum(0) / (Y == 0).sum(0)
    return np.array([tp, tn, (tp + tn) / 2])


def both(X, Y, lay, k, seed, deals, svm=False):
    """Scores with codas dealt at random, and with whole stretches kept out. Shape 3 x label sets."""
    M = X if svm else kernel(X)
    f = predict_svm if svm else predict
    a, b = [], []
    for d in range(deals):
        rng = np.random.default_rng([SEED, 1, seed, d])
        a.append(rates(Y, f(M, Y, random_folds(len(Y), k, rng))))
        b.append(rates(Y, f(M, Y, stretch_folds(lay.stretch, k, rng), lay.twin)))
    return np.mean(a, 0), np.mean(b, 0)


def p_value(true, sham):
    return (1 + np.sum(np.asarray(sham) >= true - 1e-9)) / (1 + len(sham))


def verdict(true_r, sham_r, true_s, sham_s):
    pr, ps = p_value(true_r, sham_r), p_value(true_s, sham_s)
    share = (np.median(sham_r) - 50) / (true_r - 50) if true_r > 50 else np.inf
    if pr <= 0.05 and ps <= 0.05:
        v = "YES"
    elif pr > 0.05 and ps > 0.05 and share >= 2 / 3:
        v = "NO"
    else:
        v = "UNDECIDED"
    return v, pr, ps, share


# ---------------------------------------------------------------- made-up whales

TYPES = np.array([  # clicks and first four gaps in seconds of six invented coda forms
    [5, .28, .29, .19, .14], [5, .08, .08, .08, .08], [5, .19, .19, .20, .20],
    [4, .20, .20, .20, .00], [8, .09, .09, .09, .09], [6, .12, .13, .16, .20]])


def world(lay, rng, sticky, effect):
    """Codas of whales that have habits and never react to ships unless effect > 0.

    sticky 0: a bout draws its forms from the habits of its date, nothing else is shared.
    sticky 1: a bout keeps to one or two forms and has its own fine timing (each gap off by
    5%), which drifts from bout to bout, against 1% scatter between codas of one bout.
    effect: chance that a coda made in noise is swapped for form 1 and spoken 5% faster."""
    n = len(lay.y)
    habit = {g: rng.dirichlet(np.ones(6) * 0.7) for g in dict.fromkeys(lay.date)}
    X = np.zeros((n, 6))
    drift, last = np.zeros(4), None
    for b in np.unique(lay.bout):
        ix = np.flatnonzero(lay.bout == b)
        d = lay.date[ix[0]]
        drift = rng.normal(0, .05, 4) if lay.tag[ix[0]] != last else .7 * drift + rng.normal(0, .036, 4)
        last = lay.tag[ix[0]]
        mix = habit[d] if sticky == 0 else rng.dirichlet(habit[d] * (10 ** (1 - 2 * sticky)) + 1e-3)
        k = rng.choice(6, len(ix), p=mix)
        f = np.exp(sticky * drift + rng.normal(0, .03 - .02 * sticky, (len(ix), 4)))
        hit = (lay.y[ix] == 1) & (rng.random(len(ix)) < effect)
        k[hit] = 1
        f[hit] *= 0.95
        X[ix, 0] = TYPES[k, 0]
        X[ix, 2:] = TYPES[k, 1:] * f
        X[ix, 1] = X[ix, 2:].sum(1) * np.maximum(1, (TYPES[k, 0] - 1) / 4)
    for a in range(n):                                          # twins sound the same
        for b in lay.twin[a]:
            if b > a:
                X[b] = X[a]
    return X


def one_world(job):
    lay, sticky, effect, seed, shams = job
    rng = np.random.default_rng([SEED, seed, int(100 * effect), int(100 * sticky)])
    X = world(lay, rng, sticky, effect)
    Y = np.column_stack([lay.y] + [lay.sham(rng) for _ in range(shams)])
    r, g = (v[2] for v in both(X, Y, lay, 5, seed, 1))
    return verdict(r[0], r[1:], g[0], g[1:]) + (r[0], float(np.median(r[1:])), g[0], float(np.median(g[1:])))


def simulate(lay, o_worlds, shams, jobs, cells):
    with ProcessPoolExecutor(jobs) as ex:
        for sticky, effect in cells:
            worlds = o_worlds if effect == 0 else o_worlds // 2
            res = list(ex.map(one_world, [(lay, sticky, effect, i, shams) for i in range(worlds)], chunksize=2))
            v = collections.Counter(r[0] for r in res)
            m = np.array([[float(x) for x in r[1:]] for r in res])
            print(json.dumps(dict(
                sticky=sticky, effect=effect, worlds=worlds,
                yes=v["YES"], no=v["NO"], undecided=v["UNDECIDED"],
                p_random_le_05=int((m[:, 0] <= .05).sum()), p_stretch_le_05=int((m[:, 1] <= .05).sum()),
                random_over_60=int((m[:, 3] > 60).sum()), median_true_random=round(float(np.median(m[:, 3])), 1), median_sham_random=round(float(np.median(m[:, 4])), 1),
                median_true_stretch=round(float(np.median(m[:, 5])), 1), median_sham_stretch=round(float(np.median(m[:, 6])), 1))), flush=True)


# ---------------------------------------------------------------- real codas

def row(name, rows, label, cols, shams, svm=False):
    lay = Layout(rows, label)
    X = np.array([r["f"] for r in rows])[:, cols]
    rng = np.random.default_rng([SEED, 7])
    Y = np.column_stack([lay.y] + [lay.sham(rng) for _ in range(shams)])
    a, b = both(X, Y, lay, 10, 0, 1 if svm else DEALS, svm)
    v, pr, ps, share = verdict(a[2, 0], a[2, 1:], b[2, 0], b[2, 1:])
    q = lambda x: [round(float(z), 1) for z in np.quantile(x, [.025, .5, .975])]
    print(json.dumps(dict(
        row=name, codas=len(rows), noise=int(lay.y.sum()), records=len(set(lay.tag)), bouts=int(lay.bout.max() + 1), stretches=int(lay.stretch.max() + 1),
        random_tp_tn_mean=[round(float(x), 1) for x in a[:, 0]], random_moved=q(a[2, 1:]), p_random=round(float(pr), 4), share_of_excess=round(float(share), 3),
        stretch_tp_tn_mean=[round(float(x), 1) for x in b[:, 0]], stretch_moved=q(b[2, 1:]), p_stretch=round(float(ps), 4),
        verdict=v)), flush=True)


def within_tag(y, v, lay):
    """Noise minus quiet inside each tag, tags weighted by n1*n0/(n1+n0)."""
    num = den = 0.0
    for g in dict.fromkeys(lay.tag):
        m = lay.tag == g
        a, b = v[m & (y == 1)], v[m & (y == 0)]
        if len(a) and len(b):
            w = len(a) * len(b) / (len(a) + len(b))
            num += w * (a.mean() - b.mean())
            den += w
    return num / den if den else 0.0


def simple(name, rows, values, shams):
    lay = Layout(rows, "audio")
    v = np.asarray(values, float)
    rng = np.random.default_rng([SEED, 11])
    t = within_tag(lay.y, v, lay)
    s = np.array([within_tag(lay.sham(rng), v, lay) for _ in range(shams)])
    p = (1 + np.sum(np.abs(s) >= abs(t) - 1e-12)) / (1 + shams)
    print(json.dumps(dict(row=name, codas=len(rows), noise_mean=round(float(v[lay.y == 1].mean()), 4), quiet_mean=round(float(v[lay.y == 0].mean()), 4),
                          within_tag=round(float(t), 4), sham_95=[round(float(x), 4) for x in np.quantile(s, [.025, .975])], p_two_sided=round(float(p), 4))), flush=True)


SPLITS = 10


def tuned(rows, cols, name):
    """Published recipe: 10% of codas kept out at random, kernel settings tuned inside the rest."""
    from sklearn.model_selection import GridSearchCV
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
    lay = Layout(rows, "audio")
    X, y = np.array([r["f"] for r in rows])[:, cols], lay.y
    res = []
    for s in range(SPLITS):
        fold = random_folds(len(y), 10, np.random.default_rng([SEED, 3, s]))
        tr, te = fold != 0, fold == 0
        g = GridSearchCV(make_pipeline(StandardScaler(), SVC(cache_size=100)), {"svc__C": [1, 10, 100], "svc__gamma": [.1, .3, 1, 3]}, cv=4, n_jobs=1)
        res.append(rates(y[te, None], g.fit(X[tr], y[tr]).predict(X[te])[:, None])[:, 0])
    res = np.array(res)
    print(json.dumps(dict(row=name, splits=SPLITS, tp_tn_mean=[round(float(x), 1) for x in res.mean(0)], sd=[round(float(x), 1) for x in res.std(0)])), flush=True)


def score(rows, csv_path, shams):
    check(csv_path, "csv")
    sound = {int(r["codanum"]): r for r in csv.DictReader(open(csv_path, newline=""))}
    for r in rows:
        r["form"] = sound.get(r["key"], {}).get("codatype")
    six, ten, pulse = list(range(6)), list(range(10)), list(range(6, 10))
    tuned(rows, six, "reproduction, six features of the paper")
    tuned(rows, ten, "reproduction, ten features of the code")
    row("MAIN: sound mark, six features", rows, "audio", six, shams)
    row("MAIN with the usual support vector machine, 99 draws", rows, "audio", six, min(99, shams), svm=True)
    row("sound mark, ten features of the code", rows, "audio", ten, shams)
    row("sound mark, pulse intervals only", rows, "audio", pulse, shams)
    row("mark from sound or ship positions, six features", rows, "either", six, shams)
    row("1+1+3 codas only, six features", [r for r in rows if r["form"] == "1+1+3"], "audio", six, shams)
    row("ATWOOD alone, six features", [r for r in rows if r["whale"] == "ATWOOD"], "audio", six, shams)
    row("FORK alone, six features", [r for r in rows if r["whale"] == "FORK"], "audio", six, shams)
    lay = Layout(rows, "audio")
    X = np.array([r["f"] for r in rows])[:, six]
    steps = (-2, -1, 0, 1, 2)
    a, b = both(X, np.column_stack([lay.step(k) for k in steps]), lay, 10, 0, DEALS)
    for i, k in enumerate(steps):
        print(json.dumps(dict(row=f"marks taken from the bout {k:+d} places away", random=round(float(a[2, i]), 1), stretch=round(float(b[2, i]), 1))), flush=True)
    simple("duration in seconds, all codas", rows, [r["f"][1] for r in rows], shams)
    have = [r for r in rows if r["key"] in sound]
    vowel = [r for r in have if sound[r["key"]]["handv"] in ("a", "i")]
    print(json.dumps(dict(row="join", rows=len(rows), in_csv=len(have), hand_label_a_or_i=len(vowel),
                          label_disagrees=sum(int(sound[r["key"]]["URN"]) != r["noise"] for r in have))))
    simple("share of a-codas", vowel, [sound[r["key"]]["handv"] == "a" for r in vowel], shams)
    five = [r for r in vowel if sound[r["key"]]["codatype"] == "1+1+3"]
    simple("share of a-codas, 1+1+3 only", five, [sound[r["key"]]["handv"] == "a" for r in five], shams)
    simple("more than one mismatched click", vowel, [int(sound[r["key"]]["mismatchN"]) > 1 for r in vowel], shams)


def structure(rows):
    for label in ("audio", "either"):
        lay = Layout(rows, label)
        two = [g for g in dict.fromkeys(lay.tag) if len(set(lay.y[lay.tag == g])) == 2]
        mixed = [b for b in np.unique(lay.bout) if len(set(lay.y[lay.bout == b])) == 2]
        run = 1 + np.sum((lay.tag[1:] != lay.tag[:-1]) | (lay.y[1:] != lay.y[:-1]))
        same = np.mean((lay.y[1:] == lay.y[:-1])[lay.tag[1:] == lay.tag[:-1]])
        print(json.dumps(dict(
            label=label, codas=len(rows), noise=int(lay.y.sum()), quiet=int((lay.y == 0).sum()), dates=len(set(lay.date)), tags=len(set(lay.tag)),
            tags_with_both_labels=len(two), codas_on_them=int(np.isin(lay.tag, two).sum()), runs=int(run), segments=int(lay.seg.max() + 1),
            bouts=int(lay.bout.max() + 1), bouts_with_both=len(mixed), codas_in_them=int(np.isin(lay.bout, mixed).sum()),
            stretches=int(lay.stretch.max() + 1), next_coda_same_label=round(float(same), 4), codas_with_a_twin=sum(bool(t) for t in lay.twin))))
        if label == "audio":
            for g in dict.fromkeys(lay.tag):
                m = lay.tag == g
                s = lay.seg_y[lay.seg_tag == g]
                print(" ", lay.date[m][0], g, "codas", m.sum(), "noise", lay.y[m].sum(), "segments", len(s), "in noise", s.sum())


def main():
    a = argparse.ArgumentParser()
    a.add_argument("mode", choices=["structure", "simulate", "score"])
    a.add_argument("xlsx")
    a.add_argument("csv", nargs="?")
    a.add_argument("--worlds", type=int, default=400, help="made-up data sets without an effect; half of it for each effect")
    a.add_argument("--shams", type=int, default=None)
    a.add_argument("--jobs", type=int, default=3)
    a.add_argument("--cells", default="0:0,0.5:0,1:0,1:0.15,1:0.3,1:0.5,1:0.7")
    o = a.parse_args()
    rows = load(o.xlsx)
    if o.mode == "structure":
        structure(rows)
    elif o.mode == "simulate":
        cells = [tuple(map(float, c.split(":"))) for c in o.cells.split(",")]
        simulate(Layout(rows, "audio"), o.worlds, o.shams or 199, o.jobs, cells)
    else:
        score(rows, o.csv, o.shams or 999)


if __name__ == "__main__":
    main()
