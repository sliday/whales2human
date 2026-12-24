"""Re-check of Hear . held: freeze the Dominica coda catalogue on 2005-2012
and score it on the 2014-2016 S19A tag codas (labels: guy_coda_type).

Plan: experiments/hear-catalogue/plan.md (committed before this script).
Reads only public CSVs given on the command line; prints aggregates only.
"""
import argparse
import hashlib
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

SHA = {
    "dominica": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "retag": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
}
HEB = {"מרץ": "03", "מאי": "05"}  # March, May
TEMPO_FAMILIES = [["5R1", "5R2", "5R3"], ["4R1", "4R2"], ["7D1", "7D2"], ["1+31", "1+32"]]
NB = 9999


def check(path, key):
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != SHA[key]:
        raise SystemExit(f"{key}: checksum {h} does not match {SHA[key]}")


def icis(df, n_col, max_ici):
    out = []
    for row in df[[n_col] + [f"ICI{i}" for i in range(1, max_ici + 1)]].itertuples(index=False):
        n = int(row[0])
        out.append(np.array(row[1:n], dtype=float))
    return out


def features(ici_list, dur, mode):
    feats = []
    for g, d in zip(ici_list, dur):
        if mode == "full":
            feats.append(np.concatenate([g / d, [np.log(d)]]))
        elif mode == "rhythm":
            feats.append(g / d)
        else:
            feats.append(np.array([np.log(d)]))
    return feats


class Catalogue:
    def __init__(self, labels, ns, feats, min_n=20):
        cnt = Counter(labels)
        self.lib = sorted(t for t, c in cnt.items() if c >= min_n)
        self.type_n = {}
        for t in self.lib:
            self.type_n[t] = Counter(n for lab, n in zip(labels, ns) if lab == t).most_common(1)[0][0]
        self.means, self.scale, self.majority = {}, {}, {}
        by_n = defaultdict(list)
        for t in self.lib:
            by_n[self.type_n[t]].append(t)
        self.by_n = dict(by_n)
        for n, types in self.by_n.items():
            resid = []
            for t in types:
                X = np.array([f for f, lab, m in zip(feats, labels, ns) if lab == t and m == n])
                self.means[t] = X.mean(axis=0)
                resid.append(X - self.means[t])
            R = np.vstack(resid)
            self.scale[n] = np.sqrt((R ** 2).sum(axis=0) / max(len(R) - len(types), 1))
            self.majority[n] = max(types, key=lambda t: (cnt[t], t))

    def assign(self, f, n):
        types = self.by_n.get(n)
        if not types:
            return None, np.nan
        d = sorted((float((((f - self.means[t]) / self.scale[n]) ** 2).sum()), t) for t in types)
        ratio = np.sqrt(d[0][0] / d[1][0]) if len(d) > 1 and d[1][0] > 0 else 0.0
        return d[0][1], ratio

    def count_only(self, n):
        return self.majority.get(n)


def boot(correct_by_cluster, nb=NB, seed=1):
    keys = sorted(correct_by_cluster)
    s = np.array([correct_by_cluster[k][0] for k in keys], dtype=float)
    m = np.array([correct_by_cluster[k][1] for k in keys], dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), size=(nb, len(keys)))
    vals = s[idx].sum(axis=1) / m[idx].sum(axis=1)
    return np.percentile(vals, 2.5), np.percentile(vals, 97.5)


def paired_boot(a, b, clusters, nb=NB, seed=1):
    keys = sorted(set(clusters))
    pos = {k: i for i, k in enumerate(keys)}
    sa = np.zeros(len(keys)); sb = np.zeros(len(keys)); m = np.zeros(len(keys))
    for x, y, c in zip(a, b, clusters):
        sa[pos[c]] += x; sb[pos[c]] += y; m[pos[c]] += 1
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(keys), size=(nb, len(keys)))
    diff = (sa[idx].sum(1) - sb[idx].sum(1)) / m[idx].sum(1)
    return np.percentile(diff, 2.5), np.percentile(diff, 97.5)


def by_cluster(correct, clusters):
    d = defaultdict(lambda: [0, 0])
    for c, k in zip(correct, clusters):
        d[k][0] += int(c); d[k][1] += 1
    return d


def norm_date(s):
    d, m, y = s.split("-")
    return f"{y}-{HEB.get(m, m)}-{d}"


def dup_mask(df, ici_list):
    """True for later views: same date, same nClicks, every gap within 2 ms, other Tag."""
    later = np.zeros(len(df), dtype=bool)
    order = df.sort_values(["Tag", "TsTo"]).index
    kept = defaultdict(list)  # (date, n) -> list of (tag, gaps)
    pos = {ix: i for i, ix in enumerate(df.index)}
    for ix in order:
        i = pos[ix]
        key = (df.at[ix, "date"], int(df.at[ix, "nClicks"]))
        g = ici_list[i]
        for tag, h in kept[key]:
            if tag != df.at[ix, "Tag"] and np.all(np.abs(g - h) < 0.002):
                later[i] = True
                break
        if not later[i]:
            kept[key].append((df.at[ix, "Tag"], g))
    return later


def score(cat, feats, ns, labels, clusters, title, show=True):
    pred, ratio = zip(*[cat.assign(f, n) for f, n in zip(feats, ns)])
    base = [cat.count_only(n) for n in ns]
    ok = np.array([p == l for p, l in zip(pred, labels)])
    okb = np.array([p == l for p, l in zip(base, labels)])
    acc, accb = ok.mean(), okb.mean()
    lo, hi = boot(by_cluster(ok, clusters))
    dlo, dhi = paired_boot(ok, okb, clusters)
    if show:
        print(f"{title}: n={len(ok)} accuracy {acc:.4f} [{lo:.4f}, {hi:.4f}]  "
              f"count-only {accb:.4f}  gain {acc - accb:+.4f} [{dlo:+.4f}, {dhi:+.4f}]  "
              f"abstained {sum(p is None for p in pred)}")
    return dict(pred=pred, ratio=np.array(ratio, dtype=float), ok=ok, okb=okb, acc=acc, lo=lo,
                accb=accb, gain=acc - accb, dlo=dlo)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", required=True)
    ap.add_argument("--retag", required=True)
    ap.add_argument("--pacific")
    a = ap.parse_args()
    check(a.dominica, "dominica"); check(a.retag, "retag")

    dom = pd.read_csv(a.dominica)
    dom["year"] = dom.Date.str[-4:].astype(int)
    tr = dom[(dom.year <= 2012) & ~dom.CodaType.str.contains("NOISE")].reset_index(drop=True)
    print(f"Train: DominicaCodas 2005-2012, {int((dom.year <= 2012).sum())} codas, "
          f"{len(tr)} after removing NOISE labels, {tr.Date.nunique()} dates")
    tr_ici = icis(tr, "nClicks", 9)
    tr_n = tr.nClicks.astype(int).tolist()

    ret = pd.read_csv(a.retag)
    ret["date"] = ret.Date.map(norm_date)
    te_ici = icis(ret, "nClicks", 40)
    te_n = ret.nClicks.astype(int).tolist()

    cats = {}
    for mode in ("full", "rhythm", "tempo"):
        cats[mode] = Catalogue(tr.CodaType.tolist(), tr_n,
                               features(tr_ici, tr.Duration.values, mode))
    cat = cats["full"]
    print(f"Library: {len(cat.lib)} types with >=20 training codas: "
          + ", ".join(f"{t}({cat.type_n[t]})" for t in cat.lib))

    elig = ret.guy_coda_type.isin(cat.lib).values
    print(f"Test: S19A {len(ret)} codas on {ret.date.nunique()} dates, {ret.Tag.nunique()} tags; "
          f"{int(elig.sum())} with guy_coda_type in the library, {int((~elig).sum())} outside: "
          + str(dict(Counter(ret.guy_coda_type[~elig]))))
    te = ret[elig].reset_index(drop=True)
    gi = [g for g, e in zip(te_ici, elig) if e]
    gn = [n for n, e in zip(te_n, elig) if e]
    lab = te.guy_coda_type.tolist()
    clus = te.date.tolist()
    fe = {m: features(gi, te.Duration.values, m) for m in cats}

    print("\n== Primary: frozen rule vs guy_coda_type ==")
    R = score(cat, fe["full"], gn, lab, clus, "full (rhythm+tempo)")
    Rr = score(cats["rhythm"], fe["rhythm"], gn, lab, clus, "rhythm-only")
    Rt = score(cats["tempo"], fe["tempo"], gn, lab, clus, "tempo-only")

    # P3 tempo families
    fam_of = {}
    for fam in TEMPO_FAMILIES:
        inlib = [t for t in fam if t in cat.lib]
        if len(inlib) >= 2:
            for t in inlib:
                fam_of[t] = inlib
    famidx = [i for i, l in enumerate(lab) if l in fam_of]
    trc = Counter(tr.CodaType)
    fam_major = {t: max(fam_of[t], key=lambda u: (trc[u], u)) for t in fam_of}
    okf = R["ok"][famidx]
    okfm = np.array([fam_major[lab[i]] == lab[i] for i in famidx])
    cf = [clus[i] for i in famidx]
    flo, fhi = boot(by_cluster(okf, cf))
    fdlo, fdhi = paired_boot(okf, okfm, cf)
    print(f"\nP3 tempo families {sorted(set(map(tuple, fam_of.values())))}: n={len(famidx)} "
          f"accuracy {okf.mean():.4f} [{flo:.4f}, {fhi:.4f}]  family-majority {okfm.mean():.4f}  "
          f"gain {okf.mean() - okfm.mean():+.4f} [{fdlo:+.4f}, {fdhi:+.4f}]")
    for fam in sorted(set(map(tuple, fam_of.values()))):
        for t in fam:
            ii = [i for i in famidx if lab[i] == t]
            if ii:
                pc = Counter(R["pred"][i] for i in ii)
                print(f"   {t}: n={len(ii)} correct {sum(R['ok'][i] for i in ii)}  assigned {dict(pc)}")

    # P4 per date
    print("\nPer date (eligible codas, accuracy, count-only):")
    p4 = True
    for d in sorted(set(clus)):
        ii = [i for i, c in enumerate(clus) if c == d]
        acc = R["ok"][ii].mean()
        tags = sorted(set(te.Tag[ii]))
        flag = ""
        if len(ii) >= 30 and acc < 0.80:
            p4 = False; flag = "  <0.80"
        print(f"   {d} {','.join(tags)}: n={len(ii)} {acc:.4f} count-only {R['okb'][ii].mean():.4f}{flag}")
    print("Per tag:", {t: f"{R['ok'][te.Tag.values == t].mean():.3f}/{int((te.Tag.values == t).sum())}"
                       for t in sorted(te.Tag.unique())})

    err = Counter((l, p) for l, p, o in zip(lab, R["pred"], R["ok"]) if not o)
    print("\nLargest errors (label -> assigned):", err.most_common(12))
    print(f"Ambiguity: share of eligible codas with nearest/second distance ratio > 0.8: "
          f"{np.nanmean(R['ratio'] > 0.8):.4f} (of {int(np.isfinite(R['ratio']).sum())} with >=2 candidates)")
    le10 = np.array([n <= 10 for n in gn])
    print(f"Diagnostic, codas with <=10 clicks only: n={int(le10.sum())} accuracy {R['ok'][le10].mean():.4f} "
          f"count-only {R['okb'][le10].mean():.4f}")

    # duplicate-view sensitivity
    dm = dup_mask(te, gi)
    keep = ~dm
    Rd = score(cat, [f for f, k in zip(fe["full"], keep) if k], [n for n, k in zip(gn, keep) if k],
               [l for l, k in zip(lab, keep) if k], [c for c, k in zip(clus, keep) if k],
               f"Sensitivity, {int(dm.sum())} later views dropped")
    # drop-one-date sensitivity
    worst = min((R["ok"][[c != d for c in clus]].mean(), d) for d in set(clus))
    best = max((R["ok"][[c != d for c in clus]].mean(), d) for d in set(clus))
    print(f"Drop-one-date accuracy range {worst[0]:.4f} (without {worst[1]}) to {best[0]:.4f} (without {best[1]})")

    # secondary labels
    print("\n== Secondary labels on the same rows ==")
    cmap = dict(zip(dom.codaNUM2018, dom.CodaType))
    cl = [cmap.get(x) for x in te.codaNUM2018]
    m2 = np.array([c in cat.lib for c in cl])
    ok2 = np.array([p == c for p, c in zip(R["pred"], cl)])[m2]
    print(f"vs DominicaCodas CodaType (codaNUM2018 match, label in library): n={int(m2.sum())} "
          f"accuracy {ok2.mean():.4f}")
    dt = te.decision_tree_coda_type.tolist()
    m3 = np.array([isinstance(x, str) and x in cat.lib for x in dt])
    ok3 = np.array([p == x for p, x in zip(R["pred"], dt)])[m3]
    print(f"vs decision_tree_coda_type (label in library): n={int(m3.sum())} accuracy {ok3.mean():.4f}")
    allc = [cmap.get(x) for x in ret.codaNUM2018]
    both = [(g, c) for g, c in zip(ret.guy_coda_type, allc) if isinstance(c, str)]
    print(f"Label agreement on the same recordings: guy_coda_type = CodaType on "
          f"{sum(g == c for g, c in both)}/{len(both)} shared codas; "
          f"guy_coda_type = decision_tree_coda_type on "
          f"{int((ret.guy_coda_type == ret.decision_tree_coda_type).sum())}/{len(ret)}")

    p1 = R["acc"] >= 0.90 and R["lo"] >= 0.85
    p2 = R["gain"] >= 0.10 and R["dlo"] > 0
    p3 = okf.mean() >= 0.80 and okf.mean() - okfm.mean() >= 0.10
    print(f"\nP1 {'pass' if p1 else 'fail'}  P2 {'pass' if p2 else 'fail'}  "
          f"P3 {'pass' if p3 else 'fail'}  P4 {'pass' if p4 else 'fail'}")
    if p1 and p2 and p3 and p4:
        v = "CONFIRMED"
    elif R["acc"] < 0.80 or R["dlo"] <= 0:
        v = "BROKEN"
    else:
        v = "QUALIFIED"
    print(f"VERDICT (Hear . held re-check): {v}")

    if a.pacific:
        check(a.pacific, "pacific")
        pac = pd.read_csv(a.pacific, low_memory=False)
        pac = pac[pac.coda_type.notna() & (pac.nclicks >= 3)].reset_index(drop=True)
        pac["lab"] = pac.coda_type.astype(int).astype(str)
        pic = icis(pac, "nclicks", 30)
        pn = pac.nclicks.astype(int).tolist()
        pdur = pac.duration.values.astype(float)
        trm = (pac.year <= 1999).values
        pf = features(pic, pdur, "full")
        pcat = Catalogue([l for l, m in zip(pac.lab, trm) if m], [n for n, m in zip(pn, trm) if m],
                         [f for f, m in zip(pf, trm) if m])
        tem = ~trm & pac.lab.isin(pcat.lib).values
        print(f"\n== Secondary, Pacific S02 (exploratory): train <=1999 {int(trm.sum())} codas, "
              f"library {len(pcat.lib)} types; test >=2000 {int((~trm).sum())} codas, "
              f"{int(tem.sum())} with label in library ==")
        PR = score(pcat, [f for f, m in zip(pf, tem) if m], [n for n, m in zip(pn, tem) if m],
                   [l for l, m in zip(pac.lab, tem) if m],
                   [d for d, m in zip(pac.date, tem) if m], "Pacific full")
        yrs = pac.year.values[tem]
        print("   by year:", {int(y): f"{PR['ok'][yrs == y].mean():.3f}/{int((yrs == y).sum())}"
                              for y in sorted(set(yrs))})
        cls = np.array([str(x) for x in pac.clan_name.values[tem]])
        print("   by clan:", {c: f"{PR['ok'][cls == c].mean():.3f}/{int((cls == c).sum())}"
                              for c in sorted(set(cls))})


if __name__ == "__main__":
    main()
