"""POST HOC checks for caller-own-turn, written after the held result and after review.

None of these changes the plan verdict (INCONCLUSIVE). Each refits the rival and the
C1 cue model on development points only and scores the held dates, with a 499-draw
rotation null (same scheme as the scorer).

  P1  Double credits removed: an own (Focal = 1) coda is dropped from the cue and the
      own-history count when a Focal = 1 coda on another tag of the same date has the
      same click count and every ICI within 2 ms (rule of partner_shape_release_check).
  P2  Surface-state rival: the rival also gets depth < 2 m and depth < 10 m indicators.
  P3  Past-only abstention: points abstain only for |pitch| > 60 deg in (t-21, t], not
      in the outcome window.
  P4  Tags left unrotated by the null (covered time <= 120 s).

Note added after a second, independent review: P1 has no time condition, so on
sw091a/b five of its matches lie hours apart and are not copies. R5 in
caller_own_turn_review.py adds a shared-offset condition (102 codas, not 109);
the gains do not change.

    python3 -I experiments/caller_own_turn_posthoc.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import caller_own_turn as m  # noqa: E402

DRAWS = 499


def load(path):
    m.load_retag(path)  # checksum
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            tag = r["Tag"]
            if tag not in m.DEV and tag not in m.HELD:
                continue
            f = r["Focal"]
            foc = int(float(f)) if f not in ("", "NaN", "nan") else -1
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))] if n > 1 else []
            fast = int(n >= 5 and sum(ici[:4]) < m.FAST)
            rows.append([tag, float(r["TsTo"]), foc, fast, i, n, ici])
    date = {**m.DEV, **m.HELD}
    seen = defaultdict(list)
    dbl = set()
    for r in rows:
        if r[2] != 1:
            continue
        key = (date[r[0]], r[5])
        for q in seen[key]:
            if q[0] != r[0] and all(abs(x - y) * 500 < 1 for x, y in zip(q[6], r[6])):
                dbl.update((q[4], r[4]))
        seen[key].append(r)
    plain, nodbl = defaultdict(list), defaultdict(list)
    for r in rows:
        plain[r[0]].append((r[1], r[2], r[3], r[4]))
        nodbl[r[0]].append((r[1], -2 if r[4] in dbl else r[2], r[3], r[4]))
    for v in list(plain.values()) + list(nodbl.values()):
        v.sort()
    return plain, nodbl, dbl


def build_all(codas, recs, table, past_gate=False):
    pts, cov = [], {}
    for tag in sorted(table):
        c = codas.get(tag, [])
        if not any(x[1] == 1 for x in c) or tag not in recs:
            continue
        rec = recs[tag]
        save = m.PMAX
        if past_gate:
            m.PMAX = 1e9
        p, cv, _ = m.build(tag, table[tag], c, rec)
        m.PMAX = save
        if past_gate:
            fs = rec["fs"]
            p = [q for q in p if np.abs(rec["pitch"][m.sl(fs, q["t"] - 21, q["t"])]).max() <= m.PMAX]
        for q in p:
            q["s2"], q["s10"] = int(q["depth"] < 2), int(q["depth"] < 10)
        pts += p
        cov[tag] = cv
    return pts, cov


def run(label, dpts, hpts, hcov, hcod, rng):
    mb, mc = m.dev_models(dpts, "C1")
    res = m.frozen_scores((mb, mc), hpts, "C1")
    G, npos, nd, sc = m.summary(res)
    by = defaultdict(list)
    for p in hpts:
        by[p["tag"]].append(p)
    own0 = {t: (np.array([c[0] for c in hcod[t] if c[1] == 1]), np.array([c[2] for c in hcod[t] if c[1] == 1]))
            for t in by}
    other = {t: np.array(sorted(c[0] for c in hcod[t] if c[1] != 1)) for t in by}
    saved = [(p["C1"], p["ownhist"], p["activity"]) for p in hpts]
    null = []
    for _ in range(DRAWS):
        for t, q in by.items():
            ot, _ = m.rotate(*own0[t], hcov[t], rng)
            for p in q:
                x = p["t"]
                p["C1"] = int(m.count_in(ot, x - m.CUE, x) > 0)
                p["ownhist"] = m.count_in(ot, x - m.GAP, x - m.CUE)
                p["activity"] = m.count_in(ot, x - m.GAP, x) + m.count_in(other[t], x - m.GAP, x)
        r = m.frozen_scores((mb, mc), hpts, "C1")
        null.append(float(np.mean([r[d]["mb"] - r[d]["mc"] for d in sc])) if sc else math.nan)
    for p, s in zip(hpts, saved):
        p["C1"], p["ownhist"], p["activity"] = s
    pv = (1 + int((np.array(null) >= G).sum())) / (1 + len(null)) if sc else math.nan
    print(f"{label}: dev points {len(dpts)} (cue {sum(p['C1'] for p in dpts)}), held points {len(hpts)} "
          f"(cue {sum(p['C1'] for p in hpts)}); held gain {G:+.4f} on {npos}/{nd} scored dates; rotation p {pv:.3f}")
    print("   per date: " + " ".join(f"{d}:{v['mb'] - v['mc']:+.4f}(cue {v['cue']})" for d, v in res.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    plain, nodbl, dbl = load(a.retag)
    recs = {}
    for tag in sorted({**m.DEV, **m.HELD}):
        if any(x[1] == 1 for x in plain.get(tag, [])):
            r = m.load_prh(a.tags, tag)
            if r is not None:
                recs[tag] = r
    rng = np.random.default_rng(m.SEED + 100)

    print("## Reference (plan features, plan gate), 499 draws")
    d0, _ = build_all(plain, recs, m.DEV)
    h0, c0 = build_all(plain, recs, m.HELD)
    run("reference", d0, h0, c0, plain, rng)

    print(f"\n## P1 double credits removed ({len(dbl)} own codas flagged on paired tags)")
    by = defaultdict(int)
    for tag, v in plain.items():
        for x in v:
            if x[3] in dbl:
                by[tag] += 1
    print("   flagged per tag: " + " ".join(f"{t}:{n}" for t, n in sorted(by.items())))
    d1, _ = build_all(nodbl, recs, m.DEV)
    h1, c1 = build_all(nodbl, recs, m.HELD)
    run("P1", d1, h1, c1, nodbl, rng)

    print("\n## P2 surface-state rival (adds depth < 2 m and depth < 10 m)")
    feats = list(m.FEATS)
    m.FEATS[:] = feats + ["s2", "s10"]
    run("P2", d0, h0, c0, plain, rng)
    m.FEATS[:] = feats

    print("\n## P3 past-only abstention gate")
    d3, _ = build_all(plain, recs, m.DEV, past_gate=True)
    h3, c3 = build_all(plain, recs, m.HELD, past_gate=True)
    run("P3", d3, h3, c3, plain, rng)

    print("\n## P4 covered time per held tag (tags <= 120 s are not rotated)")
    print("   " + " ".join(f"{t}:{sum(b - a for a, b in iv):.0f}s" for t, iv in sorted(c0.items())))


if __name__ == "__main__":
    main()
