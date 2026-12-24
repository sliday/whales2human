"""POST HOC after blind review (2026-12-22) of the Hear . held re-check.

Not in the plan. Adds:
  A. all 3,933 S19A codas scored, the 59 with labels outside the library counted
     as misses (review point 1), and the P1 verdict under that scoring;
  B. rhythm-only vs full rule overall and inside the tempo families, with date
     bootstrap of the paired gain (review points 3 and 4).
Usage: python3 -I hear_catalogue_posthoc.py DominicaCodas.csv retag.csv
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import hear_catalogue as H  # noqa: E402

dom_p, ret_p = sys.argv[1], sys.argv[2]
H.check(dom_p, "dominica"); H.check(ret_p, "retag")
dom = pd.read_csv(dom_p)
dom["year"] = dom.Date.str[-4:].astype(int)
tr = dom[(dom.year <= 2012) & ~dom.CodaType.str.contains("NOISE")].reset_index(drop=True)
tri = H.icis(tr, "nClicks", 9)
trn = tr.nClicks.astype(int).tolist()
cats = {m: H.Catalogue(tr.CodaType.tolist(), trn, H.features(tri, tr.Duration.values, m))
        for m in ("full", "rhythm")}
ret = pd.read_csv(ret_p)
ret["date"] = ret.Date.map(H.norm_date)
gi = H.icis(ret, "nClicks", 40)
gn = ret.nClicks.astype(int).tolist()
lab = ret.guy_coda_type.tolist()
clus = ret.date.tolist()
pred = {m: [cats[m].assign(f, n)[0] for f, n in zip(H.features(gi, ret.Duration.values, m), gn)]
        for m in cats}
ok = {m: np.array([p == l for p, l in zip(pred[m], lab)]) for m in cats}
base = np.array([cats["full"].count_only(n) == l for n, l in zip(gn, lab)])

acc = ok["full"].mean()
lo, hi = H.boot(H.by_cluster(ok["full"], clus))
glo, ghi = H.paired_boot(ok["full"], base, clus)
print(f"A. all {len(lab)} codas (out-of-library labels = miss): accuracy {acc:.4f} [{lo:.4f}, {hi:.4f}] "
      f"({int(ok['full'].sum())}/{len(lab)}); count-only {base.mean():.4f}; gain {acc - base.mean():+.4f} "
      f"[{glo:+.4f}, {ghi:+.4f}]")
p1 = acc >= 0.90 and lo >= 0.85
print(f"   P1 under this scoring: {'pass' if p1 else 'fail'} -> verdict would be "
      f"{'CONFIRMED' if p1 else ('BROKEN' if acc < 0.80 or glo <= 0 else 'QUALIFIED')}")

inl = np.array([l in cats["full"].lib for l in lab])
c_in = [c for c, k in zip(clus, inl) if k]
d = ok["full"][inl].mean() - ok["rhythm"][inl].mean()
dlo, dhi = H.paired_boot(ok["full"][inl], ok["rhythm"][inl], c_in)
print(f"B. library rows n={int(inl.sum())}: full {ok['full'][inl].mean():.4f} rhythm-only "
      f"{ok['rhythm'][inl].mean():.4f} tempo adds {d:+.4f} [{dlo:+.4f}, {dhi:+.4f}]")
fam = {"5R1", "5R2", "5R3", "4R1", "4R2", "1+31", "1+32"}
fi = np.array([l in fam for l in lab])
cf = [c for c, k in zip(clus, fi) if k]
d = ok["full"][fi].mean() - ok["rhythm"][fi].mean()
dlo, dhi = H.paired_boot(ok["full"][fi], ok["rhythm"][fi], cf)
print(f"   tempo families n={int(fi.sum())}: full {ok['full'][fi].mean():.4f} rhythm-only "
      f"{ok['rhythm'][fi].mean():.4f} tempo adds {d:+.4f} [{dlo:+.4f}, {dhi:+.4f}]")
for t in sorted(fam):
    ii = np.array([l == t for l in lab])
    if ii.sum():
        print(f"     {t}: n={int(ii.sum())} full {ok['full'][ii].mean():.3f} rhythm-only {ok['rhythm'][ii].mean():.3f}")
