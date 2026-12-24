"""Checks chosen AFTER the frozen score. See posthoc.txt and the result page.

  python3 -I posthoc.py depth  Results.xlsx <folder with the S06 sw*prh*.mat files> [draws]
  python3 -I posthoc.py power  Results.xlsx <same folder> [data sets] [settings]
  python3 -I posthoc.py robust Results.xlsx [draws]
  python3 -I posthoc.py recipes Results.xlsx
  python3 -I posthoc.py records Results.xlsx
  python3 -I posthoc.py published Results.xlsx [splits]

Added after the review of 24 December 2026: the last three settings of "power", and "published".
"""
import glob
import importlib.util
import json
import os
import re
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("noise_codas", os.path.join(os.path.dirname(os.path.abspath(__file__)), "noise_codas.py"))
nc = importlib.util.module_from_spec(spec)
sys.modules["noise_codas"] = nc
spec.loader.exec_module(nc)
FAST = 0.5              # metres per second, chosen here
SHALLOW = 25.0          # metres, the cut used by T-345 before this work


def show(**k):
    print(json.dumps(k), flush=True)


def depths(rows, folder):
    """Depth and vertical speed (m/s, over 2 s) of the tag at the start of each coda."""
    from scipy.io import loadmat
    out = np.full((len(rows), 2), np.nan)
    for g in dict.fromkeys(r["tag"] for r in rows):
        yr, rest = str(rows[[r["tag"] for r in rows].index(g)]["date"])[2:4], g[2:]
        path = glob.glob(os.path.join(folder, f"sw{yr}_{rest}prh*.mat"))[0]
        m = loadmat(path, variable_names=["p", "fs"])
        fs, p = float(m["fs"].flat[0]), m["p"].ravel().astype(float)
        for i, r in enumerate(rows):
            if r["tag"] == g:
                j = min(int(r["t"] * fs), len(p) - 1)
                a, b = max(0, int(j - fs)), min(len(p) - 1, int(j + fs))
                out[i] = p[j], abs(p[b] - p[a]) / ((b - a) / fs)
    return out


def depth_maps(lay, deep_bout):
    """Like Layout.turn, but a bout takes its marks only from bouts of the same tag and depth class."""
    cells = []
    for g in dict.fromkeys(lay.tag):
        for d in range(4):
            ix = np.flatnonzero((lay.tag == g) & (deep_bout == d))
            if len(ix):
                parts = [ix[lay.bout[ix] == b] for b in np.unique(lay.bout[ix])]
                order = np.concatenate(parts)
                cells.append((order, [np.concatenate([
                    src[((np.arange(len(p)) + .5) / len(p) * len(src)).astype(int)]
                    for p, src in zip(parts, parts[k:] + parts[:k])]) for k in range(len(parts))]))
    return cells


def sham_in(cells, y, rng):
    s = y.copy()
    for ix, maps in cells:
        s[ix] = y[maps[rng.integers(len(maps))]]
    return s


def bout_class(lay, dep):
    med = np.array([np.nanmedian(dep[lay.bout == b]) for b in range(lay.bout.max() + 1)])
    return (med >= SHALLOW).astype(int)[lay.bout]


def compare(name, X, lay, draw, draws, seed=0, deals=nc.DEALS, k=10, quiet=False):
    rng = np.random.default_rng([nc.SEED, 21, seed])
    Y = np.column_stack([lay.y] + [draw(rng) for _ in range(draws)])
    a, b = (v[2] for v in nc.both(X, Y, lay, k, seed, deals))
    v, pr, ps, sh = nc.verdict(a[0], a[1:], b[0], b[1:])
    q = lambda x: [round(float(z), 1) for z in np.quantile(x, [.025, .5, .975])]
    if not quiet:
        show(row=name, codas=len(lay.y), random=round(float(a[0]), 1), random_moved=q(a[1:]), p_random=round(float(pr), 4), share=round(float(sh), 2),
             stretch=round(float(b[0]), 1), stretch_moved=q(b[1:]), p_stretch=round(float(ps), 4), by_rule=v)
    return v, pr, ps


def one_published(job):
    """One split. 'program' follows PredictVessel2.m, 'paper' follows section 2.2.3 of the text."""
    from sklearn.model_selection import StratifiedKFold, cross_val_score
    from sklearn.svm import SVC
    X, y, way, thin, s = job
    rng = np.random.default_rng([nc.SEED, 51, s])
    te = np.zeros(len(y), bool)
    for c in (0, 1):
        ix = rng.permutation(np.flatnonzero(y == c))
        te[ix[:int(np.ceil((.1 if way == "program" else .2) * len(ix)))]] = True
    tr = rng.permutation(np.flatnonzero(~te))
    if way == "program":
        tr = tr[int(.25 * len(tr)):]                             # the program sets a quarter aside and does not train on it
    if thin:                                                     # one noise coda for three quiet ones in training
        a, b = tr[y[tr] == 1], tr[y[tr] == 0]
        tr = rng.permutation(np.concatenate([a[:len(b) // 3], b]))
    if way == "paper":
        X = (X - X[tr].mean(0)) / X[tr].std(0)                   # the program leaves the features as they are
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    best = (-1,)
    for _ in range(40):
        cost, scale = 10 ** rng.uniform(-3, 3), 10 ** rng.uniform(-3, 3)
        make = lambda n: SVC(C=cost, gamma=min(1 / scale ** 2, 1e6), max_iter=n)
        v = cross_val_score(make(200000), X[tr], y[tr], cv=cv).mean()
        if v > best[0]:
            best = v, make(2000000)
    return nc.rates(y[te, None], best[1].fit(X[tr], y[tr]).predict(X[te])[:, None])[:, 0]


def published(F, y, splits):
    import warnings
    from concurrent.futures import ProcessPoolExecutor
    warnings.filterwarnings("ignore")
    with ProcessPoolExecutor(3) as ex:
        for way, thin in (("program", False), ("paper", False), ("paper", True)):
            for cols in (6, 10):
                res = np.array(list(ex.map(one_published, [(F[:, :cols], y, way, thin, s) for s in range(splits)])))
                show(row=f"as the {way} describes, {cols} features" + (", training codas thinned to 1 noise for 3 quiet" if thin else ""), splits=splits,
                     noise_quiet_mean=[round(float(x), 1) for x in res.mean(0)], best_split=round(float(res[:, 2].max()), 1), splits_at_83_or_more=int((res[:, 2] >= 83).sum()))


def main():
    mode, rows = sys.argv[1], nc.load(sys.argv[2])
    lay = nc.Layout(rows, "audio")
    F = np.array([r["f"] for r in rows])
    X = F[:, :6]
    if mode in ("depth", "power"):
        D = depths(rows, sys.argv[3])
        deep = bout_class(lay, D[:, 0])
        cells = depth_maps(lay, deep)
        med = np.array([np.median(D[lay.bout == b, 1]) for b in range(lay.bout.max() + 1)])
        fast = (med >= FAST).astype(int)[lay.bout]
        fine = depth_maps(lay, deep + 2 * fast)
        free = sum(len(ix) for ix, m in cells if len(set(lay.y[ix])) == 2)
    if mode == "depth":
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 999
        for v in (0, 1):
            m = lay.y == v
            show(row=["quiet", "noise"][v], codas=int(m.sum()), median_depth=round(float(np.nanmedian(D[m, 0])), 1), median_speed=round(float(np.nanmedian(D[m, 1])), 2),
                 share_in_deep_bouts=round(float(deep[m].mean()), 3))
        show(row="codas in a tag and depth class with both marks", codas=free, missing_depth=int(np.isnan(D).any(1).sum()))
        Z = np.column_stack([np.log1p(np.maximum(np.nan_to_num(D[:, 0]), 0) / 10), np.nan_to_num(D[:, 1])])
        compare("depth and speed only, marks moved in the record", Z, lay, lay.sham, n)
        compare("six coda features, marks moved in the record (the main row again)", X, lay, lay.sham, n)
        compare("six coda features, marks moved between bouts of like depth", X, lay, lambda r: sham_in(cells, lay.y, r), n)
        compare("depth and speed only, marks moved between bouts of like depth", Z, lay, lambda r: sham_in(cells, lay.y, r), n)
        show(row="codas in a tag, depth and speed class with both marks", codas=sum(len(ix) for ix, m in fine if len(set(lay.y[ix])) == 2))
        compare("six coda features, marks moved between bouts of like depth and like speed", X, lay, lambda r: sham_in(fine, lay.y, r), n)
        forms = lambda m: {k: round(float(v), 3) for k, v in {"clicks 5": np.mean(X[m, 0] == 5), "under 0.6 s": np.mean(X[m, 1] < .6), "mean duration": X[m, 1].mean()}.items()}
        for c, w in ((0, "shallow"), (1, "deep")):
            for v in (0, 1):
                show(row=f"{w} bouts, {['quiet', 'noise'][v]}", codas=int(((deep == c) & (lay.y == v)).sum()), **forms((deep == c) & (lay.y == v)))
        for c, w in ((0, "shallow"), (1, "deep")):
            sub = [r for r, d in zip(rows, deep) if d == c]
            l2 = nc.Layout(sub, "audio")
            compare(f"six coda features, {w} bouts only", np.array([r["f"][:6] for r in sub]), l2, l2.sham, n)
    elif mode == "power":
        n = int(sys.argv[4]) if len(sys.argv) > 4 else 100
        settings = ((0, 0), (.6, 0), (.6, .3), (.6, .5), (.6, .7), (.8, 0), (1, 0), (.6, .15), (0, .15), (0, .3), (0, .5))
        for link, effect in [settings[int(i)] for i in (sys.argv[5] if len(sys.argv) > 5 else range(len(settings)))]:
            res = []
            for s in range(n):
                rng = np.random.default_rng([nc.SEED, 31, s, int(100 * effect), int(link > 0)] + ([int(100 * link)] if link > .6 else []))
                W = nc.world(lay, rng, 1.0, effect)
                if link:                                         # deep fast bouts use form 1 instead, in this share of codas
                    hit = np.flatnonzero((deep == 1) & (fast == 1) & (rng.random(len(rows)) < link))
                    W[hit, 0] = nc.TYPES[1, 0]
                    W[hit, 2:] = nc.TYPES[1, 1:] * np.exp(rng.normal(0, .03, (len(hit), 4)))
                    W[hit, 1] = W[hit, 2:].sum(1)
                    if effect:                                   # a reaction: form 1 becomes form 2 in noise
                        go = np.flatnonzero((lay.y == 1) & (rng.random(len(rows)) < effect))
                        W[go, 0] = nc.TYPES[2, 0]
                        W[go, 2:] = nc.TYPES[2, 1:] * np.exp(rng.normal(0, .03, (len(go), 4)))
                        W[go, 1] = W[go, 2:].sum(1)
                a = compare("", W, lay, lay.sham, 199, s, 1, 5, True)
                b = compare("", W, lay, lambda r: sham_in(cells, lay.y, r), 199, s, 1, 5, True)
                c = compare("", W, lay, lambda r: sham_in(fine, lay.y, r), 199, s, 1, 5, True)
                res.append([a[0] == "YES", b[0] == "YES", c[0] == "YES", c[1] <= .05, c[2] <= .05])
            m = np.mean(res, 0)
            show(deep_fast_codas_of_one_form=link, noise_codas_changed=effect, data_sets=n, planned_rule_yes=round(float(m[0]), 3), like_depth_yes=round(float(m[1]), 3),
                 like_depth_and_speed_yes=round(float(m[2]), 3), its_random_part=round(float(m[3]), 3), its_stretch_part=round(float(m[4]), 3))
    elif mode == "records":
        K = nc.kernel(X)
        P = np.mean([nc.predict(K, lay.y[:, None], nc.stretch_folds(lay.stretch, 10, np.random.default_rng([nc.SEED, 1, 0, d])), lay.twin)[:, 0] for d in range(nc.DEALS)], 0)
        ok = np.where(lay.y == 1, P, 1 - P)
        for g in dict.fromkeys(lay.tag):
            a, b = (lay.tag == g) & (lay.y == 1), (lay.tag == g) & (lay.y == 0)
            show(date=str(lay.date[lay.tag == g][0]), record=str(g), noise=int(a.sum()), right_noise=round(float(100 * ok[a].mean()), 1) if a.any() else None,
                 quiet=int(b.sum()), right_quiet=round(float(100 * ok[b].mean()), 1) if b.any() else None)
    elif mode == "robust":
        n = int(sys.argv[3]) if len(sys.argv) > 3 else 499
        both_marks = {g for g in lay.tag if len(set(lay.y[lay.tag == g])) == 2}
        big = {}
        for g in both_marks:
            d = lay.date[lay.tag == g][0]
            if d not in big or (lay.tag == g).sum() > (lay.tag == big[d]).sum():
                big[d] = g
        sets = [("only records with both marks", lambda r: r["tag"] in both_marks), ("one record per date, the largest with both marks", lambda r: r["tag"] in big.values())]
        sets += [(f"without {g}", lambda r, g=g: r["tag"] != g) for g in sorted(both_marks)]
        for name, keep in sets:
            sub = [r for r in rows if keep(r)]
            l2 = nc.Layout(sub, "audio")
            compare(name, np.array([r["f"][:6] for r in sub]), l2, l2.sham, n)
        compare("click count only", X[:, :1], lay, lay.sham, n)
        compare("duration only", X[:, 1:2], lay, lay.sham, n)
        dates = nc.Layout(rows, "audio")
        dates.stretch = np.unique(lay.date, return_inverse=True)[1]
        compare("second score: whole dates kept out instead of stretches", X, dates, lay.sham, n, k=13)
    elif mode == "published":
        published(F, lay.y, int(sys.argv[3]) if len(sys.argv) > 3 else 30)
    else:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.neighbors import KNeighborsClassifier
        from sklearn.svm import SVC
        A = F.copy()
        make = {"nearest coda": lambda: KNeighborsClassifier(1), "random forest": lambda: RandomForestClassifier(300, random_state=0, n_jobs=3),
                "random forest, classes weighted": lambda: RandomForestClassifier(300, class_weight="balanced_subsample", min_samples_leaf=3, random_state=0, n_jobs=3)}
        for g in (10, 100, 1000):
            for w in (None, "balanced"):
                make[f"support vector machine, cost 100, gamma {g}, weights {w}"] = lambda g=g, w=w: SVC(C=100, gamma=g, class_weight=w)
        for cols, name in ((6, "six features"), (10, "ten features")):
            Z = (A[:, :cols] - A[:, :cols].mean(0)) / A[:, :cols].std(0)
            for m, f in make.items():
                res = []
                for s in range(3):
                    fold = nc.random_folds(len(lay.y), 10, np.random.default_rng([nc.SEED, 41, s]))
                    for j in range(10):
                        te = fold == j
                        p = f().fit(Z[~te], lay.y[~te]).predict(Z[te])
                        res.append(nc.rates(lay.y[te, None], p[:, None])[:, 0])
                res = np.array(res)
                show(row=f"{m}, {name}", noise_quiet_mean=[round(float(x), 1) for x in res.mean(0)], best_of_30_splits=round(float(res[:, 2].max()), 1))


if __name__ == "__main__":
    main()
