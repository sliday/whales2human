"""Repair of quorum_descent.py: the wearer's reference pulse interval from wearer codas that had ended by
the moment, instead of the whole tag (experiments/quorum_descent.py:247-249, used at :472). Nothing else changes.

    python repair_121.py REPO DATA [draws]

anchor  at each candidate t0 all non-wearer codas of the window are judged by the median IPI of the wearer
        codas ended by t0. No earlier wearer coda: no reference, the candidate is passed over.
coda    each non-wearer coda is judged once, at its own end.
fixed   the published 92 anchors, inputs as in `anchor`; anchors without an earlier wearer coda are left out
        (n printed), the comparison number is the published program on the same anchors.
"""
import collections, contextlib, io, sys
from fractions import Fraction
from pathlib import Path
import importlib.util

repo, data = sys.argv[1:3]; draws = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
s = importlib.util.spec_from_file_location("a121", Path(__file__).resolve().parent.parent / "adapters" / "121.py")
A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
T = A.load(repo, data); m = T["m"]; FAR = Fraction(-1000)


def ref_at(rows, t):
    v = [x["ipi"] for x in rows if x["focal"] == "1.0" and x["ipi"] is not None and x["t_end"] is not None and x["t_end"] <= t]
    return m.exact_median(v) if v else None


def sensors(tag):
    old = m.loadmat; m.loadmat = lambda *a, **k: T["mats"][tag]
    try: return m.load_prh(Path(tag), tag)[:4]
    finally: m.loadmat = old


def build(tag, rows, ref, S, **k):
    return m.build_tag_anchors(tag, T["dates"][tag], rows, ref, *S, collections.Counter(), **k)


out = {k: ([], {}) for k in ("published", "anchor", "coda", "fixed")}; why = collections.Counter()
for tag in sorted(T["mats"]):
    rows, S = T["by"][tag], sensors(tag)
    a, meta = build(tag, rows, T["ref"][tag], S); out["published"][0].extend(a); out["published"][1][tag] = meta
    # coda: the reference is replaced by a value far from every IPI, wearer-like codas are taken out before
    keep = []
    for x in rows:
        if x["focal"] == "0.0" and x["t_end"] is not None and x["ipi"] is not None:
            r = ref_at(rows, x["t_end"])
            if r is None or abs(x["ipi"] - r) <= m.IPI_TOL: continue
        keep.append(x)
    b, meta = build(tag, keep, FAR, S); out["coda"][0].extend(b); out["coda"][1][tag] = meta
    # anchor: greedy walk of :475-492 with the reference known at each candidate end
    nw = sorted((x for x in rows if x["focal"] == "0.0" and x["t_end"] is not None and x["ipi"] is not None),
                key=lambda x: (x["t_end"], x["t0"], x["line"]))
    allmeta = [dict(tag=tag, ipi=float(x["ipi"])) for x in nw]; place = {x["line"]: i for i, x in enumerate(nw)}
    pub = {q["anchor_line"] for q in a}; last = -1e18; got, fix = [], []
    for i, x in enumerate(nw):
        te = x["t_end"]; far = te - last >= m.SPACING_S
        if not far and x["line"] not in pub: continue
        r = ref_at(rows, te)
        if r is None: why["published anchor without an earlier wearer coda"] += x["line"] in pub; continue
        clean = [y for y in nw if abs(y["ipi"] - r) > m.IPI_TOL]
        ok = x in clean and sum(y["t_end"] >= te - m.WINDOW_S and y["t0"] <= te for y in clean if place[y["line"]] <= i) >= 2
        if not ok: why["published anchor no longer one"] += x["line"] in pub; continue
        if far: last = te
        use = [y for y in rows if y["focal"] == "1.0" or y in clean]
        c, _ = build(tag, use, r, S, spacing_s=0)
        for q in c:
            if q["anchor_line"] != x["line"]: continue
            order = sorted(clean, key=lambda y: (y["t_end"], y["t0"], y["line"]))
            q = dict(q, nw_idx_list=[place[order[j]["line"]] for j in q["nw_idx_list"]])
            if far: got.append(q)
            if x["line"] in pub: fix.append(q)
    for k, v in (("anchor", got), ("fixed", fix)): out[k][0].extend(v); out[k][1][tag] = allmeta

pub = {(q["tag"], q["anchor_line"]): q for q in out["published"][0] if q["shallow"]}
print("published shallow anchors", len(pub), dict(why), "(all depths)")
for k, (v, meta) in out.items():
    sh = [q for q in v if q["shallow"]]; same = [q for q in sh if (q["tag"], q["anchor_line"]) in pub]
    mv = [q for q in same if any(abs(q[c] - pub[q["tag"], q["anchor_line"]][c]) > 1e-9 for c in m.M0_COLS + ["log2_v_ipi"])]
    print(f"\n##### {k}: {len(sh)} shallow anchors, {len(same)} of the published ones, inputs differ in {len(mv)}")
    m.analyze_cohort(sh, meta, n_shift=draws, n_perm=draws, n_swap=200, n_power=200, label=k)
keep = {(q["tag"], q["anchor_line"]) for q in out["fixed"][0] if q["shallow"]}
print("\n##### published inputs on the anchors of `fixed`")
m.analyze_cohort([q for k, q in pub.items() if k in keep], out["published"][1], run_nulls=False, label="published on fixed")
