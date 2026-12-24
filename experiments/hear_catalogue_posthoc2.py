"""POST HOC after an independent review (2026-12-23) of the Hear . held re-check.

Not in the plan. Written after every result of hear_catalogue.py and
hear_catalogue_posthoc.py had been seen. Adds:
  A. the denominator table: for the frozen rule and for variants of duplicates,
     tag choice, training years, library size and classifier, accuracy on codas
     whose label is in the library and on all 3,933 codas (other labels = miss),
     each with its date-bootstrap 2.5th percentile and the P1 line;
  B. how the S19A labels relate to the catalogue's naming scheme;
  C. how many labelled Pacific codas the scorer's nclicks >= 3 filter removes.
Prints aggregates only. Output saved in hear-catalogue/posthoc2.txt.
Usage: python3 -I hear_catalogue_posthoc2.py DominicaCodas.csv retag.csv pacific_coda_data.csv
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import hear_catalogue as H  # noqa: E402

dom_p, ret_p, pac_p = sys.argv[1], sys.argv[2], sys.argv[3]
H.check(dom_p, "dominica"); H.check(ret_p, "retag"); H.check(pac_p, "pacific")

dom = pd.read_csv(dom_p)
dom["year"] = dom.Date.str[-4:].astype(int)
ret = pd.read_csv(ret_p)
ret["date"] = ret.Date.map(H.norm_date)
gi = H.icis(ret, "nClicks", 40)
gn = ret.nClicks.astype(int).tolist()
lab = ret.guy_coda_type.tolist()
clus = ret.date.tolist()
FEAT = H.features(gi, ret.Duration.values, "full")
ALL = np.ones(len(ret), dtype=bool)


def train_set(y0, y1):
    t = dom[(dom.year >= y0) & (dom.year <= y1) & ~dom.CodaType.str.contains("NOISE")].reset_index(drop=True)
    f = H.features(H.icis(t, "nClicks", 9), t.Duration.values, "full")
    return t, f, t.nClicks.astype(int).tolist()


def points(cat, t, f, tn):
    """Training codas of each click count that the catalogue itself uses."""
    out = {}
    for n, types in cat.by_n.items():
        ii = [i for i, (lb, m) in enumerate(zip(t.CodaType, tn)) if lb in types and m == n]
        out[n] = (np.array([f[i] for i in ii]), np.array([t.CodaType[i] for i in ii], dtype=object))
    return out


def knn(cat, pts, k):
    def pick(x, n):
        if n not in pts:
            return None
        X, y = pts[n]
        d = (((X - x) / cat.scale[n]) ** 2).sum(axis=1)
        idx = np.argsort(d, kind="stable")[:k]
        votes = Counter(y[idx])
        top = max(votes.values())
        return next(y[i] for i in idx if votes[y[i]] == top)  # tie: nearest member wins
    return [pick(x, n) for x, n in zip(FEAT, gn)]


def pooled_cov(cat, pts):
    icov = {}
    for n, (X, y) in pts.items():
        R = np.vstack([X[y == t] - cat.means[t] for t in cat.by_n[n]])
        icov[n] = np.linalg.pinv(R.T @ R / max(len(R) - len(cat.by_n[n]), 1))

    def pick(x, n):
        types = cat.by_n.get(n)
        if not types:
            return None
        return min(types, key=lambda t: (float((x - cat.means[t]) @ icov[n] @ (x - cat.means[t])), t))
    return [pick(x, n) for x, n in zip(FEAT, gn)]


def nearest_mean(cat):
    return [cat.assign(x, n)[0] for x, n in zip(FEAT, gn)]


def p1(acc, lo):
    return "pass" if acc >= 0.90 and lo >= 0.85 else "FAIL"


def line(name, pred, lib, keep=ALL):
    ok = np.array([p == lb for p, lb in zip(pred, lab)])
    inl = keep & np.array([lb in lib for lb in lab])
    res = []
    for m in (inl, keep):
        lo, _ = H.boot(H.by_cluster(ok[m], [c for c, x in zip(clus, m) if x]))
        res.append((int(m.sum()), ok[m].mean(), lo))
    (n1, a1, l1), (n2, a2, l2) = res
    print(f"{name:<46}| {n1:>5} {a1:.4f} {l1:.4f} {p1(a1, l1):<4} | {n2:>5} {a2:.4f} {l2:.4f} {p1(a2, l2)}")


print("A. Denominator table, all post hoc. Columns: codas, accuracy, date-bootstrap 2.5th percentile, P1")
print(f"{'variant':<46}| library-label rows             | all codas (other labels = miss)")
t, f, tn = train_set(2005, 2012)
cat = H.Catalogue(t.CodaType.tolist(), tn, f)
pts = points(cat, t, f, tn)
base = nearest_mean(cat)
line("1 frozen rule (planned, scores library rows)", base, cat.lib)
later = H.dup_mask(ret, gi)
line(f"2 later views dropped ({int(later.sum())} of all rows)", base, cat.lib, ~later)
first_tag = ret.groupby("date").Tag.transform("min")
line("3 first tag per date only (alphabetical)", base, cat.lib, (ret.Tag == first_tag).values)
for y0, y1 in ((2005, 2010), (2009, 2012)):
    tt, ff, nn = train_set(y0, y1)
    c2 = H.Catalogue(tt.CodaType.tolist(), nn, ff)
    line(f"4 train {y0}-{y1} only ({len(c2.lib)} types)", nearest_mean(c2), c2.lib)
c10 = H.Catalogue(t.CodaType.tolist(), tn, f, min_n=10)
line(f"5 library >=10 training codas ({len(c10.lib)} types)", nearest_mean(c10), c10.lib)
line("6 1-nearest neighbour, same features", knn(cat, pts, 1), cat.lib)
line("7 5-nearest neighbours, same features", knn(cat, pts, 5), cat.lib)
line("8 pooled full covariance (LDA-like)", pooled_cov(cat, pts), cat.lib)
le10 = np.array([n <= 10 for n in gn])
line(f"9 codas with <=10 clicks only ({int((~le10).sum())} dropped)", base, cat.lib, le10)

print("\nB. Label scheme")
names = set(dom.CodaType)
gl = sorted(set(lab))
print(f"guy_coda_type uses {len(gl)} names; not a DominicaCodas CodaType name: {sorted(set(gl) - names)}")
for name in ("10i", "10R"):
    ns = [n for n, lb in zip(gn, lab) if lb == name]
    print(f"guy {name}: {len(ns)} codas, clicks {min(ns)} to {max(ns)}, {sum(n > 10 for n in ns)} with more than 10; "
          f"DominicaCodas {name} clicks: {sorted(set(dom.nClicks[dom.CodaType == name]))}")
print(f"DominicaCodas largest click count: {dom.nClicks.max()}")
ins = [(cat.assign(x, n)[0] == lb) for x, n, lb in zip(f, tn, t.CodaType) if lb in cat.lib]
print(f"frozen rule vs its own 2005-2012 training CodaType (in sample, library labels): "
      f"{np.mean(ins):.4f} n={len(ins)}")
late = dom[(dom.year >= 2014) & dom.CodaType.isin(cat.lib)].reset_index(drop=True)
lf = H.features(H.icis(late, "nClicks", 9), late.Duration.values, "full")
okl = [cat.assign(x, int(n))[0] == lb for x, n, lb in zip(lf, late.nClicks, late.CodaType)]
print(f"frozen rule vs DominicaCodas 2014-2016 CodaType (out of sample, library labels): "
      f"{np.mean(okl):.4f} n={len(okl)}")
okg = [p == lb for p, lb in zip(base, lab) if lb in cat.lib]
print(f"frozen rule vs S19A guy_coda_type (library labels): {np.mean(okg):.4f} n={len(okg)}")

print("\nC. Pacific filter")
pac = pd.read_csv(pac_p, low_memory=False)
labd = pac[pac.coda_type.notna()]
print(f"S02 labelled codas {len(labd)}; with fewer than 3 clicks {int((labd.nclicks < 3).sum())}; "
      f"unlabelled rows {int(pac.coda_type.isna().sum())}")
