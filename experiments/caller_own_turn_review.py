"""POST HOC after independent review, caller-own-turn. Written after the result, after the
first post hoc round (caller_own_turn_posthoc.py) and after a second, independent review.
None of this changes the plan verdict (INCONCLUSIVE). Models are refitted on the
development dates and scored on the later dates (the plan's "held-out" split).

  R1  Level effect. For each later date: mean residual of the frozen development rival
      on all, cue and non-cue points; the gain expected if the same number of cue labels
      were placed at random among that date's points (2,000 draws); and a level-free
      statistic, the rival residual on cue points minus that on non-cue points within the
      date. The equal-date mean of the contrast gets the scorer's rotation null (999 draws).
  R2  2016-04-24 (sw115b) described: depth, pitch and time since tag-on of its points,
      depth at its own codas, and the first dive after tagging.
  R3  What P2 (surface indicators in the rival) removes: per-date drop in gain, the
      development cue coefficient with and without the indicators, and how many later
      points and cue points lie shallower than 10 m.
  R4  Future placebo minus real gain on each scored date.
  R5  P1 with a shared offset. Two own (Focal = 1) codas on two tags of one date count as
      one call only if they have the same click count, every ICI within 2 ms, and a
      tag-to-tag time offset within 1 s of at least one other such pair (the rule of
      theories/current/companion-regular.md). Both copies leave the cue and the
      own-history count. 999-draw rotation null.

    python3 -I experiments/caller_own_turn_review.py --retag RETAG.csv --tags S06_DIR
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
import caller_own_turn_posthoc as ph  # noqa: E402

DRAWS, LABEL_DRAWS = 999, 2000
CUE = "C1"


def scored_dates(pts):
    n = defaultdict(int)
    for p in pts:
        n[p["date"]] += p[CUE]
    return sorted(d for d, k in n.items() if k >= 5)


def date_stats(models, pts, dates):
    """per date: (gain, residual contrast cue minus non-cue) with the given models"""
    mb, mc = models
    out = {}
    for d in dates:
        q = [p for p in pts if p["date"] == d]
        y = np.array([p["y"] for p in q])
        c = np.array([p[CUE] for p in q])
        rb = y - m.pred(mb, m.mat(q))
        rc = y - m.pred(mc, m.mat(q, CUE))
        con = float(rb[c == 1].mean() - rb[c == 0].mean()) if 0 < c.sum() < len(c) else math.nan
        out[d] = (float(np.mean(rb ** 2) - np.mean(rc ** 2)), con)
    return out


def rotation(models, hpts, hcov, hcod, dates, rng):
    """scorer's null: rotate each tag's own codas within its covered time; recompute the cue,
    own history and activity; return null arrays of the mean gain and mean contrast"""
    by = defaultdict(list)
    for p in hpts:
        by[p["tag"]].append(p)
    own0 = {t: (np.array([c[0] for c in hcod[t] if c[1] == 1]), np.array([c[2] for c in hcod[t] if c[1] == 1]))
            for t in by}
    other = {t: np.array(sorted(c[0] for c in hcod[t] if c[1] != 1)) for t in by}
    saved = [(p[CUE], p["ownhist"], p["activity"]) for p in hpts]
    ng, nc = [], []
    for _ in range(DRAWS):
        for t, q in by.items():
            ot, _ = m.rotate(*own0[t], hcov[t], rng)
            for p in q:
                x = p["t"]
                p[CUE] = int(m.count_in(ot, x - m.CUE, x) > 0)
                p["ownhist"] = m.count_in(ot, x - m.GAP, x - m.CUE)
                p["activity"] = m.count_in(ot, x - m.GAP, x) + m.count_in(other[t], x - m.GAP, x)
        s = date_stats(models, hpts, dates)
        ng.append(np.mean([v[0] for v in s.values()]))
        nc.append(np.nanmean([v[1] for v in s.values()]))
    for p, s in zip(hpts, saved):
        p[CUE], p["ownhist"], p["activity"] = s
    return np.array(ng), np.array(nc)


def pval(null, obs):
    return (1 + int((null >= obs).sum())) / (1 + len(null))


def cue_coef(mc):
    return mc[2][-1] / mc[1][-1]


def load_shared_offset(path):
    """own codas, with copies on two tags of one date flagged only at a shared offset"""
    m.load_retag(path)  # checksum
    date = {**m.DEV, **m.HELD}
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            tag = r["Tag"]
            if tag not in date:
                continue
            f = r["Focal"]
            foc = int(float(f)) if f not in ("", "NaN", "nan") else -1
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))] if n > 1 else []
            fast = int(n >= 5 and sum(ici[:4]) < m.FAST)
            rows.append((tag, float(r["TsTo"]), foc, fast, i, n, ici))
    own = defaultdict(list)
    for r in rows:
        if r[2] == 1:
            own[date[r[0]]].append(r)
    pairs = defaultdict(list)  # (tagX, tagY) -> [(offset tX - tY, rowX, rowY)]
    for d, rr in own.items():
        for i, a in enumerate(rr):
            for b in rr[:i]:
                if a[0] == b[0] or a[5] != b[5] or len(a[6]) != len(b[6]):
                    continue
                if all(abs(x - y) * 500 < 1 for x, y in zip(a[6], b[6])):
                    x, y = (a, b) if a[0] > b[0] else (b, a)
                    pairs[(x[0], y[0])].append((x[1] - y[1], x[4], y[4]))
    flagged, report = set(), []
    for key in sorted(pairs):
        pp = pairs[key]
        offs = np.array([o for o, _, _ in pp])
        keep = [k for k, o in enumerate(offs) if (np.abs(offs - o) <= 1.0).sum() >= 2]
        for k in keep:
            flagged.update(pp[k][1:])
        rest = [offs[k] for k in range(len(pp)) if k not in keep]
        report.append(f"   {key[0]}/{key[1]}: {len(pp)} matched pairs, {len(keep)} at a shared offset "
                      f"(median {np.median(offs[keep]) if keep else math.nan:+.1f} s)"
                      + (f"; the other {len(rest)} at " + ", ".join(f"{o:+.0f}" for o in sorted(rest)) + " s"
                         if rest else ""))
    codas = defaultdict(list)
    for r in rows:
        codas[r[0]].append((r[1], -2 if r[4] in flagged else r[2], r[3], r[4]))
    for v in codas.values():
        v.sort()
    return codas, flagged, report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    plain, _, _ = ph.load(a.retag)
    recs = {}
    for tag in sorted({**m.DEV, **m.HELD}):
        if any(x[1] == 1 for x in plain.get(tag, [])):
            r = m.load_prh(a.tags, tag)
            if r is not None:
                recs[tag] = r
    dpts, _ = ph.build_all(plain, recs, m.DEV)
    hpts, hcov = ph.build_all(plain, recs, m.HELD)
    sc = scored_dates(hpts)
    models = m.dev_models(dpts, CUE)
    real = date_stats(models, hpts, sc)
    G = float(np.mean([v[0] for v in real.values()]))
    print(f"dev points {len(dpts)} (cue {sum(p[CUE] for p in dpts)}), later points {len(hpts)} "
          f"(cue {sum(p[CUE] for p in hpts)}); scored dates {len(sc)}; mean gain {G:+.4f}")

    print(f"\n## R1 level effect (frozen development rival; random labels {LABEL_DRAWS} draws)")
    mb, mc = models
    rng = np.random.default_rng(m.SEED + 200)
    rand = {}
    for d in sc:
        q = [p for p in hpts if p["date"] == d]
        y = np.array([p["y"] for p in q])
        c = np.array([p[CUE] for p in q])
        Xb = m.mat(q)
        rb = y - m.pred(mb, Xb)
        g = []
        for _ in range(LABEL_DRAWS):
            cc = np.zeros(len(q))
            cc[rng.choice(len(q), int(c.sum()), replace=False)] = 1
            g.append(np.mean(rb ** 2) - np.mean((y - m.pred(mc, np.column_stack([Xb, cc]))) ** 2))
        rand[d] = float(np.mean(g))
        print(f"   {d}: n={len(q)} cue={c.sum()} mean y {y.mean():.1f}; rival residual all {rb.mean():+.1f}, "
              f"cue {rb[c == 1].mean():+.1f}, non-cue {rb[c == 0].mean():+.1f}; gain {real[d][0]:+.3f}, "
              f"random-label gain {rand[d]:+.3f}; contrast {real[d][1]:+.2f} deg")
    R = float(np.mean(list(rand.values())))
    C = float(np.mean([v[1] for v in real.values()]))
    print(f"   mean gain {G:+.3f}; mean random-label gain {R:+.3f}; real minus random {G - R:+.3f}")
    wo = [real[d][1] for d in sc if d != "2016-04-24"]
    print(f"   level-free contrast, equal-date mean {C:+.2f} deg; without 2016-04-24 {np.mean(wo):+.2f} deg "
          f"({sum(x > 0 for x in wo)}/{len(wo)} positive)")
    ng, nc = rotation(models, hpts, hcov, plain, sc, np.random.default_rng(m.SEED + 201))
    print(f"   rotation null ({DRAWS}): gain null mean {ng.mean():+.3f}, p {pval(ng, G):.3f}; "
          f"contrast null mean {np.nanmean(nc):+.2f}, 95th pct {np.nanpercentile(nc, 95):+.2f}, p {pval(nc, C):.3f}")

    print("\n## R2 2016-04-24 (sw115b)")
    q = [p for p in hpts if p["tag"] == "sw115b"]
    rec = recs["sw115b"]
    fs = rec["fs"]
    dep = np.array([p["depth"] for p in q])
    pit = np.array([p["pitch"] for p in q])
    tt = np.array([p["t"] for p in q])
    print(f"   {len(q)} points at t = {tt.min():.0f}-{tt.max():.0f} s after tag-on; depth {dep.min():.0f}-"
          f"{dep.max():.0f} m (median {np.median(dep):.0f}); pitch {pit.max():+.0f} to {pit.min():+.0f} deg; "
          f"vertical speed > 0 (descending) at {sum(p['vspeed'] > 0 for p in q)} of {len(q)}")
    print(f"   mean y {np.mean([p['y'] for p in q]):.1f} deg, mean prior turn {np.mean([p['turn0'] for p in q]):.1f} "
          f"deg; other later tags mean y {np.mean([p['y'] for p in hpts if p['tag'] != 'sw115b']):.1f}")
    own = [x[0] for x in plain["sw115b"] if x[1] == 1]
    print("   own codas (s after tag-on @ depth m): "
          + ", ".join(f"{x:.0f}@{rec['depth'][int(math.floor(fs * x))]:.0f}" for x in own))
    d = rec["depth"]
    below = np.where(np.nan_to_num(d, nan=0.0) > 10)[0]
    i0 = int(below[0])
    up = np.where(np.nan_to_num(d[i0:], nan=99.0) < 10)[0]
    i1 = i0 + int(up[0]) if len(up) else len(d)
    print(f"   first dive after tagging: below 10 m from {i0 / fs:.0f} s to {i1 / fs:.0f} s, maximum "
          f"{np.nanmax(d[i0:i1]):.0f} m at {(i0 + int(np.nanargmax(d[i0:i1]))) / fs:.0f} s")
    print("   depth every 30 s from tag-on: "
          + " ".join(f"{d[int(fs * s)]:.0f}" if np.isfinite(d[int(fs * s)]) else "nan" for s in range(0, 331, 30)))

    print("\n## R3 what the surface indicators (P2) remove")
    feats = list(m.FEATS)
    m.FEATS[:] = feats + ["s2", "s10"]
    models2 = m.dev_models(dpts, CUE)
    p2 = date_stats(models2, hpts, sc)
    m.FEATS[:] = feats
    drop = {dd: real[dd][0] - p2[dd][0] for dd in sc}
    tot = sum(drop.values())
    for dd in sc:
        qq = [p for p in hpts if p["date"] == dd]
        print(f"   {dd}: gain {real[dd][0]:+.3f} -> {p2[dd][0]:+.3f}, drop {drop[dd]:+.3f} "
              f"({100 * drop[dd] / tot:.0f}% of the summed drop); points < 10 m {sum(p['depth'] < 10 for p in qq)}"
              f"/{len(qq)}, cue points < 10 m {sum(p['depth'] < 10 and p[CUE] for p in qq)}/{sum(p[CUE] for p in qq)}; "
              f"shallowest point {min(p['depth'] for p in qq):.0f} m")
    print(f"   summed drop {tot:+.3f}; mean gain {G:+.3f} -> {np.mean([v[0] for v in p2.values()]):+.3f}")
    print(f"   development cue coefficient: plan rival {cue_coef(models[1]):+.3f} deg, "
          f"with surface indicators {cue_coef(models2[1]):+.3f} deg")

    print("\n## R4 future placebo minus real gain per scored date")
    fm = m.dev_models(dpts, "F1")
    rf = m.frozen_scores(fm, hpts, "F1")
    diff = {dd: (rf[dd]["mb"] - rf[dd]["mc"]) - real[dd][0] for dd in sc}
    tot = sum(diff.values())
    for dd in sc:
        print(f"   {dd}: placebo {rf[dd]['mb'] - rf[dd]['mc']:+.3f}, real {real[dd][0]:+.3f}, "
              f"difference {diff[dd]:+.3f} ({100 * diff[dd] / tot:.0f}% of the summed {tot:+.3f})")
    print(f"   mean difference {tot / len(sc):+.3f}")

    print("\n## R5 P1 with a shared offset")
    codas, flagged, report = load_shared_offset(a.retag)
    _, _, old = ph.load(a.retag)
    print(f"   {len(flagged)} own codas flagged (P1 without the offset condition: {len(old)})")
    print("\n".join(report))
    allpts = dpts + hpts
    extra = sorted((t, x[0]) for t, v in plain.items() for x in v if x[3] in old - flagged)
    reach = sum(any(p["tag"] == t and p["t"] - m.GAP < x <= p["t"] for p in allpts) for t, x in extra)
    print(f"   flagged by P1 only: {len(extra)} own codas ("
          + ", ".join(sorted({t for t, _ in extra})) + f"); within 60 s before a scored point: {reach}")
    d5, _ = ph.build_all(codas, recs, m.DEV)
    h5, c5 = ph.build_all(codas, recs, m.HELD)
    changed = sum(p[CUE] != q[CUE] for p, q in zip(h5, hpts)) if len(h5) == len(hpts) else math.nan
    mod5 = m.dev_models(d5, CUE)
    r5 = date_stats(mod5, h5, sc)
    G5 = float(np.mean([v[0] for v in r5.values()]))
    ng5, _ = rotation(mod5, h5, c5, codas, sc, np.random.default_rng(m.SEED + 202))
    print(f"   dev points {len(d5)} (cue {sum(p[CUE] for p in d5)}), later points {len(h5)} "
          f"(cue {sum(p[CUE] for p in h5)}; {changed} cue labels changed); mean gain {G5:+.4f} on "
          f"{sum(v[0] > 0 for v in r5.values())}/{len(sc)} scored dates; rotation p {pval(ng5, G5):.3f} ({DRAWS})")
    print("   per date: " + " ".join(f"{dd}:{v[0]:+.4f}" for dd, v in r5.items()))


if __name__ == "__main__":
    main()
